# Namib Cockpit: web design system

The web face of Namib Cockpit is a portable cockpit for an explorer alone for
121 days in the Namib desert. The subject asks for "ergonomie, convivialité,
simplicité d'usage", "un système d'alertes et d'informations, un visuel
pertinent et adapté", and a cockpit "de la taille et des fonctionnalités
équivalentes à un smartphone", "orientée Web et multi-plateforme".

The explorer is tired, hot, and often uses one hand. So the UI is glanceable,
high contrast, and big to tap. Status is never shown by colour alone.

Implementation: `frontend/src/app/theme.css` (tokens and styles) and
`frontend/src/app/ui/` (shared components).

## 1. Colour tokens

`Layout.jsx` sets `data-phase="day"` (06:00 to 19:00, Africa/Windhoek time) or
`data-phase="night"` on `<html>`. Day is a light sand theme for bright sun.
Night is an OLED-dark theme that keeps the eyes adapted to the dark.

| Token | Day | Night | Use |
|---|---|---|---|
| `--bg` | `#f6efe2` | `#0c0a09` | Page background |
| `--surface` | `#fffbf4` | `#1a1613` | Cards, bars, inputs |
| `--surface-2` | `#ece2cf` | `#28211c` | Tracks, skeletons, pressed state |
| `--line` | `#cbbca3` | `#3d342c` | Borders, dividers (non-text) |
| `--text` | `#1b1612` | `#f4ede4` | Body text, figures |
| `--muted` | `#5c4b3b` | `#b9aa96` | Secondary text, kickers |
| `--accent` | `#9a3412` | `#f59e57` | Links, primary button, focus ring |
| `--on-accent` | `#ffffff` | `#0c0a09` | Text on `--accent` |
| `--ok` | `#1d6b34` | `#6fd08a` | "● OK" text, gauge fill |
| `--ok-bg` | `#e2f0e4` | `#13281a` | OK badge background |
| `--warn` | `#7a4f00` | `#f2c037` | "▲ Attention", "▲ Fatigue" |
| `--warn-bg` | `#f8ebcc` | `#2e2408` | Warning badge and card background |
| `--danger` | `#b42318` | `#ff7a70` | "▲ Danger" text, banner, danger card border |
| `--on-danger` | `#ffffff` | `#0c0a09` | Text on `--danger` (banner) |
| `--danger-bg` | `#fbe3df` | `#331614` | Danger badge and card background |
| `--term-bg` / `--term-text` / `--term-muted` | `#14110f` / `#f4ede4` / `#b9aa96` | same | Curl command block (a terminal stays dark in both phases) |

## 2. Contrast ratios (WCAG 2.1, computed)

Formula: relative luminance (sRGB), ratio = (L1 + 0.05) / (L2 + 0.05).
AA for normal text needs 4.5:1. Every text pair passes.

| Text on background | Day | Night |
|---|---|---|
| `--text` on `--bg` / `--surface` / `--surface-2` | 15.69 / 17.40 / 13.97 | 17.01 / 15.48 / 13.65 |
| `--muted` on `--bg` / `--surface` / `--surface-2` | 7.27 / 8.06 / 6.47 | 8.70 / 7.92 / 6.99 |
| `--accent` on `--bg` / `--surface` / `--surface-2` | 6.39 / 7.08 / 5.69 | 9.32 / 8.48 / 7.48 |
| `--ok` on `--bg` / `--surface` / `--surface-2` | 5.73 / 6.35 / 5.10 | 10.41 / 9.47 / 8.35 |
| `--warn` on `--bg` / `--surface` / `--surface-2` | 6.23 / 6.91 / 5.55 | 11.64 / 10.59 / 9.34 |
| `--danger` on `--bg` / `--surface` / `--surface-2` | 5.75 / 6.37 / 5.12 | 7.78 / 7.08 / 6.24 |
| `--on-accent` on `--accent` | 7.31 | 9.32 |
| `--on-danger` on `--danger` | 6.57 | 7.78 |
| `--ok` on `--ok-bg` | 5.56 | 8.22 |
| `--warn` on `--warn-bg` | 6.02 | 9.02 |
| `--danger` on `--danger-bg` | 5.37 | 6.53 |
| `--text` on `--danger-bg` | 14.66 | 14.29 |
| `--term-text` / `--term-muted` on `--term-bg` | 16.19 / 8.29 | 16.19 / 8.29 |

## 3. Type, spacing, radii, targets

Fonts (nothing loaded from the network):

- Text: `--font-text: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif`
- Figures and commands only: `--font-mono: ui-monospace, "SF Mono", Menlo, Consolas, monospace`

| Token | Size | Use |
|---|---|---|
| `--fs-14` | 14px | Kickers, badges, captions, tab labels |
| `--fs-16` | 16px | Body, buttons |
| `--fs-20` | 20px | Card titles, next action |
| `--fs-28` | 28px | Page title, gauge value |
| `--fs-48` | 48px | Hero figure (temperature, verdict score) |

| Token | Value |
|---|---|
| `--sp-1` .. `--sp-6` | 4, 8, 12, 16, 24, 32 px |
| `--r-1`, `--r-2` | 8 px (badges, inputs, buttons), 12 px (cards) |
| `--tap` | 44 px minimum tap target |
| `--tap-lg` | 56 px (vigilance answers, next action) |

## 4. Status vocabulary

Status is always symbol + word + colour.

| Status | Shown | Tone |
|---|---|---|
| `ok` | ● OK | `--ok` |
| `warning` | ▲ Attention | `--warn` |
| `danger` | ▲ Danger | `--danger` |
| `fatigue` | ▲ Fatigue | `--warn` |
| `inconnu` | ○ Inconnu | `--muted` |
| `info` (alert level) | ● Info | `--muted` |

Other marks: ✔ ready / done, ✘ not ready, ▲ on a gauge = higher is worse,
▼ = lower is worse. Data changed from curl carries the "via terminal" badge.

## 5. Components (`frontend/src/app/ui/`)

| Component | Props | Notes |
|---|---|---|
| `PageHeader` | `kicker`, `title`, `summary`, `updatedAt?`, `error?` | One per page. Shows `Freshness` when `updatedAt` is given. |
| `StatusBadge` | `status`, `size?` ("sm" or "lg"), `label?` | Symbol + word + tinted background. |
| `Gauge` | `reading` (`{kind, label, value, unit, status}`) | Bar with ticks at warning and danger thresholds, ▲/▼ direction. |
| `AlertCard` | `alert`, `onAck?`, `busy?` | Level badge, time, kind, message, "Acquitter" button (min 44px). |
| `ViaTerminal` | `source` | Renders only when `source === "terminal"`. |
| `Freshness` | `updatedAt`, `error?` | "à jour · 3 s", ticks every second; "▲ Hors ligne" on error. |
| `Skeleton` | `lines?`, `height?` | Fixed-height placeholders, no layout jump. |
| `ErrorState` | `message`, `onRetry` | Message + "Réessayer" button. |
| `Command` (`app/Command.jsx`) | `command`, `label?` | The page's curl command, shown once, with "Copier". |
| `Icon` | `name` | Inline SVG icons for the tab bar. |

Thresholds and ranges live in `ui/status.js` (CONTRACT 3.1):

| Reading | Range | Warning | Danger | Direction |
|---|---|---|---|---|
| temperature | 0-60 °C | 45 | 50 | ▲ |
| humidite | 0-100 % | none | none | none |
| vent | 0-100 km/h | 50 | 70 | ▲ |
| frequence_cardiaque | 40-200 bpm | 130 | 150 | ▲ |
| hydratation | 0-100 % | 50 | 35 | ▼ |
| batterie_robot | 0-100 % | 30 | 15 | ▼ |

`usePolling(path, ms)` returns `{data, error, reload, updatedAt, loading}`.
The first three are unchanged; `updatedAt` (ms timestamp of the last success)
and `loading` are new. Data from a previous path is not returned after the path
changes, so a title never disagrees with the data below it.

## 6. Rules (W1-W12)

- **W1 Phone first.** Designed at 390x844. Content max width 30rem, centered
  on phones; tablet and desktop widen it (section 7). No horizontal scroll from
  320px to 1920px.
- **W2 Tokens.** Every colour, space, radius and size comes from the tokens
  above, for day and night.
- **W3 Fonts.** System UI for text, monospace only for figures and commands. No
  webfonts.
- **W4 Status.** Symbol + word + colour, never colour alone. AA 4.5:1 text
  contrast in both phases (section 2).
- **W5 Header and main action.** Every page starts with `PageHeader` (kicker,
  title, one summary line). The main action is visible without scrolling at
  390x844.
- **W6 Live data.** Polling every 5 s, a freshness indicator, an error state with
  "Réessayer", a skeleton while loading.
- **W7 ViaTerminal.** One shared component, used everywhere a source field exists.
- **W8 Command.** The page's curl command is shown once. No global footer curl.
- **W9 Accessibility.** Landmarks (`header`, `nav`, `main`), skip link, a label on
  every input, visible focus ring, `prefers-reduced-motion` respected,
  `lang="fr"`, every action is a `<button>`.
- **W10 Installable.** `public/manifest.webmanifest`, `<link rel="manifest">`,
  `<meta name="theme-color">`.
- **W11 No new packages.** Hand-written SVG and CSS only.
- **W12 Checks.** `npm run lint && npm run build` pass with 0 errors.

## 7. Responsive

The phone layout is the reference and does not change. Wider screens reuse the
same cards and only change the container width and the grid around them.

| Range | Width | Container (`--content`) | Navigation |
|---|---|---|---|
| Phone | < 600px | `--content-phone` 30rem | Bottom tab bar |
| Tablet | 600-1023px | `--content-tablet` 44rem | Bottom tab bar (one-hand use) |
| Desktop | >= 1024px | `--content-desktop` 72rem | Top nav, no tab bar |

Tokens in `theme.css`: `--bp-tablet: 600px` and `--bp-desktop: 1024px`
(documentation only: CSS cannot read custom properties inside `@media`, so the
media queries repeat these values), `--content` switched per range,
`--content-focus` 36rem, `--topbar` 52px. Side gutters stay `--sp-4`.

| Page | Tablet | Desktop |
|---|---|---|
| Accueil | Tiles in one row of 3, rest stacked | 2 columns: hero + next action left; tiles, QG link, command right |
| Cockpit | Stacked, gauges 3 per row, alerts full width | 2 columns (alerts + next step / sensors + forecast + form); gauges 2 per row (3 would be under 200px); alert log and itinerary in 2 columns |
| Missions | Single column | "À faire" and "Faites" side by side under header, progress and day stepper |
| Sortie | Item cards in a 2-column grid | Verdict sticky in a left column (top offset clears top bar and danger banner), items 2 per row on the right |
| Vigilance | Single centered column, max `--content-focus` 36rem, full-width answers | Same |
| QG | Stacked | 2 columns: explorer + module tiles left, test history right |
| 404 | Centered, max 36rem | Same |

Wrapper classes (`.home-grid`, `.missions-cols`, `.sortie-cols`, `.qg-cols`,
`.itin-cols`, `.alerts-log`, `.focus-col`, `.gauges`) are plain columns with
the `<main>` gap below 600px, so phones render as before.

## 8. Alert feedback and fatigue mode

The subject asks for "une alerte vibratile et sonore" and for an explorer who
stays focused "y compris en condition de fatigue extrême". Both features live
in the top bar on every page, as two toggle buttons (`.tool-toggle`,
`aria-pressed`, 44px minimum, icon only below 600px with the label kept for
screen readers, icon + label from 600px).

### 8.1 Alert feedback (vibration, sound, banner pulse)

| Part | Where | Behaviour |
|---|---|---|
| Detection | `app/ui/alertSignal.js` `shouldSignal(prev, next)` | `prev`, `next` = `cockpit` block of `/api/summary/` from two consecutive polls. True when `danger_alerts` increases, or `status` becomes `"danger"` from anything else. `prev == null` (first load) is always false. |
| Hook | `app/useAlertFeedback.js` | Called by `Layout` with the summary it already polls every 5 s (the danger banner uses the same data). Keeps the previous poll in a ref. |
| Vibration | `navigator.vibrate?.([300, 120, 300, 120, 600])` | Ignored where unsupported (desktop, iOS Safari). |
| Sound | `playAlarm(ctx)` | Web Audio, no file: 880 / 660 / 880 / 660 Hz square beeps of 200 ms, about 1 s, gain 0.08 with short ramps. |
| Audio unlock | `pointerdown` / `keydown` on `window` | Browsers block audio until a gesture: the first tap or key creates (or resumes) the `AudioContext`. Before that, only vibration and the visual pulse. |
| Pulse | `el.animate()` on `.danger-banner` | 4 x 600 ms inset ring in `--on-danger`. Skipped when `prefers-reduced-motion: reduce`. |
| Mute | Top bar "Son des alertes" | On by default. `localStorage["namib.alertSound"]` = `"1"` / `"0"`. Mute stops the sound only; vibration and banner stay. |

Examples: `shouldSignal(null, danger)` false (first load);
`shouldSignal({danger_alerts: 1}, {danger_alerts: 2})` true;
`shouldSignal({status: 'warning'}, {status: 'danger'})` true;
`shouldSignal(danger, danger)` false (same situation, no repeat).

### 8.2 Fatigue mode

Top bar "Mode fatigue", off by default, `localStorage["namib.fatigue"]`.
`Layout` sets `data-fatigue="1"` on `<html>` and shows a banner
"Mode fatigue actif" with a "Revenir à l'affichage complet" button.
`app/prefs.js` wraps every storage read and write in try/catch.

| Token / rule | Normal | Fatigue |
|---|---|---|
| Root font size (every `--fs-*` is in rem) | 16px | 20px (1.25x) |
| `--tap` / `--tap-lg` | 44 / 56 px | 56 / 68 px |
| `--topbar` / `--tabbar` | 52 / 64 px | 64 / 76 px |
| `--muted` | phase muted | `--text` (secondary text at full contrast) |
| `--line` | phase line | the phase's muted value (`#5c4b3b` day, `#b9aa96` night) |
| Task checkbox | 60px cell, 30px box | 80px cell, 48px box |

Utility classes: `.fatigue-hide` (hidden in fatigue mode), `.fatigue-only`
(shown only in fatigue mode).

| Page | Kept in fatigue mode |
|---|---|
| Accueil | Temperature hero, "Prochaine action", Cockpit tile (alerts count, full width) |
| Cockpit | Active alerts with "Acquitter", the 6 gauges (value 2.25rem). Tabs, next waypoint, forecast, sensor form and curl hidden. |
| Missions | "À faire" with big checkboxes, single column. Progress, day stepper, "Faites" and curl hidden; "Toutes les tâches sont faites." when nothing is left. |
| Other pages | Same content, bigger text and targets |

Between 1024 and 1279px the bigger top bar would not fit: the clock is hidden
and nav links tighten. Checked at 375, 768, 1024 and 1280px, day and night, no
horizontal scroll.

The task detail page (`/missions/:id`) is capped at `--content-tablet` (44rem),
centered (`.focus-col.task-detail`).
