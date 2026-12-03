"""Owner: Person C (docs/roles/ROLE-front-flair.md, task 1)."""

from unittest import TestCase

from terminal import render as r
from terminal.tests.helpers import LONG_BASE, ScreenAssertions


class PaintTests(TestCase):
    def test_paint_codes(self):
        self.assertEqual(r.paint("x", "bold", "cyan"), "\x1b[1;36mx\x1b[0m")

    def test_paint_without_color(self):
        self.assertEqual(r.paint("x", "bold", "red", color=False), "x")

    def test_visible_len_ignores_ansi(self):
        self.assertEqual(r.visible_len(r.paint("été", "red")), 3)
        self.assertEqual(r.strip_ansi(r.paint("abc", "gray")), "abc")


class LayoutTests(TestCase):
    def test_pad(self):
        s = r.paint("ab", "red")
        self.assertEqual(r.visible_len(r.pad(s, 5)), 5)
        self.assertEqual(r.pad("ab", 5, "right"), "   ab")
        self.assertEqual(r.pad("ab", 6, "center"), "  ab  ")
        self.assertEqual(r.pad("abcdef", 3), "abcdef")

    def test_wrap(self):
        lines = r.wrap("mot " * 40, 20)
        self.assertTrue(all(len(line) <= 20 for line in lines))
        self.assertEqual(r.wrap("a\n\nb"), ["a", "", "b"])

    def test_bar(self):
        self.assertEqual(r.bar(5, 10, 10), "█████░░░░░")
        self.assertEqual(r.bar(1, 0, 4), "░░░░")
        self.assertEqual(r.bar(20, 10, 4), "████")


class BlockTests(TestCase):
    def test_box_width(self):
        for color in (True, False):
            lines = r.box("Titre", ["court", "x" * 200, r.paint("é" * 100, "red")], color=color)
            self.assertEqual({r.visible_len(line) for line in lines}, {80})
            lines = r.box("T" * 200, [], color=color, width=40)
            self.assertEqual({r.visible_len(line) for line in lines}, {40})

    def test_table_fits(self):
        rows = [["1", "x" * 100, "ok"], ["2", "court", "danger"]]
        lines = r.table(["N", "Titre", "État"], rows, color=True)
        self.assertTrue(all(r.visible_len(line) <= 80 for line in lines))
        self.assertIn("…", r.strip_ansi(lines[2]))

    def test_status_badge(self):
        self.assertEqual(r.status_badge("ok", color=False), "[ OK ]")
        self.assertEqual(r.status_badge("fatigue", color=False), "[ATTENTION]")
        self.assertEqual(r.status_badge("danger", color=False), "[DANGER]")
        self.assertEqual(r.status_badge("inconnu", color=False), "[ ? ]")
        self.assertIn("\x1b[31", r.status_badge("danger", color=True))

    def test_footer(self):
        cmds = [("/cockpit", "Tableau de bord"), ("/missions/22", "x" * 60)]
        for color in (True, False):
            lines = r.footer(cmds, color=color, base=LONG_BASE)
            self.assertTrue(all(r.visible_len(line) <= 80 for line in lines))
            self.assertIn(f"curl -sL {LONG_BASE}/cockpit", r.strip_ansi(lines[1]))
            self.assertEqual(len(lines), 5)
            self.assertEqual(len(r.footer(cmds[:1], color=color, base="https://a.io")), 2)


class Fit80Tests(ScreenAssertions, TestCase):
    def test_truncates_and_ends(self):
        for color in (True, False):
            text = r.fit80([r.paint("y" * 120, "green", color=color), "ok\nsuite"])
            self.assertScreenOk(text, color=color)
            self.assertEqual(r.strip_ansi(text).split("\n")[:3], ["y" * 80, "ok", "suite"])

    def test_reset_only_with_color(self):
        self.assertTrue(r.fit80([r.paint("a", "red")]).endswith("\x1b[0m\n"))
        self.assertEqual(r.fit80(["a"]), "a\n")


class StandardTests(TestCase):
    def test_header(self):
        for color in (True, False):
            lines = r.header("COCKPIT", "relevé 06:00", color=color)
            self.assertEqual(len(lines), 2)
            self.assertEqual(lines[1], "")
            plain = r.strip_ansi(lines[0])
            self.assertEqual(len(plain), 80)
            self.assertTrue(plain.startswith("NAMIB · COCKPIT"))
            self.assertTrue(plain.endswith("relevé 06:00"))
            long = r.strip_ansi(r.header("T" * 70, "x" * 20, color=color)[0])
            self.assertEqual(long, "NAMIB · " + "T" * 70)
        self.assertIn("\x1b[1;36m", r.header("X", color=True)[0])
        self.assertEqual(r.header("X", color=False)[0], "NAMIB · X")

    def test_plural(self):
        self.assertEqual(r.plural(1, "alerte active", "alertes actives"), "1 alerte active")
        self.assertEqual(r.plural(2, "alerte active", "alertes actives"), "2 alertes actives")
        self.assertEqual(r.plural(0, "tâche", "tâches"), "0 tâche")

    def test_verdict(self):
        for color in (True, False):
            lines = r.verdict("✔  TÂCHE VALIDÉE", "green", color=color)
            self.assertEqual(len(lines), 3)
            self.assertIn("✔  TÂCHE VALIDÉE", r.strip_ansi(lines[1]))
            self.assertEqual(len({r.visible_len(line) for line in lines}), 1)
        self.assertNotIn("\x1b", "".join(r.verdict("X", "red", color=False)))

    def test_fit80_strips_trailing_spaces(self):
        self.assertEqual(r.fit80(["a   ", "b"]), "a\nb\n")
        text = r.fit80([r.paint("ab   ", "gray") + "  "])
        self.assertFalse(any(line.endswith(" ") for line in r.strip_ansi(text).split("\n")))
        self.assertTrue(text.endswith("\x1b[0m\n"))


class AsciiTests(TestCase):
    def test_box_and_symbols(self):
        self.assertEqual(r.to_ascii("┌─┐│└┘├┤┬┴┼"), "+-+|+++++++")
        self.assertEqual(r.to_ascii("█▓▒░▁▂▃▄▅▆▇"), "#==.____===")
        self.assertEqual(r.to_ascii("✔✘●○▲▼•·≈…"), "vx*o^v*.~.")

    def test_accents_stay_others_become_question_mark(self):
        self.assertEqual(r.to_ascii("été à ç ù œ É"), "été à ç ù œ É")
        self.assertEqual(r.to_ascii("a☀b"), "a?b")

    def test_escape_codes_untouched(self):
        text = r.paint("│ ok ✔", "green")
        self.assertEqual(r.to_ascii(text), "\x1b[32m| ok v\x1b[0m")

    def test_arrow_only_widens_when_it_fits(self):
        self.assertEqual(r.to_ascii("a → b"), "a -> b")
        self.assertEqual(r.to_ascii("x" * 79 + "→"), "x" * 79 + ">")
        self.assertEqual(r.to_ascii("x" * 78 + "→\ny →"), "x" * 78 + "->\ny ->")

    def test_screen_width_kept(self):
        lines = r.box("TITRE ✔", ["a · b", "c…"], color=True)
        out = r.to_ascii("\n".join(lines)).split("\n")
        self.assertEqual([r.visible_len(x) for x in out], [r.visible_len(x) for x in lines])
