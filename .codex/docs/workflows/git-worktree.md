# Automated Git Worktree Workflow

Use this workflow for medium or large file-modifying tasks inside a Git repository.

## When To Use A Worktree

Prefer the repository's main working directory for new work in every risk lane. Keep its current branch and existing changes intact. Continuing in an existing suitable task checkout is also allowed; do not relocate active work merely to follow the default. Main working directory means the normal project checkout, not permission to switch to `main` or `master`, commit unrelated work, or push.

Create a separate worktree only when at least one concrete necessity is established:

- The user or applicable project rules explicitly require a separate checkout.
- Concurrent tasks must modify overlapping files, or need incompatible checked-out branches, and cannot safely share the directory.
- Required builds, generators, or experiments would overwrite existing work, and targeted edits, separate output directories, or other narrower isolation cannot protect it.
- The task requires a different committed baseline or isolated commit range, and the current checkout/index cannot represent it without disturbing user changes or including unrelated work.

First inspect the actual diff and try safe in-place editing, explicit file ownership, targeted staging, or a reviewed isolated index where appropriate. Unrelated dirty files, attributable edits in the same file, task size, duration, interruption risk, configuration changes, and deployment/security labels alone do not justify a worktree. If isolation cannot resolve an ownership or product decision, ask about that decision instead of treating another checkout as a solution.

Before creating a worktree, briefly name the concrete conflict and why the narrower alternatives are insufficient. Using the main working directory is the default and needs no exception report. A worktree does not relax validation or external-operation authorization.

Always inspect worktree state first and avoid touching unrelated uncommitted changes.

Before editing any path reached through a symbolic link, resolve it with `realpath`, then identify and inspect the real Git repository root, branch, worktree list, and status that own the target. Apply the risk and worktree rules to that real repository, not merely to the directory containing the link.

## Before Editing

Apply the worktree-creation steps below only when isolation is needed under the criteria above. Otherwise inspect the current branch and status, record its starting OID and intended local integration target, and work there. An existing suitable task worktree is reused, not nested.

- If isolation is needed and the current directory is not already a suitable task-specific worktree, create one from the repository's integration branch.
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

## Long-Running Worktree Ledger

Write a ledger entry only when a task ends with its worktree unmerged or dirty and the user may not see the final report, typically an unattended or background job. Otherwise the final report plus the [Cleanup Choice](#cleanup-choice) lock reason is enough. Put the entry in the main worktree's execution-plan area (template: `assets/project-harness/worktree-ledger.md`) so later sessions find it from main: path and branch, intended task, state, changed-file summary, latest validation, the one-line acceptance/integration status from [Browser Acceptance](harness-engineering.md#browser-acceptance), and the next step. Cleanup retains ledgered worktrees.

Write it only when the ledger file is path-isolated from user changes, and commit it separately by explicit path; otherwise put the proposed entry in the final report. A discovered dirty or stale task worktree is inspected read-only; never delete, prune, reset, merge, or discard it unless the user asks or the cleanup rules below prove it merged and clean.

## After Completing The Task

- Run the relevant validation commands.
- If validation passes, commit (through `git-auto-commit`) unless the task is exploratory, temporary, explicitly no-commit, or the user asked to inspect the diff first. For medium or large changes, summarize the diff and validation first, then continue without waiting.
- Validated commit, eligible local auto-merge, separately authorized remote integration, and cleanup are the normal autonomous completion path; do not end with "ready to merge". A commit-only request does not itself authorize integration.
- Before committing, verify the staged diff contains only attributable task changes and report proportionate validation. Working in the main directory needs no special justification. Never stage a mixed file wholesale just to complete the commit step.
- Keep local-target maintenance separate from remote integration. A divergent local `uat`, `main`, or other integration branch is not evidence that the remote target requires an MR and must not block an otherwise safe remote fast-forward.
- Apply [Local Auto-Merge](#local-auto-merge) independently of remote push authorization. If local state prevents merging, preserve it without blocking an independently safe remote integration.
- Run the relevant validation again after any rebase or integration that changes the tested commit.
- After remote integration, fetch the target again and verify the integrated task commit is its ancestor. Synchronize a safe local target when eligible, then apply the [Cleanup Choice](#cleanup-choice). If the local target moved or contains user changes, skip only local synchronization; remote containment still proves the current task branch is safe to clean up.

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

Verify `git merge-base --is-ancestor <task-commit> <local-target>` after integration. Report local and remote integration separately. When remote integration is unauthorized, finish with "merged locally; not pushed", rather than requesting permission for an optional push. Retain the task branch/worktree until any already-authorized remote integration finishes; after verified containment, apply the [Cleanup Choice](#cleanup-choice), which removes only a clean, contained worktree and asks when anything remains. Never delete a branch without verified containment or force-remove a worktree.

## Cleanup Choice

After the task commit is verified in its local or remote target, remove the current-task worktree and branch without asking when all of these hold: the task commit is contained in the target, `git status --porcelain --ignored` shows nothing beyond rebuildable output (such as `node_modules` or `dist`), the worktree is not locked, no running process has it as its working directory (`lsof -d cwd`), nothing in it changed recently (check with `find <path> -mmin -180`; the BSD-style `-newermt '-3 hours'` is not portable and can silently match nothing), and the user has not asked to keep it in this task. Run `git worktree remove <path>` and `git branch -d <task-branch>`, never forcing either, and report the removal in one line (user decision, 2026-12-09). Ignored files that cannot be rebuilt, such as upload keys, logs, or generated package data, count as remaining content.

When anything remains, or containment is in doubt, do not remove the worktree. Ask through the structured input tool (`AskUserQuestion` in Claude Code; background jobs also write a `needs input:` line) with two options, `清理 worktree 和本地分支` and `保留`, naming what remains. On `清理`, recheck that the worktree is contained and that nothing the user wants would be lost, run `git worktree unlock <path>` if it was locked, then `git worktree remove <path>` and `git branch -d <task-branch>`; never force either. On `保留` or no answer, run `git worktree lock --reason "用户选择保留" <path>` so [Periodic Stale Cleanup](#periodic-stale-cleanup) skips it, and report the path and branch. An explicit cleanup or keep request in the current task already answers the question. The 钉钉开发助手 (`dingtalk-assistant`) is pre-answered `清理` for its own `claude/devbot-<id>` worktrees after their uat push succeeds (user decision, 2026-12-03): the daemon runs the same rechecks, never forces, retains locked or unclean worktrees, and reports the result on the card; agents it starts neither ask nor clean up.

## Periodic Stale Cleanup

Stale cleanup runs weekly as the launchd job `com.anonym.harness-cleanup` (installed by `scripts/install-harness-cleanup.sh` in the Harness repository, Mondays 10:00, scanning `~/Documents/jobs` and the Harness repository; log at `~/.agents/state/harness-cleanup.log`). Agents do not run it as part of finishing a task. Run `harness_doctor.py cleanup --safe --dry-run --repo-root <root>` manually only for diagnosis or when the user asks. Each successful run is recorded per root in `~/.agents/state/harness-cleanup.json`.

Cleanup automatically removes only stale agent task worktrees (`codex/*`, `claude/*`, `pi/*`, `agy/*`) that are clean (ignored files other than rebuildable output such as `node_modules` or `dist` also count as unclean), fully merged into their integration branch, unlocked, not ledgered, and unused as any process cwd. Age is the newest of directory creation time, directory modification time, and branch commit time. Dirty, unmerged, detached, other-prefix, unknown, active, locked, and ledgered worktrees are retained. It also deletes, with `git branch -d`, old agent branches that no worktree uses, that the integration branch already contains, and that no ledger mentions. The integration branch is the main checkout's branch; when that checkout is bare, detached, or on an agent task branch, the whole repository is skipped. Cleanup failure is reported and leaves uncertain worktrees untouched; it does not retroactively invalidate completed implementation work.

## Commit Convergence Before Publication

Treat the current user requirement and its continuous feedback as one final content commit by default. Small fixes, style adjustments, and review corrections for that same outcome are not separate durable history. Unrelated requirements, independently reversible business changes, and unrelated user work remain separate commits even when they are present in the same worktree.

Before the task branch is first published or an MR/PR is created:

1. Inspect the current-task range with `git log --oneline <task-base>..HEAD` and `git rev-list --count <task-base>..HEAD`.
2. If the range contains multiple commits for the same requirement and the branch is unshared, converge them into one content commit using a safe amend or non-interactive squash/rebase flow. Do not include commits or files outside the current requirement.
3. After any amend, squash, or rebase changes the tested commit, rerun the applicable tests, lint, typecheck or build, plus `git diff --check`, before integration preflight.
4. Publish only the converged result. Local checkpoint commits are allowed for interruption safety, but they must not be published as the final history for one requirement.

If the task branch already exists on a remote, treat it as shared: do not automatically rebase it, amend published commits, or force-push it. When multiple related commits are already shared, enable the platform's MR/PR squash option so the target receives one content commit. If platform squash is unavailable or the source branch itself must be rewritten, stop and obtain separate explicit authorization before using `--force-with-lease`. A platform-required merge commit may remain alongside the single content commit. Never rewrite a target branch that already contains the task solely to clean historical commits.

## Remote Integration

Remote integration uses the latest remote target as its source of truth. It does not require checking out, repairing, or merging through a local target branch.

Task branches stay local. Never push a `codex/*`, `claude/*`, `pi/*`, or `agy/*` task branch to a remote, whether for backup, review, or the end of a background job; update the target directly with `git push origin <task-branch>:<target-branch>`. Only a user-authorized [MR Flow](#mr-flow) may publish the source branch, and it deletes that remote branch after merge. When the target is persistently authorized and the gates below pass, integration is part of finishing the task, not a follow-up request.

For UI-affecting work, an explicit current-task push request lets integration proceed without unrequested browser acceptance after required validation and preflight; do not ask whether acceptance was done, and do not report the request as a passing test. It does not override required project approval, expressly required acceptance, or a known unresolved failure, and it authorizes no production operation, tag, force push, other remote, or MR/PR.

### High-confidence auto-integration

These gates govern remote integration; local completion follows [Local Auto-Merge](#local-auto-merge). Without a push request or browser/user acceptance, automatically integrate UI or non-UI work remotely only when all seven gates pass:

1. Requirements and scope are unambiguous, with no unresolved product or implementation choice.
2. Every applicable test, lint, typecheck, build, and `git diff --check` passes.
3. Static final-diff review finds no issue, and no critical non-browser check was skipped.
4. The task worktree is clean and current-task commits are fully isolated from user changes.
5. The target is exactly `origin/dev`, `origin/develop`, `origin/test`, or `origin/uat`, or an existing non-production target covered by the qualifying user-confirmed policy below; no project rule or current-task instruction prohibits pushing.
6. Preflight returns `DIRECT_FF`, a safely handled `REBASE_THEN_FF`, or `ALREADY_INTEGRATED`.
7. The change has no production, tag, force-push, other-remote, data-migration, permission, security-sensitive, or unauthorized external side effect.

For qualifying work, report `满足自动集成条件` in the one-line status from [Browser Acceptance](harness-engineering.md#browser-acceptance). This policy does not override required project approval, expressly required acceptance, or known unresolved failures. Then complete validation, commit, preflight, normal non-forced push when needed, remote ancestry verification, applicable post-integration validation, and the [Cleanup Choice](#cleanup-choice). A failed check, doubtful review, skipped critical check, dirty or unisolated worktree, ineligible or prohibited target, excluded side effect, `STOP`, or `MR_REQUIRED` stops auto-integration and retains the task worktree. `MR_REQUIRED` is report-only unless the user separately authorizes the MR/PR flow.

Normal non-forced updates to `origin/dev`, `origin/develop`, `origin/test`, and `origin/uat` have built-in persistent authorization after project-required validation and preflight pass. This authorization includes known non-production CI and deployment effects triggered by those branch updates.

A user-confirmed canonical project or domain policy may persistently authorize additional non-production targets only when it:

- identifies an explicit repository allowlist and bounded branch names or patterns;
- applies only to existing branches on `origin`, normal non-forced pushes, and known non-production CI or deployment effects;
- requires project-defined validation and the same integration preflight;
- excludes branch names containing `main`, `master`, `release`, `prod`, or `production` as a complete segment separated by the start, end, `-`, `_`, or `/`;
- does not authorize tags, force pushes, MR/PR creation or merge, production effects, or another remote.

A project rule or current-task instruction such as "do not push" overrides every persistent authorization. A project policy may narrow the built-in authorization without meeting the extension requirements above; it may expand authorization only under those requirements.

1. Read project rules before choosing an integration mode. Pass `--integration-mode mr-required` only when the project explicitly requires an MR/PR, review, or platform checks before target updates. A rule that says not to commit directly on the target still permits fast-forwarding commits created on a task branch unless it also forbids direct pushes.
2. Complete the commit-convergence check above, including post-rewrite validation when applicable.
3. Run the read-only preflight from the clean task worktree:

   ```bash
   uv run ~/.agents/skills/harness-engineering/scripts/integration_preflight.py \
     <task-worktree> --task <task-branch> --target <target-branch> \
     --task-base <recorded-target-oid> --remote origin --integration-mode auto
   ```

   Automatic push preflight must include `--task-base`. The command fetches the remote target and returns one of `ALREADY_INTEGRATED`, `DIRECT_FF`, `REBASE_THEN_FF`, `MR_REQUIRED`, or `STOP`. JSON output includes `task_base_oid`, whether baseline checks ran as `baseline_checked`, and any `extra_commits` found in `<remote>/<target>..<task-base>`. It returns `STOP` when the task base is not a task ancestor, contains commits absent from the latest remote target, has unrelated or unsafely rewritten history, or cannot identify the current task range. Action classification never grants push authorization. Use `--format json` for machine-readable output. Use `--no-fetch` only in controlled tests or after an independently verified fetch.
4. Handle the result deterministically:
   - `ALREADY_INTEGRATED`: verify the remote ancestry and continue with validation and cleanup.
   - `DIRECT_FF`: when push is authorized, run a normal non-forced `git push origin <task-branch>:<target-branch>`. This applies to any target branch that project policy and the server permit; branch names alone do not force an MR.
   - `REBASE_THEN_FF`: for an unshared task branch, run `git rebase --onto origin/<target-branch> <task-base> <task-branch>` so only current-task commits are replayed. Rerun validation and preflight before push. Never rebase a shared task branch.
   - `MR_REQUIRED`: pause and report it. Persistent non-production push authorization does not authorize creating an MR/PR; follow the MR flow below only after separate user authorization.
   - `STOP`: report the reason and do not integrate.
5. Classify a failed direct push instead of guessing:
   - On non-fast-forward rejection, fetch and rerun preflight against the new remote target. Revalidate after any resulting rebase. Stop if target movement repeatedly prevents a stable update.
   - On an explicit protected-branch or MR-only rejection, report `MR_REQUIRED` and pause. Enter the MR flow only after separate user authorization.
   - On authentication failure, missing permission, unknown hook rejection, or transport failure, stop and report the exact error. Do not assume an MR will bypass it.
6. After a direct push, fetch the target, verify the integrated task commit is its ancestor, and run the applicable post-integration validation. Fast-forward a clean local target only if it still points to the task base, then apply the [Cleanup Choice](#cleanup-choice). Skip unsafe local synchronization without touching user state.

### MR Flow

- An authorization to "push and merge" covers pushing the current task branch, creating its MR/PR, merging it, and deleting the merged current-task source branch. Push-only authorization does not authorize creating or merging an MR.
- Use the project's configured provider workflow. For GitHub platform objects use `github-cli-ops`; for GitLab use the established authenticated CLI or the platform browser (Codex Chrome plugin / Claude in Chrome) without bypassing platform policy.
- Wait for required automated checks when they exist. If human approval is required, leave the MR open and report that blocker rather than approving on someone else's behalf.
- An explicit MR/PR request supplies authorization only for the requested operations and follows the same browser-acceptance rule as an explicit push.
- When the shared task branch contains multiple commits for one requirement, enable the platform's squash option before merge. Do not rewrite or force-push the shared source branch merely to make its intermediate history cleaner.
- When checks pass and no human approval is required, merge automatically using the repository's configured merge method. If the required platform flow only offers a merge commit, the configured merge method counts as project permission when the user already authorized push and merge; report the resulting merge commit.
- Verify the task commit is contained in the remote target after merge, then delete the merged current-task remote branch when the platform has not already done so and complete normal local cleanup.
- Release, publication, deployment, migration, and production-operation workflows retain their own stricter rules. If updating a branch is known to trigger one of those side effects, obtain the corresponding authorization in addition to push and merge authorization.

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
