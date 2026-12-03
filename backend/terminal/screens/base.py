"""Owner: Person C (docs/roles/ROLE-front-flair.md, tasks 3 and flair).

home, help, error, anim_frames. Pure Python: uses terminal.render / terminal.banner only.
"""

import math
from collections.abc import Iterator

from terminal.banner import BANNER as BANNER_LINES
from terminal.banner import banner
from terminal.render import WIDTH, box, fit80, footer, paint, pad, status_badge, wrap

ROUTES = [
    ("/cockpit", "Tableau de bord : capteurs, météo, alertes"),
    ("/cockpit/alertes", "Alertes en cours"),
    ("/cockpit/itineraire", "Itinéraire et carte"),
    ("/missions", "Tâches du jour"),
    ("/sortie", "Paquetage de sortie"),
    ("/vigilance", "Test de vigilance"),
    ("/qg", "Rapport au QG, Star Command"),
    ("/aide", "Aide et actions"),
]

ACTIONS = [
    ('-d "fait=1"', "/missions/22", "Valider une tâche (fait=0 pour annuler)"),
    ('-d "item=trousse&present=1"', "/sortie", "Paquetage : present=1|0, charge=0..100"),
    ('-d "reponses=b,a,c"', "/vigilance", "Répondre au test de vigilance"),
    ('-d "ack=1"', "/cockpit/alertes/[id]", "Acquitter une alerte"),
    ('-d "temperature=52"', "/cockpit/capteurs", "Simuler une mesure de capteur"),
]

PURPOSE = [
    "Assistant numérique d'un explorateur seul 121 jours dans le désert du Namib.",
    "Capteurs, météo, alertes, tâches, paquetage et test de vigilance.",
    "Tout fonctionne aussi depuis un terminal, via une simple liaison texte.",
]

SUBTITLE = "Nuit de l'Info 2026 · Sujet national : l'explorateur en conditions extrêmes"

INNER = WIDTH - 4


def _command_lines(cmd: str, desc: str, *, color: bool) -> list[str]:
    """One line `cmd  desc` if it fits the box, else cmd then indented desc."""
    if len(cmd) + 2 + len(desc) <= INNER:
        return [paint(cmd, "cyan", color=color) + "  " + paint(pad(desc, INNER - len(cmd) - 2, "right"),
                                                               "gray", color=color)]
    return [paint(cmd, "cyan", color=color), "    " + paint(desc, "gray", color=color)]


def _post_lines(data: str, url: str, *, color: bool) -> list[str]:
    """A copy-pasteable `curl -d` command, split with a shell continuation if too long."""
    one = f"    curl {data} {url}"
    if len(one) <= WIDTH:
        return [paint(one, "cyan", color=color)]
    return [paint(f"    curl {data} \\", "cyan", color=color), paint(f"      {url}", "cyan", color=color)]


def _status_line(name: str, status: str, text: str, *, color: bool) -> str:
    badge = pad(status_badge(status, color=color), 12)
    return f"  {paint(pad(name, 10), 'bold', color=color)} {badge} {text}"


def _module_lines(summaries: dict, *, color: bool) -> list[str]:
    c, m, v = summaries["cockpit"], summaries["missions"], summaries["vigilance"]

    temp = "--" if c.get("temperature") is None else f"{c['temperature']:.1f} °C"
    alerts = f"{c['active_alerts']} alerte(s) active(s)"
    if c["danger_alerts"]:
        alerts += f" dont {c['danger_alerts']} danger"

    tasks_ok = m["tasks_total"] and m["tasks_done"] == m["tasks_total"]
    m_status = "ok" if tasks_ok and m["pack_ready"] else "warning"
    pack = "paquetage prêt" if m["pack_ready"] else "paquetage incomplet"

    if v["status"] == "inconnu":
        vig = "aucun test aujourd'hui"
    else:
        vig = f"dernier test {v['last_score']}/{v['last_total']}, {v['tests_today']} aujourd'hui"

    return [
        _status_line("COCKPIT", c["status"], f"{temp} · {alerts}", color=color),
        _status_line("MISSIONS", m_status, f"{m['tasks_done']}/{m['tasks_total']} tâches · {pack}",
                     color=color),
        _status_line("VIGILANCE", v["status"], vig, color=color),
    ]


def home(summaries: dict, *, color: bool, base: str) -> str:
    lines = [""] + banner(color=color) + ["", "  " + paint(SUBTITLE, "gray", color=color), ""]
    lines += [paint("  " + p, "bold", color=color) for p in PURPOSE]
    lines += ["", paint("  ÉTAT", "bold", "cyan", color=color)]
    lines += _module_lines(summaries, color=color)
    lines.append("")
    body = []
    for path, desc in ROUTES:
        body += _command_lines(f"curl -sL {base}{path}", desc, color=color)
    lines += box("COMMANDES", body, color=color)
    lines += footer([("/aide", "Aide : toutes les actions")], color=color, base=base)
    return fit80(lines)


def help(*, color: bool, base: str) -> str:
    lines = [paint("AIDE · NAMIB COCKPIT", "bold", "cyan", color=color), ""]
    pages = []
    for path, desc in ROUTES:
        pages += _command_lines(f"curl -sL {base}{path}", desc, color=color)
    pages += _command_lines(f"curl -sN {base}/anim", "Animation (8 s)", color=color)
    lines += box("PAGES", pages, color=color) + [""]

    lines.append(paint("ACTIONS (visibles aussi sur le site web)", "bold", "yellow", color=color))
    for data, path, desc in ACTIONS:
        lines.append(paint(f"  {desc}", "bold", color=color))
        lines += _post_lines(data, f"{base}{path}", color=color)
    lines += [""]

    tips = [
        "Ajoutez ?T à une adresse pour retirer les couleurs (ex. /missions?T).",
        "Windows PowerShell : utilisez curl.exe au lieu de curl.",
        "Chaque page répond en moins de 10 secondes, en 80 colonnes.",
        "Le même lien ouvert dans un navigateur affiche le site web.",
    ]
    lines += box("ASTUCES", [f"· {t}" for t in tips], color=color, style="gray")
    lines += footer([("/", "Accueil")], color=color, base=base)
    return fit80(lines)


def error(message: str, status: int, *, color: bool, base: str) -> str:
    body = wrap(message, INNER) + ["", "Les pages disponibles sont listées dans l'aide."]
    lines = [""] + box(f"ERREUR {status}", body, color=color, style="red")
    lines += footer([("/aide", "Aide"), ("/", "Accueil")], color=color, base=base)
    return fit80(lines)


CLEAR = "\x1b[2J\x1b[H"
HIDE_CURSOR = "\x1b[?25l"
SHOW_CURSOR = "\x1b[?25h"
SCENE_HEIGHT = 16
SUN_STEPS = 11
STARS = [(3, 5), (1, 17), (4, 29), (2, 46), (5, 58), (1, 66), (3, 74), (6, 12), (6, 70)]


def _dune_height(x: int) -> int:
    """Rows of sand at column x (deterministic rolling dunes)."""
    return 3 + round(1.6 * math.sin(x / 7.0) + 1.1 * math.sin(x / 3.3 + 1.0) + 0.8 * math.sin(x / 13.0 + 2.0))


DUNES = [_dune_height(x) for x in range(WIDTH)]


def _scene(sun_row: float, step: int) -> list[str]:
    """One frame of the sun rising over the dunes, as coloured lines."""
    sky = ("blue", "magenta", "red", "yellow")[min(3, step * 4 // SUN_STEPS)]
    lines = []
    for row in range(SCENE_HEIGHT):
        runs, current, buf = [], None, ""
        for x in range(WIDTH):
            dx, dy = (x - WIDTH // 2) / 2.0, row - sun_row
            if row >= SCENE_HEIGHT - DUNES[x]:
                cell = ("▓" if row == SCENE_HEIGHT - DUNES[x] else "█", ("yellow",))
            elif dx * dx + dy * dy <= 6.5:
                cell = ("█", ("yellow", "bold"))
            elif dx * dx + dy * dy <= 11:
                cell = ("▒", ("red",))
            elif (row, x) in STARS and step < SUN_STEPS // 2:
                cell = ("·", ("gray",))
            elif row == SCENE_HEIGHT - DUNES[x] - 1 and step >= SUN_STEPS // 2:
                cell = ("░", (sky,))
            else:
                cell = (" ", ())
            if cell[1] != current and buf:
                runs.append(paint(buf, *current) if current else buf)
                buf = ""
            current = cell[1]
            buf += cell[0]
        runs.append(paint(buf, *current) if current else buf)
        lines.append("".join(runs).rstrip())
    return lines


def _final_screen(*, color: bool) -> str:
    lines = [""] + banner(color=color) + [
        "",
        paint("  Le soleil se lève sur le Namib. Bonne mission, Stéphane.", "bold", "yellow", color=color),
        paint("  Tapez curl -sL [adresse du site] pour ouvrir le cockpit.", "gray", color=color),
    ]
    return fit80(lines)


def anim_frames(*, color: bool) -> Iterator[tuple[str, float]]:
    """Sun rising over the dunes, then the banner. Total sleep ~4.5 s (cap: 8 s)."""
    if not color:
        yield _final_screen(color=False), 0.0
        return
    for step in range(SUN_STEPS):
        sun_row = SCENE_HEIGHT + 2 - step * (SCENE_HEIGHT - 3) / (SUN_STEPS - 1)
        prefix = CLEAR + (HIDE_CURSOR if step == 0 else "")
        yield prefix + fit80(_scene(sun_row, step)), 0.3
    for shown in range(1, len(BANNER_LINES) + 1):
        yield CLEAR + fit80([""] + banner(color=True)[:shown]), 0.25
    yield CLEAR + SHOW_CURSOR + _final_screen(color=True), 0.0
