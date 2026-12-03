"""Owner: Mohamed (docs/roles/ROLE-database.md, task 2). Register every model."""

from django.contrib import admin

from explorer.models import (
    Alert,
    Forecast,
    PackItem,
    SensorReading,
    Task,
    VigilanceQuestion,
    VigilanceTest,
    Waypoint,
)


@admin.register(SensorReading)
class SensorReadingAdmin(admin.ModelAdmin):
    list_display = ("kind", "value", "unit", "recorded_at", "source")
    list_filter = ("kind", "source")


@admin.register(Forecast)
class ForecastAdmin(admin.ModelAdmin):
    list_display = ("day", "t_min", "t_max", "wind_kmh", "humidity_pct", "summary")


@admin.register(Waypoint)
class WaypointAdmin(admin.ModelAdmin):
    list_display = ("order", "name", "lat", "lon", "reached")


@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    list_display = ("id", "level", "kind", "message", "source", "created_at", "acknowledged_at")
    list_filter = ("level", "kind")


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "category", "scheduled_for", "recurrence", "done_at", "done_source")
    list_filter = ("scheduled_for", "category")


@admin.register(PackItem)
class PackItemAdmin(admin.ModelAdmin):
    list_display = ("slug", "name", "category", "required", "present", "charge_pct",
                    "min_charge_pct", "updated_source")


@admin.register(VigilanceQuestion)
class VigilanceQuestionAdmin(admin.ModelAdmin):
    list_display = ("id", "kind", "text", "correct_letter")
    list_filter = ("kind",)


@admin.register(VigilanceTest)
class VigilanceTestAdmin(admin.ModelAdmin):
    list_display = ("test_id", "answers", "score", "total", "level", "source", "created_at")
