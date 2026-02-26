#!/usr/bin/env bash
set -euo pipefail

echo "== Python =="
python3 --version

echo
echo "== Tkinter =="
python3 -m tkinter -c "print('tk ok')" 2>/dev/null || echo "tkinter check failed (install python3-tk)"

echo
echo "== Ollama endpoint =="
curl -sS http://127.0.0.1:11434/api/tags | head -c 300 || echo "ollama not reachable on 127.0.0.1:11434"
echo
echo
echo "== Agent self-test (one-shot) =="
echo "hello" | python3 brain.py --mode advise --timeout 30 || true

echo
echo "== GUI launch =="
echo "Run: python3 brainchat.py"
