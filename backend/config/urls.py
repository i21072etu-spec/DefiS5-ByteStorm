"""Owner: Person B. Order matters: admin and API first, terminal routes, then catch-all."""

from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("explorer.urls")),
    path("", include("terminal.urls")),
    # TODO(Person B, task 3): catch-all last, re_path(r"^.*$", views_base.not_found)
]
