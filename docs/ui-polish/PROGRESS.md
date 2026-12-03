# UI polish: progress

**Last step done:** 2 (backend tests: 59/59 pass)
**Next step:** 3 (re-seed Docker DB, needs confirmation)

## Baseline

| Check | Result |
|---|---|
| Backend tests (`python manage.py test`) | 59 run, 59 pass, 0 fail (4.9 s) |
| Demo data | pending (`seed_namib` on Docker :8080) |

## Batches

| Batch | Steps | Scope | Status | Commit | Date |
|---|---|---|---|---|---|
| 1 | 1-3 | Branch, test baseline, re-seed | in progress | | 2026-12-03 |
| 2 | 4-6 | Width check, "before" captures, home 3 purpose lines | todo | | |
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
- [ ] 3. Re-seed Docker DB to the story state

## Never do

- Edit another owner's file (`docs/CONTRACT.md` section 1) without asking them.
- Run `seed_namib` on production after 06:30 (it wipes terminal actions).
- Put HTML (`<word>`), emoji or lines over 80 columns in terminal text.
- Commit without asking.
