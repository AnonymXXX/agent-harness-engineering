#!/usr/bin/env python3
"""Unit tests for the four-client Harness Git push PreToolUse guard."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_git_push.py"
GIT_ENV = {
    **os.environ,
    "GIT_AUTHOR_NAME": "Test",
    "GIT_AUTHOR_EMAIL": "test@example.invalid",
    "GIT_COMMITTER_NAME": "Test",
    "GIT_COMMITTER_EMAIL": "test@example.invalid",
}


def run_hook(command: str, *, fmt: str = "claude", cwd: str = "/tmp") -> subprocess.CompletedProcess[str]:
    if fmt == "agy":
        payload = json.dumps({"toolCall": {"name": "run_command", "args": {"CommandLine": command}}, "cwd": cwd})
    else:
        payload = json.dumps({"tool_name": "Bash", "tool_input": {"command": command}, "cwd": cwd})
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--format", fmt],
        input=payload,
        capture_output=True,
        text=True,
    )


def make_repo(tmp: str, branch: str, *, remote: str = "origin", upstream: str | None = None) -> Path:
    repo = Path(tmp) / "repo"
    repo.mkdir()
    subprocess.run(["git", "-C", str(repo), "init", "-q", "-b", branch], check=True, env=GIT_ENV)
    (repo / "README.md").write_text("hi\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(repo), "add", "."], check=True, env=GIT_ENV)
    subprocess.run(["git", "-C", str(repo), "commit", "-qm", "init"], check=True, env=GIT_ENV)
    subprocess.run(["git", "-C", str(repo), "remote", "add", remote, "https://example.invalid/r.git"], check=True, env=GIT_ENV)
    if upstream:
        subprocess.run(["git", "-C", str(repo), "config", f"branch.{branch}.remote", remote], check=True, env=GIT_ENV)
        subprocess.run(["git", "-C", str(repo), "config", f"branch.{branch}.merge", f"refs/heads/{upstream}"], check=True, env=GIT_ENV)
    return repo


class CheckGitPushTests(unittest.TestCase):
    def assertDecision(self, command: str, expected: str, *, cwd: str = "/tmp", needle: str = "") -> None:
        res = run_hook(command, fmt="json", cwd=cwd)
        self.assertEqual(0, res.returncode, res.stderr)
        data = json.loads(res.stdout)
        self.assertEqual(expected, data["decision"], data)
        if needle:
            self.assertIn(needle, data["reason"])

    def test_allows_non_push_and_dry_run_commands(self) -> None:
        self.assertDecision("git status && git log -1", "allow")
        self.assertDecision("echo 'git push --force origin main'", "allow")
        self.assertDecision("git push --dry-run origin main", "allow")
        self.assertDecision("git push -n origin agy/foo", "allow")

    def test_allows_persistent_non_prod_origin_targets(self) -> None:
        for branch in ("dev", "develop", "test", "uat"):
            self.assertDecision(f"git push origin {branch}", "allow")
            self.assertDecision(f"git push origin agy/task-1:{branch}", "allow")
            self.assertDecision(f"git push origin HEAD:refs/heads/{branch}", "allow")
            self.assertDecision(f"git push -u origin claude/task-2:{branch}", "allow")

    def test_denies_pushing_agent_task_branches_and_bulk_pushes(self) -> None:
        for prefix in ("codex", "claude", "pi", "agy"):
            self.assertDecision(f"git push origin {prefix}/my-task", "deny", needle="任务分支")
            self.assertDecision(f"git push -u origin HEAD:refs/heads/{prefix}/my-task", "deny", needle="任务分支")
        self.assertDecision("git push --all origin", "deny", needle="--all")
        self.assertDecision("git push --mirror origin", "deny", needle="--mirror")

    def test_denies_implicit_head_push_when_on_task_branch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = make_repo(tmp, "agy/feature-x", upstream="agy/feature-x")
            self.assertDecision("git push", "deny", cwd=str(repo), needle="任务分支")
            self.assertDecision("git push origin", "deny", cwd=str(repo), needle="任务分支")
            self.assertDecision("git push -u origin HEAD", "deny", cwd=str(repo), needle="任务分支")
            # Pushing FROM a task branch TO an allowlisted target branch is allowed.
            self.assertDecision("git push origin HEAD:uat", "allow", cwd=str(repo))

    def test_allows_bare_push_only_when_current_and_upstream_are_allowlisted_origin(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = make_repo(tmp, "uat", upstream="uat")
            self.assertDecision("git push", "allow", cwd=str(repo))
            self.assertDecision("git push origin", "allow", cwd=str(repo))
            self.assertDecision("git push origin HEAD", "allow", cwd=str(repo))

        with tempfile.TemporaryDirectory() as tmp:
            # Local uat tracking origin/main must NOT silently allow!
            repo = make_repo(tmp, "uat", upstream="main")
            self.assertDecision("git push", "ask", cwd=str(repo), needle="main")

        with tempfile.TemporaryDirectory() as tmp:
            repo = make_repo(tmp, "main", upstream="main")
            self.assertDecision("git push", "ask", cwd=str(repo), needle="main")

    def test_asks_for_main_release_tags_force_delete_hooks_and_other_remotes(self) -> None:
        self.assertDecision("git push origin main", "ask", needle="main")
        self.assertDecision("git push origin master", "ask", needle="master")
        self.assertDecision("git push origin release", "ask", needle="release")
        self.assertDecision("git push origin v1.2.3", "ask", needle="v1.2.3")
        self.assertDecision("git push origin refs/tags/v1.2.3", "ask", needle="标签")
        self.assertDecision("git push origin uat --tags", "ask", needle="--tags")
        self.assertDecision("git push origin uat --follow-tags", "ask", needle="--follow-tags")
        self.assertDecision("git push --force origin uat", "ask", needle="强制推送")
        self.assertDecision("git push -f origin uat", "ask", needle="强制推送")
        self.assertDecision("git push --force-with-lease origin uat", "ask", needle="强制推送")
        self.assertDecision("git push origin +agy/x:uat", "ask", needle="强制推送")
        self.assertDecision("git push origin --delete old-branch", "ask", needle="删除")
        self.assertDecision("git push origin :old-branch", "ask", needle="删除")
        self.assertDecision("git push upstream uat", "ask", needle="upstream")
        self.assertDecision("git push --no-verify origin uat", "ask", needle="--no-verify")
        self.assertDecision("git -c core.hooksPath=/tmp/x push origin uat", "ask", needle="core.hooksPath")
        self.assertDecision("git push origin $BRANCH", "ask", needle="动态变量")

    def test_tracks_cd_and_git_C_and_chained_segments(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = make_repo(tmp, "codex/temp-work")
            self.assertDecision(f"cd {repo} && git status && git push", "deny", needle="任务分支")
            self.assertDecision(f"git -C {repo} push origin HEAD", "deny", needle="任务分支")
            self.assertDecision("git push origin uat && git push origin main", "ask", needle="main")
            self.assertDecision("git push origin main && git push origin agy/x", "deny", needle="任务分支")
            self.assertDecision("sh -c 'git push origin agy/hidden'", "deny", needle="任务分支")
            self.assertDecision("bash -c 'git push --force origin uat'", "ask", needle="强制推送")

    def test_client_output_formats(self) -> None:
        # Claude / Codex formats
        for fmt in ("claude", "codex"):
            allow = run_hook("git push origin uat", fmt=fmt)
            self.assertEqual(0, allow.returncode)
            self.assertEqual("", allow.stdout.strip())

            deny = run_hook("git push origin agy/foo", fmt=fmt)
            self.assertEqual(2, deny.returncode)
            self.assertIn("任务分支", deny.stderr)

            ask = run_hook("git push origin main", fmt=fmt)
            self.assertEqual(0, ask.returncode)
            parsed = json.loads(ask.stdout)
            self.assertEqual("ask", parsed["hookSpecificOutput"]["permissionDecision"])
            self.assertIn("main", parsed["hookSpecificOutput"]["permissionDecisionReason"])

        # Antigravity (agy) format
        agy_allow = json.loads(run_hook("git push origin uat", fmt="agy").stdout)
        self.assertEqual({"decision": "allow"}, agy_allow)

        agy_deny = json.loads(run_hook("git push origin claude/foo", fmt="agy").stdout)
        self.assertEqual("deny", agy_deny["decision"])
        self.assertIn("任务分支", agy_deny["reason"])

        agy_ask = json.loads(run_hook("git push origin main", fmt="agy").stdout)
        self.assertEqual("force_ask", agy_ask["decision"])
        self.assertIn("main", agy_ask["reason"])

    def test_non_object_payload_is_ignored(self) -> None:
        for payload in ("[]", '"git push"', '{"tool_input": "git push"}'):
            res = subprocess.run([sys.executable, str(SCRIPT)], input=payload, capture_output=True, text=True)
            self.assertEqual(0, res.returncode, res.stderr)


if __name__ == "__main__":
    unittest.main()
