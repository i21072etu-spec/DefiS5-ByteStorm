# Role: Person C, React shell & terminal look (base) + Vigilance (module)

> **AI assistant helping Person C:** first read `docs/CURL-CHALLENGE.md`,
> `docs/CONTRACT.md` and `docs/TEAM-BRIEF.md`. Only edit files listed under
> "You own". Do the tasks in order and run each "Verify" command before moving
> on. `render.py` and `screens/*.py` stay **pure Python** (no Django, no models).
> If something seems to need a change in a file owned by someone else, stop
> and tell Person C to ask that person.

## 1. Mission

1. **Base: React shell and terminal look.**
   - The React app frame (router, layout, nav, API client, theme, home page).
   - The terminal toolkit `render.py` that **all three of us** use for screens.
   - The shared screens: home (pass/fail tier), help, error and `/anim`.

   Flair and readability are worth 6 points plus the tie-break.
2. **Module: Vigilance.** "Télé-assistance vie" in the subject, end to end:
   - a short vigilance test (attention, mental arithmetic, logic);
   - a level of `ok`, `fatigue` or `danger`, with an automatic alert to the Cockpit;
   - the HQ ("Star Command") report page.

## 2. Files

You own:
- `frontend/src/app/` (`App.jsx`, `Layout.jsx`, `api.js`, `mocks.js`, `theme.css`), `frontend/src/main.jsx`, `frontend/src/pages/Home.jsx`
- `frontend/package.json`, `frontend/vite.config.js`
- `backend/terminal/render.py`, `backend/terminal/banner.py`, `backend/terminal/screens/base.py`
- `backend/terminal/tests/test_render.py`, `backend/terminal/tests/test_base_screens.py`
- `backend/explorer/services/vigilance.py`, `backend/explorer/api/vigilance.py`, `backend/explorer/tests/test_vigilance.py`
- `backend/terminal/views/vigilance.py`, `backend/terminal/screens/vigilance.py`, `backend/terminal/tests/test_vigilance_screens.py`
- `frontend/src/pages/Vigilance.jsx`, `frontend/src/pages/Qg.jsx`

Do not touch: `backend/config/`, `terminal/views_base.py`, `terminal/urls.py`,
`explorer/models.py`, other modules' files and pages.

Contract sections you implement: 3.3 (vigilance service), the vigilance rows of 4
and 5, 6 (`render.py`, `screens/base.py`, vigilance screens) and 7 (React shell).

## 3. Base tasks (first, others depend on them)

### Task 1: `render.py` + minimal home/error (target 19:30, milestone M1a, everyone waits for this)

Implement every function of contract 6 `render.py`:
- **SGR codes:** bold 1, dim 2, italic 3, underline 4, red 31, green 32, yellow 33,
  blue 34, magenta 35, cyan 36, white 37, gray 90.
  `paint("x", "bold", "cyan")` gives `"\x1b[1;36mx\x1b[0m"`, and `color=False` returns `"x"`.
- **`strip_ansi`:** `re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", s)`. **`visible_len`** = `len(strip_ansi(s))`.
- **`box`:** `┌─ Title ───┐ │ … │ └───┘`, inner lines padded by visible length, and the total width at most `width`.
- **`table`:** column widths from content (capped so the total is at most 80), cells cut with `…`,
  a bold header and a `─` rule.
- **`bar`:** `█` filled and `░` empty. Handle `total == 0`.
- **`status_badge`:**
  - `ok` gives green `[ OK ]`;
  - `warning`/`fatigue` give yellow `[ATTENTION]`;
  - `danger` gives red `[DANGER]`;
  - `inconnu` gives gray `[ ? ]`.
- **`footer`:** a gray rule, then one `curl -sL {base}{path}` line plus a description per command (2 lines if too long).
- **`fit80`:** truncate (never wrap), then add the final reset and `"\n"`.

The skeleton's `screens/base.py` has plain-text fallbacks for `home`, `help` and
`error`, so B can deploy at 20:00 without waiting for you. Keep them working while
you improve them in task 3.

**Verify:** `cd backend && python manage.py test terminal.tests.test_render`
Post: "M1a render.py merged: use paint/box/table/bar/footer/fit80".

### Task 2: React shell (target 20:30)

The skeleton has a working minimal shell. Make it good:
- `Layout.jsx`: the top nav (Cockpit, Missions, Sortie, Vigilance, QG), a status strip
  from `/api/summary/` refreshed every 10 s, and a "desert night" theme in `theme.css`
  (dark background, sand and orange accents, big readable text, since the explorer
  is exhausted and the subject stresses simplicity).
- `Home.jsx`:
  - the purpose;
  - 3 cards (one per module) with live summaries;
  - a visible "Essayez dans votre terminal : `curl -sL <site>`" box. It links the two faces for the jury.
- `api.js`/`mocks.js`: keep the API (`apiGet`, `apiPost`) **stable**, because the others' pages use it.
  Mock mode must cover every GET of contract section 4.

**Verify:** `cd frontend && VITE_USE_MOCKS=1 npm run dev`. Every nav link renders.

### Task 3: Shared screens (target 21:30)

`screens/base.py`:
- **home** (pass/fail tier):
  - the gradient banner (`banner.py`);
  - **exactly 3 purpose lines** (the assistant of an explorer alone in the Namib, what the cockpit
    does, that it works from a satellite text terminal);
  - one status line per module (`status_badge` + key numbers);
  - the commands box listing every route of contract section 5, each with its `curl` line.
- **help:** every route, including the POST examples, plus `?T`, Windows `curl.exe`, and the 10 s rule.
- **error:** a red box with the status and message, plus a "see /aide" footer.

## 4. Module tasks: Vigilance

### Task 4: Service `explorer/services/vigilance.py` (target 23:00)

Replace each fixture-backed function, keeping keys **identical** to contract 3.3 and
`docs/fixtures/vigilance/`.
- **Slot selection:**
  - `slot = int(time.time() // 900)`, then `rng = random.Random(slot)`;
  - pick one question per kind (`attention`, `calcul`, `logique`), ordered by id per kind;
  - `test_id = "-".join(ids)`.
- **`submit_test(answers, test_id, source)`:**
  - when `test_id` is None, use the current slot;
  - parse `test_id` and answers (raise `Invalid` "Format : reponses=b,a,c");
  - score, then level;
  - save the `VigilanceTest`;
  - for fatigue or danger, call `cockpit.raise_alert("vigilance", "warning" or "danger", message, source)`.
- **`hq_report()`:**
  - the explorer block (constant: Stéphane Lévin, "Seul dans le Namib", 121 days; `day` computed from a start date);
  - the status of the last test;
  - the last 10 tests;
  - plus `cockpit.summary()` and `missions.summary()`.
- **`summary()`:** the last test, plus the number of tests today. The status is `inconnu` when there are no tests.

### Task 5: API `explorer/api/vigilance.py` (target 23:15)

Rows of contract section 4 for vigilance, with `source="web"`. Use `service_errors`
from `explorer/api/base.py` (B).

### Task 6: Terminal views and screens (target 00:00)

`terminal/views/vigilance.py`:
- `/vigilance` GET and POST (`reponses`, optional `test`);
- `/qg`.

`terminal/screens/vigilance.py`:
- **test:** a box per question (kind label, wrapped text, choices a/b/c), then
  the exact command `curl -d "reponses=?,?,?" base/vigilance`, and a hint that you have
  15 minutes for this set.
- **test_result:**
  - a big level banner (green "VIGILANCE OK", yellow "FATIGUE", red "DANGER");
  - per-question `✔`/`✘` with the right answer;
  - "Rapport transmis au QG";
  - the alert raised, if any.
- **hq:** the "STAR COMMAND" header:
  - the explorer, the mission day as a `day/121` bar, and the current status;
  - a history table with a "via terminal" mark;
  - the cockpit and missions summaries.

### Task 7: React pages (target 00:30, milestone M2)

- `Vigilance.jsx`: one question at a time, with big buttons, measured reaction time shown
  (UI only), then the result screen. It POSTs `{test_id, reponses}`.
- `Qg.jsx`: the HQ dashboard, history and status. **Refresh every 5 s**, with a "via terminal" badge.

**Verify:** run `curl -d "reponses=b,a,a" localhost:8000/vigilance`. `/qg` in the
browser shows the new test and the cockpit shows a vigilance alert.

### Task 8: Tests (target 01:30)

- `explorer/tests/test_vigilance.py`:
  - the shape test (keep it);
  - the same slot gives the same `test_id`;
  - scoring and level boundaries;
  - a danger level creates an alert;
  - malformed answers raise `Invalid`.
- `terminal/tests/test_render.py`, `test_base_screens.py`, `test_vigilance_screens.py`:
  - every line at most 80 visible characters, with colour on and off and with `LONG_BASE`;
  - no HTML;
  - no `\x1b` when colour is off;
  - ends with `"\n"`;
  - no cursor codes in static screens.

## 5. Flair (02:00 to 04:00, milestone M3)

- **`banner.py`:** generate once on your machine (`pip install pyfiglet`, never in
  requirements): `pyfiglet.figlet_format("NAMIB", font="standard")` or
  "NAMIB COCKPIT" in a narrow font. Paste it as a list of strings, at most 78 columns. Colour it line by line
  as a sand-to-orange-to-red gradient (yellow, then yellow bold, then red).
- **`anim_frames`** (`/anim`): a sandstorm, or the sun rising over dunes, that resolves into
  the banner and a "Bonne mission" line.
  - each frame starts with `"\x1b[2J\x1b[H"`, and the first frame also hides the cursor (`"\x1b[?25l"`);
  - total sleep is at most 8 s (test it);
  - the **last frame** is a clean static screen that shows the cursor again (`"\x1b[?25h"`) and ends with `"\n"`.
- Help the others make their screens consistent: same colours for the same meaning
  (green ok, yellow attention, red danger, gray hints, cyan titles).

## 6. Pitfalls

- The jury reads a **recording** of static screens. Never put meaning only in animation.
- Measure width with `visible_len`, never `len` on coloured strings.
- No emoji. `✔✘●○▲█░` are fine.
- Never write `<something>` in terminal text (it looks like HTML). Use `[something]`.
- `apiGet`/`apiPost` signatures are used by everyone's pages. Don't break them.

## 7. Handoff messages (team chat)

- M1a: "render.py merged + minimal home/error."
- "React shell ready: add your page in src/pages, the routes already exist."
- M2: "Vigilance done end to end: /vigilance, POST /vigilance, /qg."
- M3: "Banner and /anim done (< 8 s)."
