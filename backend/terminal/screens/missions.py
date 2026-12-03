"""Owner: Mohamed (docs/roles/ROLE-database.md, task 7). Pure Python, uses terminal.render.

Screens: tasks, task_detail, task_done, pack, pack_updated (CONTRACT section 6).
Every line stays within 80 visible columns, even with a long site URL.
"""

from terminal.render import (WIDTH, bar, box, fit80, footer, header, pad, paint, plural,
                             verdict, visible_len, wrap)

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
    """'2026-12-04' or '2026-12-04T06:02:00+02:00' -> '04/12'."""
    if not iso:
        return "?"
    y, m, d = iso[:10].split("-")
    return f"{d}/{m}"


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
    return ("  " + paint(bar(done, total or 1, 40), style, color=color)
            + f"  {done}/{total} {'tâche' if total <= 1 else 'tâches'} ({pct} %)")


def _via(source: str, color: bool) -> str:
    return paint(" · via terminal", "yellow", color=color) if source == "terminal" else ""


# ---------------------------------------------------------------- tasks

def _task_line(t: dict, color: bool) -> str:
    mark = paint("[x]", "green", color=color) if t["done"] else paint("[ ]", "gray", color=color)
    suffix = ""
    if t["done"]:
        suffix = paint(f"  ✔ {_time(t['done_at'])}", "green", color=color) + _via(t["done_source"], color)
    room = WIDTH - 2 - 3 - 1 - 4 - 2 - visible_len(suffix)
    title = _cut(t["title"], room)
    title = paint(title, "dim", color=color) if t["done"] else title
    return f"  {mark} {t['id']:>4}  {title}{suffix}"


def tasks(data: dict, *, color: bool, base: str) -> str:
    lines = header(f"MISSIONS DU {_date(data['day'])}", f"{data['done']}/{data['total']} faites",
                   color=color)
    lines.append(_progress(data["done"], data["total"], color))
    lines.append("")
    if not data["tasks"]:
        lines += [paint("  Aucune tâche prévue ce jour-là.", "gray", color=color), ""]
    for cat, label in TASK_CATEGORIES.items():
        group = [t for t in data["tasks"] if t["category"] == cat]
        if not group:
            continue
        done = sum(t["done"] for t in group)
        lines.append(paint(f"  {label}", "bold", "cyan", color=color)
                     + paint(f"  {done}/{len(group)}", "gray", color=color))
        lines += [_task_line(t, color) for t in group]
        lines.append("")
    example = next((t for t in data["tasks"] if not t["done"]), None)
    if example is None and data["tasks"]:
        example = data["tasks"][0]
    nav = NAV[1:]
    if example:
        data_arg = "fait=1" if not example["done"] else "fait=0"
        verb = "Valider" if not example["done"] else "Rouvrir"
        lines.append(paint(f"{verb} une tâche (ex. n°{example['id']}) :", "bold", color=color))
        lines += _command(data_arg, f"{base}/missions/{example['id']}", color)
        nav = [(f"/missions/{example['id']}", "Détail de la tâche")] + nav
    lines.append(paint("  Un autre jour : ajoutez ?jour=AAAA-MM-JJ à l'adresse.", "gray", color=color))
    lines.append("")
    lines += footer(nav, color=color, base=base)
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
    lines = header(f"TÂCHE n°{task['id']}", "faite" if task["done"] else "à faire", color=color)
    lines += box(f"Tâche n°{task['id']}", body, color=color, style="cyan")
    lines.append("")
    url = f"{base}/missions/{task['id']}"
    if task["done"]:
        lines.append(paint("Rouvrir cette tâche :", "bold", color=color))
        lines += _command("fait=0", url, color)
    else:
        lines.append(paint("Marquer cette tâche comme faite :", "bold", color=color))
        lines += _command("fait=1", url, color)
    lines.append("")
    lines += footer(NAV, color=color, base=base)
    return fit80(lines)


def task_done(res: dict, *, color: bool, base: str) -> str:
    task, progress = res["task"], res["progress"]
    lines = header("MISSIONS", f"tâche n°{task['id']}", color=color)
    if task["done"]:
        lines += verdict("✔  TÂCHE VALIDÉE", "green", color=color)
    else:
        lines += verdict("↺  TÂCHE ROUVERTE", "yellow", color=color)
    when = ""
    if task["done"]:
        when = paint(f"  ✔ {_time(task['done_at'])}", "green", color=color) + _via(task["done_source"], color)
    lines += [
        "",
        f"  n°{task['id']}  " + paint(_cut(task["title"], 50), "bold", color=color) + when,
        "",
        _progress(progress["done"], progress["total"], color),
        "",
        paint("  Le site web affiche déjà ce changement (rafraîchi toutes les 5 s) :",
              "gray", color=color),
        paint(f"  {base}/missions", "underline", color=color),
        "",
    ]
    url = f"{base}/missions/{task['id']}"
    if task["done"]:
        lines.append(paint("Annuler :", "bold", color=color))
        lines += _command("fait=0", url, color)
    else:
        lines.append(paint("Valider à nouveau :", "bold", color=color))
        lines += _command("fait=1", url, color)
    lines.append("")
    lines += footer(NAV, color=color, base=base)
    return fit80(lines)


# ---------------------------------------------------------------- pack

PACK_COLS = (9, 30, 3, 14, 5)   # slug, name, present, charge, min


def _charge(item: dict, color: bool) -> str:
    if item["charge_pct"] is None:
        return paint("—", "gray", color=color)
    low = item["min_charge_pct"] is not None and item["charge_pct"] < item["min_charge_pct"]
    style = "red" if low else "green"
    return paint(bar(item["charge_pct"], 100, 8), style, color=color) + f" {item['charge_pct']:>3} %"


def _pack_header(color: bool) -> str:
    s, n, p, c, _ = PACK_COLS
    return paint(f"  {pad('OBJET', s)} {pad('NOM', n)} {pad('ICI', p)} {pad('CHARGE', c)} MIN",
                 "bold", color=color)


def _item_line(item: dict, color: bool) -> str:
    s, n, p, c, m = PACK_COLS
    present = (paint(" ✔ ", "green", color=color) if item["present"]
               else paint(" ✘ ", "red", "bold", color=color))
    name = pad(_cut(item["name"], n), n)
    if item["required"] and not item["ok"]:
        name = paint(name, "red", "bold", color=color)
    elif not item["required"]:
        name = paint(name, "gray", color=color)
    minimum = (f"{item['min_charge_pct']} %" if item["min_charge_pct"] is not None
               else paint("—", "gray", color=color))
    via = paint(" via terminal", "yellow", color=color) if item["updated_source"] == "terminal" else ""
    return (f"  {pad(item['slug'], s)} {name} {present} {pad(_charge(item, color), c)}"
            f" {pad(minimum, m)}{via}")


def _ready_verdict(ready: bool, color: bool) -> list[str]:
    if ready:
        return verdict("✔  PRÊT POUR LA SORTIE", "green", color=color)
    return verdict("✘  SORTIE DÉCONSEILLÉE", "red", color=color)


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


def _fixes(missing: list, low: list, items: list, base: str, color: bool) -> list[str]:
    """One example command per problem (max 3), built from the real slugs."""
    slugs = {i["name"]: i["slug"] for i in items}
    cmds = [f"item={slugs[name]}&present=1" for name in missing if name in slugs]
    cmds += [f"item={slugs[name]}&charge=95" for name in low if name in slugs]
    if not cmds:
        return [paint("  ✔ Rien à corriger.", "green", color=color)]
    lines = [paint("Corriger (present=1|0, charge=0..100) :", "bold", color=color)]
    for data in cmds[:3]:
        lines += _command(data, f"{base}/sortie", color)
    return lines


def _pack_table(items: list, color: bool) -> list[str]:
    lines = [_pack_header(color)]
    for cat, label in PACK_CATEGORIES.items():
        group = [i for i in items if i["category"] == cat]
        if not group:
            continue
        lines.append(paint(f"  {label}", "bold", "gray", color=color))
        lines += [_item_line(i, color) for i in group]
    return lines


def pack(status: dict, *, color: bool, base: str) -> str:
    count = len(status["missing"]) + len(status["low_charge"])
    right = "prêt" if status["ready"] else plural(count, "problème", "problèmes")
    if not status["items"]:
        right = "aucune sortie"
    lines = header("PAQUETAGE DE SORTIE", right, color=color)
    if not status["items"]:
        lines += [paint("  Aucune sortie en préparation : aucun paquetage à vérifier.", "gray",
                        color=color), ""]
        lines += footer([NAV[0]] + NAV[2:], color=color, base=base)
        return fit80(lines)
    lines += _ready_verdict(status["ready"], color)
    lines.append("")
    lines += _pack_table(status["items"], color)
    lines.append("")
    problems = _problems(status["missing"], status["low_charge"], color)
    lines += problems + ([""] if problems else [])
    lines += _fixes(status["missing"], status["low_charge"], status["items"], base, color)
    lines.append("")
    lines += footer([NAV[0]] + NAV[2:], color=color, base=base)
    return fit80(lines)


def pack_updated(res: dict, *, color: bool, base: str) -> str:
    item = res["updated"]
    lines = header("PAQUETAGE DE SORTIE", item.get("slug") or item["name"], color=color)
    lines += verdict("✔  OBJET MIS À JOUR", "green", color=color)
    lines.append("")
    lines.append(_pack_header(color))
    lines.append(_item_line(item, color))
    lines.append("")
    state = (paint("✔ PRÊT POUR LA SORTIE", "green", "bold", color=color) if res["ready"]
             else paint("✘ SORTIE DÉCONSEILLÉE", "red", "bold", color=color))
    lines.append("  Paquetage : " + state)
    problems = _problems(res["missing"], res["low_charge"], color)
    if problems:
        lines += [paint("  Encore à régler :", "gray", color=color)] + problems
    lines += [
        "",
        paint("  Visible aussi sur le site web :", "gray", color=color),
        paint(f"  {base}/sortie", "underline", color=color),
        "",
    ]
    lines += footer([("/sortie", "Tout le paquetage")] + [NAV[0]] + NAV[2:],
                    color=color, base=base)
    return fit80(lines)
