#!/usr/bin/env bash
set -euo pipefail

# 定位技能真实目录（相对脚本自身，不依赖硬编码路径，兼容迁移/软链）
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# 探测真实可用的 Python：跳过 Windows 商店占位 stub（如 python3 指向 WindowsApps，
# 存在但一运行就静默失败），只选能真正执行 import 的解释器。
PYTHON_BIN=""
for cand in python3 python py; do
  if command -v "$cand" >/dev/null 2>&1; then
    if "$cand" -c "import sys" >/dev/null 2>&1; then
      PYTHON_BIN="$cand"
      break
    fi
  fi
done

if [ -z "$PYTHON_BIN" ]; then
  echo 'Python not found (checked python3 / python / py)' >&2
  exit 1
fi

echo "[env] using interpreter: $PYTHON_BIN"
"$PYTHON_BIN" "$SCRIPT_DIR/check_python_env.py"
