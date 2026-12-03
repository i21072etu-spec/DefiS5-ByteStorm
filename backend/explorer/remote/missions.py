"""Missions adapter: same functions and shapes as explorer.services.missions, data from
the principal app (GET taches/, sorties/; POST taches/<id>/realiser/,
sorties/<id>/verifier/; PATCH items-sortie/<id>/, equipements/<id>/).

Principal tasks are recurring (every N hours) with a due status; "done" for today means
"up to date" (statut ok or bientot). The pack is the check-list of the current outing
(latest sortie not terminee).
"""

import math

from django.utils import timezone

from explorer.remote import client
from explorer.remote.common import iso, local_day, now_iso
from explorer.services import Invalid, NotFound
from explorer.services import missions as local

CATEGORY_ORDER = local.CATEGORY_ORDER
TASK_CATEGORIES = {"sante": "sante", "maintenance": "maintenance", "survie": "securite",
                   "camp": "camp", "science": "sante"}
PACK_CATEGORIES = {"communication": "communication", "eau": "eau", "vivres": "vivres",
                   "securite": "securite", "sante": "securite", "technique": "technique",
                   "bivouac": "technique"}
UP_TO_DATE = ("ok", "bientot")
BATTERY_PROBLEMS = ("batterie", "autonomie_max")
AUTONOMY_MARGIN = 1.5  # principal api/services.py MARGE_AUTONOMIE

# The principal app has no "source" field: the origin goes into the realisation comment.
COMMENT = "via {source}"


# ---------------------------------------------------------------- tasks

def _done_on(t: dict, day) -> tuple[bool, str | None, str]:
    """(done, done_at, done_source) of principal task `t` for `day`."""
    realisations = t.get("realisations") or []
    if day == timezone.localdate():
        if t.get("statut") not in UP_TO_DATE or not t.get("derniere_realisation"):
            return False, None, ""
        last = realisations[0] if realisations else {}
        at = t["derniere_realisation"]
    else:
        last = next((r for r in realisations if local_day(r.get("realisee_le")) == day), None)
        if last is None:
            return False, None, ""
        at = last["realisee_le"]
    source = "terminal" if (last.get("commentaire") or "") == COMMENT.format(source="terminal") else "web"
    return True, iso(at), source


def _notes(t: dict) -> str:
    parts = []
    if (t.get("description") or "").strip():
        parts.append(t["description"].strip())
    steps = [s for s in t.get("etapes") or [] if str(s).strip()]
    if steps:
        parts.append("Étapes :\n" + "\n".join(f"{n}. {s}" for n, s in enumerate(steps, start=1)))
    freq = t.get("frequence_heures") or 0
    rhythm = f"toutes les {freq} h" if freq else "tâche ponctuelle"
    parts.append(f"Durée : {t.get('duree_minutes', 0)} min, {rhythm}.")
    return "\n".join(parts)


def _task(t: dict, day, notes: bool = False) -> dict:
    done, done_at, done_source = _done_on(t, day)
    out = {
        "id": t["id"],
        "title": t.get("titre", ""),
        "category": TASK_CATEGORIES.get(t.get("categorie"), "camp"),
        "scheduled_for": day.isoformat(),
        "recurrence": "once" if not t.get("frequence_heures") else "daily",
        "done": done,
        "done_at": done_at,
        "done_source": done_source,
    }
    if notes:
        out["notes"] = _notes(t)
    return out


def _sorted(tasks: list[dict]) -> list[dict]:
    return sorted(tasks, key=lambda t: (CATEGORY_ORDER.index(t["category"]), t["id"]))


def _get(task_id: int) -> dict:
    try:
        return client.get(f"taches/{int(task_id)}/")
    except NotFound:
        raise NotFound("Tâche introuvable") from None


def _progress(day) -> dict:
    tasks = [_task(t, day) for t in client.get("taches/") or []]
    return {"done": sum(t["done"] for t in tasks), "total": len(tasks)}


def list_tasks(day: str | None = None) -> dict:
    d = local._parse_day(day)
    tasks = _sorted([_task(t, d) for t in client.get("taches/") or []])
    return {"day": d.isoformat(), "done": sum(t["done"] for t in tasks),
            "total": len(tasks), "tasks": tasks}


def get_task(task_id: int) -> dict:
    return _task(_get(task_id), timezone.localdate(), notes=True)


def complete_task(task_id: int, done: bool, source: str) -> dict:
    today = timezone.localdate()
    if not done:
        _get(task_id)  # 404 first, as our service
        raise Invalid("Sur l'application principale, une réalisation enregistrée ne peut pas "
                      "être annulée (fait=0 indisponible).")
    t = client.post(f"taches/{int(task_id)}/realiser/",
                    {"conforme": True, "commentaire": COMMENT.format(source=source)})
    task = _task(t, today, notes=True)
    # The principal answer may list stale realisations: we know who did it and when.
    task.update(done=True, done_at=iso(t.get("derniere_realisation")) or now_iso(),
                done_source=source)
    return {"task": task, "progress": _progress(today)}


# ---------------------------------------------------------------- pack

def _current_outing() -> dict | None:
    """Same rule as the principal cockpit: newest sortie that is not terminee."""
    return next((s for s in client.get("sorties/") or [] if s.get("statut") != "terminee"), None)


def _min_charge(eq: dict, hours) -> int | None:
    if not eq.get("a_batterie") or not eq.get("autonomie_heures"):
        return None
    needed = (hours or 0) * AUTONOMY_MARGIN
    return min(100, math.ceil(needed / eq["autonomie_heures"] * 100))


def _item(it: dict, hours) -> dict:
    eq = it.get("equipement") or {}
    code = (it.get("probleme_detail") or {}).get("code")
    battery_issue = code in BATTERY_PROBLEMS
    return {
        "slug": eq.get("code", ""),
        "name": eq.get("nom", ""),
        "category": PACK_CATEGORIES.get(eq.get("categorie"), "technique"),
        "required": True,  # every check-list line is required for the outing
        "present": bool(it.get("verifie")) or battery_issue,
        "charge_pct": eq.get("batterie") if eq.get("a_batterie") else None,
        "min_charge_pct": _min_charge(eq, hours),
        "ok": bool(it.get("verifie")) and not it.get("probleme"),
        "updated_at": None,
        "updated_source": "",
    }


def _pack(sortie: dict | None) -> dict:
    if sortie is None:
        return {"ready": False, "items": [], "missing": [], "low_charge": []}
    items = [_item(it, sortie.get("duree_heures")) for it in sortie.get("items") or []]
    return {
        "ready": sortie.get("statut") in ("prete", "en_cours"),
        "items": items,
        "missing": [i["name"] for i in items if not i["present"]],
        "low_charge": [i["name"] for i in items if i["present"] and not i["ok"]],
    }


def pack_status() -> dict:
    return _pack(_current_outing())


def update_pack_item(slug: str, present: bool | None, charge_pct: int | None,
                     source: str) -> dict:
    sortie = _current_outing()
    if sortie is None:
        raise NotFound("Aucune sortie en préparation sur l'application principale")
    lines = sortie.get("items") or []
    line = next((it for it in lines if (it.get("equipement") or {}).get("code") == slug), None)
    if line is None:
        codes = ", ".join(it["equipement"]["code"] for it in lines if it.get("equipement"))
        raise NotFound(f"Objet inconnu. Objets : {codes}")
    eq = line["equipement"]
    if charge_pct is not None:
        if not 0 <= charge_pct <= 100:
            raise Invalid("La charge doit être entre 0 et 100")
        if not eq.get("a_batterie"):
            raise Invalid(f"« {eq.get('nom', slug)} » n'a pas de batterie")
        client.patch(f"equipements/{eq['id']}/", {"batterie": charge_pct})
        client.post(f"sorties/{sortie['id']}/verifier/")  # recompute the check-list
    if present is not None:
        client.patch(f"items-sortie/{line['id']}/", {"verifie": bool(present)})
    pack = _pack(client.get(f"sorties/{sortie['id']}/"))
    updated = next((i for i in pack["items"] if i["slug"] == slug), None)
    if updated is None:
        raise NotFound(f"Objet inconnu : {slug}")
    updated.update(updated_at=now_iso(), updated_source=source)
    return {"updated": updated, "ready": pack["ready"], "missing": pack["missing"],
            "low_charge": pack["low_charge"]}


def summary() -> dict:
    progress = _progress(timezone.localdate())
    return {"tasks_done": progress["done"], "tasks_total": progress["total"],
            "pack_ready": _pack(_current_outing())["ready"]}
