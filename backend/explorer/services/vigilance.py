"""Owner: Person C (docs/roles/ROLE-front-flair.md, task 4). Contract: section 3.3.

The test is deterministic per 15-minute slot, so a curl POST without `test_id`
is scored against the questions the previous GET showed.
Alerts are raised only through cockpit.raise_alert.
"""

import random
import time
from datetime import date, datetime

from django.utils import timezone

from explorer.models import VigilanceQuestion, VigilanceTest
from explorer.services import Invalid, cockpit, missions

SLOT_SECONDS = 15 * 60
KINDS = ("attention", "calcul", "logique")
LETTERS = ("a", "b", "c")
HISTORY_SIZE = 10

EXPLORER = {"name": "Stéphane Lévin", "mission": "Seul dans le Namib", "days_total": 121}
MISSION_START = date(2026, 11, 18)  # day 17 on the jury night (4 December)

FORMAT_HELP = "Format : reponses=b,a,c (3 lettres parmi a, b, c)"


def _iso(dt):
    return None if dt is None else timezone.localtime(dt).replace(microsecond=0).isoformat()


def _slot_ids(slot: int) -> list[int]:
    rng = random.Random(slot)
    by_kind = {k: [] for k in KINDS}
    for q in VigilanceQuestion.objects.order_by("id").only("id", "kind"):
        by_kind.setdefault(q.kind, []).append(q.id)
    if any(not by_kind[k] for k in KINDS):
        raise Invalid("Aucune question de vigilance en base (lancer seed_namib)")
    return [rng.choice(by_kind[k]) for k in KINDS]


def _questions(ids: list[int]) -> list[VigilanceQuestion]:
    found = VigilanceQuestion.objects.in_bulk(ids)
    if len(found) != len(ids):
        raise Invalid("Test inconnu ou expiré : refaites curl .../vigilance")
    return [found[i] for i in ids]


def _parse_test_id(test_id: str) -> list[int]:
    try:
        ids = [int(p) for p in str(test_id).strip().split("-")]
    except ValueError:
        raise Invalid("Identifiant de test invalide (ex. 4-9-2)") from None
    if len(ids) != len(KINDS):
        raise Invalid("Identifiant de test invalide (ex. 4-9-2)")
    return ids


def _parse_answers(answers: str) -> list[str]:
    letters = [a.strip().lower() for a in str(answers or "").replace(" ", "").split(",")]
    if len(letters) != len(KINDS) or any(a not in LETTERS for a in letters):
        raise Invalid(FORMAT_HELP)
    return letters


def _level(score: int, total: int) -> str:
    if score >= total:
        return "ok"
    return "fatigue" if score == total - 1 else "danger"


def _test_row(t: VigilanceTest) -> dict:
    return {"score": t.score, "total": t.total, "level": t.level, "source": t.source,
            "created_at": _iso(t.created_at)}


def get_test() -> dict:
    ids = _slot_ids(int(time.time() // SLOT_SECONDS))
    questions = _questions(ids)
    return {
        "test_id": "-".join(map(str, ids)),
        "total": len(questions),
        "questions": [
            {
                "n": n,
                "kind": q.kind,
                "text": q.text,
                "choices": [{"letter": letter, "text": getattr(q, f"choice_{letter}")} for letter in LETTERS],
            }
            for n, q in enumerate(questions, start=1)
        ],
    }


def submit_test(answers: str, test_id: str | None, source: str) -> dict:
    letters = _parse_answers(answers)
    ids = _parse_test_id(test_id) if test_id else _slot_ids(int(time.time() // SLOT_SECONDS))
    questions = _questions(ids)

    details = [
        {"n": n, "given": given, "correct": q.correct_letter, "ok": given == q.correct_letter}
        for n, (q, given) in enumerate(zip(questions, letters), start=1)
    ]
    score, total = sum(d["ok"] for d in details), len(details)
    level = _level(score, total)
    tid = "-".join(map(str, ids))
    test = VigilanceTest.objects.create(test_id=tid, answers=",".join(letters), score=score,
                                        total=total, level=level, source=source)

    alert = None
    if level != "ok":
        at = timezone.localtime(test.created_at).strftime("%H:%M")
        if level == "fatigue":
            alert = cockpit.raise_alert("vigilance", "warning",
                                        f"Vigilance en baisse : {score}/{total} au test de {at}", source)
        else:
            alert = cockpit.raise_alert(
                "vigilance", "danger",
                f"Vigilance critique : {score}/{total} au test de {at}. Contacter l'explorateur.", source)

    return {"test_id": tid, "score": score, "total": total, "level": level,
            "details": details, "alert": alert, "sent_to_hq": True}


def _mission_day() -> int:
    day = (timezone.localdate() - MISSION_START).days + 1
    return max(1, min(day, EXPLORER["days_total"]))


def hq_report() -> dict:
    history = list(VigilanceTest.objects.all()[:HISTORY_SIZE])
    last = history[0] if history else None
    return {
        "explorer": {"name": EXPLORER["name"], "mission": EXPLORER["mission"],
                     "day": _mission_day(), "days_total": EXPLORER["days_total"]},
        "status": last.level if last else "inconnu",
        "last_test": _test_row(last) if last else None,
        "history": [_test_row(t) for t in history],
        "cockpit": cockpit.summary(),
        "missions": missions.summary(),
    }


def summary() -> dict:
    last = VigilanceTest.objects.first()
    midnight = timezone.make_aware(datetime.combine(timezone.localdate(), datetime.min.time()))
    tests_today = VigilanceTest.objects.filter(created_at__gte=midnight).count()
    return {
        "status": last.level if last else "inconnu",
        "last_score": last.score if last else None,
        "last_total": last.total if last else None,
        "tests_today": tests_today,
    }
