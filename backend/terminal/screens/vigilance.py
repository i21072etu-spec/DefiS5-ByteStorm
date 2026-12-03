"""Owner: Person C (docs/roles/ROLE-front-flair.md, task 6). Pure Python, uses terminal.render.

Screens: test, test_result, hq (CONTRACT section 6).
"""

from terminal.render import (WIDTH, bar, box, fit80, footer, header, paint, pad, plural, status_badge,
                             table, verdict, wrap)

KIND_LABEL = {"attention": "Attention", "calcul": "Calcul", "logique": "Logique"}
LEVEL_LABEL = {"ok": "OK", "fatigue": "Fatigue", "danger": "Danger", "inconnu": "Inconnu"}
LEVEL_STYLE = {"ok": "green", "fatigue": "yellow", "danger": "red", "inconnu": "gray"}
VERDICT = {
    "ok": ("✔  VIGILANCE OK", "green"),
    "fatigue": ("▲  FATIGUE", "yellow"),
    "danger": ("✘  DANGER", "red"),
}
SOURCE_LABEL = {"terminal": "via terminal", "web": "site web", "seed": "historique",
                "auto": "contrôle auto"}

NAV = [
    ("/vigilance", "Nouveau test"),
    ("/qg", "Rapport au QG"),
    ("/cockpit", "Tableau de bord"),
    ("/", "Accueil"),
]

INNER = WIDTH - 4


def _date_time(iso: str | None) -> str:
    """'2026-12-04T06:05:00+02:00' -> '04/12 06:05'."""
    if not iso:
        return "?"
    return f"{iso[8:10]}/{iso[5:7]} {iso[11:16]}"


def _command(data: str, url: str, *, color: bool) -> list[str]:
    """A copy-pasteable `curl -d`, split with a shell continuation when too wide."""
    one = f'  curl -d "{data}" {url}'
    if len(one) <= WIDTH:
        return [paint(one, "cyan", color=color)]
    return [paint(f'  curl -d "{data}" \\', "cyan", color=color), paint(f"       {url}", "cyan", color=color)]


def _verdict(level: str, *, color: bool) -> list[str]:
    text, style = VERDICT.get(level, VERDICT["danger"])
    return verdict(text, style, color=color)


def test(t: dict, *, color: bool, base: str) -> str:
    lines = header("TEST DE VIGILANCE", f"{plural(t['total'], 'question', 'questions')} · 15 min",
                   color=color)
    lines += [paint("Trois questions rapides. Le QG est prévenu si la vigilance baisse.", "gray", color=color),
              ""]
    for q in t["questions"]:
        body = wrap(q["text"], INNER) + [""]
        body += [f"{paint(c['letter'] + ')', 'bold', 'yellow', color=color)} {c['text']}" for c in q["choices"]]
        title = f"Question {q['n']}/{t['total']} · {KIND_LABEL.get(q['kind'], q['kind'])}"
        lines += box(title, body, color=color)
    lines += ["", paint("Répondre (remplacez chaque ? par a, b ou c) :", "bold", color=color)]
    marks = ",".join("?" * t["total"])
    lines += _command(f"reponses={marks}&test={t['test_id']}", f"{base}/vigilance", color=color)
    lines += [paint("  Ce test est valable 15 minutes.", "gray", color=color), ""]
    lines += footer(NAV[1:], color=color, base=base)
    return fit80(lines)


def test_result(res: dict, *, color: bool, base: str) -> str:
    lines = header("VIGILANCE", f"score {res['score']}/{res['total']}", color=color)
    lines += _verdict(res["level"], color=color) + [""]
    lines.append(paint(f"  Score : {res['score']}/{res['total']}", "bold", color=color))
    lines.append("")
    for d in res["details"]:
        if d["ok"]:
            lines.append(f"  {paint('✔', 'green', color=color)} Question {d['n']} : {d['given']}")
        else:
            lines.append(f"  {paint('✘', 'red', color=color)} Question {d['n']} : {d['given']}"
                         + paint(f"  (bonne réponse : {d['correct']})", "gray", color=color))
    lines.append("")
    if res["sent_to_hq"]:
        lines.append(paint("  ● Rapport transmis au QG (Star Command).", "green", color=color))
    alert = res.get("alert")
    if alert:
        style = "red" if alert["level"] == "danger" else "yellow"
        lines.append(paint(f"  ▲ Alerte envoyée au cockpit (n°{alert['id']}) :", style, "bold", color=color))
        lines += [paint(f"    {line}", style, color=color) for line in wrap(alert["message"], WIDTH - 4)]
        lines += ["", paint("Acquitter l'alerte :", "bold", color=color)]
        lines += _command("ack=1", f"{base}/cockpit/alertes/{alert['id']}", color=color)
    lines += ["", paint("  Le site web affiche déjà ce résultat (rafraîchi toutes les 5 s) :", "gray", color=color),
              paint(f"  {base}/qg", "underline", color=color), ""]
    lines += footer(NAV, color=color, base=base)
    return fit80(lines)


def _temperature(c: dict) -> str:
    """Same wording as the home screen: a reason word when the temperature is the cause."""
    if c.get("temperature") is None:
        return "--"
    text = f"{c['temperature']:.1f} °C"
    if c["status"] == "danger" and not c["danger_alerts"]:
        text += " critique"
    elif c["status"] == "warning" and not c["active_alerts"]:
        text += " élevée"
    return text


def _alerts_text(c: dict) -> str:
    if not c["active_alerts"]:
        return "aucune alerte active"
    text = plural(c["active_alerts"], "alerte active", "alertes actives")
    if c["danger_alerts"]:
        text += f" dont {c['danger_alerts']} danger"
    return text


def _module_line(name: str, status: str, text: str, *, color: bool) -> str:
    return f"  {paint(pad(name, 10), 'bold', color=color)} {pad(status_badge(status, color=color), 12)} {text}"


def hq(report: dict, *, color: bool, base: str) -> str:
    e = report["explorer"]
    c, m = report["cockpit"], report["missions"]

    head = [
        f"Explorateur : {paint(e['name'], 'bold', color=color)}",
        f"Mission     : {e['mission']}",
        f"Jour        : {paint(bar(e['day'], e['days_total'], 40), 'yellow', color=color)}"
        f"  {e['day']}/{e['days_total']}",
        f"Vigilance   : {status_badge(report['status'], color=color)}",
    ]
    lines = header("RAPPORT AU QG", f"jour {e['day']}/{e['days_total']}", color=color)
    lines += box("STAR COMMAND", head, color=color, style="cyan") + [""]

    tasks_ok = m["tasks_total"] and m["tasks_done"] == m["tasks_total"]
    last = report.get("last_test")
    if last:
        vig = (f"dernier test {last['score']}/{last['total']} le {_date_time(last['created_at'])}"
               f" · {SOURCE_LABEL.get(last['source'], last['source'])}")
    else:
        vig = "aucun test aujourd'hui"
    lines += [
        paint("  SYNTHÈSE", "bold", "cyan", color=color),
        _module_line("COCKPIT", c["status"], f"{_temperature(c)} · {_alerts_text(c)}", color=color),
        _module_line("MISSIONS", "ok" if tasks_ok and m["pack_ready"] else "warning",
                     f"{m['tasks_done']}/{m['tasks_total']} tâches · "
                     + ("paquetage prêt" if m["pack_ready"] else "paquetage incomplet"), color=color),
        _module_line("VIGILANCE", report["status"], vig, color=color),
        "",
        paint("  HISTORIQUE DES TESTS", "bold", "cyan", color=color),
    ]
    if report["history"]:
        rows = []
        for h in report["history"]:
            level = paint(LEVEL_LABEL.get(h["level"], h["level"]), LEVEL_STYLE.get(h["level"], "gray"), color=color)
            src = SOURCE_LABEL.get(h["source"], h["source"])
            if h["source"] == "terminal":
                src = paint(src, "yellow", color=color)
            rows.append([_date_time(h["created_at"]), f"{h['score']}/{h['total']}", level, src])
        lines += ["  " + line for line in table(["Date", "Score", "Niveau", "Source"], rows, color=color,
                                                 widths=[12, 7, 8, 14])]
    else:
        lines.append(paint("  Aucun test pour l'instant.", "gray", color=color))
    lines += ["", paint("Faire un nouveau test :", "bold", color=color),
              paint(f"  curl -sL {base}/vigilance", "cyan", color=color), ""]
    lines += footer([("/cockpit", "Tableau de bord"), ("/missions", "Tâches du jour"), ("/", "Accueil")],
                    color=color, base=base)
    return fit80(lines)
