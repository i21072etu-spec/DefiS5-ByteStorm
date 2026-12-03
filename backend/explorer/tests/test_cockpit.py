"""Owner: Person B (docs/roles/ROLE-backend.md, task 9). Keep test_shapes green."""

from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from explorer.services import Invalid, NotFound, cockpit
from explorer.tests.helpers import ShapeMixin


class SeededTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_namib", stdout=StringIO())


class CockpitShapeTests(ShapeMixin, SeededTestCase):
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


class CockpitStoryTests(SeededTestCase):
    def test_dashboard_matches_seed(self):
        d = cockpit.dashboard()
        values = {r["kind"]: r["value"] for r in d["readings"]}
        self.assertEqual(values["temperature"], 47.2)
        self.assertEqual([r["kind"] for r in d["readings"]], list(cockpit.KINDS))
        self.assertEqual({r["kind"]: r["status"] for r in d["readings"]}["temperature"], "warning")
        self.assertEqual([a["id"] for a in d["alerts_active"]], [12, 11])
        self.assertEqual(d["next_waypoint"]["order"], 3)
        self.assertEqual((d["waypoints_reached"], d["waypoints_total"]), (2, 4))
        self.assertEqual(len(d["forecast"]), 3)

    def test_summary(self):
        self.assertEqual(cockpit.summary(), {"temperature": 47.2, "active_alerts": 2,
                                             "danger_alerts": 1, "status": "danger"})
        cockpit.acknowledge_alert(12, "web")
        cockpit.acknowledge_alert(11, "web")
        self.assertEqual(cockpit.summary()["status"], "warning")  # 47.2 °C is still a warning

    def test_list_alerts(self):
        self.assertEqual(len(cockpit.list_alerts()), 3)
        self.assertEqual([a["id"] for a in cockpit.list_alerts(active_only=True)], [12, 11])

    def test_acknowledge(self):
        a = cockpit.acknowledge_alert(12, "terminal")
        self.assertTrue(a["acknowledged"])
        self.assertEqual(a["ack_source"], "terminal")
        again = cockpit.acknowledge_alert(12, "web")  # idempotent
        self.assertEqual((again["ack_source"], again["acknowledged_at"]),
                         ("terminal", a["acknowledged_at"]))


class CockpitRuleTests(SeededTestCase):
    CASES = [
        # kind, value, expected status, alert kind (None: no alert)
        ("temperature", 44.9, "ok", None),
        ("temperature", 45, "warning", "chaleur"),
        ("temperature", 50, "danger", "chaleur"),
        ("hydratation", 51, "ok", None),
        ("hydratation", 50, "warning", "chaleur"),
        ("hydratation", 35, "danger", "chaleur"),
        ("frequence_cardiaque", 130, "warning", "chaleur"),
        ("frequence_cardiaque", 150, "danger", "chaleur"),
        ("vent", 50, "warning", "orage"),
        ("vent", 70, "danger", "orage"),
        ("batterie_robot", 30, "warning", "batterie"),
        ("batterie_robot", 15, "danger", "batterie"),
        ("humidite", 1, "ok", None),
    ]

    def setUp(self):
        for a in cockpit.list_alerts(active_only=True):  # start with no active alert
            cockpit.acknowledge_alert(a["id"], "web")

    def test_each_rule(self):
        for kind, value, status, alert_kind in self.CASES:
            with self.subTest(kind=kind, value=value):
                for a in cockpit.list_alerts(active_only=True):
                    cockpit.acknowledge_alert(a["id"], "web")
                res = cockpit.push_reading(kind, value, "terminal")
                self.assertEqual(res["reading"]["status"], status)
                self.assertEqual(res["reading"]["unit"], cockpit.UNITS[kind])
                if alert_kind is None:
                    self.assertEqual(res["new_alerts"], [])
                else:
                    self.assertEqual(len(res["new_alerts"]), 1)
                    alert = res["new_alerts"][0]
                    self.assertEqual((alert["kind"], alert["level"], alert["source"]),
                                     (alert_kind, status, "terminal"))
                    self.assertLessEqual(len(alert["message"]), 160)

    def test_no_duplicate_while_active(self):
        first = cockpit.push_reading("temperature", "52", "terminal")
        self.assertEqual(first["new_alerts"][0]["message"],
                         "Température 52 °C : danger, mettez-vous à l'ombre et hydratez-vous")
        self.assertEqual(cockpit.push_reading("temperature", 53, "web")["new_alerts"], [])
        # escalation from warning to danger is a different alert
        self.assertEqual(len(cockpit.push_reading("temperature", 46, "web")["new_alerts"]), 1)
        cockpit.acknowledge_alert(first["new_alerts"][0]["id"], "web")
        self.assertEqual(len(cockpit.push_reading("temperature", 52, "web")["new_alerts"]), 1)

    def test_reading_becomes_latest(self):
        cockpit.push_reading("vent", "61,5", "terminal")
        values = {r["kind"]: r["value"] for r in cockpit.dashboard()["readings"]}
        self.assertEqual(values["vent"], 61.5)

    def test_invalid_input(self):
        for kind, value in (("pluie", 3), ("temperature", "chaud"), ("temperature", None),
                            ("temperature", "nan")):
            with self.subTest(kind=kind, value=value), self.assertRaises(Invalid):
                cockpit.push_reading(kind, value, "web")
        with self.assertRaises(Invalid):
            cockpit.raise_alert("meteorite", "danger", "x", "web")


class CockpitApiTests(SeededTestCase):
    def test_api(self):
        self.assertEqual(len(self.client.get("/api/cockpit/").json()["readings"]), 6)
        self.assertEqual(len(self.client.get("/api/cockpit/alertes/?actives=1").json()), 2)
        self.assertEqual(len(self.client.get("/api/cockpit/itineraire/").json()), 4)
        r = self.client.post("/api/cockpit/alertes/12/", {}, content_type="application/json")
        self.assertEqual(r.json()["ack_source"], "web")
        self.assertEqual(self.client.post("/api/cockpit/alertes/999/", {},
                                          content_type="application/json").status_code, 404)
        r = self.client.post("/api/cockpit/capteurs/", {"kind": "temperature", "value": 52},
                             content_type="application/json")
        self.assertEqual(r.json()["new_alerts"][0]["level"], "danger")
        r = self.client.post("/api/cockpit/capteurs/", {"kind": "pluie", "value": 1},
                             content_type="application/json")
        self.assertEqual(r.status_code, 400)


class CockpitHistoryTests(ShapeMixin, SeededTestCase):
    def test_shape(self):
        self.assertSameShape(cockpit.history(), "cockpit", "history")

    def test_series_oldest_first_within_window(self):
        from datetime import datetime, timedelta

        from django.utils import timezone

        start = timezone.now() - timedelta(hours=24)
        h = cockpit.history()
        self.assertEqual(h["hours"], 24)
        self.assertEqual([s["kind"] for s in h["series"]],
                         ["temperature", "hydratation", "frequence_cardiaque"])
        for s in h["series"]:
            stamps = [datetime.fromisoformat(p["t"]) for p in s["points"]]
            self.assertGreaterEqual(len(stamps), 7)
            self.assertEqual(stamps, sorted(stamps))
            self.assertTrue(all(t >= start - timedelta(seconds=1) for t in stamps))
            values = [p["v"] for p in s["points"]]
            self.assertEqual((s["min"], s["max"], s["last"]), (min(values), max(values), values[-1]))
        self.assertEqual(h["series"][0]["last"], 47.2)
        self.assertGreater(len(cockpit.history(96)["series"][0]["points"]), 24)

    def test_one_query(self):
        with self.assertNumQueries(1):
            cockpit.history()

    def test_api(self):
        r = self.client.get("/api/cockpit/historique/?heures=6")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["hours"], 6)
        self.assertEqual(self.client.get("/api/cockpit/historique/?heures=500").json()["hours"], 96)
        self.assertEqual(self.client.get("/api/cockpit/historique/?heures=0").json()["hours"], 1)
        self.assertEqual(self.client.get("/api/cockpit/historique/?heures=x").json()["hours"], 24)
