"""/sms: the whole mission state in one satellite SMS (Iridium: 160 characters).

Pure Python: uses terminal.render only. The view builds the plain dict `d`:
{day, days_total, temperature, status, alerts: [{level, kind}] (active, danger first),
 tasks_done, tasks_total, pack_ready, pack_issue (item name or None),
 vig_score, vig_total, vig_status, time ("HH:MM")}.
"""

from terminal.render import WIDTH, box, fit80, footer, header, paint, wrap

SMS_MAX = 160
STATUS_WORD = {"ok": "OK", "info": "OK", "warning": "ATTENTION", "danger": "DANGER",
               "fatigue": "FATIGUE", "inconnu": "INCONNU"}


def _num(value) -> str:
    if value is None:
        return "--"
    if isinstance(value, float) and not value.is_integer():
        return f"{value:.1f}"
    return f"{int(value)}"


def _short(name: str | None) -> str:
    """First word of an item name: 'Trousse de secours' -> 'Trousse'."""
    return (name or "").split(" ")[0][:20]


def _parts(d: dict, *, kinds: bool, item: bool) -> list[str]:
    alerts = d["alerts"]
    alert = f"ALERTES {len(alerts)}"
    names = list(dict.fromkeys(a["kind"] for a in alerts))[:2]
    if kinds and names:
        alert += ": " + ",".join(names)
    sac = "SAC OK" if d["pack_ready"] else "SAC KO"
    if item and not d["pack_ready"] and d.get("pack_issue"):
        sac += " " + _short(d["pack_issue"])
    vig = (f"VIGIL {_num(d['vig_score'])}/{_num(d['vig_total'])} "
           f"{STATUS_WORD.get(d['vig_status'], d['vig_status'].upper())}")
    head = (f"NAMIB J{d['day']}/{d['days_total']} {_num(d['temperature'])}°C "
            f"{STATUS_WORD.get(d['status'], d['status'].upper())}")
    return [head, alert, f"TACHES {d['tasks_done']}/{d['tasks_total']}", sac, vig, d["time"]]


def message(d: dict) -> str:
    """At most 160 characters: drop alert kinds, then the item name, then cut with '…'."""
    for kinds, item in ((True, True), (False, True), (False, False)):
        text = " | ".join(_parts(d, kinds=kinds, item=item))
        if len(text) <= SMS_MAX:
            return text
    return text[:SMS_MAX - 1] + "…"


def sms(d: dict, *, color: bool, base: str) -> str:
    text = message(d)
    lines = header("SMS SATELLITE", f"{SMS_MAX} caractères max", color=color)
    lines.append("  La liaison Iridium de l'explorateur ne passe que du texte : tout l'état")
    lines.append(f"  de la mission tient dans un SMS de {SMS_MAX} caractères au plus.")
    lines.append("")
    lines += box("MESSAGE", wrap(text, WIDTH - 4), color=color, style="green")
    count = paint(f"{len(text)}/{SMS_MAX}", "bold", "green", color=color)
    lines.append(f"  {count} caractères")
    lines.append("")
    lines.append(paint("  Texte brut seul, à transmettre à une passerelle SMS :", "gray", color=color))
    lines.append(paint(f'  curl -sL "{base}/sms?brut"', "cyan", color=color))
    lines.append("")
    lines += footer([("/qg", "Rapport au QG"), ("/", "Accueil")], color=color, base=base)
    return fit80(lines)
