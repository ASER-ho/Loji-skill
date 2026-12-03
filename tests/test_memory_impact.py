"""Candidate S09/S10 coverage using generated local snapshots."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from l120_support import ROOT, RECORDS, fresh_memory, ledger_text
from scripts import memory_impact as impact, memory_io as io, memory_state as ms


class MemoryImpactTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        capabilities = ms.Host(accept_saved=True, state_read=True, state_write=True,
                               body_read=True, body_write=True)
        self.state = ms.MemoryState(self.folder, capabilities)
        self.state.configure("explicit", user_confirmed=True)

    def write_snapshots(self, episodes=(), records=RECORDS, archive=""):
        memory = fresh_memory(episodes).replace("## 归档\n", "## 归档\n" + archive + "\n")
        (self.folder / "memory.md").write_text(memory, encoding="utf-8")
        (self.folder / "JUDGMENTS.md").write_text(ledger_text(records), encoding="utf-8")

    def test_removed_episode_archive_and_individually_authorized_backup(self):
        marker = "SYNTH-FORGET-883"
        judgment = next(row for row in RECORDS if row["status"] == "active")
        episode = dict(id="E-SYNTH-FORGET", date="2040-01-01", kind="actual_outcome",
                       summary=marker, outcome=marker, related_judgments=[judgment["id"]],
                       relevance="test", retention="permanent", state="active", expires_on=None, replaces=None)
        self.write_snapshots([episode], archive=marker)
        removed = self.state.mutate("forget", {"id": episode["id"]}, user_requested=True)
        backup = Path(removed["backup"]).name
        self.state.configure("read_only", user_confirmed=True)
        before = {p.name: p.read_bytes() for p in self.folder.iterdir()}
        report = impact.audit(self.state, kind="episode", key=episode["id"], literal=marker, purpose="residue",
                              approved_backups=[backup], backup_indices=[1])
        carriers = {row["carrier"]: row for row in report["carriers"]}
        self.assertEqual(report["current_target"], "absent_in_checked_carriers")
        self.assertEqual(carriers["archive"]["hits"][0]["relation"], "possible")
        self.assertTrue(any(hit["basis"] == "target_present" for hit in carriers["backup"]["hits"]))
        self.assertEqual(report["unlisted_backups"], "unscanned")
        self.assertNotIn(str(self.folder), json.dumps(report))
        self.assertNotIn(marker, json.dumps(report))
        self.assertNotIn(backup, json.dumps(report))
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.folder.iterdir()})

    def test_impact_preserves_other_edges_and_unknown_carriers(self):
        records = [dict(row) for row in RECORDS]
        records[0]["basis"] = ["直接证据：[source_id:artifact:one]", "独立合成证据：[source_id:artifact:two]"]
        self.write_snapshots(records=records)
        backup = "memory.md.bak.20400101T010203Z-17-deadbeef"
        result = impact.audit(self.state, kind="source", key="artifact:one", purpose="impact",
                              approved_backups=[backup], backup_indices=[1])
        carriers = {row["carrier"]: row for row in result["carriers"]}
        evidence = carriers["judgment"]["hits"][0]
        self.assertEqual((evidence["edge"], evidence["other_basis"]), (1, [2]))
        self.assertEqual(carriers["calibration"]["reason"], "no_lineage_metadata")
        self.assertEqual(carriers["backup"]["state"], "unavailable")
        limited = impact.audit(self.state, kind="source", key="artifact:one", purpose="impact", lookup_budget=1)
        self.assertEqual(limited["carriers"][3]["state"], "unscanned")

    def test_judgment_residue_locates_topic_position_and_change_conditions(self):
        markers = {field: f"[SYNTH-{field}]" for field in ("topic_key", "topic", "user_position", "would_change_if")}
        record = dict(RECORDS[2], **markers)
        record["would_change_if"] = ["Independent synthetic condition", markers["would_change_if"]]
        self.write_snapshots(records=[record])
        for field, marker in markers.items():
            with self.subTest(field=field):
                result = impact.audit(self.state, kind="judgment", literal=marker,
                                      purpose="residue", carriers=["judgment"])
                row = next(row for row in result["carriers"] if row["carrier"] == "judgment")
                match = dict(row=1, field=field, relation="possible", basis="literal_overlap")
                if field == "would_change_if":
                    match["item"] = 2
                self.assertEqual(row["state"], "checked")
                self.assertEqual(row["hits"], [match])
                self.assertNotIn(marker, json.dumps(result))

    def test_judgment_residue_distinguishes_missing_hits_and_incomplete_access(self):
        self.write_snapshots()
        request = dict(kind="judgment", literal="SYNTH-no-match", purpose="residue")
        for options, status, reason in (
            (dict(carriers=["judgment"]), "checked", None),
            (dict(carriers=[]), "unscanned", None),
            (dict(carriers=["judgment"], lookup_budget=0), "unscanned", "lookup_budget"),
        ):
            with self.subTest(status=status, reason=reason):
                report = impact.audit(self.state, **request, **options)
                row = next(row for row in report["carriers"] if row["carrier"] == "judgment")
                self.assertEqual((row["state"], row.get("reason"), row["hits"]), (status, reason, []))
        self.state.configure("off", user_confirmed=True)
        with patch.object(io, "read", side_effect=AssertionError("authorization denied")):
            report = impact.audit(self.state, **request, carriers=["judgment"])
        row = next(row for row in report["carriers"] if row["carrier"] == "judgment")
        self.assertEqual((row["state"], row["reason"], row["hits"]),
                         ("unavailable", "authorization_or_state", []))

    def test_unapproved_paths_and_off_never_open_bodies(self):
        with patch.object(io, "read", side_effect=AssertionError("unexpected content read")):
            with self.assertRaisesRegex(ValueError, "invalid approved backup basename"):
                impact.audit(self.state, kind="episode", key="E-TEST", purpose="impact",
                             approved_backups=["../memory.md.bak.20400101T010203Z-17-deadbeef"], backup_indices=[1])
        self.state.configure("off", user_confirmed=True)
        with patch.object(io, "read", side_effect=AssertionError("read before authorization")):
            report = impact.audit(self.state, kind="episode", key="E-TEST", purpose="residue")
        self.assertTrue(all(row["state"] == "unavailable" for row in report["carriers"]))

    def test_approved_backup_reports_unknown_calibration_lineage_and_preserves_hits(self):
        self.write_snapshots()
        outcomes = {"SYN-OUTCOME": True}
        calibration = {"test": {**impact.schema.outcome_stats(outcomes), "outcome_ids": outcomes}}
        marker = "SYN-RESIDUE"
        backup = "memory.md.bak.20400101T010203Z-17-deadbeef"
        empty = "memory.md.bak.20400101T010203Z-18-deadbeef"
        ledger = "JUDGMENTS.md.bak.20400101T010203Z-17-deadbeef"
        unapproved = "memory.md.bak.20400101T010203Z-19-deadbeef"
        (self.folder / backup).write_text(
            fresh_memory(calibration=calibration).replace("## 归档\n", f"## 归档\n{marker}\n"), encoding="utf-8")
        (self.folder / empty).write_text(fresh_memory(), encoding="utf-8")
        (self.folder / ledger).write_text(ledger_text(RECORDS), encoding="utf-8")
        (self.folder / unapproved).write_bytes((self.folder / backup).read_bytes())
        names = [backup, empty, ledger]
        before = {path.name: path.read_bytes() for path in self.folder.iterdir()}
        request = dict(kind="episode", literal=marker, purpose="residue", backup_indices=[1, 2, 3])
        read = io.read

        def approved_read(path, **kwargs):
            self.assertNotEqual(path.name, unapproved)
            return read(path, **kwargs)

        def rows(report):
            return [row for row in report["carriers"] if row["carrier"] == "backup"]

        with patch.object(io, "read", side_effect=approved_read), patch("os.scandir", side_effect=AssertionError):
            report = impact.audit(self.state, **request, approved_backups=names, lookup_budget=5)
        memory, empty_memory, judgment = rows(report)
        self.assertEqual((memory["state"], memory["reason"]), ("checked", "no_lineage_metadata"))
        self.assertEqual(memory["hits"], [
            dict(row=6, relation="possible", basis="literal_overlap", within="archive"),
        ])
        self.assertEqual((empty_memory["state"], empty_memory["reason"]), ("checked", None))
        self.assertEqual((judgment["state"], judgment["reason"]), ("checked", None))
        self.assertEqual(report["counts"]["possible"], 1)
        self.assertEqual(report["counts"]["unknown"], 1)
        for private in (str(self.folder), marker, *names, unapproved):
            self.assertNotIn(private, json.dumps(report))

        exact = impact.audit(self.state, kind="calibration", key="SYN-OUTCOME", purpose="residue",
                             approved_backups=names, backup_indices=[1])
        self.assertIsNone(rows(exact)[0]["reason"])
        self.assertEqual(rows(exact)[0]["hits"], [
            dict(row=1, relation="explicit", basis="target_present", within="calibration"),
        ])
        limited = impact.audit(self.state, **request, approved_backups=names, lookup_budget=2)
        self.assertTrue(all(row["reason"] == "lookup_budget" for row in rows(limited)))
        bounded = impact.audit(self.state, **request, approved_backups=names, lookup_budget=5, byte_budget=96)
        self.assertTrue(bounded["truncated"])
        self.assertLessEqual(len(impact.recovery.encode(bounded)), 96)

        unchanged = impact._unchanged
        with patch.object(impact, "_unchanged", side_effect=lambda path, ver: path.name != backup and unchanged(path, ver)):
            changed = rows(impact.audit(self.state, **request, approved_backups=names, lookup_budget=5))[0]
        self.assertEqual((changed["state"], changed["reason"], changed["hits"]), ("unknown", "snapshot_changed", []))

        def inaccessible(path, **kwargs):
            if path.name == backup:
                raise PermissionError
            return read(path, **kwargs)

        with patch.object(io, "read", side_effect=inaccessible):
            inaccessible_row = rows(impact.audit(self.state, **request, approved_backups=names, lookup_budget=5))[0]
        self.assertEqual((inaccessible_row["state"], inaccessible_row["reason"]), ("unavailable", "file_unavailable"))
        self.assertEqual(before, {path.name: path.read_bytes() for path in self.folder.iterdir()})

    def test_cli_snapshot_stability_and_output_budget(self):
        self.write_snapshots()
        request = json.dumps({"kind": "episode", "key": "E-TEST", "purpose": "residue"})
        command = [sys.executable, "-B", str(ROOT / "scripts/memory_impact.py"),
                   "--memory-dir", str(self.folder), "--accept-saved", "--state-read", "--body-read",
                   "--byte-budget", str(impact.MIN_REPORT_BYTES)]
        run = subprocess.run(command, input=request.encode("utf-8"), capture_output=True, check=True)
        self.assertLessEqual(len(run.stdout), impact.MIN_REPORT_BYTES)
        budget_report = json.loads(run.stdout)
        self.assertTrue(budget_report["truncated"])
        self.assertEqual(budget_report["reason"], "byte_budget")
        with patch.object(impact, "_unchanged", return_value=False):
            result = impact.audit(self.state, kind="judgment", key=RECORDS[0]["id"], purpose="impact")
        self.assertEqual(result["current_target"], "unknown")
        self.assertEqual(result["carriers"][3]["reason"], "snapshot_changed")
