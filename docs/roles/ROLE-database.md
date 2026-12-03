# Role: Mohamed, Database (base) + Missions (module)

> **AI assistant helping Mohamed:** first read `docs/CURL-CHALLENGE.md`,
> `docs/CONTRACT.md` and `docs/TEAM-BRIEF.md`. Only edit files listed under
> "You own". Do the tasks in order and run each "Verify" command before moving
> on. If something seems to need a change in a file owned by someone else, stop
> and tell Mohamed to ask that person.

## 1. Mission

1. **Base: database.** Every model of the app, the only migrations, realistic
   seed data for all three modules, and the production Postgres. Everyone's
   services read your tables, so models come first.
2. **Module: Missions.** The explorer's tasks of the day and the excursion pack
   check ("check-list, planification, suivi" in the subject), end to end:
   service, API, terminal screens, React pages. **The main jury demo is yours:**
   `curl -d "fait=1" <site>/missions/22`, after which the web page shows the task done "via terminal".

## 2. Files

You own:
- `backend/explorer/models.py`, `migrations/`, `admin.py`
- `backend/explorer/management/commands/seed_namib.py`
- `backend/explorer/services/__init__.py`
- `backend/explorer/services/missions.py`, `backend/explorer/api/missions.py`
- `backend/explorer/tests/test_missions.py`
- `backend/terminal/views/missions.py`, `backend/terminal/screens/missions.py`
- `backend/terminal/tests/test_missions_screens.py`
- `frontend/src/pages/Missions.jsx`, `frontend/src/pages/Sortie.jsx`
- `docker-compose.yml`, DB lines of `.env.example`

Do not touch: `backend/config/`, `explorer/urls.py`, `terminal/views_base.py`,
`terminal/render.py`, other modules' files, `frontend/src/app/`.

Contract sections you implement: 2 (models), 3.2 (missions service), the
missions rows of 4 (API) and 5 (URLs), the missions part of 6 (screens), and 7 (React rules).

## 3. Base tasks (first, others depend on them)

### Task 1: Local database (target 18:50)

```bash
cp .env.example .env
docker compose up -d db
# in .env: DATABASE_URL=postgres://bytestorm:bytestorm@localhost:5432/bytestorm
cd backend && python manage.py migrate
```

No Docker? Leave `DATABASE_URL` empty and SQLite is used locally. Production is Postgres.

### Task 2: All models + migration (target 19:30, milestone M1a)

Transcribe contract section 2 into `explorer/models.py`, field by field:
- Use `choices` lists, the `Meta.ordering` given, and `db_index=True` where it says "indexed".
- Every model gets a short `__str__`.
- Register all models in `admin.py`, with `list_display` on the useful columns.

```bash
cd backend && python manage.py makemigrations explorer && python manage.py migrate
python manage.py test explorer   # shape tests must still pass (they use fixtures)
```

**Done when:** the migration is committed and merged to `main`. Post in chat:
"M1a models merged: git pull && python manage.py migrate".

### Task 3: Seed data for all modules (target 20:45)

`python manage.py seed_namib` **resets and recreates** all data, telling the same
story as `docs/fixtures/`: day 17 of "Seul dans le Namib", hot morning, snake near
camp, pack not ready. Dates are relative to `timezone.localdate()` so the demo is always "today".
- **SensorReading:** the 6 kinds, one reading every 3 hours over the last 4 days,
  with plausible values (temperature 22 to 49 °C, humidity 5 to 15 %, and so on). The latest
  values should equal the dashboard fixture.
- **Forecast:** today plus 2 days (the fixture values).
- **Waypoint:** the 4 fixture waypoints (2 reached).
- **Alert:** the 3 fixture alerts (serpent danger, chaleur warning, and an acknowledged batterie info alert).
- **Task:** the 7 fixture tasks for today, plus 4 or 5 for tomorrow. 2 are done today.
- **PackItem:** the 8 fixture items (trousse missing, telephone low).
- **VigilanceQuestion:** **at least 4 per kind** (attention, calcul, logique),
  each with 3 short choices and one correct letter. Keep questions short, under
  110 characters, because they must fit in a terminal box.
- **VigilanceTest:** the 4 fixture history entries.
- Use `source="seed"` (or the fixture value) everywhere. Wrap everything in `transaction.atomic()`.
- No emoji, no HTML in any text.

**Verify:** run it twice; counts are identical each time:
`python manage.py shell -c "from explorer.models import *; print(Task.objects.count(), PackItem.objects.count(), VigilanceQuestion.objects.count())"`

Post in chat: "Seed merged: python manage.py seed_namib".

### Task 4: Production database (with Person B, target 21:00)

Add the Postgres add-on on Railway and give `DATABASE_URL` to the web service
(B's start command runs `migrate`). Run `python manage.py seed_namib` once
from the Railway shell.

**Done when:** `curl -sL <prod>/missions` shows the seeded tasks (once task 7 is in).

## 4. Module tasks: Missions

### Task 5: Service `explorer/services/missions.py` (target 22:30)

Replace each fixture-backed function, keeping signatures and keys **identical** to
contract 3.2 and `docs/fixtures/missions/`.
- `list_tasks(day)`: parse `"YYYY-MM-DD"` (raise `Invalid` "Date invalide (AAAA-MM-JJ)"), default `timezone.localdate()`, plus counts.
- `get_task` / `complete_task`: raise `NotFound` "Tâche introuvable".
  - `done=True` sets `done_at=now` and `done_source=source`.
  - `done=False` clears both.
- `pack_status`: compute `ok`, `ready`, `missing`, `low_charge` in Python from one query.
- `update_pack_item(slug, present, charge_pct, source)`:
  - an unknown slug raises `NotFound` with the list of valid slugs in the message;
  - a charge outside 0 to 100 raises `Invalid`;
  - only update the fields that are not `None`.
- `summary()`: today's counts and `pack_ready`.
- Dates go out as ISO strings via `.isoformat()`; `None` stays `None`.

**Verify:** `cd backend && python manage.py test explorer.tests.test_missions`

### Task 6: API `explorer/api/missions.py` (target 23:00)

DRF `APIView`s exporting `urlpatterns` (B's `explorer/urls.py` already includes it):
- `missions/` GET (`?day=`)
- `missions/<int:task_id>/` GET and POST `{"fait": true}`
- `sortie/` GET and POST `{"item", "present", "charge"}`

Always pass `source="web"`. Map `NotFound` to 404 and `Invalid` to 400 with
`{"error": str(exc)}` (use `explorer/api/base.py::service_errors` if B has merged it).

**Verify:**
```bash
curl -s localhost:8000/api/missions/ | head -c 300
curl -s -H "Content-Type: application/json" -d '{"fait": true}' localhost:8000/api/missions/22/
curl -s -H "Content-Type: application/json" -d '{"item":"telephone","charge":95}' localhost:8000/api/sortie/
```

### Task 7: Terminal views and screens (target 00:00)

`terminal/views/missions.py`: copy the pattern from contract section 5.
- `/missions` reads `?jour=`.
- `/missions/<id>` handles GET and POST with `fait`.
- `/sortie` handles GET and POST with `item`, `present` and `charge`. `present` is `"1"`/`"0"`, charge is an int, and missing fields mean `None`.

`terminal/screens/missions.py` (use `terminal.render` helpers):
- **tasks:** header "Missions du 04/12/2026", progress bar `done/total`, a table
  grouped by category with `[x]` or `[ ]`, the title, and "via terminal" in yellow when
  `done_source == "terminal"`. Footer: `curl -d "fait=1" base/missions/<id>`.
- **task_detail:** a box with title, category, status, and wrapped notes, plus the exact
  command to mark it done (or undo it with `fait=0`).
- **task_done:** a big green "TÂCHE VALIDÉE" (or yellow "TÂCHE ROUVERTE"), the updated progress
  bar, and a footer.
- **pack:** a "PRÊT POUR LA SORTIE" (green) or "SORTIE DÉCONSEILLÉE" (red) verdict, a table
  with item, present (`✔`/`✘`), a charge bar (`████░░ 45 %`) and the minimum, and missing or low items
  in red. Footer: `curl -d "item=telephone&charge=95" base/sortie`.
- **pack_updated:** the updated item, the new verdict, and a footer.

**Verify:**
```bash
curl -s localhost:8000/missions ; curl -s -d "fait=1" localhost:8000/missions/22
curl -s "localhost:8000/sortie?T" | awk 'length($0) > 80 {print "TOO WIDE", NR}'
```

### Task 8: React pages (target 00:30, milestone M2)

`frontend/src/pages/Missions.jsx` and `Sortie.jsx` use **only** `apiGet` /
`apiPost` from `../app/api`.
- Missions: today's tasks by category, a checkbox to toggle done (POST),
  the progress bar, and a **"via terminal"** badge. **Refresh every 5 s.**
- `/missions/:id` shows the detail (same component, `useParams`).
- Sortie: the item list with a present toggle, a charge input, red missing/low items, and the
  big READY / NOT READY verdict. Refresh every 5 s.

**Verify:** `cd frontend && VITE_USE_MOCKS=1 npm run dev`, then with the real API.
Then the jury check: run `curl -d "fait=1" localhost:8000/missions/22` and watch
the web page update within 5 s.

### Task 9: Tests (target 01:30)

- `explorer/tests/test_missions.py`:
  - the shape test (keep it);
  - complete, then undo, a task;
  - an unknown id raises `NotFound`;
  - a bad date raises `Invalid`;
  - a pack update makes `ready` flip when the last missing item becomes present.
- `terminal/tests/test_missions_screens.py`: every screen, with colour on and off, on the
  fixtures and the long `LONG_BASE`. It must have no line over 80 characters, no HTML, and no `\x1b` when colour is off
  (use `terminal/tests/helpers.py`).

## 5. Polish (after M2)

- Re-check the screens with the real seed data: accents and long titles.
- Help B and C test their screens against the real DB.
- **Before the jury (06:30):** run `seed_namib` on production one last time so the
  demo starts from the story state, then **never again** (it wipes terminal actions).

## 6. Pitfalls

- Only you run `makemigrations`. If someone needs a field, they ask you, you
  add it and you announce it.
- Never rename a key in a service output without the contract process.
- Terminal POST answers 200 (B's decorator does this, so do not return redirects).
- `PackItem` slugs are used in curl commands: keep them short, lowercase, no accents.
- `DEBUG=0` in production: a Django debug page is HTML and fails the challenge.

## 7. Handoff messages (team chat)

- M1a: "Models merged, pull + migrate."
- "Seed merged: python manage.py seed_namib (resets data)."
- "Prod DB ready and seeded."
- M2: "Missions done end to end: /missions, /missions/<id>, /sortie."
