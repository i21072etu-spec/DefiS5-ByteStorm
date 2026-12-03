"""Owner: Person B (docs/roles/ROLE-backend.md, task 5). Contract: section 3.1.

Skeleton: returns docs/fixtures/cockpit/*. Replace each body with real queries,
keeping signatures and keys identical.
"""

from explorer.services import Invalid, NotFound, fixture

KINDS = ("temperature", "humidite", "vent", "frequence_cardiaque", "hydratation", "batterie_robot")


def dashboard() -> dict:
    # TODO(Person B, task 5)
    return fixture("cockpit", "dashboard")


def list_alerts(active_only: bool = False) -> list[dict]:
    # TODO(Person B, task 5)
    alerts = fixture("cockpit", "list_alerts")
    return [a for a in alerts if not a["acknowledged"]] if active_only else alerts


def acknowledge_alert(alert_id: int, source: str) -> dict:
    # TODO(Person B, task 5)
    if alert_id not in {a["id"] for a in fixture("cockpit", "list_alerts")}:
        raise NotFound("Alerte introuvable")
    return fixture("cockpit", "acknowledge_alert")


def push_reading(kind: str, value, source: str) -> dict:
    # TODO(Person B, task 5): save the reading, run the alert rules.
    if kind not in KINDS:
        raise Invalid(f"Capteur inconnu. Capteurs : {', '.join(KINDS)}")
    try:
        float(value)
    except (TypeError, ValueError):
        raise Invalid("Valeur numérique attendue") from None
    return fixture("cockpit", "push_reading")


def raise_alert(kind: str, level: str, message: str, source: str) -> dict:
    # TODO(Person B, task 5). Called by services.vigilance: keep the signature.
    return fixture("cockpit", "raise_alert")


def itinerary() -> list[dict]:
    # TODO(Person B, task 5)
    return fixture("cockpit", "itinerary")


def summary() -> dict:
    # TODO(Person B, task 5)
    return fixture("cockpit", "summary")
