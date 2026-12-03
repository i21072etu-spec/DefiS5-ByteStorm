"""Owner: Person B (docs/roles/ROLE-backend.md, task 3).

- service_errors: decorator for APIView methods, NotFound -> 404, Invalid -> 400,
  body {"error": str(exc)}.
- GET /api/summary/ -> {"cockpit": ..., "missions": ..., "vigilance": ...}
"""

from functools import wraps

from django.urls import path
from rest_framework.response import Response
from rest_framework.views import APIView

from explorer.services import Invalid, NotFound, cockpit, missions, vigilance


def service_errors(method):
    """Wrap an APIView method: service errors become JSON {"error": ...}."""

    @wraps(method)
    def wrapper(*args, **kwargs):
        try:
            return method(*args, **kwargs)
        except NotFound as exc:
            return Response({"error": str(exc)}, status=404)
        except Invalid as exc:
            return Response({"error": str(exc)}, status=400)

    return wrapper


class SummaryView(APIView):
    @service_errors
    def get(self, request):
        return Response({
            "cockpit": cockpit.summary(),
            "missions": missions.summary(),
            "vigilance": vigilance.summary(),
        })


urlpatterns = [
    path("summary/", SummaryView.as_view()),
]
