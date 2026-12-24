# Commit Message Examples

Use this reference when a commit needs a body. [Git Auto Commit](../SKILL.md) owns current scope, grouping, and execution rules. The original `/commit` command is preserved in Git history; it is not a second active instruction source.

## Message File

Put the main user-visible change in the subject. Use one paragraph of Chinese bullet lines for secondary changes, including mixed logic in one file. Describe both source changes and generated deliverables when both must be committed. Leave unrelated or unauthorized changes out of the commit.

Use a temporary UTF-8 message file. Preview it and verify a single blank line after the subject, real line breaks and no blank lines between bullets.

```text
fix: 修复登录过期后的页面跳转

- 统一处理会话失效后的返回位置
- 补充会话过期的行为回归测试
```

Run `git commit -F <message-file>`. If a file is impractical, use separate `-m` arguments for the subject and the entire body, with real line breaks inside the body. Never use literal `\n`, one argument for both subject and body, or one argument per bullet.

Check the recorded message with `git log --format=%B -1 HEAD` and verify the separator. For a malformed, unshared current-task commit, correct it immediately with `git commit --amend -F <message-file>` when safe under the global history rules, then verify again. Never rewrite shared or integrated history automatically. Remove the temporary file after verification.

## Hook locations

`scripts/check_commit_message.py` runs before shell commands in Claude Code (`PreToolUse` hook in `~/.claude/settings.json`), Codex (`~/.codex/hooks.json`, active once trusted in `/hooks`) pi (`~/.pi/agent/extensions/commit-message-check.ts`) and Antigravity CLI (`~/.gemini/config/hooks.json` through `commit-message-check.py`), and blocks a `git commit` whose subject breaks these rules (over 50 characters, a trailing period, several changes strung together without a body, no blank line before the body, a literal `\n`). Fix the message instead of working around the hook.
