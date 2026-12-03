# Team brief: ByteStorm, Nuit de l'Info 2026

Read this out loud at the start. It takes 3 minutes.

## What we build

**Namib Cockpit**, the digital assistant of an explorer alone for 121 days in
the Namib desert (national subject "Sujet 2 Explorateur"). Same app, two faces:

- **Browser:** a React site.
- **Terminal:** `curl -sL <site>` gives the same app as 80-column coloured text.
  That is the challenge "curl-moi ça". The jury never opens a browser for it.

Three modules, one per pillar of the subject:
1. **Cockpit:** sensors (heat, humidity, wind, heart rate, hydration, robot battery),
   weather, itinerary, and alerts (heat stroke, storm, snake).
2. **Missions:** today's tasks (health checks, maintenance, safety), and the check that the
   pack for leaving camp is complete and charged.
3. **Vigilance:** a 3-question vigilance test. When the explorer is tired, an alert
   goes to the cockpit and the report goes to HQ ("Star Command").

## Who does what (equal work: one base layer + one module each)

| | Mohamed | Person B | Person C |
|---|---|---|---|
| **Base layer** | Database: all models, migrations, seed data, production Postgres | Django and deploy: curl detection, `terminal_route`, React serving, Railway, route tests | React shell (router, nav, API client, theme) and terminal toolkit `render.py`, home/help/error, `/anim` |
| **Module** (service, API, terminal screens, React page) | **Missions** + Sortie | **Cockpit** + alerts + ASCII map | **Vigilance** + QG |
| **Estimated time** | base 2.5 h, module 4 h, polish 1 h | base 2.5 h, module 4 h, polish 1 h | base 3 h, module 3.5 h, polish 1 h |
| **Role doc** | `docs/roles/ROLE-database.md` | `docs/roles/ROLE-backend.md` | `docs/roles/ROLE-front-flair.md` |
| **Branch** | `feat/db-missions` | `feat/backend-cockpit` | `feat/front-vigilance` |

Every module has the same 4 layers, so everyone does the same kind of work:

```
service (Python, DB)  ->  API (/api/...)          ->  React page   (browser)
                      ->  terminal view + screen  ->  text         (curl)
```

## The 4 rules that keep us from blocking each other

1. **Never edit a file you don't own.** The ownership table is in `docs/CONTRACT.md`.
   Need a change? Ask the owner in chat.
2. **The contract is frozen.** Data shapes, URLs and function names are in
   `docs/CONTRACT.md`. To change them, all three must agree, and the docs and fixtures
   are updated in the same commit.
3. **Work from fixtures, never wait.** Until real code lands, every service returns
   the sample data in `docs/fixtures/`. Your page and screens work from minute one.
4. **Merge small and often.** Run `git pull --rebase origin main` before pushing,
   and post in chat when you merge something others use.

## Order of the night

| Time | Who | What |
|---|---|---|
| 18:45 | all | Pull, run the skeleton (`README.md`), read your role doc |
| **19:30** | Mohamed | **Models + migration merged** (everyone's services need them) |
| **19:30** | B | **`terminal_route` merged** (everyone's terminal views need it) |
| **19:30** | C | **`render.py` merged** (everyone's screens need it) |
| **20:00** | B | **Deployed: `curl -sL <site>` shows text.** Pass/fail tier secured. |
| 20:45 | Mohamed | Seed data for all modules merged; production DB seeded |
| 00:30 | all | **Module done end to end**: service, API, terminal screens, React page |
| 01:30 | all | Tests green (80 columns, no HTML, shapes) |
| 04:00 | all | Flair: colours, gauges, ASCII map, banner, `/anim` |
| 06:00 | all | **Freeze.** Hotspot checklist in `docs/CURL-CHALLENGE.md` |
| 06:30 | Mohamed | Final re-seed of production, then nobody touches data |
| 08:01 | | End of the night |

## How we score (challenge "curl-moi ça", out of 20)

- **Home on `/`** is pass/fail. B deploys it by 20:00.
- **Navigation, 6 points:** we have 10 or more screens (3 are needed).
- **Write action seen on both sides, 6 points:**
  `curl -d "fait=1" <site>/missions/22`, and the web page shows the task done
  "via terminal" within 5 s (pages refresh every 5 s).
- **Flair, 6 points:** colours, gauges, the ASCII itinerary map, the banner, and `/anim`.
- **Link to the subject, 2 points:** the cockpit is designed for a satellite text link.

## Using an AI assistant

Give it these files before asking for code: `docs/CURL-CHALLENGE.md`,
`docs/CONTRACT.md`, `docs/TEAM-BRIEF.md` and **your** role doc. Then ask it to
do the next task in your role doc and to run that task's "Verify" command.
Every TODO in the code names its owner and task number.
