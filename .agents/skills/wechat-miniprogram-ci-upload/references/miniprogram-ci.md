# miniprogram-ci

Use only when selected by [tool priority](../SKILL.md#tool-priority). Verify a user-supplied key path or project `.tmp/private.<appid>.key` or `.tmp/private.key` exists for the expected account. Follow any additional project-specific key location in tool priority. Do not search Downloads or other broad locations. If unavailable, apply only the authorized switch, otherwise report the missing condition.

Create `<repo>/.tmp/miniprogram-ci-work/`. Run there with absolute paths to avoid stray hash directories in the repository root. Robot defaults to `1`. Supply the expected AppID and the fresh project root. Replace all placeholders before execution.

```bash
cd <repo>/.tmp/miniprogram-ci-work && pnpm dlx miniprogram-ci upload \
  --appid <appid> --project-path <absolute-output-dir> \
  --private-key-path <absolute-private-key-path> \
  --upload-version <version> --upload-description "<resolved-description>" \
  --robot <robot> --use-project-config --locales zh
```

For [preview](preview.md), replace `upload` with `preview` and append `--enable-qrcode --qrcode-format image --qrcode-output-dest <absolute-preview-image-path>`. Check the result against the requested operation, AppID and version. After the command remove only empty `.tmp/miniprogram-ci-work/[0-9a-f]{32}` directories. Leave non-empty ones intact and report their paths.
