#!/usr/bin/env bash
set -euo pipefail

sudo apt-get update
sudo apt-get install -y \
  python3 python3-tk sqlite3 curl ca-certificates

# Optional TTS
sudo apt-get install -y espeak-ng || true

echo "OK: deps installed"
echo "Next: make sure Ollama is installed + running on 127.0.0.1:11434"
