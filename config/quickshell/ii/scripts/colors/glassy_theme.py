#!/usr/bin/env python3
# ==================================================================
#  claudes-glassy  -  Themes fuer die Quickshell-Shell (illogical-impulse)
#
#    glassy_theme.py list              alle Themes
#    glassy_theme.py current           aktives Theme
#    glassy_theme.py apply [name]      Theme setzen (ohne Name: das aus der Config)
#    glassy_theme.py sync              nur Hyprland-Werte (Rahmen, Animation, Performance) neu schreiben
#    glassy_theme.py defaults FILE     Glassy-Standardwerte in die Shell-Config uebernehmen
#                                      (nur Werte, die du noch nicht selbst gesetzt hast;
#                                       --force: alle Glassy-Werte setzen, z. B. beim Umstieg von end-4)
#
#  Feste Themes (Tokyo Night, Catppuccin, ...) werden in Material-3-Farbrollen
#  uebersetzt und genau dorthin geschrieben, wo sonst matugen hinschreibt.
#  Dadurch faerben sich Shell, GTK-Apps, fuzzel, hyprlock und Terminal mit.
#  "material" = Material You: Farben automatisch aus dem Wallpaper (wie end-4).
#
#  Nur Python-Standardbibliothek, laeuft ohne venv.
# ==================================================================
import colorsys
import json
import os
import re
import shutil
import subprocess
import sys

HOME = os.path.expanduser("~")
XDG_CONFIG = os.environ.get("XDG_CONFIG_HOME", os.path.join(HOME, ".config"))
XDG_STATE = os.environ.get("XDG_STATE_HOME", os.path.join(HOME, ".local", "state"))
SHELL_CONFIG = os.path.join(XDG_CONFIG, "illogical-impulse", "config.json")
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
MATUGEN_DIR = os.path.join(XDG_CONFIG, "matugen")
GEN_DIR = os.path.join(XDG_STATE, "quickshell", "user", "generated")
HYPR_GEN = os.path.join(XDG_CONFIG, "hypr", "glassy-generated.lua")
KITTY_THEME = os.path.join(XDG_CONFIG, "kitty", "glassy-theme.conf")

# primary/secondary/tertiary = welche Akzentfarbe welche Rolle bekommt
# glass: 1.0 = normale Glas-Deckkraft, kleiner = durchsichtiger
# term:  Deckkraft des Terminals
THEMES = {
    "tokyo": {
        "label": "Tokyo Night", "desc": "Standard - dunkelblau, Blau/Lila",
        "bg": "1a1b26", "bg_dark": "16161e", "hl": "292e42", "fg": "c0caf5", "fg_dark": "a9b1d6",
        "comment": "565f89", "blue": "7aa2f7", "cyan": "7dcfff", "purple": "bb9af7", "pink": "ff79c6",
        "green": "9ece6a", "red": "f7768e", "yellow": "e0af68", "orange": "ff9e64", "teal": "1abc9c",
        "on_accent": "16161e", "glass": 1.0, "term": 0.72,
        "roles": ("blue", "purple", "pink"),
    },
    "catppuccin": {
        "label": "Catppuccin Mocha", "desc": "Weich, Pastell, Lila/Pink",
        "bg": "1e1e2e", "bg_dark": "181825", "hl": "313244", "fg": "cdd6f4", "fg_dark": "a6adc8",
        "comment": "6c7086", "blue": "89b4fa", "cyan": "89dceb", "purple": "cba6f7", "pink": "f5c2e7",
        "green": "a6e3a1", "red": "f38ba8", "yellow": "f9e2af", "orange": "fab387", "teal": "94e2d5",
        "on_accent": "11111b", "glass": 1.0, "term": 0.72,
        "roles": ("purple", "blue", "pink"),
    },
    "glass": {
        "label": "Komplett Glas", "desc": "Alles milchiges Glas, wenig Farbe",
        "bg": "20242e", "bg_dark": "181b22", "hl": "ffffff", "hl_alpha": 0.14, "fg": "ffffff", "fg_dark": "e6e9f0",
        "comment": "aab2c0", "blue": "dfe8ff", "cyan": "c8f1ff", "purple": "e6dcff", "pink": "ffd9ec",
        "green": "c9f2c7", "red": "ff9aa8", "yellow": "ffe9a8", "orange": "ffcfa3", "teal": "bff5ea",
        "on_accent": "151820", "glass": 0.45, "term": 0.45,
        "roles": ("blue", "purple", "pink"),
    },
    "clear": {
        "label": "Nur Durchsicht", "desc": "Fast unsichtbar - nur Unschaerfe und Text",
        "bg": "10121a", "bg_dark": "0c0e14", "hl": "ffffff", "hl_alpha": 0.10, "fg": "ffffff", "fg_dark": "f0f2f8",
        "comment": "c4cad6", "blue": "ffffff", "cyan": "e8f8ff", "purple": "f1eaff", "pink": "ffe6f2",
        "green": "dcffd9", "red": "ffb0bb", "yellow": "fff1c2", "orange": "ffdcbc", "teal": "d8fff6",
        "on_accent": "0c0e14", "glass": 0.18, "term": 0.25,
        "roles": ("blue", "purple", "pink"),
    },
    "nord": {
        "label": "Nord", "desc": "Kuehl, arktisch, Blaugrau",
        "bg": "2e3440", "bg_dark": "272c36", "hl": "3b4252", "fg": "eceff4", "fg_dark": "d8dee9",
        "comment": "7b88a1", "blue": "88c0d0", "cyan": "8fbcbb", "purple": "b48ead", "pink": "d5a6c8",
        "green": "a3be8c", "red": "bf616a", "yellow": "ebcb8b", "orange": "d08770", "teal": "8fbcbb",
        "on_accent": "2e3440", "glass": 0.95, "term": 0.75,
        "roles": ("blue", "teal", "purple"),
    },
    "gruvbox": {
        "label": "Gruvbox", "desc": "Warm, retro, Orange/Gelb",
        "bg": "282828", "bg_dark": "1d2021", "hl": "3c3836", "fg": "ebdbb2", "fg_dark": "d5c4a1",
        "comment": "928374", "blue": "83a598", "cyan": "8ec07c", "purple": "d3869b", "pink": "d3869b",
        "green": "b8bb26", "red": "fb4934", "yellow": "fabd2f", "orange": "fe8019", "teal": "8ec07c",
        "on_accent": "1d2021", "glass": 1.0, "term": 0.78,
        "roles": ("yellow", "orange", "green"),
    },
    "rosepine": {
        "label": "Rose Pine", "desc": "Gedeckt, Rose/Gold",
        "bg": "191724", "bg_dark": "13111e", "hl": "26233a", "fg": "e0def4", "fg_dark": "c4c0dd",
        "comment": "6e6a86", "blue": "c4a7e7", "cyan": "9ccfd8", "purple": "c4a7e7", "pink": "ebbcba",
        "green": "9ccfd8", "red": "eb6f92", "yellow": "f6c177", "orange": "ebbcba", "teal": "31748f",
        "on_accent": "191724", "glass": 1.0, "term": 0.72,
        "roles": ("pink", "purple", "yellow"),
    },
    "dracula": {
        "label": "Dracula", "desc": "Kontrastreich, Lila/Pink",
        "bg": "282a36", "bg_dark": "21222c", "hl": "44475a", "fg": "f8f8f2", "fg_dark": "dcdcd4",
        "comment": "6272a4", "blue": "bd93f9", "cyan": "8be9fd", "purple": "bd93f9", "pink": "ff79c6",
        "green": "50fa7b", "red": "ff5555", "yellow": "f1fa8c", "orange": "ffb86c", "teal": "8be9fd",
        "on_accent": "21222c", "glass": 1.0, "term": 0.75,
        "roles": ("purple", "pink", "cyan"),
    },
    "miku": {
        "label": "Hatsune Miku", "desc": "Blautoene aus dem Wallpaper",
        "bg": "12181b", "bg_dark": "0d1214", "hl": "1f2d2e", "fg": "e2f5f3", "fg_dark": "b3cdcb",
        "comment": "5d7a78", "blue": "5ab4e5", "cyan": "86cecb", "purple": "b28ddb", "pink": "e12885",
        "green": "7fdca8", "red": "f0607a", "yellow": "f2d677", "orange": "f5a26b", "teal": "39c5bb",
        "on_accent": "0d1214", "glass": 1.0, "term": 0.72,
        "roles": ("teal", "cyan", "pink"),
    },
    "alya": {
        "label": "Alya", "desc": "Nachtblau, Silber, Eisblau, Schleifen-Rot",
        "bg": "10131f", "bg_dark": "0b0d16", "hl": "1e2436", "fg": "e8ecf8", "fg_dark": "b8c0d8",
        "comment": "5d6787", "blue": "8fb4ff", "cyan": "d6dcef", "purple": "b4a6f0", "pink": "e0566a",
        "green": "8fd6b0", "red": "e0455a", "yellow": "f0d9a0", "orange": "f2a27a", "teal": "9ec9e8",
        "on_accent": "0b0d16", "glass": 1.0, "term": 0.72,
        "roles": ("blue", "cyan", "pink"),
    },
    "mono": {
        "label": "Schwarz/Weiss", "desc": "Minimal, keine Farben",
        "bg": "141414", "bg_dark": "0e0e0e", "hl": "2a2a2a", "fg": "f2f2f2", "fg_dark": "cfcfcf",
        "comment": "7a7a7a", "blue": "f2f2f2", "cyan": "d6d6d6", "purple": "bdbdbd", "pink": "e0e0e0",
        "green": "d0d0d0", "red": "ff6b6b", "yellow": "e8e8e8", "orange": "dcdcdc", "teal": "cfcfcf",
        "on_accent": "0e0e0e", "glass": 0.9, "term": 0.75,
        "roles": ("blue", "cyan", "purple"),
    },
    "everforest": {
        "label": "Everforest", "desc": "Waldgruen, warm, gedeckt",
        "bg": "2d353b", "bg_dark": "232a2e", "hl": "3d484d", "fg": "d3c6aa", "fg_dark": "c5b9a0",
        "comment": "859289", "blue": "7fbbb3", "cyan": "83c092", "purple": "d699b6", "pink": "d699b6",
        "green": "a7c080", "red": "e67e80", "yellow": "dbbc7f", "orange": "e69875", "teal": "83c092",
        "on_accent": "232a2e", "glass": 1.0, "term": 0.76,
        "roles": ("green", "blue", "teal"),
    },
    "kanagawa": {
        "label": "Kanagawa", "desc": "Tusche und Gold, japanisch ruhig",
        "bg": "181616", "bg_dark": "0d0c0c", "hl": "282727", "fg": "c5c9c5", "fg_dark": "b4b8b3",
        "comment": "625e5a", "blue": "8ba4b0", "cyan": "7fb4ca", "purple": "957fb8", "pink": "d27e99",
        "green": "87a987", "red": "c4746e", "yellow": "c4b28a", "orange": "b6927b", "teal": "7aa89f",
        "on_accent": "0d0c0c", "glass": 1.0, "term": 0.75,
        "roles": ("blue", "purple", "teal"),
    },
    "onedark": {
        "label": "One Dark", "desc": "Der Klassiker aus Atom, Blau/Lila",
        "bg": "282c34", "bg_dark": "21252b", "hl": "3e4451", "fg": "abb2bf", "fg_dark": "9da5b4",
        "comment": "5c6370", "blue": "61afef", "cyan": "56b6c2", "purple": "c678dd", "pink": "e06c9f",
        "green": "98c379", "red": "e06c75", "yellow": "e5c07b", "orange": "d19a66", "teal": "56b6c2",
        "on_accent": "21252b", "glass": 1.0, "term": 0.75,
        "roles": ("blue", "purple", "cyan"),
    },
    "ayu": {
        "label": "Ayu Mirage", "desc": "Mitternachtsblau mit Orange",
        "bg": "1f2430", "bg_dark": "171b24", "hl": "28303d", "fg": "cbccc6", "fg_dark": "b3b7c1",
        "comment": "707a8c", "blue": "73d0ff", "cyan": "95e6cb", "purple": "d4bfff", "pink": "f28779",
        "green": "bae67e", "red": "f28779", "yellow": "ffd580", "orange": "ffa759", "teal": "95e6cb",
        "on_accent": "171b24", "glass": 1.0, "term": 0.74,
        "roles": ("blue", "orange", "purple"),
    },
    "vesper": {
        "label": "Vesper", "desc": "Fast schwarz, ein warmes Orange",
        "bg": "1a1a1a", "bg_dark": "121212", "hl": "262626", "fg": "f0f0f0", "fg_dark": "d0d0d0",
        "comment": "7a7a7a", "blue": "99ffe4", "cyan": "99ffe4", "purple": "ffc799", "pink": "ff9e9e",
        "green": "99ffe4", "red": "ff8080", "yellow": "ffc799", "orange": "ffc799", "teal": "99ffe4",
        "on_accent": "121212", "glass": 1.0, "term": 0.78,
        "roles": ("orange", "teal", "purple"),
    },
    "synthwave": {
        "label": "Synthwave '84", "desc": "Neon, Pink und Cyan, retro-futuristisch",
        "bg": "241b2f", "bg_dark": "1a1425", "hl": "342a44", "fg": "f4eee4", "fg_dark": "d8d0e0",
        "comment": "848bbd", "blue": "36f9f6", "cyan": "36f9f6", "purple": "b893ce", "pink": "ff7edb",
        "green": "72f1b8", "red": "fe4450", "yellow": "fede5d", "orange": "ff8b39", "teal": "36f9f6",
        "on_accent": "1a1425", "glass": 0.9, "term": 0.7,
        "roles": ("pink", "purple", "cyan"),
    },
    "iceberg": {
        "label": "Iceberg", "desc": "Eisblau und Violett, kuehl und still",
        "bg": "161821", "bg_dark": "0f1117", "hl": "1e2132", "fg": "c6c8d1", "fg_dark": "a8adc0",
        "comment": "6b7089", "blue": "84a0c6", "cyan": "89b8c2", "purple": "a093c7", "pink": "b4a6d5",
        "green": "b4be82", "red": "e27878", "yellow": "e9b189", "orange": "e2a478", "teal": "89b8c2",
        "on_accent": "0f1117", "glass": 1.0, "term": 0.75,
        "roles": ("blue", "purple", "cyan"),
    },
    "monokai": {
        "label": "Monokai", "desc": "Klassisch, kraeftig, Magenta/Gruen",
        "bg": "272822", "bg_dark": "1e1f1a", "hl": "3e3d32", "fg": "f8f8f2", "fg_dark": "dcdcd4",
        "comment": "75715e", "blue": "66d9ef", "cyan": "66d9ef", "purple": "ae81ff", "pink": "f92672",
        "green": "a6e22e", "red": "f92672", "yellow": "e6db74", "orange": "fd971f", "teal": "66d9ef",
        "on_accent": "1e1f1a", "glass": 1.0, "term": 0.76,
        "roles": ("orange", "green", "purple"),
    },
}
MATERIAL = "material"
DEFAULT = "tokyo"
ALL_NAMES = list(THEMES) + [MATERIAL]
LABELS = {**{k: v["label"] for k, v in THEMES.items()}, MATERIAL: "Material You (aus dem Wallpaper)"}


# ------------------------------------------------------------------ Farb-Helfer
def rgb(h):
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def hexc(r, g, b):
    return "#{:02x}{:02x}{:02x}".format(*(max(0, min(255, round(x))) for x in (r, g, b)))


def mix(a, b, t):
    """t = 0 -> a, t = 1 -> b"""
    ra, ga, ba = rgb(a)
    rb, gb, bb = rgb(b)
    return hexc(ra + (rb - ra) * t, ga + (gb - ga) * t, ba + (bb - ba) * t)


# ------------------------------------------------------------------ Miku: Blautoene aus dem Wallpaper
def _hls(h, l, s):
    r, g, b = colorsys.hls_to_rgb(h % 1.0, max(0.0, min(1.0, l)), max(0.0, min(1.0, s)))
    return hexc(r * 255, g * 255, b * 255).lstrip("#")


def wallpaper_blue(path):
    """Haeufigsten kraeftigen Blau-/Tuerkiston im Bild finden -> (hue, saturation) oder None.
    Nutzt ImageMagick (magick/convert), kein Python-Modul noetig."""
    tool = shutil.which("magick") or shutil.which("convert")
    if not tool or not path or not os.path.isfile(path):
        return None
    try:
        out = subprocess.run([tool, f"{path}[0]", "-resize", "96x96", "-colors", "24", "-format", "%c", "histogram:info:-"],
                             capture_output=True, text=True, timeout=20).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    best, best_score = None, 0.0
    for line in out.splitlines():
        m = re.match(r"\s*(\d+):\s*\(\s*([\d.]+),\s*([\d.]+),\s*([\d.]+)", line)
        if not m:
            continue
        n, r, g, b = int(m.group(1)), float(m.group(2)), float(m.group(3)), float(m.group(4))
        if max(r, g, b) > 255:  # 16-bit Ausgabe
            r, g, b = r / 257, g / 257, b / 257
        h, l, sat = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
        # nur Tuerkis bis Blau (ca. 165-250 Grad), nicht grau, nicht fast schwarz/weiss
        if not (0.46 <= h <= 0.70) or sat < 0.22 or l < 0.15 or l > 0.92:
            continue
        score = n * sat * (1.0 - abs(l - 0.55))
        if score > best_score:
            best, best_score = (h, sat), score
    return best


# Alya-Theme: ein Alya-Wallpaper, das schon auf dem PC liegt (wird NICHT mitgeliefert, die Bilder
# gehoeren ihren Erstellern). Gesucht in den Bilder-Ordnern; das erste Treffer-Bild gewinnt.
ALYA_NAMES = ("alyanormale.png", "alya.png", "alya.jpg", "alya.webp")


def find_alya_wallpaper():
    home = os.path.expanduser("~")
    pics = []
    try:
        out = subprocess.run(["xdg-user-dir", "PICTURES"], capture_output=True, text=True).stdout.strip()
        if out:
            pics.append(out)
    except OSError:
        pass
    pics += [os.path.join(home, "Bilder"), os.path.join(home, "Pictures")]
    for base in dict.fromkeys(pics):
        if not os.path.isdir(base):
            continue
        for root, _dirs, files in os.walk(base):
            if root[len(base):].count(os.sep) > 3:
                continue
            low = {f.lower(): f for f in files}
            for name in ALYA_NAMES:
                if name in low:
                    return os.path.join(root, low[name])
    return ""


def miku_palette(path):
    """Miku-Theme: komplette Palette nur aus dem Blauton des Wallpapers (kein Grau, kein Pink).
    Faellt auf die feste Miku-Palette zurueck, wenn im Bild kein Blau ist."""
    base = dict(THEMES["miku"])
    found = wallpaper_blue(path)
    if not found:
        return base
    h, sat = found
    sat = max(0.55, min(0.9, sat))
    h2 = max(0.45, h - 0.035)   # etwas tuerkiser
    h3 = min(0.72, h + 0.055)   # etwas tiefer blau
    base.update({
        "desc": "Blautoene aus dem Wallpaper",
        "bg": _hls(h, 0.085, 0.42), "bg_dark": _hls(h, 0.06, 0.45), "hl": _hls(h, 0.17, 0.38),
        "fg": _hls(h, 0.94, 0.55), "fg_dark": _hls(h, 0.80, 0.35), "comment": _hls(h, 0.50, 0.22),
        "blue": _hls(h, 0.68, sat), "cyan": _hls(h2, 0.76, sat), "purple": _hls(h3, 0.74, sat * 0.9),
        "teal": _hls(h2, 0.62, sat), "pink": _hls(h3, 0.80, sat * 0.7),
        "on_accent": _hls(h, 0.07, 0.5),
        "roles": ("blue", "cyan", "purple"),
    })
    return base


# ------------------------------------------------------------------ Config
def load_config():
    try:
        with open(SHELL_CONFIG, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def save_config(cfg):
    os.makedirs(os.path.dirname(SHELL_CONFIG), exist_ok=True)
    tmp = SHELL_CONFIG + ".glassy-tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=4, ensure_ascii=False)
    os.replace(tmp, SHELL_CONFIG)


def deep_set(cfg, path, value):
    node = cfg
    for key in path[:-1]:
        if not isinstance(node.get(key), dict):
            node[key] = {}
        node = node[key]
    node[path[-1]] = value


def deep_get(cfg, path, default=None):
    node = cfg
    for key in path:
        if not isinstance(node, dict) or key not in node:
            return default
        node = node[key]
    return node


def current():
    n = deep_get(load_config(), ["glassy", "theme"], DEFAULT)
    return n if n in ALL_NAMES else DEFAULT


# ------------------------------------------------------------------ Material-3-Rollen aus einer festen Palette
def m3_from_palette(t):
    bg, bgd, fg, fgd, cm = t["bg"], t["bg_dark"], t["fg"], t["fg_dark"], t["comment"]
    hl_alpha = t.get("hl_alpha", 1.0)
    # Bezugsfarbe fuer die Flaechen-Stufen (bei Glas-Themes ist hl weiss)
    hl = t["hl"] if hl_alpha >= 1.0 else mix(bg, t["hl"], min(0.5, hl_alpha * 1.6))
    p, s, te = (t[r] for r in t["roles"])
    on = t["on_accent"]
    red, green = t["red"], t["green"]

    c = {
        "source_color": p,
        "background": bg,
        "on_background": fg,
        "surface": bg,
        "surface_dim": bgd,
        "surface_bright": mix(bg, fg, 0.16),
        "surface_container_lowest": mix(bgd, "000000", 0.25),
        "surface_container_low": mix(bg, hl, 0.30),
        "surface_container": mix(bg, hl, 0.55),
        "surface_container_high": mix(bg, hl, 0.85),
        "surface_container_highest": mix(hl, fg, 0.07),
        "on_surface": fg,
        "surface_variant": mix(bg, hl, 0.85),
        "on_surface_variant": fgd,
        "inverse_surface": fg,
        "inverse_on_surface": bg,
        "outline": cm,
        "outline_variant": mix(bg, cm, 0.45),
        "shadow": "#000000",
        "scrim": "#000000",
        "surface_tint": p,
        "primary": p,
        "on_primary": on,
        "primary_container": mix(bg, p, 0.32),
        "on_primary_container": mix(fg, p, 0.35),
        "inverse_primary": mix(p, bg, 0.45),
        "secondary": s,
        "on_secondary": on,
        "secondary_container": mix(bg, s, 0.26),
        "on_secondary_container": mix(fg, s, 0.30),
        "tertiary": te,
        "on_tertiary": on,
        "tertiary_container": mix(bg, te, 0.26),
        "on_tertiary_container": mix(fg, te, 0.30),
        "error": red,
        "on_error": on,
        "error_container": mix(bg, red, 0.30),
        "on_error_container": mix(fg, red, 0.30),
        "success": green,
        "on_success": on,
        "success_container": mix(bg, green, 0.28),
        "on_success_container": mix(fg, green, 0.30),
    }
    for role, col in (("primary", p), ("secondary", s), ("tertiary", te)):
        c[f"{role}_fixed"] = mix(col, fg, 0.45)
        c[f"{role}_fixed_dim"] = col
        c[f"on_{role}_fixed"] = bgd
        c[f"on_{role}_fixed_variant"] = mix(bg, col, 0.45)
    return {k: (v if v.startswith("#") else "#" + v) for k, v in c.items()}


def term_from_palette(t):
    bright = lambda x: mix(t[x], "ffffff", 0.12)
    return {
        "term0": "#" + t["bg"], "term1": "#" + t["red"], "term2": "#" + t["green"], "term3": "#" + t["yellow"],
        "term4": "#" + t["blue"], "term5": "#" + t["purple"], "term6": "#" + t["cyan"], "term7": "#" + t["fg"],
        "term8": "#" + t["comment"], "term9": bright("red"), "term10": bright("green"), "term11": bright("yellow"),
        "term12": bright("blue"), "term13": bright("purple"), "term14": bright("cyan"), "term15": "#" + t["fg"],
    }


# ------------------------------------------------------------------ Mini-matugen: Templates rendern
TOKEN = re.compile(r"\{\{\s*colors\.([a-z_]+)\.(default|dark|light)\.(hex_stripped|hex|red|green|blue)\s*\}\}")


def render(template, colors, image=""):
    def sub(m):
        name, _variant, fmt = m.groups()
        val = colors.get(name)
        if val is None:
            return m.group(0)
        if fmt == "hex":
            return val
        if fmt == "hex_stripped":
            return val.lstrip("#")
        r, g, b = rgb(val)
        return str({"red": r, "green": g, "blue": b}[fmt])
    out = TOKEN.sub(sub, template)
    return out.replace("{{image}}", image)


def matugen_targets():
    """(input, output)-Paare aus ~/.config/matugen/config.toml lesen (ohne toml-Modul)."""
    cfg = os.path.join(MATUGEN_DIR, "config.toml")
    pairs = []
    try:
        text = open(cfg, encoding="utf-8").read()
    except OSError:
        return pairs
    for block in re.split(r"^\[templates\.", text, flags=re.M)[1:]:
        name = block.split("]", 1)[0]
        inp = re.search(r"input_path\s*=\s*'([^']+)'", block)
        out = re.search(r"output_path\s*=\s*'([^']+)'", block)
        if inp and out:
            pairs.append((name, os.path.expanduser(inp.group(1)), os.path.expanduser(out.group(1))))
    return pairs


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".glassy-tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, path)


# ------------------------------------------------------------------ Hyprland + Kitty
def ui_lang(cfg):
    """'de' or 'en' for the Hyprland side (cheatsheet texts), following end-4's language setting."""
    lang = deep_get(cfg, ["language", "ui"], "auto") or "auto"
    if lang == "auto":
        lang = os.environ.get("LC_ALL") or os.environ.get("LC_MESSAGES") or os.environ.get("LANG") or "en"
    return "de" if lang.lower().startswith("de") else "en"


PLATFORMS = ("linux", "windows", "mac")


def hypr_values(cfg, border):
    """glassy-generated.lua: Rahmenfarben + Schalter aus den Einstellungen."""
    g = deep_get(cfg, ["glassy"], {}) or {}
    platform = g.get("platform", "linux")
    if platform not in PLATFORMS:
        platform = "linux"
    a, b, c, inactive = border
    lua = (
        "-- claudes-glassy: automatisch erzeugt von glassy_theme.py - nicht von Hand aendern.\n"
        "-- Einstellungen: SUPER+I -> Glassy\n"
        "return {\n"
        f'    border_a = "rgba({a.lstrip("#")}ee)",\n'
        f'    border_b = "rgba({b.lstrip("#")}ee)",\n'
        f'    border_c = "rgba({c.lstrip("#")}ee)",\n'
        f'    border_inactive = "rgba({inactive.lstrip("#")}88)",\n'
        f"    border_anim = {'true' if g.get('borderAnimation', False) else 'false'},\n"
        f"    performance = {'true' if g.get('performanceMode', False) else 'false'},\n"
        f'    platform = "{platform}",\n'
        f'    lang = "{ui_lang(cfg)}",\n'
        "}\n"
    )
    write(HYPR_GEN, lua)


def read_generated_colors():
    try:
        with open(os.path.join(GEN_DIR, "colors.json"), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def border_from_m3(c):
    return (c.get("primary", "#7aa2f7"), c.get("secondary", "#bb9af7"), c.get("tertiary", "#ff79c6"),
            c.get("surface_container_high", "#292e42"))


def kitty_theme(colors_m3, term, opacity):
    lines = [
        "# claudes-glassy: automatisch erzeugt von glassy_theme.py",
        f"background_opacity {opacity}",
        f"foreground {term['term7']}",
        f"background {term['term0']}",
        f"cursor {colors_m3['primary']}",
        f"cursor_text_color {term['term0']}",
        f"selection_foreground {colors_m3['on_secondary_container']}",
        f"selection_background {colors_m3['secondary_container']}",
        f"url_color {colors_m3['tertiary']}",
        f"active_tab_foreground {colors_m3['on_primary']}",
        f"active_tab_background {colors_m3['primary']}",
        f"inactive_tab_foreground {colors_m3['on_surface']}",
        f"inactive_tab_background {colors_m3['surface_container']}",
        f"tab_bar_background {colors_m3['surface_dim']}",
    ]
    lines += [f"color{i} {term[f'term{i}']}" for i in range(16)]
    write(KITTY_THEME, "\n".join(lines) + "\n")


def kitty_material(opacity):
    gen = os.path.join(GEN_DIR, "terminal", "kitty-theme.conf")
    write(KITTY_THEME, "# claudes-glassy: Material You (Farben vom Wallpaper)\n"
          f"include {gen}\nbackground_opacity {opacity}\n")


def reload_apps(reload_hypr=True):
    subprocess.run(["bash", "-c", "pkill -SIGUSR1 -x kitty"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if reload_hypr and os.environ.get("HYPRLAND_INSTANCE_SIGNATURE"):
        subprocess.run(["hyprctl", "reload"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def glass_levels(glass):
    """Shell-Transparenz aus dem Glas-Wert des Themes."""
    bg_t = max(0.18, min(0.66, 0.30 + (1.0 - glass) * 0.62))  # max 0.66: Blur braucht Deckkraft > 0.3 (ignore_alpha)
    content_t = max(0.40, min(0.85, 0.50 + (1.0 - glass) * 0.40))
    return round(bg_t, 3), round(content_t, 3)


# ------------------------------------------------------------------ Qt/KDE-Apps (Dolphin, Kate, Ark ...)
KDEGLOBALS = os.path.join(XDG_CONFIG, "kdeglobals")
DARKLYRC = os.path.join(XDG_CONFIG, "darklyrc")
SCHEME_DIR = os.path.join(HOME, ".local", "share", "color-schemes")


def _kde_rgb(c):
    r, g, b = rgb(c)
    return f"{r},{g},{b}"


def _ini_set(path, group, values):
    """Einfache INI-Aenderung ohne die restliche Datei anzufassen (Gross-/Kleinschreibung bleibt)."""
    try:
        lines = open(path, encoding="utf-8").read().splitlines()
    except OSError:
        lines = []
    header = f"[{group}]"
    try:
        start = lines.index(header)
        end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("[")), len(lines))
    except ValueError:
        if lines and lines[-1].strip():
            lines.append("")
        lines.append(header)
        start, end = len(lines) - 1, len(lines)
    done = set()
    for i in range(start + 1, end):
        key = lines[i].split("=", 1)[0]
        if key in values:
            lines[i] = f"{key}={values[key]}"
            done.add(key)
    extra = [f"{k}={v}" for k, v in values.items() if k not in done]
    lines[end:end] = extra
    write(path, "\n".join(lines) + "\n")


def kde_scheme_text(c, name):
    """KDE-Farbschema aus den Material-3-Rollen."""
    view = {
        "BackgroundNormal": c["surface_container_low"], "BackgroundAlternate": c["surface_container"],
        "ForegroundNormal": c["on_surface"], "ForegroundInactive": c["on_surface_variant"],
        "ForegroundActive": c["primary"], "ForegroundLink": c["primary"], "ForegroundVisited": c["tertiary"],
        "ForegroundNegative": c["error"], "ForegroundNeutral": c["tertiary"], "ForegroundPositive": c["success"],
        "DecorationFocus": c["primary"], "DecorationHover": c["secondary"],
    }
    groups = {
        "View": view,
        "Window": {**view, "BackgroundNormal": c["surface"], "BackgroundAlternate": c["surface_container_low"]},
        "Header": {**view, "BackgroundNormal": c["surface"], "BackgroundAlternate": c["surface_container_low"]},
        "Button": {**view, "BackgroundNormal": c["surface_container_high"], "BackgroundAlternate": c["surface_container_highest"]},
        "Tooltip": {**view, "BackgroundNormal": c["surface_container_highest"]},
        "Complementary": {**view, "BackgroundNormal": c["surface_dim"]},
        "Selection": {**view, "BackgroundNormal": c["primary"], "BackgroundAlternate": c["primary_container"],
                      "ForegroundNormal": c["on_primary"], "ForegroundInactive": c["on_primary_container"],
                      "ForegroundActive": c["on_primary"]},
    }
    out = [f"[General]", f"ColorScheme={name}", f"Name={name}", "shadeSortColumn=true", ""]
    for g, vals in groups.items():
        out.append(f"[Colors:{g}]")
        out += [f"{k}={_kde_rgb(v)}" for k, v in vals.items()]
        out.append("")
    out += ["[WM]", f"activeBackground={_kde_rgb(c['surface'])}", f"activeForeground={_kde_rgb(c['on_surface'])}",
            f"inactiveBackground={_kde_rgb(c['surface_dim'])}", f"inactiveForeground={_kde_rgb(c['on_surface_variant'])}", ""]
    return "\n".join(out)


def qt_apps(cfg, colors, glass):
    """Dolphin & Co.: Darkly-Stil mit durchsichtigem Hintergrund (Blur macht Hyprland) + Theme-Farben.
    Abschaltbar: glassy.qtApps = false."""
    if not deep_get(cfg, ["glassy", "qtApps"], True):
        return
    # 1) Farbschema - zwei Namen im Wechsel, sonst wendet plasma-apply-colorscheme "gleiches Schema" nicht neu an
    cur = ""
    try:
        m = re.search(r"^ColorScheme=(.*)$", open(KDEGLOBALS, encoding="utf-8").read(), re.M)
        cur = m.group(1).strip() if m else ""
    except OSError:
        pass
    name = "GlassyB" if cur == "GlassyA" else "GlassyA"
    text = kde_scheme_text(colors, name)
    write(os.path.join(SCHEME_DIR, f"{name}.colors"), text)
    if shutil.which("plasma-apply-colorscheme"):
        subprocess.run(["plasma-apply-colorscheme", name], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        group = None
        for line in text.splitlines():
            if line.startswith("["):
                group = line[1:-1]
            elif "=" in line and group and not (group == "General" and line.startswith("Name=")):
                k, v = line.split("=", 1)
                _ini_set(KDEGLOBALS, group, {k: v})
    # 2) Stil: Darkly (falls installiert) + Deckkraft der Flaechen
    has_darkly = any(os.path.exists(p) for p in (
        "/usr/lib/qt6/plugins/styles/darkly6.so", "/usr/lib/qt6/plugins/styles/darkly.so"))
    if has_darkly:
        _ini_set(KDEGLOBALS, "KDE", {"widgetStyle": "Darkly"})
        # glass 1.0 -> leicht durchsichtig, kleiner -> mehr Durchsicht
        view = max(25, min(80, round(62 - (1.0 - glass) * 50)))
        _ini_set(DARKLYRC, "Style", {
            "DolphinViewOpacity": view,
            "DolphinSidebarOpacity": max(20, view - 15),
            "ToolBarOpacity": view,
            "TabBarOpacity": view,
            "MenuBarOpacity": view,
            "MenuOpacity": max(60, view + 20),
        })


# ------------------------------------------------------------------ Befehle
def apply(name, reload_hypr=True):
    if name not in ALL_NAMES:
        print(f"Unbekanntes Theme: {name}\nVerfuegbar: {', '.join(ALL_NAMES)}", file=sys.stderr)
        return 1
    cfg = load_config()
    previous = deep_get(cfg, ["glassy", "theme"], DEFAULT)
    deep_set(cfg, ["glassy", "theme"], name)
    deep_set(cfg, ["appearance", "transparency", "enable"], True)
    deep_set(cfg, ["appearance", "transparency", "automatic"], False)

    if name == MATERIAL:
        deep_set(cfg, ["appearance", "wallpaperTheming", "enableAppsAndShell"], True)
        deep_set(cfg, ["appearance", "wallpaperTheming", "enableTerminal"], True)
        deep_set(cfg, ["glassy", "mikuWallpaperOnStart"], False)
        deep_set(cfg, ["glassy", "alyaWallpaperOnStart"], False)
        bg_t, content_t = glass_levels(0.9)
        deep_set(cfg, ["appearance", "transparency", "backgroundTransparency"], bg_t)
        deep_set(cfg, ["appearance", "transparency", "contentTransparency"], content_t)
        save_config(cfg)
        switchwall = os.path.join(SCRIPT_DIR, "switchwall.sh")
        res = subprocess.run(["bash", switchwall, "--noswitch"], capture_output=True, text=True)
        scss = os.path.join(GEN_DIR, "material_colors.scss")
        try:
            ok = "$term0: #" in open(scss, encoding="utf-8").read()
        except OSError:
            ok = False
        if not ok:
            # Farb-Erzeugung (Python-venv) kaputt -> zurueck zum vorherigen Theme statt kaputter Farben
            fallback = previous if previous in THEMES else DEFAULT
            msg = ("Material You fehlgeschlagen: die Python-Umgebung fuer die Farb-Erzeugung fehlt oder ist kaputt "
                   f"({os.path.join(XDG_STATE, 'quickshell', '.venv')}). Reparieren: bash ~/.local/share/claudes-glassy/install.sh --install "
                   f"-> zurueck zu {LABELS[fallback]}")
            print(msg, file=sys.stderr)
            tail = (res.stderr or res.stdout or "").strip().splitlines()[-5:]
            if tail:
                print("  " + "\n  ".join(tail), file=sys.stderr)
            try:
                subprocess.run(["notify-send", "-a", "claudes-glassy", "Material You fehlgeschlagen", msg],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except OSError:
                pass
            apply(fallback, reload_hypr)
            return 2
        c = read_generated_colors()
        hypr_values(cfg, border_from_m3(c))
        kitty_material(0.75)
        reload_apps(reload_hypr)
        print(f"Theme: {LABELS[name]}")
        return 0

    t = THEMES[name]
    miku_fetch = False
    if name == "miku":
        cur_wall = deep_get(cfg, ["background", "wallpaperPath"], "") or ""
        # Farben: nur die Blautoene des aktuellen Wallpapers
        t = miku_palette(cur_wall)
        # beim ersten Umschalten auf Miku: "neues Miku-Wallpaper bei jedem Start" an + gleich eins holen
        if previous != "miku":
            deep_set(cfg, ["glassy", "mikuWallpaperOnStart"], True)
            miku_fetch = "/miku-" not in cur_wall
    if name != "miku":
        # Miku-Wallpaper beim Start gehoert nur zum Miku-Theme
        deep_set(cfg, ["glassy", "mikuWallpaperOnStart"], False)
    if name != "alya":
        # Alya-Wallpaper beim Start gehoert nur zum Alya-Theme
        deep_set(cfg, ["glassy", "alyaWallpaperOnStart"], False)
    alya_fetch = False
    if name == "alya":
        if previous != "alya":
            deep_set(cfg, ["glassy", "alyaWallpaperOnStart"], True)
        cur_wall = deep_get(cfg, ["background", "wallpaperPath"], "") or ""
        alya_wall = find_alya_wallpaper()
        if alya_wall and "alya" not in os.path.basename(cur_wall).lower():
            deep_set(cfg, ["background", "wallpaperPath"], alya_wall)
        # kein lokales Alya-Bild vorhanden -> echte Alya-Wallpapers von wallhaven holen
        alya_fetch = not alya_wall and "alya" not in os.path.basename(cur_wall).lower()
    colors = m3_from_palette(t)
    term = term_from_palette(t)

    # Statisches Theme: matugen soll beim Wallpaper-Wechsel NICHT drueberschreiben
    deep_set(cfg, ["appearance", "wallpaperTheming", "enableAppsAndShell"], False)
    bg_t, content_t = glass_levels(t["glass"])
    deep_set(cfg, ["appearance", "transparency", "backgroundTransparency"], bg_t)
    deep_set(cfg, ["appearance", "transparency", "contentTransparency"], content_t)
    save_config(cfg)

    wallpaper = deep_get(cfg, ["background", "wallpaperPath"], "") or ""
    for tname, inp, out in matugen_targets():
        if tname in ("kde_colors",):
            continue
        try:
            template = open(inp, encoding="utf-8").read()
        except OSError:
            continue
        write(out, render(template, colors, wallpaper))

    # Fuer applycolor.sh (Terminal-Farben in allen offenen Terminals)
    scss = ["$darkmode: True;", "$transparent: False;"]
    camel = lambda k: re.sub(r"_([a-z])", lambda m: m.group(1).upper(), k)
    scss += [f"${camel(k)}: {v};" for k, v in colors.items()]
    scss += [f"${k}: {v};" for k, v in term.items()]
    write(os.path.join(GEN_DIR, "material_colors.scss"), "\n".join(scss) + "\n")
    applycolor = os.path.join(SCRIPT_DIR, "applycolor.sh")
    if os.path.exists(applycolor):
        subprocess.Popen(["bash", applycolor], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    subprocess.run(["gsettings", "set", "org.gnome.desktop.interface", "color-scheme", "prefer-dark"],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    hypr_values(cfg, (colors["primary"], colors["secondary"], colors["tertiary"], colors["surface_container_high"]))
    kitty_theme(colors, term, t["term"])
    qt_apps(cfg, colors, t["glass"])
    reload_apps(reload_hypr)
    if miku_fetch:
        miku = os.path.join(SCRIPT_DIR, "random", "random_miku_wall.sh")
        if os.path.exists(miku):
            subprocess.Popen(["bash", miku], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                             start_new_session=True)
    if alya_fetch:
        alya = os.path.join(SCRIPT_DIR, "random", "random_alya_wall.sh")
        if os.path.exists(alya):
            subprocess.Popen(["bash", alya], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                             start_new_session=True)
    print(f"Theme: {t['label']}")
    return 0


# ==== Look-Extras (Windows): Terminal wie cmd, Symbole/Mauszeiger/Schrift wie Windows ==========
KITTY_LOOK = os.path.join(XDG_CONFIG, "kitty", "glassy-look.conf")
KITTY_CONF = os.path.join(XDG_CONFIG, "kitty", "kitty.conf")
FISH_LOOK = os.path.join(XDG_CONFIG, "fish", "conf.d", "glassy-look.fish")
LOOK_STATE = os.path.join(HOME, ".local", "state", "glassy", "look-backup.json")

KITTY_WINDOWS = """# claudes-glassy: automatisch erzeugt (Look: Windows) - Terminal wie die Eingabeaufforderung
font_family      Cascadia Mono
font_size        12.0
background_opacity 1.0
window_padding_width 6
cursor_shape underline
cursor_blink_interval 0.5
cursor_trail 0
foreground #CCCCCC
background #0C0C0C
cursor #FFFFFF
selection_foreground #0C0C0C
selection_background #FFFFFF
color0  #0C0C0C
color1  #C50F1F
color2  #13A10E
color3  #C19C00
color4  #0037DA
color5  #881798
color6  #3A96DD
color7  #CCCCCC
color8  #767676
color9  #E74856
color10 #16C60C
color11 #F9F1A5
color12 #3B78FF
color13 #B4009E
color14 #61D6D6
color15 #F2F2F2
tab_bar_edge top
tab_bar_style separator
tab_separator ""
active_tab_background #0C0C0C
active_tab_foreground #FFFFFF
inactive_tab_background #1F1F1F
inactive_tab_foreground #A0A0A0
env GLASSY_LOOK=windows
"""

FISH_LOOK_FILE = r"""# claudes-glassy: automatisch erzeugt - im Windows-Look sieht das Terminal aus wie cmd.exe
# (nur in kitty-Fenstern, die im Windows-Look geoeffnet wurden: GLASSY_LOOK=windows)
status is-interactive; or exit
test "$GLASSY_LOOK" = windows; or exit
set -g fish_greeting

if string match -q 'de*' -- "$LANG"
    set -g __glassy_cmd_title Eingabeaufforderung
    set -g __glassy_cmd_rights 'Alle Rechte vorbehalten.'
else
    set -g __glassy_cmd_title 'Command Prompt'
    set -g __glassy_cmd_rights 'All rights reserved.'
end
printf 'Microsoft Windows [Version 10.0.26100.4652]\n(c) Microsoft Corporation. %s\n\n' $__glassy_cmd_rights

function __glassy_cmd_path
    set -l p (string replace -r "^$HOME" "C:\\\\Users\\\\$USER" -- $PWD)
    if not string match -q 'C:*' -- $p
        set p "C:$p"
    end
    string replace -a / '\\' -- $p
end

# Erst beim ersten Prompt umschalten (config.fish laedt danach noch starship + Farben)
function __glassy_cmd_init --on-event fish_prompt
    functions -e __glassy_cmd_init
    # Farben der Eingabeaufforderung (end-4 setzt sonst seine eigenen per Escape-Code)
    printf '\e]10;#CCCCCC\a\e]11;#0C0C0C\a\e]12;#FFFFFF\a'
    set -l pal 0C0C0C C50F1F 13A10E C19C00 0037DA 881798 3A96DD CCCCCC 767676 E74856 16C60C F9F1A5 3B78FF B4009E 61D6D6 F2F2F2
    for i in (seq 0 15)
        printf '\e]4;%d;#%s\a' $i $pal[(math $i + 1)]
    end
    function fish_prompt
        printf '%s>' (__glassy_cmd_path)
    end
    function fish_right_prompt; end
    function fish_mode_prompt; end
    function fish_title
        echo $__glassy_cmd_title
    end
    set -g fish_color_command normal
    set -g fish_color_param normal
    set -g fish_color_autosuggestion 767676
    alias cls 'printf "\033[2J\033[3J\033[1;1H"'
    alias dir 'ls -la'
end
"""

FONTS_DIR = os.path.join(HOME, ".local", "share", "fonts", "glassy-windows")


def _gs(key, value=None):
    schema, k = key.rsplit(".", 1)
    if value is None:
        r = subprocess.run(["gsettings", "get", schema, k], capture_output=True, text=True)
        return r.stdout.strip().strip("'") if r.returncode == 0 else None
    subprocess.run(["gsettings", "set", schema, k, value], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def _icon_theme_exists(name):
    for base in (os.path.join(HOME, ".local", "share", "icons"), os.path.join(HOME, ".icons"), "/usr/share/icons"):
        if os.path.isdir(os.path.join(base, name)):
            return True
    return False


def _font_installed(family):
    r = subprocess.run(["fc-list", ":", "family"], capture_output=True, text=True)
    return family.lower() in r.stdout.lower()


def _ensure_windows_fonts():
    """Cascadia Mono (Terminal) + Selawik (frei, wie Segoe UI) von Microsofts GitHub holen, im Hintergrund."""
    if _font_installed("Cascadia Mono") and _font_installed("Selawik"):
        return
    script = (
        f'set -e; d="{FONTS_DIR}"; t=$(mktemp -d); mkdir -p "$d"; cd "$t"; '
        'curl -fsSL -o c.zip https://github.com/microsoft/cascadia-code/releases/download/v2407.24/CascadiaCode-2407.24.zip; '
        'unzip -qo c.zip "ttf/*" -d c; cp c/ttf/CascadiaMono*.ttf c/ttf/CascadiaCode.ttf "$d"/ 2>/dev/null || cp c/ttf/*.ttf "$d"/; '
        'curl -fsSL -o s.zip https://github.com/microsoft/Selawik/releases/download/1.01/Selawik_Release.zip; '
        'unzip -qo s.zip -d s; find s -iname "*.ttf" -exec cp {} "$d"/ \\;; '
        'fc-cache -f "$d"; rm -rf "$t"; pkill -SIGUSR1 -x kitty || true'
    )
    subprocess.Popen(["bash", "-c", script], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                     start_new_session=True)


def _set_cursor(theme, size):
    _gs("org.gnome.desktop.interface.cursor-theme", theme)
    _gs("org.gnome.desktop.interface.cursor-size", str(size))
    if os.environ.get("HYPRLAND_INSTANCE_SIGNATURE"):
        subprocess.run(["hyprctl", "setcursor", theme, str(size)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def _kde_icons(theme):
    subprocess.run(["kwriteconfig6", "--file", "kdeglobals", "--group", "Icons", "--key", "Theme", theme],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def look_extras(cfg):
    platform = (deep_get(cfg, ["glassy"], {}) or {}).get("platform", "linux")
    os.makedirs(os.path.dirname(KITTY_LOOK), exist_ok=True)
    os.makedirs(os.path.dirname(FISH_LOOK), exist_ok=True)

    # kitty: eigene Datei, wird NACH glassy-theme.conf eingebunden
    write(KITTY_LOOK, KITTY_WINDOWS if platform == "windows" else "# claudes-glassy: Look-Extras (nur im Windows-Look gefuellt)\n")
    try:
        with open(KITTY_CONF, encoding="utf-8") as f:
            kc = f.read()
        if "include glassy-look.conf" not in kc:
            with open(KITTY_CONF, "a", encoding="utf-8") as f:
                f.write("\n# claudes-glassy: Look (Windows = Eingabeaufforderung), muss nach glassy-theme.conf stehen\ninclude glassy-look.conf\n")
    except OSError:
        pass
    write(FISH_LOOK, FISH_LOOK_FILE)
    subprocess.run(["bash", "-c", "pkill -SIGUSR1 -x kitty"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # Symbole / Mauszeiger / Schrift: beim Wechsel zu Windows sichern, beim Verlassen zurueck
    if platform == "windows" and not os.path.exists(LOOK_STATE):
        backup = {
            "icon": _gs("org.gnome.desktop.interface.icon-theme"),
            "cursor": _gs("org.gnome.desktop.interface.cursor-theme"),
            "cursor_size": _gs("org.gnome.desktop.interface.cursor-size"),
            "font": _gs("org.gnome.desktop.interface.font-name"),
        }
        os.makedirs(os.path.dirname(LOOK_STATE), exist_ok=True)
        with open(LOOK_STATE, "w", encoding="utf-8") as f:
            json.dump(backup, f)
        for icons in ("Win11-dark", "Win11", "We10X-black-dark", "Fluent-dark"):
            if _icon_theme_exists(icons):
                _gs("org.gnome.desktop.interface.icon-theme", icons)
                _kde_icons(icons)
                break
        for cur in ("Win10OS-cursors", "Win11-cursors"):
            if _icon_theme_exists(cur):
                _set_cursor(cur, 24)
                break
        _ensure_windows_fonts()
        if _font_installed("Segoe UI Variable"):
            _gs("org.gnome.desktop.interface.font-name", "Segoe UI Variable Text 10")
        elif _font_installed("Selawik"):
            _gs("org.gnome.desktop.interface.font-name", "Selawik 10")
    elif platform == "windows":
        _ensure_windows_fonts()
        if _font_installed("Selawik") and not _font_installed("Segoe UI Variable") \
                and "selawik" not in (_gs("org.gnome.desktop.interface.font-name") or "").lower():
            _gs("org.gnome.desktop.interface.font-name", "Selawik 10")
    elif os.path.exists(LOOK_STATE):
        try:
            with open(LOOK_STATE, encoding="utf-8") as f:
                b = json.load(f)
        except (OSError, ValueError):
            b = {}
        if b.get("icon"):
            _gs("org.gnome.desktop.interface.icon-theme", b["icon"])
            _kde_icons(b["icon"])
        if b.get("cursor"):
            _set_cursor(b["cursor"], b.get("cursor_size") or 24)
        if b.get("font"):
            _gs("org.gnome.desktop.interface.font-name", b["font"])
        os.remove(LOOK_STATE)


def sync(reload_hypr=True):
    cfg = load_config()
    name = current()
    if name == MATERIAL:
        border = border_from_m3(read_generated_colors())
    else:
        t = miku_palette(deep_get(cfg, ["background", "wallpaperPath"], "") or "") if name == "miku" else THEMES[name]
        c = m3_from_palette(t)
        border = (c["primary"], c["secondary"], c["tertiary"], c["surface_container_high"])
    hypr_values(cfg, border)
    try:
        look_extras(cfg)
    except Exception as e:  # Look-Extras duerfen den Rest nie aufhalten
        print(f"Look-Extras: {e}", file=sys.stderr)
    if reload_hypr and os.environ.get("HYPRLAND_INSTANCE_SIGNATURE"):
        subprocess.run(["hyprctl", "reload"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return 0


def merge_defaults(path, force=False):
    try:
        with open(path, encoding="utf-8") as f:
            defaults = json.loads(f.read().replace("@HOME@", HOME))
    except (OSError, ValueError) as e:
        print(f"Standardwerte nicht lesbar: {e}", file=sys.stderr)
        return 1
    cfg = load_config()
    added = 0

    def walk(src, dst):
        nonlocal added
        for k, v in src.items():
            if isinstance(v, dict):
                if not isinstance(dst.get(k), dict):
                    dst[k] = {}
                walk(v, dst[k])
            elif force or k not in dst:
                if dst.get(k) != v:
                    added += 1
                dst[k] = v
    walk(defaults, cfg)
    save_config(cfg)
    print(f"{added} Standardwert(e) uebernommen")
    return 0


def main(argv):
    if not argv or argv[0] in ("-h", "--help", "help"):
        head = open(__file__, encoding="utf-8").read().split("# ====")[1]
        print("\n".join(l[2:] for l in head.splitlines()[1:]))
        return 0
    cmd, rest = argv[0], argv[1:]
    no_reload = "--no-reload" in rest
    rest = [a for a in rest if not a.startswith("--")]
    if cmd == "list":
        cur = current()
        for n in ALL_NAMES:
            mark = "*" if n == cur else " "
            desc = THEMES[n]["desc"] if n in THEMES else "Farben automatisch aus dem Wallpaper"
            print(f" {mark} {n:<11} {LABELS[n]:<34} {desc}")
        return 0
    if cmd == "current":
        print(current())
        return 0
    if cmd == "apply":
        return apply(rest[0] if rest else current(), reload_hypr=not no_reload)
    if cmd == "defaults":
        if not rest:
            print("Benutzung: glassy_theme.py defaults DATEI", file=sys.stderr)
            return 1
        return merge_defaults(os.path.expanduser(rest[0]), force="--force" in argv)
    if cmd == "sync":
        return sync(reload_hypr=not no_reload)
    print(f"Unbekannter Befehl: {cmd}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
