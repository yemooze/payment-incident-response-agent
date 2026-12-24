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

if __name__ == "__main__":

    evidence = build_evidence(
        load_incident("INC-001")
    )

    print(evidence["playbook"].splitlines()[0])

    for e in evidence["events"]:
        print(
            e["event_id"],
            e["occurred_at"],
            e["status"]
        )
        