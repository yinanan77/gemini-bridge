#!/usr/bin/env bash
set -euo pipefail
export PATH="$HOME/.local/bin:$PATH"
if ! command -v agy >/dev/null; then
  installer=$(mktemp)
  trap 'rm -f "$installer"' EXIT
  curl -fsSL https://antigravity.google/cli/install.sh -o "$installer"
  bash "$installer"
fi
printf '%s\n' '请在官方登录页选择你自己的 Google 账号。完成后退出 agy，脚本会继续测试。'
agy
python3 "$(dirname "$0")/verify_live_neon.py"
