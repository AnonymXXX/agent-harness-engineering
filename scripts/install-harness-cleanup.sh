#!/bin/sh
# Installs the weekly Harness stale-worktree cleanup as a launchd agent (Mondays 10:00).
# Usage: scripts/install-harness-cleanup.sh            install or refresh
#        scripts/install-harness-cleanup.sh --uninstall
set -eu
LABEL=com.anonym.harness-cleanup
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
if [ "${1:-}" = "--uninstall" ]; then
  launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
  rm -f "$PLIST"
  echo "removed $LABEL"
  exit 0
fi
UV=$(command -v uv)
REPO=$(cd "$(dirname "$0")/.." && git rev-parse --path-format=absolute --git-common-dir | sed 's#/\.git$##')
LOG="$HOME/.agents/state/harness-cleanup.log"
mkdir -p "$HOME/.agents/state" "$HOME/Library/LaunchAgents"
cat > "$PLIST" <<PL
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key>
  <array>
    <string>$UV</string><string>run</string>
    <string>$HOME/.agents/skills/harness-engineering/scripts/harness_doctor.py</string>
    <string>cleanup</string><string>--safe</string><string>--notify</string>
    <string>--repo-root</string><string>$HOME/Documents/jobs</string>
    <string>--repo-root</string><string>$REPO</string>
  </array>
  <key>EnvironmentVariables</key>
  <dict><key>PATH</key><string>$(dirname "$UV"):/usr/bin:/bin:/usr/sbin:/sbin</string></dict>
  <key>StartCalendarInterval</key>
  <dict><key>Weekday</key><integer>1</integer><key>Hour</key><integer>10</integer><key>Minute</key><integer>0</integer></dict>
  <key>StandardOutPath</key><string>$LOG</string>
  <key>StandardErrorPath</key><string>$LOG</string>
</dict>
</plist>
PL
plutil -lint "$PLIST" >/dev/null
launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
launchctl bootstrap "gui/$(id -u)" "$PLIST"
echo "installed $LABEL -> $PLIST (log: $LOG)"
