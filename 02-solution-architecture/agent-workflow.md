# Agent Investigation Workflow

## 1. Agent Objective

Investigate payment disruptions, identify likely failure points, establish customer impact and recommend appropriate remediation.

## 2. Investigation Flow

```mermaid
flowchart TD
    A[Incident Trigger] --> B[Create Investigation Context]
    B --> C[Retrieve Operational Evidence]
    C --> D[Assess Provider Health]
    D --> E[Trace Payment Dependencies]
    E --> F[Identify Failure Hypotheses]

    F --> G{Evidence sufficient?}

    G -->|No| H{Further checks available?}
    H -->|Yes| C
    H -->|No| I[Escalate Uncertainty]

    G -->|Yes| J[Calculate Customer Impact]
    J --> K[Retrieve Remediation Playbook]
    K --> L[Generate Recommendations]
    L --> M[Validate Findings]
    M --> N[Incident Lead Review]

    I --> N

    N --> O{Decision}
    O -->|Approve| P[Record Approved Plan]
    O -->|Revise| Q[Update Investigation]
    O -->|Reject| R[Record Rejection]

    Q --> C

    classDef agent fill:#312E81,stroke:#818CF8,color:#FFFFFF
    classDef rules fill:#164E63,stroke:#22D3EE,color:#FFFFFF
    classDef human fill:#78350F,stroke:#FBBF24,color:#FFFFFF
    classDef outcome fill:#064E3B,stroke:#34D399,color:#FFFFFF

    class B,C,D,E,F,K,L,Q agent
    class G,H,J,M rules
    class I,N,O human
    class P,R outcome
```

## 3. Investigation Tools

| Tool                      | Purpose                                            |
| ------------------------- | -------------------------------------------------- |
| get_provider_health       | Retrieve provider availability and service metrics |
| get_payment_events        | Retrieve transaction lifecycle events              |
| get_ledger_entries        | Verify booked financial movements                  |
| get_blockchain_status     | Retrieve stablecoin transfer confirmations         |
| get_liquidity_position    | Check available off-ramp liquidity                 |
| get_payout_status         | Verify beneficiary payout status                   |
| search_support_tickets    | Identify related customer complaints               |
| calculate_customer_impact | Execute deterministic cohort calculations          |
| retrieve_runbook          | Retrieve approved remediation procedures           |

All tools operate within authorized read-only scopes.

## 4. Investigation State

Each investigation maintains:

- Incident ID
- Investigation window
- Affected payment corridor
- Suspected providers
- Transaction references
- Evidence references
- Active hypotheses
- Completed tool calls
- Unresolved questions
- Recommended actions
- Review status

## 5. Failure Classification

| Classification | Interpretation                                |
| -------------- | --------------------------------------------- |
| Confirmed      | Direct evidence establishes the failure       |
| Probable       | Multiple signals support a likely explanation |
| Inconclusive   | Available evidence cannot establish the cause |
| Conflicting    | Authoritative sources disagree                |

## 6. Investigation Limits

The MVP applies configurable investigation limits.

| Control                            | Initial Limit                              |
| ---------------------------------- | ------------------------------------------ |
| Tool calls per investigation cycle | 15                                         |
| Investigation duration             | 120 seconds                                |
| Retries per unsuccessful read      | 2                                          |
| Identical tool requests            | Deduplicated within each evidence snapshot |

When limits are reached, the agent returns partial findings and escalates unresolved questions.

## 7. Expected Output

Every investigation produces:

- Incident summary and severity recommendation
- Evidence-backed timeline
- Provider health assessment
- Ranked failure hypotheses
- Affected customer cohorts
- Financial exposure by currency
- Recommended remediation
- Outstanding verification requirements
- Evidence references

## 8. Example Investigation

### Incident

Provider E reports recovery while payout confirmations remain delayed.

### Investigation

1. Compare payout failure rates against historical baselines.
2. Verify funding and compliance completion.
3. Confirm stablecoin settlement with Provider C.
4. Verify conversion and liquidity with Provider D.
5. Check payout submission references with Provider E.
6. Inspect internal webhook delivery health.
7. Reconcile provider responses against ledger entries.

### Decision Logic

| Finding                               | Recommendation                             |
| ------------------------------------- | ------------------------------------------ |
| Provider E confirms successful payout | Reconcile internal transaction state       |
| Provider E confirms terminal failure  | Validate retry or refund eligibility       |
| Provider D has insufficient liquidity | Escalate to Treasury                       |
| Internal webhook delivery failed      | Escalate to Engineering for event recovery |
| Payout status remains unknown         | Hold financial intervention and escalate   |

### Completion Condition

The investigation ends when the incident lead receives a validated recommendation or an explicit explanation of unresolved uncertainty.
