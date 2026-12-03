# UI polish: start here

Polish of the terminal screens (challenge "curl-moi ça", 20 points) and then a
phone-first web UI (national subject: "ergonomie, simplicité d'usage, visuel
pertinent et adapté", a cockpit "de la taille d'un smartphone").

- Branch: `feat/ui-polish`
- Status board: `PROGRESS.md` (this folder)
- Plan: 53 steps, run as 18 batches of 3 steps. Each batch is planned, approved,
  done, verified, then ticked.

## Resume protocol

1. Read `PROGRESS.md`: the "Last step done" and "Next step" lines.
2. Find the current batch in the table and continue at the first unchecked step.
3. Before editing any file, check its owner in `docs/CONTRACT.md` section 1.
   Ask the owner first if it is not yours.
4. After each step: tick it in `PROGRESS.md` and update "Last step done" and
   "Next step".
5. Ask before every commit.

## Order of work

1. Batches 1-8: baseline, then terminal screens (what the défi jury reads).
2. Batch 9 writes `design-system.md` (colour tokens for day and night, type
   scale, spacing, radii, 44 px tap targets, status never shown by colour alone)
   before any web page changes.
3. Batches 9-16: web. Tokens first, then shared components (gauge, alert card,
   status badge, `ViaTerminal`), then pages, checked at 390 px wide.
4. Batches 17-18: final checks from `docs/CURL-CHALLENGE.md`.
