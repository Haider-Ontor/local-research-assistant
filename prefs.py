"""Your app preferences - the choices made in ⚙️ Settings, such as the theme - kept in data/settings.json.

Missing, unreadable or unknown values fall back to the defaults below, so an older copy of the app (or a hand-edited
file) never stops the app from starting. Settings that need a restart or a file of their own (folders, model files,
what you work on) stay in local_settings.py."""
import json
import os
import tempfile
import config

PATH = config.DATA_DIR / "settings.json"
DEFAULTS = {
    "theme": "classic",
}


def load():
    """All preferences: the saved ones over the defaults."""
    out = dict(DEFAULTS)
    try:
        saved = json.loads(PATH.read_text("utf-8"))
        if isinstance(saved, dict):
            out.update(saved)
    except Exception:
        pass
    return out


def get(key):
    return load().get(key, DEFAULTS.get(key))


def set(key, value):
    """Save one preference (written to a temporary file first, so a crash never leaves half a file)."""
    data = load()
    data[key] = value
    PATH.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=PATH.parent, prefix="settings.", suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
    os.replace(tmp, PATH)
