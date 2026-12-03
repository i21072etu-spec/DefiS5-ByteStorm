"""Vigilance adapter: same functions and shapes as explorer.services.vigilance.

The principal app's vigilance is a reflex test (reaction time + errors -> score /100,
statut ok|degrade|critique). A curl user cannot do a reflex test, so the terminal keeps
our 3-question quiz (questions from our own bank, nothing written in our DB) and records
the result on the principal app with POST vigilance/:
    {"temps_reaction_ms": 280, "erreurs": 3 x wrong answers, "mode": "manuel", "repondu": true}
280 ms is the principal's zero-penalty reference and each wrong answer weighs 3 errors
(12 points each), so its score bands match our verdict: 3/3 -> 100 ok, 2/3 -> 64 degrade
(fatigue), 1/3 -> 28 and 0/3 -> 0 critique (danger). The principal app raises the alert.
"""

import time

from django.utils import timezone

from explorer.remote import client
from explorer.remote import cockpit as remote_cockpit
from explorer.remote import missions as remote_missions
from explorer.remote.common import iso, local_day
from explorer.services import vigilance as local

HISTORY_SIZE = local.HISTORY_SIZE
REFERENCE_REACTION_MS = 280
ERRORS_PER_WRONG_ANSWER = 3
LEVELS = {"ok": "ok", "degrade": "fatigue", "critique": "danger"}
SOURCES = {"manuel": "web", "auto": "auto"}  # the principal app has no source field
PRINCIPAL_TOTAL = 100


def get_test() -> dict:
    """Same quiz as our app (question bank of our DB, deterministic per 15-min slot)."""
    return local.get_test()


def _level(t: dict) -> str:
    if t.get("repondu") is False:
        return "danger"
    return LEVELS.get(t.get("statut"), "inconnu")


def _row(t: dict) -> dict:
    return {"score": t.get("score", 0), "total": PRINCIPAL_TOTAL, "level": _level(t),
            "source": SOURCES.get(t.get("mode"), "web"), "created_at": iso(t.get("realise_le"))}


def submit_test(answers: str, test_id: str | None, source: str) -> dict:
    letters = local._parse_answers(answers)
    ids = (local._parse_test_id(test_id) if test_id
           else local._slot_ids(int(time.time() // local.SLOT_SECONDS)))
    questions = local._questions(ids)
    details = [
        {"n": n, "given": given, "correct": q.correct_letter, "ok": given == q.correct_letter}
        for n, (q, given) in enumerate(zip(questions, letters), start=1)
    ]
    score, total = sum(d["ok"] for d in details), len(details)

    test = client.post("vigilance/", {
        "temps_reaction_ms": REFERENCE_REACTION_MS,
        "erreurs": (total - score) * ERRORS_PER_WRONG_ANSWER,
        "mode": "manuel",
        "repondu": True,
    })
    level = _level(test)
    alert = None
    if level not in ("ok", "inconnu"):
        active = client.get("alertes/", actives=1) or []
        found = next((a for a in active if a.get("type") == "vigilance"), None)
        if found:
            alert = remote_cockpit.alert(found, source=source)
    return {"test_id": "-".join(map(str, ids)), "score": score, "total": total, "level": level,
            "details": details, "alert": alert, "sent_to_hq": True}


def _tests() -> list[dict]:
    return client.get("vigilance/") or []  # newest first (principal ordering)


def hq_report() -> dict:
    history = [_row(t) for t in _tests()[:HISTORY_SIZE]]
    last = history[0] if history else None
    return {
        "explorer": {"name": local.EXPLORER["name"], "mission": local.EXPLORER["mission"],
                     "day": local._mission_day(), "days_total": local.EXPLORER["days_total"]},
        "status": last["level"] if last else "inconnu",
        "last_test": last,
        "history": history,
        "cockpit": remote_cockpit.summary(),
        "missions": remote_missions.summary(),
    }


def summary() -> dict:
    tests = _tests()
    last = _row(tests[0]) if tests else None
    today = timezone.localdate()
    return {
        "status": last["level"] if last else "inconnu",
        "last_score": last["score"] if last else None,
        "last_total": last["total"] if last else None,
        "tests_today": sum(local_day(t.get("realise_le")) == today for t in tests),
    }
