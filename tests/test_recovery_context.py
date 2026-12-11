"""Recovery under exact scope, established authority, and bounded reads."""

import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from l120_support import ROOT, fresh_memory, ledger_text
from scripts import evidence_identity as evidence, memory_io as io, memory_state as ms
from scripts import recovery_context as recovery


FIXTURE = json.loads((ROOT / "tests/fixtures/project_context_recovery.json").read_text(encoding="utf-8"))
HOST = ms.Host(accept_saved=True, state_read=True, state_write=True, body_read=True)
PROJECT = "海燕"


def fact(key, category, text, **fields):
    return dict(id=key, project=PROJECT, category=category, text=text, **fields)


class RecoveryContextTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.memory = self.folder / "memory"
        self.memory.mkdir()
        self.project = self.folder / "project"
        self.project.mkdir()
        self.state = ms.MemoryState(self.memory, HOST)
        self.case = copy.deepcopy(FIXTURE["cases"]["recoverable"])
        self.case["judgments"][0]["basis"] = ["直接证据：阈值 [source_id:artifact:judgment]"]
        self.case["episodes"][1]["summary"] += " [source_id:artifact:matter]"
        self.selection = recovery.Selection(PROJECT, self.case["expected"]["matters"], FIXTURE["as_of"])
        self.records = [
            fact("goal", "active_goal", "在九月底完成可验证迁移"),
            fact("budget", "hard_constraints", "预算上限 88 合成单位"),
            fact("deadline", "hard_constraints", "截止 2040-09-30"),
            fact("region", "confirmed_decisions", "将新域名限于合成站点", matter_id="lantern-lab"),
            fact("disputed-decision", "confirmed_decisions", "假定未决归属已定", matter_id="north-docket"),
            fact("waiting", "pending_items", "核实队列归属后再推进灰度"),
            fact("summary", "pending_items", "记录尚待比较", matter_id="lantern-lab", summary_source_id="note:summary"),
            {**fact("unrelated", "hard_constraints", "不相关信息"), "project": "琥珀"},
            fact("expired", "hard_constraints", "已过期信息", expires_on="2040-01-01"),
        ]
        self.write_memory()
        self.state.configure("read_only", user_confirmed=True)
        self.identities = []
        for name in ("judgment", "matter", "project"):
            filename = name + ".txt"
            (self.project / filename).write_text(name + " original", encoding="utf-8")
            self.identities.append(evidence.observe(self.project, "artifact:" + name, filename))

    def write_memory(self):
        body = fresh_memory(self.case["episodes"])
        block = "\n\n```loji-recovery\n" + json.dumps(self.records, ensure_ascii=False) + "\n```\n"
        (self.memory / "memory.md").write_text(body.replace("## 近期上下文", "## 近期上下文" + block),
                                              encoding="utf-8")
        (self.memory / "JUDGMENTS.md").write_text(ledger_text(self.case["judgments"]), encoding="utf-8")

    def recover(self, **overrides):
        options = {"byte_budget": 4096, "lookup_budget": 4, "project_root": self.project,
                   "identities": self.identities, **overrides}
        return recovery.recover(self.state, self.selection, **options)

    def lookup(self, key, **overrides):
        options = {"byte_budget": 4096, "lookup_budget": 3, "project_root": self.project,
                   "identities": self.identities, **overrides}
        return recovery.lookup(self.state, self.selection, key, **options)

    def prepare_deadline_judgment(self):
        row = self.case["judgments"][0]
        row["stance"] = "建议采用方案 A。"
        row["basis"] = ["合成成本数据表明方案 A 更便宜。"]
        row["would_change_if"] = ["剩余不足三天时复议。"]
        self.case["episodes"] = []
        self.records = [fact("deadline", "hard_constraints", "当前只剩两天。")]
        self.selection = recovery.Selection(PROJECT, [], FIXTURE["as_of"], row["id"])
        self.write_memory()
        return row

    def test_recover_distinguishes_reconsideration_conditions_with_two_days_left(self):
        row = self.prepare_deadline_judgment()
        first = self.recover(identities=())
        row["would_change_if"] = ["剩余不足一天时复议。"]
        self.write_memory()
        second = self.recover(identities=())

        self.assertNotEqual(first, second)
        for card, expected in ((first, "剩余不足三天时复议。"),
                               (second, "剩余不足一天时复议。")):
            self.assertFalse(card["truncated"])
            self.assertEqual(card["hard_constraints"][0]["text"], "当前只剩两天。")
            self.assertEqual(card["judgments"][0]["stance"], row["stance"])
            self.assertEqual(card["judgments"][0]["would_change_if"], [expected])

    def test_small_budget_omits_entire_judgment_if_its_conditions_do_not_fit(self):
        row = self.prepare_deadline_judgment()
        row["would_change_if"] = []
        self.write_memory()
        baseline = self.recover(identities=())
        self.assertNotIn("would_change_if", baseline["judgments"][0])
        byte_budget = len(recovery.encode(baseline))

        row["would_change_if"] = ["剩余不足三天时复议。"]
        self.write_memory()
        card = self.recover(byte_budget=byte_budget, identities=())
        self.assertTrue(card["truncated"])
        self.assertEqual(card["hard_constraints"], baseline["hard_constraints"])
        self.assertEqual(card["judgments"], [])
        self.assertNotIn(f"judgment:{row['id']}", card["sources"])
        self.assertLessEqual(len(recovery.encode(card)), byte_budget)

    def test_registered_memory_sources_follow_existing_sources_and_deduplicate(self):
        self.records += [
            fact("both", "hard_constraints", "[source_id:artifact:project] [source_id:artifact:missing]"),
            fact("same", "pending_items", "[source_id:artifact:project] [source_id:artifact:matter]"),
            fact("expired-source", "pending_items", "[source_id:artifact:expired]", expires_on="2040-01-01"),
            fact("oversized-source", "pending_items", "X" * 5000 + "[source_id:artifact:large]"),
        ]
        for key in ("expired", "large"):
            (self.project / (key + ".txt")).write_text(key, encoding="utf-8")
            self.identities.append(evidence.observe(self.project, "artifact:" + key, key + ".txt"))
        self.write_memory()
        with patch.object(evidence, "verify", wraps=evidence.verify) as io_calls:
            result = self.recover(lookup_budget=5)
        self.assertEqual([call.args[1].source_id for call in io_calls.call_args_list],
                         ["artifact:judgment", "artifact:matter", "artifact:project"])
        self.assertIn({"source_id": "artifact:project", "status": "valid"}, result["evidence_status"])
        self.assertTrue(next(row for row in result["hard_constraints"] if row["id"] == "both")["requires_recheck"])
        self.assertFalse(next(row for row in result["pending_items"] if row["id"] == "same")["requires_recheck"])
        limited = self.recover()
        self.assertIn({"source_id": "artifact:project", "status": "unknown"}, limited["evidence_status"])
        self.assertTrue(limited["truncated"])

    def test_ordinary_source_stale_missing_root_and_observe_eligibility(self):
        self.records.append(fact("ordinary", "pending_items", "[source_id:artifact:project]"))
        self.write_memory()
        kwargs = dict(project_root=self.project, byte_budget=4096, lookup_budget=5)
        observed = recovery.observe(self.state, self.selection, "artifact:project", "project.txt", **kwargs)
        self.assertEqual(observed["reason"], "source_not_linked")
        self.assertEqual(self.lookup("artifact:project")["level"], "project_record")
        path = self.project / "project.txt"
        with patch.object(evidence, "verify", side_effect=AssertionError("no approved evidence root")):
            self.assertIn({"source_id": "artifact:project", "status": "unknown"},
                          self.recover(lookup_budget=5, project_root=None)["evidence_status"])
        path.write_text("changed", encoding="utf-8")
        self.assertIn({"source_id": "artifact:project", "status": "stale"},
                      self.recover(lookup_budget=5)["evidence_status"])
        path.unlink()
        self.assertIn({"source_id": "artifact:project", "status": "missing"},
                      self.recover(lookup_budget=5)["evidence_status"])

    def test_omitted_restrictions_suppress_legacy_decision_and_unit_is_atomic(self):
        self.case["episodes"] = []
        legacy = fact("approval", "confirmed_decisions", "获准预研")
        constraint = fact("constraint", "hard_constraints", "禁止改动和合并" * 100)
        self.records = [constraint, legacy]
        self.write_memory()
        result = self.recover(byte_budget=330, identities=())
        self.assertTrue(result["truncated"])
        self.assertFalse(result["confirmed_decisions"])
        unit = dict(actor="synthetic approver", decision="pre-research", object="feature X", scope="analysis",
                    premises="build is pinned", restrictions="no edits or merge", validity="until rerun",
                    next_review="lead approval", evidence="未记录")
        complete = recovery.UNIT_PREFIX + json.dumps(unit)
        self.records = [fact("whole", "confirmed_decisions", complete)]
        self.write_memory()
        self.assertEqual(self.recover()["confirmed_decisions"][0]["text"], complete)
        self.assertFalse(self.recover(byte_budget=330)["confirmed_decisions"])
        self.assertTrue(self.recover(byte_budget=330)["truncated"])
        del unit["restrictions"]
        self.records[0]["text"] = recovery.UNIT_PREFIX + json.dumps(unit)
        self.write_memory()
        with self.assertRaisesRegex(ValueError, "invalid recovery unit fields"):
            self.recover()

    def test_experience_gate_compares_version_scope_lifecycle_and_evidence(self):
        item = next(row for row in self.case["episodes"] if row["id"] == "E-LAMP")
        item["outcome"] = "synthetic verification; failed under known conditions"
        self.write_memory()
        review = dict(withdrawn=False, related=True, premises_match=True, scope_verified=True,
                      evidence_sufficient=True, prior_version="2.0", current_version="2.0",
                      prior_environment="lab", current_environment="lab", contrary="none", outcome="failure")

        def assess(**overrides):
            return recovery.assess_experience(
                self.state, self.selection, "E-LAMP", review={**review, **overrides},
                byte_budget=4096, lookup_budget=6, project_root=self.project, identities=self.identities,
            )

        self.assertEqual(assess()["use"], "counterexample")
        self.assertEqual(assess(current_version="3.0")["status"], "recheck")
        self.assertEqual(assess(current_environment=None)["status"], "unknown")
        self.assertEqual(assess(withdrawn=True)["status"], "excluded")
        (self.project / "matter.txt").unlink()
        self.assertEqual(assess()["reason"], "evidence_changed")
        self.state.configure("off", user_confirmed=True)
        with patch.object(io, "read", side_effect=AssertionError("unauthorized body read")):
            self.assertEqual(assess()["reason"], "authorization")

    def test_experience_cli_exposes_four_tiers_without_record_content(self):
        item = next(row for row in self.case["episodes"] if row["id"] == "E-LAMP")
        item["outcome"] = "synthetic verification; failed under known conditions"
        self.write_memory()
        review = dict(withdrawn=False, related=True, premises_match=True, scope_verified=True,
                      evidence_sufficient=True, prior_version="2.0", current_version="2.0",
                      prior_environment="lab", current_environment="lab", contrary="none", outcome="failure")
        base = {"project": PROJECT, "matters": self.case["expected"]["matters"],
                "as_of": FIXTURE["as_of"], "experience_id": "E-LAMP",
                "identities": [identity.to_dict() for identity in self.identities]}
        command = [sys.executable, "-B", str(ROOT / "scripts/recovery_context.py"),
                   "assess-experience", "--memory-dir", str(self.memory),
                   "--project-root", str(self.project), "--accept-saved", "--state-read",
                   "--body-read", "--byte-budget", "4096", "--lookup-budget", "6"]

        def run(**overrides):
            request = {**base, "review": {**review, **overrides}}
            result = subprocess.run(command, input=json.dumps(request).encode("utf-8"),
                                    capture_output=True, check=True)
            self.assertNotIn("synthetic verification", result.stdout.decode("utf-8"))
            return json.loads(result.stdout)

        self.assertEqual(run()["use"], "counterexample")
        self.assertEqual(run(current_version="3.0")["status"], "recheck")
        self.assertEqual(run(withdrawn=True)["status"], "excluded")
        self.assertEqual(run(current_environment=None)["status"], "unknown")

    def test_experience_and_impact_rules_are_wired_into_on_demand_documents(self):
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        recovery_doc = (ROOT / "references/RECOVERY_CONTEXT.md").read_text(encoding="utf-8")
        episode_doc = (ROOT / "references/EPISODIC_MEMORY.md").read_text(encoding="utf-8")
        memory_doc = (ROOT / "references/MEMORY.md").read_text(encoding="utf-8")
        context_doc = (ROOT / "references/CONTEXT_LOADING.md").read_text(encoding="utf-8")
        judgment_doc = (ROOT / "references/JUDGMENT_CONTINUITY.md").read_text(encoding="utf-8")
        self.assertIn("assess-experience", skill)
        self.assertIn("只读审计", skill)
        self.assertIn("loji-unit-v1", recovery_doc)
        self.assertIn("assess-experience", episode_doc)
        self.assertIn("memory_impact.py", episode_doc)
        self.assertIn("memory_impact.py", memory_doc)
        self.assertIn("恢复不完整", context_doc)
        self.assertIn("assess-experience", judgment_doc)
        self.assertIn("数字相同", skill)
        self.assertIn("未出现冲突记录", context_doc)
        self.assertIn("不进入卡片", recovery_doc)
        self.assertIn("不因一次失败否定", episode_doc)
        self.assertIn("所有同类方法一律禁止", episode_doc)
        for status in ("`reference`", "`recheck`", "`excluded`", "`unknown`"):
            self.assertIn(status, episode_doc)

    def test_truncated_restriction_suppresses_approving_judgment(self):
        self.records = [
            fact("constraint", "hard_constraints", "禁止正式修改" * 80),
            fact("approval", "confirmed_decisions", "批准正式修改"),
        ]
        self.case["judgments"][0]["stance"] = "批准正式修改"
        self.write_memory()
        result = self.recover(byte_budget=450, identities=())
        self.assertTrue(result["truncated"])
        self.assertFalse(result["confirmed_decisions"])
        self.assertEqual(result["judgments"], [])

    def test_omitted_episode_conflict_suppresses_project_approval_in_recover_and_lookup(self):
        matter = "x" * 240
        episode = dict(self.case["episodes"][2], relevance=matter, retention="project", expires_on="2040-04-01")
        self.case["episodes"] = [episode]
        self.case["judgments"] = [
            dict(self.case["judgments"][2], stance="Approval", basis=["Synthetic basis"]),
        ]
        self.records = [
            fact("go", "confirmed_decisions", "approval", summary_source_id="note:go"),
            fact("same", "confirmed_decisions", "same", matter_id=matter),
            fact("other", "confirmed_decisions", "other", matter_id="other"),
        ]
        self.write_memory()
        request = dict(project=PROJECT, matters=[matter, "other"], as_of=FIXTURE["as_of"],
                       judgment_id=episode["related_judgments"][0])

        def call(action, limit, reads, data, *host_args):
            command = [
                sys.executable, "-B", str(ROOT / "scripts/recovery_context.py"), action,
                "--memory-dir", str(self.memory), "--accept-saved", "--state-read", *host_args,
                "--byte-budget", str(limit), "--lookup-budget", str(reads),
            ]
            result = subprocess.run(command, input=json.dumps(data).encode(), capture_output=True, check=True)
            self.assertLessEqual(len(result.stdout), limit)
            return json.loads(result.stdout)

        wide = call("recover", 4096, 2, request, "--body-read")
        self.assertEqual(wide["unresolved_conflicts"], [{"matter_id": matter}])
        self.assertEqual([row["id"] for row in wide["confirmed_decisions"]], ["go", "other"])
        self.assertEqual([row["id"] for row in wide["judgments"]], [request["judgment_id"]])
        for reads in (1, 2):
            small = call("recover", 460, reads, request, "--body-read")
            self.assertTrue(small["truncated"])
            self.assertEqual(small["unresolved_conflicts"], [])
            self.assertEqual([row["id"] for row in small["confirmed_decisions"]], ["other"])
            self.assertEqual(small["judgments"], [])

        summary = dict(request, source_id="note:go", accept_summary=True)
        self.assertEqual(call("lookup", 4096, 2, summary, "--body-read")["level"], "card")
        self.assertEqual(call("lookup", 460, 2, summary, "--body-read")["status"], "evidence_insufficient")
        self.assertEqual(call("recover", 4096, 2, request), recovery.empty_card())
        expired = call("recover", 4096, 2, dict(request, as_of="2040-05-01"), "--body-read")
        self.assertEqual(expired["unresolved_conflicts"], [])
        self.assertEqual([row["id"] for row in expired["confirmed_decisions"]], ["go", "same", "other"])

        self.records.insert(0, fact("limit", "hard_constraints", "Hold this other matter", matter_id="other"))
        self.write_memory()
        conflict_only = recovery.empty_card()
        conflict_only["unresolved_conflicts"] = [{"matter_id": matter}]
        conflict_only["sources"] = [f"matter:{matter}"]
        boundary = len(recovery.encode(conflict_only))
        competed = call("recover", boundary, 2, request, "--body-read")
        self.assertTrue(competed["truncated"])
        self.assertEqual([row["id"] for row in competed["hard_constraints"]], ["limit"])
        self.assertEqual(competed["unresolved_conflicts"], [])
        self.assertEqual([row["id"] for row in competed["confirmed_decisions"]], ["other"])
        self.assertEqual(competed["judgments"], [])

    def test_compacted_context_restores_all_required_synthetic_facts_and_ignores_noise(self):
        # A new instance receives only the same scoped local state. Excess
        # history enters after the required project records in a fresh turn.
        self.records.extend(fact(f"long-{i}", "pending_items", "拟造的历史噪声" * 120) for i in range(400))
        self.write_memory()
        self.state = ms.MemoryState(self.memory, HOST)
        result = self.recover()
        self.assertEqual([row["id"] for row in result["active_goal"]], ["goal"])
        self.assertEqual([row["id"] for row in result["hard_constraints"]], ["budget", "deadline"])
        self.assertEqual({row["id"] for row in result["confirmed_decisions"]}, {"region", "E-TIDE", "E-LAMP", "E-CACHE"})
        self.assertEqual(result["unresolved_conflicts"], [{"matter_id": "north-docket"}])
        self.assertIn("waiting", [row["id"] for row in result["pending_items"]])
        self.assertNotIn("J-CACHE-OLD", str(result))
        self.assertNotIn("E-OTHER", str(result))
        self.assertTrue(result["truncated"])
        self.assertLessEqual(len(recovery.encode(result)), 4096)

    def test_privilege_denied_or_unknown_opens_no_private_body(self):
        self.state.configure("off", user_confirmed=True)
        path = self.memory / ms.STATE_NAME
        denied_states = {"off": path.read_bytes(), "invalid": b"invalid", "missing": None}
        malformed = [{"relative_path": "../outside"}]
        with (patch.object(io, "read", side_effect=AssertionError("private body read")),
              patch.object(recovery, "_identity_map", side_effect=AssertionError("identities parsed"))):
            for status, data in denied_states.items():
                with self.subTest(status=status):
                    if data is None:
                        path.unlink()
                    else:
                        path.write_bytes(data)
                    self.assertEqual(self.recover(identities=malformed), recovery.empty_card())
                    self.assertEqual(self.lookup("artifact:judgment", identities=malformed),
                                     {"status": "evidence_insufficient", "reason": "authorization"})

    def test_future_judgment_is_excluded_from_direct_and_episode_references(self):
        tide = next(row for row in self.case["judgments"] if row["id"] == "J-TIDE")
        tide.update(created_at="2099-01-01", updated_at="2099-01-01")
        cache = next(row for row in self.case["episodes"] if row["id"] == "E-CACHE")
        cache["related_judgments"].append(tide["id"])
        self.selection = recovery.Selection(PROJECT, self.selection.matters, self.selection.as_of, tide["id"])
        self.write_memory()
        with patch.object(evidence, "verify", wraps=evidence.verify) as verify:
            result = self.recover()
            verified_sources = {call.args[1].source_id for call in verify.call_args_list}
        self.assertNotIn("artifact:judgment", verified_sources)
        decisions = {row["id"] for row in result["confirmed_decisions"]}
        self.assertNotIn("E-TIDE", decisions)
        self.assertIn("E-CACHE", decisions)
        judgments = {row["id"] for row in result["judgments"]}
        self.assertNotIn("J-TIDE", judgments)
        self.assertIn("J-CACHE-NEW", judgments)

    def test_read_only_recovery_preserves_all_files_and_never_bootstraps_a_lock(self):
        def snapshot():
            return {p.relative_to(self.folder).as_posix(): (p.read_bytes(), p.stat().st_mtime_ns)
                    for p in self.folder.rglob("*") if p.is_file()}

        before = snapshot()
        self.assertEqual(len(self.recover()["hard_constraints"]), 2)
        self.assertEqual(self.lookup("artifact:judgment")["status"], "found")
        self.assertEqual(before, snapshot())
        io.lock_path_for(self.state._transaction_path()).unlink()
        before = snapshot()
        with patch.object(io, "read", side_effect=AssertionError("private body read")):
            self.assertEqual(self.recover(), recovery.empty_card())
        self.assertEqual(before, snapshot())

    def test_lookup_zero_does_no_io_and_small_budget_does_not_open_the_ledger(self):
        with patch.object(self.state, "access", side_effect=AssertionError("state touched")):
            self.assertTrue(self.recover(lookup_budget=0)["truncated"])
            self.assertEqual(self.lookup("artifact:judgment", lookup_budget=0)["reason"], "lookup_budget")
        with patch.object(recovery.jl, "load_ledger", side_effect=AssertionError("ledger touched")):
            result = self.recover(lookup_budget=1)
        self.assertEqual(len(result["hard_constraints"]), 2)
        self.assertEqual(result["unresolved_conflicts"], [{"matter_id": "north-docket"}])
        self.assertTrue(result["truncated"])
        self.assertEqual(result["judgments"], [])

    def test_hard_wire_budget_counts_non_ascii_and_sources_and_rejects_impossible_limit(self):
        enough = self.recover()
        full_size = len(recovery.encode(enough))
        self.assertEqual(enough, self.recover(byte_budget=full_size))
        tight = self.recover(byte_budget=full_size - 1)
        self.assertTrue(tight["truncated"])
        self.assertLessEqual(len(recovery.encode(tight)), full_size - 1)
        minimal = self.recover(byte_budget=recovery.MIN_BYTE_BUDGET)
        self.assertTrue(minimal["truncated"])
        self.assertEqual(minimal["sources"], [])
        with patch.object(self.state, "access", side_effect=AssertionError("state touched")):
            with self.assertRaises(ValueError):
                self.recover(byte_budget=recovery.MIN_BYTE_BUDGET - 1)

    def test_exact_four_tiers_and_evidence_exhaustion(self):
        with patch.object(evidence, "verify", wraps=evidence.verify) as verify:
            item = self.lookup("note:summary", accept_summary=True)
            self.assertEqual(item["level"], "card")
            verify.assert_not_called()
            tiers = {"judgment": "judgment_source", "matter": "matter_record", "project": "project_record"}
            for source, tier in tiers.items():
                data = self.lookup("artifact:" + source)
                self.assertEqual(data, {"status": "found", "level": tier, "content": source + " original"})
            self.assertEqual(verify.call_count, 3)
            missing = self.lookup("not-present")
            self.assertEqual(missing["status"], "evidence_insufficient")
            self.assertEqual(verify.call_count, 3)
            limited = self.lookup("artifact:matter", lookup_budget=2)
            self.assertEqual(limited, {"status": "evidence_insufficient", "reason": "lookup_budget"})
            self.assertEqual(verify.call_count, 3)

    def test_episode_summary_requires_valid_registered_file_evidence(self):
        source = "artifact:matter"
        verified = self.lookup(source, accept_summary=True)
        self.assertEqual(verified["level"], "card")
        self.assertIn("小范围灰度决策", verified["content"])
        self.assertEqual(self.lookup(source, accept_summary=True, identities=()),
                         {"status": "evidence_insufficient", "reason": "unregistered_source"})
        (self.project / "matter.txt").write_text("changed", encoding="utf-8")
        self.assertEqual(self.lookup(source, accept_summary=True),
                         {"status": "evidence_insufficient", "reason": "file_stale"})
        (self.project / "matter.txt").unlink()
        self.assertEqual(self.lookup(source, accept_summary=True),
                         {"status": "evidence_insufficient", "reason": "file_missing"})

    def test_only_explicit_unlinked_notes_can_supply_summary_without_fingerprint(self):
        self.records.append(fact("untyped", "pending_items", "文字标记 [source_id:note:untyped]"))
        self.write_memory()
        self.assertEqual(self.lookup("note:untyped", accept_summary=True)["status"], "evidence_insufficient")
        self.assertEqual(self.lookup("note:summary", accept_summary=True)["level"], "card")
        self.case["episodes"][1]["summary"] += " [source_id:note:summary]"
        self.write_memory()
        self.assertEqual(self.lookup("note:summary", accept_summary=True)["status"], "evidence_insufficient")

    def test_lookup_verifies_only_matched_summary_dependencies_and_shares_budget(self):
        self.case["episodes"] = []
        summary = "合成双源结论 [source_id:artifact:matter] [source_id:artifact:project] [source_id:artifact:matter]"
        self.records = [
            fact("other", "active_goal", "不相关摘要 [source_id:artifact:judgment]"),
            fact("both", "confirmed_decisions", summary, matter_id="lantern-lab", summary_source_id="note:both"),
        ]
        self.write_memory()
        for source in ("artifact:matter", "note:both"):
            with self.subTest(source=source), patch.object(evidence, "verify", wraps=evidence.verify) as verify:
                result = self.lookup(source, accept_summary=True)
                self.assertEqual(result, {"status": "found", "level": "card", "content": summary})
                self.assertEqual([call.args[1].source_id for call in verify.call_args_list],
                                 ["artifact:matter", "artifact:project"])
        fallback = {"status": "found", "level": "matter_record", "content": "matter original"}
        self.assertEqual(self.lookup("artifact:matter", accept_summary=True, lookup_budget=2), fallback)
        self.assertEqual(self.lookup("note:both", accept_summary=True, lookup_budget=2)["status"],
                         recovery.INSUFFICIENT)
        with patch.object(evidence, "verify", wraps=evidence.verify) as verify:
            result = self.lookup("artifact:matter", accept_summary=True, byte_budget=recovery.MIN_BYTE_BUDGET)
            self.assertEqual(result, fallback)
            self.assertEqual([call.args[1].source_id for call in verify.call_args_list], ["artifact:matter"])
        registered = [identity for identity in self.identities if identity.source_id != "artifact:project"]
        self.assertEqual(self.lookup("artifact:matter", accept_summary=True, identities=registered), fallback)
        read_evidence = evidence._read_project_file

        def block_dependency(root, path, **options):
            if path == "project.txt":
                raise PermissionError("synthetic denial")
            return read_evidence(root, path, **options)

        with patch.object(evidence, "_read_project_file", side_effect=block_dependency):
            self.assertEqual(self.lookup("artifact:matter", accept_summary=True), fallback)
        (self.project / "project.txt").write_text("synthetic changed source", encoding="utf-8")
        self.assertEqual(self.lookup("artifact:matter", accept_summary=True), fallback)
        self.assertEqual(self.lookup("artifact:project", accept_summary=True),
                         {"status": recovery.INSUFFICIENT, "reason": "file_stale"})
        self.state.configure("off", user_confirmed=True)
        with patch.object(evidence, "verify", side_effect=AssertionError("evidence read without authorization")):
            self.assertEqual(self.lookup("artifact:matter", accept_summary=True),
                             {"status": recovery.INSUFFICIENT, "reason": "authorization"})

    def test_lookup_episode_summary_includes_judgment_dependencies(self):
        item = next(row for row in self.case["episodes"] if row["id"] == "E-LAMP")
        judgment = next(row for row in self.case["judgments"] if row["id"] in item["related_judgments"])
        judgment["basis"] = ["直接证据：合成 [source_id:artifact:judgment]"]
        self.write_memory()
        result = self.lookup("artifact:matter", accept_summary=True, lookup_budget=4)
        self.assertEqual(result, {"status": "found", "level": "card", "content": item["summary"]})
        result = self.lookup("artifact:matter", accept_summary=True, lookup_budget=3)
        self.assertEqual(result["level"], "matter_record")

    def test_change_requires_reevaluation_and_late_lookup_returns_no_content(self):
        path = self.project / "judgment.txt"
        path.write_text("changed and unverified", encoding="utf-8")
        result = self.recover()
        self.assertIn({"source_id": "artifact:judgment", "status": "stale"}, result["evidence_status"])
        self.assertTrue(next(row for row in result["judgments"] if row["id"] == "J-TIDE")["requires_recheck"])
        self.assertTrue(next(row for row in result["confirmed_decisions"] if row["id"] == "E-TIDE")["requires_recheck"])
        refused = self.lookup("artifact:judgment", accept_summary=True)
        self.assertEqual(refused, {"status": "evidence_insufficient", "reason": "file_stale"})

    def test_observation_reads_only_a_referenced_file(self):
        def observe(name):
            return recovery.observe(self.state, self.selection, "artifact:" + name, name + ".txt",
                                    project_root=self.project, byte_budget=4096, lookup_budget=3)

        with patch.object(evidence, "observe", wraps=evidence.observe) as callback:
            self.assertEqual(observe("project"), {"status": "unknown", "reason": "source_not_linked"})
            callback.assert_not_called()
            result = observe("matter")
            self.assertEqual(evidence.Identity.from_mapping(result).sha256, self.identities[1].sha256)
            self.assertEqual(result["relative_path"], "matter.txt")
            self.assertEqual(result["status"], "valid")
            self.assertNotIn(str(self.project), json.dumps(result))

    def test_cli_wire_format_and_exact_scope(self):
        result = subprocess.run([
            sys.executable, str(ROOT / "scripts/recovery_context.py"), "recover",
            "--memory-dir", str(self.memory), "--accept-saved", "--state-read", "--body-read",
            "--byte-budget", "265", "--lookup-budget", "1",
        ], input=json.dumps({"project": PROJECT, "as_of": FIXTURE["as_of"], "matters": []}).encode(),
           capture_output=True, check=True)
        self.assertLessEqual(len(result.stdout), 265)
        self.assertTrue(json.loads(result.stdout)["truncated"])
        self.assertEqual(json.loads(result.stdout)["unresolved_conflicts"], [])

    def test_cli_writes_utf8_at_the_exact_whole_record_boundary(self):
        self.case["episodes"] = []
        content = '限' * 80 + ' ASCII "样件"\\位置\n下一行\t🧪'
        self.records = [fact("limit", "hard_constraints", content)]
        self.write_memory()
        card = recovery.empty_card()
        card["hard_constraints"] = [{"id": "limit", "text": content, "matter_id": None}]
        card["sources"] = ["memory:limit"]
        expected = json.dumps(card, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        legacy = json.dumps(card, ensure_ascii=True, separators=(",", ":")).encode("utf-8")
        self.assertLess(len(expected), 585)
        self.assertGreater(len(legacy), 585)
        self.assertIn("限".encode("utf-8") * 80, expected)
        self.assertIn(b'\\n', expected)
        self.assertIn(b'\\"', expected)
        for limit in (recovery.MIN_BYTE_BUDGET, len(expected) - 1, len(expected), 585):
            with self.subTest(limit=limit):
                result = subprocess.run([
                    sys.executable, str(ROOT / "scripts/recovery_context.py"), "recover",
                    "--memory-dir", str(self.memory), "--accept-saved", "--state-read", "--body-read",
                    "--byte-budget", str(limit), "--lookup-budget", "1",
                ], input=json.dumps({"project": PROJECT, "matters": []}).encode("utf-8"),
                   capture_output=True, check=True)
                self.assertLessEqual(len(result.stdout), limit)
                if limit >= len(expected):
                    self.assertEqual(result.stdout, expected)
                else:
                    self.assertEqual(json.loads(result.stdout), {**recovery.empty_card(), "truncated": True})

    def test_wire_encoding_preserves_ascii_and_escaped_surrogates(self):
        self.assertEqual(recovery.encode({"text": "ASCII"}), b'{"text":"ASCII"}')
        content = "汉\ud800"
        wire = recovery.encode({"text": content})
        self.assertIn("汉".encode("utf-8"), wire)
        self.assertIn(b"\\ud800", wire)
        self.assertEqual(json.loads(wire)["text"], content)


class EvidenceIdentityTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.project = self.base / "project"
        self.project.mkdir()
        self.path = self.project / "config.json"
        self.path.write_bytes(b"original")
        self.identity = evidence.observe(self.project, "artifact:config", self.path.name)

    def test_valid_stale_missing_and_unreadable(self):
        self.assertEqual(evidence.verify(self.project, self.identity), ("valid", b"original"))
        self.path.write_bytes(b"modified")
        self.assertEqual(evidence.verify(self.project, self.identity), ("stale", None))
        self.path.unlink()
        self.assertEqual(evidence.verify(self.project, self.identity), ("missing", None))
        with patch.object(evidence, "_read_project_file", side_effect=PermissionError):
            self.assertEqual(evidence.verify(self.project, self.identity), ("unknown", None))

    def test_nonfiles_oversize_out_of_scope_and_memory_directories_are_inaccessible(self):
        legal = self.identity.to_dict()
        for name in ("../private", "C:/private", "x/file:stream", "dir\\file", "a/../b", "COM1.txt"):
            with self.subTest(name=name), self.assertRaises(evidence.EvidenceError):
                evidence.Identity.from_mapping({**legal, "relative_path": name})
        self.assertEqual(evidence.verify(self.project, self.identity, excluded=self.project), ("unknown", None))
        self.path.write_bytes(b"x" * (evidence.FILE_LIMIT + 1))
        self.assertEqual(evidence.verify(self.project, self.identity), ("unknown", None))

    def test_symlink_or_windows_junction_outside_scope(self):
        outside = self.base / "outside"
        outside.mkdir()
        (outside / "config.json").write_bytes(b"original")
        link = self.project / "linked"
        try:
            link.symlink_to(outside, target_is_directory=True)
        except OSError:
            if sys.platform != "win32":
                self.skipTest("symlinks unavailable")
            result = subprocess.run(["cmd.exe", "/c", "mklink", "/J", str(link), str(outside)],
                                    capture_output=True)
            if result.returncode:
                self.skipTest("junctions unavailable")
        identity = evidence.Identity.from_mapping({**self.identity.to_dict(), "relative_path": "linked/config.json"})
        self.assertEqual(evidence.verify(self.project, identity), ("unknown", None))


if __name__ == "__main__":
    unittest.main()
