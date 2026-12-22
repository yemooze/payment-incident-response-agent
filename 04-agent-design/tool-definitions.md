# Agent Tool Definitions

## 1. Purpose

Provide controlled access to operational and financial evidence through predefined, read-only application functions.

## 2. Tool Registry

| Tool                      | Input                           | Output                                         |
| ------------------------- | ------------------------------- | ---------------------------------------------- |
| get_provider_health       | Provider, time window           | Availability, latency, error rates and notices |
| get_payment_events        | Transaction ID                  | Ordered payment lifecycle events               |
| get_ledger_entries        | Transaction ID                  | Booked debits, credits and reversals           |
| get_blockchain_status     | Transfer reference              | Confirmation status and transfer details       |
| get_liquidity_position    | Provider, currency, timestamp   | Available liquidity and data freshness         |
| get_payout_status         | Provider, payout reference      | Latest payout status and confirmation          |
| search_support_tickets    | Incident window, corridor       | Related redacted complaints                    |
| calculate_customer_impact | Incident ID, evidence snapshot  | Customer cohorts, counts and monetary exposure |
| retrieve_runbook          | Failure category, payment stage | Applicable approved remediation procedures     |

## 3. Tool Contract Example

### get_payout_status

**Purpose:** Verify the latest available payout outcome.

**Permission:** Read-only

#### Input

```json
{
  "provider_id": "provider_e",
  "payout_reference": "PAY-001"
}
```

#### Response

```json
{
  "transaction_id": "TXN-001",
  "provider_id": "provider_e",
  "payout_reference": "PAY-001",
  "observed_status": "timeout",
  "beneficiary_credited": null,
  "finality": "unknown",
  "observed_at": "2026-12-10T10:05:00Z",
  "evidence_references": ["EVT-007"]
}
```

A null beneficiary credit value indicates that confirmation is unavailable.

## 4. Financial Calculation Tool

### calculate_customer_impact

**Purpose:** Calculate reproducible customer cohorts and financial exposure.

#### Example response

```json
{
  "incident_id": "INC-001",
  "transactions_investigated": 5,
  "affected_customers": 4,
  "unresolved_customers": 3,
  "recovered_customers": 1,
  "unaffected_customers": 1,
  "unresolved_payout_ngn_minor": 127500000,
  "unresolved_funding_usd_minor": 85000,
  "refund_eligibility": "undetermined",
  "unresolved_transaction_ids": ["TXN-001", "TXN-002", "TXN-004"]
}
```

Customer counts use distinct customer IDs.
Financial totals use unique payment obligations.
Amounts are aggregated separately by currency.

## 5. Tool Execution Flow

```mermaid
flowchart TD
    A[Model requests tool] --> B[Validate tool and arguments]
    B --> C{Authorized?}
    C -->|No| D[Deny and log request]
    C -->|Yes| E[Execute read-only function]
    E --> F[Validate response]
    F --> G[Redact sensitive fields]
    G --> H[Record tool activity]
    H --> I[Return structured evidence]

    classDef ai fill:#312E81,stroke:#818CF8,color:#FFFFFF
    classDef control fill:#78350F,stroke:#FBBF24,color:#FFFFFF
    classDef tool fill:#064E3B,stroke:#34D399,color:#FFFFFF

    class A,I ai
    class B,C,D,F,G,H control
    class E tool
```

## 6. Execution Controls

| Control               | Policy                                  |
| --------------------- | --------------------------------------- |
| Tool access           | Explicit allowlist                      |
| Data access           | Incident-scoped and read-only           |
| Input validation      | Enforced before execution               |
| Response validation   | Enforced before model access            |
| Investigation budget  | 15 calls per cycle                      |
| Investigation timeout | 120 seconds                             |
| Retry limit           | Two retries for transient read failures |
| Audit logging         | Record every attempted tool call        |

## 7. Error Handling

| Error            | Agent Response                                        |
| ---------------- | ----------------------------------------------------- |
| TOOL_UNAVAILABLE | Identify missing evidence and continue where possible |
| ACCESS_DENIED    | Stop the request and record the denial                |
| INVALID_INPUT    | Correct arguments within the investigation budget     |
| STALE_DATA       | Flag evidence freshness                               |
| NO_RECORD_FOUND  | Mark the outcome unknown                              |
| CONFLICTING_DATA | Escalate for human investigation                      |
| LIMIT_EXCEEDED   | Return partial findings                               |

## 8. MVP Implementation

Tools retrieve synthetic records from the local incident dataset.

Where the dataset lacks sufficient evidence, tools return an explicit unavailable or unknown response.
