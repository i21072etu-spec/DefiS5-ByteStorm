"""Owner: Person C (docs/roles/ROLE-front-flair.md, task 4). Contract: section 3.3.

Skeleton: returns docs/fixtures/vigilance/*. Replace each body with real queries,
keeping signatures and keys identical. Raise alerts only via cockpit.raise_alert.
"""

from explorer.services import Invalid, fixture


def get_test() -> dict:
    # TODO(Person C, task 4): deterministic pick per 15-minute slot.
    return fixture("vigilance", "get_test")


def submit_test(answers: str, test_id: str | None, source: str) -> dict:
    # TODO(Person C, task 4): score, level, save, cockpit.raise_alert on fatigue/danger.
    letters = [a.strip().lower() for a in answers.split(",") if a.strip()]
    if len(letters) != 3 or any(a not in ("a", "b", "c") for a in letters):
        raise Invalid("Format : reponses=b,a,c (3 lettres parmi a, b, c)")
    return fixture("vigilance", "submit_test")


def hq_report() -> dict:
    # TODO(Person C, task 4)
    return fixture("vigilance", "hq_report")


def summary() -> dict:
    # TODO(Person C, task 4)
    return fixture("vigilance", "summary")
