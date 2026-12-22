# Human Review and Approval Workflow

## 1. Objective

Ensure every proposed intervention receives appropriate
verification, authorization and traceability before execution.

## 2. Approval Architecture

```mermaid
flowchart TD
    A[Agent Recommendation] --> B[Policy Validation]
    B --> C{Eligible for review?}

    C -->|No| D[Block and Record Reason]
    C -->|Yes| E[Incident Lead Review]

    E --> F{Decision}

    F -->|Reject| G[Record Rejection]
    F -->|Edit| H[Create New Version]
    H --> B

    F -->|Approve| I{Additional Approval Required?}

    I -->|Yes| J[Independent Approver]
    I -->|No| K[Validate Current Evidence]

    J -->|Approve| K
    J -->|Reject| G

    K --> L{Evidence Still Valid?}
    L -->|No| H
    L -->|Yes| M[Record Authorized Plan]

    M --> N[Audit Record]

    classDef ai fill:#312E81,stroke:#818CF8,color:#FFFFFF
    classDef rules fill:#164E63,stroke:#22D3EE,color:#FFFFFF
    classDef human fill:#78350F,stroke:#FBBF24,color:#FFFFFF
    classDef approved fill:#064E3B,stroke:#34D399,color:#FFFFFF
    classDef blocked fill:#7F1D1D,stroke:#F87171,color:#FFFFFF

    class A,H ai
    class B,C,I,K,L rules
    class E,F,J human
    class M,N approved
    class D,G blocked
```

## 3. Approval Requirements

| Proposed Action                | Required Approval                  |
| ------------------------------ | ---------------------------------- |
| Incident classification        | Incident Lead                      |
| Customer communication         | Incident Lead                      |
| Payment retry                  | Incident Lead + Payment Operations |
| Refund up to $500              | Incident Lead + Payment Operations |
| Refund above $500              | Incident Lead + Finance            |
| Aggregate refunds above $5,000 | Incident Lead + Finance Director   |
| Liquidity movement             | Treasury authorization             |
| Provider routing change        | Engineering + Payment Operations   |
| Compliance intervention        | Authorized Compliance Officer      |
| Incident closure               | Incident Lead                      |

Financial thresholds are illustrative and configurable.
Aggregate limits apply across the incident to prevent approval
threshold circumvention through transaction splitting.

The highest applicable approval requirement takes precedence.

## 4. Segregation of Duties

- The agent cannot approve its recommendations.
- Independent approvals require distinct authorized individuals.
- A reviewer who materially edits a financial proposal cannot
  serve as its independent approver.
- Approval permissions are validated against assigned roles.
- Financial eligibility checks cannot be bypassed through approval.

## 5. Proposal Lifecycle

| State                   | Description                       |
| ----------------------- | --------------------------------- |
| DRAFT                   | Recommendation generated          |
| BLOCKED                 | Mandatory validation failed       |
| PENDING_REVIEW          | Awaiting incident lead review     |
| PENDING_SECOND_APPROVAL | Additional authorization required |
| APPROVED                | Required approvals recorded       |
| REJECTED                | Proposal declined                 |
| SUPERSEDED              | A newer proposal version exists   |
| EXPIRED                 | Approval validity period elapsed  |

## 6. Approval Invalidation

Existing approvals become invalid when:

- Transaction status changes.
- New settlement evidence arrives.
- Customer cohort membership changes.
- Financial amounts change.
- The proposed action or message is edited.
- Applicable policy changes.
- The approval validity period expires.

Material changes require a new proposal version and review.

## 7. Audit Requirements

Record every recommendation, validation result and human
decision in an append-only audit history.

Each record includes:

- Incident and proposal identifiers.
- Proposal version.
- Evidence snapshot reference.
- Model and prompt versions.
- Policy and playbook versions.
- Reviewer identity and role.
- Decision and rationale.
- UTC timestamp.
- Previous and resulting state.

## 8. Example Approval Record

```json
{
  "incident_id": "INC-001",
  "proposal_id": "PROP-001",
  "proposal_version": 1,
  "transaction_id": "TXN-001",
  "action": "VERIFY_PAYOUT_STATUS",
  "playbook_id": "RB-005",
  "playbook_version": "1.0",
  "evidence_snapshot": "SNAP-001",
  "evidence_references": ["EVT-007", "EVT-011"],
  "model_version": "simulation-v1",
  "prompt_version": "1.0",
  "policy_version": "1.0",
  "reviewer_id": "USR-001",
  "reviewer_role": "INCIDENT_LEAD",
  "decision": "APPROVED",
  "rationale": "Verify payment finality before financial intervention",
  "previous_state": "PENDING_REVIEW",
  "resulting_state": "APPROVED",
  "financial_action_authorized": false,
  "timestamp": "2026-12-10T11:10:00Z"
}
```

## 9. Execution Boundary

The MVP concludes with an approved remediation plan and
recorded decision.

Future execution services must independently revalidate
authorization, transaction state, financial eligibility and
idempotency before performing any external action.
