import json, logging, os
from pathlib import Path

DIR = Path(os.getenv("APPDATA") or Path.home()) / "AquaClock"
FILE = DIR / "settings.json"

def theme(c1, c2, text="#ffffff", alpha=35, light=False):
    return dict(color1=c1, color2=c2, text_color=text, transparency=alpha, light=light)

PRESETS = {
    "Crystal Glass": theme("#bfe9ff", "#e8dcff", "#10233f", 45, True),
    "Ocean Blue": theme("#0077ff", "#00d4c8", alpha=50),
    "Liquid Purple": theme("#7b2ff7", "#f107a3", alpha=50),
    "Midnight Black": theme("#05060a", "#1c2233", alpha=80),
    "Arctic Frost": theme("#f4fbff", "#b8d8f0", "#16324a", 70, True),
    "Emerald Glass": theme("#00875a", "#5cf2b0", alpha=45),
    "Sunset Gradient": theme("#ff5f6d", "#ffc371", alpha=60),
    "Minimal Transparent": theme("#808890", "#a0a8b0", alpha=8),
}

DEFAULTS = dict(PRESETS["Ocean Blue"], width=420, height=210, scale=100, radius=36,
    reflections=True, animations=True, blur=True, frost=25,
    glass_digits=True, analog=False, hour24=False, seconds=False, date=True, font="Segoe UI",
    time_size=58, date_size=14, zone="Local", weather=False, city="Madurai",
    on_top=True, locked=False, autostart=False, hide_taskbar=True,
    click_through=False, to_tray=True, x=None, y=None, themes={})

def load():
    cfg = json.loads(json.dumps(DEFAULTS))
    try:
        data = json.loads(FILE.read_text("utf-8"))
        for k, v in data.items():
            d = DEFAULTS.get(k, v)
            if k in DEFAULTS and (d is None or type(v) is type(d)):
                cfg[k] = v
    except FileNotFoundError:
        pass
    except Exception:
        logging.exception("Settings unreadable; using defaults")
    return cfg

def save(cfg):
    try:
        DIR.mkdir(parents=True, exist_ok=True)
        tmp = FILE.with_suffix(".tmp")
        tmp.write_text(json.dumps(cfg, indent=2), "utf-8")
        tmp.replace(FILE)
    except OSError:
        logging.exception("Could not save settings")
