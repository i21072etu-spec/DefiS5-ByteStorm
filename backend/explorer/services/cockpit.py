"""Owner: Person B (docs/roles/ROLE-backend.md, task 5). Contract: section 3.1.

The explorer's digital cockpit: latest sensor readings, weather, itinerary and
alerts. Plain dicts in and out, keys exactly as in docs/fixtures/cockpit/*.
"""

import math
from datetime import timedelta

from django.utils import timezone

from explorer.models import Alert, Forecast, SensorReading, Waypoint
from explorer.services import Invalid, NotFound

KINDS = ("temperature", "humidite", "vent", "frequence_cardiaque", "hydratation", "batterie_robot")

LABELS = {
    "temperature": "Température",
    "humidite": "Hygrométrie",
    "vent": "Vent",
    "frequence_cardiaque": "Fréquence cardiaque",
    "hydratation": "Hydratation",
    "batterie_robot": "Batterie QrX16",
}
UNITS = {
    "temperature": "°C",
    "humidite": "%",
    "vent": "km/h",
    "frequence_cardiaque": "bpm",
    "hydratation": "%",
    "batterie_robot": "%",
}

# kind: (direction, warning, danger, alert kind). "up": higher is worse; "down": lower is worse.
THRESHOLDS = {
    "temperature": ("up", 45, 50, "chaleur"),
    "hydratation": ("down", 50, 35, "chaleur"),
    "frequence_cardiaque": ("up", 130, 150, "chaleur"),
    "vent": ("up", 50, 70, "orage"),
    "batterie_robot": ("down", 30, 15, "batterie"),
}

MESSAGES = {
    ("temperature", "warning"): "Température {v} °C : risque de coup de chaleur, buvez 50 cl",
    ("temperature", "danger"): "Température {v} °C : danger, mettez-vous à l'ombre et hydratez-vous",
    ("hydratation", "warning"): "Hydratation {v} % : buvez 50 cl maintenant",
    ("hydratation", "danger"): "Hydratation {v} % : déshydratation, buvez et reposez-vous à l'ombre",
    ("frequence_cardiaque", "warning"): "Fréquence cardiaque {v} bpm : ralentissez, faites une pause",
    ("frequence_cardiaque", "danger"): "Fréquence cardiaque {v} bpm : arrêt immédiat, à l'ombre, "
                                       "prévenez le QG",
    ("vent", "warning"): "Vent {v} km/h : vent de sable possible, arrimez le matériel",
    ("vent", "danger"): "Vent {v} km/h : tempête, abritez-vous dans la tente",
    ("batterie_robot", "warning"): "QrX16 : batterie à {v} %, recharge solaire conseillée",
    ("batterie_robot", "danger"): "QrX16 : batterie à {v} %, robot bientôt à l'arrêt",
}

ALERT_KINDS = [k for k, _ in Alert.KINDS]
ALERT_LEVELS = [k for k, _ in Alert.LEVELS]
SEVERITY = {"ok": 0, "info": 0, "warning": 1, "danger": 2}


# ---------------------------------------------------------------- helpers

def _iso(dt):
    if dt is None:
        return None
    return timezone.localtime(dt).replace(microsecond=0).isoformat()


def _num(value: float):
    """47.0 -> 47, 47.25 -> 47.2 (as in the fixtures)."""
    value = round(float(value), 1)
    return int(value) if value.is_integer() else value


def status_of(kind: str, value: float) -> str:
    rule = THRESHOLDS.get(kind)
    if rule is None:
        return "ok"
    direction, warning, danger, _ = rule
    if direction == "up":
        return "danger" if value >= danger else "warning" if value >= warning else "ok"
    return "danger" if value <= danger else "warning" if value <= warning else "ok"


def _reading(r: SensorReading) -> dict:
    return {
        "kind": r.kind,
        "label": LABELS[r.kind],
        "value": _num(r.value),
        "unit": r.unit,
        "status": status_of(r.kind, r.value),
        "recorded_at": _iso(r.recorded_at),
    }


def _alert(a: Alert) -> dict:
    return {
        "id": a.id,
        "level": a.level,
        "kind": a.kind,
        "message": a.message,
        "source": a.source,
        "created_at": _iso(a.created_at),
        "acknowledged": a.acknowledged_at is not None,
        "acknowledged_at": _iso(a.acknowledged_at),
        "ack_source": a.ack_source,
    }


def _waypoint(w: Waypoint) -> dict:
    return {"order": w.order, "name": w.name, "lat": w.lat, "lon": w.lon, "reached": w.reached}


def _latest_readings() -> list[SensorReading]:
    """Latest reading per kind: one query, newest first, stop once all kinds are found."""
    latest = {}
    for r in SensorReading.objects.order_by("-recorded_at", "-id").iterator(chunk_size=200):
        latest.setdefault(r.kind, r)
        if len(latest) == len(KINDS):
            break
    return [latest[k] for k in KINDS if k in latest]


# ---------------------------------------------------------------- API

def dashboard() -> dict:
    readings = _latest_readings()
    waypoints = list(Waypoint.objects.all())
    next_wp = next((w for w in waypoints if not w.reached), None)
    return {
        "updated_at": _iso(max((r.recorded_at for r in readings), default=None)),
        "readings": [_reading(r) for r in readings],
        "forecast": [
            {"day": f.day.isoformat(), "t_min": _num(f.t_min), "t_max": _num(f.t_max),
             "wind_kmh": _num(f.wind_kmh), "humidity_pct": f.humidity_pct, "summary": f.summary}
            for f in Forecast.objects.filter(day__gte=timezone.localdate())[:3]
        ],
        "alerts_active": [_alert(a) for a in Alert.objects.filter(acknowledged_at__isnull=True)],
        "next_waypoint": _waypoint(next_wp) if next_wp else None,
        "waypoints_reached": sum(w.reached for w in waypoints),
        "waypoints_total": len(waypoints),
    }


def list_alerts(active_only: bool = False) -> list[dict]:
    alerts = Alert.objects.all()
    if active_only:
        alerts = alerts.filter(acknowledged_at__isnull=True)
    return [_alert(a) for a in alerts]


def acknowledge_alert(alert_id: int, source: str) -> dict:
    try:
        alert = Alert.objects.get(pk=alert_id)
    except Alert.DoesNotExist:
        raise NotFound("Alerte introuvable") from None
    if alert.acknowledged_at is None:  # idempotent: keep the first acknowledgement
        alert.acknowledged_at = timezone.now()
        alert.ack_source = source
        alert.save(update_fields=["acknowledged_at", "ack_source"])
    return _alert(alert)


def push_reading(kind: str, value, source: str) -> dict:
    if kind not in KINDS:
        raise Invalid(f"Capteur inconnu. Capteurs : {', '.join(KINDS)}")
    try:
        number = float(str(value).strip().replace(",", "."))
    except (TypeError, ValueError):
        raise Invalid("Valeur numérique attendue") from None
    if not math.isfinite(number):
        raise Invalid("Valeur numérique attendue")

    reading = SensorReading.objects.create(kind=kind, value=number, unit=UNITS[kind], source=source)
    new_alerts = []
    level = status_of(kind, number)
    if level != "ok":
        alert_kind = THRESHOLDS[kind][3]
        already = Alert.objects.filter(kind=alert_kind, level=level,
                                       acknowledged_at__isnull=True).exists()
        if not already:
            message = MESSAGES[(kind, level)].format(v=_num(number))
            new_alerts.append(raise_alert(alert_kind, level, message, source))
    return {"reading": _reading(reading), "new_alerts": new_alerts}


def raise_alert(kind: str, level: str, message: str, source: str) -> dict:
    """Also called by services.vigilance (Person C): keep the signature stable."""
    if kind not in ALERT_KINDS:
        raise Invalid(f"Type d'alerte inconnu. Types : {', '.join(ALERT_KINDS)}")
    if level not in ALERT_LEVELS:
        raise Invalid(f"Niveau inconnu. Niveaux : {', '.join(ALERT_LEVELS)}")
    alert = Alert.objects.create(kind=kind, level=level, message=str(message)[:160], source=source)
    return _alert(alert)


def itinerary() -> list[dict]:
    return [_waypoint(w) for w in Waypoint.objects.all()]


def summary() -> dict:
    latest_temp = (SensorReading.objects.filter(kind="temperature")
                   .order_by("-recorded_at", "-id").first())
    active = list(Alert.objects.filter(acknowledged_at__isnull=True).values_list("level", flat=True))
    statuses = [level for level in active]
    if latest_temp is not None:
        statuses.append(status_of("temperature", latest_temp.value))
    worst = max(statuses, key=lambda s: SEVERITY.get(s, 0), default="ok")
    return {
        "temperature": _num(latest_temp.value) if latest_temp else None,
        "active_alerts": len(active),
        "danger_alerts": sum(level == "danger" for level in active),
        "status": "ok" if worst == "info" else worst,
    }


HISTORY_KINDS = ("temperature", "hydratation", "frequence_cardiaque")


def history(hours: int = 24) -> dict:
    """Readings of the last `hours` hours (1..96) for the trend sparklines, oldest first.

    One query; series in HISTORY_KINDS order, each with min, max and last value
    (None when the window has no reading for that sensor).
    """
    hours = max(1, min(int(hours), 96))
    since = timezone.now() - timedelta(hours=hours)
    rows = (SensorReading.objects.filter(kind__in=HISTORY_KINDS, recorded_at__gte=since)
            .order_by("recorded_at", "id").values_list("kind", "value", "recorded_at"))
    points = {kind: [] for kind in HISTORY_KINDS}
    for kind, value, at in rows:
        points[kind].append({"t": _iso(at), "v": _num(value)})
    series = []
    for kind in HISTORY_KINDS:
        values = [p["v"] for p in points[kind]]
        series.append({
            "kind": kind, "label": LABELS[kind], "unit": UNITS[kind], "points": points[kind],
            "min": min(values, default=None), "max": max(values, default=None),
            "last": values[-1] if values else None,
        })
    return {"hours": hours, "series": series}
