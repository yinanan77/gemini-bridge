#!/usr/bin/env bash
# The official CLI alone handles OAuth. Never collect codes in this script.
set -euo pipefail
export PATH="$HOME/.local/bin:$PATH"
mode=${1:---setup}
case "$mode" in
  --status|--verify|--setup) ;;
  *) echo 'Usage: bash bridge/mobile-setup.sh [--status|--verify|--setup]' >&2; exit 64 ;;
esac
fail() { printf '%s\n' "$2" >&2; exit "$1"; }
if [[ -n ${GEMINI_API_KEY:-} || -n ${AGY_ADC_AUTH:-} || -n ${GOOGLE_APPLICATION_CREDENTIALS:-} ]]; then
  fail 12 '已停止。此测试只使用个人 Google 登录，请在未配置 API 密钥或云服务凭据的终端中运行。'
fi
if ! command -v agy >/dev/null; then
  [[ "$mode" == --setup && -t 0 && -t 1 && -z ${CI:-} ]] || fail 11 '未安装 agy。请在个人终端运行安装脚本。'
  installer=$(mktemp)
  trap 'rm -f "$installer"' EXIT
  curl -fsSL https://antigravity.google/cli/install.sh -o "$installer"
  bash "$installer"
fi
help_text=$(agy login --help 2>&1) || fail 11 '无法使用 agy login。请检查 CLI 或运行 agy update。'
[[ "$help_text" == *--status* && "$help_text" == *--no-browser* ]] ||
  fail 11 '需要 agy 1.5.28 或更高版本，请运行 agy update。'
check_login() {
  local rc=0
  agy login --status >/dev/null 2>&1 || rc=$?
  case "$rc" in
    0) return 0 ;;
    1) return 1 ;;
    *) fail 13 "无法确定登录状态（退出码 $rc）。未发起新授权。" ;;
  esac
}
if ! check_login; then
  printf '%s\n' 'AUTH_REQUIRED  当前执行端未登录。尚未向模型发送任务。'
  [[ "$mode" == --setup ]] || exit 10
  [[ -t 0 && -t 1 && -z ${CI:-} ]] || fail 14 '只能在本人的交互式终端授权，不能在 CI 中登录。'
  printf '%s\n' '在同一台手机上打开下方 Google 登录链接，选择自己的账号。' \
    '只把本次授权码粘贴到下方 agy 的输入提示中，按回车。不要发送到聊天、仓库或普通命令行。' \
    '若终端无法读取剪贴板，按 Ctrl+C 停止，请勿反复申请验证码。'
  agy login --no-browser || fail 15 '登录中断或失败，本次没有派单。'
  check_login || fail 16 '授权后仍未检测到登录，本次没有派单。'
fi
echo 'AUTH_OK  本执行端检测到登录。'
if [[ "$mode" == --status ]]; then exit 0; fi
echo '正在验证 gemini-4-neon-high 的实际回执。'
exec python3 "$(dirname "$0")/verify_live_neon.py"
