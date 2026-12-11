# Architecture Decision Records

**Status:** Proposed MVP architecture

## ADR-001 | Single-Agent Architecture

**Decision:** Use one investigation agent with specialized tools.

**Alternatives:** Multi-agent orchestration, rules-only automation.

**Rationale:** A single agent provides sufficient coordination for the initial investigation workflow while simplifying evaluation, context management and operational costs.

**Trade-off:** Complex investigations may eventually require parallel specialist workflows.

---

## ADR-002 | Hybrid AI and Deterministic Processing

**Decision:** Combine language-model reasoning with deterministic application logic.

| AI Responsibilities        | Deterministic Responsibilities |
| -------------------------- | ------------------------------ |
| Interpret provider notices | Validate event schemas         |
| Generate hypotheses        | Calculate failure rates        |
| Summarize incidents        | Determine cohort membership    |
| Explain customer impact    | Calculate financial exposure   |
| Draft recommendations      | Enforce authorization policies |

**Rationale:** Financial calculations and eligibility decisions require reproducible outcomes.

**Trade-off:** Additional application logic and validation are required.

---

## ADR-003 | Tool-Based Investigation

**Decision:** Expose payment information through scoped, read-only functions.

**Alternatives:** Direct database access, unrestricted API access.

**Rationale:** Structured tools limit data exposure, constrain agent permissions and support auditability.

**Trade-off:** Each integration requires a maintained contract.

---

## ADR-004 | Retrieval-Augmented Generation

**Decision:** Retrieve approved operational runbooks during remediation planning.

**Alternatives:** Model-only generation, fine-tuning.

**Rationale:** Operational procedures change frequently and require traceable references.

**Trade-off:** Recommendation quality depends on retrieval accuracy and document freshness.

The MVP uses structured local retrieval. Semantic retrieval may be introduced as the knowledge base grows.

---

## ADR-005 | Foundation Model Selection

**Decision:** Use a hosted foundation model through a configurable provider interface.

**Initial provider:** OpenAI.

**Selection criteria:**

- Structured output reliability
- Tool selection accuracy
- Evidence grounding
- Response latency
- Cost per investigation
- Data handling requirements

**Trade-off:** External model dependencies introduce availability, privacy and cost considerations.

Final model selection will follow comparative evaluation.

---

## ADR-006 | Investigation Memory

**Decision:** Maintain incident-scoped state in SQLite.

**Alternatives:** In-memory context, persistent vector memory.

**Rationale:** Structured state supports investigation replay, evidence tracking and review history.

**Trade-off:** Production deployment would require storage designed for higher concurrency and availability.

---

## ADR-007 | Human-in-the-Loop Governance

**Decision:** Require human verification of remediation proposals.

**Rationale:** Incorrect payment interventions can create financial loss, duplicate payouts and customer harm.

Approvals are associated with a specific proposal version and evidence snapshot. Material changes invalidate prior approvals.

**Trade-off:** Human review introduces additional resolution time.

---

## ADR-008 | Failure and Fallback Strategy

**Decision:** Preserve deterministic investigation capabilities during model unavailability.

The platform can continue to display:

- Provider health indicators
- Normalized event timelines
- Transaction states
- Customer impact calculations
- Financial exposure

AI-generated recommendations remain unavailable until service recovery.

**Rationale:** Incident response must remain usable during partial system failure.
