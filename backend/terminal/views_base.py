"""Owner: Person B (docs/roles/ROLE-backend.md, task 3).

- terminal_route: decorator used by every terminal view (CONTRACT section 5).
- spa_index: React index.html for browsers.
- home (/), help_view (/aide), sms (/sms), anim (/anim), not_found (catch-all).
- Every text screen ends with its weight in Ko (one gray line).
"""

import logging
import textwrap
import time
from functools import cache, wraps

from django.conf import settings
from django.http import HttpResponse, JsonResponse, StreamingHttpResponse
from django.http.response import HttpResponseBase
from django.urls import re_path
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt

from explorer.services import Invalid, NotFound, Unavailable
from terminal import render
from terminal.screens import base as base_screens
from terminal.screens import sms as sms_screens
from terminal.sources import services_for

logger = logging.getLogger(__name__)

TEXT = "text/plain; charset=utf-8"
SIZE_TEXT = "Cette page : {} Ko · lisible par liaison satellite."
ANIM_MAX_SECONDS = 8.0
UNAVAILABLE_TEXT = ("Service principal injoignable : l'application principale ne répond pas. "
                    "Réessayez dans quelques secondes.")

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


def with_size_line(body: str, color: bool, ascii: bool = False) -> str:
    """Append '  Cette page : 2,5 Ko · ...' (UTF-8 bytes of the final body, French comma).
    With ascii=True the line itself goes through render.to_ascii too."""
    head = body[:-1] if body.endswith("\n") else body
    kb, text = "0,0", None
    for _ in range(4):  # the line counts itself: iterate until the figure is stable
        line = "  " + render.paint(SIZE_TEXT.format(kb), "gray", color=color)
        if ascii:
            line = render.to_ascii(line)
        text = f"{head}\n{line}\n"
        new = f"{len(text.encode('utf-8')) / 1000:.1f}".replace(".", ",")
        if new == kb:
            break
        kb = new
    return text


def terminal_route(view):
    """Browsers get React; terminals get the text screen returned by `view`.

    `view(request, ctx, *args, **kwargs)` returns a str (or a ready response, e.g. the
    streamed /anim or the raw /sms?brut, sent unchanged),
    with ctx = {"color": bool, "base": "https://site"}. Service errors become text
    error screens. POST answers 200 directly, never a redirect.
    ?ascii (or ?A) passes str bodies through render.to_ascii (Windows consoles).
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
        except Unavailable as exc:
            logger.warning("principal API unavailable: %s (%s)", request.path, exc)
            body, status = base_screens.error(UNAVAILABLE_TEXT, 503, **ctx), 503
        except Exception:
            logger.exception("terminal view failed: %s", request.path)
            body, status = base_screens.error("Erreur interne", 500, **ctx), 500
        if isinstance(body, HttpResponseBase):
            return body
        ascii_mode = "ascii" in request.GET or "A" in request.GET
        if ascii_mode:
            body = render.to_ascii(body)
        body = with_size_line(body, ctx["color"], ascii=ascii_mode)
        return HttpResponse(body, status=status, content_type=TEXT)

    return wrapper


@terminal_route
def home(request, ctx):
    src = services_for(request)
    cockpit, missions, vigilance = src.cockpit, src.missions, src.vigilance
    summaries = {
        "cockpit": cockpit.summary(),
        "missions": missions.summary(),
        "vigilance": vigilance.summary(),
    }
    return base_screens.home(summaries, **ctx)


@terminal_route
def help_view(request, ctx):
    return base_screens.help(**ctx)


def _sms_data(src) -> dict:
    """Plain dict for terminal.screens.sms, from the existing services (`src` = services_for)."""
    cockpit, missions, vigilance = src.cockpit, src.missions, src.vigilance
    c = cockpit.summary()
    alerts = [a for a in cockpit.list_alerts(active_only=True) if a["level"] in ("danger", "warning")]
    alerts.sort(key=lambda a: a["level"] != "danger")  # stable: danger first, newest first
    pack = missions.pack_status()
    m = missions.summary()
    v = vigilance.summary()
    explorer = vigilance.hq_report()["explorer"]
    issues = pack["missing"] + pack["low_charge"]
    return {
        "day": explorer["day"], "days_total": explorer["days_total"],
        "temperature": c["temperature"], "status": c["status"],
        "alerts": [{"level": a["level"], "kind": a["kind"]} for a in alerts],
        "tasks_done": m["tasks_done"], "tasks_total": m["tasks_total"],
        "pack_ready": pack["ready"], "pack_issue": issues[0] if issues else None,
        "vig_score": v["last_score"], "vig_total": v["last_total"], "vig_status": v["status"],
        "time": timezone.localtime().strftime("%H:%M"),
    }


@terminal_route
def sms(request, ctx):
    data = _sms_data(services_for(request))
    if "brut" in request.GET or "raw" in request.GET:
        # The SMS itself (<= 160 chars), wrapped at the "|" separators so no line
        # exceeds 80 columns (challenge hard rule). Join the lines to get the SMS back.
        lines = textwrap.wrap(sms_screens.message(data), 80, break_on_hyphens=False)
        return HttpResponse("\n".join(lines) + "\n", content_type=TEXT)
    return sms_screens.sms(data, **ctx)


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
    re_path(r"^sms/?$", sms),
    re_path(r"^anim/?$", anim),
]
