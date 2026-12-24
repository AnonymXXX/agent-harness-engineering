---
name: harness-engineering
description: "Choose risk-appropriate execution, worktree isolation, validation, and durable knowledge capture for software implementation and maintenance. Use for feature work, fixes, refactors, configuration, deployment, or explicit Harness/workflow tasks; keep small isolated edits lightweight."
---

# Harness Engineering

Use the lightest workflow that completes the user's intended task. The global `AGENTS.md` owns intent, communication, and authorization; this skill only selects execution safeguards and grants no permissions.

Links below are relative to this repository's `.agents/skills/harness-engineering` directory; at runtime the same documents live under `~/.codex/docs/workflows/`.

## Choose The Lane

First separate a request for an answer, review, or diagnosis (read-only, no lane) from a request to change something. For changes, pick by blast radius, not file count:

- **Fast Lane:** a clear, cohesive local change with none of the sensitive surfaces below. Follow the contract in this file.
- **Standard Lane:** anything broader, or any change touching a sensitive surface: shared contracts or configuration, dependencies, generated artifacts, migrations, releases, deployment, production operations, data, permissions, or security. Read [Harness Engineering](../../../.codex/docs/workflows/harness-engineering.md) for validation and knowledge capture.

Default to the main working directory in either lane. Resolve symlink targets before choosing the owning repository. The [Git workflow](../../../.codex/docs/workflows/git-worktree.md) covers isolation and completion. Follow only the links for the current stage. A single local commit on the intended branch needs no setup, merge or cleanup guide. Check remote eligibility separately.

## Fast Lane Contract

Inspect the relevant code, make the scoped edit, and run `git diff --check` plus the narrowest useful existing lint/test and project-required checks. Add tests only for meaningful behavior or regression risk. Once checks pass, repeat them only for new changes or failures. No task worktree, durable documents, plans, full builds, or cleanup scans unless requested or evidence requires escalation. Then commit and apply [Local Auto-Merge](../../../.codex/docs/workflows/git-local.md#local-auto-merge) when the work is isolated, unless the user excludes them.

## Execution

Carry authorized work through implementation, validation, commit, and eligible integration; a proposal is not completion. A failed check calls for in-scope diagnosis and repair. Use [Stop And Ask](../../../.codex/docs/workflows/git-worktree.md#stop-and-ask) only for an unresolved boundary, and keep doing independent authorized work meanwhile.

Production tag releases finish at [Production Release Completion](../../../.codex/docs/workflows/harness-engineering.md#production-release-completion).

## Specialist Routing

Use another skill only for a material task need:

- `git-auto-commit`: before any content commit or amendment, including automatic ones, and on an explicit commit request.
- `domain-modeling`: unresolved domain language or durable invariants.
- `codebase-design`: a non-trivial module/interface or test-seam decision.
- `tdd`: explicit test-first work or meaningful behavioral regression protection.
- `diagnosing-bugs`: a root cause requiring investigation beyond a localized fix.

## Reporting

Lead with the outcome, then evidence and remaining limitations. For UI changes add the one-line acceptance/integration status from [Browser Acceptance](../../../.codex/docs/workflows/harness-engineering.md#browser-acceptance). Harness health commands live in [Harness Health](../../../.codex/docs/workflows/harness-engineering.md#harness-health).
