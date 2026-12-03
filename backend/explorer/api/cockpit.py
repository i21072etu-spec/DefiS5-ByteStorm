"""Owner: Person B (docs/roles/ROLE-backend.md, task 6). Cockpit rows of CONTRACT section 4.

GET  /api/cockpit/                       dashboard()
GET  /api/cockpit/alertes/?actives=1     list_alerts(active_only)
POST /api/cockpit/alertes/<id>/  {}      acknowledge_alert
POST /api/cockpit/capteurs/  {"kind", "value"}   push_reading
GET  /api/cockpit/itineraire/            itinerary()
"""

from django.urls import path
from rest_framework.response import Response
from rest_framework.views import APIView

from explorer.api.base import service_errors
from explorer.services import cockpit as svc


class DashboardView(APIView):
    @service_errors
    def get(self, request):
        return Response(svc.dashboard())


class AlertListView(APIView):
    @service_errors
    def get(self, request):
        active_only = request.query_params.get("actives") in ("1", "true", "oui")
        return Response(svc.list_alerts(active_only))


class AlertAckView(APIView):
    @service_errors
    def post(self, request, alert_id):
        return Response(svc.acknowledge_alert(alert_id, "web"))


class SensorView(APIView):
    @service_errors
    def post(self, request):
        kind = str(request.data.get("kind", "")).strip()
        return Response(svc.push_reading(kind, request.data.get("value"), "web"))


class ItineraryView(APIView):
    @service_errors
    def get(self, request):
        return Response(svc.itinerary())


urlpatterns = [
    path("cockpit/", DashboardView.as_view()),
    path("cockpit/alertes/", AlertListView.as_view()),
    path("cockpit/alertes/<int:alert_id>/", AlertAckView.as_view()),
    path("cockpit/capteurs/", SensorView.as_view()),
    path("cockpit/itineraire/", ItineraryView.as_view()),
]
