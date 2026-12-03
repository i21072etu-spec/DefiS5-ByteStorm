"""Owner: Person C (docs/roles/ROLE-front-flair.md, task 6).

Routes: /vigilance (GET, POST reponses=b,a,c [&test=...]), /qg.
Pattern: CONTRACT section 5.
"""

from django.urls import re_path

from explorer.services import vigilance as svc
from terminal.screens import vigilance as scr
from terminal.views_base import terminal_route


@terminal_route
def vigilance_test(request, ctx):
    if request.method == "POST":
        test_id = request.POST.get("test", "").strip() or None
        res = svc.submit_test(request.POST.get("reponses", ""), test_id, "terminal")
        return scr.test_result(res, **ctx)
    return scr.test(svc.get_test(), **ctx)


@terminal_route
def hq(request, ctx):
    return scr.hq(svc.hq_report(), **ctx)


urlpatterns = [
    re_path(r"^vigilance/?$", vigilance_test),
    re_path(r"^qg/?$", hq),
]
