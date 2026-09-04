"""Opt-in (DESKCREW["AUTO_INJECT"] = True): adds the widget tag before </body> on successful
HTML responses. JSON, redirects, streaming responses, errors and pages that already carry the
tag are left alone."""

from deskcrew.widget import build_tag, config, widget_ready


class DeskcrewMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        cfg = config()
        if not cfg.get("AUTO_INJECT") or not widget_ready(cfg):
            return response
        if response.status_code != 200 or getattr(response, "streaming", False):
            return response
        if "text/html" not in response.get("Content-Type", ""):
            return response
        tag = build_tag(cfg)
        if not tag:
            return response
        try:
            body = response.content.decode(response.charset or "utf-8")
        except (UnicodeDecodeError, AttributeError):
            return response
        if "desk.js" in body:
            return response
        lowered = body.lower()
        idx = lowered.rfind("</body>")
        if idx == -1:
            return response
        body = body[:idx] + tag + "\n" + body[idx:]
        response.content = body.encode(response.charset or "utf-8")
        if response.has_header("Content-Length"):
            response["Content-Length"] = str(len(response.content))
        return response
