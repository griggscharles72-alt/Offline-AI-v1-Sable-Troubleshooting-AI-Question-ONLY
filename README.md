# Offline-AI-v1-Sable-Troubleshooting-AI-Question-ONLY# SABLE BrainChat + System Brain Agent (Offline)

This package gives you a desktop chat window that **talks to your existing agent (brain.py)** — not directly to Ollama.

Ollama is still the local model backend, but **only `brain.py` calls it**.
BrainChat calls `brain.py` as a subprocess and displays the validated JSON output.

## Files
- `brain.py` — your agent pipeline (prompt -> ollama -> schema -> memory -> tts)
- `brainchat.py` — GUI chat window that calls `brain.py`
- `memory.py` — SQLite memory
- `schema.py` — JSON enforcement
- `tts.py` — voice output
- `config.py` — defaults + DB path (`./data/memory.sqlite`)
- `data/` — persistent data directory

## Install (Ubuntu)
```bash
bash scripts/install_deps.sh
```

## Prereqs
- Ollama running locally on `127.0.0.1:11434`
  - Quick check:
    ```bash
    curl -s http://127.0.0.1:11434/api/tags | head
    ```

## Run
```bash
python3 brainchat.py
```
or:
```bash
bash scripts/run.sh
```

## Quick self-test
```bash
bash scripts/checks.sh
```

## Troubleshooting
### 1) No GUI window
Install Tk:
```bash
sudo apt-get install -y python3-tk
```
Then run again.

### 2) Error: Ollama connection failed
Ollama isn’t reachable on 127.0.0.1:11434.
Run the curl check above and ensure Ollama is running.

### 3) Memory not storing
DB path is `data/memory.sqlite`.
Check:
```bash
ls -la data/
sqlite3 data/memory.sqlite 'select count(*) from memory;'
```

### 4) TTS silent
Install:
```bash
sudo apt-get install -y espeak-ng
```
Test:
```bash
python3 -c "from tts import say; say('SABLE TTS test')"
```
