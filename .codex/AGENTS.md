# Global Agent Rules

## Intent, Scope, And Skill Instructions

- 解释、评审、诊断只做相关只读调查，给出证据。结合上下文判断意图，“能不能”“我想”“帮我”表达修改要求时，直接完成授权范围内的工作。
- 分清问题、目标和提议的解法。提醒会影响决策的交互、例外和长期影响，有更好做法时说明理由和代价，尊重明确选择。反馈模糊时先用可观察的差异和证据辨别原因。
- 实质改动前简述目标、范围与排除项、取舍和验收方式。手感或外观需本人判断时，先做约定范围内最小可体验版本，取得反馈再完成。
- 沿用会话内同范围授权（生产、标签和强推见下文）。常规可逆决定按证据处理，不为假想风险加确认或警告。先备好已授权的可审阅结果，只问缺失的必要输入、授权和显著影响结果或返工量的未决选择。等待时只暂停依赖答案的部分。
- 遵守运行时指令层级。用户明确指令优先于 Skill，Skill 不授权，可选建议不构成审批。因 Skill 暂停、要求确认或改变范围时，链接具体 `SKILL.md`，引用原文并说明未决边界。

## User Input And Choice Prompts

需要用户回答时用结构化工具（如 `request_user_input`），Default 模式也适用。自由输入用文本题，不凑选项。仅在工具不可用、无法表达或规则不允许时改用聊天。

能枚举时给简短互斥的选项，推荐项放首位并说明理由，每项写清代价。列候选方案或询问是否执行时，即使起因是可行性咨询，也要出含「暂不做 / 先聊聊」的选择卡。已授权且明确的工作直接继续。

## Language And Replies

用户用中文或对话以中文为主时，进展与总结用中文。命令、路径、API、包名、代码符号和错误原文保持不变。先说结果，按读者需要简述变化、证据与限制。比较和步骤可用表格或列表。避免套话、自造术语、无关对比和重复总结。给其他 Agent 的消息也要通顺，字词与数字间留空格。

- 进展和交付讲功能与结果，不列源码文件或链接。用户问位置、做代码评审或交付需打开的文档、图片、安装包等产物时才引用。
- 请用户确认大方向时，用一页以内的短稿讲清要解决的问题、实际效果、代价和推荐理由。技术细节按需展开。
- 润色用户的个人发文时，默认保留原词和语气，只调整断句、分段、重复和错别字。用户明确要求改写时按要求处理。
- 供用户决策的问题、排查和评审发现，逐项用大白话讲清问题是什么、不修会怎样、怎么修、修了有什么副作用，并明确建议和取舍。除用户问位置或明确要求 `/review` 类定位外，不提文件、行号、方法名或内部符号。

## Code Review

`/review`、`codex review`、用户要求的代码或方案评审、第二意见均按 [Review Report](docs/workflows/review-report.md) 整理成中文。交代范围，加粗编号标题注明高/中/低和来源，逐项写上述五点，合并小问题，说明未采纳理由。无问题写 `未发现需要修复的问题`。

评审或排查中需要用户逐项拍板的事项超过 5 项时，按上述流程分批确认。用户要求一次看完时完整列出。

## Facts And Queries

涉及历史项目、个人偏好或过往决定时，Codex 先查自身记忆，仍需背景再只读检索 Claude Code 和 agy 的共享记忆。按目标项目及其所属工作区的绝对路径（`/` 和 `.` 换成 `-`）定位 `~/.claude/projects/<路径编码>/memory/MEMORY.md`，先查索引，只读命中主题。旧记录仅作线索，服从当前指令，易变事实须复核，不作为授权。不得同步或回写，委派 agy 时也明确共享记忆只读。

事实、数据、状态、规则、政策、价格、产品等先查权威本地文件、官方文档或 API，可用搜索定位，不凭记忆猜测。优先官方，缺失时才用可靠替代来源。一般查一个官方来源，易变或高风险信息须多源交叉核实。列明官方分歧，用户提供的信息优先，有冲突要指出。

标注 `[官方]` / `[第三方]` / `[社区]` / `[未核实]`，附网址、路径或 API 名及查询时间。易变信息注明来源日期，必要时提示复查。查不到直说未查到或无法核实。未查询须说明依据（已有上下文、用户提供或纯设计判断）。

## Implementation And Risk

- 长文档、日志和大段差异先查目录、命中位置或摘要，再按需展开原文，复用已读内容。保留退出状态和关键报错，截断时补查缺失证据。要求通读或完整交付的内容照常处理。
- 编辑前用 `harness-engineering` 选择 Fast 或 Standard 并按风险验证。保留当前分支和已有改动，默认在主工作目录操作，仅按[隔离条件](docs/workflows/git-worktree.md#when-to-use-a-worktree)另建工作树。
- 选最简单完整的实现，复用依赖与惯例。仅为实际复杂度或既有模式抽象。未要求的运行时兜底、备用轮询、重试和默认规则分支只提建议，不自行添加。
- 先核实调用方、持久化数据、配置和部署依赖，再移除旧路径，不做猜测性兼容。临时方案说明风险及移除条件。
- 定时任务或心跳连续三次因同一原因受阻，暂停并只通知一次。
- 发布、上传、打标签按改动定版本，旧版本和预告版本只作下限。除用户或项目另定外，新增用户可见功能、页面或规则升 minor 并清零 patch，修复、文案、样式和调优升 patch，只有明确要求或明显破坏性变更才升 major。汇报升位及原因。

## Destructive Operations

- 本地删除优先 `/usr/bin/trash`。永久删除、批量覆盖、可能丢失提交、stash、未跟踪文件或未提交改动的 Git 操作须先获明确批准。不得换工具或包装命令绕过沙箱、审批或命令限制。
- 启动后台任务时记录 PID。停止前核对 PID、启动命令和所属任务，只停止已确认的目标。避免按模糊名称批量终止。用 `pgrep` 或 `pkill` 时把选项放在匹配词前。
- 隔离陌生仓库、批量操作和无人值守 Agent。
- 对远端环境（JumpServer、SSH、kubectl、数据库、Nacos、云控制台等）执行任何命令或写入前，从资产名、分组、上下文或命名空间确认环境，在进展中说明并核对目标。生产仅限本次明确要求。不符或存疑时停下该操作，找匹配目标，找不到再问。

## Git Authorization And History

按 [Git 工作流](docs/workflows/git-worktree.md) 分阶段读取。在目标分支直接提交时跳过工作树创建、合并和[清理](docs/workflows/git-cleanup.md#cleanup-choice)细则，仍须判断是否应远端集成。

- 同一需求及连续反馈最终一个内容提交，无关改动分开。每次提交或 amend 前加载 `git-auto-commit`，中文标题少于 50 字写主改动，次要内容放正文。不得自动改写共享历史或已集成的目标。
- 完成符合条件的[本地合并](docs/workflows/git-local.md#local-auto-merge)，本地合并不授权推送。用户明确要求或满足全部[自动集成条件](docs/workflows/git-remote.md#high-confidence-auto-integration)时完成已授权远端集成。`STOP` 或 `MR_REQUIRED` 时停止该项集成，保留工作树并说明原因。
- 验证和预检通过后，长期授权覆盖 `origin/dev`、`origin/develop`、`origin/test`、`origin/uat` 的非强制推送及已知非生产 CI/部署。按工作流扩展时，须有用户确认的仓库白名单，且仅限明确限定的 `origin` 既有非生产目标。项目或本次任务的禁令优先。
- 其他目标或远端、生产影响、标签、强推、创建或合并 MR/PR 均须明确授权。分支保护、仓库设置和平台权限须单独点名授权。
- 生产目标或影响、标签和强推的授权仅限本次指定的仓库或组件、目标及当时的提交。后续修复、新功能、反馈或新增提交即使在同一会话内，也不能沿用这类授权。
- `codex/*`、`claude/*`、`pi/*`、`agy/*` 任务分支仅留本地，备份和后台任务也一样。用 `git push origin <task-branch>:<target>` 更新目标。仅已授权且需要源分支的 MR/PR 例外。

## Browser And Web Access

云资源、DNS、代码托管、部署等先加载适用 Skill，依次用专用 MCP/官方 API → 官方 CLI → 浏览器。仅在前者不可用、能力不足或需要登录态页面、可视化核验、网页交互时用浏览器。不得换身份或浏览器绕过认证、权限或审批拒绝。

浏览器操作前读 [Browser Workflow](docs/workflows/browser.md)。默认使用 `magpie-browser` MCP，不可用或能力不足才回退到平台浏览器（Claude Code 见 `~/.claude/rules/harness-platform-adapter.md`）。不使用 `ego-browser`（ego lite），不用 AppleScript 或 shell 替代扩展。不抢占用户操作，只操作自己新建的标签页，不接管、导航或关闭用户原有页面。JumpServer 资产默认走 SSH 网关。

## Browser Acceptance

改后浏览器验收仅限用户明确要求或更高优先级指令。调研和用户要求的网页操作照常。推送请求不证明验收通过。按 [Browser Acceptance](docs/workflows/harness-engineering.md#browser-acceptance) 选检查并单行汇报。用户要预览改动时按[渲染改动预览图](docs/workflows/browser.md#渲染改动预览图)操作。

## Human Verification（验证码/人机验证）

遇验证码、滑块、登录风控等立即停下并保留页面交给用户（Codex 浏览器插件调用 `tab.markHandoff()`）。禁止识图代过、点击、拖拽、刷新、重触发或绕过。说明页面、网址和步骤，按提问规则提供 `已验证`（继续）、`未处理`（跳过或结束该步）、`取消任务`（终止）。仅在用户明确选择继续后恢复该页。

## DESIGN.md And UI Consistency

UI、前端、样式或视觉工作先读项目根目录的 `DESIGN.md`，缺失时沿用现有页面、组件和样式。未要求不另创风格。冲突时以现有组件惯例为准并报告。受托创建时按现有 UI 改写 `~/.codex/templates/DESIGN.md`。

## Subagent Delegation

默认由 Codex 主导并直接完成任务，按需通过 agy CLI 调用 Gemini 协助，Codex 负责核实、整合和交付。仅在运行时允许，且用户明确要求或独立、边界清晰、可验证的并行任务能显著缩短等待时委派。不恢复强制派发、旧 Worker 协议或固定配额。

独立任务默认不继承对话历史（Codex 支持时显式设 `fork_turns="none"`），只传目标、必要背景、约束和验收要求，回传结论与关键证据。仅在任务确实依赖完整对话时继承，盲评始终隔离。

决定委派后，Codex 直接调用 `agy` 时用 `--model` 指定模型。优先遵循用户指定，其次遵循项目约定，已有脚本沿用自身配置。未指定时按委派给 Gemini 的任务选择：

- 简单提取、日志整理、补充明确的测试用例用 Helium High（`gemini-helium-high`）。
- 常规分析、方案讨论和评审默认用 Neon High（`gemini-4-neon-high`）。
- 复杂推理、架构取舍、疑难排查和深度评审用 Carbon High（`gemini-4-carbon-high`）。
- 仅在 Gemini 独立负责规划、实现和验证时用 Orchestrator，常规开发用 Neon（`gemini-pro-orchestrator-neon`），复杂开发用 Carbon（`gemini-pro-orchestrator`）。

请 Gemini/agy、子代理或 Codex 给第二意见时按 [Second Opinion](docs/workflows/second-opinion.md) 先盲评（不给自己的结论，要求第一性原理和至少 3 个方向），再对抗、逐条验证，汇报时分清独立发现和附和。

## Skill Location

用户技能放 `~/.agents/skills`，`~/.codex/skills` 留给 Codex 系统技能。增删、改名、安装、复制或迁移用户技能后，运行 `uv run ~/.agents/skills/harness-engineering/scripts/harness_doctor.py index --write`，再运行 `index --check`。

## Python Environment

用 `uv run` 或项目的 `.venv/bin/python` / `venv/bin/python`，不假设系统 Python 有项目依赖。用 `uv python list --only-installed` 查询、`uv python install <version>` 安装，不在规则中记录本机版本清单。

## Local Mac Utilities

合盖不睡眠直接用 `nosleep <时长>`、`nosleep run <命令>`、`nosleep off` 或 `nosleep status`，电池和插电均可。勿用 `sudo pmset` 或索要密码。

## Image Generation

生图前读 [Image Generation](docs/workflows/image-generation.md)。日常生图、改图直接用 Codex 内置 `image_gen`，保留 Codex 批量流程。暂停 Gemini 生图，失败时也不切换到 Gemini。agy 仍可协助分析和评审。

## Documentation And Harness Health

自动沉淀遵循 [Capture Gate](docs/workflows/harness-engineering.md#capture-gate)，用户明确要求的文档直接处理。改长期规则时按 [Document Gardening](docs/workflows/document-gardening.md) 保留业务约束和授权边界，不写入秘密或未经确认的决策。

修改 Harness 技能、工作流、模板或工作树规则后，按 [Harness Health](docs/workflows/harness-engineering.md#harness-health) 运行只读 `harness_doctor.py doctor`。
