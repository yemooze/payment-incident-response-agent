# Import required libraries

import streamlit as st
import hashlib
import json
import sqlite3

from contextlib import closing
from pathlib import Path


# Define the decision database location

LOG = Path(__file__).with_name("reviews.db")


# Record and retrieve human review decisions

def review(
    incident,
    draft,
    decision=None,
    reviewer="",
    note=""
):

    # Create a unique version for the evidence
    # and recommendation

    snapshot = json.dumps(
        [incident, draft],
        sort_keys=True
    )

    version = hashlib.sha256(
        snapshot.encode()
    ).hexdigest()

    key = incident["incident_id"]
    txn = draft["Transaction"]

    # Connect to the review database

    with closing(sqlite3.connect(st.session_state.get("review_db", LOG))) as db:

        # Create the audit table

        db.execute("""
            CREATE TABLE IF NOT EXISTS reviews (
                version TEXT PRIMARY KEY,
                incident TEXT,
                txn TEXT,
                action TEXT,
                decision TEXT,
                reviewer TEXT,
                note TEXT,
                utc TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Validate the review decision

        if decision is not None:

            if decision not in (
                "Approve plan",
                "Reject",
                "Request revision"
            ):
                raise ValueError("Choose a decision.")

            if not reviewer.strip() or not note.strip():
                raise ValueError(
                    "Enter your name and reason."
                )

            # Save the human decision

            with db:

                db.execute("""
                    INSERT INTO reviews
                    (
                        version,
                        incident,
                        txn,
                        action,
                        decision,
                        reviewer,
                        note
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    version,
                    key,
                    txn,
                    draft["Next step"],
                    decision,
                    reviewer.strip(),
                    note.strip()
                ))

        # Retrieve previous decisions

        db.row_factory = sqlite3.Row

        rows = db.execute("""
            SELECT * FROM reviews
            WHERE incident = ? AND txn = ?
            ORDER BY rowid DESC
        """, (key, txn))

        return version, [
            dict(row) for row in rows
        ]
    

 # Manage investigation updates and revisions

def follow_up(incident, draft, change=None):

    base, _ = review(incident, draft)

    key = incident["incident_id"]
    txn = draft["Transaction"]

    active = draft.copy()

    with closing(sqlite3.connect(st.session_state.get("review_db", LOG))) as db, db:

        db.row_factory = sqlite3.Row

        # Create the investigation updates table

        db.execute("""
            CREATE TABLE IF NOT EXISTS updates (
                id INTEGER PRIMARY KEY,
                incident TEXT,
                txn TEXT,
                base TEXT,
                kind TEXT,
                author TEXT,
                detail TEXT,
                utc TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        db.execute("BEGIN IMMEDIATE")

        # Retrieve previous investigation updates

        rows = db.execute(
            """
            SELECT * FROM updates
            WHERE base = ?
            ORDER BY id
            """,
            (base,)
        ).fetchall()

        # Reconstruct the current recommendation

        for row in rows:

            if row["kind"] == "Revision":
                active["Next step"] = row["detail"]

            if row["kind"] != "Note":
                active["Update ID"] = row["id"]

        # Validate and save new updates

        if change:

            kind, author, detail, expected = change

            if active.get("Update ID") != expected:
                raise ValueError(
                    "Plan changed. Refresh and review again."
                )

            if kind not in (
                "Note",
                "Evidence",
                "Revision"
            ):
                raise ValueError("Invalid update type.")

            if not author.strip() or not detail.strip():
                raise ValueError(
                    "Enter your name and details."
                )

            if (
                kind == "Revision"
                and detail.strip() == active["Next step"]
            ):
                raise ValueError(
                    "Change the recommendation before saving."
                )

            db.execute("""
                INSERT INTO updates
                (
                    incident,
                    txn,
                    base,
                    kind,
                    author,
                    detail
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                key,
                txn,
                base,
                kind,
                author.strip(),
                detail.strip()
            ))

        return active, [dict(r) for r in rows]


# Retrieve consolidated audit history

def audit_log(key, txn=None):

    with closing(sqlite3.connect(st.session_state.get("review_db", LOG))) as db:

        db.row_factory = sqlite3.Row

        rows = db.execute("""
            SELECT * FROM (

                SELECT
                    utc,
                    txn,
                    decision AS activity,
                    reviewer AS author,
                    note AS detail,
                    action,
                    version,
                    incident

                FROM reviews

                UNION ALL

                SELECT
                    utc,
                    txn,
                    kind,
                    author,
                    detail,
                    NULL,
                    base,
                    incident

                FROM updates
            )

            WHERE incident = ?
            AND (? IS NULL OR txn = ?)

            ORDER BY utc DESC
        """, (key, txn, txn))

        return [dict(r) for r in rows]   
    
    