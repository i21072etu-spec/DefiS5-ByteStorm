"""Owner: Person B (docs/roles/ROLE-backend.md, task 9). Keep test_shapes green."""

from django.test import TestCase

from explorer.services import NotFound, cockpit
from explorer.tests.helpers import ShapeMixin


class CockpitShapeTests(ShapeMixin, TestCase):
    # TODO(Person B, task 9): call_command("seed_namib") in setUpTestData once it exists.

    def test_shapes(self):
        self.assertSameShape(cockpit.dashboard(), "cockpit", "dashboard")
        self.assertSameShape(cockpit.list_alerts(), "cockpit", "list_alerts")
        self.assertSameShape(cockpit.acknowledge_alert(12, "terminal"), "cockpit", "acknowledge_alert")
        self.assertSameShape(cockpit.push_reading("temperature", "52", "terminal"), "cockpit", "push_reading")
        self.assertSameShape(cockpit.raise_alert("vigilance", "warning", "x", "web"), "cockpit", "raise_alert")
        self.assertSameShape(cockpit.itinerary(), "cockpit", "itinerary")
        self.assertSameShape(cockpit.summary(), "cockpit", "summary")

    def test_unknown_alert(self):
        with self.assertRaises(NotFound):
            cockpit.acknowledge_alert(99999, "web")
