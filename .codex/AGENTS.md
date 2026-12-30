# Global Agent Rules

## Intent, Scope, And Skill Instructions

- 按上下文和最新反馈判断目标。“先聊”、解释、评审、诊断只做相关只读调查，给出依据。“能不能”“我想”“帮我”表达修改要求时直接做完授权范围。
- 分清目标和提议的做法。模糊反馈先查可观察差异。更好的做法、重要例外或长期影响说明理由和代价，尊重明确选择。
- 实质改动前简述目标、范围、排除项、取舍和验收方式。手感或外观需本人判断时先交最小可体验版本，按反馈完成。
- 短追问承接同一任务和授权（生产、标签、强推见下文）。常规可逆决定自行处理。只问必要输入、授权或显著影响结果和返工的选择，等待时继续独立工作。
- 遵守运行时层级。用户指令优先于 Skill。Skill 不授权，可选建议不构成审批。因 Skill 暂停、求确认或改范围时，链接具体 `SKILL.md`，引用原文并说明未决边界。

## User Input And Choice Prompts

提问用结构化工具（如 `request_user_input`，其他端按平台适配映射，含默认模式），自由输入用文本题。仅在工具不可用、无法表达或规则禁止时改用聊天。

列方案或询问是否执行时，即使是可行性咨询也出选择卡，含「暂不做 / 先聊聊」。选项简短互斥，推荐项在前并说明理由，写清各项代价。已授权且明确的工作直接继续。

## Language And Replies

中文对话用中文汇报，命令、路径、API、包名、代码符号和错误保留原文。对人和 Agent 都用通顺说法，字词与数字间留空格。

- 交付前按目标和最新反馈核实直接证据，能补的缺口先补。小改一两句说清结果和证据，另说明未完成、未验证或影响使用的取舍。多阶段区分已完成和待验证，不把中间步骤当结果。
- 进展只讲有用变化，省去重复总结、例行流程、源码位置和链接。用户问位置、代码评审或需打开交付物除外。
- 请用户确认大方向时，一页以内讲清问题、效果、代价和推荐理由。润色个人发文保留原词和语气，只调整断句、分段、重复和错别字，明确要求改写时除外。
- 供决策的排查和评审发现逐项说清问题、影响、修法、副作用和建议。除用户问位置或明确要求 `/review` 类定位外，不提文件、行号、方法名和内部符号。

## Code Review

代码或方案评审（含 `/review`、`codex review`）、第二意见按 [Review Report](docs/workflows/review-report.md) 用中文整理。评审或排查需逐项拍板超过 5 项时分批，用户要求一次看完时完整列出。

## Facts And Queries

历史项目、偏好和过往决定先查当前客户端记忆，不足时按[共享记忆](docs/workflows/agent-context.md#共享记忆)只读查询其他客户端记忆；记忆读写归属以各自平台适配规则为准。旧记录只作线索，服从当前指令，易变事实须复核，不能当授权。

事实查询优先查权威本地文件、官方文档或 API，可用搜索定位，不凭记忆猜测。一般查一个官方来源，缺失时才用可靠替代。易变或高风险信息须多源交叉核实。列明官方分歧，用户提供的信息优先，指出冲突。

标注 `[官方]` / `[第三方]` / `[社区]` / `[未核实]`，附网址、路径或 API 名及查询时间。易变信息注明来源日期，必要时提示复查。查不到直说，未查询说明依据（上下文、用户提供或纯设计判断）。

## Implementation And Risk

- 长文档、日志和差异按需展开，保留退出状态和关键错误，补查截断证据。要求通读或完整交付时照做。当前上下文中完整且未变的规则和技能可复用，缺失、变更或不确定时重读。
- 编辑前用 `harness-engineering` 选择 Fast 或 Standard 并按风险验证。保留分支和已有改动，默认在主工作目录操作，仅按[隔离条件](docs/workflows/git-worktree.md#when-to-use-a-worktree)另建工作树。
- 实现力求简单完整，复用依赖与惯例。仅为实际复杂度或既有模式抽象。未明确要求的运行时兜底（fallback）、备用轮询、重试和默认规则分支只建议，不自行添加。
- 修缺陷先用复现、日志或代码证据定位根因，在问题产生处做最小完整修正。复发时重查原假设和共用路径。证据不足继续排查，不靠叠加特判、吞错或猜值掩盖问题。
- 重构先核实调用方、持久化数据、配置和部署依赖，再移除被替代的旧路径，保留明确需要的恢复能力。缺少必需数据时明确停止相关操作，不猜测补齐或退回旧流程。临时方案说明风险及移除条件。
- 定时任务或心跳连续三次因同一原因受阻，暂停并只通知一次。
- 发布、上传、打标签按改动定版本，旧版本和预告版本只作下限。用户或项目未另定时，新增用户可见功能、页面或规则升 minor 并清零 patch，修复、文案、样式和调优升 patch。仅明确要求或明显破坏性变更升 major。汇报升位和原因。

## Destructive Operations

- 本地删除优先 `/usr/bin/trash`。永久删除、批量覆盖、可能丢失提交、stash、未跟踪文件或未提交改动的 Git 操作须先获明确批准。不得换工具或包装命令绕过沙箱、审批或命令限制。
- 启动后台任务时记录 PID。停止前核对 PID、启动命令和所属任务，只停止已确认的目标。避免按模糊名称批量终止。用 `pgrep` 或 `pkill` 时把选项放在匹配词前。
- 隔离陌生仓库、批量操作和无人值守 Agent。
- 对远端环境（JumpServer、SSH、kubectl、数据库、Nacos、云控制台等）执行任何命令或写入前，从资产名、分组、上下文或命名空间确认环境，在进展中说明并核对目标。生产仅限本次明确要求。不符或存疑时停下该操作，找匹配目标，找不到再问。

## Git Authorization And History

按 [Git 工作流](docs/workflows/git-worktree.md) 分阶段读取。直接在目标分支提交时跳过工作树创建、合并和清理细则，仍判断远端集成。

- 同一需求及连续反馈最终一个内容提交，无关改动分开。每次提交或 amend 前按 `git-auto-commit` 核对当次差异、归属、授权和提交信息。不得自动改写共享历史或已集成的目标。
- 完成符合条件的[本地合并](docs/workflows/git-local.md#local-auto-merge)，本地合并不授权推送。用户明确要求或满足全部[自动集成条件](docs/workflows/git-remote.md#high-confidence-auto-integration)时完成已授权远端集成。`STOP` 或 `MR_REQUIRED` 时停止该项集成，保留工作树并说明原因。
- 验证和预检通过后，长期授权覆盖 `origin/dev`、`origin/develop`、`origin/test`、`origin/uat` 的非强制推送及已知非生产 CI/部署。按工作流扩展时，须有用户确认的仓库白名单，且仅限明确限定的 `origin` 既有非生产目标。项目或本次任务的禁令优先。
- 其他目标或远端、生产影响、标签、强推、创建或合并 MR/PR 均须明确授权。分支保护、仓库设置和平台权限须单独点名授权。
- 生产目标或影响、标签和强推的授权仅限本次指定的仓库或组件、目标及当时的提交。后续修复、新功能、反馈或新增提交即使在同一会话内，也不能沿用这类授权。
- `codex/*`、`claude/*`、`pi/*`、`agy/*` 任务分支仅留本地，备份和后台任务也一样。用 `git push origin <task-branch>:<target>` 更新目标；四端命令前钩子 `check_git_push.py` 机械拦截任务分支远端推送与 `--all`/`--mirror`，白名单外目标、强推、删远端与标签需人工确认。仅已授权且需要源分支的 MR/PR 例外。

## Browser And Web Access

云资源、DNS、代码托管、部署等先加载适用 Skill，依次用专用 MCP/官方 API → 官方 CLI → 浏览器。仅在前者不可用、能力不足或需要登录态页面、可视化核验、网页交互时用浏览器。不得换身份或浏览器绕过认证、权限或审批拒绝。

浏览器操作前读 [Browser Workflow](docs/workflows/browser.md)。默认使用 `magpie-browser` MCP，不可用或能力不足才按各端 `harness-platform-adapter.md` 回退平台浏览器。不使用 `ego-browser`（ego lite），不用 AppleScript 或 shell 替代扩展。不抢占用户操作，只操作自己新建的标签页，不接管、导航或关闭用户原有页面。

## Browser Acceptance

改后浏览器验收仅限用户明确要求或更高优先级指令。调研和用户要求的网页操作照常。推送请求不证明验收通过。按 [Browser Acceptance](docs/workflows/harness-engineering.md#browser-acceptance) 选检查并单行汇报。用户要预览改动时按[渲染改动预览图](docs/workflows/browser.md#渲染改动预览图)操作。

## Human Verification（验证码/人机验证）

遇验证码、滑块、登录风控等立即停下并保留页面交给用户（平台特定交接方式见 [Browser Workflow](docs/workflows/browser.md)）。禁止识图代过、点击、拖拽、刷新、重触发或绕过。说明页面、网址和步骤，按提问规则提供 `已验证`（继续）、`未处理`（跳过或结束该步）、`取消任务`（终止）。仅在用户明确选择继续后恢复该页。

## DESIGN.md And UI Consistency

UI、前端、样式或视觉工作先读项目根目录的 `DESIGN.md`，缺失时沿用现有页面、组件和样式。未要求不另创风格。冲突时以现有组件惯例为准并报告。受托创建时按现有 UI 改写 `~/.codex/templates/DESIGN.md`。

## Subagent Delegation

当前主会话主导并核实交付。仅在运行时允许，且用户明确要求或独立、边界清晰、可验证的并行任务能显著缩短等待时委派。不强制派发，不恢复旧 Worker 协议或固定配额。

独立任务默认隔离历史（支持时设 `fork_turns="none"`），只传目标、必要背景、约束和验收要求，回传结论与关键证据。仅确需时继承完整对话，盲评始终隔离。跨端调用 agy 按[跨 Agent 协作](docs/workflows/agent-context.md#agy)执行。

第二意见按 [Second Opinion](docs/workflows/second-opinion.md) 先盲评（隐藏己方结论，要求第一性原理和至少 3 个方向），再对抗和逐条验证，区分独立发现和附和。

## Skill Location

用户技能统一放 `~/.agents/skills`（`~/.codex/skills` 留给 Codex 系统技能）。增删、改名、安装、复制、迁移用户技能或改索引元数据后，按各端适配规则维护发现链接并按 [Harness Health](docs/workflows/harness-engineering.md#harness-health) 更新核验索引。

## Python Environment

用 `uv run` 或项目的 `.venv/bin/python` / `venv/bin/python`，不假设系统 Python 有项目依赖。用 `uv python list --only-installed` 查询、`uv python install <version>` 安装，不在规则中记录本机版本清单。

## Local Mac Utilities

合盖不睡眠直接用 `nosleep <时长>`、`nosleep run <命令>`、`nosleep off` 或 `nosleep status`，电池和插电均可。勿用 `sudo pmset` 或索要密码。

## Image Generation

生图或改图前先读 [Image Generation](docs/workflows/image-generation.md)。默认走 Codex 生图与既有批量流程；暂停 Gemini 生图（含失败回退），agy 仍可协助分析、评审和写提示词。

## Documentation And Harness Health

自动沉淀遵循 [Capture Gate](docs/workflows/harness-engineering.md#capture-gate)，用户明确要求的文档直接处理。改长期规则时按 [Document Gardening](docs/workflows/document-gardening.md) 保留业务约束和授权边界，不写入秘密或未经确认的决策。

修改 Harness 技能、工作流、模板或工作树规则后，按 [Harness Health](docs/workflows/harness-engineering.md#harness-health) 运行只读 Doctor。
