"""Owner: Mohamed (docs/roles/ROLE-database.md, task 9). Keep test_shapes green."""

from io import StringIO

from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone

from explorer.services import Invalid, NotFound, missions
from explorer.tests.helpers import ShapeMixin


class SeededTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_namib", stdout=StringIO())


class MissionsShapeTests(ShapeMixin, SeededTestCase):
    def test_shapes(self):
        self.assertSameShape(missions.list_tasks(), "missions", "list_tasks")
        self.assertSameShape(missions.get_task(22), "missions", "get_task")
        self.assertSameShape(missions.complete_task(22, True, "terminal"), "missions", "complete_task")
        self.assertSameShape(missions.pack_status(), "missions", "pack_status")
        self.assertSameShape(missions.update_pack_item("telephone", None, 95, "terminal"),
                             "missions", "update_pack_item")
        self.assertSameShape(missions.summary(), "missions", "summary")

    def test_unknown_task(self):
        with self.assertRaises(NotFound):
            missions.get_task(99999)
        with self.assertRaises(NotFound):
            missions.complete_task(99999, True, "web")


class MissionsTaskTests(SeededTestCase):
    def test_seed_story(self):
        data = missions.list_tasks()
        self.assertEqual(data["day"], timezone.localdate().isoformat())
        self.assertEqual((data["done"], data["total"]), (2, 7))
        self.assertEqual([t["category"] for t in data["tasks"]][:2], ["sante", "sante"])
        self.assertEqual(missions.summary(), {"tasks_done": 2, "tasks_total": 7, "pack_ready": False})

    def test_complete_then_undo(self):
        res = missions.complete_task(22, True, "terminal")
        self.assertTrue(res["task"]["done"])
        self.assertEqual(res["task"]["done_source"], "terminal")
        self.assertIsNotNone(res["task"]["done_at"])
        self.assertEqual(res["progress"], {"done": 3, "total": 7})

        res = missions.complete_task(22, False, "web")
        self.assertFalse(res["task"]["done"])
        self.assertIsNone(res["task"]["done_at"])
        self.assertEqual(res["task"]["done_source"], "")
        self.assertEqual(res["progress"], {"done": 2, "total": 7})

    def test_days(self):
        tomorrow = (timezone.localdate() + timezone.timedelta(days=1)).isoformat()
        self.assertEqual(missions.list_tasks(tomorrow)["total"], 5)
        self.assertEqual(missions.list_tasks("2000-01-01")["tasks"], [])
        for bad in ("hier", "2026-13-01", "04/12/2026"):
            with self.assertRaises(Invalid):
                missions.list_tasks(bad)


class MissionsPackTests(SeededTestCase):
    def test_seed_pack(self):
        status = missions.pack_status()
        self.assertFalse(status["ready"])
        self.assertEqual(status["missing"], ["Trousse de secours"])
        self.assertEqual(status["low_charge"], ["Téléphone satellite"])
        self.assertEqual(len(status["items"]), 8)

    def test_ready_flips(self):
        res = missions.update_pack_item("telephone", None, 95, "terminal")
        self.assertTrue(res["updated"]["ok"])
        self.assertEqual(res["updated"]["updated_source"], "terminal")
        self.assertFalse(res["ready"])
        res = missions.update_pack_item("trousse", True, None, "web")
        self.assertTrue(res["ready"])
        self.assertEqual((res["missing"], res["low_charge"]), ([], []))
        self.assertTrue(missions.summary()["pack_ready"])

    def test_only_given_fields_change(self):
        missions.update_pack_item("radio-sat", False, None, "web")
        item = next(i for i in missions.pack_status()["items"] if i["slug"] == "radio-sat")
        self.assertEqual((item["present"], item["charge_pct"]), (False, 90))

    def test_errors(self):
        with self.assertRaises(NotFound) as ctx:
            missions.update_pack_item("parapluie", True, None, "web")
        self.assertIn("radio-sat", str(ctx.exception))
        for charge in (-1, 101):
            with self.assertRaises(Invalid):
                missions.update_pack_item("telephone", None, charge, "web")
        with self.assertRaises(Invalid):
            missions.update_pack_item("eau", None, 50, "web")  # not a device


class MissionsApiTests(SeededTestCase):
    def test_api(self):
        self.assertEqual(self.client.get("/api/missions/").json()["total"], 7)
        self.assertEqual(self.client.get("/api/missions/?day=x").status_code, 400)
        self.assertEqual(self.client.get("/api/missions/999/").status_code, 404)
        r = self.client.post("/api/missions/22/", {"fait": True}, content_type="application/json")
        self.assertEqual(r.json()["task"]["done_source"], "web")
        r = self.client.post("/api/sortie/", {"item": "telephone", "charge": 95},
                             content_type="application/json")
        self.assertTrue(r.json()["updated"]["ok"])
        r = self.client.post("/api/sortie/", {"item": "telephone", "charge": 150},
                             content_type="application/json")
        self.assertEqual(r.status_code, 400)
