# Payment Incident Response Agent

When a payout provider reports recovery, the incident lead still needs to know which customers are waiting, which payments settled, and which cases need investigation.

This project brings provider notices/status, payment webhooks, and support tickets into one incident timeline. Each entry cites its source so the lead can verify what happened before approving customer outreach or financial remediation.

## How it works

1. Normalize source timestamps to UTC and remove duplicate webhook deliveries.
2. Assemble a timeline that preserves conflicting evidence.
3. Group payouts by observed outcome and identify the customers in each group.
4. Use AI to explain the evidence and draft next steps for the incident lead.

## Solution Architecture

```mermaid
flowchart TD
    A[Provider Notices] --> D[Event Ingestion and Normalization]
    B[Payment Webhooks] --> D
    C[Internal Tickets] --> D

    D --> E[Incident Timeline and Correlation]
    E --> F[Customer Impact Analysis]
    E --> G[Remediation Planning]

    F --> H[Incident Lead Review]
    G --> H

    H -->|Approved| I[Customer Communications]
    H -->|Approved| J[Refunds and Credits]
    H -->|Rejected or Edited| K[Revise Proposal]

    K --> H

    classDef source fill:#064E3B,stroke:#34D399,color:#FFFFFF
    classDef processing fill:#312E81,stroke:#818CF8,color:#FFFFFF
    classDef human fill:#78350F,stroke:#FBBF24,color:#FFFFFF
    classDef execution fill:#374151,stroke:#9CA3AF,color:#FFFFFF

    class A,B,C source
    class D,E,F,G,K processing
    class H human
    class I,J execution
```

## Who decides

Rules determine cohort membership from payment events. The AI drafts explanations and flags missing evidence. The incident lead verifies each proposal before any customer communication, retry, or refund.

## First demo

A provider reports recovery at 10:40 UTC. Four minutes later, a payout failure arrives. The demo asks which customers still need help and what evidence would justify the next action.

## Build status

Product scope defined. The next milestone is a synthetic incident dataset.
