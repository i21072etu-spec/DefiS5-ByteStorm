from io import StringIO

from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone

from explorer.models import Alert, SensorReading
from explorer.services import cockpit


class TickTests(TestCase):
    def setUp(self):
        call_command("seed_namib", stdout=StringIO())

    def test_adds_one_reading_per_kind_and_no_alert(self):
        readings, alerts = SensorReading.objects.count(), Alert.objects.count()
        call_command("tick_namib", stdout=StringIO())
        self.assertEqual(SensorReading.objects.count(), readings + len(cockpit.KINDS))
        self.assertEqual(Alert.objects.count(), alerts)

    def test_dashboard_is_current_after_tick(self):
        call_command("tick_namib", stdout=StringIO())
        latest = SensorReading.objects.order_by("-recorded_at").first()
        self.assertLess((timezone.now() - latest.recorded_at).total_seconds(), 60)
        self.assertEqual(len(cockpit.dashboard()["readings"]), len(cockpit.KINDS))
