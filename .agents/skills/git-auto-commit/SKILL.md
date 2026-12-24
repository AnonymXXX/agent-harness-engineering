---
name: git-auto-commit
description: Analyze git status and diffs, group related changes into safe commits, stage files conservatively, and create clean commit history without interactive patching. Use when the user asks to commit code, submit current changes, auto-generate commit messages, split unrelated changes into multiple commits, or cleanly commit staged and unstaged work in a repository. Also load it before every automatic or routine content commit, such as the commit at the end of a task, even when the user did not ask to commit.
---

# Git Auto Commit

This skill covers commit grouping and messages. The global Git workflow governs isolation, preflight and push authorization.

## Inspect Repository State

- If the target directory is not a Git repository and the user asks to commit, run `git init` automatically before inspecting changes.
- After auto-initializing, verify `git config user.name` and `git config user.email` resolve. If either is missing, stop and ask the user to configure Git identity before committing.
- Do not set project-level Git identity during auto-init; rely on normal global Git config resolution.
- Run `git status --short`, `git diff --staged`, and `git diff` before deciding what to commit.
- Treat staged content as an intentional boundary when it already forms a coherent change.
- Ignore generated artifacts unless they are clearly required for the requested commit.

## Decide Commit Groups

- Group by user requirement and independently meaningful behavior, not by file type or directory. Code, tests, documentation, configuration, and required generated output for one requirement belong together.
- Keep unrelated requirements and user work separate; prefer the smallest number of coherent commits.
- Do not use `git add -p` or stage a mixed file wholesale. When task changes are attributable, reconstruct only those changes in a clean worktree from a verified base, or apply a reviewed non-interactive task patch to an isolated index. Check the resulting staged diff and preserve the original working file and any pre-existing staged boundary. Ask only when attribution, a required dependency, or the intended result remains unresolved.
- Respect an existing staged boundary when it forms a coherent authorized change.

## Converge One Requirement

- Default to one final content commit for the current user requirement and its continuous feedback. Small fixes, style adjustments, and review corrections for the same outcome belong in that commit.
- Do not interpret "one requirement" as "everything currently changed": unrelated requirements, independent business changes, and unrelated user work remain separate commits.
- Avoid creating a commit after every feedback round. Finish and validate a coherent requirement before its first publication whenever practical.
- If the requirement already has one unshared commit, amend it for later corrections when doing so is safe. If it has multiple unshared local checkpoint commits, squash them into one before the first push or MR/PR.
- After amend, squash, or rebase changes the tested commit, rerun the relevant validation and `git diff --check`.
- Treat a branch that already exists on a remote as shared. Never automatically rebase, amend, or force-push shared history; prefer MR/PR squash so the target receives one content commit. Require separate explicit authorization before `--force-with-lease`.
- Allow a platform-required merge commit, but keep only one content commit for the requirement. Never rewrite an already integrated target branch solely to clean old history.

## Stage Safely

- Prefer `git add <path>` or an explicit list of paths.
- Use `git add .` only when every changed file belongs to the same logical change.
- Never use `git add -p`.
- Use non-interactive git commands only.
- Never use destructive reset or checkout commands just to force a clean tree.

## Write Commit Messages

Use `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore` or `revert` with an imperative Chinese subject under 50 characters and no trailing period. A subject alone must fully explain one change. Mixed behavior, multiple modules, code plus docs, generated deliverables with sources or configuration with a feature or fix require a body. For any body follow [message format and verification](references/git-commit-command.md). Fix hook failures without bypassing them.

## Execute Commits

- If the user clearly asks to commit changes, do not pause for confirmation.
- Commit one requirement-level logical group at a time, then rerun `git status --short`.
- Continue until the requested changes are committed or the remaining files are intentionally left out.
- Respect an existing staged set unless it is obviously broken and the user explicitly asks for regrouping.
- For a requested push or a potentially eligible automatic update, follow [Remote Integration](../../../.codex/docs/workflows/git-remote.md#remote-integration) for authorization, commit convergence, validation and preflight.
- If push fails, report the exact error and keep the local commit intact.

## Report Results

For explicit Git requests, give the commit hashes and subjects, validation, remaining changes and actual local/remote state. For routine edits report the user-visible result and evidence. Always flag missing requested delivery, relevant exclusions, failures and external actions. Keep unrelated work out of the summary.
