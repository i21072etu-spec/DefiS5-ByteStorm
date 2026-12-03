"""Owner: Person C (docs/roles/ROLE-front-flair.md, tasks 3 and flair).

home, help, error, anim_frames. Pure Python: uses terminal.render / terminal.banner only.
The plain-text versions below are deploy fallbacks; replace them with the real layout.
"""

from collections.abc import Iterator

ROUTES = [
    ("/cockpit", "Tableau de bord : capteurs, météo, alertes"),
    ("/cockpit/alertes", "Alertes (acquitter : -d \"ack=1\" .../alertes/[id])"),
    ("/cockpit/itineraire", "Itinéraire et carte"),
    ("/missions", "Tâches du jour (valider : -d \"fait=1\" .../missions/[id])"),
    ("/sortie", "Paquetage de sortie (-d \"item=radio-sat&charge=90\")"),
    ("/vigilance", "Test de vigilance (-d \"reponses=b,a,c\")"),
    ("/qg", "Rapport au QG, Star Command"),
    ("/aide", "Aide"),
]


def home(summaries: dict, *, color: bool, base: str) -> str:
    # TODO(Person C, task 3): banner, 3 purpose lines, module status, commands box.
    lines = [
        "NAMIB COCKPIT",
        "",
        "Assistant numérique d'un explorateur seul 121 jours dans le désert du Namib.",
        "Capteurs, météo, alertes, tâches, paquetage et test de vigilance.",
        "Tout fonctionne aussi depuis un terminal, via une simple liaison texte.",
        "",
        "Commandes :",
    ]
    lines += [f"  curl -sL {base}{path}" for path, _ in ROUTES]
    return "\n".join(lines) + "\n"


def help(*, color: bool, base: str) -> str:
    # TODO(Person C, task 3)
    lines = ["AIDE", ""]
    for path, desc in ROUTES:
        lines += [f"  curl -sL {base}{path}", f"      {desc}"]
    lines += ["", "  Ajoutez ?T pour retirer les couleurs. Windows : curl.exe"]
    return "\n".join(lines) + "\n"


def error(message: str, status: int, *, color: bool, base: str) -> str:
    # TODO(Person C, task 3)
    return f"ERREUR {status} : {message}\n\nAide : curl -sL {base}/aide\n"


def anim_frames(*, color: bool) -> Iterator[tuple[str, float]]:
    # TODO(Person C, flair): <= 8 s total, last frame is a clean static screen.
    yield ("NAMIB COCKPIT\n", 0.0)
