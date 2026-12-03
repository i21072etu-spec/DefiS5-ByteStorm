"""Owner: Mohamed (docs/roles/ROLE-database.md, task 7).

Routes: /missions, /missions/<id> (GET, POST fait=1|0), /sortie (GET, POST item=...).
Pattern: CONTRACT section 5.
"""

from django.urls import re_path

from explorer.services import Invalid
from terminal.sources import services_for
from terminal.screens import missions as scr
from terminal.views_base import terminal_route

YES = ("1", "true", "oui", "yes", "on")
NO = ("0", "false", "non", "no", "off")


def _flag(value, default=None):
    """Form value "1"/"0" -> bool; missing -> default."""
    if value is None or value.strip() == "":
        return default
    value = value.strip().lower()
    if value in YES:
        return True
    if value in NO:
        return False
    raise Invalid("Valeur attendue : 1 ou 0")


def _charge(value):
    if value is None or value.strip() == "":
        return None
    try:
        return int(value.strip().rstrip("%").strip())
    except ValueError:
        raise Invalid("La charge doit être un nombre entre 0 et 100") from None


def task_list(request, ctx):
    svc = services_for(request).missions
    return scr.tasks(svc.list_tasks(request.GET.get("jour")), **ctx)


def task_detail(request, ctx, task_id):
    svc = services_for(request).missions
    if request.method == "POST":
        done = _flag(request.POST.get("fait"), default=True)
        return scr.task_done(svc.complete_task(int(task_id), done, "terminal"), **ctx)
    return scr.task_detail(svc.get_task(int(task_id)), **ctx)


def pack(request, ctx):
    svc = services_for(request).missions
    if request.method == "POST":
        slug = request.POST.get("item", "").strip().lower()
        res = svc.update_pack_item(slug, _flag(request.POST.get("present")),
                                   _charge(request.POST.get("charge")), "terminal")
        return scr.pack_updated(res, **ctx)
    return scr.pack(svc.pack_status(), **ctx)


try:
    ROUTES = [
        re_path(r"^missions/?$", terminal_route(task_list)),
        re_path(r"^missions/(?P<task_id>\d+)/?$", terminal_route(task_detail)),
        re_path(r"^sortie/?$", terminal_route(pack)),
    ]
except NotImplementedError:
    # Skeleton: Person B's terminal_route is not merged yet. Register nothing so
    # the rest of the app (API, admin) keeps working; routes appear once it lands.
    ROUTES = []

urlpatterns = ROUTES
