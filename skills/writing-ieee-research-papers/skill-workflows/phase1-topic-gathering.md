# Phase 1: Topic & Context Gathering

## Overview
Duration: 5-10 minutes
User Actions: Answer 3 guided questions
Skill Output: Clear research direction, domain context, timeline awareness

## Process Flow

The skill asks three questions, one at a time, to understand:
1. The research topic (what you want to study)
2. The domain (which field/discipline)
3. The motivation (why this topic, deadline/venue?)

## Questions & Expected Responses

### Question 1: "What's your research topic?"

**Prompt:**
```
I'm ready to help you write a publication-quality IEEE research paper. 

To get started, tell me about your research topic. What's the main subject 
or problem area you want to explore? (This can be a sentence or two, or 
more detailed if you prefer)

Example: "Machine learning approaches to detect anomalies in cloud 
infrastructure" or "Blockchain-based authentication systems for IoT devices"
```

**What we're listening for:**
- General research area/problem
- Any specific technologies or methods mentioned
- Scope (narrow/focused vs. broad)
- Complexity level (established field vs. emerging area)

**Next Action:** After user responds, ask Question 2.

### Question 2: "What field or domain?"

**Prompt:**
```
Got it. Which field or domain does this fall under?

Options:
- Computer Science / AI / Machine Learning
- Cloud Computing / Infrastructure
- Cybersecurity / Network Security
- Internet of Things (IoT)
- Software Engineering / Systems Design
- Data Science / Big Data
- Other (please specify)

Or if it's interdisciplinary, list the primary and secondary fields.
```

**What we're listening for:**
- Academic discipline
- Industry vertical if applicable
- Interdisciplinary connections
- Specific conference/journal types likely interested

**Next Action:** After user responds, ask Question 3.

### Question 3: "Why this topic now?"

**Prompt:**
```
Understanding your motivation helps shape the paper. Why are you working 
on this topic now?

Options:
- Specific conference deadline or publication venue
- Job/career development
- Active research project
- Personal interest or passion
- Competition/challenge participation
- Other (please specify)

And if there's a deadline, when is it?
```

**What we're listening for:**
- Urgency level (flexible timeline vs. tight deadline)
- Publication venue constraints (specific IEEE conference/journal)
- Quality expectations (novel contribution vs. solid competent work)
- Time investment available

**Skill Actions After All Answers:**
- Summarize the topic, domain, and motivation
- Ask: "Is this accurate? Any clarifications?"
- Once confirmed, proceed to Phase 2

## Output

Topic profile saved internally:
```json
{
  "topic": "user's research topic",
  "domain": "field/discipline",
  "motivation": "reason for topic",
  "deadline": "date if applicable",
  "publication_venue": "if specified",
  "urgency": "low/medium/high",
  "complexity": "foundational/intermediate/cutting-edge"
}
```

## Next Phase
Once topic is confirmed, proceed to Phase 2: Approach Selection.
