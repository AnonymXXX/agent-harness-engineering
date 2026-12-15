# Harness Engineering

Use harness engineering as the default way to work across projects: choose proportionate execution safeguards and capture only durable knowledge that future work actually needs.

Ownership: the global `AGENTS.md` owns intent, communication, and authorization; the [skill](../../../.agents/skills/harness-engineering/SKILL.md) owns lane choice and the Fast Lane contract; this document owns validation, acceptance reporting, knowledge capture, and Harness health; [Git Worktree Workflow](git-worktree.md) owns isolation, commits, integration, and cleanup. Link to the owner instead of repeating it.

## Lanes

There are two lanes, defined in the skill: **Fast** (clear, cohesive local change, no sensitive surface) and **Standard** (broader work, or any shared contract/configuration, dependency, generated artifact, migration, release, deployment, production operation, data, permission, or security change). A one-file security change is Standard; a cohesive three-file local fix can be Fast. Escalate when repository evidence contradicts the first classification, not because a heavier check exists. Neither lane by itself requires a worktree, a plan, or extra skills, and a worktree isolates local files, not external data or production effects.

## Validation

Choose the smallest set of checks that can credibly detect a regression in the changed surface: lint the changed files, run the tests that cover them, build only the affected application. Do not run whole-repository lint, every suite, or a multi-module build unless the table below calls for it or the user asks. Add tests for meaningful behavior, not to mirror a reversible low-impact edit. Once required checks pass, repeat them only for new changes, failures, or unresolved concerns. A failed check calls for diagnosis and in-scope repair.

Do not start a backend service, its middleware, or a local environment to validate a change. Local validation only has to show that the change compiles, will package in CI, and that its added logic is correct; business verification happens in the project's test environment after integration. When the normal compile cannot run locally (for example a private dependency repository is unreachable), compile the changed classes with the real sources they reference against cached libraries and exercise the new logic with a throwaway harness in the task's temporary directory; report it as an isolated compile with its scope. Project-specific commands belong in the project's delivery reference.

| Change surface | Default validation |
| --- | --- |
| Copy, simple condition, or formatting | `git diff --check` and target-file lint when available |
| Local behavior with an existing test seam | Focused test and target lint |
| Single-page UI layout or interaction | Target lint, component/unit tests, typecheck, or build (no browser acceptance by default) |
| Shared component, type, or API contract | Focused tests plus typecheck or the narrowest relevant build |
| Dependency, shared configuration, generated artifact, or build pipeline | Relevant full test/build path |
| Push, release, deployment, or production operation | Project-required validation and integration preflight |

When validation fails for a reason that looks unrelated to the change, report the failing command, the failure, why it is believed pre-existing, and whether it blocks the task; never count it as a pass.

The optional [behavior scenarios](../../../.agents/skills/harness-engineering/evals/README.md) are for an explicitly requested model migration or behavior regression only; they consume model usage.

## Browser Acceptance

Post-implementation browser acceptance runs only when the user explicitly asks or a higher-priority instruction requires it. Web research, authenticated web operations, and browser actions that are themselves the task are unaffected. Without that request, do not open pages, start simulators, make visual judgments, or run browser-driven suites (Playwright, Cypress, mini-program E2E, screenshot regression); when an aggregate command includes them, run its separable unit, lint, typecheck, and build parts instead, and name any browser coverage that could not be separated. API and database integration tests remain eligible when their existing safeguards permit.

Acceptance and integration are reported separately, and neither grants permission. For UI-affecting work, finish with one line:

`浏览器验收：<未执行 | 通过（谁、怎么验的）| 失败（现象）| 不适用>；集成：<仅本地 | 已推 <target>（用户要求 / 满足自动集成条件）| 未集成（原因）>`

`满足自动集成条件` means every gate in [High-confidence auto-integration](git-worktree.md#high-confidence-auto-integration) passed.

Use `通过` only with an actual Agent check or the user's explicit statement. A push request or policy eligibility is never acceptance evidence. When acceptance is pending and the user will test it, add the entry URL or page and the few steps to check. Keep known failures visible until resolved.

## Production Release Completion

For an authorized production release through Git tags, complete the required pre-push validation and release preflight, push the production branch when needed and the release tag, then verify that the remote refs resolve to the intended commit. That completes the release by default.

Do not open CI pages, poll production pipelines, wait for image builds or deployment, or schedule follow-up monitoring unless the user explicitly asks for build/deployment verification. Ordinary requests such as `发布`, `上线`, or `上生产` do not by themselves ask for that wait. Report the published tag and commit and state that production build/deployment results were not checked. This boundary does not change release authorization or explicitly requested deployment work that a tag does not complete.

## Documentation Shape

Keep each project's `AGENTS.md` a short map: entrypoints, source-of-truth links, meaningful boundaries, concise deployment or validation notes. Keep the global `~/.codex/AGENTS.md` to highest-priority cross-project behavior and move detailed procedures into `~/.codex/docs/workflows/<topic>.md`.

Put durable project knowledge in structured `docs/` files, adapting to what the project already has. For medium or large projects prefer `docs/product-specs/`, `docs/engineering-rules/`, `docs/exec-plans/`, and `docs/references/`; small projects may need only `AGENTS.md` or one `docs/engineering-rules.md`. When no equivalent exists, start from the templates under `~/.agents/skills/harness-engineering/assets/project-harness/` and do not copy placeholders unchanged.

## Durable Knowledge Capture

This section is the single source of truth for automatic product/spec and engineering-rule capture. A direct user request to edit documentation is an ordinary task; capture discovered while doing another task follows the gate below.

### Capture Gate

Create or update a durable product/spec or engineering-rule document only when all three hold:

1. The content should remain true after the current session ends.
2. Upcoming implementation genuinely depends on the decision, or the rule prevents a repeated error supported by concrete evidence.
3. Current code, existing documentation, and user-confirmed direction contain no unresolved conflict about it.

If any condition is false or unknown, keep the information in the conversation. Do not capture ordinary fixes, local implementation details, debugging notes, one-off preferences, facts the code already expresses, routine validation results, unconfirmed options, or anything that conflicts with an existing rule. Plan Mode and read-only analysis do not write project documentation. Memory follows runtime rules and is not canonical project truth.

### Capture Scope

- Product behavior and operational decisions require explicit user confirmation and must be about to guide implementation, configuration, deployment, or operation.
- Engineering rules are limited to reusable invariants or repeat corrections backed by a concrete failure, regression, or review history. A cross-project rule always requires explicit user confirmation before changing global documentation.
- Prefer the project's existing canonical document; otherwise create at most one minimal file in the nearest established documentation location.
- When a confirmed decision replaces an older rule in the same scope, update or remove the old wording so only one active rule remains. If replacement or scope is unresolved, stop and report the conflict.
- Never store secrets, credentials, tokens, cookies, passwords, private keys, full sensitive URLs, raw confidential prompts, or private operational data.

When durable documentation changes, follow [Document Gardening](document-gardening.md). When a captured rule can be checked mechanically, decide whether a small deterministic script, test, lint rule, or CI check should enforce it instead of Markdown alone.

## Plans And Ledgers

Create an execution plan only after execution begins and only when a larger, interruptible, or operational task benefits from resumable state; keep it as a progress ledger with source requirement, per-item status, blockers, validation/deployment status, and concrete next steps. Unmerged worktrees follow the Git workflow's [Long-Running Worktree Ledger](git-worktree.md#long-running-worktree-ledger) rule.

At the end of a task, mention rule capture, executable checks, or documentation gardening only when one of them actually changed.

## Harness Health

After changing Harness skills, workflow documents, templates, or worktree policy, run the read-only core check:

```bash
uv run ~/.agents/skills/harness-engineering/scripts/harness_doctor.py doctor
```

After adding, removing, renaming, installing, copying, or migrating a user-managed skill, also run `harness_doctor.py index --write` then `index --check`. Only `index --write` changes anything (`~/.agents/skills-index.md`). `doctor --full` (optionally `--section skills|worktrees`) is for periodic maintenance or diagnosis; `doctor --full --section docs --repo-root <repo>` only when [Document Gardening](document-gardening.md) deep mode calls for it. Warnings fail only under `--strict`; Doctor findings never authorize unrelated repairs.

Stale worktree cleanup runs weekly as a scheduled job, not as part of any task; see [Periodic Stale Cleanup](git-worktree.md#periodic-stale-cleanup).
