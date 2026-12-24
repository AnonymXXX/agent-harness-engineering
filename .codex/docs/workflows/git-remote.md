# Remote Git Operations

Check [authorization and eligibility](#remote-integration) before publication. For preflight, include the [commit range check](#commit-convergence-before-publication). Use [MR Flow](#mr-flow) only with the corresponding authorization.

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

These gates govern remote integration; local completion follows [Local Auto-Merge](git-local.md#local-auto-merge). Without a push request or browser/user acceptance, automatically integrate UI or non-UI work remotely only when all seven gates pass:

1. Requirements and scope are unambiguous, with no unresolved product or implementation choice.
2. Every applicable test, lint, typecheck, build, and `git diff --check` passes.
3. Static final-diff review finds no issue, and no critical non-browser check was skipped.
4. The task worktree is clean and current-task commits are fully isolated from user changes.
5. The target is exactly `origin/dev`, `origin/develop`, `origin/test`, or `origin/uat`, or an existing non-production target covered by the qualifying user-confirmed policy below; no project rule or current-task instruction prohibits pushing.
6. Preflight returns `DIRECT_FF`, a safely handled `REBASE_THEN_FF`, or `ALREADY_INTEGRATED`.
7. The change has no production, tag, force-push, other-remote, data-migration, permission, security-sensitive, or unauthorized external side effect.

For qualifying work, report `满足自动集成条件` in the one-line status from [Browser Acceptance](harness-engineering.md#browser-acceptance). This policy does not override required project approval, expressly required acceptance, or known unresolved failures. Then complete validation, commit, preflight, normal non-forced push when needed, remote ancestry verification, applicable post-integration validation, and the [Cleanup Choice](git-cleanup.md#cleanup-choice). A failed check, doubtful review, skipped critical check, dirty or unisolated worktree, ineligible or prohibited target, excluded side effect, `STOP`, or `MR_REQUIRED` stops auto-integration and retains the task worktree. `MR_REQUIRED` is report-only unless the user separately authorizes the MR/PR flow.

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
6. After a direct push, fetch the target, verify the integrated task commit is its ancestor, and run the applicable post-integration validation. Fast-forward a clean local target only if it still points to the task base, then apply the [Cleanup Choice](git-cleanup.md#cleanup-choice). Skip unsafe local synchronization without touching user state.

### MR Flow

- An authorization to "push and merge" covers pushing the current task branch, creating its MR/PR, merging it, and deleting the merged current-task source branch. Push-only authorization does not authorize creating or merging an MR.
- Use the project's configured provider workflow. For GitHub platform objects use `github-cli-ops`; for GitLab use the established authenticated CLI or the platform browser (Codex Chrome plugin / Claude in Chrome) without bypassing platform policy.
- Wait for required automated checks when they exist. If human approval is required, leave the MR open and report that blocker rather than approving on someone else's behalf.
- An explicit MR/PR request supplies authorization only for the requested operations and follows the same browser-acceptance rule as an explicit push.
- When the shared task branch contains multiple commits for one requirement, enable the platform's squash option before merge. Do not rewrite or force-push the shared source branch merely to make its intermediate history cleaner.
- When checks pass and no human approval is required, merge automatically using the repository's configured merge method. If the required platform flow only offers a merge commit, the configured merge method counts as project permission when the user already authorized push and merge; report the resulting merge commit.
- Verify the task commit is contained in the remote target after merge, then delete the merged current-task remote branch when the platform has not already done so and complete normal local cleanup.
- Release, publication, deployment, migration, and production-operation workflows retain their own stricter rules. If updating a branch is known to trigger one of those side effects, obtain the corresponding authorization in addition to push and merge authorization.
