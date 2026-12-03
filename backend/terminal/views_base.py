"""Owner: Person B (docs/roles/ROLE-backend.md, task 3).

- terminal_route: decorator used by every terminal view (CONTRACT section 5).
- spa_index: React index.html for browsers.
- home (/), help_view (/aide), anim (/anim), not_found (catch-all).
"""

import logging
import time
from functools import cache, wraps

from django.conf import settings
from django.http import HttpResponse, JsonResponse, StreamingHttpResponse
from django.urls import re_path
from django.views.decorators.csrf import csrf_exempt

from explorer.services import Invalid, NotFound, cockpit, missions, vigilance
from terminal.screens import base as base_screens

logger = logging.getLogger(__name__)

TEXT = "text/plain; charset=utf-8"
ANIM_MAX_SECONDS = 8.0

FRONTEND_MISSING = """<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><title>Namib Cockpit</title></head>
<body><h1>Namib Cockpit</h1><p>Frontend not built: <code>cd frontend &amp;&amp; npm run build</code></p>
<p>Version terminal : <code>curl -sL {base}</code></p></body></html>
"""


@cache
def _index_html():
    path = settings.FRONTEND_DIST / "index.html"
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        return None


def spa_index(request):
    """The React app for browsers (React Router handles the path)."""
    html = _index_html()
    if html is None:
        html = FRONTEND_MISSING.format(base=request.build_absolute_uri("/"))
    return HttpResponse(html, content_type="text/html; charset=utf-8")


def terminal_route(view):
    """Browsers get React; terminals get the text screen returned by `view`.

    `view(request, ctx, *args, **kwargs)` returns a str (or a StreamingHttpResponse),
    with ctx = {"color": bool, "base": "https://site"}. Service errors become text
    error screens. POST answers 200 directly, never a redirect.
    """

    @csrf_exempt
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not getattr(request, "is_terminal", False):
            return spa_index(request)
        ctx = {
            "color": getattr(request, "term_color", True),
            "base": request.build_absolute_uri("/").rstrip("/"),
        }
        try:
            body, status = view(request, ctx, *args, **kwargs), 200
        except NotFound as exc:
            body, status = base_screens.error(str(exc), 404, **ctx), 404
        except Invalid as exc:
            body, status = base_screens.error(str(exc), 400, **ctx), 400
        except Exception:
            logger.exception("terminal view failed: %s", request.path)
            body, status = base_screens.error("Erreur interne", 500, **ctx), 500
        if isinstance(body, StreamingHttpResponse):
            return body
        return HttpResponse(body, status=status, content_type=TEXT)

    return wrapper


@terminal_route
def home(request, ctx):
    summaries = {
        "cockpit": cockpit.summary(),
        "missions": missions.summary(),
        "vigilance": vigilance.summary(),
    }
    return base_screens.home(summaries, **ctx)


@terminal_route
def help_view(request, ctx):
    return base_screens.help(**ctx)


def _stream_frames(color):
    """Write each frame, sleep after it; total sleep capped at ANIM_MAX_SECONDS."""
    slept = 0.0
    for text, delay in base_screens.anim_frames(color=color):
        yield text
        delay = max(0.0, min(float(delay), ANIM_MAX_SECONDS - slept))
        if delay:
            time.sleep(delay)
            slept += delay


@terminal_route
def anim(request, ctx):
    response = StreamingHttpResponse(_stream_frames(ctx["color"]), content_type=TEXT)
    response["X-Accel-Buffering"] = "no"
    response["Cache-Control"] = "no-cache"
    return response


@terminal_route
def _not_found_terminal(request, ctx):
    raise NotFound("Page introuvable")


@csrf_exempt
def not_found(request, *args, **kwargs):
    """Catch-all, last in config/urls.py."""
    if request.path.startswith("/api/"):
        return JsonResponse({"error": "Route API introuvable"}, status=404)
    return _not_found_terminal(request)


urlpatterns = [
    re_path(r"^$", home),
    re_path(r"^aide/?$", help_view),
    re_path(r"^anim/?$", anim),
]
