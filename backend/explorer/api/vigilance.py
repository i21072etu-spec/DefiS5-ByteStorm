"""Owner: Person C (docs/roles/ROLE-front-flair.md, task 5). Vigilance rows of CONTRACT section 4.

GET  /api/vigilance/                                  get_test
POST /api/vigilance/  {"test_id"?, "reponses": "b,a,c"}  submit_test
GET  /api/qg/                                         hq_report
"""

from django.urls import path
from rest_framework.response import Response
from rest_framework.views import APIView

from explorer.api.base import service_errors
from explorer.services import vigilance as svc


class TestView(APIView):
    @service_errors
    def get(self, request):
        return Response(svc.get_test())

    @service_errors
    def post(self, request):
        test_id = request.data.get("test_id") or None
        return Response(svc.submit_test(str(request.data.get("reponses", "")), test_id, "web"))


class HqView(APIView):
    @service_errors
    def get(self, request):
        return Response(svc.hq_report())


urlpatterns = [
    path("vigilance/", TestView.as_view()),
    path("qg/", HqView.as_view()),
]
