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
        for expected in ("NAMIB · COCKPIT", "Température", "47.2 °C", "ALERTES ACTIVES (2)",
                         "serpent", "Hélisurface de Sossusvlei", "2/4"):
            self.assertIn(expected, text)
        text = scr.reading_result(load_fixture("cockpit", "push_reading"), color=False,
                                  base=SHORT_BASE)
        self.assertIn("ALERTE CHALEUR : 52 °C", text)
        text = scr.itinerary(load_fixture("cockpit", "itinerary"), color=False, base=SHORT_BASE)
        for mark in ("▲", "●", "○", "Deadvlei"):
            self.assertIn(mark, text)

    def test_dashboard_order_and_forecast(self):
        text = scr.dashboard(load_fixture("cockpit", "dashboard"), color=False, base=LONG_BASE)
        lines = text.split("\n")
        self.assertTrue(any("DANGER" in line and "n°12" in line for line in lines[:12]))
        self.assertLess(text.index("ALERTES ACTIVES"), text.index("Température"))
        self.assertIn("Canicule, vent de sable l'après-midi", text)
        self.assertNotIn("(s)", text)

    def test_gauges_show_threshold(self):
        dash = load_fixture("cockpit", "dashboard")
        for r in dash["readings"]:
            if r["kind"] not in scr.WARN:
                continue
            for color in (True, False):
                cell = scr._reading_cell(r, color)
                self.assertEqual(render.strip_ansi(cell[1]).count("│"), 1, r["kind"])
                self.assertLessEqual(render.visible_len(cell[0]), 38)
                self.assertLessEqual(render.visible_len(cell[1]), 38)
            arrow = "▼" if r["kind"] in ("hydratation", "batterie_robot") else "▲"
            self.assertIn(arrow, scr._reading_cell(r, False)[0])

    def test_alerts_and_post_screens(self):
        text = scr.alerts(load_fixture("cockpit", "list_alerts"), color=False, base=SHORT_BASE)
        self.assertIn("NAMIB · ALERTES", text)
        self.assertIn("2 actives / 3", text)
        self.assertIn(f"{SHORT_BASE}/cockpit/alertes/12", text)
        self.assertNotIn(f"{SHORT_BASE}/cockpit/alertes/9", text)
        acked = scr.alert_acknowledged(load_fixture("cockpit", "acknowledge_alert"), color=False,
                                       base=SHORT_BASE)
        self.assertPostHeader(acked, "acknowledge_alert")
        self.assertIn("ALERTE ACQUITTÉE", acked)
        push = scr.reading_result(load_fixture("cockpit", "push_reading"), color=False,
                                  base=SHORT_BASE)
        self.assertPostHeader(push, "push_reading")
        help_text = scr.sensors_help(color=False, base=SHORT_BASE)
        for row in ("temperature", ">= 45", ">= 50", "<= 35", ">= 150", "<= 15"):
            self.assertIn(row, help_text)

    def test_itinerary_details(self):
        text = scr.itinerary(load_fixture("cockpit", "itinerary"), color=False, base=SHORT_BASE)
        self.assertIn("NAMIB · ITINÉRAIRE", text)
        self.assertIn("2/4 étapes", text)
        self.assertIn("• parcouru", text)
        self.assertIn("· à parcourir", text)
        self.assertIn("Distance totale :", text)
        self.assertRegex(text, r"Prochaine étape : Hélisurface de Sossusvlei à \d+ km")
        wps = load_fixture("cockpit", "itinerary")
        self.assertAlmostEqual(scr._km(wps[0], wps[0]), 0.0)
        self.assertTrue(30 < scr._km(wps[0], wps[1]) < 50)
