# Worktree Ledger

## <Task Or Branch>

- Path: `<absolute worktree path>`
- Branch: `<branch>`
- State: clean | dirty | committed-unmerged | stale | missing-on-disk
- Changed summary: <`git status --short` or `git diff --stat` summary>
- Latest validation: `<command>` - pass | fail | not run
- Browser acceptance: not-applicable | pending | passed | failed; integration: none | local-only | pushed to `<target>` (explicit request | high-confidence policy)
- Recommended next step: <continue, review, commit, merge, clean up, or ask>
