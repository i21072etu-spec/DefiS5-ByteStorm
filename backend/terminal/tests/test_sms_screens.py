"""/sms screen and message: at most 160 characters (Iridium SMS)."""

from unittest import TestCase

from terminal.screens import sms as scr
from terminal.tests.helpers import LONG_BASE, ScreenAssertions, load_fixture


def data():
    c, m = load_fixture("cockpit", "summary"), load_fixture("missions", "summary")
    v, hq = load_fixture("vigilance", "summary"), load_fixture("vigilance", "hq_report")
    pack = load_fixture("missions", "pack_status")
    alerts = [a for a in load_fixture("cockpit", "list_alerts")
              if not a["acknowledged"] and a["level"] in ("danger", "warning")]
    return {
        "day": hq["explorer"]["day"], "days_total": hq["explorer"]["days_total"],
        "temperature": c["temperature"], "status": c["status"],
        "alerts": [{"level": a["level"], "kind": a["kind"]} for a in alerts],
        "tasks_done": m["tasks_done"], "tasks_total": m["tasks_total"],
        "pack_ready": pack["ready"], "pack_issue": (pack["missing"] + pack["low_charge"])[0],
        "vig_score": v["last_score"], "vig_total": v["last_total"], "vig_status": v["status"],
        "time": "06:05",
    }


class SmsTests(ScreenAssertions, TestCase):
    def test_fixture_message(self):
        text = scr.message(data())
        self.assertEqual(text, "NAMIB J17/121 47.2°C DANGER | ALERTES 2: serpent,chaleur | "
                               "TACHES 2/7 | SAC KO Trousse | VIGIL 2/3 FATIGUE | 06:05")
        self.assertLessEqual(len(text), 160)

    def test_worst_case(self):
        d = data()
        d["alerts"] = [{"level": "danger", "kind": f"genre{n}" * 8} for n in range(20)]
        d["pack_issue"] = "Supercalifragilisticexpialidocious" * 4
        text = scr.message(d)
        self.assertLessEqual(len(text), 160)
        self.assertIn("ALERTES 20 |", text)  # optional parts dropped first
        d.update(day=10 ** 60, days_total=10 ** 60, tasks_done=10 ** 30, tasks_total=10 ** 30)
        text = scr.message(d)
        self.assertEqual(len(text), 160)
        self.assertTrue(text.endswith("…"))

    def test_calm_and_unknown(self):
        d = data()
        d.update(alerts=[], pack_ready=True, pack_issue=None, temperature=None,
                 vig_score=None, vig_total=None, vig_status="inconnu", status="ok")
        self.assertEqual(scr.message(d), "NAMIB J17/121 --°C OK | ALERTES 0 | TACHES 2/7 | "
                                         "SAC OK | VIGIL --/-- INCONNU | 06:05")

    def test_screen(self):
        for color in (True, False):
            text = scr.sms(data(), color=color, base=LONG_BASE)
            self.assertScreenOk(text, color=color)
        text = scr.sms(data(), color=False, base=LONG_BASE)
        self.assertIn("NAMIB · SMS SATELLITE", text)
        self.assertIn(f"{len(scr.message(data()))}/160 caractères", text)
        self.assertIn(f'curl -sL "{LONG_BASE}/sms?brut"', text)
        self.assertNotIn("\n\n\n", text)
