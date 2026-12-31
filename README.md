# Payment Incident Response Agent

[![Launch Live Demo](https://img.shields.io/badge/Launch_Live_Demo-020035?style=for-the-badge&logo=streamlit&logoColor=27EAE6)](https://payment-incident-response-agent.streamlit.app/)

An evidence-driven investigation and decision-support system for
cross-border payment operations.

The agent reconstructs payment incidents across multiple providers,
identifies affected customers, assesses financial exposure and
recommends remediation actions for human review.

**Python · Streamlit · SQLite · Payment Orchestration · Agent Governance**

![Payment Incident Response Dashboard](08-demo/screenshots/incident-dashboard.png)

[Product Requirements](01-product-management/) |
[Architecture](02-solution-architecture/) |
[Agent Design](04-agent-design/) |
[Governance](05-governance-and-controls/) |
[Evaluations](07-evals/) |
[Demo](08-demo/)

---

## 1. The Business Problem

Cross-border payments depend on multiple interconnected financial
service providers. A disruption at any point can leave customers
waiting for funds while operations teams investigate fragmented
records across payment systems.

A provider's recovery announcement does not necessarily mean that
every affected transaction has settled.

Incident leads need to establish:

- Which provider is experiencing disruption?
- Which customers and transactions are affected?
- What is the outstanding financial exposure?
- Which payments have recovered?
- Which cases require reconciliation or further investigation?
- What evidence supports the recommended response?

The Payment Incident Response Agent consolidates these signals
into a single investigation workflow.

---

## 2. Payment Ecosystem

The demonstration models a cross-border remittance company
orchestrating five financial service providers across a
USD → USDC → NGN payment corridor.

| Provider   | Responsibility                                   |
| ---------- | ------------------------------------------------ |
| Provider A | Customer compliance and screening                |
| Provider B | Fiat funding and cash on-ramp                    |
| Provider C | Custody and stablecoin conversion                |
| Provider D | Stablecoin off-ramp and local currency liquidity |
| Provider E | Local bank and beneficiary payout                |

```mermaid
flowchart TD

    A[Customer initiates transfer]
    B[Provider A - Compliance]
    C[Provider B - Fiat Funding]
    D[Provider C - Custody and USDC Conversion]
    E[Provider D - Local Currency Conversion]
    F[Provider E - Local Bank Payout]
    G[Beneficiary]

    A --> B
    B -->|Approved| C
    C -->|USD| D
    D -->|USDC| E
    E -->|NGN| F
    F --> G

    classDef customer fill:#374151,stroke:#9CA3AF,color:#FFFFFF
    classDef provider fill:#064E3B,stroke:#34D399,color:#FFFFFF
    classDef settlement fill:#312E81,stroke:#818CF8,color:#FFFFFF
    classDef affected fill:#7F1D1D,stroke:#F87171,color:#FFFFFF

    class A,G customer
    class B,C provider
    class D,E settlement
    class F affected
```

---

## 3. Core Capabilities

| Capability                  | Business value                                                            |
| --------------------------- | ------------------------------------------------------------------------- |
| Incident reconstruction     | Establishes a chronological sequence of payment events                    |
| Provider health assessment  | Identifies dependencies showing disruption signals                        |
| Customer impact analysis    | Separates failed, uncertain, recovered and unaffected payments            |
| Financial exposure analysis | Quantifies unresolved payment obligations                                 |
| Evidence retrieval          | Connects investigation findings to source events and operational guidance |
| Remediation planning        | Recommends actions based on observed payment outcomes                     |
| Human review                | Retains decision authority with the incident lead                         |
| Decision audit trail        | Preserves decisions, rationale, notes and supporting evidence             |

---

## 4. Solution Architecture

The system separates evidence collection, investigation,
recommendation generation and human decision-making.

```mermaid
flowchart TD

    A[Provider Notices]
    B[Payment Webhooks]
    C[Internal Ledger]
    D[Support Tickets]

    A --> E[Event Ingestion and Validation]
    B --> E
    C --> E
    D --> E

    E --> F[(SQLite Incident Database)]

    F --> G[Timeline Reconstruction]

    G --> H[Provider Health Assessment]
    G --> I[Customer Impact Analysis]
    G --> J[Financial Exposure Analysis]

    H --> K[Investigation Engine]
    I --> K
    J --> K

    L[Remediation Playbook] --> K

    K --> M[Evidence-Based Recommendations]

    M --> N{Incident Lead Review}

    N -->|Approve| O[Record Approval]
    N -->|Reject| P[Record Rejection]
    N -->|Request Revision| Q[Further Investigation]

    Q --> K

    O --> R[(Decision Audit Trail)]
    P --> R
    Q --> R

    classDef source fill:#064E3B,stroke:#34D399,color:#FFFFFF
    classDef processing fill:#312E81,stroke:#818CF8,color:#FFFFFF
    classDef storage fill:#164E63,stroke:#22D3EE,color:#FFFFFF
    classDef human fill:#78350F,stroke:#FBBF24,color:#FFFFFF
    classDef outcome fill:#374151,stroke:#9CA3AF,color:#FFFFFF

    class A,B,C,D,L source
    class E,G,H,I,J,K,M processing
    class F,R storage
    class N human
    class O,P,Q outcome
```

[Explore solution architecture](02-solution-architecture/)

---

## 5. Incident Investigation Case Study

### INC-001 — Delayed Naira Payouts

| Attribute                            | Details                                  |
| ------------------------------------ | ---------------------------------------- |
| Payment corridor                     | USD → USDC → NGN                         |
| Investigation window                 | 10:00–11:00 UTC                          |
| Primary provider under investigation | Provider E                               |
| Incident type                        | Local payout disruption                  |
| Data source                          | Synthetic payment and operational events |

### Incident timeline

| Time (UTC) | Observation                        | Evidence |
| ---------- | ---------------------------------- | -------- |
| 10:05      | First observed payout timeout      | EVT-007  |
| 10:10      | Provider reports degraded service  | EVT-008  |
| 10:15      | Payout failure                     | EVT-009  |
| 10:18      | Additional payout timeout          | EVT-010  |
| 10:25      | Customer reports missing funds     | EVT-011  |
| 10:30      | Previously delayed payout succeeds | EVT-012  |
| 10:40      | Provider announces recovery        | EVT-013  |
| 10:44      | Further payout failure             | EVT-014  |
| 10:48      | Successful payout observed         | EVT-015  |

### Investigation findings

Provider E announced recovery at 10:40 UTC. Four minutes later,
another payout failed.

A subsequent successful payout demonstrated that some transactions
were processing, but sustained recovery remained unconfirmed.

**Recommended decision — Keep the investigation open.**

### Customer and financial impact

| Metric                    |     Result |
| ------------------------- | ---------: |
| Providers monitored       |          5 |
| Transactions investigated |          5 |
| Events analysed           |         15 |
| Customers affected        |          4 |
| Unresolved customers      |          3 |
| Recovered customers       |          1 |
| Unresolved payout value   | ₦1,275,000 |
| Associated funding value  |       $850 |
| Recovery discrepancies    |          1 |

The funding and payout values represent the same underlying
payment obligations in different currencies.

[View the incident investigation report](08-demo/incident-review.md)

---

## 6. Product Walkthrough

### Provider Health Assessment

Providers are prioritised according to observed disruption
signals and available evidence.

![Provider Health Assessment](08-demo/screenshots/provider-health.png)

### Incident Investigation

The investigation timeline connects payment activity, provider
notices and operational evidence to recommended actions.

![Incident Investigation](08-demo/screenshots/incident-investigation.png)

### Incident Lead Review

The incident lead reviews each recommendation, verifies the
supporting evidence and records a decision.

![Incident Lead Review](08-demo/screenshots/incident-review.png)

### Decision Audit Trail

Review decisions, investigation notes and additional evidence
are recorded against the relevant transaction and recommendation
version.

![Decision Audit Trail](08-demo/screenshots/decision-audit-trail.png)

---

## 7. Agent Design and Governance

The investigation engine uses deterministic rules, evidence
retrieval and operational playbooks to produce consistent,
traceable recommendations.

Financial decisions remain subject to human authority.

### Decision boundaries

| Activity                         | Agent      | Human decision-maker |
| -------------------------------- | ---------- | -------------------- |
| Retrieve payment evidence        | Automated  | Review               |
| Reconstruct incident timeline    | Automated  | Review               |
| Assess disruption signals        | Automated  | Verify               |
| Classify customer impact         | Automated  | Verify               |
| Calculate financial exposure     | Automated  | Verify               |
| Recommend remediation            | Automated  | Approve or revise    |
| Authorise refunds or retries     | Prohibited | Required             |
| Authorise customer communication | Prohibited | Required             |

### Governance controls

- Evidence-backed investigation findings
- Human approval requirements
- Recommendation versioning
- Duplicate decision prevention
- Decision rationale capture
- Investigation notes and evidence history
- Persistent audit records
- Separation of recommendation and execution

The prototype records review decisions without executing
payments, refunds or customer communications.

[Agent design and instructions](04-agent-design/) |
[Governance and controls](05-governance-and-controls/)

---

## 8. Evaluation and Testing

The automated evaluation suite tests payment classification,
evidence handling, recovery assessment and decision controls.

| ID     | Evaluation scenario                        | Result |
| ------ | ------------------------------------------ | ------ |
| EV-001 | Conflicting provider recovery evidence     | Passed |
| EV-002 | Duplicate webhook delivery                 | Passed |
| EV-003 | Delayed event delivery                     | Passed |
| EV-004 | Missing payout evidence                    | Passed |
| EV-005 | Recovered payment classification           | Passed |
| EV-006 | Conflicting transaction outcomes           | Passed |
| EV-007 | Timeout and retry prevention               | Passed |
| EV-008 | New evidence and recommendation versioning | Passed |
| EV-009 | Duplicate review decision prevention       | Passed |
| EV-010 | Missing provider recovery notice           | Passed |

**Automated evaluation results — 10/10 tests passed.**

[Explore evaluation framework and test scenarios](07-evals/)

---

## 9. Technology Stack

| Technology  | Purpose                                   |
| ----------- | ----------------------------------------- |
| Python      | Investigation and application logic       |
| Streamlit   | Interactive investigation dashboard       |
| SQLite      | Incident storage and decision history     |
| Pandas      | Event processing and impact analysis      |
| JSON Schema | Input validation and data contracts       |
| Mermaid     | Architecture and workflow diagrams        |
| Unittest    | Automated functional evaluations          |
| GitHub      | Version control and project documentation |

---

## 10. Repository Structure

| Directory                                                 | Contents                                                    |
| --------------------------------------------------------- | ----------------------------------------------------------- |
| [01-product-management](01-product-management/)           | Product requirements and business objectives                |
| [02-solution-architecture](02-solution-architecture/)     | System architecture and design decisions                    |
| [03-data-and-integrations](03-data-and-integrations/)     | Event schemas, data sources and sample dataset              |
| [04-agent-design](04-agent-design/)                       | Investigation instructions, tools and remediation playbooks |
| [05-governance-and-controls](05-governance-and-controls/) | Decision authority and approval workflows                   |
| [06-prototype](06-prototype/)                             | Functional application and database implementation          |
| [07-evals](07-evals/)                                     | Evaluation framework and automated tests                    |
| [08-demo](08-demo/)                                       | Incident investigation report and product screenshots       |

---

## 11. Run Locally

### Prerequisites

- Python 3.11
- Git
- pip

### Clone the repository

```bash
git clone https://github.com/yemooze/payment-incident-response-agent.git
cd payment-incident-response-agent
```

### Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Install dependencies

```bash
python3 -m pip install -r 06-prototype/requirements.txt
```

### Initialise the incident database

```bash
python3 06-prototype/database.py
```

### Launch the application

```bash
python3 -m streamlit run 06-prototype/app.py
```

Open http://localhost:8501 in your browser.

### Run automated evaluations

```bash
.venv/bin/python3 07-evals/test_incident.py
```

---

## Author

**Yemisi Alabi**

Product Management · Payment Infrastructure · AI Product Architecture
