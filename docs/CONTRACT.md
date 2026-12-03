# Team contract (single source of truth)

This file freezes every interface between the three of us. If your code and this
file disagree, this file wins. To change it: propose in the team chat, get a
"yes" from the two others, edit this file **and** `docs/fixtures/` in the same
commit, then announce it.

**The app: "Namib Cockpit"**, a digital assistant for an explorer alone in the
Namib desert (national subject, "Sujet 2 Explorateur"). Three modules, one per
pillar of the subject:

| Module | Subject pillar | Owner |
|---|---|---|
| **Cockpit**: sensors, weather, itinerary, alerts | Cockpit numérique portable | Person B |
| **Missions**: tasks of the day, excursion pack check | Check-list, planification, suivi | Mohamed |
| **Vigilance**: vigilance test, HQ report | Télé-assistance vie | Person C |

- Stack: Django 5 + Django REST Framework, React (Vite), PostgreSQL.
- One deployed service: Django serves `/api/`, the terminal screens and the React
  build, all on the same domain.
- User-facing text (screens, content): **French**. Code and docs: English.
- Time zone: `Africa/Windhoek` (the explorer's local time).

## 1. Ownership

Each person owns **one base layer** and **one module**. Never edit a file you do
not own; ask the owner instead.

| Path | Owner |
|---|---|
| **Base: database** | |
| `backend/explorer/models.py`, `migrations/`, `admin.py` | Mohamed (only Mohamed runs `makemigrations`) |
| `backend/explorer/management/commands/seed_namib.py` | Mohamed |
| `backend/explorer/services/__init__.py` (exceptions, fixture loader) | Mohamed |
| `docker-compose.yml`, DB lines of `.env.example` | Mohamed |
| **Base: Django and deploy** | |
| `backend/config/` (settings, root urls, wsgi) | Person B |
| `backend/explorer/urls.py`, `backend/explorer/api/base.py` | Person B |
| `backend/terminal/detect.py`, `middleware.py`, `views_base.py`, `urls.py` | Person B |
| `backend/terminal/tests/test_routes.py` | Person B |
| `requirements.txt`, `Dockerfile`, `.dockerignore`, hosting settings | Person B |
| **Base: React shell and terminal look** | |
| `frontend/src/app/` (router, layout, API client, theme), `frontend/src/pages/Home.jsx` | Person C |
| `frontend/package.json`, `frontend/vite.config.js` | Person C (ask before adding a package) |
| `backend/terminal/render.py`, `banner.py`, `screens/base.py` | Person C |
| `backend/terminal/tests/test_render.py`, `test_base_screens.py` | Person C |
| **Module: Missions** | Mohamed |
| `backend/explorer/services/missions.py`, `api/missions.py`, `tests/test_missions.py` | |
| `backend/terminal/views/missions.py`, `screens/missions.py`, `tests/test_missions_screens.py` | |
| `frontend/src/pages/Missions.jsx`, `frontend/src/pages/Sortie.jsx` | |
| **Module: Cockpit** | Person B |
| `backend/explorer/services/cockpit.py`, `api/cockpit.py`, `tests/test_cockpit.py` | |
| `backend/terminal/views/cockpit.py`, `screens/cockpit.py`, `tests/test_cockpit_screens.py` | |
| `frontend/src/pages/Cockpit.jsx` | |
| **Module: Vigilance** | Person C |
| `backend/explorer/services/vigilance.py`, `api/vigilance.py`, `tests/test_vigilance.py` | |
| `backend/terminal/views/vigilance.py`, `screens/vigilance.py`, `tests/test_vigilance_screens.py` | |
| `frontend/src/pages/Vigilance.jsx`, `frontend/src/pages/Qg.jsx` | |
| **Shared (change only by agreement)** | |
| `docs/`, `README.md`, `backend/explorer/tests/helpers.py`, `backend/terminal/tests/helpers.py` | Everyone |

### Import rules (keep the layers clean)

```
frontend pages            -> frontend/src/app/api.js only (HTTP /api/...)
explorer/api/<module>.py  -> explorer.services.<module>
terminal/views/<module>   -> explorer.services.<module>, terminal.screens.<module>, terminal.views_base
terminal/screens/*        -> terminal.render, terminal.banner only (pure functions on dicts)
explorer/services/*       -> explorer.models
```

- Only `explorer/services/*` imports `explorer.models`.
- Services of different modules talk only through the functions below
  (`cockpit.raise_alert`, `<module>.summary`).

## 2. Data model (`backend/explorer/models.py`, Mohamed)

All writes record who did them in a `*source` field: `"web"`, `"terminal"`,
`"capteur"` (simulated sensor) or `"seed"`.

```
SensorReading  kind        Char(20) choices: temperature, humidite, vent,
                                     frequence_cardiaque, hydratation, batterie_robot
               value       Float
               unit        Char(10)            "°C", "%", "km/h", "bpm"
               recorded_at DateTime (default now, indexed)
               source      Char(10)
               Meta: ordering ["-recorded_at"]

Forecast       day         Date (unique)
               t_min, t_max Float
               wind_kmh    Float
               humidity_pct PositiveSmallInt
               summary     Char(80)
               Meta: ordering ["day"]

Waypoint       order       PositiveSmallInt (unique)
               name        Char(60)
               lat, lon    Float
               reached     Bool (default False)
               Meta: ordering ["order"]

Alert          level       Char(10) choices: info, warning, danger
               kind        Char(15) choices: chaleur, orage, serpent, batterie, vigilance, autre
               message     Char(160)
               source      Char(10)
               created_at  DateTime (auto_now_add)
               acknowledged_at DateTime (null)
               ack_source  Char(10) (blank)
               Meta: ordering ["-created_at"]

Task           title       Char(80)
               category    Char(15) choices: sante, maintenance, securite, camp
               scheduled_for Date (indexed)
               recurrence  Char(10) choices: once, daily (default once)
               notes       Text (blank)
               done_at     DateTime (null)
               done_source Char(10) (blank)
               Meta: ordering ["scheduled_for", "category", "id"]

PackItem       slug        Slug(30, unique)     "radio-sat", "eau", ...
               name        Char(60)
               category    Char(15) choices: communication, eau, vivres, securite, technique
               required    Bool (default True)
               present     Bool (default False)
               charge_pct  PositiveSmallInt (null: not a device)
               min_charge_pct PositiveSmallInt (null)
               updated_at  DateTime (auto_now)
               updated_source Char(10) (blank)
               Meta: ordering ["category", "name"]

VigilanceQuestion kind     Char(10) choices: attention, calcul, logique
               text        Char(160)
               choice_a, choice_b, choice_c Char(60)
               correct_letter Char(1)  "a" | "b" | "c"

VigilanceTest  test_id     Char(40)             e.g. "4-9-2" (question ids)
               answers     Char(20)             e.g. "b,a,c"
               score, total PositiveSmallInt
               level       Char(10) choices: ok, fatigue, danger
               source      Char(10)
               created_at  DateTime (auto_now_add)
               Meta: ordering ["-created_at"]
```

## 3. Services (plain dicts in and out)

Every function returns JSON-serialisable `dict`/`list` (dates as ISO strings),
never model instances. Exact sample outputs:
`docs/fixtures/<module>/<function>.json`. All keys are always present.

Shared, in `backend/explorer/services/__init__.py` (Mohamed):

```python
class ServiceError(Exception): ...   # base
class NotFound(ServiceError): ...    # -> HTTP 404
class Invalid(ServiceError): ...     # -> HTTP 400 (bad input; message in French)
SOURCES = ("web", "terminal")        # what views/API may pass as `source`
```

### 3.1 Cockpit: `explorer/services/cockpit.py` (Person B)

```python
def dashboard() -> dict
def list_alerts(active_only: bool = False) -> list[dict]
def acknowledge_alert(alert_id: int, source: str) -> dict          # NotFound
def push_reading(kind: str, value: str | float, source: str) -> dict  # Invalid
def raise_alert(kind: str, level: str, message: str, source: str) -> dict
def itinerary() -> list[dict]
def summary() -> dict
```

```text
reading   = {kind, label, value, unit, status, recorded_at}      # status: ok|warning|danger
alert     = {id, level, kind, message, source, created_at, acknowledged, acknowledged_at, ack_source}
waypoint  = {order, name, lat, lon, reached}

dashboard()        -> {updated_at, readings: [reading], forecast: [{day, t_min, t_max,
                       wind_kmh, humidity_pct, summary}], alerts_active: [alert],
                       next_waypoint: waypoint | null, waypoints_reached, waypoints_total}
list_alerts()      -> [alert]                       # newest first
acknowledge_alert()-> alert
push_reading()     -> {reading, new_alerts: [alert]}
raise_alert()      -> alert
itinerary()        -> [waypoint]
summary()          -> {temperature, active_alerts, danger_alerts, status}   # status: ok|warning|danger
```

Alert rules run inside `push_reading` (one alert per rule, not repeated while an
unacknowledged alert of the same kind exists):

| Reading | Warning | Danger | Alert kind |
|---|---|---|---|
| temperature (°C) | >= 45 | >= 50 | chaleur |
| hydratation (%) | <= 50 | <= 35 | chaleur |
| frequence_cardiaque (bpm) | >= 130 | >= 150 | chaleur |
| vent (km/h) | >= 50 | >= 70 | orage |
| batterie_robot (%) | <= 30 | <= 15 | batterie |

The same thresholds give each reading's `status`.

### 3.2 Missions: `explorer/services/missions.py` (Mohamed)

```python
def list_tasks(day: str | None = None) -> dict      # day "YYYY-MM-DD", default today; Invalid
def get_task(task_id: int) -> dict                  # NotFound
def complete_task(task_id: int, done: bool, source: str) -> dict   # NotFound
def pack_status() -> dict
def update_pack_item(slug: str, present: bool | None, charge_pct: int | None,
                     source: str) -> dict           # NotFound (slug), Invalid (charge 0..100)
def summary() -> dict
```

```text
task          = {id, title, category, scheduled_for, recurrence, done, done_at, done_source}
item          = {slug, name, category, required, present, charge_pct, min_charge_pct,
                 ok, updated_at, updated_source}
                 # ok = present and (charge_pct is null or charge_pct >= min_charge_pct)

list_tasks()      -> {day, done, total, tasks: [task]}
get_task()        -> task + {notes}
complete_task()   -> {task: task + {notes}, progress: {done, total}}
pack_status()     -> {ready, items: [item], missing: [name], low_charge: [name]}
                     # ready = every required item is ok
update_pack_item()-> {updated: item, ready, missing, low_charge}
summary()         -> {tasks_done, tasks_total, pack_ready}
```

### 3.3 Vigilance: `explorer/services/vigilance.py` (Person C)

```python
def get_test() -> dict
def submit_test(answers: str, test_id: str | None, source: str) -> dict   # Invalid
def hq_report() -> dict
def summary() -> dict
```

- `get_test()` picks 3 questions (one per kind) **deterministically for the
  current 15-minute slot**, so a later curl POST without `test_id` is scored
  against the same questions. `test_id` = question ids joined by `-`.
- `answers` = `"b,a,c"` (letters a-c, case-insensitive, spaces ignored).
  The wrong count or bad letters raise `Invalid`.
- Level: 3/3 gives `ok`, 2/3 gives `fatigue`, and 0 or 1 gives `danger`. Fatigue raises a
  `warning` alert and danger a `danger` alert, both via `cockpit.raise_alert("vigilance", ...)`.

```text
get_test()    -> {test_id, total, questions: [{n, kind, text, choices: [{letter, text}]}]}
submit_test() -> {test_id, score, total, level, details: [{n, given, correct, ok}],
                  alert: alert | null, sent_to_hq}
hq_report()   -> {explorer: {name, mission, day, days_total}, status,
                  last_test: {score, total, level, source, created_at} | null,
                  history: [{score, total, level, source, created_at}],
                  cockpit: cockpit.summary(), missions: missions.summary()}
summary()     -> {status, last_score, last_total, tests_today}   # status: ok|fatigue|danger|inconnu
```

Performance: every service function answers in under 100 ms on seeded data
(no queries in loops).

## 4. REST API (`/api/`)

Each module owner writes `explorer/api/<module>.py` exporting `urlpatterns`;
Person B's `explorer/urls.py` includes them. Responses are the service output as
JSON, unchanged. Errors: `{"error": "<message>"}`, with status 404 for `NotFound`
and 400 for `Invalid`. POST bodies are JSON. API writes always pass `source="web"`.

| Method | Path | Body | Service | Owner |
|---|---|---|---|---|
| GET | `/api/summary/` | | `{cockpit, missions, vigilance}` summaries | B |
| GET | `/api/cockpit/` | | `dashboard()` | B |
| GET | `/api/cockpit/alertes/?actives=1` | | `list_alerts(active_only)` | B |
| POST | `/api/cockpit/alertes/<id>/` | `{}` | `acknowledge_alert` | B |
| POST | `/api/cockpit/capteurs/` | `{"kind", "value"}` | `push_reading` | B |
| GET | `/api/cockpit/itineraire/` | | `itinerary()` | B |
| GET | `/api/missions/?day=YYYY-MM-DD` | | `list_tasks` | Mohamed |
| GET | `/api/missions/<id>/` | | `get_task` | Mohamed |
| POST | `/api/missions/<id>/` | `{"fait": true}` | `complete_task` | Mohamed |
| GET | `/api/sortie/` | | `pack_status()` | Mohamed |
| POST | `/api/sortie/` | `{"item", "present"?, "charge"?}` | `update_pack_item` | Mohamed |
| GET | `/api/vigilance/` | | `get_test()` | C |
| POST | `/api/vigilance/` | `{"test_id"?, "reponses": "b,a,c"}` | `submit_test` | C |
| GET | `/api/qg/` | | `hq_report()` | C |

## 5. Shared URLs: browser vs terminal

The **same path** shows the React page in a browser and the text screen in curl.

| Path | Terminal screen | React page | Owner |
|---|---|---|---|
| `/` | `base.home(summaries)` | `Home.jsx` | view B, screen C |
| `/aide` | `base.help()` | (none) | view B, screen C |
| `/anim` | `base.anim_frames()` streamed | (none) | view B, screen C |
| `/cockpit` | `cockpit.dashboard(d)` | `Cockpit.jsx` | B |
| `/cockpit/alertes` | `cockpit.alerts(list)` | `Cockpit.jsx` (alerts section) | B |
| `POST /cockpit/alertes/<id>` `ack=1` | `cockpit.alert_acknowledged(alert)` | (API) | B |
| `/cockpit/capteurs` GET | `cockpit.sensors_help()` | (none) | B |
| `POST /cockpit/capteurs` `temperature=52` | `cockpit.reading_result(res)` | (API) | B |
| `/cockpit/itineraire` | `cockpit.itinerary(waypoints)` | `Cockpit.jsx` (map section) | B |
| `/missions` (`?jour=YYYY-MM-DD`) | `missions.tasks(data)` | `Missions.jsx` | Mohamed |
| `/missions/<id>` GET | `missions.task_detail(task)` | `Missions.jsx` | Mohamed |
| `POST /missions/<id>` `fait=1` (or `0`) | `missions.task_done(res)` | (API) | Mohamed |
| `/sortie` GET | `missions.pack(status)` | `Sortie.jsx` | Mohamed |
| `POST /sortie` `item=radio-sat&present=1&charge=90` | `missions.pack_updated(res)` | (API) | Mohamed |
| `/vigilance` GET | `vigilance.test(t)` | `Vigilance.jsx` | C |
| `POST /vigilance` `reponses=b,a,c` (`&test=...`) | `vigilance.test_result(res)` | (API) | C |
| `/qg` | `vigilance.hq(report)` | `Qg.jsx` | C |
| anything else | `base.error("Page introuvable", 404)` | React 404 | B |

Terminal request rules (implemented once by Person B in `views_base.py`):
- Paths accept an optional trailing slash.
- POST bodies are form-encoded (`curl -d`). Writes from terminal views pass `source="terminal"`.
- POST answers **200 with a result screen**. Never redirect.
- CSRF-exempt.
- `?T` or `?nocolor` sets `color=False`.
- Headers: `Content-Type: text/plain; charset=utf-8` and `Vary: User-Agent, Accept`.
- `NotFound` becomes a 404 `base.error` screen and `Invalid` a 400 one, still as text.

### Terminal view pattern (every module owner writes views like this)

```python
# backend/terminal/views/<module>.py
from django.urls import re_path
from explorer.services import missions as svc
from terminal.screens import missions as scr
from terminal.views_base import terminal_route

@terminal_route
def task_detail(request, ctx, task_id):
    if request.method == "POST":
        done = request.POST.get("fait", "1") != "0"
        return scr.task_done(svc.complete_task(int(task_id), done, "terminal"), **ctx)
    return scr.task_detail(svc.get_task(int(task_id)), **ctx)

urlpatterns = [
    re_path(r"^missions/(?P<task_id>\d+)/?$", task_detail),
]
```

`terminal_route` (Person B) sends browsers to the React `index.html`, builds
`ctx = {"color": bool, "base": "https://site"}`, turns the returned `str` into a
`text/plain` response and maps service errors to error screens.

## 6. Terminal rendering

### `backend/terminal/render.py` (Person C, needed by everyone, so first)

```python
WIDTH = 80
def paint(text: str, *styles: str, color: bool = True) -> str
    # styles: bold, dim, italic, underline, red, green, yellow, blue, magenta,
    #         cyan, white, gray; color=False returns text unchanged
def strip_ansi(s: str) -> str
def visible_len(s: str) -> int
def pad(s: str, width: int, align: str = "left") -> str      # by visible length
def wrap(text: str, width: int = WIDTH) -> list[str]
def box(title: str, lines: list[str], *, color: bool, style: str = "cyan",
        width: int = WIDTH) -> list[str]
def table(headers: list[str], rows: list[list[str]], *, color: bool,
          widths: list[int] | None = None) -> list[str]
def bar(value: float, total: float, width: int = 30) -> str  # "██████░░░░"
def status_badge(status: str, *, color: bool) -> str
    # ok|warning|danger|fatigue|inconnu -> "[ OK ]" green, "[ATTENTION]" yellow, "[DANGER]" red ...
def footer(commands: list[tuple[str, str]], *, color: bool, base: str) -> list[str]
    # [("/cockpit", "Tableau de bord"), ...] -> "next commands" lines
def fit80(lines: list[str]) -> str
    # joins with "\n", hard-truncates lines > 80 visible chars,
    # ends with ANSI reset (when colour is used) and a final "\n"
```

### Screens (each returns the whole response body as `str`)

Every screen function takes keyword-only `color: bool` and `base: str` (absolute
site URL, no trailing slash) and ends with `fit80(...)`.

```python
# screens/base.py (Person C)
def home(summaries: dict, *, color, base) -> str     # {"cockpit":…, "missions":…, "vigilance":…}
def help(*, color, base) -> str
def error(message: str, status: int, *, color, base) -> str
def anim_frames(*, color: bool) -> Iterator[tuple[str, float]]
    # yields (text, seconds_to_sleep_after); total sleep <= 8.0 s;
    # last frame = clean static screen ending in "\n"

# screens/cockpit.py (Person B)
def dashboard(d: dict, *, color, base) -> str
def alerts(alerts: list[dict], *, color, base) -> str
def alert_acknowledged(alert: dict, *, color, base) -> str
def sensors_help(*, color, base) -> str
def reading_result(res: dict, *, color, base) -> str
def itinerary(waypoints: list[dict], *, color, base) -> str

# screens/missions.py (Mohamed)
def tasks(data: dict, *, color, base) -> str
def task_detail(task: dict, *, color, base) -> str
def task_done(res: dict, *, color, base) -> str
def pack(status: dict, *, color, base) -> str
def pack_updated(res: dict, *, color, base) -> str

# screens/vigilance.py (Person C)
def test(t: dict, *, color, base) -> str
def test_result(res: dict, *, color, base) -> str
def hq(report: dict, *, color, base) -> str
```

Hard rules for every screen (checked by tests):
- Every line is at most 80 visible characters (with and without colour).
- No `<` followed by a letter (no HTML). Write `[valeur]`, not `<valeur>`.
- Static screens use only SGR colour codes (`ESC[...m`). Cursor movement only in `anim_frames`.
- No emoji. Box drawing (`┌─┐│└┘`), blocks (`█░▒`), `●○▶✔✘` and accents are fine.
- Every screen ends with a `footer(...)` of next commands, so navigation is clear.
- `home` shows the banner, the purpose in **exactly 3 lines**, one status line per
  module, and the command list.

## 7. React

- Routes (Person C, `frontend/src/app/App.jsx`): `/`, `/cockpit/*` (covers
  `/cockpit/alertes` and `/cockpit/itineraire`), `/missions`, `/missions/:id`,
  `/sortie`, `/vigilance`, `/qg`, and a 404. They match section 5.
- `frontend/src/app/api.js` (Person C): `apiGet(path)` and `apiPost(path, body)`.
  With `VITE_USE_MOCKS=1`, they answer from `docs/fixtures` (map in `mocks.js`).
  Pages only use these two functions, with the full paths from section 4
  (`apiGet('/api/cockpit/')`). The shared hook `usePolling(path, ms)` in
  `frontend/src/app/usePolling.js` returns `{data, error, reload}`.
- Pages that show data other people can change from curl (Cockpit, Missions,
  Sortie, Qg) **refresh every 5 s**. This is what proves "visible on both sides" to the jury.
- Anything changed from the terminal shows a small **"via terminal"** badge
  (`source`, `done_source`, `updated_source`, `ack_source` is `"terminal"`).

## 8. Git rules

- Branches: `feat/db-missions` (Mohamed), `feat/backend-cockpit` (Person B),
  `feat/front-vigilance` (Person C).
- Conventional commits: `feat(missions): mark task done from terminal`,
  `fix(cockpit): 404 on unknown alert`.
- `git pull --rebase origin main` before pushing. Merge to `main` at least at
  every milestone; tell the others in chat.
- Never force-push `main`. Never commit `.env`, `node_modules/`, `frontend/dist/`,
  `.venv/`, `db.sqlite3`.

## 9. Milestones (the night ends at 08:01)

| Time | Milestone | Done when |
|---|---|---|
| ~18:45 | M0 | Everyone runs the skeleton locally (`README.md`). |
| ~19:30 | M1a | Models and migration (Mohamed), `render.py` (C), detection and `terminal_route` (B) merged. |
| ~20:00 | M1b | Production URL answers curl with a text home screen. Pass/fail tier secured. |
| ~00:30 | M2 | All 3 modules work end to end: DB, API, terminal screens, React page. Each write is visible on the web. |
| ~04:00 | M3 | Flair: colours, gauges, ASCII itinerary map, `/anim`, React polish. |
| 06:00-07:30 | M4 | Freeze. Full checklist in `docs/CURL-CHALLENGE.md` passes from a phone hotspot. |
