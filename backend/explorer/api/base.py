"""Owner: Person B (docs/roles/ROLE-backend.md, task 3).

- service_errors: decorator for APIView methods, NotFound -> 404, Invalid -> 400,
  body {"error": str(exc)}.
- GET /api/summary/ -> {"cockpit": ..., "missions": ..., "vigilance": ...}
"""

urlpatterns = [
    # TODO(Person B, task 3): path("summary/", SummaryView.as_view()),
]
