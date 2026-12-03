#!/bin/bash
# Jury checklist in one command (docs/CURL-CHALLENGE.md). Run it from a phone hotspot:
#   bash docs/ui-polish/jury-check.sh                 # production
#   bash docs/ui-polish/jury-check.sh http://localhost:8080
# Each line: PASS/FAIL, HTTP status, time, lines over 80 characters, path.
# The POST checks change the data: re-seed production afterwards (see DEPLOY.md).

SITE=${1:-https://bytestorm.nuit2026.com}
UA="curl/8.7.1"
fails=0

check() {  # check EXPECTED_STATUS PATH [curl args...]
  local want=$1 path=$2; shift 2
  local body meta code time ctype wide
  body=$(mktemp)
  meta=$(curl -sL --max-time 10 -A "$UA" -o "$body" -w '%{http_code} %{time_total} %{content_type}' "$@" "$SITE$path")
  read -r code time ctype <<<"$meta"
  wide=$(perl -CS -ne 's/\e\[[0-9;?]*[A-Za-z]//g; print if length($_)-1 > 80' <"$body" | wc -l | tr -d ' ')
  html=$(grep -cE '<[A-Za-z!/]' <"$body")
  local ok=PASS
  [[ "$code" == "$want" && "$ctype" == text/plain* && "$wide" == 0 && "$html" == 0 ]] || ok=FAIL
  awk -v t="$time" 'BEGIN { exit !(t < 10) }' || ok=FAIL
  [[ $ok == FAIL ]] && fails=$((fails + 1))
  printf '%s  %s  %5.2fs  wide=%s  %s %s\n' "$ok" "$code" "$time" "$wide" "${*:+POST}" "$path"
  rm -f "$body"
}

echo "Site: $SITE"
for p in / /aide /cockpit /cockpit/alertes /cockpit/itineraire /cockpit/capteurs \
         /missions /missions/22 /sortie /vigilance /qg "/?T" "/missions?T"; do
  check 200 "$p"
done
check 404 /nimporte
check 200 /missions/22 -d "fait=1"
check 200 /sortie -d "item=telephone&charge=95"
check 200 /cockpit/capteurs -d "temperature=52"
check 200 /cockpit/alertes/12 -d "ack=1"
check 200 /vigilance -d "reponses=b,a,a"
check 400 /missions/22 -d "fait=x"

anim=$( { /usr/bin/time -p curl -sN --max-time 10 -A "$UA" -o /dev/null "$SITE/anim"; } 2>&1 | awk '/^real/ {print $2}')
if awk -v t="$anim" 'BEGIN { exit !(t < 10) }'; then echo "PASS  /anim ${anim}s"; else echo "FAIL  /anim ${anim}s"; fails=$((fails + 1)); fi

ctype=$(curl -sI --max-time 10 -A "$UA" "$SITE" | tr -d '\r' | awk -F': ' 'tolower($1)=="content-type" {print $2}')
browser=$(curl -s --max-time 10 -A "Mozilla/5.0" -H "Accept: text/html" "$SITE" | head -c 15)
[[ "$ctype" == "text/plain; charset=utf-8" ]] && echo "PASS  curl gets $ctype" || { echo "FAIL  curl gets '$ctype'"; fails=$((fails + 1)); }
[[ "$browser" == "<!doctype html>" ]] && echo "PASS  browser gets HTML" || { echo "FAIL  browser gets '$browser'"; fails=$((fails + 1)); }

echo
if [[ $fails == 0 ]]; then echo "ALL PASS"; else echo "$fails FAIL"; fi
echo "Reminder: the POST checks changed the data. Re-seed production (DEPLOY.md)."
exit $fails
