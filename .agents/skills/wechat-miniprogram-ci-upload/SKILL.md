---
name: wechat-miniprogram-ci-upload
description: >-
  微信小程序与小游戏的开发者工具打开、命名、测试、dev/build 预览与上传（含上传体验版）、
  上传密钥、CI 机器人、版本号及明确要求的体验版操作。不含提审和正式发布。
---

# WeChat Mini Program CI Upload

## Request and stopping point

- **打开、命名、测试** — use [DevTools](references/devtools.md) for the requested GUI action. Opening a project does not authorize upload.
- **生成预览二维码** — use the [preview rules](references/preview.md) and the selected tool. No upload.
- **上传开发版 / 上传体验版** — both tools deliver a development build. After a successful receipt for the expected AppID and version and required local finalization, report the upload and stop. Do not open a browser, check or switch the experience version, obtain a QR code, or ask about those extras. Never claim selection or device verification from an upload receipt.
- **Only for explicitly requested follow-ups** — [核对、设为体验版、取体验码](references/experience.md) are separate actions. A follow-up alone does not require another upload.

## Tool priority

Determine project ownership from the current workspace, project instructions, or user memory first. Explicit tool requests take precedence.

- Personal projects (or projects configured for key-based CI) use `miniprogram-ci` with an upload key and `--robot 1` by default. For `compileType: game` add `--project-type miniGame`. A known account key for the same AppID in the same personal workspace is also eligible. Switch to DevTools CLI only if no usable key exists, CI is blocked (e.g. IP whitelist) or the user requests it.
- Company or team projects (or projects without key-based CI configured) use WeChat DevTools CLI by default. Use `miniprogram-ci` only if DevTools is missing, not logged in, its service port or automation is unavailable, or the user requests key-based CI.
- When ownership or default tool cannot be determined from workspace context or memory, follow explicit instructions or ask. Never guess.

Explain any tool switch first. Binding or identity errors are never a reason to switch. Never guess, generate, print, log, commit or broadly search for private keys.

## Upload or preview

Read only the applicable references. Follow the project's own build and upload entry points. For uni-app, inspect available `package.json`, manifests and output `project.config.json` for the WeChat target.

1. Default to `build` (`生产构建`, `dist/build`). Use `dev` only for an explicit dev output request (`开发产物`, `dist/dev`). 「开发版」 alone describes the upload destination. Never infer mode from Git.
2. **Build upload only** — follow [version and Git](references/version.md) before building and after success. An upload does not authorize Git publication, tags, production or MR/PR. **Dev upload or any preview** — resolve version read-only from user, then manifest `versionName`, then package `version`. Do not change versions, commit, tag or push.
3. Generate fresh output. Prefer `pnpm build:mp-weixin` → `dist/build/mp-weixin` or `pnpm dev:mp-weixin` → `dist/dev/mp-weixin`. Use the matching package script if different (including `uni -p mp-weixin`). If missing or failed, report the mode and blocker. Never upload stale output. For watch mode wait for target pages and configs and stop the watcher when practical.
4. Verify `app.json` (or equivalent entry) and `project.config.json` in the output. Never overlay another directory's config. Use the generated AppID, otherwise manifest or user AppID. Compare all supplied IDs including the user's. Missing, test/tourist, placeholder or conflicting IDs block delivery and Git finalization.
5. Use `release v<版本号> <变更目的><模式后缀>` with exactly one full-width suffix, `（RELEASE）` for build or `（UAT）` for dev. Infer purpose from task, README, pages or recent subjects. For unclear uploads use `更新小程序开发版本`. Omit hashes, tool noise and generic labels like `体验版`.
6. Run only the selected [DevTools CLI](references/devtools.md) or [miniprogram-ci](references/miniprogram-ci.md) procedure. Apply its identity, output and cleanup checks even after an authorized switch.
7. Keep upload and Git results separate. Report version, mode, result and any unresolved step briefly. Keep output path, tool, AppID, robot, description and Git state available for diagnosis.
