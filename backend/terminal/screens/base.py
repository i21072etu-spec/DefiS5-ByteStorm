"""Owner: Person C (docs/roles/ROLE-front-flair.md, tasks 3 and flair).

home, help, error, anim_frames. Pure Python: uses terminal.render / terminal.banner only.
"""

from collections.abc import Iterator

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


def anim_frames(*, color: bool) -> Iterator[tuple[str, float]]:
    # TODO(Person C, flair): <= 8 s total, last frame is a clean static screen.
    yield ("NAMIB COCKPIT\n", 0.0)
