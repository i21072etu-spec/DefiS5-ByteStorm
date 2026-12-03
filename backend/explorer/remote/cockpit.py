"""Cockpit adapter: same functions and shapes as explorer.services.cockpit, data from
the principal app (GET cockpit/, alertes/, carte/, mesures/; POST alertes/<id>/acquitter/,
capteurs/, cockpit/signaler/).

Principal "alertes en cours" are the unresolved ones (acknowledged or not): they stay
active here too, with their `acknowledged` flag.
"""

import math
from datetime import timedelta

from django.utils import timezone

from explorer.remote import client
from explorer.remote.common import iso, now_iso, num, parse_dt
from explorer.services import Invalid, NotFound
from explorer.services import cockpit as local

KINDS = local.KINDS
LABELS = local.LABELS
UNITS = local.UNITS
HISTORY_KINDS = local.HISTORY_KINDS

LEVELS = {"info": "info", "attention": "warning", "critique": "danger"}
STATUSES = {"ok": "ok", "attention": "warning", "critique": "danger"}
ALERT_KINDS = {
    "chaleur": "chaleur", "hydratation": "chaleur", "cardiaque": "chaleur",
    "orage": "orage", "vent": "orage",
    "serpent": "serpent",
    "energie": "batterie",
    "vigilance": "vigilance",
}  # everything else (oxygene, respiration, tension, sos, blessure, egare, materiel...) -> autre

# our reading kind -> principal Mesure field (batterie_robot comes from robot QrX16)
FIELDS = {
    "temperature": "temperature_air",
    "humidite": "humidite",
    "vent": "vent",
    "frequence_cardiaque": "rythme_cardiaque",
    "hydratation": "hydratation",
}

# Principal thresholds (api/rules.py SEUILS) where it has one; ours otherwise.
RULES = {
    "hydratation": ("down", 45, 30),
    "frequence_cardiaque": ("up", 130, 150),
    "vent": ("up", 45, 60),
}

# The only sensors the principal API accepts from outside: POST capteurs/
# {"champ", "valeur", "appareil"} (api/capteurs.py CHAMPS_APPAREILS).
PUSHABLE = {"frequence_cardiaque": ("rythme_cardiaque", 25, 230)}
PUSH_HELP = ("Sur l'application principale, seul frequence_cardiaque peut être envoyé "
             "(25 à 230 bpm) : ses autres capteurs sont mesurés en continu. "
             'Exemple : -d "frequence_cardiaque=150"')

# Alerts the explorer may raise himself on the principal app (POST cockpit/signaler/).
SIGNALS = {"serpent": "serpent"}

ITINERARY_TYPES = ("camp", "etape", "eau")  # same filter as the principal simulation


# ---------------------------------------------------------------- mapping

def status_of(kind: str, value) -> str:
    if value is None:
        return "ok"
    rule = RULES.get(kind)
    if rule is None:
        return local.status_of(kind, float(value))
    direction, warning, danger = rule
    if direction == "up":
        return "danger" if value >= danger else "warning" if value >= warning else "ok"
    return "danger" if value <= danger else "warning" if value <= warning else "ok"


def _reading(kind: str, value, recorded_at) -> dict:
    return {
        "kind": kind,
        "label": LABELS[kind],
        "value": num(value),
        "unit": UNITS[kind],
        "status": status_of(kind, value),
        "recorded_at": iso(recorded_at) if recorded_at else now_iso(),
    }


def _message(a: dict) -> str:
    text = (a.get("titre") or "").strip()
    if a.get("message"):
        text = f"{text} : {a['message'].strip()}" if text else a["message"].strip()
    if a.get("consigne"):
        text = f"{text.rstrip('.')}. {a['consigne'].strip()}" if text else a["consigne"].strip()
    return text or "Alerte"


def alert(a: dict, source: str | None = None, ack_source: str | None = None) -> dict:
    acknowledged = bool(a.get("acquittee"))
    return {
        "id": a["id"],
        "level": LEVELS.get(a.get("niveau"), "warning"),
        "kind": ALERT_KINDS.get(a.get("type"), "autre"),
        "message": _message(a),
        "source": source or ("web" if a.get("source") == "Explorateur" else "capteur"),
        "created_at": iso(a.get("cree_le")),
        "acknowledged": acknowledged,
        "acknowledged_at": iso(a.get("acquittee_le")) if acknowledged else None,
        "ack_source": (ack_source or "web") if acknowledged else "",
    }


def _readings(mesure: dict | None, robots: list) -> list[dict]:
    out = []
    if mesure:
        for kind, field in FIELDS.items():
            if mesure.get(field) is not None:
                out.append(_reading(kind, mesure[field], mesure.get("horodatage")))
    robot = next((r for r in robots or [] if r.get("code") == "QrX16"), None)
    if robot and robot.get("batterie") is not None:
        out.append(_reading("batterie_robot", robot["batterie"], robot.get("mis_a_jour")))
    order = {k: i for i, k in enumerate(KINDS)}
    return sorted(out, key=lambda r: order[r["kind"]])


def _waypoints(points: list, mesure: dict | None) -> list[dict]:
    """Itinerary points in order; reached = up to the point nearest to the explorer."""
    steps = sorted((p for p in points or [] if p.get("type") in ITINERARY_TYPES),
                   key=lambda p: (p.get("ordre", 0), p.get("nom", "")))
    nearest = -1
    if steps and mesure and mesure.get("latitude") is not None:
        lat, lon = mesure["latitude"], mesure.get("longitude", 0)
        nearest = min(range(len(steps)),
                      key=lambda i: math.hypot(steps[i]["latitude"] - lat, steps[i]["longitude"] - lon))
    return [{"order": i + 1, "name": p["nom"], "lat": p["latitude"], "lon": p["longitude"],
             "reached": i <= nearest} for i, p in enumerate(steps)]


# ---------------------------------------------------------------- API

def dashboard() -> dict:
    c = client.get("cockpit/")
    mesure = c.get("mesure")
    waypoints = _waypoints(client.get("carte/"), mesure)
    readings = _readings(mesure, c.get("robots"))
    return {
        "updated_at": iso(mesure["horodatage"]) if mesure else None,
        "readings": readings,
        "forecast": [],  # the principal app has no forecast
        "alerts_active": [alert(a) for a in c.get("alertes") or []],
        "next_waypoint": next((w for w in waypoints if not w["reached"]), None),
        "waypoints_reached": sum(w["reached"] for w in waypoints),
        "waypoints_total": len(waypoints),
    }


def list_alerts(active_only: bool = False) -> list[dict]:
    rows = client.get("alertes/", actives=1) if active_only else client.get("alertes/")
    return [alert(a) for a in rows or []]


def acknowledge_alert(alert_id: int, source: str) -> dict:
    try:
        current = client.get(f"alertes/{int(alert_id)}/")
    except NotFound:
        raise NotFound("Alerte introuvable") from None
    if current.get("acquittee"):  # idempotent: keep the first acknowledgement
        return alert(current)
    done = client.post(f"alertes/{int(alert_id)}/acquitter/")
    return alert(done, ack_source=source)


def push_reading(kind: str, value, source: str) -> dict:
    if kind not in KINDS:
        raise Invalid(f"Capteur inconnu. Capteurs : {', '.join(KINDS)}")
    try:
        number = float(str(value).strip().replace(",", "."))
    except (TypeError, ValueError):
        raise Invalid("Valeur numérique attendue") from None
    if not math.isfinite(number):
        raise Invalid("Valeur numérique attendue")
    if kind not in PUSHABLE:
        raise Invalid(PUSH_HELP)
    field, low, high = PUSHABLE[kind]
    if not low <= number <= high:
        raise Invalid(f"Valeur hors limites pour {kind} : {low} à {high} {UNITS[kind]}")

    sent_at = timezone.now() - timedelta(seconds=2)
    client.post("capteurs/", {"champ": field, "valeur": number, "appareil": source})
    # The principal app evaluates the value on its next measure: pick up any alert it
    # created for this sensor since the push.
    c = client.get("cockpit/")
    new_alerts = [alert(a) for a in c.get("alertes") or []
                  if a.get("type") == "cardiaque" and (parse_dt(a.get("cree_le")) or sent_at) >= sent_at]
    return {"reading": _reading(kind, number, None), "new_alerts": new_alerts}


def raise_alert(kind: str, level: str, message: str, source: str) -> dict:
    """Only kinds the explorer can report on the principal app (always level danger there)."""
    if kind not in SIGNALS:
        raise Invalid("L'application principale n'accepte que le signalement : "
                      + ", ".join(SIGNALS))
    res = client.post("cockpit/signaler/", {"type": SIGNALS[kind], "note": str(message)[:300]})
    return alert(res["alerte"], source=source)


def itinerary() -> list[dict]:
    mesure = client.get("cockpit/").get("mesure")
    return _waypoints(client.get("carte/"), mesure)


def summary() -> dict:
    c = client.get("cockpit/")
    mesure = c.get("mesure")
    alerts = c.get("alertes") or []
    return {
        "temperature": num(mesure.get("temperature_air")) if mesure else None,
        "active_alerts": len(alerts),
        "danger_alerts": sum(a.get("niveau") == "critique" for a in alerts),
        "status": STATUSES.get(c.get("etat"), "ok"),
    }


def history(hours: int = 24) -> dict:
    hours = max(1, min(int(hours), 96))
    rows = client.get("mesures/", heures=hours) or []
    series = []
    for kind in HISTORY_KINDS:
        field = FIELDS[kind]
        points = [{"t": iso(m["horodatage"]), "v": num(m[field])}
                  for m in rows if m.get(field) is not None]
        values = [p["v"] for p in points]
        series.append({
            "kind": kind, "label": LABELS[kind], "unit": UNITS[kind], "points": points,
            "min": min(values, default=None), "max": max(values, default=None),
            "last": values[-1] if values else None,
        })
    return {"hours": hours, "series": series}
