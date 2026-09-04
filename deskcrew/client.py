"""Two calls, both plain HTTPS to DeskCrew. Best-effort: a network failure returns False and
never raises into your request cycle."""

import json
import urllib.error
import urllib.request

from deskcrew.widget import APP_URL, config, widget_ready

TIMEOUT = 10


def _post(path, payload, origin=None, opener=None):
    cfg = config()
    app_url = str(cfg.get("APP_URL") or APP_URL).rstrip("/")
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(app_url + path, data=data, method="POST")
    req.add_header("Content-Type", "application/json")
    if origin:
        req.add_header("Origin", origin)
    try:
        open_fn = opener or urllib.request.urlopen
        with open_fn(req, timeout=TIMEOUT) as res:
            return 200 <= res.status < 300
    except (urllib.error.URLError, OSError, ValueError):
        return False


def register_origin(opener=None):
    """Allow the widget on DESKCREW["SITE_URL"]. Run once per environment."""
    cfg = config()
    site = str(cfg.get("SITE_URL") or "")
    if not widget_ready(cfg) or not site.startswith("https://"):
        return False
    return _post("/api/widget/register-origin", {"key": cfg["WIDGET_KEY"], "origin": site}, opener=opener)


def create_ticket(email, message, name="", opener=None):
    """Create a support ticket from your own code. Returns True when DeskCrew accepted it."""
    cfg = config()
    if not widget_ready(cfg) or not str(email).strip() or not str(message).strip():
        return False
    payload = {"key": cfg["WIDGET_KEY"], "name": str(name or ""), "email": str(email), "message": str(message)}
    return _post("/api/widget/submit", payload, origin=str(cfg.get("SITE_URL") or ""), opener=opener)
