"""Principal adapters (explorer/remote): contract shapes, value mapping, HTTP errors.

No network: explorer.remote.client.request is replaced by FakePrincipal.
"""

import io
import json
import urllib.error
from io import StringIO
from unittest import mock

from django.core.management import call_command
from django.test import SimpleTestCase, TestCase, override_settings
from django.utils import timezone

from explorer.models import VigilanceQuestion
from explorer.remote import client
from explorer.remote import cockpit, missions, vigilance
from explorer.services import Invalid, NotFound, Unavailable
from explorer.tests.helpers import ShapeMixin, keys, load_fixture
from explorer.tests.principal_fake import FakePrincipal, principal

PATCH = "explorer.remote.client.request"


def compatible(got, expected) -> bool:
    """Same keys as the fixture at every level; an empty list matches any list and
    null matches a nullable object (contract `x | null`), e.g. forecast [] or alert null."""
    if isinstance(expected, dict):
        if got is None:
            return True
        return (isinstance(got, dict) and got.keys() == expected.keys()
                and all(compatible(got[k], expected[k]) for k in expected))
    if isinstance(expected, list):
        return isinstance(got, list) and (not got or not expected or compatible(got[0], expected[0]))
    return got is None


class LooseShapeMixin(ShapeMixin):
    def assertSameShape(self, real, module, name):
        expected = keys(load_fixture(module, name))
        self.assertTrue(compatible(keys(real), expected), f"{module}.{name}: {keys(real)}")


def correct_answers(test, wrong=0):
    ids = [int(i) for i in test["test_id"].split("-")]
    letters = [VigilanceQuestion.objects.get(pk=i).correct_letter for i in ids]
    for n in range(wrong):
        letters[n] = {"a": "b", "b": "c", "c": "a"}[letters[n]]
    return ",".join(letters)


class RemoteCockpitTests(LooseShapeMixin, SimpleTestCase):
    def setUp(self):
        self.fake = FakePrincipal()
        patcher = mock.patch(PATCH, self.fake)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_shapes(self):
        self.assertSameShape(cockpit.dashboard(), "cockpit", "dashboard")
        self.assertSameShape(cockpit.list_alerts(), "cockpit", "list_alerts")
        self.assertSameShape(cockpit.list_alerts(active_only=True), "cockpit", "list_alerts")
        self.assertSameShape(cockpit.acknowledge_alert(7, "terminal"), "cockpit", "acknowledge_alert")
        self.assertSameShape(cockpit.itinerary(), "cockpit", "itinerary")
        self.assertSameShape(cockpit.summary(), "cockpit", "summary")
        self.assertSameShape(cockpit.history(), "cockpit", "history")
        self.assertSameShape(cockpit.raise_alert("serpent", "danger", "Serpent", "terminal"),
                             "cockpit", "raise_alert")

    def test_push_reading_shape_with_new_alert(self):
        fresh = dict(principal("alertes")[0], id=11, type="cardiaque", niveau="critique",
                     cree_le=timezone.now().isoformat())
        state = dict(principal("cockpit"), alertes=[fresh])
        self.fake.overrides[("GET", "cockpit/")] = state
        res = cockpit.push_reading("frequence_cardiaque", "152", "terminal")
        self.assertSameShape(res, "cockpit", "push_reading")
        self.assertEqual(res["new_alerts"][0]["id"], 11)
        self.assertEqual(res["reading"]["status"], "danger")

    def test_vocabulary(self):
        d = cockpit.dashboard()
        kinds = [r["kind"] for r in d["readings"]]
        self.assertEqual(kinds, ["temperature", "humidite", "vent", "frequence_cardiaque",
                                 "hydratation", "batterie_robot"])
        statuses = {r["kind"]: r["status"] for r in d["readings"]}
        self.assertEqual(statuses["hydratation"], "warning")  # 43.2 <= 45 (principal rule)
        self.assertEqual(d["forecast"], [])
        self.assertEqual((d["waypoints_reached"], d["waypoints_total"]), (2, 4))
        self.assertEqual(d["next_waypoint"]["name"], "Pan d'argile")
        alerts = cockpit.list_alerts()
        self.assertEqual([(a["level"], a["kind"]) for a in alerts],
                         [("warning", "chaleur"), ("danger", "orage"), ("danger", "serpent")])
        for a in alerts:
            self.assertIn(a["level"], ("info", "warning", "danger"))
            self.assertIn(a["source"], ("web", "capteur"))
        self.assertTrue(alerts[0]["created_at"].endswith("+02:00"))  # Africa/Windhoek
        self.assertEqual(cockpit.summary(), {"temperature": 41.3, "active_alerts": 2,
                                             "danger_alerts": 1, "status": "danger"})

    def test_empty_principal(self):
        self.fake.empty = True
        d = cockpit.dashboard()
        self.assertEqual((d["readings"], d["alerts_active"], d["next_waypoint"]), ([], [], None))
        self.assertEqual(cockpit.summary()["temperature"], None)
        self.assertEqual(cockpit.history()["series"][0]["last"], None)

    def test_acknowledge_unknown_is_not_found(self):
        with self.assertRaises(NotFound):
            cockpit.acknowledge_alert(999, "terminal")
        self.assertEqual(self.fake.writes(), [])

    def test_unsupported_sensor_is_invalid(self):
        for kind, value in (("temperature", "52"), ("frequence_cardiaque", "400"),
                            ("inconnu", "1"), ("frequence_cardiaque", "abc")):
            with self.assertRaises(Invalid):
                cockpit.push_reading(kind, value, "terminal")
        self.assertEqual(self.fake.writes(), [])


class RemoteMissionsTests(LooseShapeMixin, SimpleTestCase):
    def setUp(self):
        self.fake = FakePrincipal()
        patcher = mock.patch(PATCH, self.fake)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_shapes(self):
        self.assertSameShape(missions.list_tasks(), "missions", "list_tasks")
        self.assertSameShape(missions.get_task(1), "missions", "get_task")
        self.assertSameShape(missions.complete_task(1, True, "terminal"), "missions", "complete_task")
        self.assertSameShape(missions.pack_status(), "missions", "pack_status")
        self.assertSameShape(missions.update_pack_item("telecommande-qrx16", None, 95, "terminal"),
                             "missions", "update_pack_item")
        self.assertSameShape(missions.summary(), "missions", "summary")

    def test_vocabulary(self):
        data = missions.list_tasks()
        self.assertEqual(data["total"], 8)
        self.assertEqual(data["done"], 3)  # statut ok or bientot
        cats = [t["category"] for t in data["tasks"]]
        self.assertTrue(set(cats) <= {"sante", "maintenance", "securite", "camp"})
        self.assertEqual(cats, sorted(cats, key=missions.CATEGORY_ORDER.index))
        notes = missions.get_task(1)["notes"]
        self.assertIn("1. Pesée à jeun", notes)
        pack = missions.pack_status()
        self.assertFalse(pack["ready"])
        self.assertEqual(pack["missing"], ["Kit de réparation"])
        self.assertEqual(pack["low_charge"], ["Télécommande QrX16"])
        cats = {i["category"] for i in pack["items"]}
        self.assertTrue(cats <= {"communication", "eau", "vivres", "securite", "technique"})
        remote = next(i for i in pack["items"] if i["slug"] == "telecommande-qrx16")
        self.assertEqual((remote["charge_pct"], remote["min_charge_pct"]), (70, 75))

    def test_complete_records_terminal_origin(self):
        res = missions.complete_task(1, True, "terminal")
        self.assertEqual(res["task"]["done_source"], "terminal")
        self.assertIn(("POST", "taches/1/realiser/",
                       {"conforme": True, "commentaire": "via terminal"}, None), self.fake.calls)

    def test_reopen_is_invalid(self):
        with self.assertRaises(Invalid):
            missions.complete_task(1, False, "terminal")
        with self.assertRaises(NotFound):
            missions.complete_task(999, False, "terminal")
        self.assertEqual(self.fake.writes(), [])

    def test_pack_errors(self):
        with self.assertRaises(NotFound):
            missions.update_pack_item("inconnu", True, None, "terminal")
        with self.assertRaises(Invalid):
            missions.update_pack_item("corde", None, 50, "terminal")  # no battery
        with self.assertRaises(Invalid):
            missions.update_pack_item("gps", None, 120, "terminal")
        self.assertEqual(self.fake.writes(), [])

    def test_empty_principal(self):
        self.fake.empty = True
        self.assertEqual(missions.list_tasks()["tasks"], [])
        self.assertEqual(missions.pack_status(),
                         {"ready": False, "items": [], "missing": [], "low_charge": []})
        with self.assertRaises(NotFound):
            missions.update_pack_item("gps", True, None, "terminal")
        with self.assertRaises(NotFound):
            missions.get_task(1)


class RemoteVigilanceTests(LooseShapeMixin, TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_namib", stdout=StringIO())

    def setUp(self):
        self.fake = FakePrincipal({("GET", "alertes/"): [principal("alerte_vigilance")]})
        patcher = mock.patch(PATCH, self.fake)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_shapes(self):
        test = vigilance.get_test()
        self.assertSameShape(test, "vigilance", "get_test")
        res = vigilance.submit_test(correct_answers(test, 1), test["test_id"], "terminal")
        self.assertSameShape(res, "vigilance", "submit_test")
        self.assertSameShape(vigilance.hq_report(), "vigilance", "hq_report")
        self.assertSameShape(vigilance.summary(), "vigilance", "summary")

    def test_submit_posts_errors_and_maps_level(self):
        test = vigilance.get_test()
        res = vigilance.submit_test(correct_answers(test, 1), test["test_id"], "terminal")
        self.assertEqual((res["score"], res["total"], res["level"]), (2, 3, "fatigue"))
        self.assertEqual(res["alert"]["kind"], "vigilance")
        self.assertEqual(res["alert"]["source"], "terminal")
        self.assertIn(("POST", "vigilance/", {"temps_reaction_ms": 280, "erreurs": 3,
                                              "mode": "manuel", "repondu": True}, None),
                      self.fake.calls)

    def test_bad_answers_write_nothing(self):
        with self.assertRaises(Invalid):
            vigilance.submit_test("a,b", None, "terminal")
        self.assertEqual(self.fake.writes(), [])

    def test_history_scale(self):
        report = vigilance.hq_report()
        self.assertEqual(report["last_test"]["total"], 100)
        self.assertEqual(report["status"], "ok")
        self.assertEqual(report["history"][0]["source"], "web")


class ClientErrorTests(SimpleTestCase):
    def _http_error(self, code, payload):
        body = io.BytesIO(json.dumps(payload).encode())
        return urllib.error.HTTPError("http://x/api/y/", code, "err", {}, body)

    def test_status_mapping(self):
        cases = [
            (self._http_error(404, {"detail": "Pas trouvé."}), NotFound, "Pas trouvé."),
            (self._http_error(400, {"erreur": "Le paquetage n'est pas validé."}), Invalid,
             "Le paquetage n'est pas validé."),
            (self._http_error(400, {"batterie": ["Ce champ est requis."]}), Invalid,
             "batterie : Ce champ est requis."),
            (self._http_error(500, {}), Unavailable, "Service principal injoignable"),
            (TimeoutError("timed out"), Unavailable, "Service principal injoignable"),
            (urllib.error.URLError("refused"), Unavailable, "Service principal injoignable"),
        ]
        for exc, kind, text in cases:
            with self.subTest(kind=kind.__name__, text=text):
                with mock.patch("urllib.request.urlopen", side_effect=exc):
                    with self.assertRaises(kind) as ctx:
                        client.get("y/")
                    self.assertIn(text, str(ctx.exception))

    @override_settings(PRINCIPAL_API_URL="http://127.0.0.1:8000/api/", PRINCIPAL_API_TIMEOUT=3)
    def test_request_url_body_timeout(self):
        resp = mock.MagicMock()
        resp.__enter__.return_value.read.return_value = b'{"ok": true}'
        with mock.patch("urllib.request.urlopen", return_value=resp) as urlopen:
            self.assertEqual(client.post("capteurs/", {"champ": "spo2"}), {"ok": True})
        req = urlopen.call_args.args[0]
        self.assertEqual(req.full_url, "http://127.0.0.1:8000/api/capteurs/")
        self.assertEqual(req.get_method(), "POST")
        self.assertEqual(json.loads(req.data), {"champ": "spo2"})
        self.assertEqual(urlopen.call_args.kwargs["timeout"], 3)
