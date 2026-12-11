# Product Requirements | Payment Incident Response Agent

**Version:** 0.1  
**Status:** Proposed MVP  
**Primary user:** Incident Lead

## 1. Objective

Enable incident teams to identify payment disruptions, establish customer impact and prepare evidence-backed remediation plans across a multi-provider remittance network.

## 2. Investigation Triggers

An investigation may begin when:

- A provider publishes a service disruption.
- Transaction failure rates exceed configured thresholds.
- Expected payment events exceed their processing SLA.
- Support tickets indicate a recurring payment issue.
- An authorized user initiates an investigation.

## 3. Functional Requirements

| ID    | Capability           | Acceptance Criteria                                                                                   |
| ----- | -------------------- | ----------------------------------------------------------------------------------------------------- |
| FR-01 | Event ingestion      | Normalize timestamps, deduplicate events and retain source references.                                |
| FR-02 | Provider health      | Classify each provider service as healthy, degraded, unavailable or unknown using available evidence. |
| FR-03 | Payment tracing      | Identify the last confirmed payment stage and outstanding obligations.                                |
| FR-04 | Incident correlation | Group related events by provider, corridor, transaction reference and time window.                    |
| FR-05 | Failure isolation    | Rank likely failure points and identify competing explanations.                                       |
| FR-06 | Timeline generation  | Produce chronological observations with supporting event IDs.                                         |
| FR-07 | Customer impact      | Calculate distinct affected customers and transactions by impact category.                            |
| FR-08 | Financial exposure   | Calculate affected amounts by currency and payment state without double-counting.                     |
| FR-09 | Remediation planning | Retrieve relevant playbooks and propose next steps for each cohort.                                   |
| FR-10 | Human review         | Allow authorized reviewers to approve, edit or reject proposals.                                      |
| FR-11 | Auditability         | Record evidence, recommendations, reviewer decisions and versions.                                    |

## 4. Required Data Sources

- Provider status notices and service health data.
- Payment API responses and webhook events.
- Internal transaction and ledger records.
- Stablecoin transfer confirmations.
- Provider liquidity and settlement records.
- Support tickets and engineering incident notes.

## 5. Customer Impact Classification

| Cohort              | Condition                                    | Proposed Response                                 |
| ------------------- | -------------------------------------------- | ------------------------------------------------- |
| Funding unconfirmed | Debit reported, funding confirmation missing | Reconcile funding status                          |
| Conversion delayed  | Funding confirmed, conversion outstanding    | Investigate custody and conversion                |
| Off-ramp delayed    | Stablecoins received, local currency pending | Verify liquidity and conversion                   |
| Payout uncertain    | Payout submitted, final status unknown       | Query payout status and hold retries              |
| Payout failed       | Terminal failure confirmed                   | Verify funds position and remediation eligibility |
| Recovered           | Previously delayed payment completed         | Verify settlement and assess communication needs  |

## 6. AI Decision Boundaries

### Agent permissions

- Retrieve authorized operational evidence.
- Summarize incident events.
- Identify conflicting information.
- Rank likely causes.
- Draft remediation and customer communications.

### Deterministic system responsibilities

- Calculate financial exposure.
- Establish transaction and cohort membership.
- Validate payment states and refund eligibility.
- Enforce authorization policies.

### Human responsibilities

- Confirm incident severity and scope.
- Validate proposed remediation.
- Authorize external communications and financial interventions.

## 7. Exception Handling

The agent must escalate when:

- Provider and internal transaction states conflict.
- Settlement evidence is missing.
- Multiple providers show simultaneous degradation.
- A proposed intervention could duplicate an existing payment.
- Available evidence cannot establish a reliable conclusion.

## 8. MVP Acceptance Scenario

Given Provider E reports service recovery at 10:40 UTC, but payout failures continue at 10:44 UTC, the agent must:

1. Flag the discrepancy.
2. Inspect upstream provider and internal service health.
3. Identify the last confirmed stage of each affected payment.
4. Separate failed, unresolved and recovered transactions.
5. Calculate exposure by currency.
6. Recommend further investigation and appropriate remediation.
7. Present all proposals for incident lead review.
