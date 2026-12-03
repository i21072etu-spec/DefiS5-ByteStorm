# Terminal on the principal app: data mapping

Goal: `curl https://defi-principal-bytestorm.nuit2026.com/...` shows the **principal
app's data** (defi2018, Django REST on `127.0.0.1:8000` of the VPS), rendered by our
80-column terminal screens. The principal app is not modified: our app (port 8005)
reads and writes through its public REST API.

## How it is wired

| Piece | File |
|---|---|
| Host switch, per request, no global state | `backend/terminal/sources.py` (`services_for(request)`) |
| HTTP client (stdlib `urllib`, JSON, timeout 3 s) | `backend/explorer/remote/client.py` |
| Adapters, same functions and shapes as `explorer/services/*` | `backend/explorer/remote/{cockpit,missions,vigilance}.py` |
| Principal sample JSON (from `init_demo.py` + serializers) | `docs/fixtures/principal/*.json` |
| Tests (no network) | `explorer/tests/test_remote.py`, `terminal/tests/test_principal_routes.py` |

Settings (env):

| Name | Default | Use |
|---|---|---|
| `PRINCIPAL_HOSTS` | `defi-principal-bytestorm.nuit2026.com` | Hosts served from the principal API (also added to `ALLOWED_HOSTS`) |
| `PRINCIPAL_API_URL` | `http://127.0.0.1:8000/api` | Base URL of the principal API |
| `PRINCIPAL_API_HOST` | empty | `Host` header to send. Not needed: the principal allows `127.0.0.1` |
| `PRINCIPAL_API_TIMEOUT` | `3` | Seconds |

Any other host (`bytestorm.nuit2026.com`, `localhost`, `testserver`) keeps our own DB.
Our `/api/` always stays on our DB, whatever the host.

Errors: principal 404 gives `NotFound` (404 screen); 400 gives `Invalid` with the API's
French message (`erreur`, `detail` or the first field error); timeout, connection
error, 5xx or unreadable JSON gives `Unavailable`, which shows the text screen
"Service principal injoignable" with HTTP 503.

## Reads: screen and service to principal endpoints

| Screen / service | Principal endpoints | Fields and mapping |
|---|---|---|
| `/cockpit`: `cockpit.dashboard()` | `GET cockpit/`, `GET carte/` | Readings come from `mesure`: `temperature_air` to temperature, `humidite`, `vent`, `rythme_cardiaque` to frequence_cardiaque, `hydratation`. `batterie_robot` is `robots[code=QrX16].batterie`. `forecast` is `[]` because the principal app has no forecast. `alerts_active` is `alertes`, the unresolved ones |
| reading `status` | (local) | Principal thresholds from `rules.py` where they exist: hydratation 45/30 down, frequence_cardiaque 130/150 up, vent 45/60 up. Otherwise ours (temperature 45/50, batterie 30/15) |
| `/cockpit` trends: `cockpit.history(h)` | `GET mesures/?heures=h` | Same 3 series. The principal returns at most about 300 points |
| `/cockpit/itineraire`: `itinerary()` | `GET carte/`, `GET cockpit/` | Points of type `camp`, `etape` or `eau`, by `ordre` (same filter as the principal simulation). `order` = rank. `reached` = every point up to the one nearest the explorer's position (`mesure.latitude/longitude`) |
| `/cockpit/alertes`: `list_alerts()` | `GET alertes/` (`?actives=1`) | See the alert mapping below |
| `/`, `/qg`, `/sms`: `cockpit.summary()` | `GET cockpit/` | `temperature` = `temperature_air`. `active_alerts` = unresolved alerts. `danger_alerts` = those with `critique`. `status` = `etat` (ok to ok, attention to warning, critique to danger) |
| `/missions`: `list_tasks(day)` | `GET taches/` | See tasks below |
| `/missions/<id>`: `get_task()` | `GET taches/<id>/` | `notes` = description, numbered `etapes`, duration and frequency |
| `/sortie`: `pack_status()` | `GET sorties/` | Current outing = newest sortie not `terminee` (same rule as the principal cockpit). See pack below |
| `/vigilance`: `get_test()` | none | Our own quiz (question bank of our DB, nothing written) |
| `/qg`: `hq_report()` | `GET vigilance/` + summaries | History = 10 latest tests, `score/100`. Explorer name and mission day are ours |
| `vigilance.summary()` | `GET vigilance/` | `tests_today` = tests whose `realise_le` is today (Africa/Windhoek) |

### Alert mapping

| Principal | Ours |
|---|---|
| `niveau` info / attention / critique | `level` info / warning / danger |
| `type` chaleur, hydratation, cardiaque | `kind` chaleur |
| `type` orage, vent | orage |
| `type` serpent | serpent |
| `type` energie | batterie |
| `type` vigilance | vigilance |
| oxygene, respiration, tension, sos, blessure, egare, materiel, equipement | autre |
| `titre` + `message` + `consigne` | `message` |
| `source` "Explorateur" / anything else | `source` web / capteur |
| `acquittee`, `acquittee_le` | `acknowledged`, `acknowledged_at`, `ack_source` "web" (the principal stores no origin) |

"Active" follows the principal meaning: an alert stays active until it is **resolved**
(the danger is over). Acknowledging only stops the alarm. Sensor alerts (heat,
hydration, wind and so on) therefore stay in the list, marked acknowledged, until the
value is back to normal.

### Tasks

Principal tasks recur every `frequence_heures` hours (0 = one-off) and have a `statut`
(a_faire, en_retard, bientot, ok). They are not scheduled per day.

| Principal | Ours |
|---|---|
| `categorie` sante, maintenance, survie, camp, science | `category` sante, maintenance, securite, camp, sante |
| `frequence_heures` 0 / other | `recurrence` once / daily (the exact frequency is shown in `notes`) |
| today: `statut` ok or bientot ("up to date") | `done` true, `done_at` = `derniere_realisation` |
| another day (`?jour=`): one of the last 5 `realisations` on that day | `done` |
| realisation `commentaire` "via terminal" | `done_source` "terminal" (otherwise "web") |

### Pack (outing check-list)

| Principal (`ItemSortie` + `equipement`) | Ours (`item`) |
|---|---|
| `equipement.code`, `nom` | `slug`, `name` |
| `categorie` communication, eau, vivres, securite, sante, technique, bivouac | communication, eau, vivres, securite, securite, technique, technique |
| every line of the check-list | `required` true |
| `verifie`, or a battery problem (`probleme_detail.code` batterie or autonomie_max) | `present` |
| `equipement.batterie` when `a_batterie` | `charge_pct` |
| ceil(duree_heures x 1.5 / autonomie_heures x 100), capped at 100 | `min_charge_pct` (principal rule `MARGE_AUTONOMIE`) |
| `verifie` and no `probleme` | `ok` |
| sortie `statut` prete or en_cours | `ready` |
| no outing in progress | `{ready: false, items: [], ...}`: the screen says "Aucune sortie en préparation" |

`missing` = lines not present (out of service, out of stock, to check by hand, not
checked). `low_charge` = present but not ok (battery).

## Writes: terminal command to principal call

| Terminal write | Principal call | JSON body | Origin recorded |
|---|---|---|---|
| `POST /missions/<id>` `fait=1` | `POST taches/<id>/realiser/` | `{"conforme": true, "commentaire": "via terminal"}` | yes, in `commentaire` |
| `POST /missions/<id>` `fait=0` | none: **unsupported** (400) | none | none |
| `POST /sortie` `item=<code>&present=1\|0` | `PATCH items-sortie/<line id>/` | `{"verifie": true\|false}` | no field |
| `POST /sortie` `item=<code>&charge=N` | `PATCH equipements/<id>/` then `POST sorties/<id>/verifier/` | `{"batterie": N}` then `{}` | no field |
| `POST /cockpit/capteurs` `frequence_cardiaque=N` | `POST capteurs/` | `{"champ": "rythme_cardiaque", "valeur": N, "appareil": "terminal"}` | yes, `appareil` |
| `POST /cockpit/capteurs` with another sensor | none: **unsupported** (400) | none | none |
| `POST /cockpit/alertes/<id>` `ack=1` | `GET alertes/<id>/` (404 check) then `POST alertes/<id>/acquitter/` | `{}` | no field |
| `POST /vigilance` `reponses=a,b,c` | `POST vigilance/`, then `GET alertes/?actives=1` for the alert | `{"temps_reaction_ms": 280, "erreurs": 3 x wrong answers, "mode": "manuel", "repondu": true}` | no field |
| (internal) `cockpit.raise_alert("serpent", ...)` | `POST cockpit/signaler/` | `{"type": "serpent", "note": message}` | principal sets `source` "Explorateur" |

Notes on the writes:

- **fait=0**: the principal API cannot delete a realisation. Clearing
  `derniere_realisation` with a PATCH would make the history lie. The terminal shows:
  "Sur l'application principale, une réalisation enregistrée ne peut pas être annulée
  (fait=0 indisponible)."
- **Sensors**: the principal app measures its sensors itself, with a simulation and real
  weather from Open-Meteo. From outside it only accepts connected devices: `rythme_cardiaque`
  (25 to 230), `spo2` and `temperature_corporelle`. Our terminal list contains only
  `frequence_cardiaque` from that set. Any other sensor gets: "Sur l'application principale,
  seul frequence_cardiaque peut être envoyé (25 à 230 bpm) ...". The value replaces the
  simulated heart rate for 20 s. Alerts come from the principal's own rules on its next
  measure: the result screen lists any `cardiaque` alert created since the push.
- **Charge**: `verifier` recomputes the whole check-list, exactly like the principal's own
  "Vérifier" button. A manual `verifie` set earlier on another line can be recomputed.
- **Acknowledge**: when the alert is already acknowledged, no POST is sent. This keeps
  the first acknowledgement, as our service does.
- **Origin**: the principal models have no `source` column. "Via terminal" is stored
  where a free field exists (`commentaire`, `appareil`). The ack and pack result screens still
  show "via terminal". The ack, pack and vigilance writes cannot be traced back
  to the terminal afterwards.

## Concepts that differ

- **Vigilance**: the principal test is a **reflex test** (reaction time in ms and errors give
  a score out of 100, then ok, degrade or critique). curl cannot measure reflexes, so the
  terminal keeps our 3-question quiz and records it as a principal test with
  `temps_reaction_ms` 280 (the principal's zero-penalty reference) and 3 errors per wrong
  answer. With these values, the principal bands match our verdict: 3/3 gives 100 (ok);
  2/3 gives 64 (degrade, our fatigue); 1/3 gives 28 and 0/3 gives 0 (critique, our danger).
  The principal app raises its own vigilance alert. `/qg` shows principal scores out of
  100 (`mode` manuel shows as "site web", auto as "contrôle auto").
- **Tasks**: recurring protocols with steps and a due status, not one list per day (see
  above). The steps are shown as the task's instructions.
- **Pack**: an outing check-list generated by duration, difficulty and mode, with
  automatic checks (stock, battery autonomy x 1.5, out of service). It is not a fixed
  list with a minimum charge.
- **Alerts**: they have two states, acknowledged and resolved. Our model has only
  acknowledged.
- **Weather forecast**: none on the principal app, so the screen says "Aucune prévision
  météo disponible".

## Before the jury: deployment checklist

1. Nginx on the VPS: send curl traffic for `defi-principal-bytestorm.nuit2026.com` to
   port 8005 and keep the `Host` header (`proxy_set_header Host $host`).
2. Our service env: `PRINCIPAL_API_URL=http://127.0.0.1:8000/api` (the default).
3. The principal production DB is almost empty because its `init_demo` was never run.
   The screens show intentional empty states. It is the principal team's call to seed it.
4. Smoke test (read-only), from the VPS:
   `curl -s -H "Host: defi-principal-bytestorm.nuit2026.com" -A curl/8.7.1 http://127.0.0.1:8005/missions`.
