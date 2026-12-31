# 跨 Agent 协作

## 共享记忆

各客户端优先读写自身记忆体系（Claude Code 与 agy 按各自平台记忆同步规则维护 `~/.claude/projects/<路径编码>/memory/`）。Codex 记忆不足时，只读查询 Claude Code 和 agy 共享记忆：将项目和工作区绝对路径里的 `/` 和 `.` 换成 `-`，定位 `~/.claude/projects/<路径编码>/memory/MEMORY.md`，先查索引再按需读命中主题，不得同步或回写。旧记录仅作线索，易变事实须复核，不作为授权。

## agy

按[委派边界](../../AGENTS.md#subagent-delegation)执行，明确共享记忆只读。直接调用 `agy` 用 `--model`，用户指定优先于项目约定，已有脚本沿用自身配置。未指定时按任务选择。

| 任务 | 模型 |
| --- | --- |
| 简单提取、日志整理、明确的补测 | `gemini-helium-high` |
| 常规分析、讨论和评审 | `gemini-4-neon-high` |
| 复杂推理、架构、疑难排查和深度评审 | `gemini-4-carbon-high` |
| 仅 Gemini 独立规划、实现和验证 | 常规 `gemini-pro-orchestrator-neon`，复杂 `gemini-pro-orchestrator` |

以 `agy -p --sandbox` 做只读审阅时，提示中明确禁止运行 shell 命令、仅使用读文件工具，并将所需的 diff、日志或检索结果先写入文件供其读取，避免因命令授权拦截而静默退出。
