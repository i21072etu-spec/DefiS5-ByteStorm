"""Owner: Mohamed (docs/roles/ROLE-database.md, task 9). See helpers.py for the pattern."""

from unittest import TestCase

from terminal import render
from terminal.screens import missions as scr
from terminal.tests.helpers import LONG_BASE, ScreenAssertions, load_fixture

SHORT_BASE = "http://localhost:8000"


def _variants():
    """Fixtures plus edge cases: done/undone, ready/not ready, empty day, long titles."""
    tasks = load_fixture("missions", "list_tasks")
    empty = {**tasks, "done": 0, "total": 0, "tasks": []}
    long_tasks = load_fixture("missions", "list_tasks")
    for t in long_tasks["tasks"]:
        t.update(title="Titre très long " * 6, done=True, done_source="terminal",
                 done_at="2026-12-04T06:02:00+02:00")
    detail = load_fixture("missions", "get_task")
    detail_done = {**load_fixture("missions", "complete_task")["task"], "title": "É" * 80,
                   "notes": "Consigne très longue. " * 20}
    done = load_fixture("missions", "complete_task")
    undone = load_fixture("missions", "complete_task")
    undone["task"].update(done=False, done_at=None, done_source="")
    pack = load_fixture("missions", "pack_status")
    ready = {**load_fixture("missions", "pack_status"), "ready": True, "missing": [],
             "low_charge": []}
    for item in ready["items"]:
        item["updated_source"] = "terminal"
    updated = load_fixture("missions", "update_pack_item")
    many = {**updated, "missing": [i["name"] for i in pack["items"]],
            "low_charge": [i["name"] for i in pack["items"]]}
    return [
        (scr.tasks, tasks), (scr.tasks, empty), (scr.tasks, long_tasks),
        (scr.task_detail, detail), (scr.task_detail, detail_done),
        (scr.task_done, done), (scr.task_done, undone),
        (scr.pack, pack), (scr.pack, ready),
        (scr.pack_updated, updated), (scr.pack_updated, many),
    ]


class MissionsScreenTests(ScreenAssertions, TestCase):
    def setUp(self):
        try:
            render.pad("", 1)
        except NotImplementedError:
            self.skipTest("terminal/render.py (Person C) not merged yet")

    def test_all_screens(self):
        for screen, data in _variants():
            for base in (SHORT_BASE, LONG_BASE):
                for color in (True, False):
                    with self.subTest(screen=screen.__name__, base=base, color=color):
                        self.assertScreenOk(screen(data, color=color, base=base), color=color)

    def test_content(self):
        text = scr.tasks(load_fixture("missions", "list_tasks"), color=False, base=SHORT_BASE)
        self.assertIn("MISSIONS DU 04/12/2026", text)
        self.assertIn("via terminal", text)
        self.assertIn(f'curl -d "fait=1" {SHORT_BASE}/missions/22', text)

        text = scr.task_done(load_fixture("missions", "complete_task"), color=False, base=SHORT_BASE)
        self.assertIn("TÂCHE VALIDÉE", text)
        self.assertIn("3/7", text)

        text = scr.pack(load_fixture("missions", "pack_status"), color=False, base=SHORT_BASE)
        self.assertIn("SORTIE DÉCONSEILLÉE", text)
        self.assertIn("Trousse de secours", text)
        self.assertIn("✘", text)

        text = scr.pack_updated(load_fixture("missions", "update_pack_item"), color=False,
                                base=SHORT_BASE)
        self.assertIn("95 %", text)
