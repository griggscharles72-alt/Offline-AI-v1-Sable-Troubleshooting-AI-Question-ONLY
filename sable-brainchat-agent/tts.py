import os
import shutil
import subprocess

def say(text: str):
    if not text or not text.strip():
        return

    tts = shutil.which("espeak-ng") or shutil.which("espeak")
    if not tts:
        return  # don't break the brain

    voice = os.getenv("SABLE_VOICE", "en-us+f3")
    rate = os.getenv("SABLE_RATE", "165")
    pitch = os.getenv("SABLE_PITCH", "58")

    try:
        subprocess.run(
            [tts, "-v", voice, "-s", str(rate), "-p", str(pitch), text],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False
        )
    except Exception:
        pass
