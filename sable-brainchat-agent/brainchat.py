#!/usr/bin/env python3
"""
brainchat.py — SABLE BrainChat (OFFLINE UI)

This GUI DOES NOT talk to Ollama directly.
It calls your existing agent pipeline (brain.py) as a subprocess, so you get:
- your prompt builder
- your schema validation
- your SQLite memory (when enabled)
- your TTS (when enabled)
Ollama is still the local model backend, but only brain.py touches it.

Run:
  python3 brainchat.py
"""

from __future__ import annotations

import json
import subprocess
import threading
import tkinter as tk
from tkinter import ttk

from config import DEFAULT_MODEL, DEFAULT_TIMEOUT, DEFAULT_MODE


def _pretty(v: dict) -> str:
    out = []
    out.append((v.get("summary") or "").strip())
    obs = v.get("observations") or []
    rec = v.get("recommendations") or []
    if obs:
        out.append("\nOBSERVATIONS")
        out.extend([f"- {x}" for x in obs])
    if rec:
        out.append("\nRECOMMENDATIONS")
        out.extend([f"- {x}" for x in rec])
    out.append(f"\nconfidence={v.get('confidence')}  mode={v.get('mode')}  model={v.get('model')}")
    return "\n".join(out).strip()


class BrainChat(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("SABLE — BrainChat (uses brain.py)")
        self.geometry("1020x760")

        top = ttk.Frame(self)
        top.pack(fill="x", padx=10, pady=(10, 0))

        ttk.Label(top, text="Model:").pack(side="left")
        self.model_var = tk.StringVar(value=DEFAULT_MODEL)
        ttk.Entry(top, textvariable=self.model_var, width=18).pack(side="left", padx=(6, 14))

        ttk.Label(top, text="Mode:").pack(side="left")
        self.mode_var = tk.StringVar(value=DEFAULT_MODE)
        ttk.Combobox(top, textvariable=self.mode_var, values=["advise", "plan"], width=10, state="readonly").pack(side="left", padx=(6, 14))

        ttk.Label(top, text="Timeout:").pack(side="left")
        self.timeout_var = tk.IntVar(value=DEFAULT_TIMEOUT)
        ttk.Entry(top, textvariable=self.timeout_var, width=6).pack(side="left", padx=(6, 14))

        self.memory_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(top, text="Memory (SQLite)", variable=self.memory_var).pack(side="left", padx=(0, 14))

        self.tts_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(top, text="TTS", variable=self.tts_var).pack(side="left", padx=(0, 14))

        self.raw_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(top, text="Show raw JSON", variable=self.raw_var).pack(side="left", padx=(0, 14))

        clear_btn = ttk.Button(top, text="Clear", command=self.clear_chat)
        clear_btn.pack(side="right")

        self.text = tk.Text(self, wrap="word", state="disabled")
        self.text.pack(fill="both", expand=True, padx=10, pady=10)

        bottom = ttk.Frame(self)
        bottom.pack(fill="x", padx=10, pady=(0, 10))

        self.entry = tk.Text(bottom, height=4)
        self.entry.pack(side="left", fill="x", expand=True)

        send_btn = ttk.Button(bottom, text="Send", command=self.send)
        send_btn.pack(side="left", padx=(10, 0))

        self.bind("<Control-Return>", lambda e: self.send())

        self.append("SABLE", "Online. Type a message and hit Send. (Ctrl+Enter also works.)")

    def clear_chat(self):
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        self.text.configure(state="disabled")

    def append(self, who: str, msg: str):
        self.text.configure(state="normal")
        self.text.insert("end", f"{who}: {msg}\n\n")
        self.text.see("end")
        self.text.configure(state="disabled")

    def _call_agent(self, user_text: str) -> dict:
        model = (self.model_var.get() or DEFAULT_MODEL).strip()
        mode = (self.mode_var.get() or DEFAULT_MODE).strip()
        try:
            timeout = int(self.timeout_var.get())
        except Exception:
            timeout = DEFAULT_TIMEOUT

        argv = ["python3", "brain.py", "--model", model, "--mode", mode, "--timeout", str(timeout)]
        if self.memory_var.get():
            argv.append("--memory")
        if self.tts_var.get():
            argv.append("--tts")

        cp = subprocess.run(
            argv,
            input=user_text.strip() + "\n",
            text=True,
            capture_output=True,
            cwd=".",  # assumes brainchat.py next to brain.py
            timeout=timeout + 60,
            check=False,
        )

        out = (cp.stdout or "").strip()
        err = (cp.stderr or "").strip()

        if not out:
            raise RuntimeError(f"brain.py produced no output. rc={cp.returncode} stderr={err[:400]}")

        try:
            j = json.loads(out)
        except Exception:
            raise RuntimeError(f"brain.py output not JSON.\nstdout={out[:400]}\nstderr={err[:400]}")

        if isinstance(j, dict) and j.get("error"):
            raise RuntimeError(f"brain.py error: {j.get('error')}")

        return j

    def send(self):
        prompt = self.entry.get("1.0", "end").strip()
        if not prompt:
            return
        self.entry.delete("1.0", "end")
        self.append("You", prompt)

        show_raw = bool(self.raw_var.get())

        def worker():
            try:
                j = self._call_agent(prompt)
                reply = json.dumps(j, indent=2) if show_raw else _pretty(j)
                self.after(0, lambda: self.append("SABLE", reply))
            except Exception as e:
                self.after(0, lambda: self.append("Error", str(e)))

        threading.Thread(target=worker, daemon=True).start()


if __name__ == "__main__":
    BrainChat().mainloop()
