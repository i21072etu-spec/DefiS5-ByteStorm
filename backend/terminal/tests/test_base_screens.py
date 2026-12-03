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
        self.assertEqual(len(base.PURPOSE), 3)
        positions = [text.index(line) for line in base.PURPOSE]
        self.assertEqual(positions, sorted(positions))
        self.assertIn("  NAMIB COCKPIT · Nuit de l'Info 2026", text)  # app name, plain text
        self.assertLess(text.index("NAMIB COCKPIT"), positions[0])
        self.assertIn("NAMIB COCKPIT", strip_ansi(base.home(summaries(), color=True,
                                                            base=LONG_BASE)))
        self.assertIn("2 alertes actives dont 1 danger", text)
        self.assertIn("dernier test 2/3 · 2 tests aujourd'hui", text)
        self.assertNotIn("(s)", text)
        self.assertIn("À FAIRE MAINTENANT  Acquitter l'alerte danger", text)
        self.assertIn(f"curl -sL {LONG_BASE}/cockpit/alertes", text)
        self.assertNotIn("Cette page", text)  # added once by terminal_route (test_routes)
        self.assertLessEqual(len(text.rstrip("\n").split("\n")), 39)  # 40 with the size line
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

    def test_home_one_line_per_route(self):
        text = base.home(summaries(), color=False, base="https://bytestorm.nuit2026.com")
        for path, desc in base.ROUTES:
            self.assertRegex(text, rf"curl -sL https://bytestorm.nuit2026.com{path} +{desc} │")

    def test_home_reason_word(self):
        s = summaries()
        s["cockpit"].update(temperature=52.0, status="danger", danger_alerts=0, active_alerts=0)
        text = base.home(s, color=False, base=LONG_BASE)
        self.assertIn("52.0 °C critique · aucune alerte active", text)
        s["cockpit"].update(temperature=46.0, status="warning")
        self.assertIn("46.0 °C élevée", base.home(s, color=False, base=LONG_BASE))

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
        err = base.error("x" * 300, 404, color=False, base=LONG_BASE)
        self.assertIn("ERREUR 404", err)
        self.assertIn(f"curl -sL {LONG_BASE}/aide", err)
        self.assertRegex(err, rf"curl -sL {LONG_BASE}/ +Accueil")
        self.assertIn(f"curl -sL {LONG_BASE}/cockpit/capteurs", text)

    def test_anim_frames(self):
        frames = list(base.anim_frames(color=True))
        self.assertLessEqual(sum(delay for _, delay in frames), 8.0)
        self.assertGreater(len(frames), 5)
        self.assertTrue(frames[0][0].startswith("\x1b[2J\x1b[H\x1b[?25l"))
        for text, _ in frames:
            self.assertTrue(text.startswith("\x1b[2J\x1b[H"))
            self.assertScreenOk(text, color=True, static=False)
        last = frames[-1][0]
        self.assertIn("\x1b[?25h", last)
        self.assertIn("Bonne mission", strip_ansi(last))
        self.assertTrue(last.endswith("\n"))

    def test_anim_without_color_is_one_static_screen(self):
        frames = list(base.anim_frames(color=False))
        self.assertEqual(len(frames), 1)
        self.assertScreenOk(frames[0][0], color=False)


class NextActionTests(TestCase):
    def calm(self):
        return {
            "cockpit": {"temperature": 30.0, "active_alerts": 0, "danger_alerts": 0, "status": "ok"},
            "missions": {"tasks_done": 7, "tasks_total": 7, "pack_ready": True},
            "vigilance": {"status": "ok", "last_score": 3, "last_total": 3, "tests_today": 1},
        }

    def test_a_danger_alert(self):
        s = self.calm()
        s["cockpit"].update(danger_alerts=1, active_alerts=1, status="danger")
        self.assertEqual(base._next_action(s), ("Acquitter l'alerte danger", "/cockpit/alertes"))

    def test_b_temperature(self):
        s = self.calm()
        s["cockpit"]["status"] = "danger"
        self.assertEqual(base._next_action(s), ("Se mettre à l'ombre et boire 50 cl", "/cockpit"))

    def test_c_vigilance_low(self):
        for level in ("danger", "fatigue"):
            s = self.calm()
            s["vigilance"]["status"] = level
            self.assertEqual(base._next_action(s), ("Refaire le test de vigilance", "/vigilance"))

    def test_d_no_test_today(self):
        s = self.calm()
        s["vigilance"] = {"status": "inconnu", "last_score": None, "last_total": None, "tests_today": 0}
        self.assertEqual(base._next_action(s), ("Passer le test de vigilance", "/vigilance"))

    def test_e_pack(self):
        s = self.calm()
        s["missions"]["pack_ready"] = False
        self.assertEqual(base._next_action(s), ("Compléter le paquetage", "/sortie"))

    def test_f_tasks(self):
        s = self.calm()
        s["missions"]["tasks_done"] = 4
        self.assertEqual(base._next_action(s), ("Valider les tâches (3 restantes)", "/missions"))
        s["missions"]["tasks_done"] = 6
        self.assertEqual(base._next_action(s)[0], "Valider les tâches (1 restante)")

    def test_g_nothing(self):
        self.assertEqual(base._next_action(self.calm()), ("Rien d'urgent", None))
        text = base.home(self.calm(), color=False, base=LONG_BASE)
        self.assertIn("Rien d'urgent", text)
