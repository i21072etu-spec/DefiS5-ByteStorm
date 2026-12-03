"""Owner: Person B. Shared browser/terminal paths (CONTRACT section 5).

Each module adds its routes in terminal/views/<module>.py, never here.
"""

from terminal import views_base
from terminal.views import cockpit, missions, vigilance

urlpatterns = (
    views_base.urlpatterns
    + cockpit.urlpatterns
    + missions.urlpatterns
    + vigilance.urlpatterns
)
