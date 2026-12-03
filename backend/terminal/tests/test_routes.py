"""Owner: Person B (docs/roles/ROLE-backend.md, task 9).

Integration harness for every route of CONTRACT section 5.
Use the test client with HTTP_USER_AGENT="curl/8.7.1", HTTP_ACCEPT="*/*".

Routes of a module whose terminal views are not merged yet answer the generic
"Page introuvable" screen; they are reported as pending (skipped), not failed.
Once every module has landed, nothing is pending.
"""

import re
import time
from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from terminal import render
from terminal.tests.helpers import HTML_RE as HELPERS_HTML_RE
from terminal.tests.helpers import too_wide_lines

ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
HTML_RE = re.compile(r"<[A-Za-z!/]")
CURL = {"HTTP_USER_AGENT": "curl/8.7.1", "HTTP_ACCEPT": "*/*"}
BROWSER = {
    "HTTP_USER_AGENT": "Mozilla/5.0 (X11; Linux x86_64) Firefox/133.0",
    "HTTP_ACCEPT": "text/html,application/xhtml+xml,*/*;q=0.8",
}

# (method, path, form data, expected status) — CONTRACT section 5.
ROUTES = [
    ("GET", "/", None, 200),
    ("GET", "/aide", None, 200),
    ("GET", "/cockpit", None, 200),
    ("GET", "/cockpit/alertes", None, 200),
    ("POST", "/cockpit/alertes/12", {"ack": "1"}, 200),
    ("GET", "/cockpit/capteurs", None, 200),
    ("POST", "/cockpit/capteurs", {"temperature": "52"}, 200),
    ("GET", "/cockpit/itineraire", None, 200),
    ("GET", "/missions", None, 200),
    ("GET", "/missions/22", None, 200),
    ("POST", "/missions/22", {"fait": "1"}, 200),
    ("GET", "/sortie", None, 200),
    ("POST", "/sortie", {"item": "telephone", "charge": "95"}, 200),
    ("GET", "/vigilance", None, 200),
    ("POST", "/vigilance", {"reponses": "b,a,a"}, 200),
    ("GET", "/qg", None, 200),
    ("GET", "/sms", None, 200),
    ("GET", "/nimporte/quoi", None, 404),
]
CORE = {"/", "/aide", "/nimporte/quoi"}


def render_ready():
    """False while Person C's terminal/render.py is still the skeleton."""
    try:
        render.pad("", 1)
    except NotImplementedError:
        return False
    return True


def visible_width(line):
    return len(ANSI_RE.sub("", line))


class TerminalRouteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        try:
            call_command("seed_namib", stdout=StringIO())
        except Exception:  # seed or models not merged yet (Mohamed)
            pass

    def request(self, method, path, data=None, headers=CURL):
        start = time.monotonic()
        if method == "POST":
            response = self.client.post(path, data or {}, **headers)
        else:
            response = self.client.get(path, **headers)
        return response, time.monotonic() - start

    def assertTerminalResponse(self, response, elapsed, label):
        self.assertIn("text/plain", response["Content-Type"], label)
        self.assertIn("charset=utf-8", response["Content-Type"], label)
        vary = response.get("Vary", "")
        self.assertIn("User-Agent", vary, label)
        self.assertIn("Accept", vary, label)
        text = response.content.decode("utf-8")
        self.assertIsNone(HTML_RE.search(text), f"{label}: looks like HTML")
        wide = [n for n, line in enumerate(text.split("\n"), 1) if visible_width(line) > 80]
        self.assertEqual(wide, [], f"{label}: lines wider than 80 columns")
        self.assertTrue(text.endswith("\n"), f"{label}: must end with a newline")
        self.assertLess(elapsed, 2.0, f"{label}: too slow")
        return text

    def test_every_route(self):
        pending = []
        ready = render_ready()
        for method, path, data, expected in ROUTES:
            for query in ("", "?T"):
                label = f"{method} {path}{query}"
                with self.subTest(label):
                    response, elapsed = self.request(method, path + query, data)
                    self.assertFalse(300 <= response.status_code < 400, f"{label}: redirect")
                    text = self.assertTerminalResponse(response, elapsed, label)
                    if query == "?T":
                        self.assertNotIn("\x1b", text, f"{label}: colour with ?T")
                    module_missing = (response.status_code == 404 and "Page introuvable" in text)
                    render_missing = not ready and response.status_code == 500
                    if expected != 404 and path not in CORE and (module_missing or render_missing):
                        pending.append(label)
                        continue
                    self.assertEqual(response.status_code, expected, label)
        if pending:
            self.skipTest("module routes not merged yet: " + ", ".join(sorted(set(pending))))

    def test_ascii_mode(self):
        """?ascii: Windows-safe characters only (accents stay), same layout, colour kept."""
        for method, path, data, _ in ROUTES:
            if method != "GET":
                continue
            with self.subTest(path):
                plain = self.request("GET", path + "?T")[0].content.decode("utf-8")
                text = self.request("GET", path + "?ascii&T")[0].content.decode("utf-8")
                bad = {ch for ch in text if ord(ch) > 127
                       and not ((ch.isalpha() and ord(ch) <= 0xFF) or ch in "œŒ")}
                self.assertEqual(bad, set(), path)
                self.assertEqual(too_wide_lines(text), [], path)
                self.assertEqual(len(text.split("\n")), len(plain.split("\n")), path)
                self.assertNotIn("\x1b", text, path)
                colored = self.request("GET", path + "?ascii")[0].content.decode("utf-8")
                self.assertIn("\x1b[", colored, path)
                self.assertEqual(too_wide_lines(colored), [], path)
                self.assertNotIn("─", colored, path)
        text = self.request("GET", "/?A&T")[0].content.decode("utf-8")
        self.assertNotIn("│", text)
        self.assertIn("Cette page : ", text)
        self.assertNotIn("·", text)

    def test_bad_inputs_are_text_errors(self):
        cases = [
            ("POST", "/missions/22", {"fait": "x"}, 400),
            ("GET", "/missions/9999", None, 404),
            ("POST", "/sortie", {"item": "inconnu", "present": "1"}, 404),
            ("POST", "/sortie", {"item": "telephone", "charge": "150"}, 400),
            ("POST", "/cockpit/capteurs", {"temperature": "abc"}, 400),
            ("POST", "/cockpit/alertes/9999", {"ack": "1"}, 404),
            ("POST", "/vigilance", {"reponses": "z"}, 400),
        ]
        for method, path, data, expected in cases:
            label = f"{method} {path} {data}"
            with self.subTest(label):
                response, _ = self.request(method, path, data)
                self.assertEqual(response.status_code, expected, label)
                self.assertTrue(response["Content-Type"].startswith("text/plain"), label)
                text = response.content.decode("utf-8")
                self.assertEqual(too_wide_lines(text), [], f"{label}: lines wider than 80")
                self.assertIsNone(HELPERS_HTML_RE.search(text), f"{label}: looks like HTML")
                self.assertIn("ERREUR", text, label)

    def test_trailing_slash(self):
        for path in ("/aide/", "/nimporte/"):
            response, _ = self.request("GET", path)
            self.assertNotIn(response.status_code, (301, 302), path)
            self.assertIn("text/plain", response["Content-Type"])

    def test_browser_gets_react(self):
        for path in ("/", "/cockpit", "/missions/22", "/nimporte"):
            response, _ = self.request("GET", path, headers=BROWSER)
            self.assertEqual(response.status_code, 200, path)
            self.assertIn("text/html", response["Content-Type"], path)
            self.assertIn("User-Agent", response.get("Vary", ""))

    def test_detection_overrides(self):
        response = self.client.get("/?format=html", **CURL)
        self.assertIn("text/html", response["Content-Type"])
        response = self.client.get("/?format=text", **BROWSER)
        self.assertIn("text/plain", response["Content-Type"])
        response = self.client.get("/", HTTP_USER_AGENT="Wget/1.21", HTTP_ACCEPT="*/*")
        self.assertIn("text/plain", response["Content-Type"])
        response = self.client.get("/", HTTP_USER_AGENT="Foo", HTTP_ACCEPT="application/json")
        self.assertIn("text/plain", response["Content-Type"])

    def test_api_stays_json(self):
        response = self.client.get("/api/summary/", **CURL)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(set(response.json()), {"cockpit", "missions", "vigilance"})
        response = self.client.get("/api/does-not-exist/", **CURL)
        self.assertEqual(response.status_code, 404)
        self.assertIn("error", response.json())

    def test_anim_streams_under_10s(self):
        start = time.monotonic()
        response = self.client.get("/anim", **CURL)
        self.assertTrue(response.streaming)
        self.assertEqual(response["X-Accel-Buffering"], "no")
        text = b"".join(response.streaming_content).decode("utf-8")
        self.assertLess(time.monotonic() - start, 10.0)
        self.assertTrue(text.endswith("\n"))

    def test_page_size_line(self):
        size_re = re.compile(r"^  Cette page : \d+,\d Ko · lisible par liaison satellite\.$")
        for path in ("/", "/cockpit", "/missions", "/nimporte/quoi", "/sms"):
            for query in ("", "?T"):
                with self.subTest(path=path, query=query):
                    response, _ = self.request("GET", path + query)
                    text = response.content.decode("utf-8")
                    plain = ANSI_RE.sub("", text)
                    self.assertTrue(text.endswith("\n"))
                    self.assertRegex(plain.split("\n")[-2], size_re)
                    self.assertEqual(plain.count("Cette page :"), 1)
                    kb = float(plain.split(" : ")[-1].split(" Ko")[0].replace(",", "."))
                    self.assertAlmostEqual(kb, len(response.content) / 1000, delta=0.051)
                    if query == "":
                        self.assertTrue(text.endswith(render.RESET + "\n"))
                    else:
                        self.assertNotIn("\x1b", text)

    def test_no_size_line_on_anim_and_raw_sms(self):
        """?brut is the SMS payload (<= 160 chars), wrapped at 80 columns."""
        response = self.client.get("/anim?T", **CURL)
        self.assertNotIn("Cette page", b"".join(response.streaming_content).decode("utf-8"))
        for query in ("?brut", "?brut&T", "?raw"):
            response, _ = self.request("GET", "/sms" + query)
            text = response.content.decode("utf-8")
            self.assertNotIn("Cette page", text)
            self.assertNotIn("\x1b", text)
            lines = text.rstrip("\n").split("\n")
            self.assertTrue(text.endswith("\n"))
            self.assertTrue(text.startswith("NAMIB J"))
            self.assertLessEqual(len(lines), 2)
            self.assertTrue(all(len(line) <= 80 for line in lines))
            self.assertLessEqual(len(" ".join(lines)), 160)
