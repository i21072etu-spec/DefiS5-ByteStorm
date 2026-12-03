"""Owner: Person B. Mounted at /api/. Each module adds routes in its own api file."""

from explorer.api import base, cockpit, missions, vigilance

urlpatterns = (
    base.urlpatterns
    + cockpit.urlpatterns
    + missions.urlpatterns
    + vigilance.urlpatterns
)
