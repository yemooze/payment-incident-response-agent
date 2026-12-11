# System Architecture

## 1. Architecture Overview

The Payment Incident Response Agent operates as a read-only intelligence layer across a multi-provider remittance platform.

It correlates operational signals, reconstructs payment journeys and prepares evidence-backed recommendations for human review.

## 2. Payment Processing Architecture

Reference corridor: USD → USDC → NGN

```mermaid
flowchart TD
    U[Customer] --> O[Payment Orchestrator]

    O --> A[Provider A - Compliance]
    A -->|Approved| B[Provider B - Fiat On-Ramp]
    B --> C[Provider C - Custody and Conversion]
    C -->|USDC| D[Provider D - Off-Ramp]
    D -->|NGN| E[Provider E - Local Payout]
    E --> R[Beneficiary]

    O <--> L[Internal Ledger]
    O <--> T[Transaction Store]
    O <--> W[Webhook Service]

    classDef provider fill:#064E3B,stroke:#34D399,color:#FFFFFF
    classDef internal fill:#312E81,stroke:#818CF8,color:#FFFFFF
    classDef user fill:#374151,stroke:#9CA3AF,color:#FFFFFF

    class A,B,C,D,E provider
    class O,L,T,W internal
    class U,R user
```

The diagram represents logical payment dependencies. The orchestrator coordinates provider interactions and maintains transaction state throughout the payment lifecycle.

## 3. Incident Response Architecture

```mermaid
flowchart TD
    subgraph Sources[Operational Data Sources]
        A[Provider Status APIs]
        B[Payment Events]
        C[Ledger and Transactions]
        D[Support Tickets]
        E[Service Metrics]
    end

    subgraph Data[Data Processing]
        F[Ingestion and Validation]
        G[Normalized Event Store]
        H[Correlation Engine]
    end

    subgraph Intelligence[AI Investigation Layer]
        I[Agent Orchestrator]
        J[Foundation Model]
        K[Read-Only Tools]
        L[Runbook Retrieval]
    end

    subgraph Controls[Decision and Governance]
        M[Policy and Validation Engine]
        N[Incident Review Console]
        O[Incident Lead]
        P[Audit Log]
    end

    A --> F
    B --> F
    C --> F
    D --> F
    E --> F

    F --> G
    G --> H
    H --> I

    I <--> J
    I <--> K
    I <--> L
    K --> G

    I --> M
    M --> N
    N --> O
    O --> P
    O -->|Request revision| I

    classDef source fill:#064E3B,stroke:#34D399,color:#FFFFFF
    classDef processing fill:#164E63,stroke:#22D3EE,color:#FFFFFF
    classDef ai fill:#312E81,stroke:#818CF8,color:#FFFFFF
    classDef control fill:#78350F,stroke:#FBBF24,color:#FFFFFF

    class A,B,C,D,E source
    class F,G,H processing
    class I,J,K,L ai
    class M,N,O,P control
```

## 4. Core Components

| Component          | Responsibility                                         |
| ------------------ | ------------------------------------------------------ |
| Ingestion Service  | Collect, validate and normalize operational events     |
| Event Store        | Preserve source records and event history              |
| Correlation Engine | Associate events with incidents and payment references |
| Agent Orchestrator | Manage investigation state and tool selection          |
| Foundation Model   | Interpret evidence and generate structured findings    |
| Tool Registry      | Expose approved read-only investigation functions      |
| Retrieval Layer    | Retrieve relevant runbooks and historical resolutions  |
| Policy Engine      | Validate recommendations against operational controls  |
| Review Console     | Present findings for human verification                |
| Audit Log          | Record investigation activity and decisions            |

## 5. Provider Dependency Model

| Provider       | Expected State           | Failure Signal                           |
| -------------- | ------------------------ | ---------------------------------------- |
| A — Compliance | Screening completed      | API errors, screening backlog            |
| B — Funding    | Funds confirmed          | Debit without funding confirmation       |
| C — Custody    | USDC transfer confirmed  | Conversion delay, transfer pending       |
| D — Off-ramp   | NGN available for payout | Liquidity shortfall, conversion failure  |
| E — Payout     | Beneficiary credited     | Timeout, rejection, missing confirmation |

## 6. Architectural Principles

- Read-only access to payment infrastructure.
- Deterministic financial calculations.
- Evidence-backed AI recommendations.
- Explicit handling of incomplete and contradictory data.
- Human authorization for customer-facing and financial actions.
- Traceability across the complete payment lifecycle.

## 7. MVP Deployment

| Layer                 | Technology                      |
| --------------------- | ------------------------------- |
| Review console        | Streamlit                       |
| Application logic     | Python                          |
| Foundation model      | OpenAI API                      |
| Structured validation | Pydantic                        |
| Operational storage   | SQLite                          |
| Knowledge retrieval   | Local runbooks                  |
| Evaluation            | Python and synthetic test cases |

The prototype uses simulated provider integrations and synthetic financial records.
