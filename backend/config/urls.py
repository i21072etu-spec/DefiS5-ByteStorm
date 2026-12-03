"""Owner: Person B. Order matters: admin and API first, terminal routes, then catch-all."""

from django.contrib import admin
from django.urls import include, path, re_path

from terminal import views_base

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("explorer.urls")),
    path("", include("terminal.urls")),
    re_path(r"^.*$", views_base.not_found),
]
