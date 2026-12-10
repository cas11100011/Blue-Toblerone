import json
import os

try:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
except NameError:
    BASE_DIR = os.getcwd()

DATA_FILE = os.path.join(BASE_DIR, "usep_app_data.json")
RINGTONE_DIR = os.path.join(BASE_DIR, "ringtones")

DEFAULT_DATA = {
    "profile": {"age": None, "ringtone": "Classic Beep"},
    "courses": [],
    "study_sessions": [],
    "calendar": [],
    "projects": [],
    "events": [],
    "budget": {"allowance": 0.0, "expenses": []},
    "sleep_logs": [],
    "relax_logs": [],
    "wellness": [],
}

DATA = {}


def _fresh_defaults():
    return json.loads(json.dumps(DEFAULT_DATA))


def load_data():
    DATA.clear()
    DATA.update(_fresh_defaults())
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                saved = json.load(f)
            DATA.update(saved)
        except (json.JSONDecodeError, OSError):
            print("  Warning: data file unreadable, starting fresh.")
    for key, value in _fresh_defaults().items():
        DATA.setdefault(key, value)


def save_data():
    tmp = DATA_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(DATA, f, indent=2, ensure_ascii=False)
    os.replace(tmp, DATA_FILE)
