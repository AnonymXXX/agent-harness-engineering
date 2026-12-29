---
name: git-auto-commit
description: Group and commit Git changes, write commit messages and review staged scope. Apply before every content commit or amend, including automatic commits.
---

# Git Auto Commit

## Scope and staging

Reuse current instructions only while complete and unchanged. Before **each** commit or amend, verify authorization, ownership and current state with `git status --short`, `git diff --staged` and `git diff`. No extra approval is needed for a clearly authorized commit.

- If explicitly asked to commit in a non-repository, initialize it with `git init`. After initialization verify `user.name` and `user.email` resolve. If missing, ask the user to configure identity. Never set project identity automatically.
- Group by independent user requirement. Include related code, tests, docs, config and required generated outputs. Exclude unrelated work and other artifacts. Respect coherent staged changes unless the user explicitly requests regrouping.
- Prefer explicit `git add <paths>`. Use `git add .` only if every change belongs. Use non-interactive commands. Never reset or check out destructively to clean up.
- Do not use `git add -p` or stage a mixed file wholesale. When ownership is clear, reconstruct only those changes in a clean worktree or apply a reviewed non-interactive task patch to an isolated index. Check the staged diff and preserve the original working file and pre-existing staged boundary. Ask only about unresolved ownership, required dependencies or intended content.

## History

Aim for one final content commit per requirement including continuous feedback. Validate a coherent change before first publication. Amend only a safe unshared task commit. For multiple local checkpoints, converge before publication under [commit convergence](../../../.codex/docs/workflows/git-remote.md#commit-convergence-before-publication). Rerun relevant validation and `git diff --check` after amend, squash or rebase changes the tested commit.

A branch present on a remote is shared. Never automatically rewrite shared or integrated history. Prefer an authorized MR/PR squash, allowing a required merge commit. Force-pushing, including `--force-with-lease`, needs separate explicit permission.

## Commit and verify

- Use `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore` or `revert`. Explain the main change in an imperative Chinese subject under 50 characters without a trailing period. Put secondary changes in the body. Mixed behavior, multiple modules, code plus docs or feature/fix plus generated deliverables require a body. For a body follow [message format and verification](references/git-commit-command.md).
- Commit one group at a time. Fix hook failures without bypassing them. Recheck `git status --short` after each commit until requested work is committed and only intentional exclusions remain.
- For requested or potentially eligible pushes follow [Remote Integration](../../../.codex/docs/workflows/git-remote.md#remote-integration). Preserve local commits and report exact push errors.
- Explicit Git requests get hashes, subjects, validation, remaining changes and actual local/remote state. Routine edits get the user-visible outcome and evidence. Include relevant exclusions, failures and external actions.
