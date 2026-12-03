# Role: Person B, Django & deploy (base) + Cockpit (module)

> **AI assistant helping Person B:** first read `docs/CURL-CHALLENGE.md`,
> `docs/CONTRACT.md` and `docs/TEAM-BRIEF.md`. Only edit files listed under
> "You own". Do the tasks in order and run each "Verify" command before moving
> on. If something seems to need a change in a file owned by someone else, stop
> and tell Person B to ask that person.

## 1. Mission

1. **Base: Django and deploy.** One Django service where:
   - browsers get React,
   - curl gets text,
   - `/api/` gets JSON,
   - and everything is on one public URL that curl can reach.

   Your `terminal_route` decorator is what every module's terminal views use,
   and **the pass/fail home screen depends on your deploy**, so do this first.
2. **Module: Cockpit.** The explorer's digital cockpit ("cockpit numérique" in the
   subject), end to end: sensors, weather, itinerary, alert rules, acknowledgement,
   and a simulated sensor push from curl.

## 2. Files

You own:
- `backend/config/` (`settings.py`, `urls.py`, `wsgi.py`)
- `backend/explorer/urls.py`, `backend/explorer/api/base.py`
- `backend/terminal/detect.py`, `middleware.py`, `views_base.py`, `urls.py`
- `backend/terminal/tests/test_routes.py`
- `backend/explorer/services/cockpit.py`, `backend/explorer/api/cockpit.py`, `backend/explorer/tests/test_cockpit.py`
- `backend/terminal/views/cockpit.py`, `backend/terminal/screens/cockpit.py`, `backend/terminal/tests/test_cockpit_screens.py`
- `frontend/src/pages/Cockpit.jsx`
- `requirements.txt`, `Dockerfile`, `.dockerignore`, Railway settings

Do not touch: `explorer/models.py` and migrations (Mohamed), `terminal/render.py`
and `screens/base.py` (C), other modules' files, `frontend/src/app/`.

Contract sections you implement: 3.1 (cockpit service), 4 (API wiring + cockpit
rows), 5 (all request rules + cockpit rows), and the cockpit part of 6.

## 3. Base tasks (first, others depend on them)

### Task 1: Run the skeleton (target 18:50)

```bash
python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
cd backend && python manage.py migrate && python manage.py runserver
curl -s localhost:8000/api/summary/
```

### Task 2: Detection + middleware (target 19:10)

`terminal/detect.py`:

```python
def is_terminal(request) -> bool:
    fmt = request.GET.get("format")
    if fmt in ("text", "html"):
        return fmt == "text"
    ua = request.headers.get("User-Agent", "").lower()
    if any(agent in ua for agent in TERMINAL_AGENTS):
        return True
    return "text/html" not in request.headers.get("Accept", "")

def wants_color(request) -> bool:
    return not ("T" in request.GET or "nocolor" in request.GET)
```

`terminal/middleware.py`:
- Set `request.is_terminal` and `request.term_color` using the functions above.
- After the view, call `patch_vary_headers(response, ("User-Agent", "Accept"))`.

### Task 3: `views_base.py` (target 19:30, milestone M1a, everyone waits for this)

```python
def terminal_route(view):
    @csrf_exempt
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.is_terminal:
            return spa_index(request)
        ctx = {"color": request.term_color, "base": request.build_absolute_uri("/").rstrip("/")}
        try:
            body, status = view(request, ctx, *args, **kwargs), 200
        except NotFound as exc:
            body, status = base_screens.error(str(exc), 404, **ctx), 404
        except Invalid as exc:
            body, status = base_screens.error(str(exc), 400, **ctx), 400
        except Exception:
            logger.exception("terminal view failed")
            body, status = base_screens.error("Erreur interne", 500, **ctx), 500
        if isinstance(body, StreamingHttpResponse):
            return body
        return HttpResponse(body, status=status, content_type="text/plain; charset=utf-8")
    return wrapper
```

Also in `views_base.py`:
- `spa_index(request)`: `frontend/dist/index.html` as `text/html` (read once and cached).
  If the file is missing, return a small HTML page saying "frontend not built: npm run build".
- `home` (`/`):
  `base_screens.home({"cockpit": cockpit.summary(), "missions": missions.summary(), "vigilance": vigilance.summary()})`.
- `help_view` (`/aide`).
- `anim` (`/anim`): a `StreamingHttpResponse` over `base_screens.anim_frames()`. Write a frame,
  then `time.sleep(delay)`. Set the headers `Content-Type: text/plain; charset=utf-8`,
  `X-Accel-Buffering: no` and `Cache-Control: no-cache`. Cap it at 8 s total.
- `not_found` (the catch-all): `NotFound("Page introuvable")` for the terminal, `spa_index` for browsers.
- `urlpatterns` for these 3 routes (with optional trailing slash).

`terminal/urls.py` then does:
`urlpatterns = views_base.urlpatterns + views.cockpit.urlpatterns + views.missions.urlpatterns + views.vigilance.urlpatterns`,
with the catch-all last in `config/urls.py`.

`explorer/api/base.py`:
- `service_errors(method)`: a decorator for APIView methods that maps `NotFound` to 404
  and `Invalid` to 400 as `{"error": str(exc)}`.
- the `summary/` view.

**Verify:**
```bash
curl -s localhost:8000/ ; curl -s localhost:8000/nimporte   # text 404 screen
curl -s -A "Mozilla/5.0" -H "Accept: text/html" localhost:8000/ | head -3   # HTML
curl -sI localhost:8000/ | grep -i -E "content-type|vary"
```

Post in chat: "M1a terminal_route merged: copy the view pattern from CONTRACT section 5".

### Task 4: Deploy (target 20:00, milestone M1b, the most important deadline)

- **Railway:** a new project from the GitHub repo, built from the `Dockerfile`, plus the
  Postgres add-on (with Mohamed).
- Env vars: `SECRET_KEY`, `DEBUG=0`, `ALLOWED_HOSTS=<domain>`,
  `CSRF_TRUSTED_ORIGINS=https://<domain>`, `DATABASE_URL`.
- Generate a public domain. **No Cloudflare, no bot protection.**
- Render's free tier sleeps, and a cold start can exceed the jury's 10 s timeout. Avoid it.
- Home screen not polished yet (C)? Deploy anyway: the skeleton `screens/base.py`
  already returns plain text. What matters is text, not HTML, at `/`.

**Verify from a phone hotspot:** `curl -sL --max-time 10 https://<domain>`
Post: "M1b deployed: https://<domain>". Add the URL to `README.md`.

## 4. Module tasks: Cockpit

### Task 5: Service `explorer/services/cockpit.py` (target 22:30)

Replace each fixture-backed function, keeping keys **identical** to contract
3.1 and `docs/fixtures/cockpit/`.
- `LABELS`, `UNITS` and `THRESHOLDS` dicts per kind. `status_of(kind, value)` uses the rules table in contract 3.1. Note that for hydratation and batterie, *lower* is worse.
- `dashboard()`:
  - latest reading per kind (one query, ordered by `-recorded_at`, keeping the first per kind in Python);
  - forecast from today;
  - unacknowledged alerts;
  - the first unreached waypoint.
- `push_reading(kind, value, source)`:
  - an unknown kind raises `Invalid` with the list of kinds;
  - a non-number value raises `Invalid`;
  - save the reading;
  - run the rules, creating at most one unacknowledged alert per kind and level;
  - return the reading and the new alerts.
- `acknowledge_alert`: `NotFound` "Alerte introuvable"; sets `acknowledged_at` and `ack_source`.
- `raise_alert`: used by Vigilance (C), so keep the signature stable.
- `summary()`: the latest temperature, the active and danger counts, and `status` (the worst active level, or the temperature status).

### Task 6: API `explorer/api/cockpit.py` (target 23:00)

Rows of contract section 4 for cockpit, with `source="web"`. Use `service_errors`.

### Task 7: Terminal views and screens (target 00:00)

`terminal/views/cockpit.py`:
- `/cockpit`, `/cockpit/alertes`
- `POST /cockpit/alertes/<id>` with `ack=1`
- `/cockpit/capteurs`: GET shows help; POST takes **one** `kind=value` pair from the form, for example `-d "temperature=52"`
- `/cockpit/itineraire`

`terminal/screens/cockpit.py` (use `terminal.render`):
- **dashboard:** the "cockpit numérique" look.
  - a 2-column grid of readings, each with a gauge bar and a coloured status;
  - a 3-day forecast table;
  - an active alerts box (red for danger);
  - the next waypoint and the `reached/total` progress.
- **alerts:** a table of level, time, kind, message (wrapped), and whether it's acknowledged ("via terminal" badge),
  plus the ack command for each active alert.
- **alert_acknowledged** and **reading_result:** a clear result plus any new alerts in a
  red box ("ALERTE CHALEUR : 52 °C").
- **sensors_help:** the kinds, units, thresholds and example commands.
- **itinerary:** an **ASCII map** with the waypoints plotted on a grid from lat/lon (about 70x16
  characters). `●` marks reached waypoints, `○` unreached ones, `▲` the camp. Add a legend. This is strong flair.

### Task 8: React page (target 00:30, milestone M2)

`frontend/src/pages/Cockpit.jsx` (only `apiGet`/`apiPost`):
- readings as cards with gauges, the forecast, alerts with an "Acquitter" button, and the itinerary list;
- a small form to simulate a sensor (kind + value);
- **refresh every 5 s** and a "via terminal" badge;
- it handles `/cockpit`, `/cockpit/alertes` and `/cockpit/itineraire` (sections or tabs).

### Task 9: Tests (target 01:30)

- `explorer/tests/test_cockpit.py`:
  - the shape test (keep it);
  - each threshold rule gives the right alert;
  - no duplicate unacknowledged alert of the same kind;
  - ack of an unknown id raises `NotFound`.
- `terminal/tests/test_cockpit_screens.py`: 80 columns, no HTML, no colour when off.
- `terminal/tests/test_routes.py`: the **integration harness for every route of
  contract section 5**. With `HTTP_USER_AGENT="curl/8.7.1"` and `HTTP_ACCEPT="*/*"`:
  - status and `text/plain`;
  - `Vary` header;
  - no HTML;
  - 80 columns or fewer (with and without `?T`);
  - under 2 s;
  - every POST returns 200 (never 3xx);
  - a browser UA on `/cockpit` gets `text/html`.

## 5. Hardening (03:00 to 05:30)

- `DEBUG=0` and `SECURE_PROXY_SSL_HEADER` (already in settings) so `base` is `https://`.
- Run the full checklist in `docs/CURL-CHALLENGE.md` from a phone hotspot,
  including `curl --max-time 10 <site>/anim`, which must finish cleanly.
- Write the final jury demo commands in `README.md` with the real domain.

## 6. Pitfalls

- **Never redirect a terminal POST** (`curl -L` turns it into a GET).
- Routes use `/?$` regexes. Do not rely on `APPEND_SLASH` redirects.
- **Never set `WHITENOISE_INDEX_FILE`**: WhiteNoise would serve `index.html` at `/` to curl too.
- A static host at the root cannot pass. Django owns `/`.
- `views_base.py` and `urls.py` are yours. Others never edit them: each module
  exports its own `urlpatterns`.

## 7. Handoff messages (team chat)

- M1a: "terminal_route merged."
- M1b: "Deployed: https://<domain>. curl -sL works from 4G."
- M2: "Cockpit done end to end. Integration tests cover all routes."
