import json
import sqlite3

from pathlib import Path
from datetime import datetime

import pandas as pd
import streamlit as st

from jsonschema import Draft202012Validator, FormatChecker
from database import load_incident
from reviews import review, follow_up, audit_log

# Application configuration

st.set_page_config(
    page_title="Payment Incident Response Agent",
    page_icon="🔎",
    layout="wide"
)
# Define project file paths

# Define project file paths

ROOT = Path(__file__).resolve().parents[1]

SCHEMA_PATH = (
    ROOT
    / "03-data-and-integrations"
    / "event-schema.json"
)


# Retrieve incident from SQLite

INCIDENT_ID = "INC-001"

try:
    incident = load_incident(INCIDENT_ID)

except sqlite3.Error:
    st.error(
        "Unable to access the incident database. "
        "Verify the database connection and initialization."
    )
    st.stop()

except ValueError as error:
    st.error(f"Unable to load incident: {error}")
    st.stop()
# Validate incident events

with SCHEMA_PATH.open(encoding="utf-8") as file:
    schema = json.load(file)

validator = Draft202012Validator(
    schema,
    format_checker=FormatChecker()
)

for event in incident["events"]:
    errors = list(validator.iter_errors(event))

    if errors:
        st.error(
            f"Validation failed for "
            f"{event.get('event_id', 'Unknown event')}: "
            f"{errors[0].message}"
        )
        st.stop()

# Classify payment outcomes

def classify_payment(transaction, events):

    payment_events = [
        event for event in events
        if event.get("transaction_id")
        == transaction["transaction_id"]
        and event["event_type"] == "payout"
        and event.get("provider_reference")
        == transaction["payout_reference"]
    ]

    payment_events.sort(
        key=lambda event: datetime.fromisoformat(
            event["occurred_at"].replace("Z", "+00:00")
        )
    )

    statuses = [
        event["status"] for event in payment_events
    ]

    if not statuses:
        return "Requires Review"

    if statuses[-1] != transaction["payout_status"]:
        return "Requires Review"

    if "successful" in statuses and "failed" in statuses:
        return "Requires Review"

    if statuses[-1] == "successful":
        if "timeout" in statuses:
            return "Recovered"

        return "Unaffected"

    if statuses[-1] == "failed":
        return "Failed"

    return "Uncertain"

# Build payment analysis table

payment_records = []

for transaction in incident["transactions"]:

    impact = classify_payment(
        transaction,
        incident["events"]
    )

    payment_records.append({
        "Transaction ID": transaction["transaction_id"],
        "Customer ID": transaction["customer_id"],
        "Funding USD Minor": transaction["funding_usd_minor"],
        "Payout NGN Minor": transaction["payout_ngn_minor"],
        "Payout Status": transaction["payout_status"],
        "Impact": impact
    })

payments = pd.DataFrame(payment_records)

# Calculate customer impact

affected = payments[
    payments["Impact"].isin([
        "Failed",
        "Uncertain",
        "Recovered"
    ])
]

unresolved = payments[
    payments["Impact"].isin([
        "Failed",
        "Uncertain"
    ])
]

recovered = payments[
    payments["Impact"] == "Recovered"
]

requires_review = payments[
    payments["Impact"] == "Requires Review"
]

# Calculate financial exposure

exposure_ngn = unresolved["Payout NGN Minor"].sum() / 100

exposure_usd = unresolved["Funding USD Minor"].sum() / 100

# Build incident timeline

timeline = pd.DataFrame(
    incident["events"]
).drop_duplicates()

for field in ["occurred_at", "received_at"]:

    timeline[field] = pd.to_datetime(
        timeline[field],
        utc=True,
        format="ISO8601"
    )

timeline = timeline.sort_values("occurred_at")

timeline["Delay (seconds)"] = (
    timeline["received_at"] - timeline["occurred_at"]
).dt.total_seconds()

# Define payment provider responsibilities

providers = {
    "provider_a": "Compliance",
    "provider_b": "Fiat Funding",
    "provider_c": "Custody and Conversion",
    "provider_d": "Off-Ramp and Liquidity",
    "provider_e": "Local Payout"
}

# Analyze provider activity

provider_records = []

for source, responsibility in providers.items():

    records = timeline[
        timeline["source"] == source
    ]

    issues = records[
        records["status"].isin([
            "failed",
            "timeout",
            "degraded",
            "unavailable"
        ])
    ]

    if records.empty:
        assessment = "Insufficient evidence"

    elif not issues.empty:
        assessment = "Disruption observed"

    else:
        assessment = "No observed errors"

    provider_records.append({
        "Provider": source.replace("_", " ").title(),
        "Responsibility": responsibility,
        "Total Events": len(records),
        "Disruption Signals": len(issues),
        "Assessment": assessment
    })

provider_health = pd.DataFrame(provider_records)

# Detect disruptions after reported recovery

recovery_conflicts = []

for source in providers:

    records = timeline[
        timeline["source"] == source
    ]

    notices = records[
        records["event_type"] == "provider_notice"
    ]

    if not notices.empty:

        latest_notice = notices.iloc[-1]

        if latest_notice["status"] == "recovered":

            subsequent_failures = records[
                (records["event_type"] == "payout")
                & (records["status"].isin([
                    "failed",
                    "timeout"
                ]))
                & (
                    records["occurred_at"]
                    > latest_notice["occurred_at"]
                )
            ]

            for _, failure in subsequent_failures.iterrows():

                recovery_conflicts.append({
                    "Provider": source.replace("_", " ").title(),
                    "Recovery Notice": latest_notice["event_id"],
                    "Recovery Time": latest_notice["occurred_at"],
                    "Failure Event": failure["event_id"],
                    "Failure Time": failure["occurred_at"],
                    "Transaction": failure["transaction_id"]
                })

# Application header

st.title("Payment Incident Response Agent")
st.caption(
    f"Incident: {incident['incident_id']} | "
    "Data source: SQLite | "
    "Access: Read-only | "
    "Environment: Synthetic"
)

st.caption(
    "Cross-border payment investigation and remediation"
)

st.divider()

st.subheader("Incident Investigation Console")

# Display incident information

st.success("Incident data loaded and events validated.")

st.subheader(
    f"{incident['incident_id']} | {incident['title']}"
)

st.write(
    f"**Payment Corridor:** {incident['corridor']}"
)

st.write(
    f"**Environment:** {incident['environment'].title()}"
)

st.write(
    f"**Investigation Start:** "
    f"{incident['investigation_window']['start']}"
)

st.write(
    f"**Investigation End:** "
    f"{incident['investigation_window']['end']}"
)

st.divider()

# Display initial metrics

col1, col2 = st.columns(2)

col1.metric(
    "Transactions Investigated",
    len(incident["transactions"])
)

col2.metric(
    "Evidence Events",
    len(incident["events"])
)
# Customer impact dashboard

st.divider()

st.subheader("Customer Impact")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Affected Customers",
    affected["Customer ID"].nunique()
)

col2.metric(
    "Unresolved Customers",
    unresolved["Customer ID"].nunique()
)

col3.metric(
    "Recovered Customers",
    recovered["Customer ID"].nunique()
)

col4.metric(
    "Requires Review",
    requires_review["Customer ID"].nunique()
)

# Financial exposure dashboard

st.divider()

st.subheader("Financial Exposure")

col1, col2 = st.columns(2)

col1.metric(
    "Unresolved Payout Value",
    f"₦{exposure_ngn:,.2f}"
)

col2.metric(
    "Associated Funding Value",
    f"${exposure_usd:,.2f}"
)

st.caption(
    "Refund eligibility requires independent financial reconciliation."
)

if not requires_review.empty:
    st.warning(
        "Transactions requiring additional verification "
        "are excluded from exposure totals."
    )
    
    # Provider health dashboard

st.divider()

st.subheader("Provider Health Assessment")

st.caption(
    "Operational signals across payment dependencies"
)

col1, col2, col3 = st.columns(3)

col1.metric(
    "Providers Monitored",
    len(provider_health)
)

col2.metric(
    "Providers With Disruption Signals",
    len(
        provider_health[
            provider_health["Assessment"]
            == "Disruption observed"
        ]
    )
)

col3.metric(
    "Recovery Discrepancies",
    len(recovery_conflicts)
)

st.dataframe(
    provider_health,
    width="stretch",
    hide_index=True
)

st.caption(
    "Assessments reflect available incident evidence. "
    "Provider-wide availability requires service-level metrics."
)

# Display recovery discrepancies

if recovery_conflicts:

    st.warning(
        "Payment disruptions detected after reported "
        "provider recovery. Further investigation required."
    )

    st.dataframe(
        pd.DataFrame(recovery_conflicts),
        width="stretch",
        hide_index=True
    )

    # Interactive incident timeline

st.divider()

st.subheader("Incident Timeline")

st.caption(
    "Chronological reconstruction of operational events"
)

selected_sources = st.multiselect(
    "Filter by data source",
    options=sorted(timeline["source"].unique())
)

filtered_timeline = timeline.copy()

if selected_sources:

    filtered_timeline = timeline[
        timeline["source"].isin(selected_sources)
    ]

st.dataframe(
    filtered_timeline[[
        "event_id",
        "occurred_at",
        "received_at",
        "Delay (seconds)",
        "source",
        "event_type",
        "transaction_id",
        "status",
        "message"
    ]].rename(columns={
        "event_id": "Event ID",
        "occurred_at": "Occurred At",
        "received_at": "Received At",
        "source": "Source",
        "event_type": "Event Type",
        "transaction_id": "Transaction",
        "status": "Status",
        "message": "Details"
    }),
    width="stretch",
    hide_index=True
)

st.caption(
    f"Displaying {len(filtered_timeline)} "
    f"of {len(timeline)} events."
)

# Identify delayed event delivery

DELIVERY_THRESHOLD_SECONDS = 60

delayed_events = timeline[
    timeline["Delay (seconds)"]
    > DELIVERY_THRESHOLD_SECONDS
]

if not delayed_events.empty:

    st.warning(
        f"{len(delayed_events)} event(s) exceeded "
        "the configured delivery threshold."
    )

    st.dataframe(
        delayed_events[[
            "event_id",
            "source",
            "transaction_id",
            "Delay (seconds)"
        ]],
        width="stretch",
        hide_index=True
    )
    
    # Interactive data explorer

st.divider()

# Define remediation recommendations

actions = {

    ("Uncertain", "timeout"): (
        "RB-005",
        "Payment Operations",
        "Check beneficiary credit and reconcile settlement. "
        "Hold retries and refunds."
    ),

    ("Failed", "failed"): (
        "RB-006",
        "Payment Operations",
        "Verify final status, funds location and prior "
        "attempts before proposing a retry or refund."
    ),

    ("Recovered", "successful"): (
        "RB-007",
        "Reconciliation Operations",
        "Confirm beneficiary credit and reconcile balances. "
        "Do not retry."
    ),
}


# Generate transaction-specific recommendations

drafts = []

for payment in payment_records:

    impact = payment["Impact"]

    # Exclude unaffected transactions

    if impact == "Unaffected":
        continue

    # Match payment outcome to remediation rules

    rule, owner, action = actions.get(
        (impact, payment["Payout Status"]),

        (
            "Manual review",
            "Incident Lead",
            "Resolve missing or conflicting evidence. "
            "Hold financial action."
        )
    )

    # Prepare remediation record

    drafts.append({
        "Transaction": payment["Transaction ID"],
        "Customer": payment["Customer ID"],
        "Impact": impact,
        "Runbook": rule,
        "Owner": owner,
        "Next step": action
    })


# Display remediation recommendations

st.subheader("Remediation Recommendations")

st.caption(
    "Rules-based recommendations derived from payment "
    "outcomes and internal remediation playbooks."
)

st.warning(
    "Draft recommendations only. Incident lead verification "
    "is required before customer communication or "
    "financial intervention."
)

if drafts:

    remediation_table = pd.DataFrame(drafts)

    st.metric(
        "Transactions requiring review",
        len(drafts)
    )

    st.dataframe(
        remediation_table,
        width="stretch",
        hide_index=True
    )

else:

    st.success(
        "No transactions currently require intervention."
    )

st.divider()

# Human verification and approval

st.subheader("Incident Lead Review")

st.caption(
    "Review individual remediation proposals "
    "and record your decision."
)

st.info(
    "Demo mode. Approval records a review decision only. "
    "No payments, refunds or messages are executed."
)

if drafts:

    # Select the transaction for review

    selected_txn = st.selectbox(
        "Select transaction",
        [d["Transaction"] for d in drafts]
    )

    selected_draft = next(
        d for d in drafts
        if d["Transaction"] == selected_txn
    )
    # Load the latest recommendation version

    original = selected_draft

    selected_draft, updates = follow_up(
        incident,
        original
    )
    # Display recommendation details

    st.write(
        "**Customer:**",
        selected_draft["Customer"]
    )

    st.write(
        "**Impact:**",
        selected_draft["Impact"]
    )

    st.write(
        "**Responsible team:**",
        selected_draft["Owner"]
    )

    st.write(
        "**Runbook:**",
        selected_draft["Runbook"]
    )

    st.write(
        "**Recommended action:**",
        selected_draft["Next step"]
    )

    # Retrieve decision history

    version, history = review(
        incident,
        selected_draft
    )

    current = next(
        (
            row for row in history
            if row["version"] == version
        ),
        None
    )

    st.caption(
        f"Recommendation version: {version[:12]}"
    )

    # Display the current review status

    if current:

        st.info(
            f"Decision recorded: {current['decision']} "
            f"by {current['reviewer']}"
        )

        st.write(
            "**Decision rationale:**",
            current["note"]
        )

    else:

        st.warning("Pending incident lead review")

        # Capture the human decision

        with st.form(
            key=f"review_{version}"
        ):

            reviewer = st.text_input(
                "Reviewer name"
            )

            decision = st.selectbox(
                "Decision",
                [
                    "Select a decision",
                    "Approve plan",
                    "Reject",
                    "Request revision"
                ]
            )

            note = st.text_area(
                "Decision rationale"
            )

            submitted = st.form_submit_button(
                "Record Decision"
            )

            if submitted:

                try:

                    review(
                        incident,
                        selected_draft,
                        decision,
                        reviewer,
                        note
                    )

                except ValueError as error:

                    st.error(str(error))

                except sqlite3.IntegrityError:

                    st.error(
                        "A decision already exists "
                        "for this version."
                    )

                else:

                    st.rerun()

    # Display the decision audit trail

    # Investigation update controls

    st.divider()

    st.subheader("Investigation Updates")

    st.caption(
        "Notes preserve the current decision. "
        "New evidence and revisions reopen review."
    )

    for kind, label in [

        ("Note", "Add Investigation Note"),

        ("Evidence", "Submit New Evidence"),

        ("Revision", "Revise Recommendation")

    ]:

        with st.expander("＋ " + label):

            with st.form(
                f"{kind}_{version}_{len(updates)}"
            ):

                author = st.text_input(
                    "Your name"
                )

                detail = st.text_area(
                    label,

                    value=(
                        selected_draft["Next step"]
                        if kind == "Revision"
                        else ""
                    ),

                    help=(
                        "Include the evidence reference "
                        "and a summary of your findings."
                        if kind == "Evidence"
                        else None
                    )
                )

                if st.form_submit_button(
                    "Save " + kind.lower()
                ):

                    try:

                        follow_up(
                            incident,
                            original,
                            (
                                kind,
                                author,
                                detail,
                                selected_draft.get(
                                    "Update ID"
                                )
                            )
                        )

                    except ValueError as error:

                        st.error(str(error))

                    else:

                        st.rerun()


    # Consolidated decision audit trail

    st.divider()

    st.subheader("Decision Audit Trail")

    scope = st.radio(
        "Show history",
        [
            "Selected transaction",
            "All incident activity"
        ],
        horizontal=True
    )

    records = audit_log(
        incident["incident_id"],

        selected_txn
        if scope == "Selected transaction"
        else None
    )

    if records:

        st.dataframe(
            records,
            hide_index=True
        )

    else:

        st.info("No activity yet.")

else:

    st.info(
        "No recommendations awaiting review."
    )

st.divider()
st.subheader("Data Explorer")

tab1, tab2, tab3, tab4 = st.tabs([
    "Transactions",
    "Event Records",
    "Event Schema",
    "Raw Dataset"
])

with tab1:

    display_payments = payments.copy()

    display_payments["Funding USD"] = (
        display_payments["Funding USD Minor"]
        .map(lambda amount: f"${amount / 100:,.2f}")
    )

    display_payments["Payout NGN"] = (
        display_payments["Payout NGN Minor"]
        .map(lambda amount: f"₦{amount / 100:,.2f}")
    )

    st.dataframe(
        display_payments[[
            "Transaction ID",
            "Customer ID",
            "Funding USD",
            "Payout NGN",
            "Payout Status",
            "Impact"
        ]],
        width="stretch",
        hide_index=True
    )

with tab2:

    event_table = pd.DataFrame(incident["events"])

    st.dataframe(
        event_table,
        width="stretch",
        hide_index=True
    )

with tab3:

    st.caption("Validation rules for incoming payment events.")

    st.json(schema, expanded=False)

with tab4:

    st.caption("Synthetic incident dataset.")

    st.json(incident, expanded=False)