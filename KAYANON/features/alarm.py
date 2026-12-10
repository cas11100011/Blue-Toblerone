import os
import shutil
import subprocess
import sys
import time

from storage import DATA, RINGTONE_DIR
from helpers import header, ask_int, ask_str

PRESETS = {
    "Classic Beep": [(1000, 400)] * 3,
    "Rapid Chime": [(1500, 150)] * 6,
    "Soft Rise": [(600, 300), (800, 300), (1000, 450)],
}


def beep_tone(freq, ms):
    try:
        import winsound

        winsound.Beep(freq, ms)
    except Exception:
        print("\a", end="", flush=True)
        time.sleep(ms / 1000)


def play_file(path):
    try:
        if sys.platform.startswith("win"):
            if path.lower().endswith(".wav"):
                import winsound

                winsound.PlaySound(path, winsound.SND_FILENAME)
            else:
                os.startfile(path)
        elif sys.platform == "darwin":
            subprocess.Popen(["afplay", path])
        else:
            subprocess.Popen(["xdg-open", path])
    except Exception:
        print("\a  (Could not play that file, used a basic beep instead.)")


def play_alarm():
    tone = DATA["profile"]["ringtone"]
    if tone in PRESETS:
        for freq, ms in PRESETS[tone]:
            beep_tone(freq, ms)
    elif os.path.exists(tone):
        play_file(tone)
    else:
        print("\a*BEEP*")


def ringtone_menu():
    header("Alarm Ringtones")
    print(f"  Current: {os.path.basename(DATA['profile']['ringtone'])}\n")

    imported = []
    if os.path.isdir(RINGTONE_DIR):
        imported = [
            os.path.join(RINGTONE_DIR, f) for f in sorted(os.listdir(RINGTONE_DIR))
        ]

    labels = (
        list(PRESETS)
        + [f"Imported: {os.path.basename(p)}" for p in imported]
        + ["Import a new audio file"]
    )
    for i, label in enumerate(labels, 1):
        print(f"  [{i}] {label}")
    idx = ask_int("Pick one: ", 1, len(labels)) - 1

    if idx < len(PRESETS):
        DATA["profile"]["ringtone"] = list(PRESETS)[idx]
    elif idx < len(PRESETS) + len(imported):
        DATA["profile"]["ringtone"] = imported[idx - len(PRESETS)]
    else:
        path = ask_str("Full path of your audio file: ").strip('"').strip("'")
        if not os.path.isfile(path):
            print("  File not found.")
            return
        os.makedirs(RINGTONE_DIR, exist_ok=True)
        dest = os.path.join(RINGTONE_DIR, os.path.basename(path))
        shutil.copy(path, dest)
        DATA["profile"]["ringtone"] = dest
        print("  Imported!")
    print("  Playing a preview...")
    play_alarm()
