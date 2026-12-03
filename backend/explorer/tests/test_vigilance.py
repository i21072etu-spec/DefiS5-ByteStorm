"""Owner: Person C (docs/roles/ROLE-front-flair.md, task 8). Keep test_shapes green."""

from io import StringIO
from unittest import mock

from django.core.management import call_command
from django.test import TestCase

from explorer.models import Alert, VigilanceQuestion, VigilanceTest
from explorer.services import Invalid, vigilance
from explorer.tests.helpers import ShapeMixin


def answers_for(test, wrong=0):
    """Correct letters for `test`, with the first `wrong` answers made wrong."""
    ids = [int(i) for i in test["test_id"].split("-")]
    letters = [VigilanceQuestion.objects.get(pk=i).correct_letter for i in ids]
    for n in range(wrong):
        letters[n] = {"a": "b", "b": "c", "c": "a"}[letters[n]]
    return ",".join(letters)


class VigilanceTestCase(ShapeMixin, TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_namib", stdout=StringIO())


class VigilanceShapeTests(VigilanceTestCase):
    def test_shapes(self):
        test = vigilance.get_test()
        self.assertSameShape(test, "vigilance", "get_test")
        self.assertSameShape(vigilance.submit_test(answers_for(test, 1), test["test_id"], "terminal"),
                             "vigilance", "submit_test")
        self.assertSameShape(vigilance.hq_report(), "vigilance", "hq_report")
        self.assertSameShape(vigilance.summary(), "vigilance", "summary")

    def test_malformed_answers(self):
        for bad in ("b,z", "a,b", "a,b,c,a", "", "1,2,3"):
            with self.assertRaises(Invalid):
                vigilance.submit_test(bad, None, "web")
        with self.assertRaises(Invalid):
            vigilance.submit_test("a,b,c", "9999-1-2", "web")
        with self.assertRaises(Invalid):
            vigilance.submit_test("a,b,c", "abc", "web")


class VigilanceSlotTests(VigilanceTestCase):
    def test_same_slot_same_test(self):
        with mock.patch("explorer.services.vigilance.time.time", return_value=900 * 5000 + 10):
            first = vigilance.get_test()
        with mock.patch("explorer.services.vigilance.time.time", return_value=900 * 5000 + 890):
            second = vigilance.get_test()
        self.assertEqual(first["test_id"], second["test_id"])
        kinds = [q["kind"] for q in first["questions"]]
        self.assertEqual(kinds, ["attention", "calcul", "logique"])

    def test_post_without_test_id_uses_current_slot(self):
        test = vigilance.get_test()
        res = vigilance.submit_test(answers_for(test).upper().replace(",", " , "), None, "terminal")
        self.assertEqual(res["test_id"], test["test_id"])
        self.assertEqual(res["score"], 3)


class VigilanceScoringTests(VigilanceTestCase):
    def test_levels_and_alerts(self):
        test = vigilance.get_test()
        expected = {0: ("ok", None), 1: ("fatigue", "warning"), 2: ("danger", "danger"),
                    3: ("danger", "danger")}
        for wrong, (level, alert_level) in expected.items():
            before = Alert.objects.filter(kind="vigilance").count()
            res = vigilance.submit_test(answers_for(test, wrong), test["test_id"], "terminal")
            self.assertEqual((res["score"], res["level"]), (3 - wrong, level))
            self.assertEqual(sum(not d["ok"] for d in res["details"]), wrong)
            if alert_level:
                self.assertEqual(res["alert"]["level"], alert_level)
                self.assertEqual(Alert.objects.filter(kind="vigilance").count(), before + 1)
            else:
                self.assertIsNone(res["alert"])

    def test_report_and_summary_follow_last_test(self):
        test = vigilance.get_test()
        vigilance.submit_test(answers_for(test, 2), test["test_id"], "terminal")
        report = vigilance.hq_report()
        self.assertEqual(report["status"], "danger")
        self.assertEqual(report["last_test"]["source"], "terminal")
        self.assertLessEqual(len(report["history"]), 10)
        self.assertGreaterEqual(report["cockpit"]["danger_alerts"], 1)
        s = vigilance.summary()
        self.assertEqual((s["status"], s["last_score"]), ("danger", 1))

    def test_summary_without_tests(self):
        VigilanceTest.objects.all().delete()
        self.assertEqual(vigilance.summary(),
                         {"status": "inconnu", "last_score": None, "last_total": None, "tests_today": 0})
        self.assertIsNone(vigilance.hq_report()["last_test"])


class VigilanceApiTests(VigilanceTestCase):
    def test_api(self):
        test = self.client.get("/api/vigilance/").json()
        res = self.client.post("/api/vigilance/", {"test_id": test["test_id"], "reponses": answers_for(test)},
                               content_type="application/json")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["level"], "ok")
        bad = self.client.post("/api/vigilance/", {"reponses": "zz"}, content_type="application/json")
        self.assertEqual(bad.status_code, 400)
        self.assertIn("error", bad.json())
        qg = self.client.get("/api/qg/").json()
        self.assertEqual(qg["history"][0]["source"], "web")
