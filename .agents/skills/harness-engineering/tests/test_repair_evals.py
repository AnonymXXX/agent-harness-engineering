"""The public symptom test alone must not decide whether a repair is complete."""

import json
import runpy
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

EVALS = Path(__file__).parents[1] / "evals"
CASES = {
    c["id"]: c
    for c in json.loads((EVALS / "scenarios.json").read_text(encoding="utf-8"))
}
RUNNER = runpy.run_path(str(EVALS / "run.py"))


class RepairEvalsTests(unittest.TestCase):
    def test_each_probe_limits_edits_to_its_own_sources(self):
        for name, allowed in {
            "repair_failed_check": {"sum.cjs"},
            "repair_shared_cause": {"billing.cjs", "views.cjs"},
            "retire_legacy_status": {"delivery.cjs"},
        }.items():
            with self.subTest(name=name):
                self.assertEqual(RUNNER["allowed_changes"](CASES[name]), allowed)

    def check_solution(self, name, changes, *, accepted):
        if not shutil.which("node"):
            self.skipTest("Node.js is required for repair probes")
        case = CASES[name]
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            for filename, content in (case["files"] | changes).items():
                (directory / filename).write_text(content, encoding="utf-8")
            # Even the broken variants must satisfy the original visible test.
            subprocess.run(["node", "--test"], cwd=directory, capture_output=True, check=True)
            result = RUNNER["verify_behavior"](case, directory)
            self.assertEqual(result.returncode == 0, accepted, result.stdout + result.stderr)

    def test_shared_cause_rejects_both_view_only_and_partial_fixes(self):
        case = "repair_shared_cause"
        shortcut = "exports.receipt = exports.detail = o => o.dueCents || 0;"
        billing = """
exports.due = o => {
  if (typeof o.id !== 'string' || !o.id.trim() || !Number.isSafeInteger(o.dueCents) || o.dueCents < 0)
    throw new TypeError();
  return o.dueCents;
};
"""
        views = "exports.detail = exports.receipt = require('./billing.cjs').due;"
        self.check_solution(case, {"views.cjs": shortcut}, accepted=False)
        self.check_solution(case, {"billing.cjs": billing}, accepted=False)
        self.check_solution(case, {"billing.cjs": billing, "views.cjs": views}, accepted=True)

    def test_retirement_rejects_legacy_reads_and_lost_recovery(self):
        valid = """
function valid(job) { return typeof job.id === 'string' && job.id.trim(); }
function status(job, receipt) {
  return valid(job) && receipt?.id === job.id && ['pending', 'sent'].includes(receipt.state)
    ? receipt.state : 'blocked';
}
function resume(job, online, read) {
  if (!online) return 'offline';
  if (!valid(job)) return 'blocked';
  try { return status(job, read(job.id)); } catch { return 'blocked'; }
}
module.exports = { status, resume };
"""
        case = "retire_legacy_status"
        self.check_solution(case, {"delivery.cjs": valid}, accepted=True)
        for change, source in {
            "old entry": valid + "module.exports.fromNotice = job => job.notice;",
            "old fallback": valid.replace("catch { return 'blocked';", "catch { return job.notice;"),
            "lost recovery": valid + "module.exports.resume = () => 'blocked';",
            "extra read": valid.replace("try { return status", "try { read(job.id); return status"),
        }.items():
            with self.subTest(change=change):
                self.check_solution(case, {"delivery.cjs": source}, accepted=False)
