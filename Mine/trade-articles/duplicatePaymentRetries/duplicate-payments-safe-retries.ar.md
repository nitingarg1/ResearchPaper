# When "Submitted" Isn't "Settled": The Hidden Cost of Duplicate Claim Payments

*By Nitin Garg*

Consider a mid-sized carrier that pushed a $1.2 million catastrophe claim through its disbursement service late on a Friday. The payment provider accepted the request, but a brief network interruption swallowed the response before it reached the calling system. Seeing no confirmation, the system did the reasonable thing and retried. By Monday the payee had been paid twice, and it took the operations team three weeks and an uncomfortable clawback request to unwind a single seven-figure duplicate.

For anyone who works near claim payments, that is a familiar kind of morning. A submitted payment with no confirmation is the most dangerous state in the entire flow. Retry, and you may pay the same claim twice. Wait, and the claimant is still owed money they are counting on. Neither choice is good, and the system has seconds to make it.

At a million payments a month, this is not a rare edge case. At a 0.5% exception rate, that is roughly 5,000 cases every month, each one something a person has to track, correct, reconcile and explain. A meaningful share of those cases are not genuine rail failures at all. They are the clawbacks and reconciliation breaks that the carrier's own retry logic created by paying twice.

The underlying truth is simple. A submitted payment is not a completed payment, and a timed-out submission is the most dangerous state in the system. The remedy is not fewer retries. It is idempotency and a payment identity model that make every retry safe.

## Where the duplicates actually come from

Insurance payment platforms tend to grow by accretion. One service collects premiums, another sends claim payments, checks route through a print vendor, electronic funds transfers (EFTs) run through bank files, and digital payments move through a separate processor. Each rail fails in its own way, and each was bolted on at a different time. The result is inconsistent status tracking and retry logic that does not actually know what happened upstream.

The specific failure that moves money twice is timeout-after-submission. The claims system sends a request. The provider accepts it. The response times out before it reaches the caller, so the caller assumes the request failed and sends it again. If idempotency is not handled correctly, that second request is a second payment.

The same pattern shows up with callbacks and settlement files. They arrive late, out of order, or more than once. So the problem is not only the first retry. It is every place the system can reprocess the same payment without knowing it.

The situation is compounded by how teams report status. Many insurance systems mark a payment complete the moment the print vendor receives the file, or the moment the processor returns an acceptance. For the claimant, though, a payment is complete only after they receive, deposit and clear it, or after the EFT actually settles. That gap between internal status and real-world completion is where duplicate reissues, blind retries and unreconciled balances all live.

The cost is quantifiable. Take a carrier running a million payments a month, where about 0.5% land in the exception queue, or roughly 5,000 manual cases a month. Under naive retry, the caller resubmits whenever it cannot confirm a result, and when the provider already processed the original, that blind resubmission moves money twice. Each double payment then returns as its own manual case: a clawback or a reconciliation break. In a system with unsafe retries, on the order of a fifth of those monthly cases, roughly 1,000, are self-inflicted duplicates rather than genuine failures:

> ≈ 1,000 duplicate-induced cases per month
> (1,000,000 payments × 0.5% exception rate × ~20% self-inflicted duplicates)

And it compounds with the retry budget. Every additional blind retry on an already-processed payment stacks another duplicate on top. So the harder a platform retries to chase reliability, the more duplicates it manufactures. That is the trap many teams sit in without recognizing it.

The fix is not a point solution. It is a layered platform that places an orchestrator, an idempotency service, a canonical state machine and a retry scheduler between the business systems and the rails (Figure 1). Upstream systems stop talking to providers directly. They submit intents, and the platform owns the lifecycle.

![Resilient payment infrastructure architecture for high-scale insurance platforms](figures/Figure1_architecture.png)

*Figure 1. Resilient payment infrastructure architecture for high-scale insurance platforms.*

## Making retries safe, not banning them

The goal is not to retry less. Some failures genuinely need a retry. The goal is to make retries idempotent, so a resubmission carrying the same key returns the original result instead of moving money a second time.

### Idempotency at four layers

Idempotency cannot live in a single place. The platform needs it at four layers:

- Business idempotency: the same claim payment does not go out twice unless someone explicitly reissues it.
- API idempotency: if the same idempotency key arrives more than once, the interface returns the same result every time.
- Provider idempotency: the platform retains provider references so it never submits the same payment to a rail twice.
- Ledger idempotency: accounting entries tie back uniquely to the underlying payment events.

A well-formed idempotency key carries the claim ID, policy ID, payee ID, payment type, amount and a version. With the provider deduplicating against that key, a resubmission does not create a second execution. Expected duplicates drop toward:

> ≈ 0 duplicate payments — every resubmission returns the original result

bounded only by the residual risk that a key is not honored end to end, such as a rail that does not support idempotency at all. Under naive retry, duplicate risk scales with both timeout probability and retry aggressiveness. Under enforced idempotency, it is bounded by integration coverage, not by traffic volume. That is the entire point. The carrier stops paying a tax on every retry.

Figure 2 shows the flow that makes this safe. The first submission times out after the provider has already accepted the payment. The caller retries with the same idempotency key. The idempotency service finds the existing request and returns the original result, with no duplicate provider call.

![Idempotent retry flow for preventing duplicate insurance payments](figures/Figure4_idempotent_retry.png)

*Figure 2. Idempotent retry flow for preventing duplicate insurance payments.*

The logic behind that flow is short, and the discipline is in the ordering. First, the platform builds a key from the business facts of the payment: claim, policy, payee, type and amount. It checks whether a completed result already exists for that key, and if one does, it returns that stored result and stops. If not, it reserves the key before it ever contacts the rail, and the reservation is given an expiry so that a crashed attempt cannot hold the key forever. Only then does it make exactly one call to the provider, sending the same key along so the rail itself can discard a duplicate if a submission ever reaches it twice. When the call returns, the platform stores the result so that every future retry is answered from that record rather than from a new payment. The protection is deliberately layered. The reservation comes before the provider call, the same key travels to the rail as a backstop, and the expiry keeps a failed attempt from locking the key. A retry returns the stored result, and even if one slips past that check, the provider still sees the same key, so the rail is never paid twice.

### Separating the intent from the attempt

Idempotency solves the problem of a single request being repeated, but it does not solve the broader problem of distinguishing a new, legitimate request, such as a reissue, from a duplicate. That is where a proper payment identity model becomes essential. Most systems collapse "the payment" into a single ID, which is exactly why reissues get blocked and duplicates slip through. The fix is to keep separate identifiers for separate jobs:

- PaymentIntentId: the internal business request.
- PaymentAttemptId: one attempt to satisfy that intent.
- IdempotencyKey: the key that makes retries safe.
- ProviderReferenceId: the external processor or bank reference.
- LedgerEntryId: the accounting reference.
- CorrelationId: the trace identifier for observability.
- OriginalPaymentId: the reference for voids, returns, reissues or reversals.

One business intent can have several attempts. An EFT might fail because the account is closed, and the claimant then asks for a check instead. The check is a new attempt, but it still fulfills the same original obligation. Without the intent-versus-attempt split, the platform cannot tell a legitimate reissue from a duplicate, and it will eventually get one of them wrong.

### Retrying only what should be retried

Not every failure earns a retry. Some are temporary, and a controlled retry clears them. Others point at bad data or a compliance block, where retrying only burns cycles and delays the real fix.

| Retry these | Do not retry these |
|---|---|
| Provider timeout | Invalid bank account |
| Temporary network failure | Closed account |
| Provider rate limit | Unauthorized debit |
| Internal service unavailable | Failed payee validation |
| Delayed response | Compliance block |
| Temporary file transfer failure | Invalid address |
|  | Policy or claim no longer eligible |

For the retries that do run, the usual safety net applies: exponential backoff, retry limits, circuit breakers and dead-letter queues. And when a payment reaches the retry limit and still has not gone through, it should not keep spinning. It should move into exception review with enough context attached that whoever picks it up has something to work with.

### Compensating instead of replaying

When one step succeeds and a later step fails, the correct response is a compensating action, not replaying the whole transaction. Suppose an EFT provider accepts a payment but the ledger post fails. The fix is to retry the ledger post, and to raise an exception if it still will not go through. It is not to fire off another EFT and pay the claim twice. Saga-style recovery keeps these long, cross-system flows correct without pretending they complete in a single database transaction.

## What the model actually says

The numbers here are best treated as a scenario-based projection, not production measurements from a specific carrier. The model is falsifiable, and it can be run against real operational data.

Consider a mid-sized carrier processing one million payments monthly. At a 0.5% exception rate with 20% of those cases being duplicate-induced (clawbacks and reconciliation breaks from double payments), eliminating unsafe retries removes roughly 1,000 manual cases per month. At an estimated $50 per case in reconciliation effort, that is about $50,000 a month, or roughly $600,000 in annual expense, a figure a carrier can validate against its own operational data. These figures are illustrative projections based on typical volumes and handling costs. Actual results vary by carrier volume, failure rates and operational cost per case.

The limits deserve a plain accounting. Real provider behavior under idempotency is not uniform across rails, and it should be verified against each vendor's API documentation. Card processors typically support an explicit idempotency key on the authorization request. ACH originators often deduplicate on batch and trace records rather than a caller-supplied key. Check-print vendors may offer no request-level idempotency at all, forcing deduplication on the file or reference before submission. Because of that spread, near-zero is a floor to design toward, not a guarantee. The numbers also depend on the failure distributions in play, which shift by carrier, geography and product line. And correlated incidents, such as a provider outage or a bad batch file, arrive in bursts that stress queues very differently than independent failures do. Those are exactly the questions a prototype deployment has to answer.

None of this is free in an existing estate. Some legacy payment cores are so deeply entrenched that refactoring them for idempotency is a multi-year project, and the pragmatic short-term move is often to harden monitoring and manual reconciliation while the larger change is staged. Others run on vendor-provided platforms that do not expose these patterns at all, forcing teams to build idempotency wrappers around systems they do not fully control. The layered idempotency and identity model described here is the destination worth designing toward, not a weekend migration.

## What this means for actuaries

Duplicate payments are usually filed under operations, but they land squarely in actuarial territory. A blind retry that pays a claim twice inflates paid losses and loss adjustment expense until the clawback clears, and clawbacks do not always clear cleanly or quickly. In the interim, the data feeding a reserve review carries movement that has nothing to do with underlying claim severity. A paid triangle that jumps because the same claim went out twice, and then partly reverses weeks later when the clawback lands, is not describing the claim. It is describing the payment system. For anyone selecting development factors off paid data, that is noise dressed up as signal, and it is hard to see once it has been aggregated into a triangle.

The effect is usually small relative to total losses, which is exactly why it survives. A carrier is unlikely to notice a fraction of a percent of paid volume moving in and reversing out, so it rarely gets isolated and corrected. It simply widens the band of month-to-month variation the reserving actuary has to work through, and it is worse on short-tail lines, where a single large duplicate lands in a period before there is much genuine development to absorb it. The practical ask is modest: when a paid-loss movement does not reconcile against claim activity, payment-system artifacts belong on the list of suspects, alongside the usual coding and timing explanations.

The expense side is more direct. The illustrative figure above, on the order of $600,000 a year for the scenario carrier, is pure friction cost. It buys no indemnity and settles no claim. It is staff time spent chasing clawbacks and clearing reconciliation breaks the platform created itself. That gives operational risk something it usually lacks, a dollar figure. An actuary sizing an operational-risk provision, or reviewing the expense assumptions in a rate indication, has a defensible basis for the number once the carrier's own volume, exception rate and cost-per-case replace the illustrative inputs. The same figure reframes a payment-modernization business case. The benefit is no longer a vague promise of reliability but a recurring expense that comes off the books, in the terms finance and actuarial functions already use.

There is also a governance point that outlives this particular problem. As more pricing and reserving work leans on models fitted to transactional data, the integrity of the payment layer stops being purely an engineering concern and becomes a data-quality input to the models themselves. Duplicate-and-reversal pairs are precisely the kind of artifact that can plant a spurious relationship, for example between payment timing and apparent severity, in a data set an analyst assumes is clean. That gives the actuary a real stake in how payment systems are built and monitored, rather than leaving them to consume whatever those systems happen to emit. The question worth carrying into a conversation with a CFO or a technology lead is a plain one. How much of our paid-loss movement is real claim activity, and how much is our own plumbing?

## Closing thoughts

A timed-out submission is the moment a platform is most likely to move money twice. A carrier cannot retry its way out of it, and throttling retries does not fix it either. It simply trades duplicate payments for delayed ones. What works is treating every retry as safe by construction: idempotency at the business, API, provider and ledger layers, and a payment identity model that keeps intent and attempt distinct, so a legitimate reissue never reads as a duplicate.

Getting there does not require rebuilding the whole platform at once. The practical starting point is the area of highest exposure. Add the safeguards to the riskiest disbursements first, tie provider and bank references into the payment key, separate intent from attempt, and build outward from there.

For the actuary, the takeaway is narrower but worth holding onto. A duplicate payment is an operations headache, yes, but it is also a measurable operational-risk driver and a quiet source of contamination in the paid data that reserving and pricing depend on. Designed for as a normal part of the flow rather than a rare accident, the duplicates stop distorting the numbers, and stop being anyone's to clean up.

---

*Author's note: The architecture and idempotent-retry diagrams (Figures 1 and 2) are the author's own work. The volume, exception-rate and cost figures are illustrative projections intended to be validated against a carrier's own operational data, not measurements from any specific organization.*

*Nitin Garg is a software engineer with more than 20 years of experience building large-scale systems across multiple industries, including insurance.*
