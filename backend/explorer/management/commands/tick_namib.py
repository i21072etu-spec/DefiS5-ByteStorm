"""Add one simulated reading per sensor, now (run every hour by cron, see docs/ui-polish/DEPLOY.md).

Keeps the cockpit alive after the night: "relevé" stays current and the 24 h trend
lines keep moving. Values follow the same day/night curve as seed_namib. It never
creates alerts and changes nothing else.
"""

import time

from django.core.management.base import BaseCommand
from django.utils import timezone

from explorer.management.commands.seed_namib import SENSORS, sensor_value
from explorer.models import SensorReading


class Command(BaseCommand):
    help = "Add one simulated sensor reading per kind (no alerts)."

    def handle(self, *args, **options):
        now = timezone.now()
        hour = timezone.localtime(now).hour
        step = int(time.time() // 3600)  # changes every hour: varies the wobble
        readings = [
            SensorReading(kind=kind, value=sensor_value(kind, step, hour), unit=unit,
                          recorded_at=now, source="capteur")
            for kind, (unit, *_rest) in SENSORS.items()
        ]
        SensorReading.objects.bulk_create(readings)
        self.stdout.write(f"Tick OK: {len(readings)} readings at {timezone.localtime(now):%H:%M}.")
