"""Build the widget tag from settings. Every value is validated, then escaped; a missing or
malformed key gives an empty string, so a bad setting never puts arbitrary markup on a page."""

import re

from django.conf import settings
from django.utils.html import escape

APP_URL = "https://deskcrew.io"
KEY_RE = re.compile(r"^pub_[A-Za-z0-9]+$")
BOARD_RE = re.compile(r"^[a-z0-9-]+$")
COLOR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
GREETING_MAX = 120


def config():
    cfg = getattr(settings, "DESKCREW", None) or {}
    return {str(k).upper(): v for k, v in cfg.items()}


def widget_ready(cfg=None):
    cfg = config() if cfg is None else cfg
    if cfg.get("ENABLED", True) is False:
        return False
    return bool(KEY_RE.match(str(cfg.get("WIDGET_KEY") or "")))


def build_tag(cfg=None):
    cfg = config() if cfg is None else cfg
    if not widget_ready(cfg):
        return ""
    app_url = str(cfg.get("APP_URL") or APP_URL).rstrip("/")
    attrs = [("src", f"{app_url}/desk.js"), ("data-key", str(cfg["WIDGET_KEY"]).strip())]
    board = str(cfg.get("BOARD") or "").strip()
    if board and BOARD_RE.match(board):
        attrs.append(("data-board", board))
    color = str(cfg.get("COLOR") or "").strip()
    if COLOR_RE.match(color):
        attrs.append(("data-color", color))
    position = str(cfg.get("POSITION") or "")
    if position in ("left", "right"):
        attrs.append(("data-position", position))
    greeting = str(cfg.get("GREETING") or "").strip()
    if greeting:
        attrs.append(("data-greeting", greeting[:GREETING_MAX]))
    rendered = " ".join(f'{k}="{escape(v)}"' for k, v in attrs)
    return f"<script {rendered} defer></script>"
