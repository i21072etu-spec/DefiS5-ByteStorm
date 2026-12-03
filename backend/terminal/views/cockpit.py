"""Owner: Person B (docs/roles/ROLE-backend.md, task 7).

Routes: /cockpit, /cockpit/alertes, POST /cockpit/alertes/<id>, /cockpit/capteurs,
/cockpit/itineraire. Pattern: CONTRACT section 5.
"""

from django.urls import re_path

from explorer.services import Invalid
from terminal.sources import services_for
from terminal.screens import cockpit as scr
from terminal.views_base import terminal_route


@terminal_route
def dashboard(request, ctx):
    svc = services_for(request).cockpit
    return scr.dashboard(svc.dashboard(), history=svc.history(), **ctx)


@terminal_route
def alerts(request, ctx):
    svc = services_for(request).cockpit
    return scr.alerts(svc.list_alerts(), **ctx)


@terminal_route
def alert_detail(request, ctx, alert_id):
    svc = services_for(request).cockpit
    if request.method == "POST":
        return scr.alert_acknowledged(svc.acknowledge_alert(int(alert_id), "terminal"), **ctx)
    return scr.alerts(svc.list_alerts(), **ctx)


def _reading_from_form(post, kinds):
    """`-d "temperature=52"`, or `-d "kind=temperature&value=52"`."""
    if "kind" in post:
        return post.get("kind", "").strip(), post.get("value", "")
    for key, value in post.items():
        if key in kinds:
            return key, value
    raise Invalid('Format : -d "temperature=52". Liste : /cockpit/capteurs')


@terminal_route
def sensors(request, ctx):
    if request.method == "POST":
        svc = services_for(request).cockpit
        kind, value = _reading_from_form(request.POST, svc.KINDS)
        value = str(value).strip().replace(",", ".")
        return scr.reading_result(svc.push_reading(kind, value, "terminal"), **ctx)
    return scr.sensors_help(**ctx)


@terminal_route
def itinerary(request, ctx):
    svc = services_for(request).cockpit
    return scr.itinerary(svc.itinerary(), **ctx)


urlpatterns = [
    re_path(r"^cockpit/?$", dashboard),
    re_path(r"^cockpit/alertes/?$", alerts),
    re_path(r"^cockpit/alertes/(?P<alert_id>\d+)/?$", alert_detail),
    re_path(r"^cockpit/capteurs/?$", sensors),
    re_path(r"^cockpit/itineraire/?$", itinerary),
]
