# Git Workflow

Read only the stages that apply. For one local commit on the intended target, use this entry and `git-auto-commit`. Check whether remote integration is due before stopping.

## Before Editing

Resolve symlinks with `realpath` and inspect the real Git repository root, current branch, worktree list, status and relevant diff. Record the starting OID and intended local integration target. Keep the current branch and unrelated work intact. Reuse a suitable task checkout without nesting another one.

## When To Use A Worktree

Default to the main working directory in either risk lane. Try scoped edits, explicit file ownership, targeted staging, separate build output or a reviewed isolated index first. Create a worktree only if at least one condition holds.

- The user or project explicitly requires it.
- Concurrent edits or incompatible branches cannot safely share a checkout.
- Builds, generators or experiments would otherwise overwrite existing work.
- The required baseline or commit range cannot otherwise be isolated from unrelated changes.

Dirty files, separable edits in one file, task size, duration, interruption risk and configuration, deployment or security labels alone do not justify isolation. Ask about unresolved ownership or product decisions. Before creating a worktree, state the conflict and why narrower measures fail, then follow [base selection and setup](git-local.md#before-editing). Isolation never changes validation or authorization.

## After Completing The Task

1. Validate. Unless the work is exploratory, temporary, explicitly excluded from commit or awaiting requested diff inspection, load `git-auto-commit` and commit once per requirement. Check the staged diff for task ownership and report proportionate validation first. Summarize medium or large changes before committing without waiting. Never stage a mixed file wholesale.
2. For an explicit remote request or a potentially eligible automatic update, follow [Remote Integration](git-remote.md#remote-integration) before local synchronization. After remote integration, fetch the target again and verify it contains the task commit. A divergent local target alone neither requires an MR nor blocks a safe remote update.
3. On the intended local target the validated commit completes local integration. For a separate task branch or synchronization after a remote update, apply [Local Auto-Merge](git-local.md#local-auto-merge). Preserve an unsafe local target. Rerun relevant validation after a rebase or integration changes the tested commit.
4. Only for task worktrees or branches, follow [Cleanup Choice](git-cleanup.md#cleanup-choice) after verified containment and any authorized remote work. See [ledger](git-cleanup.md#long-running-worktree-ledger) for unattended unfinished work.

## Stop And Ask

Stop only the affected operation, and only when necessary input or authorization remains unresolved after safe preparation; keep doing independent authorized work. Ask before the affected operation when:

- the integration branch or remote target is ambiguous;
- existing changes cannot be attributed or isolated without overwriting user work or including unauthorized dependencies (an unrelated dirty file is not a reason);
- validation stays blocked after reasonable diagnosis and the next step needs new scope, authority, or unavailable input (a repairable failure is simply fixed);
- a conflict needs a product, contract, ownership, or authorization decision. Resolve mechanical conflicts within the authorized task when repository evidence determines the result, preserving both sides' intent and rerunning affected checks. Never use conflict resolution to discard user changes, rewrite shared history, or bypass `STOP` or `MR_REQUIRED`;
- preflight returns `STOP`, or target movement repeatedly prevents a stable update;
- the remote operation is required but no current-task or persistent authorization covers it, or a branch update would trigger production, publication, migration, or another uncovered side effect;
- integration would need a force push, reset, rebasing a shared branch, deleting unmerged work, changing branch protection or repository settings, or bypassing platform approval.

An optional unauthorized push is reported as not performed and does not block local completion. Never bypass `STOP`, `MR_REQUIRED`, protected user state, or external-action boundaries.
