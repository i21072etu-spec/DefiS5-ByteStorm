# Principal app (defi2018): issues found on 2026-12-03 around 00:15

Site: https://defi-principal-bytestorm.nuit2026.com (repo `defi2018`, `app.service`, port 8000).
Found by read-only checks (curl, browser, files on the VPS). **Nothing was changed in defi2018.**
Ordered by impact on the jury.

| # | Problem | Fix (owner: defi2018) | Time |
|---|---|---|---|
| 1 | **Production database empty**: 0 tâches, équipements, sorties, points de carte, robots, alertes. Missions, Sortie, carte and robots look empty to the jury. | `cd /var/www/defi2018/backend && venv/bin/python manage.py init_demo --reset` (README, "une seule fois") | 2 min |
| 2 | **`DJANGO_DEBUG=true` in production** (`backend/.env`). Any 404/500 shows the Django debug page: URL patterns, settings, tracebacks. Check: `curl https://defi-principal-bytestorm.nuit2026.com/api/zzz/` returns "Page not found at /api/zzz/". | Set `DJANGO_DEBUG=False` in `backend/.env`, then `sudo systemctl restart app` | 2 min |
| 3 | **Onboarding blocks the jury**: first visit goes to `/bienvenue` (3-step profile form) before any cockpit. | Add a visible "Passer · profil de démo" button that fills a demo profile | 20 min |
| 4 | **Public write API without authentication** (`POST`/`PUT`/`DELETE` on contacts, tâches, sorties…). Anyone can change or erase the demo before judging. | For the demo: make destructive methods read-only, or require a token header | 20 min |
| 5 | **Health data and emergency contacts** collected with no privacy notice. | One RGPD/consent line on the profile step | 10 min |
| 6 | **Date of birth input** shows `mm/dd/yyyy` (browser locale) on the profile step. | French format (`jj/mm/aaaa`) or day/month/year fields | 15 min |
| 7 | **A decorative glow covers the "Ready" step** of the onboarding stepper at 375 px. | Lower its z-index or move it | 5 min |
| 8 | **`/robots.txt` and `/manifest.webmanifest` return `index.html`** (SPA fallback). No installable manifest, but the subject asks "multi-plateforme". | Add `public/manifest.webmanifest`, `robots.txt`, `<link rel="manifest">` | 15 min |
| 9 | **Google Fonts from the network** (Inter, Space Grotesk, Noto Kufi Arabic): needs connectivity, against the satellite/offline story. | Self-host the fonts or use system fonts | 15 min |
| 10 | **Language follows the browser** (English when the browser is not French). | Default `fr`, keep the switch visible | 5 min |
| 10b | **Favicon**: check it is not the default Vite logo (DefiS5 now uses a sun over dunes, `frontend/public/favicon.svg`, free to reuse). | Replace `public/favicon.svg`, add `apple-touch-icon.png` | 5 min |
| 11 | **Untracked `backend/venv/` and `deploy.sh`** in the server checkout. | Add `venv/` to `.gitignore`, commit `deploy.sh` | 2 min |
| 12 | ~~Nginx site on plain HTTP only~~: fixed meanwhile, the site now also listens on 443 with its own Let's Encrypt certificate. Port 80 still serves the app instead of redirecting to HTTPS. | Optional: redirect 80 to 443 with `return 308` (keeps POST) | 5 min |

## Curl défi ("curl-moi ça") on this domain

The défi says *"Ce n'est pas un second projet. C'est la même application"*: it must run on the
national-subject site. Today `curl -sL https://defi-principal-bytestorm.nuit2026.com` returns HTML,
which fails the eliminatory home check.

Fix without touching defi2018: Nginx sends **only terminal requests** (curl, wget, `Accept`
without `text/html`) of this domain to the DefiS5 terminal app (port 8005). That app reads and writes
**this app's data through its public `/api/`**. Browsers keep the React site unchanged. Script:
`~/defi-principal-terminal.sh` on the VPS (backs up the Nginx site, restores it if `nginx -t` fails).

**Needed from defi2018:** item 1 (seed). Without it, the terminal screens are empty too.
