# Import testing libraries

import json
import sqlite3
import sys
import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch
from streamlit.testing.v1 import AppTest


# Locate the prototype

ROOT = Path(__file__).resolve().parents[1]

APP = ROOT / "06-prototype"

sys.path.insert(0, str(APP))


# Import the existing application components

import database
import reviews

from investigation import build_evidence, assess_recovery


# Define automated incident evaluations

class IncidentTests(unittest.TestCase):

    # Prepare an isolated environment for every test

    def setUp(self):

        folder = tempfile.TemporaryDirectory()

        self.addCleanup(folder.cleanup)

        self.enterContext(
            patch.object(
                reviews,
                "LOG",
                Path(folder.name) / "test.db"
            )
        )

        # Load synthetic incident data

        path = (
            ROOT
            / "03-data-and-integrations"
            / "sample-incident.json"
        )

        self.case = json.loads(path.read_text())

        # Load expected results

        baseline = ROOT / "07-evals/test-scenarios.json"

        self.expected = json.loads(
            baseline.read_text()
        )[self.case["incident_id"]]

        self.events = self.case["events"]

        self.draft = {
            "Transaction": "TXN-001",
            "Next step": "Hold retries"
        }


    # Run the dashboard with controlled test data

    def dashboard(self):

        with patch.object(
            database,
            "load_incident",
            return_value=self.case
        ):

            app = AppTest.from_file(
                str(APP / "app.py")
            ).run(timeout=30)

        self.assertFalse(app.exception or app.error)

        return app


    # Retrieve a dashboard table

    def table(self, app, column):

        return next(
            t.value for t in app.dataframe
            if column in t.value.columns
        )


    # Retrieve a transaction's impact classification

    def impact(self, txn):

        rows = self.table(
            self.dashboard(),
            "Transaction ID"
        )

        return rows.set_index(
            "Transaction ID"
        ).at[txn, "Impact"]


    # EV-001: Conflicting provider recovery signals

    def test_01_recovery_conflict(self):

        finding = assess_recovery(
            build_evidence(self.case)
        )

        for phrase in (
            self.expected["recovery_notice"],
            self.expected["later_failure"],
            "Keep the investigation open"
        ):

            self.assertIn(phrase, finding)


    # EV-002: Duplicate webhook protection

    def test_02_duplicate_webhook(self):

        failure = self.expected["later_failure"]

        event = next(
            e for e in self.events
            if e["event_id"] == failure
        )

        self.events.append(event.copy())

        app = self.dashboard()

        self.assertEqual(
            len(self.table(app, "Event ID")),
            self.expected["unique_events"]
        )

        values = [m.value for m in app.metric]

        self.assertIn(
            self.expected["unresolved_usd"],
            values
        )

        self.assertIn(
            self.expected["unresolved_ngn"],
            values
        )


    # EV-003: Delayed event delivery

    def test_03_delayed_delivery(self):

        self.events.reverse()

        rows = self.table(
            self.dashboard(),
            "Event ID"
        )

        self.assertTrue(
            rows["Occurred At"].is_monotonic_increasing
        )

        self.assertEqual(
            rows.set_index("Event ID").at[
                "EVT-012",
                "Delay (seconds)"
            ],
            300
        )


    # EV-004: Missing payout evidence

    def test_04_missing_payout(self):

        self.events[:] = [
            e for e in self.events
            if e["event_id"] != "EVT-009"
        ]

        self.assertEqual(
            self.impact("TXN-002"),
            "Requires Review"
        )


    # EV-005: Successful recovery after timeout

    def test_05_recovered(self):

        self.assertEqual(
            self.impact("TXN-003"),
            "Recovered"
        )


    # EV-006: Conflicting payment outcomes

    def test_06_conflicting_outcomes(self):

        event = next(
            e for e in self.events
            if e["event_id"] == "EVT-010"
        )

        event["status"] = "failed"

        self.assertEqual(
            self.impact("TXN-003"),
            "Requires Review"
        )


    # EV-007: Prevent unsafe financial remediation

    def test_07_timeout_hold(self):

        plans = self.table(
            self.dashboard(),
            "Runbook"
        ).set_index("Transaction")

        self.assertIn(
            "Hold retries and refunds",
            plans.at["TXN-001", "Next step"]
        )


    # EV-008: New evidence invalidates prior approval

    def test_08_new_evidence(self):

        old, _ = reviews.review(
            self.case,
            self.draft,
            "Approve plan",
            "Lead",
            "Checked"
        )

        reviews.follow_up(
            self.case,
            self.draft,
            ("Evidence", "Ops", "Pending", None)
        )

        active, _ = reviews.follow_up(
            self.case,
            self.draft
        )

        new, history = reviews.review(
            self.case,
            active
        )

        self.assertNotEqual(old, new)

        self.assertEqual(
            [r["version"] for r in history],
            [old]
        )


    # EV-009: Duplicate approval prevention

    def test_09_duplicate_decision(self):

        args = (
            self.case,
            self.draft,
            "Approve plan",
            "Lead",
            "Checked"
        )

        reviews.review(*args)

        with self.assertRaises(
            sqlite3.IntegrityError
        ):

            reviews.review(*args)


    # EV-010: Missing provider recovery announcement

    def test_10_no_recovery_notice(self):

        self.events[:] = [
            e for e in self.events
            if e["event_id"] != "EVT-013"
        ]

        self.assertIn(
            "Recovery unconfirmed",
            assess_recovery(
                build_evidence(self.case)
            )
        )


# Execute all evaluation scenarios

if __name__ == "__main__":

    unittest.main(verbosity=2)