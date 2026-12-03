"""Owner: Mohamed (docs/roles/ROLE-database.md, task 6). Missions rows of CONTRACT section 4.

GET  /api/missions/?day=YYYY-MM-DD      list_tasks
GET  /api/missions/<id>/                get_task
POST /api/missions/<id>/  {"fait": true}            complete_task
GET  /api/sortie/                       pack_status
POST /api/sortie/  {"item", "present"?, "charge"?}  update_pack_item
"""

import functools

from django.urls import path
from rest_framework.response import Response
from rest_framework.views import APIView

from explorer.services import Invalid, NotFound
from explorer.services import missions as svc

try:  # Person B's shared decorator, once merged
    from explorer.api.base import service_errors
except ImportError:
    def service_errors(method):
        @functools.wraps(method)
        def wrapper(*args, **kwargs):
            try:
                return method(*args, **kwargs)
            except NotFound as exc:
                return Response({"error": str(exc)}, status=404)
            except Invalid as exc:
                return Response({"error": str(exc)}, status=400)
        return wrapper


def _bool(value):
    """JSON true/false, or the strings "1"/"0"/"true"/"false"."""
    if value is None or isinstance(value, bool):
        return value
    text = str(value).strip().lower()
    if text in ("1", "true", "oui", "yes"):
        return True
    if text in ("0", "false", "non", "no"):
        return False
    raise Invalid("Valeur attendue : true ou false")


def _int(value):
    if value is None or value == "":
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        raise Invalid("La charge doit être un nombre entier") from None


class TaskListView(APIView):
    @service_errors
    def get(self, request):
        return Response(svc.list_tasks(request.query_params.get("day")))


class TaskDetailView(APIView):
    @service_errors
    def get(self, request, task_id):
        return Response(svc.get_task(task_id))

    @service_errors
    def post(self, request, task_id):
        done = _bool(request.data.get("fait", True))
        return Response(svc.complete_task(task_id, done, "web"))


class PackView(APIView):
    @service_errors
    def get(self, request):
        return Response(svc.pack_status())

    @service_errors
    def post(self, request):
        slug = str(request.data.get("item", "")).strip()
        return Response(svc.update_pack_item(
            slug, _bool(request.data.get("present")), _int(request.data.get("charge")), "web"))


urlpatterns = [
    path("missions/", TaskListView.as_view()),
    path("missions/<int:task_id>/", TaskDetailView.as_view()),
    path("sortie/", PackView.as_view()),
]
