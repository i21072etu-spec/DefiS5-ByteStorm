"""Owner: Mohamed (docs/roles/ROLE-database.md, task 5). Contract: section 3.2.

Skeleton: returns docs/fixtures/missions/*. Replace each body with real queries,
keeping signatures and keys identical.
"""

from explorer.services import Invalid, NotFound, fixture


def list_tasks(day: str | None = None) -> dict:
    # TODO(Mohamed, task 5)
    return fixture("missions", "list_tasks")


def get_task(task_id: int) -> dict:
    # TODO(Mohamed, task 5)
    if task_id not in {t["id"] for t in fixture("missions", "list_tasks")["tasks"]}:
        raise NotFound("Tâche introuvable")
    return fixture("missions", "get_task")


def complete_task(task_id: int, done: bool, source: str) -> dict:
    # TODO(Mohamed, task 5)
    get_task(task_id)
    return fixture("missions", "complete_task")


def pack_status() -> dict:
    # TODO(Mohamed, task 5)
    return fixture("missions", "pack_status")


def update_pack_item(slug: str, present: bool | None, charge_pct: int | None,
                     source: str) -> dict:
    # TODO(Mohamed, task 5)
    slugs = [item["slug"] for item in fixture("missions", "pack_status")["items"]]
    if slug not in slugs:
        raise NotFound(f"Objet inconnu. Objets : {', '.join(slugs)}")
    if charge_pct is not None and not 0 <= charge_pct <= 100:
        raise Invalid("La charge doit être entre 0 et 100")
    return fixture("missions", "update_pack_item")


def summary() -> dict:
    # TODO(Mohamed, task 5)
    return fixture("missions", "summary")
