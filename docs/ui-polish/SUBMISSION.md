# Défi "curl-moi ça": submission (paste on the platform before 08:01)

Required by the organizer: root URL, three curl commands in order, team name, contact.
No video, no file. *"Si la commande officielle ne renvoie pas de texte sur la racine, le rendu
n'est pas évalué."*

## To paste

```
Adresse de la racine : https://bytestorm.nuit2026.com

Commandes (dans l'ordre) :
1. curl -sL https://bytestorm.nuit2026.com
2. curl -sL -d "fait=1" https://bytestorm.nuit2026.com/missions/22
3. curl -sL https://bytestorm.nuit2026.com/cockpit

Équipe : ByteStorm
Contact : mohasseenn@gmail.com
```

## Why these three commands

1. **Home** (eliminatory): application name, purpose in 3 lines, status of each module, the
   "À FAIRE MAINTENANT" action and every command.
2. **Write action** (interaction, 6 points): the screen answers "TÂCHE VALIDÉE" with the progress
   bar; the same task appears done, marked "via terminal", on the web `/missions` page.
3. **Cockpit** (flair, 6 points): gauges with thresholds, 24-hour trend lines, alerts, weather.

## Before submitting

Run the 3 commands once from a phone hotspot (or `bash docs/ui-polish/jury-check.sh`), then
re-seed, because the write changes the data:

```bash
ssh bytestorm@77.216.173.8 'cd /var/www/DefiS5-ByteStorm/backend && ../.venv/bin/python manage.py seed_namib'
```

## Accepted risk

The défi says *"Ce n'est pas un second projet… Le défi se greffe sur votre réponse au sujet
national"*. The team's national-subject site is https://defi-principal-bytestorm.nuit2026.com, and
this submission uses a separate app on the same subject. Decision taken: submit this site anyway.
Possible effect: fewer points for "lien avec le sujet national" (2 points).
