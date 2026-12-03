# Challenge "curl-moi ça" (Othila Academy, Nuit de l'Info 2026)

Read this first. It is the same for all three of us, and for any AI assistant
helping one of us. Source: https://www.nuitdelinfo.com/defis/01a22bfb-7700-71ba-8812-1cc70aa7f82b

## The one command the jury types

```bash
curl -sL --max-time 10 https://bytestorm.nuit2026.com
```

- A **browser** on the same URL must still get our normal React site.
- **curl** must get the same app as terminal text: 80 columns, UTF-8,
  `Content-Type: text/plain; charset=utf-8`, **zero HTML tags**.
- Same content, same data. It is not a second project.

## Scoring (out of 20)

| Tier | Points | What the jury checks |
|---|---|---|
| Home (`/`) | Pass/fail | Text on the root: app name, its purpose in 3 lines, list of commands. No HTML. |
| Navigation | 6 | 3 or more screens reachable by path (ours: `/cockpit`, `/missions`, `/sortie`, `/vigilance`, `/qg`, ...) with real app content and clear navigation. |
| Interaction | 6 | At least one action that changes state (ours: `curl -d "fait=1" .../missions/22`). The effect is visible in the terminal **and** on the web site. |
| Flair | 6 | Layout, colours, tables, ASCII art, animation. Surprise them. |
| National subject | 2 | The terminal version serves the purpose of the app. |

Tie-break: readability at 80 columns.

How the jury works:
1. They read a **recorded copy** of our responses where only colours are rendered.
   Static screens therefore matter most. No cursor movement codes in them.
2. Animations are watched live only for the top 10 teams.

## Hard rules

- Every command answers in **under 10 seconds**. Endless animations are cut at 10 s.
- **80 columns max**, UTF-8. ANSI colours allowed.
- **No authentication** on any screen shown.
- Site stays online **until Friday 11 December**.
- No shocking content.

## Traps that eliminate teams (do not fall in them)

1. **Static hosting at the root.** A static host cannot answer curl differently.
   Our Django server owns `/` and decides per request.
2. **Cloudflare / bot protection / "attack mode".** They block curl. Do not put a
   proxy with bot protection in front of the site.
3. **Preview URLs with login** (Vercel previews, etc.). Use the public production URL.
4. **POST that redirects.** With `-L`, curl turns the POST into a GET on 302/303
   and the jury sees the wrong screen. Terminal POST answers **200 directly**.
5. **CSRF on terminal POST.** curl has no CSRF token. Terminal views are CSRF-exempt.
6. **Lines wider than 80 visible characters.** Measure with ANSI codes stripped.
   Avoid emoji (their width differs between terminals). Box-drawing characters are fine.
7. **State in memory.** Several gunicorn workers = several memories. All state goes in Postgres.
8. **Slow responses.** Cold-start hosts that sleep (free tiers) can exceed 10 s.
   Keep the service awake and every query small.
9. **HTML leaking** through a Django error page (`DEBUG=True` 500 page). Terminal
   errors are rendered as text by our own `error` screen.
10. **Windows jury.** `curl.exe` on Windows Terminal shows ANSI fine; keep plain
    SGR colour codes only.

## Detection rule we use

A request gets the terminal version when **any** of these is true:

- `?format=text` in the query string (forced), or
- `User-Agent` contains one of: `curl`, `wget`, `httpie`, `powershell`,
  `python-requests`, `xh`, `libwww` (case-insensitive), or
- `Accept` header does **not** contain `text/html`.

`?format=html` forces the browser version. `?T` (or `?nocolor`) removes colours.
Every response sets `Vary: User-Agent, Accept`.

## Final jury checklist (run from a phone hotspot, not the school network)

```bash
SITE=https://bytestorm.nuit2026.com
curl -sL --max-time 10 $SITE                                  # home, pass/fail
curl -sL --max-time 10 $SITE/cockpit                          # dashboard
curl -sL --max-time 10 $SITE/cockpit/alertes                  # alerts
curl -sL --max-time 10 $SITE/cockpit/itineraire               # ASCII map
curl -sL --max-time 10 $SITE/missions                         # tasks of the day
curl -sL --max-time 10 -d "fait=1" $SITE/missions/22          # MAIN ACTION
curl -sL --max-time 10 $SITE/sortie                           # pack check
curl -sL --max-time 10 -d "item=telephone&charge=95" $SITE/sortie
curl -sL --max-time 10 -d "temperature=52" $SITE/cockpit/capteurs   # raises an alert
curl -sL --max-time 10 -d "ack=1" $SITE/cockpit/alertes/12
curl -sL --max-time 10 $SITE/vigilance                        # vigilance test
curl -sL --max-time 10 -d "reponses=b,a,a" $SITE/vigilance    # result + HQ report
curl -sL --max-time 10 $SITE/qg                               # Star Command
curl -sL --max-time 10 $SITE/sms                              # 160-char satellite SMS
curl -sL --max-time 10 "$SITE/sms?brut"                       # raw SMS text only (one line)
curl -sL --max-time 10 $SITE/aide                             # help
curl -sL --max-time 10 "$SITE/?T"                             # no colours
curl -sL --max-time 10 $SITE/anim                             # animation (< 10 s)
curl -sI $SITE | grep -i content-type                         # text/plain; charset=utf-8
```

Then open `$SITE/missions` in a browser: task 22 must show as done, with a
"via terminal" badge. `$SITE/qg` must show the vigilance test, and
`$SITE/cockpit` the new heat and vigilance alerts.

Check width on every screen:

```bash
for p in / /cockpit /cockpit/alertes /cockpit/itineraire /missions /sortie /vigilance /qg /sms /aide; do
  curl -sL "$SITE$p?T" | awk -v p="$p" 'length($0) > 80 { print "TOO WIDE " p ": " NR }'
done
```
