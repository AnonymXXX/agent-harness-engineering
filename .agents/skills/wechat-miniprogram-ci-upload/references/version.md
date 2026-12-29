# Build upload version and Git

## Before building

Only a build upload uses this workflow. A valid upload needs neither Git nor an origin remote.

1. In Git inspect branch, `git status --short`, staged and unstaged changes. Attribute business changes, isolate unrelated work from the upload and preserve unrelated fields. Validate and commit attributable work under the existing global rules and `git-auto-commit` without asking twice. Ask only if content, ownership or dependencies cannot be resolved safely.
2. An explicit final SemVer wins unchanged. Otherwise prefer manifest `versionName` (`src/manifest.json` or `manifest.json`) over `package.json` version, ignoring missing, empty and `0.0.0` values. With no usable version start at `1.0.0`. Apply any explicit bump. Otherwise use the task, diffs and recent subjects to follow global SemVer rules. Features, pages and new user-facing capabilities raise minor and reset patch. Fixes, copy, style, API adaptations and tuning raise patch. Reserve major for explicit requests or clear breaking changes. When uncertain use patch and say so.
3. Synchronize only existing version files before build. Set package `version`, manifest `versionName` and numeric `versionCode` (remove dots, e.g. `1.10.3` → `1103`). Prefer structured JSON edits. Preserve all other changes.
4. Resolve any separately authorized branch or tag publication, exact target and side effects. Missing publication authority never blocks an independent upload. If requested publication lacks scope, ask only about publication. Only for an explicitly authorized tag check `git rev-parse -q --verify refs/tags/v<version>` and `git ls-remote --tags origin v<version>`. Any existing tag blocks tag creation only. Never overwrite, delete or auto-bump after conflict.

## After successful upload

- In Git stage only attributable version fields. When they changed, follow local history safeguards and commit as `chore: release v<version>`. Skip a no-op commit. Never include unrelated fields or generated output unless the authorized task or project requires that output.
- Apply global preflight and integration rules to each authorized target. Never infer authorization from the current branch. Check source drift and tag conflicts again before creating an explicitly authorized lightweight `git tag v<version> <verified-upload-commit>`. The commit must match the uploaded source and version.
- Only with independent permission and successful preflight, publish the validated branch via `git push origin <validated-task-ref>:refs/heads/<authorized-target>` or the specific authorized tag via `git push origin refs/tags/v<version>:refs/tags/v<version>`. Without publication authority report `Git 发布：未执行（未授权）` without requesting extra permission. Preserve upload success when reporting any Git blocker separately.
