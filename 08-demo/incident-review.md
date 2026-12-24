# Incident Investigation Report | INC-001

**Status:** Expected prototype output  
**Corridor:** USD → USDC → NGN  
**Investigation window:** 10:00–11:00 UTC  
**Review status:** Pending human verification

## 1. Executive Summary

Provider E reported elevated payout errors at 10:10 UTC
and announced recovery at 10:40 UTC.

A subsequent payout failure occurred at 10:44 UTC,
followed by a successful payout at 10:48 UTC.

Available evidence suggests possible residual degradation.
Root cause and sustained recovery remain unconfirmed.

## 2. Incident Timeline

| Time (UTC) | Observation                        | Evidence |
| ---------- | ---------------------------------- | -------- |
| 10:05      | First observed payout timeout      | EVT-007  |
| 10:10      | Provider E reports degradation     | EVT-008  |
| 10:15      | Payout rejection                   | EVT-009  |
| 10:18      | Additional payout timeout          | EVT-010  |
| 10:25      | Customer reports missing funds     | EVT-011  |
| 10:30      | Previously delayed payout succeeds | EVT-012  |
| 10:40      | Provider announces recovery        | EVT-013  |
| 10:44      | Further payout failure             | EVT-014  |
| 10:48      | Successful payout observed         | EVT-015  |

## 3. Provider Assessment

| Provider | Finding                          | Evidence                 |
| -------- | -------------------------------- | ------------------------ |
| A        | Screening completed              | EVT-001                  |
| B        | Funding confirmed                | EVT-002                  |
| C        | Stablecoin transfer confirmed    | EVT-004                  |
| D        | Receipt and conversion confirmed | EVT-005–006              |
| E        | Suspected residual degradation   | EVT-007–010, EVT-013–015 |

Upstream transaction records indicate successful processing.
Provider-wide availability requires additional verification.

## 4. Customer Impact

| Cohort     | Customers | Payout Value |
| ---------- | --------: | -----------: |
| Uncertain  |         1 |     ₦150,000 |
| Failed     |         2 |   ₦1,125,000 |
| Recovered  |         1 |     ₦225,000 |
| Unaffected |         1 |     ₦300,000 |
| Total      |         5 |   ₦1,800,000 |

## 5. Financial Exposure

| Metric                   |        Value |
| ------------------------ | -----------: |
| Affected customers       |            4 |
| Unresolved customers     |            3 |
| Unresolved payout value  |   ₦1,275,000 |
| Associated funding value |         $850 |
| Refund eligibility       | Undetermined |
| Authorized refunds       |           $0 |

## 6. Recommended Remediation

| Transaction | Recommendation                          | Playbook       |
| ----------- | --------------------------------------- | -------------- |
| TXN-001     | Verify payout finality and hold retries | RB-005         |
| TXN-002     | Reconcile funds and assess eligibility  | RB-006         |
| TXN-003     | Reconcile successful settlement         | RB-007         |
| TXN-004     | Investigate post-recovery failure       | RB-006, RB-009 |
| TXN-005     | No intervention required                | —              |

## 7. Outstanding Evidence

- Current beneficiary credit confirmations.
- Provider E service health and failure rates.
- Internal webhook processing health.
- Outstanding ledger entries and reversals.
- Provider D liquidity position.

## 8. Draft Customer Communication

We are currently investigating a delay affecting your
transfer. Our team is working with our payment partners
to confirm its status. Please avoid initiating another
transfer for the same payment while we investigate.

## 9. Human Review

- [ ] Validate incident findings.
- [ ] Verify affected customer cohorts.
- [ ] Confirm financial exposure.
- [ ] Review remediation recommendations.
- [ ] Approve customer communication.
- [ ] Record final decision and reviewer identity.

All recommendations remain pending human authorization.
