"""Owner: Mohamed (docs/roles/ROLE-database.md, task 5). Contract: section 3.2.

Tasks of the day and excursion pack check. Plain dicts in and out, keys exactly
as in docs/fixtures/missions/*.
"""

from datetime import date

from django.utils import timezone

from explorer.models import PackItem, Task
from explorer.services import Invalid, NotFound

# Display order of task categories (the order of the subject, not alphabetical).
CATEGORY_ORDER = [c for c, _ in Task.CATEGORIES]


def _iso(dt):
    if dt is None:
        return None
    return timezone.localtime(dt).replace(microsecond=0).isoformat()


def _task(t: Task, notes: bool = False) -> dict:
    out = {
        "id": t.id,
        "title": t.title,
        "category": t.category,
        "scheduled_for": t.scheduled_for.isoformat(),
        "recurrence": t.recurrence,
        "done": t.done_at is not None,
        "done_at": _iso(t.done_at),
        "done_source": t.done_source,
    }
    if notes:
        out["notes"] = t.notes
    return out


def _item_ok(p: PackItem) -> bool:
    return p.present and (p.charge_pct is None or p.min_charge_pct is None
                          or p.charge_pct >= p.min_charge_pct)


def _item(p: PackItem) -> dict:
    return {
        "slug": p.slug,
        "name": p.name,
        "category": p.category,
        "required": p.required,
        "present": p.present,
        "charge_pct": p.charge_pct,
        "min_charge_pct": p.min_charge_pct,
        "ok": _item_ok(p),
        "updated_at": _iso(p.updated_at),
        "updated_source": p.updated_source,
    }


def _parse_day(day: str | None) -> date:
    if not day:
        return timezone.localdate()
    try:
        return date.fromisoformat(day.strip())
    except ValueError:
        raise Invalid("Date invalide (AAAA-MM-JJ)") from None


def _get(task_id: int) -> Task:
    try:
        return Task.objects.get(pk=task_id)
    except Task.DoesNotExist:
        raise NotFound("Tâche introuvable") from None


def _progress(day: date) -> dict:
    tasks = Task.objects.filter(scheduled_for=day)
    return {"done": tasks.filter(done_at__isnull=False).count(), "total": tasks.count()}


def list_tasks(day: str | None = None) -> dict:
    d = _parse_day(day)
    tasks = sorted(Task.objects.filter(scheduled_for=d),
                   key=lambda t: (CATEGORY_ORDER.index(t.category), t.id))
    return {
        "day": d.isoformat(),
        "done": sum(t.done_at is not None for t in tasks),
        "total": len(tasks),
        "tasks": [_task(t) for t in tasks],
    }


def get_task(task_id: int) -> dict:
    return _task(_get(task_id), notes=True)


def complete_task(task_id: int, done: bool, source: str) -> dict:
    t = _get(task_id)
    if done:
        t.done_at = timezone.now()
        t.done_source = source
    else:
        t.done_at = None
        t.done_source = ""
    t.save(update_fields=["done_at", "done_source"])
    return {"task": _task(t, notes=True), "progress": _progress(t.scheduled_for)}


def _pack(items: list[PackItem]) -> dict:
    required = [p for p in items if p.required]
    return {
        "ready": all(_item_ok(p) for p in required),
        "missing": [p.name for p in required if not p.present],
        "low_charge": [p.name for p in required if p.present and not _item_ok(p)],
    }


def pack_status() -> dict:
    items = list(PackItem.objects.all())
    pack = _pack(items)
    return {"ready": pack["ready"], "items": [_item(p) for p in items],
            "missing": pack["missing"], "low_charge": pack["low_charge"]}


def update_pack_item(slug: str, present: bool | None, charge_pct: int | None,
                     source: str) -> dict:
    items = list(PackItem.objects.all())
    item = next((p for p in items if p.slug == slug), None)
    if item is None:
        raise NotFound(f"Objet inconnu. Objets : {', '.join(p.slug for p in items)}")
    if charge_pct is not None:
        if not 0 <= charge_pct <= 100:
            raise Invalid("La charge doit être entre 0 et 100")
        if item.min_charge_pct is None and item.charge_pct is None:
            raise Invalid(f"« {item.name} » n'a pas de batterie")
        item.charge_pct = charge_pct
    if present is not None:
        item.present = present
    item.updated_source = source
    item.save()  # auto_now refreshes updated_at
    return {"updated": _item(item), **_pack(items)}


def summary() -> dict:
    progress = _progress(timezone.localdate())
    return {
        "tasks_done": progress["done"],
        "tasks_total": progress["total"],
        "pack_ready": _pack(list(PackItem.objects.all()))["ready"],
    }
