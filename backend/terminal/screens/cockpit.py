"""Owner: Person B (docs/roles/ROLE-backend.md, task 7). Pure Python, uses terminal.render.

Screens: dashboard, alerts, alert_acknowledged, sensors_help, reading_result,
itinerary (CONTRACT section 6). Every line stays within 80 visible columns.
"""

import math

from terminal.render import WIDTH, bar, box, fit80, footer, pad, paint, status_badge, wrap

STATUS_STYLE = {"ok": "green", "warning": "yellow", "danger": "red", "info": "cyan"}
LEVEL_LABEL = {"info": "INFO", "warning": "ATTENTION", "danger": "DANGER"}
KIND_LABEL = {
    "chaleur": "chaleur", "orage": "orage", "serpent": "serpent",
    "batterie": "batterie", "vigilance": "vigilance", "autre": "autre",
}

# Gauge scale per sensor (min, max) — only for drawing the bars.
GAUGE = {
    "temperature": (0, 60),
    "humidite": (0, 100),
    "vent": (0, 100),
    "frequence_cardiaque": (40, 200),
    "hydratation": (0, 100),
    "batterie_robot": (0, 100),
}

# Same thresholds as CONTRACT 3.1 (frozen), shown by sensors_help.
SENSOR_HELP = [
    ("temperature", "Température", "°C", ">= 45", ">= 50", "chaleur"),
    ("humidite", "Hygrométrie", "%", "-", "-", "-"),
    ("vent", "Vent", "km/h", ">= 50", ">= 70", "orage"),
    ("frequence_cardiaque", "Fréq. cardiaque", "bpm", ">= 130", ">= 150", "chaleur"),
    ("hydratation", "Hydratation", "%", "<= 50", "<= 35", "chaleur"),
    ("batterie_robot", "Batterie robot", "%", "<= 30", "<= 15", "batterie"),
]

NAV = [
    ("/cockpit", "Tableau de bord"),
    ("/cockpit/alertes", "Alertes"),
    ("/cockpit/itineraire", "Itinéraire et carte"),
    ("/cockpit/capteurs", "Simuler un capteur"),
    ("/", "Accueil"),
]


# ---------------------------------------------------------------- helpers

def _nav(skip: str, color: bool, base: str) -> list[str]:
    return footer([n for n in NAV if n[0] != skip], color=color, base=base)


def _cut(text: str, width: int) -> str:
    return text if len(text) <= width else text[: width - 1] + "…"


def _time(iso: str | None) -> str:
    return iso[11:16] if iso and len(iso) >= 16 else "--:--"


def _date(iso: str | None) -> str:
    if not iso:
        return "?"
    y, m, d = iso[:10].split("-")
    return f"{d}/{m}"


def _num(value) -> str:
    if isinstance(value, float) and not value.is_integer():
        return f"{value:.1f}"
    return f"{int(value)}"


def _command(data: str, url: str, color: bool, indent: str = "  ") -> list[str]:
    """`curl -d "..." url`, on two lines (shell `\\`) when too wide."""
    one = f'{indent}curl -d "{data}" {url}'
    if len(one) <= WIDTH:
        return [paint(one, "cyan", color=color)]
    return [paint(f'{indent}curl -d "{data}" \\', "cyan", color=color),
            paint(f"{indent}     {url}", "cyan", color=color)]


def _banner(text: str, style: str, color: bool) -> list[str]:
    inner = f"   {text}   "
    edge = "█" * (len(inner) + 4)
    return [paint(edge, style, color=color),
            paint("██", style, color=color) + paint(inner, style, "bold", color=color)
            + paint("██", style, color=color),
            paint(edge, style, color=color)]


def _title(text: str, right: str, color: bool) -> list[str]:
    gap = max(1, WIDTH - len(text) - len(right))
    return [paint(text, "bold", "yellow", color=color) + " " * gap
            + paint(right, "gray", color=color), ""]


def _worst(statuses) -> str:
    order = ["ok", "info", "warning", "danger"]
    return max(statuses, key=order.index, default="ok")


def _level(level: str, color: bool) -> str:
    return paint(pad(LEVEL_LABEL.get(level, level.upper()), 9), STATUS_STYLE.get(level, "white"),
                 "bold", color=color)


def _via(source: str, color: bool) -> str:
    return paint(" via terminal", "yellow", color=color) if source == "terminal" else ""


# ---------------------------------------------------------------- dashboard

def _reading_cell(r: dict, color: bool) -> list[str]:
    """Two lines, at most 38 columns."""
    style = STATUS_STYLE.get(r["status"], "white")
    value = f"{_num(r['value'])} {r['unit']}"
    line1 = pad(_cut(r["label"], 22), 23) + paint(pad(value, 9, "right"), style, "bold", color=color)
    lo, hi = GAUGE.get(r["kind"], (0, 100))
    gauge = paint(bar(min(max(r["value"], lo), hi) - lo, hi - lo, 20), style, color=color)
    line2 = gauge + "  " + paint(LEVEL_LABEL.get(r["status"], "OK") if r["status"] != "ok" else "OK",
                                 style, color=color)
    return [line1, line2]


def _readings_grid(readings: list[dict], color: bool) -> list[str]:
    lines = []
    for i in range(0, len(readings), 2):
        left = _reading_cell(readings[i], color)
        right = _reading_cell(readings[i + 1], color) if i + 1 < len(readings) else ["", ""]
        for a, b in zip(left, right):
            lines.append("  " + pad(a, 36) + "    " + b)
        lines.append("")
    return lines


def _forecast(forecast: list[dict], color: bool) -> list[str]:
    head = f"  {pad('JOUR', 7)}{pad('MIN', 7)}{pad('MAX', 7)}{pad('VENT', 10)}{pad('HUM.', 6)}PRÉVISION"
    lines = [paint(head, "bold", color=color)]
    for f in forecast:
        hot = "red" if f["t_max"] >= 50 else "yellow" if f["t_max"] >= 45 else "white"
        windy = "red" if f["wind_kmh"] >= 50 else "white"
        lines.append(
            f"  {pad(_date(f['day']), 7)}{pad(_num(f['t_min']) + '°', 7)}"
            + paint(pad(_num(f["t_max"]) + "°", 7), hot, color=color)
            + paint(pad(_num(f["wind_kmh"]) + " km/h", 10), windy, color=color)
            + pad(f"{f['humidity_pct']} %", 6) + _cut(f["summary"], 33)
        )
    return lines


def _alert_lines(a: dict, color: bool, width: int = 72) -> list[str]:
    head = (_level(a["level"], color) + " " + paint(_time(a["created_at"]), "gray", color=color)
            + "  " + paint(f"n°{a['id']}", "bold", color=color) + "  "
            + KIND_LABEL.get(a["kind"], a["kind"]))
    return [head] + ["    " + line for line in wrap(a["message"], width - 4)]


def dashboard(d: dict, *, color: bool, base: str) -> str:
    alerts = d["alerts_active"]
    status = _worst([r["status"] for r in d["readings"]] + [a["level"] for a in alerts])
    lines = _title("COCKPIT NUMÉRIQUE  ·  liaison satellite texte",
                   f"relevé {_time(d['updated_at'])}", color)
    lines.append("  État général : " + status_badge(status, color=color))
    lines.append("")
    lines += _readings_grid(d["readings"], color)

    if alerts:
        body = []
        for a in alerts:
            body += _alert_lines(a, color)
        body.append("")
        body.append(f'Acquitter : curl -d "ack=1" .../cockpit/alertes/{alerts[0]["id"]}')
        style = "red" if any(a["level"] == "danger" for a in alerts) else "yellow"
        lines += box(f"ALERTES ACTIVES ({len(alerts)})", body, color=color, style=style)
    else:
        lines += box("ALERTES", [paint("Aucune alerte active.", "green", color=color)],
                     color=color, style="green")
    lines.append("")

    lines.append(paint("  MÉTÉO", "bold", "cyan", color=color))
    lines += _forecast(d["forecast"], color)
    lines.append("")

    lines.append(paint("  ITINÉRAIRE", "bold", "cyan", color=color))
    done, total = d["waypoints_reached"], d["waypoints_total"]
    lines.append("  " + paint(bar(done, total or 1, 24), "green", color=color)
                 + f"  {done}/{total} étapes atteintes")
    wp = d["next_waypoint"]
    if wp:
        lines.append(f"  Prochaine étape : " + paint(_cut(wp["name"], 40), "bold", color=color)
                     + paint(f"  ({wp['lat']:.3f}, {wp['lon']:.3f})", "gray", color=color))
    else:
        lines.append(paint("  Toutes les étapes sont atteintes.", "green", color=color))
    lines.append("")
    lines += _nav("/cockpit", color, base)
    return fit80(lines)


# ---------------------------------------------------------------- alerts

def alerts(alerts: list[dict], *, color: bool, base: str) -> str:
    active = [a for a in alerts if not a["acknowledged"]]
    lines = _title("JOURNAL DES ALERTES", f"{len(active)} active(s) / {len(alerts)}", color)
    if not alerts:
        lines.append(paint("  Aucune alerte enregistrée.", "green", color=color))
    for a in alerts:
        lines += ["  " + line for line in _alert_lines(a, color, width=74)]
        if a["acknowledged"]:
            lines.append(paint(f"      ✔ acquittée le {_date(a['acknowledged_at'])} à "
                               f"{_time(a['acknowledged_at'])}", "green", color=color)
                         + _via(a["ack_source"], color))
        else:
            lines.append(paint("      ● ACTIVE", "red", "bold", color=color)
                         + paint(f"  (signalée par : {a['source']})", "gray", color=color))
        lines.append("")
    if active:
        lines.append("Acquitter une alerte :")
        for a in active[:3]:
            lines += _command("ack=1", f"{base}/cockpit/alertes/{a['id']}", color)
        lines.append("")
    lines += _nav("/cockpit/alertes", color, base)
    return fit80(lines)


def alert_acknowledged(alert: dict, *, color: bool, base: str) -> str:
    lines = _banner("✔  ALERTE ACQUITTÉE", "green", color)
    lines.append("")
    lines += ["  " + line for line in _alert_lines(alert, color, width=74)]
    lines.append(paint(f"  Acquittée à {_time(alert['acknowledged_at'])}", "green", color=color)
                 + _via(alert["ack_source"], color))
    lines += [
        "",
        paint("  Le cockpit web affiche déjà ce changement (rafraîchi toutes les 5 s) :",
              "gray", color=color),
        paint(f"  {base}/cockpit", "underline", color=color),
        "",
    ]
    lines += _nav("", color, base)
    return fit80(lines)


# ---------------------------------------------------------------- sensors

def sensors_help(*, color: bool, base: str) -> str:
    lines = _title("SIMULER UN CAPTEUR", "liaison satellite", color)
    lines += wrap("Envoyez une mesure comme le ferait un capteur du camp. Si elle dépasse "
                  "un seuil, le cockpit déclenche une alerte, visible aussi sur le site web.", 78)
    lines.append("")
    head = f"  {pad('CAPTEUR', 21)}{pad('LIBELLÉ', 17)}{pad('UNITÉ', 7)}{pad('ATTENTION', 11)}" \
           f"{pad('DANGER', 9)}ALERTE"
    lines.append(paint(head, "bold", color=color))
    for kind, label, unit, warn, danger, alert in SENSOR_HELP:
        lines.append(f"  {pad(kind, 21)}{pad(label, 17)}{pad(unit, 7)}"
                     + paint(pad(warn, 11), "yellow", color=color)
                     + paint(pad(danger, 9), "red", color=color) + alert)
    lines += ["", "Exemples :"]
    lines += _command("temperature=52", f"{base}/cockpit/capteurs", color)
    lines += _command("batterie_robot=12", f"{base}/cockpit/capteurs", color)
    lines += _command("hydratation=70", f"{base}/cockpit/capteurs", color)
    lines.append("")
    lines += _nav("/cockpit/capteurs", color, base)
    return fit80(lines)


def reading_result(res: dict, *, color: bool, base: str) -> str:
    r, new = res["reading"], res["new_alerts"]
    style = STATUS_STYLE.get(r["status"], "white")
    lines = _title("MESURE ENREGISTRÉE", f"à {_time(r['recorded_at'])}", color)
    lines += ["  " + line for line in _reading_cell(r, color)]
    lines.append("  État : " + status_badge(r["status"], color=color))
    lines.append("")
    if new:
        for a in new:
            label = f"ALERTE {KIND_LABEL.get(a['kind'], a['kind']).upper()} : " \
                    f"{_num(r['value'])} {r['unit']}"
            body = [paint(label, "bold", color=color)] + wrap(a["message"], 72)
            body += ["", f'Acquitter : curl -d "ack=1" .../cockpit/alertes/{a["id"]}']
            lines += box(f"NOUVELLE ALERTE n°{a['id']}", body, color=color,
                         style="red" if a["level"] == "danger" else "yellow")
    else:
        lines.append(paint("  Aucune nouvelle alerte" + (
            " (une alerte de ce type est déjà active)." if r["status"] != "ok" else "."),
            "green" if r["status"] == "ok" else "yellow", color=color))
    lines += [
        "",
        paint("  Visible aussi sur le cockpit web :", "gray", color=color),
        paint(f"  {base}/cockpit", "underline", color=color),
        "",
    ]
    lines += _nav("", color, base)
    return fit80(lines)


# ---------------------------------------------------------------- itinerary

MAP_W, MAP_H = 70, 15


def _plot(waypoints: list[dict]) -> dict:
    """lat/lon -> (col, row) on a MAP_W x MAP_H grid, keeping the real proportions
    (a character is about twice as tall as wide)."""
    lats = [w["lat"] for w in waypoints]
    lons = [w["lon"] for w in waypoints]
    mid_lat = math.radians(sum(lats) / len(lats))
    xs = [lon * 111.32 * math.cos(mid_lat) for lon in lons]   # km
    ys = [lat * 110.57 for lat in lats]                        # km
    span_x = max(xs) - min(xs) or 1.0
    span_y = max(ys) - min(ys) or 1.0
    # Fit both spans inside the margins; one row covers two columns' worth of km.
    km_per_col = max(span_x / (MAP_W - 10), span_y / ((MAP_H - 4) * 2), 0.01)
    km_per_row = km_per_col * 2
    off_x = (MAP_W - span_x / km_per_col) / 2
    off_y = (MAP_H - span_y / km_per_row) / 2
    pos = {}
    for w, x, y in zip(waypoints, xs, ys):
        col = round(off_x + (x - min(xs)) / km_per_col)
        row = round(off_y + (max(ys) - y) / km_per_row)  # north is up
        pos[w["order"]] = (min(MAP_W - 3, max(0, col)), min(MAP_H - 1, max(0, row)))
    return {"pos": pos, "km_per_col": km_per_col}


def _line(a, b):
    """Grid cells between a and b (Bresenham), ends excluded."""
    (x0, y0), (x1, y1) = a, b
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err, cells = dx + dy, []
    while (x0, y0) != (x1, y1):
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy
        cells.append((x0, y0))
    return cells[:-1]


def itinerary(waypoints: list[dict], *, color: bool, base: str) -> str:
    wps = sorted(waypoints, key=lambda w: w["order"])
    done = sum(w["reached"] for w in wps)
    lines = _title("ITINÉRAIRE  ·  désert du Namib", f"{done}/{len(wps)} étapes", color)
    if not wps:
        lines.append(paint("  Aucune étape prévue.", "gray", color=color))
        lines += ["", *_nav("/cockpit/itineraire", color, base)]
        return fit80(lines)

    grid = [[(" ", None)] * MAP_W for _ in range(MAP_H)]
    # Dunes: sparse, deterministic decoration.
    for r in range(MAP_H):
        for c in range(MAP_W):
            if (r * 7 + c * 13) % 37 == 0 or (r * 11 + c * 5) % 53 == 0:
                grid[r][c] = ("~", "yellow")
    plot = _plot(wps)
    pos = plot["pos"]
    for a, b in zip(wps, wps[1:]):
        travelled = b["reached"]
        for c, r in _line(pos[a["order"]], pos[b["order"]]):
            grid[r][c] = ("·", "green" if travelled else "gray")
    for i, w in enumerate(wps):
        c, r = pos[w["order"]]
        if i == 0:
            mark, style = "▲", "magenta"
        elif w["reached"]:
            mark, style = "●", "green"
        else:
            mark, style = "○", "red" if w is next((x for x in wps if not x["reached"]), None) else "white"
        grid[r][c] = (mark, style)
        label = str(w["order"])
        for k, ch in enumerate(label):
            if c + 1 + k < MAP_W:
                grid[r][c + 1 + k] = (ch, "bold")

    def render_row(row):
        out = []
        for ch, style in row:
            out.append(paint(ch, style, color=color) if style and ch != " " else ch)
        return "".join(out)

    north = paint("N", "bold", color=color)
    lines.append("  ┌" + "─" * MAP_W + "┐ " + north)
    for i, row in enumerate(grid):
        side = " ↑" if i == 0 else ""
        lines.append("  │" + render_row(row) + "│" + side)
    scale_cols = 10
    scale_km = plot["km_per_col"] * scale_cols
    lines.append("  └" + "─" * MAP_W + "┘")
    lines.append("   " + paint("├" + "─" * (scale_cols - 2) + "┤", "gray", color=color)
                 + paint(f" ≈ {scale_km:.0f} km", "gray", color=color))
    lines.append("")
    lines.append("  " + paint("▲", "magenta", color=color) + " camp   "
                 + paint("●", "green", color=color) + " atteinte   "
                 + paint("○", "red", color=color) + " prochaine   "
                 + paint("·", "green", color=color) + " parcouru   "
                 + paint("·", "gray", color=color) + " à parcourir   "
                 + paint("~", "yellow", color=color) + " dunes")
    lines.append("")
    for w in wps:
        state = (paint("atteinte", "green", color=color) if w["reached"]
                 else paint("à venir", "yellow", color=color))
        lines.append(f"  {w['order']}. {pad(_cut(w['name'], 34), 35)}"
                     + paint(f"{w['lat']:8.3f} {w['lon']:8.3f}", "gray", color=color) + "  " + state)
    lines.append("")
    lines += _nav("/cockpit/itineraire", color, base)
    return fit80(lines)
