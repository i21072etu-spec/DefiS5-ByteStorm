"""Owner: Person C (docs/roles/ROLE-front-flair.md, task 8). See helpers.py for the pattern."""

from unittest import TestCase

from terminal.render import strip_ansi
from terminal.screens import vigilance as scr
from terminal.tests.helpers import LONG_BASE, ScreenAssertions, load_fixture


class VigilanceScreenTests(ScreenAssertions, TestCase):
    def screens(self, color):
        result_ok = load_fixture("vigilance", "submit_test")
        result_ok.update(level="ok", score=3, alert=None)
        result_danger = load_fixture("vigilance", "submit_test")
        result_danger["level"] = "danger"
        report_empty = load_fixture("vigilance", "hq_report")
        report_empty.update(history=[], last_test=None, status="inconnu")
        return [
            scr.test(load_fixture("vigilance", "get_test"), color=color, base=LONG_BASE),
            scr.test_result(load_fixture("vigilance", "submit_test"), color=color, base=LONG_BASE),
            scr.test_result(result_ok, color=color, base=LONG_BASE),
            scr.test_result(result_danger, color=color, base=LONG_BASE),
            scr.hq(load_fixture("vigilance", "hq_report"), color=color, base=LONG_BASE),
            scr.hq(report_empty, color=color, base=LONG_BASE),
        ]

    def test_all_screens(self):
        for color in (True, False):
            for text in self.screens(color):
                self.assertScreenOk(text, color=color)
                self.assertNotIn("…", strip_ansi(text).replace("Chargement…", ""))

    def test_content(self):
        t = scr.test(load_fixture("vigilance", "get_test"), color=False, base="http://x.io")
        self.assertIn('curl -d "reponses=?,?,?&test=4-9-2" http://x.io/vigilance', t)
        self.assertEqual(t.count("Question "), 3)
        r = scr.test_result(load_fixture("vigilance", "submit_test"), color=False, base="http://x.io")
        self.assertIn("FATIGUE", r)
        self.assertIn("bonne réponse : b", r)
        self.assertIn("Rapport transmis au QG", r)
        self.assertIn('curl -d "ack=1" http://x.io/cockpit/alertes/14', r)
        h = scr.hq(load_fixture("vigilance", "hq_report"), color=False, base="http://x.io")
        self.assertIn("STAR COMMAND", h)
        self.assertIn("17/121", h)
        self.assertIn("via terminal", h)

    def test_standard(self):
        h = scr.hq(load_fixture("vigilance", "hq_report"), color=False, base="http://x.io")
        self.assertTrue(h.startswith("NAMIB · RAPPORT AU QG"))
        self.assertIn("2 alertes actives dont 1 danger", h)
        self.assertIn("  VIGILANCE  [ATTENTION]  dernier test 2/3 le 04/12 06:05 · via terminal", h)
        self.assertIn("site web", h)
        self.assertNotIn("(s)", h)
        self.assertNotIn("\x1b[35", scr.hq(load_fixture("vigilance", "hq_report"), color=True,
                                            base="http://x.io"))
        r = scr.test_result(load_fixture("vigilance", "submit_test"), color=False, base="http://x.io")
        self.assertPostHeader(r, "submit_test")
        t = scr.test(load_fixture("vigilance", "get_test"), color=False, base="http://x.io")
        self.assertTrue(t.startswith("NAMIB · TEST DE VIGILANCE"))
