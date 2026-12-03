# Production: https://bytestorm.nuit2026.com

Shared team VPS (Ubuntu 24.04, Contabo), behind Cloudflare. Défi 5 owns **only
port 8005**. Never touch port 8000 (`app.service`, defi2018) or the other Nginx
sites.

| What | Where |
|---|---|
| Code | `/var/www/DefiS5-ByteStorm` (branch `feat/ui-polish`, GitHub over SSH) |
| Secrets | `/var/www/DefiS5-ByteStorm/.env` (mode 600, never committed) |
| Service | `defis5.service`: gunicorn on `127.0.0.1:8005`, 3 workers x 4 threads |
| Database | Postgres 16 on the VPS, database and role `defis5` |
| Nginx | `/etc/nginx/sites-available/bytestorm.nuit2026.com` proxies to 8005 (`proxy_buffering off` for `/anim`) |
| Port register | `/var/www/ports.txt`: `DefiS5-ByteStorm 8005 bytestorm.nuit2026.com` |

## Rules

- Always use **https** in demo commands. `http://` is redirected (301), and
  `curl -L` turns a POST into a GET on that redirect, so the jury would see the
  wrong screen.
- Cloudflare: Bot Fight Mode must stay off and HTML must never be cached
  (`cf-cache-status: DYNAMIC`). Check with `curl -sI https://bytestorm.nuit2026.com`.
- `seed_namib` resets all data. Run it on production for the last time at 06:30.

## Redeploy (no sudo needed)

```bash
ssh bytestorm@77.216.173.8
```

```bash
cd /var/www/DefiS5-ByteStorm && git pull -q && .venv/bin/pip install -q -r requirements.txt && (cd frontend && npm ci --no-audit --no-fund && npm run build) && cd backend && ../.venv/bin/python manage.py migrate --noinput && ../.venv/bin/python manage.py collectstatic --noinput
```

Reload gunicorn without sudo (it runs as `bytestorm`; HUP reloads the code):

```bash
kill -HUP "$(systemctl show defis5 -p MainPID --value)"
```

A full restart needs sudo (run it yourself): `sudo systemctl restart defis5`.

## Keep the demo alive until 11 December (crontab of `bytestorm`, no sudo)

The seed data is tied to "today": without this, `/missions`, the forecast and the 24 h trend lines
would be empty a few days after the night. Times are the VPS time (CET); Windhoek is CET+1.

```
# DefiS5 (port 8005 only)
5 * * * * cd /var/www/DefiS5-ByteStorm/backend && ../.venv/bin/python manage.py tick_namib >> $HOME/defis5-cron.log 2>&1
0 4 * * * cd /var/www/DefiS5-ByteStorm/backend && ../.venv/bin/python manage.py seed_namib >> $HOME/defis5-cron.log 2>&1
```

- `tick_namib` (every hour): one simulated reading per sensor, no alert.
- `seed_namib` (04:00 CET = 05:00 Windhoek, daily): today's tasks, forecast and alerts again.
  It wipes the previous day's terminal actions.
- Check: `crontab -l`, `tail ~/defis5-cron.log`. Remove after 11 December: `crontab -r`.

## First install (done 2026-12-03)

`~/defis5-root-setup.sh` on the VPS (run once with `sudo`): creates the
Postgres role and database, `defis5.service`, and the Nginx proxy, with a backup
of the old site config (`*.bak-20261203-220728`).
