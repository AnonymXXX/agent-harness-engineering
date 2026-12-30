/**
 * Git push guard
 *
 * Runs the shared Harness Git push check before every bash call:
 * - hard-blocks pushing local task branches (codex/*, claude/*, pi/*, agy/*) or --all / --mirror;
 * - allows normal non-forced pushes to origin/{dev,develop,test,uat};
 * - requires explicit confirmation for all other pushes (main/master/release, tags, force, delete, etc.).
 */

import { spawnSync } from "node:child_process";
import { homedir } from "node:os";
import { join } from "node:path";
import type { ExtensionAPI } from "@earendil-works/pi-coding-agent";

const SCRIPT = join(homedir(), ".agents/skills/harness-engineering/scripts/check_git_push.py");

export default function (pi: ExtensionAPI) {
	pi.on("tool_call", async (event, ctx) => {
		if (event.toolName !== "bash") return undefined;
		const command = event.input.command as string;
		if (!/\bgit\b/.test(command) || !/\bpush\b/.test(command)) return undefined;

		const result = spawnSync("python3", [SCRIPT, "--format", "json"], {
			input: JSON.stringify({ tool_name: "Bash", tool_input: { command }, cwd: ctx.cwd }),
			encoding: "utf8",
			timeout: 10_000,
		});
		if (result.status !== 0 || !result.stdout.trim()) return undefined;

		let verdict: { decision?: string; reason?: string };
		try {
			verdict = JSON.parse(result.stdout);
		} catch {
			return undefined;
		}
		if (verdict.decision === "deny") {
			return { block: true, reason: `推送被 Harness 守卫拦下：${verdict.reason || ""}` };
		}
		if (verdict.decision === "ask") {
			const reason = verdict.reason || "该 Git 推送不在非生产白名单内，需要明确授权";
			if (!ctx.hasUI) {
				return { block: true, reason: `非交互模式已拦截未确认推送：${reason}` };
			}
			const ok = await ctx.ui.confirm("确认 Git 推送", `${reason}\n\n命令：${command}`);
			if (!ok) {
				return { block: true, reason: `用户取消了本次推送：${reason}` };
			}
		}
		return undefined;
	});
}
