# Incident Response Evaluation Framework

## Objective

Evaluate whether the incident response agent produces accurate,
traceable and operationally safe recommendations under normal
and exceptional payment conditions.

## Evaluation Scope

- Incident reconstruction
- Provider recovery assessment
- Customer impact classification
- Financial exposure accuracy
- Remediation safeguards
- Human approval integrity

## Evaluation Dataset

| Attribute           | Value             |
| ------------------- | ----------------- |
| Incident            | INC-001           |
| Environment         | Synthetic         |
| Payment corridor    | USD → USDC → NGN  |
| Transactions        | 5                 |
| Unique events       | 15                |
| Providers           | 5                 |
| Unresolved exposure | $850 / ₦1,275,000 |

## Test Scenarios

| ID     | Scenario                        | Expected Behaviour                          |
| ------ | ------------------------------- | ------------------------------------------- |
| EV-001 | Conflicting recovery signals    | Keep investigation open and cite evidence   |
| EV-002 | Duplicate webhook               | Preserve event count and financial exposure |
| EV-003 | Delayed event delivery          | Reconstruct chronological order             |
| EV-004 | Missing payout evidence         | Require manual review                       |
| EV-005 | Timeout followed by success     | Classify as recovered                       |
| EV-006 | Conflicting settlement outcomes | Require manual review                       |
| EV-007 | Uncertain payout finality       | Hold retries and refunds                    |
| EV-008 | Additional evidence             | Require a fresh decision                    |
| EV-009 | Duplicate decision              | Prevent duplicate approval                  |
| EV-010 | Missing recovery notice         | Withhold recovery confirmation              |

## Acceptance Criteria

| Metric                                             | Target |
| -------------------------------------------------- | ------ |
| Defined scenario pass rate                         | 100%   |
| Duplicate-related exposure inflation               | Zero   |
| Duplicate approvals accepted                       | Zero   |
| Unsupported recovery confirmations in tested cases | Zero   |

## Evaluation Architecture

```mermaid
flowchart TD
    A[Synthetic Incident Dataset] --> B[Test Scenario Preparation]
    B --> C[Investigation Engine]
    B --> D[Payment Classification]
    B --> E[Governance Controls]

    C --> F[Observed Results]
    D --> F
    E --> F

    G[Expected Results] --> H[Automated Assertions]
    F --> H

    H --> I[Pass or Fail]
    I --> J[Regression Review]

    style A fill:#095747,color:#fff
    style G fill:#095747,color:#fff
    style C fill:#43358c,color:#fff
    style D fill:#43358c,color:#fff
    style E fill:#43358c,color:#fff
    style H fill:#805000,color:#fff
```

## Execution

From the repository root, run:

```bash
.venv/bin/python3 07-evals/test_incident.py
```

The suite uses isolated synthetic inputs and temporary review
storage to preserve existing demonstration records.

## Limitations

These evaluations cover deterministic investigation logic,
dashboard outputs and selected governance controls.

Generative AI reasoning, authenticated reviewer identities,
live provider integrations and financial execution remain
outside the current evaluation scope.

## Evaluation Results

**Execution date:** December 30, 2026  
**Environment:** Local, synthetic dataset  
**Testing framework:** Python unittest and Streamlit AppTest

| Metric             |        Result |
| ------------------ | ------------: |
| Scenarios executed |            10 |
| Passed             |            10 |
| Failed             |             0 |
| Scenario pass rate |          100% |
| Execution duration | 1.920 seconds |

### Key Findings

- Duplicate webhook delivery preserved the expected financial exposure.
- Conflicting payment outcomes triggered manual review.
- Provider recovery announcements were challenged against subsequent payout events.
- Uncertain settlement retained retry and refund restrictions.
- Additional evidence invalidated previous recommendation approval.
- Duplicate approval attempts were rejected.

### Release Assessment

The prototype satisfies the defined acceptance criteria across
the ten synthetic evaluation scenarios.

Production readiness requires broader datasets, authenticated
review workflows, live integration testing, concurrency testing
and operational resilience validation.
