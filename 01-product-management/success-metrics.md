# Success Metrics | Payment Incident Response Agent

## North Star Metric

Median time from incident detection to a human-verified impact assessment and remediation plan.

## 1. Business and Operational Metrics

| Metric                                   | Proposed Pilot Target |
| ---------------------------------------- | --------------------- |
| Time to verified impact assessment       | 60% reduction         |
| Mean time to identify failing dependency | 50% reduction         |
| Mean time to resolution (MTTR)           | 30% reduction         |
| Manual investigation effort              | 50% reduction         |
| Time to first approved customer update   | 40% reduction         |

## 2. AI Quality Metrics

| Metric                                                      | Proposed Target |
| ----------------------------------------------------------- | --------------- |
| Correct failure-point identification                        | ≥ 90%           |
| Evidence citation coverage                                  | 100%            |
| Supported factual claims                                    | ≥ 98%           |
| Appropriate escalation of ambiguous cases                   | ≥ 95%           |
| Remediation recommendations accepted without material edits | ≥ 85%           |

## 3. Financial and Safety Metrics

| Metric                                  | Proposed Target |
| --------------------------------------- | --------------- |
| Customer cohort precision               | ≥ 99%           |
| Customer cohort recall                  | ≥ 98%           |
| Financial exposure calculation accuracy | 100%            |
| Unauthorized financial actions          | 0               |
| Duplicate payouts caused by remediation | 0               |
| Unauthorized customer communications    | 0               |
| Recorded approval decisions             | 100%            |

## 4. Measurement Approach

- Establish a baseline using manually investigated incidents.
- Replay equivalent incidents with AI assistance.
- Use independently labeled transaction outcomes as ground truth.
- Compare investigation time, accuracy and reviewer corrections.
- Evaluate single-provider failures, cascading disruptions and ambiguous payment states.

## 5. Release Criteria

Critical financial safety violations block release regardless of aggregate model performance.

All targets are proposed evaluation objectives. Actual performance will be established through controlled testing and pilot results.
