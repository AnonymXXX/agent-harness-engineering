# Git Workflow

Use only the stages that apply. A direct local commit needs this entry and `git-auto-commit`. Still check remote eligibility.

## Before Editing

Resolve symlinks with `realpath`. Inspect the real Git repository root, branch, worktrees, status and relevant diff. Record starting OID and local target. Preserve the current branch and unrelated work. Reuse a suitable checkout without nesting.

## When To Use A Worktree

Default to the main checkout. Prefer scoped edits, explicit ownership, targeted staging, separate outputs or a reviewed isolated index. Create a worktree only when:

- The user or project explicitly requires it.
- Concurrent edits or incompatible branches cannot safely share a checkout.
- Builds, generators or experiments would otherwise overwrite existing work.
- The required baseline or commit range cannot otherwise be isolated from unrelated changes.

Dirt, separable edits, task size, duration, interruption risk or risk labels alone never justify isolation. Clarify unresolved ownership or product decisions. Before creation, explain why narrower measures fail and follow [base selection and setup](git-local.md#before-editing). Validation and authorization stay unchanged.

## After Completing The Task

1. Validate and report proportionately. Summarize medium or large changes before committing without waiting. Unless exploratory, temporary, excluded or awaiting requested diff inspection, apply `git-auto-commit` and commit once per requirement. Verify each staged diff and never stage a mixed file wholesale.
2. For requested or potentially eligible remote updates follow [Remote Integration](git-remote.md#remote-integration) before local synchronization. Fetch again and verify containment after integration. Local divergence alone neither requires an MR nor blocks a safe remote update.
3. A validated commit on the intended target completes local integration. Otherwise, or after remote updates, follow [Local Auto-Merge](git-local.md#local-auto-merge). Preserve unsafe local targets. Revalidate if rebase or integration changes the tested commit.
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
