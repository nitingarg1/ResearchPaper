# Prompt A1 — SDD (reviewed baseline brief)

Generate the premium-payment microservice strictly per the approved baseline.

SPEC: states {Received,Validated,Applied,Confirmed,Rejected}. Behavior: validate
policy; apply payment once; emit payment-confirmed. AUDIT: every transaction writes
{txn_id, policy_id, amount, actor, timestamp}. IDEMPOTENCY: a repeated payment with
same txn_id MUST NOT double-apply (Validated→Confirmed).
HLD: upstream policy-service; downstream event-bus; ClusterIP service.
LLD: state machine above; data contract = audit fields; reject invalid policy.

Generate code that conforms to every clause. Do not add behavior outside the spec.
