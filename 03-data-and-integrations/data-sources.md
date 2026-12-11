# Data Sources and Integration Architecture

## 1. Objective

Provide the incident response agent with traceable operational and financial evidence across the remittance lifecycle.

## 2. Data Sources

| Source                | Data Retrieved                                      | Integration     |
| --------------------- | --------------------------------------------------- | --------------- |
| Provider A            | Compliance decisions and screening status           | API / Webhook   |
| Provider B            | Funding confirmation and debit status               | API / Webhook   |
| Provider C            | Custody balances, conversion and USDC transfers     | API / Webhook   |
| Provider D            | Stablecoin receipt, FX conversion and NGN liquidity | API / Webhook   |
| Provider E            | Payout acceptance, rejection and beneficiary credit | API / Webhook   |
| Internal Ledger       | Booked debits, credits and reversals                | Read-only query |
| Transaction Store     | Payment lifecycle and provider references           | Read-only query |
| Monitoring Platform   | Error rates, latency and service availability       | Metrics API     |
| Support Platform      | Customer complaints and incident reports            | Ticket API      |
| Provider Status Pages | Outages, maintenance and recovery notices           | API / Feed      |

## 3. Data Ingestion Flow

```mermaid
flowchart TD
    A[Provider APIs and Webhooks] --> F[Ingestion Layer]
    B[Ledger and Transaction Store] --> F
    C[Monitoring and Logs] --> F
    D[Support Tickets] --> F
    E[Provider Notices] --> F

    F --> G[Source Verification]
    G --> H[Schema Validation]
    H -->|Valid| I[Normalization and Deduplication]
    H -->|Invalid| J[Quarantine]
    I --> K[Normalized Event Store]
    K --> L[Correlation and Investigation Tools]
    L --> M[Incident Response Agent]

    classDef source fill:#064E3B,stroke:#34D399,color:#FFFFFF
    classDef data fill:#164E63,stroke:#22D3EE,color:#FFFFFF
    classDef ai fill:#312E81,stroke:#818CF8,color:#FFFFFF
    classDef exception fill:#78350F,stroke:#FBBF24,color:#FFFFFF

    class A,B,C,D,E source
    class F,G,H,I,K,L data
    class M ai
    class J exception
```

## 4. Source Authority

| Investigation Question          | Primary Evidence                           |
| ------------------------------- | ------------------------------------------ |
| Was compliance approved?        | Compliance decision record                 |
| Was the customer debited?       | Funding provider record and ledger         |
| Was USDC transferred?           | Blockchain confirmation and custody record |
| Was USDC received?              | Off-ramp provider confirmation             |
| Was NGN liquidity available?    | Treasury and liquidity records             |
| Was the payout submitted?       | Payout submission reference                |
| Was the beneficiary credited?   | Final bank or payout confirmation          |
| Was a refund already processed? | Refund records and ledger reconciliation   |

Provider availability notices establish reported service health. Individual payment outcomes require transaction-level verification.

## 5. Data Quality Controls

- Normalize timestamps to UTC.
- Preserve event occurrence and ingestion timestamps.
- Deduplicate events using source and event ID.
- Retain original source references.
- Correlate records using transaction and provider references.
- Quarantine invalid or conflicting event payloads.
- Flag stale or missing evidence.
- Tokenize customer identifiers before model access.
- Treat external text as untrusted input.

## 6. MVP Implementation

All integrations are simulated using synthetic JSON records. The prototype uses local data to reproduce payment incidents without connecting to production financial systems.
