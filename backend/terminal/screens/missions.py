"""Owner: Mohamed (docs/roles/ROLE-database.md, task 7). Pure Python, uses terminal.render.

Screens: tasks, task_detail, task_done, pack, pack_updated (CONTRACT section 6).
Every line stays within 80 visible columns, even with a long site URL.
"""

from terminal.render import WIDTH, bar, box, fit80, footer, pad, paint, visible_len, wrap

TASK_CATEGORIES = {
    "sante": "SANTÉ",
    "maintenance": "MAINTENANCE",
    "securite": "SÉCURITÉ",
    "camp": "CAMP",
}
PACK_CATEGORIES = {
    "communication": "Communication",
    "eau": "Eau",
    "vivres": "Vivres",
    "securite": "Sécurité",
    "technique": "Technique",
}
RECURRENCE = {"once": "une fois", "daily": "quotidienne"}

NAV = [
    ("/missions", "Tâches du jour"),
    ("/sortie", "Paquetage de sortie"),
    ("/cockpit", "Tableau de bord"),
    ("/", "Accueil"),
]


# ---------------------------------------------------------------- helpers

def _date(iso: str | None) -> str:
    """'2026-12-04' or '2026-12-04T06:02:00+02:00' -> '04/12/2026'."""
    if not iso:
        return "?"
    y, m, d = iso[:10].split("-")
    return f"{d}/{m}/{y}"


def _time(iso: str | None) -> str:
    return iso[11:16] if iso and len(iso) >= 16 else "?"


def _cut(text: str, width: int) -> str:
    """Shorten plain text to `width` visible characters."""
    return text if len(text) <= width else text[: width - 1] + "…"


def _command(data: str, url: str, color: bool) -> list[str]:
    """`curl -d "..." url`, split on two lines (shell `\\`) when too wide."""
    one = f'  curl -d "{data}" {url}'
    if visible_len(one) <= WIDTH:
        return [paint(one, "cyan", color=color)]
    return [paint(f'  curl -d "{data}" \\', "cyan", color=color),
            paint(f"       {url}", "cyan", color=color)]


def _progress(done: int, total: int, color: bool) -> str:
    style = "green" if total and done == total else "yellow"
    pct = round(100 * done / total) if total else 0
    return (paint(bar(done, total or 1, 40), style, color=color)
            + f"  {done}/{total} tâches ({pct} %)")


def _via(source: str, color: bool) -> str:
    return paint(" via terminal", "yellow", color=color) if source == "terminal" else ""


def _banner(text: str, style: str, color: bool) -> list[str]:
    """Big framed verdict, e.g. '✔  TÂCHE VALIDÉE'."""
    inner = f"   {text}   "
    edge = "█" * (len(inner) + 4)
    return [paint(edge, style, color=color),
            paint("██", style, color=color) + paint(inner, style, "bold", color=color)
            + paint("██", style, color=color),
            paint(edge, style, color=color)]


def _title(text: str, color: bool) -> list[str]:
    return [paint(text, "bold", "yellow", color=color), ""]


# ---------------------------------------------------------------- tasks

def _task_line(t: dict, color: bool) -> str:
    mark = paint("[x]", "green", color=color) if t["done"] else paint("[ ]", "gray", color=color)
    via = _via(t["done_source"], color)
    room = 80 - 2 - 3 - 1 - 4 - 2 - visible_len(via)
    title = _cut(t["title"], room)
    title = paint(title, "dim", color=color) if t["done"] else title
    return f"  {mark} {t['id']:>4}  {title}{via}"


def tasks(data: dict, *, color: bool, base: str) -> str:
    lines = _title(f"MISSIONS DU {_date(data['day'])}", color)
    lines.append(_progress(data["done"], data["total"], color))
    lines.append("")
    if not data["tasks"]:
        lines.append(paint("  Aucune tâche prévue ce jour-là.", "gray", color=color))
    for cat, label in TASK_CATEGORIES.items():
        group = [t for t in data["tasks"] if t["category"] == cat]
        if not group:
            continue
        done = sum(t["done"] for t in group)
        lines.append(paint(f"  {label}", "bold", "cyan", color=color)
                     + paint(f"  {done}/{len(group)}", "gray", color=color))
        lines += [_task_line(t, color) for t in group]
        lines.append("")
    todo = next((t for t in data["tasks"] if not t["done"]), None)
    if todo:
        lines.append(f"Valider une tâche (ex. n°{todo['id']}) :")
        lines += _command("fait=1", f"{base}/missions/{todo['id']}", color)
        lines.append("")
    lines += footer([("/missions/[id]", "Détail d'une tâche"),
                     ("/missions?jour=AAAA-MM-JJ", "Un autre jour")] + NAV[1:],
                    color=color, base=base)
    return fit80(lines)


def task_detail(task: dict, *, color: bool, base: str) -> str:
    if task["done"]:
        status = (paint("✔ FAITE", "green", "bold", color=color)
                  + f" le {_date(task['done_at'])} à {_time(task['done_at'])}"
                  + _via(task["done_source"], color))
    else:
        status = paint("○ À FAIRE", "yellow", "bold", color=color)
    body = [
        paint(_cut(task["title"], 70), "bold", color=color),
        "",
        f"Catégorie  : {TASK_CATEGORIES.get(task['category'], task['category']).capitalize()}",
        f"Prévue le  : {_date(task['scheduled_for'])} "
        f"({RECURRENCE.get(task['recurrence'], task['recurrence'])})",
        f"Statut     : {status}",
    ]
    if task.get("notes"):
        body += ["", paint("Consignes :", "bold", color=color)] + wrap(task["notes"], 70)
    lines = box(f"Tâche n°{task['id']}", body, color=color, style="cyan")
    lines.append("")
    url = f"{base}/missions/{task['id']}"
    if task["done"]:
        lines.append("Rouvrir cette tâche :")
        lines += _command("fait=0", url, color)
    else:
        lines.append("Marquer cette tâche comme faite :")
        lines += _command("fait=1", url, color)
    lines.append("")
    lines += footer(NAV, color=color, base=base)
    return fit80(lines)


def task_done(res: dict, *, color: bool, base: str) -> str:
    task, progress = res["task"], res["progress"]
    if task["done"]:
        lines = _banner("✔  TÂCHE VALIDÉE", "green", color)
    else:
        lines = _banner("↺  TÂCHE ROUVERTE", "yellow", color)
    lines += [
        "",
        f"  n°{task['id']}  " + paint(_cut(task["title"], 68), "bold", color=color),
        "",
        "  " + _progress(progress["done"], progress["total"], color),
        "",
        paint("  Le site web affiche déjà ce changement (rafraîchi toutes les 5 s) :",
              "gray", color=color),
        paint(f"  {base}/missions", "underline", color=color),
        "",
    ]
    url = f"{base}/missions/{task['id']}"
    if task["done"]:
        lines.append("Annuler :")
        lines += _command("fait=0", url, color)
    else:
        lines.append("Valider à nouveau :")
        lines += _command("fait=1", url, color)
    lines.append("")
    lines += footer(NAV, color=color, base=base)
    return fit80(lines)


# ---------------------------------------------------------------- pack

def _charge(item: dict, color: bool) -> str:
    if item["charge_pct"] is None:
        return paint("—", "gray", color=color)
    low = item["min_charge_pct"] is not None and item["charge_pct"] < item["min_charge_pct"]
    style = "red" if low else "green"
    return paint(bar(item["charge_pct"], 100, 10), style, color=color) + f" {item['charge_pct']:>3} %"


def _pack_header(color: bool) -> str:
    return paint(f" {pad('OBJET', 9)} {pad('NOM', 30)} ICI {pad('CHARGE', 16)} MIN",
                 "bold", color=color)


def _item_line(item: dict, color: bool) -> str:
    present = (paint(" ✔ ", "green", color=color) if item["present"]
               else paint(" ✘ ", "red", "bold", color=color))
    name = pad(_cut(item["name"], 30), 30)
    if item["required"] and not item["ok"]:
        name = paint(name, "red", "bold", color=color)
    elif not item["required"]:
        name = paint(name, "gray", color=color)
    minimum = f"{item['min_charge_pct']} %" if item["min_charge_pct"] is not None else ""
    via = paint(" ◂ terminal", "yellow", color=color) if item["updated_source"] == "terminal" else ""
    return (f" {pad(item['slug'], 9)} {name} {present} {pad(_charge(item, color), 16)}"
            f" {pad(minimum, 5)}{via}")


def _verdict(ready: bool, color: bool) -> list[str]:
    if ready:
        return _banner("✔  PRÊT POUR LA SORTIE", "green", color)
    return _banner("✘  SORTIE DÉCONSEILLÉE", "red", color)


def _problems(missing: list, low: list, color: bool) -> list[str]:
    lines = []
    for label, names in (("Manquant", missing), ("Charge insuffisante", low)):
        if not names:
            continue
        head = f"  {label} : "
        for i, chunk in enumerate(wrap(", ".join(names), 78 - len(head))):
            prefix = paint(head, "red", "bold", color=color) if i == 0 else " " * len(head)
            lines.append(prefix + paint(chunk, "red", color=color))
    return lines


def pack(status: dict, *, color: bool, base: str) -> str:
    lines = _title("PAQUETAGE DE SORTIE", color)
    lines += _verdict(status["ready"], color)
    lines.append("")
    lines.append(_pack_header(color))
    for cat, label in PACK_CATEGORIES.items():
        group = [i for i in status["items"] if i["category"] == cat]
        if not group:
            continue
        lines.append(paint(f" {label}", "cyan", color=color))
        lines += [_item_line(i, color) for i in group]
    lines.append("")
    problems = _problems(status["missing"], status["low_charge"], color)
    lines += problems + ([""] if problems else [])
    lines.append("Mettre à jour un objet (present=1|0, charge=0..100) :")
    lines += _command("item=telephone&charge=95", f"{base}/sortie", color)
    lines += _command("item=trousse&present=1", f"{base}/sortie", color)
    lines.append("")
    lines += footer([NAV[0]] + NAV[2:], color=color, base=base)
    return fit80(lines)


def pack_updated(res: dict, *, color: bool, base: str) -> str:
    item = res["updated"]
    lines = _title("OBJET MIS À JOUR", color)
    lines.append(_pack_header(color))
    lines.append(_item_line(item, color))
    lines.append("")
    lines += _verdict(res["ready"], color)
    lines.append("")
    problems = _problems(res["missing"], res["low_charge"], color)
    lines += problems + ([""] if problems else [])
    lines += [
        paint("  Visible aussi sur le site web :", "gray", color=color),
        paint(f"  {base}/sortie", "underline", color=color),
        "",
    ]
    lines += footer([("/sortie", "Tout le paquetage")] + [NAV[0]] + NAV[2:],
                    color=color, base=base)
    return fit80(lines)
