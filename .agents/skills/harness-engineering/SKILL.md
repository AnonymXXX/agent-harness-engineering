---
name: harness-engineering
description: Choose safeguards for edits, configuration, deployment and Harness changes. Keep small local edits lightweight. Read-only questions need no execution lane.
---

# Harness Engineering

Global `AGENTS.md` governs intent, reporting and authorization. This skill grants no permissions. Questions, reviews and diagnosis alone stay read-only.

## Choose the lane

Judge impact, not file count. Reclassify when repository evidence changes. Neither lane by itself requires a worktree, a plan or extra skills.

- **Fast** — a clear, cohesive local change without a Standard risk. Inspect the relevant code, edit only the requested scope and run `git diff --check` plus the narrowest useful existing lint/test and required project checks. Add tests only for meaningful behavior or regression risk. Repeat successful checks only after changes or failures. Skip plans, durable docs, worktree setup, cleanup scans and full builds unless requested or warranted.
- **Standard** — broader work, shared contracts or configuration, dependencies, generated artifacts, migrations, releases, deployment, production, data, permissions or security. Start at [Validation](../../../.codex/docs/workflows/harness-engineering.md#validation). Open further sections only as needed.

## Delivery

- Resolve symlinks and use the [Git workflow](../../../.codex/docs/workflows/git-worktree.md) for isolation and completion. Default to the main checkout. Isolation does not limit external effects.
- Reproduce the failure when feasible and replay it after the fix. If a workaround would also pass, check another input or caller that exposes the same cause. When replacing a workflow, verify the retired entry is gone, missing required data stops the operation and required recovery still works.
- Verify the requested deliverable and destination, fix in-scope gaps and finish authorized commits and eligible integration. For isolated work apply [Local Auto-Merge](../../../.codex/docs/workflows/git-local.md#local-auto-merge) unless excluded. Check remote eligibility separately. [Pause only the blocked action](../../../.codex/docs/workflows/git-worktree.md#stop-and-ask).
- Apply `git-auto-commit` for explicit commits and every commit or amend. Use `domain-modeling` for unresolved language or invariants, `codebase-design` for substantial interface or test-seam decisions, `tdd` for test-first work or behavioral regression protection, `diagnosing-bugs` for unclear causes or failed fixes.
- As applicable follow [Browser Acceptance](../../../.codex/docs/workflows/harness-engineering.md#browser-acceptance) for UI, [Production Release Completion](../../../.codex/docs/workflows/harness-engineering.md#production-release-completion) for production tags and [Harness Health](../../../.codex/docs/workflows/harness-engineering.md#harness-health) for Harness changes.

Workflow links resolve under `~/.codex/docs/workflows/` at runtime.
