# Image Generation

- **日常生图、改图**由 Codex 用 `imagegen` 技能直接调用内置 `image_gen`。多张候选逐张生成，需要指定路径时把对应成品放到目标目录。无需加载 `baoyu-image-gen`、另起 Codex CLI 或固定外层模型。
- **Gemini 生图暂停**，包括 Nano Banana、第三方转接和失败后的自动切换。agy 可以协助分析、评审或写提示词，图片由 Codex 生成。

## 已有批量脚本和清单

先检查脚本和清单内每个任务的 `provider`。单项设置会覆盖命令行参数。混用多个提供方时只运行 Codex 部分，不直接运行会同时调用 Gemini 的脚本。保留提示词、参考图、输出路径和并发设置。

继续用 `baoyu-image-gen --provider codex-cli`。仅为这类命令前置 `PATH="$HOME/.local/share/agent-shims/codex-imagegen:$PATH"`，固定外层 `codex exec` 为 `gpt-6.1-sol`、reasoning `high`、不开 fast，不随版本切换。该提供方的 `--model` 只是标签，不能指定底层图像模型。

## 游戏和界面素材

单个角色、道具、图标、贴图等独立素材直接生成带 alpha 通道的透明 PNG。提示词写明背景完全透明，不画地面和阴影底色，不先生成纯色底再抠图。场景图和整页效果图不受此限制。
