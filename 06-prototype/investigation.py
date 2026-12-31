# Import required libraries

from pathlib import Path
from database import load_incident


# Locate the project directory

ROOT = Path(__file__).resolve().parents[1]


# Prepare evidence for AI investigation

def build_evidence(incident):

    # Restrict the prototype to synthetic data

    if incident.get("environment") != "synthetic":
        raise ValueError(
            "Only synthetic incidents are supported."
        )

    # Define the fields available to the AI

    fields = (
        "event_id",
        "source",
        "event_type",
        "status",
        "occurred_at",
        "received_at"
    )

    # Retrieve relevant Provider E events

    events = [
        {key: e[key] for key in fields}
        for e in incident["events"]
        if e["source"] == "provider_e"
        and e["event_type"] in (
            "provider_notice",
            "payout"
        )
    ]

    # Retrieve the remediation playbook

    path = (
        ROOT
        / "04-agent-design"
        / "remediation-playbook.md"
    )

    sections = path.read_text(
        encoding="utf-8"
    ).split("## ")

    # Select the conflicting recovery signals runbook

    rule = next(
        s for s in sections
        if s.startswith("RB-009 |")
    )

    # Assemble the investigation context

    return {
        "question": (
            "Does the evidence support closing "
            "the payout incident?"
        ),
        "events": sorted(
            events,
            key=lambda e: e["occurred_at"]
        ),
        "playbook": rule.split("---")[0].strip(),
        "human_review_required": True
    }


# Test evidence retrieval

# Assess provider recovery using deterministic rules

# Assess provider recovery using deterministic rules

def assess_recovery(evidence):

    events = evidence["events"]

    # Identify provider status announcements

    notices = [
        e for e in events
        if e["event_type"] == "provider_notice"
    ]

    # Check whether recovery has been announced

    if not notices or notices[-1]["status"] != "recovered":
        return (
            "Recovery unconfirmed. "
            "Request an updated provider status."
        )

    # Retrieve the latest recovery announcement

    notice = notices[-1]

    # Detect payout disruptions after recovery

    issues = [
        e["event_id"] for e in events
        if e["event_type"] == "payout"
        and e["status"] in ("failed", "timeout")
        and e["occurred_at"] > notice["occurred_at"]
    ]

    # Assess whether recovery is sustained

    if not issues:
        return (
            "No later issues observed. "
            "Verify sustained recovery before closure."
        )

    # Generate evidence-backed recommendation

    return (
        f"Conflicting signals. Recovery notice "
        f"{notice['event_id']} "
        f"was followed by payout issues "
        f"{', '.join(issues)}.\n"
        "Keep the investigation open. "
        "Request settlement evidence."
    )


# Execute the investigation

if __name__ == "__main__":

    evidence = build_evidence(
        load_incident("INC-001")
    )

    print(
        "Rules-based draft | Incident lead review required"
    )

    print(assess_recovery(evidence))

    print(evidence["playbook"].splitlines()[0])