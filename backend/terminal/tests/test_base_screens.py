"""Owner: Person C (docs/roles/ROLE-front-flair.md, task 8)."""

from unittest import TestCase

from terminal.render import strip_ansi
from terminal.screens import base
from terminal.tests.helpers import LONG_BASE, ScreenAssertions, load_fixture


def summaries():
    return {m: load_fixture(m, "summary") for m in ("cockpit", "missions", "vigilance")}


class BaseScreenTests(ScreenAssertions, TestCase):
    def test_home(self):
        for color in (True, False):
            self.assertScreenOk(base.home(summaries(), color=color, base=LONG_BASE), color=color)

    def test_home_content(self):
        text = base.home(summaries(), color=False, base=LONG_BASE)
        for line in base.PURPOSE:
            self.assertIn(line, text)
        for name in ("COCKPIT", "MISSIONS", "VIGILANCE"):
            self.assertIn(f"  {name}", text)
        for path, _ in base.ROUTES:
            self.assertIn(f"curl -sL {LONG_BASE}{path}", text)
        self.assertIn("[DANGER]", text)

    def test_home_unknown_vigilance(self):
        s = summaries()
        s["vigilance"] = {"status": "inconnu", "last_score": None, "last_total": None, "tests_today": 0}
        s["cockpit"]["temperature"] = None
        text = base.home(s, color=True, base="http://localhost:8000")
        self.assertScreenOk(text, color=True)
        self.assertIn("aucun test", strip_ansi(text))

    def test_help_and_error(self):
        for color in (True, False):
            self.assertScreenOk(base.help(color=color, base=LONG_BASE), color=color)
            self.assertScreenOk(base.error("Page introuvable", 404, color=color, base=LONG_BASE),
                                color=color)
        text = base.help(color=False, base=LONG_BASE)
        self.assertNotIn("…", text)
        for data, path, _ in base.ACTIONS:
            self.assertIn(f"curl {data}", text)
            self.assertIn(f"{LONG_BASE}{path}\n", text)
        short = base.help(color=False, base="http://localhost:8000")
        self.assertIn('curl -d "fait=1" http://localhost:8000/missions/22\n', short)
        self.assertIn("ERREUR 404", base.error("x" * 300, 404, color=False, base=LONG_BASE))
