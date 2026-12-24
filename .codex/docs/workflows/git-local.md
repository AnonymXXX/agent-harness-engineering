# Local Worktrees

Use [the isolation criteria](git-worktree.md#when-to-use-a-worktree) before creating a checkout. For an existing task branch, go straight to [Local Auto-Merge](#local-auto-merge) when ready to integrate.

## Before Editing

- Reuse a suitable task worktree. When isolation requires a new one, create it from the repository's integration branch.
- Determine the integration branch in this order: project `AGENTS.md` or documented project rule, the current branch's upstream integration branch, `origin/HEAD`, then common integration names such as `main`, `master`, or `develop`. If it is still ambiguous, ask the user before continuing.
- Before creating the task worktree, identify existing changes and preserve them in the original worktree. Dirty or overlapping paths do not by themselves block a separate worktree: start from a verified committed base and reconstruct only attributable, authorized task changes there. If required uncommitted dependencies cannot be separated or their inclusion is not authorized, prepare the dependency diff and ask only about that scope.
- Record the integration branch commit as the immutable task base before creating the task worktree. Keep that OID available for remote preflight and safe local synchronization.
- Name the task branch `<agent>/<task-slug>` after the agent doing the work: `codex/` for Codex, `claude/` for Claude Code, `pi/` for pi, `agy/` for Antigravity CLI. Never give another agent's work a `codex/` branch.
- Place the worktree in a sibling directory such as `../<repo-name>.worktrees/<task-slug>`, or in the runtime's standard location (Claude Code: `<repo>/.claude/worktrees/<task-slug>`, which cleanup also recognizes).
- Do all implementation, edits, and validation inside that worktree.

## Worktree Bootstrap

After creating a task worktree, switch all subsequent commands, reads, edits, tests, and builds to its absolute path.

A fresh worktree has no installed dependencies. Before the first check or build in it that needs installed dependencies or generated artifacts, run `uv run ~/.agents/skills/harness-engineering/scripts/worktree_bootstrap.py <absolute-worktree-path>`. Edits do not wait for it, and a task whose checks need no installed dependencies skips it.

- The script runs an executable project `scripts/bootstrap-worktree.sh` when present; otherwise it picks `pnpm install --frozen-lockfile`, `npm ci`, `yarn install --immutable`, or `bun install --frozen-lockfile` from `package.json#packageManager` or one unambiguous lockfile, and stops on ambiguity or failure. Non-Node worktrees without a hook are a no-op; `--dry-run` shows the command.
- Run only non-destructive, project-documented preparation that local checks need (shared package builds, client/codegen). Bootstrap grants no authority for migrations, seeds, database resets, deploys, uploads, or production calls.
- If bootstrap fails, pause only the checks that need it and never report blocked validation as passed.
- Never symlink another checkout's `node_modules`, virtualenv, or build output instead of bootstrapping, and do not let `npx` fetch a tool the project already declares; report such a check as blocked.
- If an edit accidentally lands in the original worktree, move it into the task worktree and restore the original without destructive checkout/reset unless explicitly requested.

## Local Auto-Merge

A request to implement or fix includes committing and merging the isolated, validated task into its identified local integration branch. Do this automatically; no separate "merge it" prompt is needed. This also applies to local `main` or `master` and repositories without a remote. It grants no remote push, PR/MR, deployment, release, or production authorization. Explicit "do not merge", "commit only", "keep the branch for review", project review requirements, and requests to inspect the diff first override this default.

When remote integration is already authorized and eligible, complete its preflight/rebase/push first, then synchronize the local target to the final validated commit under the rules below. Otherwise complete eligible local merging without waiting for remote authorization. Do not rebase against a divergent local target merely to synchronize it after a successful remote integration; preserve it and report the mismatch.

Before merging, require all of the following:

- The intended local target and current-task range are known; task commits contain no unrelated work or unresolved decisions.
- Proportionate project-required checks and static final-diff review pass. Required acceptance or approval is not outstanding. Browser acceptance that was not requested remains `pending` and does not alone block this local operation; never describe it as tested or passed.
- The task worktree is clean. The target worktree is clean and not in active use by another task; never switch its branch, stash user work, or reset it to make integration possible. Inspect target state again immediately before mutation. If active use cannot be ruled out, retain the task result.
- The update preserves existing target history, uses `--ff-only`, and has no unauthorized hook or external side effect.

If the target is already an ancestor of the tested task commit, run `git -C <target-worktree> merge --ff-only <task-branch>`. If the target is not checked out, use a temporary integration worktree for that existing branch. If already working on the intended target, the scoped validated commit completes local integration.

If the target advanced, inspect both ranges. For an unshared task branch with an attributable task base, replay only task commits using `git rebase --onto <local-target> <task-base> <task-branch>`, resolve only conflicts whose result is established by task evidence, rerun affected checks and final-diff review, then retry `--ff-only`. Never rebase a shared task branch or rewrite the target. Stop this operation on ambiguous conflicts or repeated target movement; preserve the task and report the concrete blocker.

Verify `git merge-base --is-ancestor <task-commit> <local-target>` after integration. Report local and remote integration separately. When remote integration is unauthorized, finish with "merged locally; not pushed", rather than requesting permission for an optional push. Retain the task branch/worktree until any already-authorized remote integration finishes; after verified containment, apply the [Cleanup Choice](git-cleanup.md#cleanup-choice), which removes only a clean, contained worktree and asks when anything remains. Never delete a branch without verified containment or force-remove a worktree.
