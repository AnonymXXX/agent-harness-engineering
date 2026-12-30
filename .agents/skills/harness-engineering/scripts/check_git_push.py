#!/usr/bin/env python3
"""PreToolUse hook: enforce Harness Git push boundaries across Codex, Claude Code, agy, and Pi.

Verdicts:
- allow: non-push commands, dry-run pushes, or normal non-forced pushes to origin/{dev,develop,test,uat}.
- deny: pushing local agent task branches (codex/*, claude/*, pi/*, agy/*) as remote branches,
  or using --all / --mirror.
- ask: any push outside the persistent non-production allowlist (main/master/release/prod/custom
  branches, tags, force pushes, remote deletes, --no-verify, hook-path overrides, non-origin remotes,
  or shell-expanded/unresolvable targets).

Output formats (--format):
- claude / codex (default claude): exit 2 + stderr on deny; PreToolUse JSON permissionDecision=ask
  on ask; exit 0 with empty stdout on allow.
- agy: exit 0 with Antigravity protojson {"decision": "allow" | "deny" | "force_ask", ...}.
- json: exit 0 with {"decision": "allow" | "deny" | "ask", "reason": "..."} (used by Pi extension).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import subprocess
import sys
from typing import Any, Sequence

ALLOWLIST_BRANCHES = frozenset({"dev", "develop", "test", "uat"})
TASK_PREFIXES = ("codex/", "claude/", "pi/", "agy/")
SEPARATORS = {"&&", "||", ";", "|", "&", "\n"}
HEREDOC = re.compile(r"<<-?\s*(['\"]?)(\w+)\1[^\n]*\n(.*?)\n[ \t]*\2[ \t]*(?:\n|$)", re.S)

GLOBAL_GIT_VALUE_OPTS = frozenset({
    "-C",
    "-c",
    "--git-dir",
    "--work-tree",
    "--namespace",
    "--super-prefix",
    "--config-env",
})
PUSH_VALUE_OPTS = frozenset({
    "--repo",
    "--receive-pack",
    "--exec",
    "-o",
    "--push-option",
})
FORCE_OPTS = frozenset({
    "--force",
    "--force-with-lease",
    "--force-if-includes",
})
DELETE_OPTS = frozenset({"--delete"})
SENSITIVE_OPTS = frozenset({"--tags", "--follow-tags", "--prune", "--no-verify"})


def _strip_heredocs(text: str) -> str:
    pieces: list[str] = []
    last = 0
    for idx, match in enumerate(HEREDOC.finditer(text)):
        pieces.append(text[last : match.start(3)])
        pieces.append(f"__HEREDOC_{idx}__")
        last = match.end(3)
    pieces.append(text[last:])
    return "".join(pieces).replace("\\\n", " ")


def _split_segments(command: str) -> list[list[str]]:
    lexer = shlex.shlex(_strip_heredocs(command), posix=True, punctuation_chars=";&|\n")
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    lexer.commenters = ""
    segments: list[list[str]] = [[]]
    for token in lexer:
        if token in SEPARATORS or set(token) <= set(";&|\n"):
            segments.append([])
        else:
            segments[-1].append(token)
    return [s for s in segments if s]


def _has_shell_expansion(token: str) -> bool:
    return "$" in token or "`" in token


def _strip_heads(ref: str) -> str:
    return ref[len("refs/heads/") :] if ref.startswith("refs/heads/") else ref


def _is_task_branch(name: str) -> bool:
    return _strip_heads(name).startswith(TASK_PREFIXES)


def _git_stdout(gitdir: str, *args: str) -> str | None:
    try:
        res = subprocess.run(
            ["git", "-C", gitdir, *args],
            capture_output=True,
            text=True,
            timeout=3,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if res.returncode != 0:
        return None
    return res.stdout.strip()


def _current_branch(gitdir: str) -> str | None:
    return _git_stdout(gitdir, "symbolic-ref", "--quiet", "--short", "HEAD")


def _branch_remote(gitdir: str, branch: str) -> str | None:
    return _git_stdout(gitdir, "config", "--get", f"branch.{branch}.remote")


def _branch_merge(gitdir: str, branch: str) -> str | None:
    return _git_stdout(gitdir, "config", "--get", f"branch.{branch}.merge")


def _evaluate_push_segment(
    push_args: list[str],
    gitdir: str,
    *,
    hooks_overridden: bool,
) -> tuple[str, str]:
    """Return (decision, reason) where decision is allow | ask | deny."""
    deny_reasons: list[str] = []
    ask_reasons: list[str] = []
    dry_run = False
    has_delete_flag = False
    repo_opt: str | None = None
    positionals: list[str] = []

    if hooks_overridden:
        ask_reasons.append("命令覆写了 Git 钩子路径（core.hooksPath），需人工确认")

    i = 0
    after_dd = False
    while i < len(push_args):
        arg = push_args[i]
        nxt = push_args[i + 1] if i + 1 < len(push_args) else None

        if after_dd:
            positionals.append(arg)
            i += 1
            continue
        if arg == "--":
            after_dd = True
            i += 1
            continue

        if arg in ("-n", "--dry-run"):
            dry_run = True
            i += 1
            continue
        if arg in ("--all", "--mirror"):
            deny_reasons.append(f"禁止使用 `git push {arg}`（会把本地任务分支或未授权分支一并推上远端）")
            i += 1
            continue
        if arg in FORCE_OPTS or arg.startswith("--force-with-lease="):
            ask_reasons.append(f"包含强制推送参数 `{arg}`，须获本次明确授权")
            i += 1
            continue
        if arg in DELETE_OPTS:
            has_delete_flag = True
            ask_reasons.append("包含删除远端引用参数 `--delete`，须获明确授权")
            i += 1
            continue
        if arg in SENSITIVE_OPTS:
            ask_reasons.append(f"包含需授权参数 `{arg}`，须人工确认")
            i += 1
            continue
        if arg in PUSH_VALUE_OPTS:
            if arg == "--repo" and nxt is not None:
                repo_opt = nxt
            i += 2 if nxt is not None else 1
            continue
        if arg.startswith("--repo="):
            repo_opt = arg.split("=", 1)[1]
            i += 1
            continue
        if arg.startswith(("--receive-pack=", "--exec=", "--push-option=", "--recurse-submodules=", "--signed=")):
            i += 1
            continue
        if arg.startswith("--"):
            i += 1
            continue
        if arg.startswith("-") and len(arg) > 1:
            # Short option cluster such as -uf, -dn, -ofoo
            for pos, flag in enumerate(arg[1:], start=1):
                if flag == "n":
                    dry_run = True
                elif flag == "f":
                    ask_reasons.append("包含强制推送参数 `-f`，须获本次明确授权")
                elif flag == "d":
                    has_delete_flag = True
                    ask_reasons.append("包含删除远端引用参数 `-d`，须获明确授权")
                elif flag == "o":
                    if pos == len(arg) - 1 and nxt is not None:
                        i += 1
                    break
            i += 1
            continue

        positionals.append(arg)
        i += 1

    if dry_run:
        return "allow", ""

    if repo_opt is not None:
        remote: str | None = repo_opt
        refspecs = positionals
    elif positionals:
        remote = positionals[0]
        refspecs = positionals[1:]
    else:
        remote = None
        refspecs = []

    if remote is not None:
        if _has_shell_expansion(remote):
            ask_reasons.append(f"远端名称含动态变量 `{remote}`，需人工确认")
        elif remote != "origin":
            ask_reasons.append(f"推送目标远端为 `{remote}`（非 `origin`），须获明确授权")

    if not refspecs:
        cur = _current_branch(gitdir)
        if cur is None:
            ask_reasons.append("未显式指定分支且无法确定当前分支，需人工确认")
        elif _is_task_branch(cur):
            deny_reasons.append(
                f"当前位于任务分支 `{cur}`，任务分支仅留本地，禁止直接推送。"
                "请用 `git push origin <task-branch>:<target>` 更新目标分支。"
            )
        else:
            eff_remote = remote or _branch_remote(gitdir, cur)
            merge_ref = _branch_merge(gitdir, cur)
            eff_dst = _strip_heads(merge_ref) if merge_ref else cur
            if _is_task_branch(eff_dst):
                deny_reasons.append(
                    f"上游分支 `{eff_dst}` 为任务分支，禁止推送到远端。"
                )
            elif eff_remote != "origin":
                ask_reasons.append(f"未确认远端为 `origin`（当前解析为 `{eff_remote or '未知'}`），需人工确认")
            elif eff_dst not in ALLOWLIST_BRANCHES:
                ask_reasons.append(f"目标分支 `{eff_dst}` 不在长期授权非生产白名单（dev/develop/test/uat）内，须获明确授权")
    else:
        for raw_spec in refspecs:
            if _has_shell_expansion(raw_spec):
                ask_reasons.append(f"推送引用 `{raw_spec}` 含动态变量，需人工确认")
                continue
            spec = raw_spec
            if spec.startswith("+"):
                ask_reasons.append(f"引用 `{raw_spec}` 带 `+` 强制推送前缀，须获本次明确授权")
                spec = spec[1:]
            if has_delete_flag:
                ask_reasons.append(f"将删除远端引用 `{spec}`，须获明确授权")
                continue
            if ":" in spec:
                src, dst = spec.split(":", 1)
                if not dst:
                    ask_reasons.append(f"引用 `{raw_spec}` 含空目标（删除或隐式目标），需人工确认")
                    continue
                if not src:
                    ask_reasons.append(f"引用 `{raw_spec}` 将删除远端 `{dst}`，须获明确授权")
                    continue
            else:
                src, dst = spec, spec

            if dst.startswith("refs/tags/"):
                ask_reasons.append(f"推送标签 `{dst}` 须获本次明确授权")
                continue
            if dst in ("HEAD", "@"):
                cur = _current_branch(gitdir)
                if cur is None:
                    ask_reasons.append(f"无法解析 `{raw_spec}` 对应的当前分支，需人工确认")
                    continue
                dst_branch = cur
            elif dst.startswith("refs/heads/"):
                dst_branch = _strip_heads(dst)
            elif dst.startswith("refs/"):
                ask_reasons.append(f"推送非分支引用 `{dst}` 须获明确授权")
                continue
            else:
                dst_branch = dst

            if _is_task_branch(dst_branch):
                deny_reasons.append(
                    f"禁止将任务分支 `{dst_branch}` 推送到远端（任务分支仅留本地）。"
                    "请用 `git push origin <task-branch>:<target>` 直接更新目标分支。"
                )
            elif dst_branch not in ALLOWLIST_BRANCHES:
                ask_reasons.append(
                    f"目标分支或标签 `{dst_branch}` 不在长期授权非生产白名单（dev/develop/test/uat）内，须获明确授权"
                )

    if deny_reasons:
        return "deny", "；".join(dict.fromkeys(deny_reasons))
    if ask_reasons:
        return "ask", "；".join(dict.fromkeys(ask_reasons))
    return "allow", ""


def evaluate_command(command: str, cwd: str) -> dict[str, str]:
    """Evaluate a shell command string and return {decision: allow|ask|deny, reason: str}."""
    if not isinstance(command, str) or "git" not in command or "push" not in command:
        return {"decision": "allow", "reason": ""}
    try:
        segments = _split_segments(command)
    except ValueError:
        return {"decision": "allow", "reason": ""}

    workdir = cwd or os.getcwd()
    deny_reasons: list[str] = []
    ask_reasons: list[str] = []

    for tokens in segments:
        if not tokens:
            continue
        if tokens[0] == "cd" and len(tokens) > 1 and not _has_shell_expansion(tokens[1]):
            workdir = os.path.join(workdir, os.path.expanduser(tokens[1]))
            continue

        idx = 0
        while idx < len(tokens) and (
            re.match(r"^\w+=", tokens[idx]) or tokens[idx] in ("env", "command")
        ):
            idx += 1
        if idx >= len(tokens):
            continue
        program = os.path.basename(tokens[idx])
        if program in ("sh", "bash", "zsh") and idx + 2 < len(tokens) and tokens[idx + 1] in ("-c", "-lc"):
            nested = evaluate_command(tokens[idx + 2], workdir)
            if nested["decision"] == "deny" and nested["reason"]:
                deny_reasons.append(nested["reason"])
            elif nested["decision"] == "ask" and nested["reason"]:
                ask_reasons.append(nested["reason"])
            continue
        if program != "git":
            continue
        idx += 1
        gitdir = workdir
        hooks_overridden = False
        while idx < len(tokens) and tokens[idx].startswith("-"):
            opt = tokens[idx]
            if opt in GLOBAL_GIT_VALUE_OPTS and idx + 1 < len(tokens):
                val = tokens[idx + 1]
                if opt == "-C" and not _has_shell_expansion(val):
                    gitdir = os.path.join(workdir, os.path.expanduser(val))
                elif opt == "-c" and "hookspath" in val.lower():
                    hooks_overridden = True
                idx += 2
            else:
                if opt.startswith("-c") and "hookspath" in opt.lower():
                    hooks_overridden = True
                idx += 1
        if idx >= len(tokens) or tokens[idx] != "push":
            continue

        decision, reason = _evaluate_push_segment(
            tokens[idx + 1 :],
            gitdir,
            hooks_overridden=hooks_overridden,
        )
        if decision == "deny" and reason:
            deny_reasons.append(reason)
        elif decision == "ask" and reason:
            ask_reasons.append(reason)

    if deny_reasons:
        return {"decision": "deny", "reason": "；".join(dict.fromkeys(deny_reasons))}
    if ask_reasons:
        return {"decision": "ask", "reason": "；".join(dict.fromkeys(ask_reasons))}
    return {"decision": "allow", "reason": ""}


def extract_command_and_cwd(payload: object, fmt: str) -> tuple[str, str]:
    if not isinstance(payload, dict):
        return "", os.getcwd()
    if fmt == "agy":
        call = payload.get("toolCall")
        if not isinstance(call, dict) or call.get("name") != "run_command":
            return "", os.getcwd()
        args = call.get("args") if isinstance(call.get("args"), dict) else {}
        cmd = args.get("CommandLine") if isinstance(args.get("CommandLine"), str) else ""
        cwd = args.get("Cwd") or payload.get("cwd") or os.getcwd()
        return cmd, cwd if isinstance(cwd, str) else os.getcwd()

    tool_input = payload.get("tool_input")
    if not isinstance(tool_input, dict):
        return "", os.getcwd()
    cmd = tool_input.get("command") if isinstance(tool_input.get("command"), str) else ""
    cwd = payload.get("cwd") or os.getcwd()
    return cmd, cwd if isinstance(cwd, str) else os.getcwd()


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--format",
        choices=("claude", "codex", "agy", "json"),
        default="claude",
    )
    args = parser.parse_args(argv)
    try:
        payload = json.load(sys.stdin)
    except ValueError:
        payload = None

    command, cwd = extract_command_and_cwd(payload, args.format)
    result = evaluate_command(command, cwd)
    decision, reason = result["decision"], result["reason"]

    if args.format == "agy":
        if decision == "allow":
            print(json.dumps({"decision": "allow"}))
        elif decision == "deny":
            print(json.dumps({"decision": "deny", "reason": reason}, ensure_ascii=False))
        else:
            print(json.dumps({"decision": "force_ask", "reason": reason}, ensure_ascii=False))
        return 0

    if args.format == "json":
        print(json.dumps(result, ensure_ascii=False))
        return 0

    # claude / codex PreToolUse contract
    if decision == "allow":
        return 0
    if decision == "deny":
        print(f"推送被 Harness 守卫拦下：{reason}", file=sys.stderr)
        return 2
    output: dict[str, Any] = {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": f"Harness 推送守卫：{reason}",
        }
    }
    print(json.dumps(output, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
