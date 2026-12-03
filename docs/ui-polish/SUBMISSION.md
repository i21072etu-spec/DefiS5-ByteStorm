# Submission texts (ready to paste)

## Défi "curl-moi ça" (Othila Academy)

**URL:** https://defi-principal-bytestorm.nuit2026.com
(fallback if the national-subject site is down: https://bytestorm.nuit2026.com)

**Texte (FR):**

> Notre réponse au sujet national, « Seul dans le Namib », est une seule application avec deux
> faces sur la même adresse. Un navigateur reçoit le site React ; `curl` reçoit la même application
> en texte, 80 colonnes, couleurs ANSI, avec les mêmes données. Le serveur décide à chaque requête
> (User-Agent et en-tête Accept, `?format=text` pour forcer, `?T` pour retirer les couleurs).
>
> C'est le cockpit pensé pour une liaison satellite texte : chaque page indique sa taille en Ko, et
> `/sms` résume l'état de l'explorateur en moins de 160 caractères, la taille d'un SMS Iridium.
>
> À essayer :
> ```
> curl -sL https://defi-principal-bytestorm.nuit2026.com
> curl -sL https://defi-principal-bytestorm.nuit2026.com/aide
> curl -sL https://defi-principal-bytestorm.nuit2026.com/cockpit
> curl -sL https://defi-principal-bytestorm.nuit2026.com/missions
> curl -sL -d "fait=1" https://defi-principal-bytestorm.nuit2026.com/missions/[n°]
> curl -sL https://defi-principal-bytestorm.nuit2026.com/sortie
> curl -sL https://defi-principal-bytestorm.nuit2026.com/vigilance
> curl -sL https://defi-principal-bytestorm.nuit2026.com/qg
> curl -sL https://defi-principal-bytestorm.nuit2026.com/sms
> curl -sN https://defi-principal-bytestorm.nuit2026.com/anim
> ```
> Une tâche validée avec `curl -d "fait=1"` apparaît sur la page Missions du site web, marquée
> « via terminal ». Toujours en `https://` : en `http://`, une redirection transforme le POST en GET.

(Replace `[n°]` with a real task number once the national-subject database is seeded.)

## Sujet national

**URL:** https://defi-principal-bytestorm.nuit2026.com
**Code:** https://github.com/i21072etu-spec/defi2018 (national subject),
https://github.com/i21072etu-spec/DefiS5-ByteStorm (terminal layer for the curl défi)

The site only says projects are "déposés sur le site pérenne" and the night ends Friday 4 December
at 08:01. Check the team page on nuitdelinfo.com for the exact fields (URL, repo, video?) before 07:30.
