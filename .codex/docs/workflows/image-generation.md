# Image Generation

按[全局生图规则](../../AGENTS.md#image-generation)选择提供方。

- **Codex** 用 `baoyu-image-gen --provider codex-cli`。脚本没有模型参数，把 `~/.local/share/agent-shims/codex-imagegen` 放在本次命令的 `PATH` 最前面，由其中的 `codex` 固定注入 `gpt-6.1-sol`、reasoning `high`，不开 fast，不随新版 sol 切换。
- **Gemini** 用 `gemini-image-gen` Skill（Nano Banana 2.1，钥匙串条目 `gemini-api-key`）。先出一张给用户看效果，再批量生成。

## 游戏和界面素材

单个角色、道具、图标、贴图等素材按以下要求生成。场景图和整页效果图不受此限制。

- Codex 直接生成有 alpha 通道的透明 PNG。提示词写明背景完全透明，不画地面和阴影底色，不先生成纯色底再抠图。
- Gemini 按 Skill 表格选纯白、绿幕或品红底，再抠图。
