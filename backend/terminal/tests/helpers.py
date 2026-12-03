"""Shared test helpers for terminal screens (everyone may use, change only by agreement).

Usage in a screen test:
    data = load_fixture("missions", "list_tasks")
    for color in (True, False):
        text = screens.tasks(data, color=color, base=LONG_BASE)
        self.assertScreenOk(text, color=color)
"""

import copy
import json
import re
from functools import cache
from pathlib import Path

FIXTURES_DIR = Path(__file__).resolve().parents[3] / "docs" / "fixtures"
ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
HTML_RE = re.compile(r"<[A-Za-z!/]")
CURSOR_RE = re.compile(r"\x1b\[(\d*[A-DHJK]|\?25[hl]|\d+;\d+H)")
LONG_BASE = "https://bytestorm-nuit-info-2026.up.railway.app"


@cache
def _load(module, name):
    with open(FIXTURES_DIR / module / f"{name}.json", encoding="utf-8") as f:
        return json.load(f)


def load_fixture(module, name):
    return copy.deepcopy(_load(module, name))


def too_wide_lines(text, width=80):
    return [line for line in text.split("\n") if len(ANSI_RE.sub("", line)) > width]


class ScreenAssertions:
    def assertPostHeader(self, text, label=""):
        """POST result: shared page header first, then the verdict block within 3 lines."""
        lines = ANSI_RE.sub("", text).split("\n")
        self.assertTrue(lines[0].startswith("NAMIB ·"), label)
        self.assertTrue(any(line.startswith("█") for line in lines[1:4]), label)

    def assertScreenOk(self, text, *, color, static=True):
        self.assertIsInstance(text, str)
        self.assertTrue(text.endswith("\n"), "screen must end with a newline")
        self.assertEqual(too_wide_lines(text), [], "lines wider than 80 columns")
        self.assertIsNone(HTML_RE.search(text), "looks like HTML")
        if not color:
            self.assertNotIn("\x1b", text, "colour codes with color=False")
        if static:
            self.assertIsNone(CURSOR_RE.search(text), "cursor codes in a static screen")
