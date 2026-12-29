# Preview QR

Generate a preview of the requested fresh build or dev output with the selected [tool](../SKILL.md#tool-priority). Default to an absolute path for `<repo>/.tmp/miniprogram-ci-preview.png` unless the user provides one. Verify the image was generated. A preview grants no permission to upload, modify versions, publish Git changes, access the public platform or switch the experience version.

If the purpose is unclear, use `验证小程序当前构建效果` in the [mode-specific description](../SKILL.md#upload-or-preview). DevTools preview takes no description flag. For a recorded description or a CI preview use exactly one suffix, for example `release v1.0.0 验证小程序当前构建效果（UAT）` for dev.
