"""Environment resolution: per-user home, FFmpeg binaries, fonts, settings."""
from __future__ import annotations

import json
import os
import shutil
from pathlib import Path

EXIT_OK, EXIT_FAIL, EXIT_ARGS, EXIT_ENV, EXIT_NOT_APPROVED = 0, 1, 2, 3, 4


class NotApproved(RuntimeError):
    """A final render was requested for an edit plan the user has not approved (exit 4)."""


class EnvError(RuntimeError):
    """Environment is not ready (exit code 3)."""


def skill_dir() -> Path:
    env = os.environ.get("VVE_SKILL_DIR")
    if env:
        return Path(env)
    return Path(__file__).resolve().parents[2]


def home() -> Path:
    return Path(os.environ.get("VVE_HOME") or Path.home() / ".local/share/viral-video-editor")


def settings() -> dict:
    p = skill_dir() / "config" / "settings.json"
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def _bin(name: str, override: str) -> str:
    v = os.environ.get(override)
    if v:
        if not (Path(v).is_file() and os.access(v, os.X_OK)):
            raise EnvError(f"{override} points to a non-executable file: {v}")
        return v
    local = home() / "bin" / name
    if local.is_file() and os.access(local, os.X_OK):
        return str(local)
    found = shutil.which(name)
    if not found:
        raise EnvError(f"{name} not found. Run install.sh (per-user static FFmpeg) or install FFmpeg.")
    return found


def ffmpeg() -> str:
    return _bin("ffmpeg", "VVE_FFMPEG")


def ffprobe() -> str:
    return _bin("ffprobe", "VVE_FFPROBE")


def fonts_dir() -> Path:
    return home() / "fonts"


def subprocess_env() -> dict:
    """Environment for FFmpeg so that libass/fontconfig also sees the bundled fonts."""
    env = os.environ.copy()
    fc = home() / "fonts.conf"
    if fc.is_file():
        env["FONTCONFIG_FILE"] = str(fc)
    return env


# family -> weight -> file name (all SIL OFL 1.1; see docs/LICENSES.md)
FONT_FILES = {
    "Anton": {"regular": "Anton-Regular.ttf"},
    "Poppins": {"semibold": "Poppins-SemiBold.ttf", "bold": "Poppins-Bold.ttf", "extrabold": "Poppins-ExtraBold.ttf"},
    "Inter": {"regular": "Inter-Regular.ttf", "medium": "Inter-Medium.ttf", "semibold": "Inter-SemiBold.ttf", "bold": "Inter-Bold.ttf"},
    "Noto Sans Devanagari": {"regular": "NotoSansDevanagari-VF.ttf", "semibold": "NotoSansDevanagari-VF.ttf", "bold": "NotoSansDevanagari-VF.ttf"},
    "Source Serif 4": {"regular": "SourceSerif4-VF.ttf", "semibold": "SourceSerif4-VF.ttf", "bold": "SourceSerif4-VF.ttf"},
    "Source Serif 4 Italic": {"italic": "SourceSerif4-Italic-VF.ttf"},
    "Courier Prime": {"regular": "CourierPrime-Regular.ttf", "bold": "CourierPrime-Bold.ttf"},
    "VT323": {"regular": "VT323-Regular.ttf"},
    "Caveat": {"regular": "Caveat-VF.ttf", "bold": "Caveat-VF.ttf"},
    "JetBrains Mono": {"regular": "JetBrainsMono-VF.ttf", "medium": "JetBrainsMono-VF.ttf", "bold": "JetBrainsMono-VF.ttf"},
    # Creator Edit Kit fonts (shipped in the skill's fonts/ dir, SIL OFL 1.1 — see kit/README.md)
    "Inter Display": {"black": "InterDisplay-Black.ttf", "extrabold": "InterDisplay-ExtraBold.ttf",
                      "bold": "InterDisplay-Bold.ttf", "medium": "InterDisplay-Medium.ttf"},
    "Instrument Serif": {"regular": "InstrumentSerif-Italic.ttf", "italic": "InstrumentSerif-Italic.ttf"},
}
# Variable fonts: Pillow needs the named instance that matches the requested weight.
VF_INSTANCES = {
    "NotoSansDevanagari-VF.ttf": {"regular": "Regular", "semibold": "SemiBold", "bold": "Bold"},
    "SourceSerif4-VF.ttf": {"regular": "Regular", "semibold": "SemiBold", "bold": "Bold"},
    "SourceSerif4-Italic-VF.ttf": {"italic": "Italic"},
    "Caveat-VF.ttf": {"regular": "Regular", "bold": "Bold"},
    "JetBrainsMono-VF.ttf": {"regular": "Regular", "medium": "Medium", "bold": "Bold"},
}


def font_path(family: str, weight: str = "regular") -> Path:
    fam = FONT_FILES.get(family)
    if not fam:
        raise EnvError(f"unknown font family '{family}'")
    p = fonts_dir() / fam[weight]
    if not p.is_file():
        raise EnvError(f"font file missing: {p}. Run install.sh.")
    return p


def parse_hex(color: str) -> tuple[int, int, int]:
    c = color.lstrip("#")
    if len(c) != 6:
        raise ValueError(f"bad colour '{color}' (expected #RRGGBB)")
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
