# DefiS5-ByteStorm: Namib Cockpit

Nuit de l'Info 2026. The digital assistant of an explorer alone in the Namib
desert (national subject "Sujet 2 Explorateur"), built with Django REST, React
and PostgreSQL. It has three modules: **Cockpit**, **Missions** and **Vigilance**.

The app also serves a terminal version for the challenge **"curl-moi ça"**.
`curl -sL https://bytestorm.nuit2026.com` returns the app as 80-column text, while a browser
on the same URL gets the React site.

## Start here (everyone)

1. Read `docs/TEAM-BRIEF.md` (3 minutes: who does what, the order of the night).
2. Read `docs/CURL-CHALLENGE.md` (rules, scoring, traps).
3. Read `docs/CONTRACT.md` (interfaces, file ownership, git rules).
4. Follow **your** role doc, task by task:

| Who | Role doc | Base layer + module | Branch |
|---|---|---|---|
| Mohamed | `docs/roles/ROLE-database.md` | Database + **Missions** | `feat/db-missions` |
| Person B | `docs/roles/ROLE-backend.md` | Django and deploy + **Cockpit** | `feat/backend-cockpit` |
| Person C | `docs/roles/ROLE-front-flair.md` | React shell and terminal look + **Vigilance** | `feat/front-vigilance` |

Using an AI assistant? Give it `docs/TEAM-BRIEF.md`, `docs/CURL-CHALLENGE.md`,
`docs/CONTRACT.md` and your role doc before asking for code. Every TODO in the
code names its owner and task number.

## Run locally

```bash
# Backend (from repo root)
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
cd backend && python manage.py migrate && python manage.py runserver   # :8000

# Optional local Postgres (otherwise SQLite is used)
docker compose up -d db

# Frontend (second terminal)
cd frontend && npm install
VITE_USE_MOCKS=1 npm run dev     # :5173, data from docs/fixtures
npm run dev                      # :5173, real API via the /api proxy

# Tests
cd backend && python manage.py test
```

Until the real code lands, every service in `backend/explorer/services/`
returns the sample data in `docs/fixtures/<module>/`, so the API, terminal
screens and React pages can be built from the first minute.

## Layout

```
backend/config/       Django settings and root URLs              (Person B)
backend/explorer/     models, seed, services/ and api/ per module (see CONTRACT)
backend/terminal/     curl detection, views/ and screens/ per module, render.py
frontend/src/app/     router, layout, API client, mocks, theme   (Person C)
frontend/src/pages/   one page per module                        (module owner)
docs/                 brief, challenge, contract, roles, fixtures
```

## Production

Live at **https://bytestorm.nuit2026.com** (shared team VPS, gunicorn on port 8005 only,
Nginx + Cloudflare in front, curl not blocked, HTML never cached). Django serves `/api/`,
the terminal screens and the React build on one domain. Setup, redeploy and rules:
`docs/ui-polish/DEPLOY.md`. One-command check: `bash docs/ui-polish/jury-check.sh`.

## Jury demo

Always `https://`: an `http://` POST is redirected and curl turns it into a GET.

```bash
SITE=https://bytestorm.nuit2026.com
curl -sL $SITE                                         # home: purpose, status, next action
curl -sL $SITE/aide                                    # every page and action
curl -sL $SITE/cockpit                                 # sensors, gauges, alerts, weather
curl -sL $SITE/cockpit/alertes                         # alert log
curl -sL $SITE/cockpit/itineraire                      # ASCII map, km per leg
curl -sL -d "temperature=52" $SITE/cockpit/capteurs    # simulated sensor raises a heat alert
curl -sL $SITE/missions                                # tasks of the day
curl -sL -d "fait=1" $SITE/missions/22                 # MAIN ACTION, then open $SITE/missions
curl -sL $SITE/sortie                                  # is the pack ready?
curl -sL -d "item=trousse&present=1" $SITE/sortie      # fix the pack
curl -sL $SITE/vigilance                               # 3-question vigilance test
curl -sL -d "reponses=b,a,a" $SITE/vigilance           # result, alert, report to HQ
curl -sL $SITE/qg                                      # Star Command
curl -sL $SITE/sms                                     # mission state in one 160-char satellite SMS
curl -sN $SITE/anim                                    # sunrise over the dunes (5 s)
curl -sL "$SITE/?T"                                    # same screen, no colours
```

Then in a browser (refreshes every 5 s):
1. `$SITE/missions`: task 22 done, with the "via terminal" badge.
2. `$SITE/cockpit`: the new heat and vigilance alerts.
3. `$SITE/qg`: the vigilance test just sent from the terminal.
