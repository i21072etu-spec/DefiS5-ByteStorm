"""Owner: Person C (docs/roles/ROLE-front-flair.md, task 8)."""

from unittest import TestCase

from terminal.screens import base
from terminal.tests.helpers import LONG_BASE, ScreenAssertions, load_fixture


class BaseScreenTests(ScreenAssertions, TestCase):
    def test_home(self):
        summaries = {m: load_fixture(m, "summary") for m in ("cockpit", "missions", "vigilance")}
        for color in (True, False):
            self.assertScreenOk(base.home(summaries, color=color, base=LONG_BASE), color=color)

    def test_help_and_error(self):
        for color in (True, False):
            self.assertScreenOk(base.help(color=color, base=LONG_BASE), color=color)
            self.assertScreenOk(base.error("Page introuvable", 404, color=color, base=LONG_BASE),
                                color=color)
