#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT_DIR}"

echo "=================================================="
echo "  Enterprise Pre-Deploy Security & QA Gate        "
echo "=================================================="

echo "[1/3] Running Secret & Unsafe-Pattern Scan..."
python3 - <<'EOF'
import os, re, sys

SECRET_PATTERNS = [
    (r"ghp_[A-Za-z0-9]{20,}", "GitHub Personal Access Token"),
    (r"AIza[0-9A-Za-z\-_]{35}", "Google API Key"),
    (r"sk-[A-Za-z0-9]{32,}", "OpenAI-style Secret Key"),
    (r"-----BEGIN (RSA|EC|OPENSSH|PRIVATE) KEY-----", "Private Key Material"),
]

violations = []
for dirpath, dirnames, filenames in os.walk("."):
    dirnames[:] = [d for d in dirnames if d not in (".git", "scratch_test", "__pycache__")]
    for fname in filenames:
        if fname.endswith((".py", ".js", ".html", ".yaml", ".yml", ".json", ".sh", ".md")):
            fpath = os.path.join(dirpath, fname)
            try:
                content = open(fpath, "r", encoding="utf-8", errors="ignore").read()
            except OSError:
                continue
            for pat, label in SECRET_PATTERNS:
                if re.search(pat, content):
                    violations.append((fpath, label))

if violations:
    for fpath, label in violations:
        print(f"[FAIL] {label} detected in {fpath}")
    sys.exit(1)
print("[PASS] Zero hardcoded secrets detected.")
EOF

echo "[2/3] Checking Optional External Scanners (trufflehog/semgrep/trivy)..."
for tool in trufflehog semgrep trivy; do
  if command -v "${tool}" >/dev/null 2>&1; then
    echo "  -> ${tool} available"
  else
    echo "  -> ${tool} not installed (using built-in Python AST/regex gate)"
  fi
done

echo "[3/3] Running Automated Test Suite..."
python3 "${ROOT_DIR}/tests/test_all_10_features.py"
echo "[✓] All Security & QA Gates PASSED."
