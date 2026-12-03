"""Owner: Person B (docs/roles/ROLE-backend.md, task 9). See helpers.py for the pattern."""

from unittest import TestCase

from terminal import render
from terminal.screens import cockpit as scr
from terminal.tests.helpers import LONG_BASE, ScreenAssertions, load_fixture

SHORT_BASE = "http://localhost:8000"


def _variants():
    dash = load_fixture("cockpit", "dashboard")
    calm = {**load_fixture("cockpit", "dashboard"), "alerts_active": [], "next_waypoint": None}
    for r in calm["readings"]:
        r["status"] = "ok"
    hot = load_fixture("cockpit", "dashboard")
    for r in hot["readings"]:
        r.update(status="danger", value=9999.99, label="Libellé très très long de capteur")
    hot["alerts_active"] = hot["alerts_active"] * 3
    for a in hot["alerts_active"]:
        a["message"] = "Message d'alerte très long " * 6
    alerts = load_fixture("cockpit", "list_alerts")
    acked = {**load_fixture("cockpit", "acknowledge_alert")}
    push = load_fixture("cockpit", "push_reading")
    calm_push = {**load_fixture("cockpit", "push_reading"), "new_alerts": []}
    itinerary = load_fixture("cockpit", "itinerary")
    one_point = itinerary[:1]
    return [
        (scr.dashboard, dash), (scr.dashboard, calm), (scr.dashboard, hot),
        (scr.alerts, alerts), (scr.alerts, []),
        (scr.alert_acknowledged, acked),
        (scr.reading_result, push), (scr.reading_result, calm_push),
        (scr.itinerary, itinerary), (scr.itinerary, one_point), (scr.itinerary, []),
    ]


class CockpitScreenTests(ScreenAssertions, TestCase):
    def setUp(self):
        try:
            render.pad("", 1)
        except NotImplementedError:
            self.skipTest("terminal/render.py (Person C) not merged yet")

    def test_all_screens(self):
        for base in (SHORT_BASE, LONG_BASE):
            for color in (True, False):
                with self.subTest(screen="sensors_help", base=base, color=color):
                    self.assertScreenOk(scr.sensors_help(color=color, base=base), color=color)
                for screen, data in _variants():
                    with self.subTest(screen=screen.__name__, base=base, color=color):
                        self.assertScreenOk(screen(data, color=color, base=base), color=color)

    def test_content(self):
        text = scr.dashboard(load_fixture("cockpit", "dashboard"), color=False, base=SHORT_BASE)
        for expected in ("COCKPIT NUMÉRIQUE", "Température", "47.2 °C", "ALERTES ACTIVES (2)",
                         "serpent", "Hélisurface de Sossusvlei", "2/4"):
            self.assertIn(expected, text)
        text = scr.reading_result(load_fixture("cockpit", "push_reading"), color=False,
                                  base=SHORT_BASE)
        self.assertIn("ALERTE CHALEUR : 52 °C", text)
        text = scr.itinerary(load_fixture("cockpit", "itinerary"), color=False, base=SHORT_BASE)
        for mark in ("▲", "●", "○", "Deadvlei"):
            self.assertIn(mark, text)
