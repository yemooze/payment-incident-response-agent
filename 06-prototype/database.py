# Import Python libraries

import json
import sqlite3
from contextlib import closing
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker


# Define file locations

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "03-data-and-integrations"
DB = HERE / "incidents.db"


# Define the database structure

SCHEMA = """
CREATE TABLE IF NOT EXISTS incidents (
    id TEXT PRIMARY KEY NOT NULL,
    metadata TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS payments (
    incident_id TEXT NOT NULL REFERENCES incidents(id),
    transaction_id TEXT NOT NULL,
    payload TEXT NOT NULL,
    PRIMARY KEY (incident_id, transaction_id)
);

CREATE TABLE IF NOT EXISTS events (
    incident_id TEXT NOT NULL REFERENCES incidents(id),
    source TEXT NOT NULL,
    event_id TEXT NOT NULL,
    transaction_id TEXT,
    payload TEXT NOT NULL,
    PRIMARY KEY (incident_id, source, event_id),
    FOREIGN KEY (incident_id, transaction_id)
        REFERENCES payments(incident_id, transaction_id)
);
"""


# Load and validate the synthetic incident dataset

def import_sample():

    case = json.loads(
        (DATA / "sample-incident.json").read_text()
    )

    schema = json.loads(
        (DATA / "event-schema.json").read_text()
    )

    validator = Draft202012Validator(
        schema,
        format_checker=FormatChecker()
    )

    key = case["incident_id"]

    # Restrict this importer to the synthetic demo

    if key != "INC-001" or case["environment"] != "synthetic":
        raise ValueError("Expected synthetic incident INC-001")

    payments = case.pop("transactions")
    events = case.pop("events")

    # Validate every event before storing it

    for event in events:
        validator.validate(event)

    # Connect to SQLite and create the tables

    with closing(sqlite3.connect(DB)) as db:

        db.execute("PRAGMA foreign_keys = ON")
        db.executescript(SCHEMA)

        with db:

            # Refresh the synthetic incident on repeat runs

            db.execute(
                "DELETE FROM events WHERE incident_id = ?",
                (key,)
            )

            db.execute(
                "DELETE FROM payments WHERE incident_id = ?",
                (key,)
            )

            db.execute(
                "DELETE FROM incidents WHERE id = ?",
                (key,)
            )

            # Store incident metadata

            db.execute(
                "INSERT INTO incidents VALUES (?, ?)",
                (key, json.dumps(case))
            )

            # Store payment transactions

            for p in payments:
                db.execute(
                    "INSERT INTO payments VALUES (?, ?, ?)",
                    (key, p["transaction_id"], json.dumps(p))
                )

            # Store incident events

            for e in events:
                db.execute(
                    "INSERT INTO events VALUES (?, ?, ?, ?, ?)",
                    (
                        key,
                        e["source"],
                        e["event_id"],
                        e.get("transaction_id"),
                        json.dumps(e)
                    )
                )


# Retrieve an incident using a read-only connection

def load_incident(key):

    with closing(
        sqlite3.connect(DB.as_uri() + "?mode=ro", uri=True)
    ) as db:

        db.execute("BEGIN")

        row = db.execute(
            "SELECT metadata FROM incidents WHERE id = ?",
            (key,)
        ).fetchone()

        if row is None:
            raise ValueError(f"Unknown incident {key}")

        case = json.loads(row[0])

        for field, query in [
            (
                "transactions",
                "SELECT payload FROM payments "
                "WHERE incident_id = ? ORDER BY rowid"
            ),
            (
                "events",
                "SELECT payload FROM events "
                "WHERE incident_id = ? ORDER BY rowid"
            ),
        ]:
            case[field] = [
                json.loads(r[0])
                for r in db.execute(query, (key,))
            ]

        return case


# Execute the importer and verify the results

if __name__ == "__main__":

    import_sample()

    result = load_incident("INC-001")

    print("Incident", result["incident_id"])
    print("Payments", len(result["transactions"]))
    print("Events", len(result["events"]))