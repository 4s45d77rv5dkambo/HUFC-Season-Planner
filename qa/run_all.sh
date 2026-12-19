#!/bin/bash
# HUFC Season Planner — daily quality check.
# Usage (from anywhere):  bash qa/run_all.sh <folder with index.html>
# Needs: python3 + playwright, /usr/bin/google-chrome, ffmpeg, node/npm. Writes everything to qa/out/, summary in qa/out/report-raw.txt
set -u
QA=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "${1:-$QA/..}" && pwd)
OUT=$QA/out
mkdir -p "$OUT"
cd "$QA"
R=$OUT/report-raw.txt
: > "$R"
say(){ echo "$@" | tee -a "$R"; }
sec(){ say ""; say "===== $1 ====="; }
clean(){ grep -v "agent-proxy\|Service Worker registration blocked\|reading 'update'" ; }
W='await new Promise(r=>setTimeout(r,700));'

# test server for the iPhone/browser copy and the Windows copy
(cd "$REPO" && nohup python3 -m http.server 8765 >/dev/null 2>&1 &)
sleep 2
curl -s -o /dev/null -w "server %{http_code}\n" http://localhost:8765/index.html | tee -a "$R"
say "build: $(grep -o 'hufc-build" content="[0-9]*' "$REPO/index.html" | grep -o '[0-9]*$')  version: $(python3 -c "import re,sys;print(re.search(r\"SET_HISTORY = \[\s*\{v:'([0-9.]+)'\",open(sys.argv[1],encoding='utf-8').read()).group(1))" "$REPO/index.html")"

# a test match video (removed at the end)
ffmpeg -loglevel error -y -f lavfi -i testsrc=size=640x360:rate=25 -f lavfi -i sine=frequency=440 -t 120 -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest "$REPO/_t_match.mp4"

# test data: a normal coach (40 sessions, 20 lineups) and a busy one (200 sessions, 80 lineups)
python3 gen2.py 40 20 "$OUT/med.json" >/dev/null && python3 gen2.py 200 80 "$OUT/big.json" >/dev/null
rm -rf "$OUT/p_med" "$OUT/p_big" "$OUT/p_seed"
timeout 300 python3 seed_profile.py "$OUT/p_med" "$OUT/med.json" 2>&1 | clean | tail -1
timeout 300 python3 seed_profile.py "$OUT/p_big" "$OUT/big.json" 2>&1 | clean | tail -1
cp -r "$OUT/p_med" "$OUT/p_seed" && timeout 300 python3 mkseed.py "$OUT/p_seed" 2>&1 | clean | tail -1   # + a match video, a pre-game and an analysis
fresh(){ rm -rf "$OUT/w_$1"; cp -r "$OUT/$2" "$OUT/w_$1"; echo "$OUT/w_$1"; }

sec "1. CODE SCAN (eslint, errors only)"
[ -d node_modules/eslint ] || npm i --silent --no-audit --no-fund eslint globals >/dev/null 2>&1
python3 ext.py "$REPO/index.html" "$OUT/app.js" >/dev/null
npx eslint -f json "$OUT/app.js" > "$OUT/lint.json" 2>/dev/null
python3 - "$OUT" <<'EOF' | tee -a "$R"
import json, sys
d = json.load(open(sys.argv[1] + '/lint.json'))[0]['messages']
src = open(sys.argv[1] + '/app.js', encoding='utf-8').read().split('\n')
errs = [m for m in d if m['severity'] == 2 and not (m['ruleId'] == 'no-undef' and m['message'].split("'")[1] in ('jspdf','PptxGenJS','firebase','JSZip','pdfjsLib','html2canvas','ort'))]
print('errors:', len(errs), '(warnings:', len(d) - len(errs), ')')
for m in errs[:30]: print(' ', m['line'], m['ruleId'], m['message'], '|', src[m['line']-1].strip()[:120])
EOF

sec "2. EVERY SCREEN, EVERY BUTTON (computer size)"
{ grep -v '^pregame|' mkjobs.txt; echo "pregame|document.getElementById('homePgNewBtn').click()"; } | while IFS='|' read -r n js; do
  js=${js//\$W/$W}
  o=$(timeout 1500 python3 mk.py "$js" "$(fresh mk_$n p_seed)" 2>&1 | clean)
  nb=$(echo "$o" | grep -o '### [0-9]* buttons' | grep -o '[0-9]*')
  er=$(echo "$o" | sed -n '/---ERRORS---/,$p' | grep -v -- '---ERRORS---' | grep -c .)
  say "$n: ${nb:-0} buttons, $er errors"
  [ "$er" != "0" ] && echo "$o" | grep -B1 -A3 'click \|---ERRORS---' | head -20 | tee -a "$R"
done

say "--- greyed-out buttons on each screen (any that should work are marked LOOK)"
{ grep -v '^pregame|' mkjobs.txt; echo "pregame|document.getElementById('homePgNewBtn').click()"; } > "$OUT/jobs-now.txt"
timeout 1500 python3 dis1.py "$(fresh dis p_seed)" "$OUT/jobs-now.txt" "$REPO/index.html" 2>&1 | clean | grep -v "^---ERRORS---\|^\[warning\]" | cut -c1-300 | tee -a "$R"

sec "3. RANDOM TAPPING AND TYPING (150 steps a screen)"
for job in "home|void 0|1" "session|(async()=>{document.querySelector('#hsNav [data-page=sessions]').click(); $W document.querySelector('#homeSessions .ses-row, #homeSessions .session-card').click();})()|2" \
           "pregame|document.getElementById('homePgNewBtn').click()|3" "lineup|(async()=>{document.querySelector('#hsNav [data-page=lineups]').click(); $W [...document.querySelectorAll('.ses-row,.luf-card,.session-card')].find(c=>c.offsetParent).click();})()|5" \
           "analysis|(async()=>{document.querySelector('#hsNav [data-page=analysis]').click(); $W [...document.querySelectorAll('.ses-row,.luf-card,.session-card')].find(c=>c.offsetParent).click();})()|6" \
           "squads|document.getElementById('homeSquadsBtn').click()|4"; do
  IFS='|' read -r n js s <<< "$job"
  o=$(timeout 900 python3 monkey.py "$(fresh mo_$n p_seed)" "$js" 150 $s 2>&1 | clean)
  e=$(echo "$o" | grep -o 'PAGEERROR[^"]*\|\[error\][^"]*' | sort | uniq -c)
  say "$n: $(echo "$o" | grep -c '^STEP .*PAGEERROR\|^STEP .*\[error\]') steps with errors"
  [ -n "$e" ] && { echo "$e" | head -8 | tee -a "$R"; echo "$o" | grep -A1 '^STEP .*PAGEERROR\|^STEP .*\[error\]' | head -12 | tee -a "$R"; }
  d=$(timeout 120 python3 dscan.py "$OUT/w_mo_$n" 2>&1 | clean | grep "^{")
  say "  saved data after: $d"
done

sec "4. MAIN FEATURES"
run(){ label=$1; shift; o=$(timeout 600 python3 "$@" 2>&1 | clean | grep -v '^present'); say "--- $label"; echo "$o" | cut -c1-400 | tail -22 | tee -a "$R"; }
run "Saved practices + picker" f1.py "$(fresh f1 p_med)"
run "Analysis (computer)" ana1.py "$(fresh ana_d p_med)"
run "Analysis (phone)" ana1.py "$(fresh ana_m p_med)" m
run "Clips page + add a clip to a pre-game" cl1.py "$(fresh cl p_med)"
run "Run sheet: same-time practices + Practices 4 a page" rs1.py "$(fresh rs p_med)"
run "Joining per-team copies of a session" mt1.py "$(fresh mt p_med)"
run "A saved board keeps its clip video" pf1.py "$(fresh pf p_med)"
run "Undo / redo" undo1.py "$(fresh un p_med)"
run "Matchday squads: fill, take out, lineup follows" md1.py "$(fresh md p_med)"
run "Injuries: attendance goes by the day it is for" av1.py "$(fresh av p_med)"
run "Drawing on a clip (as in the online planner too)" draw1.py "$(fresh dr p_med)"
run "Follow by itself on a clip, and closing the clip part-way" fol1.py "$(fresh fo p_med)"

sec "5. OPENING: with no signal, and on a slow connection"
o=$(fresh off p_med); rm -rf "$o/Default/Service Worker"
timeout 300 python3 offl.py "$o" 2>&1 | clean | tail -2 | tee -a "$R"
timeout 400 python3 slow1.py "$(fresh slow p_med)" 4000 2>&1 | clean | tail -1 | tee -a "$R"

sec "6. SPEED AT PHONE SPEED (4x slower CPU)"
for d in med big; do
  p=$(fresh sp_$d p_$d)
  for i in 1 2; do say "start-up $d (open $i): $(timeout 300 python3 prof7.py "$p" 2>&1 | clean | head -1 | cut -c1-200)"; done
done
timeout 400 python3 wall2.py 4 "$(fresh wall p_med)" index.html 2>&1 | clean | tail -10 | tee -a "$R"

sec "7. PHONE LAYOUT (anything off the edge of the screen)"
timeout 900 python3 lay1.py "$(fresh lay p_seed)" 2>&1 | clean | cut -c1-300 | tee -a "$R"

sec "8. WINDOWS COPY (opens without errors)"
timeout 300 python3 wincheck.py "$(fresh win p_med)" 2>&1 | clean | tail -4 | tee -a "$R"

rm -f "$REPO/_t_match.mp4"
say ""; say "DONE $(date)"
