# Défi "curl-moi ça": submission (paste on the platform before 08:01)

Required by the organizer: root URL, three curl commands in order, team name, contact.
No video, no file. *"Si la commande officielle ne renvoie pas de texte sur la racine, le rendu
n'est pas évalué."*

The URL is the national-subject app (Sujet 2018). Curl on that host is served by the same
terminal as https://bytestorm.nuit2026.com, reading and writing the principal `/api/`.

## To paste

```
Adresse de la racine : https://defi-principal-bytestorm.nuit2026.com

Commandes (dans l'ordre) :
1. curl -sL https://defi-principal-bytestorm.nuit2026.com
2. curl -sL -d "reponses=b,a,a" https://defi-principal-bytestorm.nuit2026.com/vigilance
3. curl -sL https://defi-principal-bytestorm.nuit2026.com/cockpit

Équipe : ByteStorm
Contact : mohasseenn@gmail.com
```

## Why these three commands

1. **Home** (eliminatory): application name `NAMIB COCKPIT`, purpose in 3 lines, status of
   each module, the next action and every command.
2. **Write action** (interaction, 6 points): the vigilance test writes to the principal
   API and the report appears on `/qg` (web and terminal). `/missions` currently has
   **0 tasks** on the principal database, so `fait=1` on a task id is not a live command
   until `init_demo` is run on defi2018.
3. **Cockpit** (flair, 6 points): gauges, 24-hour trend lines, live temperature from the
   principal sensors (23.3 °C at the last check).

## Before submitting

1. Nginx graft (needs sudo; the agent cannot type the VPS password). On the VPS:

```bash
sudo bash ~/defi-principal-terminal.sh
```

Until that runs, `curl https://defi-principal-bytestorm.nuit2026.com` still returns HTML
and the rendu is not evaluated. Check after it:

```bash
curl -sL --max-time 10 https://defi-principal-bytestorm.nuit2026.com | head
```

Must be `text/plain` with `NAMIB COCKPIT`. A browser on the same URL must stay the React
site.

2. Principal `GET /api/taches/` is an empty list and `/sortie` has no outing. Cockpit
   readings work. Optional, owner of defi2018:

```bash
cd /var/www/defi2018/backend && venv/bin/python manage.py init_demo --reset
```

Then a task id can replace command 2 with `curl -sL -d "fait=1" …/missions/<id>`.

Do not re-seed Namib (`seed_namib`) as part of this graft: that database is the other host.
