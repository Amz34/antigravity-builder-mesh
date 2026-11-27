#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PYTHONPATH="${SCRIPT_DIR}:${SCRIPT_DIR}/src/features:${PYTHONPATH:-}"

echo "========================================================="
echo "  Google Antigravity 10-Primitive Hub | Gemini 4 Neon    "
echo "========================================================="

case "${1:-start}" in
  start)
    PORT="${2:-8188}"
    echo "[+] Launching Hub API & Interactive Dashboard on port ${PORT}..."
    python3 "${SCRIPT_DIR}/server.py"
    ;;
  test)
    echo "[+] Running comprehensive 10-feature automated test suite..."
    python3 "${SCRIPT_DIR}/tests/test_all_10_features.py"
    ;;
  exec-all)
    echo "[+] Executing all 10 primitives programmatically via CLI..."
    python3 -c "
import sys, json
sys.path.insert(0, '${SCRIPT_DIR}/src/features')
from server import HubRequestHandler
handler = HubRequestHandler.__new__(HubRequestHandler)
result = handler._exec_all()
print(json.dumps(result, indent=2))
"
    ;;
  *)
    echo "Usage: $0 {start [port]|test|exec-all}"
    exit 1
    ;;
esac
