"""Owner: Mohamed (docs/roles/ROLE-database.md, task 9). Keep test_shapes green."""

from django.test import TestCase

from explorer.services import NotFound, missions
from explorer.tests.helpers import ShapeMixin


class MissionsShapeTests(ShapeMixin, TestCase):
    # TODO(Mohamed, task 9): call_command("seed_namib") in setUpTestData once it exists.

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
