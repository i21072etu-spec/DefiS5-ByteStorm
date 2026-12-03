"""Terminal routes for the principal app's domain (terminal/sources.py, explorer/remote).

No network: explorer.remote.client.request is FakePrincipal, or urlopen raises.
"""

import re
from io import StringIO
from unittest import mock

from django.core.management import call_command
from django.test import TestCase, override_settings

from explorer.models import Task
from explorer.tests.principal_fake import FakePrincipal
from terminal.tests.helpers import HTML_RE, too_wide_lines

PRINCIPAL = "defi-principal-bytestorm.nuit2026.com"
CURL = {"HTTP_USER_AGENT": "curl/8.7.1", "HTTP_ACCEPT": "*/*"}
PATCH = "explorer.remote.client.request"
ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
GET_ROUTES = ["/", "/aide", "/sms", "/cockpit", "/cockpit/alertes", "/cockpit/capteurs",
              "/cockpit/itineraire", "/missions", "/missions/1", "/sortie", "/vigilance", "/qg"]


class PrincipalCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_namib", stdout=StringIO())  # vigilance question bank

    def setUp(self):
        self.fake = FakePrincipal()
        patcher = mock.patch(PATCH, self.fake)
        patcher.start()
        self.addCleanup(patcher.stop)

    def get(self, path, host=PRINCIPAL):
        return self.client.get(path, HTTP_HOST=host, **CURL)

    def post(self, path, data, host=PRINCIPAL):
        return self.client.post(path, data, HTTP_HOST=host, **CURL)

    def assertTextScreen(self, response, status=200):
        self.assertEqual(response.status_code, status, response.content[:400])
        self.assertTrue(response["Content-Type"].startswith("text/plain"))
        text = response.content.decode("utf-8")
        self.assertEqual(too_wide_lines(text), [])
        self.assertIsNone(HTML_RE.search(ANSI_RE.sub("", text)))
        return ANSI_RE.sub("", text)


class PrincipalGetRoutes(PrincipalCase):
    def test_get_routes_render(self):
        for path in GET_ROUTES:
            with self.subTest(path=path):
                self.assertTextScreen(self.get(path))
        self.assertEqual(self.fake.writes(), [])

    def test_get_routes_empty_principal(self):
        self.fake.empty = True
        texts = {}
        for path in GET_ROUTES:
            if path == "/missions/1":
                continue
            with self.subTest(path=path):
                texts[path] = self.assertTextScreen(self.get(path))
        self.assertIn("Aucune tâche prévue", texts["/missions"])
        self.assertIn("Aucune sortie en préparation", texts["/sortie"])
        self.assertIn("Aucune étape prévue", texts["/cockpit/itineraire"])
        self.assertIn("Aucune étape prévue", texts["/cockpit"])
        self.assertIn("Aucune prévision", texts["/cockpit"])
        self.assertIn("Aucun test", texts["/qg"])
        self.assertTextScreen(self.get("/missions/1"), 404)

    def test_principal_data_is_shown(self):
        self.assertIn("Déshydratation", self.assertTextScreen(self.get("/cockpit/alertes")))
        self.assertIn("Bilan de santé matinal", self.assertTextScreen(self.get("/missions")))
        self.assertIn("telecommande-qrx16", self.assertTextScreen(self.get("/sortie")))
        self.assertIn("Pan d'argile", self.assertTextScreen(self.get("/cockpit/itineraire")))

    def test_port_in_host_still_principal(self):
        self.assertIn("Bilan de santé", self.assertTextScreen(self.get("/missions",
                                                                       host=PRINCIPAL + ":443")))


class PrincipalWrites(PrincipalCase):
    def test_task_done(self):
        text = self.assertTextScreen(self.post("/missions/1", {"fait": "1"}))
        self.assertIn("via terminal", text)
        self.assertEqual(self.fake.writes(), [
            ("POST", "taches/1/realiser/", {"conforme": True, "commentaire": "via terminal"}, None)])

    def test_task_reopen_unsupported(self):
        text = self.assertTextScreen(self.post("/missions/1", {"fait": "0"}), 400)
        self.assertIn("fait=0 indisponible", text)
        self.assertEqual(self.fake.writes(), [])

    def test_pack_charge(self):
        self.assertTextScreen(self.post("/sortie", {"item": "telecommande-qrx16", "charge": "95"}))
        self.assertEqual(self.fake.writes(), [
            ("PATCH", "equipements/14/", {"batterie": 95}, None),
            ("POST", "sorties/1/verifier/", {}, None)])

    def test_pack_present(self):
        self.assertTextScreen(self.post("/sortie", {"item": "kit-reparation", "present": "1"}))
        self.assertEqual(self.fake.writes(), [("PATCH", "items-sortie/13/", {"verifie": True}, None)])

    def test_sensor(self):
        self.assertTextScreen(self.post("/cockpit/capteurs", {"frequence_cardiaque": "150"}))
        self.assertEqual(self.fake.writes(), [
            ("POST", "capteurs/", {"champ": "rythme_cardiaque", "valeur": 150.0,
                                   "appareil": "terminal"}, None)])

    def test_sensor_unsupported(self):
        text = self.assertTextScreen(self.post("/cockpit/capteurs", {"temperature": "52"}), 400)
        self.assertIn("seul frequence_cardiaque", text)
        self.assertEqual(self.fake.writes(), [])

    def test_alert_ack(self):
        text = self.assertTextScreen(self.post("/cockpit/alertes/7", {"ack": "1"}))
        self.assertIn("via terminal", text)
        self.assertEqual(self.fake.writes(), [("POST", "alertes/7/acquitter/", {}, None)])
        self.assertTextScreen(self.post("/cockpit/alertes/999", {"ack": "1"}), 404)

    def test_vigilance(self):
        self.assertTextScreen(self.post("/vigilance", {"reponses": "a,a,a"}))
        (method, path, body, _), = self.fake.writes()
        self.assertEqual((method, path), ("POST", "vigilance/"))
        self.assertEqual(set(body), {"temps_reaction_ms", "erreurs", "mode", "repondu"})
        self.assertEqual(body["erreurs"] % 3, 0)


class PrincipalUnavailable(TestCase):
    def test_timeout_gives_503_text_screen(self):
        with mock.patch("urllib.request.urlopen", side_effect=TimeoutError("timed out")), \
                self.assertLogs("terminal.views_base", "WARNING"):
            for path in ("/", "/cockpit", "/missions", "/qg"):
                with self.subTest(path=path):
                    r = self.client.get(path, HTTP_HOST=PRINCIPAL, **CURL)
                    self.assertEqual(r.status_code, 503)
                    self.assertTrue(r["Content-Type"].startswith("text/plain"))
                    text = ANSI_RE.sub("", r.content.decode("utf-8"))
                    self.assertIn("Service principal injoignable", text)
                    self.assertEqual(too_wide_lines(text), [])


@override_settings(ALLOWED_HOSTS=["bytestorm.nuit2026.com", PRINCIPAL, "testserver"])
class OwnHostsUseOurDB(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_namib", stdout=StringIO())

    def test_own_hosts_never_call_principal(self):
        title = Task.objects.order_by("id").first().title
        with mock.patch(PATCH, side_effect=AssertionError("principal API called")):
            for host in ("bytestorm.nuit2026.com", "testserver"):
                for path in ("/", "/cockpit", "/missions", "/sortie", "/qg", "/sms"):
                    with self.subTest(host=host, path=path):
                        r = self.client.get(path, HTTP_HOST=host, **CURL)
                        self.assertEqual(r.status_code, 200)
                r = self.client.get("/missions/%d" % Task.objects.order_by("id").first().id,
                                    HTTP_HOST=host, **CURL)
                self.assertIn(title[:30], r.content.decode("utf-8"))

    def test_api_stays_on_our_db_for_principal_host(self):
        with mock.patch(PATCH, side_effect=AssertionError("principal API called")):
            r = self.client.get("/api/summary/", HTTP_HOST=PRINCIPAL)
        self.assertEqual(r.status_code, 200)
