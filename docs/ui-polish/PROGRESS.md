# UI polish: progress

**Last step done:** batches 4-12 done and live (terminal e28a409, web ba415a5); jury checklist passed on production, re-seeded
**Next step:** batch 13 freeze: merge to main, final re-seed at 06:30, no changes after 06:00
**Production:** https://bytestorm.nuit2026.com (VPS port 8005 only, see `DEPLOY.md`)

## Baseline

| Check | Result |
|---|---|
| Backend tests (`python manage.py test`) | 59 run, 59 pass, 0 fail (4.9 s) |
| Demo data | seeded on Docker :8080: 192 readings, 12 tasks, 8 pack items, 12 questions, 3 alerts; `/missions` 2/7, task 22 not done |

## Batches

| Batch | Steps | Scope | Status | Commit | Date |
|---|---|---|---|---|---|
| 1 | 1-3 | Branch, test baseline, re-seed | done | e1b5490 | 2026-12-03 |
| 2 | 4-6 + fix | Width check, "before" captures, home 3 purpose lines; require `SECRET_KEY` in compose | done | 386a970 | 2026-12-03 |
| 3' | deploy | VPS, port 8005, https://bytestorm.nuit2026.com (see `DEPLOY.md`) | done | 8729465, 49cb702 | 2026-12-03 |
| 3 | 7-9 | Home: temperature vs alerts, "à faire maintenant"; cockpit gauges | todo | | |
| 4 | 10-12 | Cockpit: danger box first; itinerary map check, next waypoint distance | todo | | |
| 5 | 13-15 | Alerts ack commands; sensors help; missions list | todo | | |
| 6 | 16-18 | Task done; pack table; pack updated | todo | | |
| 7 | 19-21 | Vigilance test, result, QG | todo | | |
| 8 | 22-25 | Error screens, colours, terminal tests, `/anim` timing | todo | | |
| 9 | 26-28 | `design-system.md`, 390 px "before" shots, mobile layout, alert bar | todo | | |
| 10 | 29-31 | Footer dedupe; home status word and danger reason | todo | | |
| 11 | 32-34 | Home tiles, next action; cockpit gauges | todo | | |
| 12 | 35-37 | Cockpit alert cards, forecast row, map at 390 px | todo | | |
| 13 | 38-40 | Missions date format, tap rows, progress bar | todo | | |
| 14 | 41-43 | Sortie verdict, charge column, "Ajouter" | todo | | |
| 15 | 44-46 | Vigilance buttons, QG table, shared `ViaTerminal` | todo | | |
| 16 | 47-49 | Contrast, focus, reduced motion; lint and build | todo | | |
| 17 | 50-52 | Docker rebuild, jury checklist, live write test | todo | | |
| 18 | 53 | Final re-seed before the jury | todo | | |

## Batch 1 steps

- [x] 1. Branch `feat/ui-polish`, progress board, commit current UI work
- [x] 2. Run the backend test suite, record the baseline
- [x] 3. Re-seed Docker DB to the story state

## Batch 2 steps

- [x] 4. Width check: 9 GET routes on :8080, with `?T` and with colour stripped (POST screens: unit tests).
      Result: 0 lines over 80 characters on all 9. Note: the `awk 'length($0) > 80'` loop in
      `docs/CURL-CHALLENGE.md` counts bytes on macOS and falsely flags lines with `█ ─ é`;
      count characters instead: `perl -CS -ne 'print if length($_)-1 > 80'`.
- [x] 5. "Before" captures in `captures/before/` (`.txt` no colour, `.ans` colour, `anim.txt` no colour)
- [x] 6. Home: exactly 3 purpose lines, between the subtitle and ÉTAT (checked on :8080).
      `test_home_content` checks each line is present, not the count or order. Proposed
      assertions sent to Person C (their file), not applied.
- [x] Fix (security review of e1b5490): `docker-compose.yml` requires `SECRET_KEY`
      (`docker compose config` fails without it); local `.env` has a random key; web restarted.
      Pending: Person B to make `settings.py` refuse `DEBUG=0` without `SECRET_KEY`.

## Never do

- Edit another owner's file (`docs/CONTRACT.md` section 1) without asking them.
- Run `seed_namib` on production after 06:30 (it wipes terminal actions).
- Put HTML (`<word>`), emoji or lines over 80 columns in terminal text.
- Commit without asking.

## Master plan status (2026-12-03, 23:25)

| Batch | Scope | Status | Commit |
|---|---|---|---|
| 3 | Deploy on VPS port 8005 | done | 8729465, 49cb702, f95d60b |
| 4-8 | Terminal standard and all screens (80 tests) | done, live | e28a409 |
| 9-12 | Web design system, components, all pages, manifest | done, live | ba415a5 |
| 13 | Freeze | checklist passed; merge to main and 06:30 re-seed pending | |

Live checks (production, through Cloudflare): 11 GET screens and 5 POST screens at most 80
characters; every response under 0.6 s; `/anim` 5.1 s; `text/plain; charset=utf-8` for curl,
React for browsers; `curl -d "fait=1" .../missions/22` shows on `/missions` with the
"via terminal" badge; production re-seeded afterwards.

Known limits: POST result screens start with the verdict block (no header); humidity gauge has
no threshold; `/aide` example uses task 22; the Missions date picker follows the browser locale.
