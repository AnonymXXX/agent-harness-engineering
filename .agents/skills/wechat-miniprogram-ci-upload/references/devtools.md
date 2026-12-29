# WeChat DevTools

Use `/Applications/wechatwebdevtools.app/Contents/MacOS/cli`. If missing, locate `wechatwebdevtools.app` only under `/Applications`. The CLI can start or reuse the local service without opening a visible window. Follow [tool priority](../SKILL.md#tool-priority) for login, service or automation failures.

## Open, name or test

- Reuse an established name or choose `<业务名>-build` / `<业务名>-dev`, avoiding generic names like `src` and `mp-weixin`. For uni-app set source `project.config.json#projectname` to the plain name and `project.private.config.json#projectname` to the same name encoded by `encodeURIComponent`. Rebuild and verify both generated files. Never patch build output as the lasting fix.
- For visible opening or testing, inspect the main process. If only `Electron --cli` is running, close that instance normally, launch the visible GUI, then run `cli open --project <validated-output-dir>`. Verify both window title and project-list card. If stale use Manage/导入 to remove and re-import the registration. Never edit IDE caches or local storage.

## Upload or preview

Use the validated fresh output directly. For a live watcher, stop it when practical. Only if the output is volatile or must be stabilized, recreate the exact task-owned `<repo>/.tmp/upload-mp-weixin/` (move the old copy to Trash first). Copy all output files including the generated config. At the actual mini-program root require `miniprogramRoot` and `srcMiniprogramRoot` absent or `"./"`. Never point a copy back into a nested build directory. Leave the copy in place unless cleanup was requested.

Use only the requested command with absolute paths. Substitute the resolved version and [description](../SKILL.md#upload-or-preview). DevTools uses no robot.

```bash
/Applications/wechatwebdevtools.app/Contents/MacOS/cli upload \
  --project <output-dir> --version <version> --desc "<resolved-description>" --lang zh
```

For [preview](preview.md) use the QR output path.

```bash
/Applications/wechatwebdevtools.app/Contents/MacOS/cli preview \
  --project <output-dir> --qr-format image --qr-output <preview-image-path> --lang zh
```

For `app.json is not found in the project root directory`, check the exact root, stop a watcher or use the stable copy above, then `cli open --project <path>` once and retry. A switch still requires [tool priority](../SKILL.md#tool-priority) and a usable key.

## AppID binding

- Compare the requested, generated and reported IDs for every upload and preview. For uploads require the CLI to report the expected AppID, e.g. `使用 AppID: <expected-appid>`. The window title, `cli open` and exit status alone never prove binding.
- On `41002 appid missing`, `appid missing`, `测试号不支持上传`, a test/tourist project or any AppID mismatch, stop upload, preview, version commits, tags and pushes. Do not switch to CI to work around binding.
- A cold start can reuse a stale registration. Close the unbound project, remove its registration through Manage/导入, then import the exact fresh output with the expected AppID. Confirm `isTourist = false` where available. Reopening or rebuilding the same path alone is insufficient. Reopen the visible GUI, verify title, card, AppID and clean compile/run console before retrying. Recheck the CLI result.
