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

- **W1 Phone first.** Designed at 390x844. Content max width 30rem, centered.
  Only Cockpit uses 2 columns at >= 900px. No horizontal scroll at 360px.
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
