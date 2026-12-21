# HUFC Season Planner — daily quality check

This branch only holds the test kit for the daily check. The live app is on `main`.

Run it against a copy of `main`:

```
git clone https://github.com/4s45d77rv5dkambo/HUFC-Season-Planner app
git clone --branch qa-tools https://github.com/4s45d77rv5dkambo/HUFC-Season-Planner kit
pip install --break-system-packages playwright   # if missing; uses /usr/bin/google-chrome
bash kit/qa/run_all.sh app
```

It takes about an hour and writes `kit/qa/out/report-raw.txt` (plus screenshots in `kit/qa/out/`).

What it checks:
1. Code scan (eslint, errors only)
2. Every screen, every button (computer size), watching for errors — and every greyed-out button, with any that should normally work (take out, remove, add, save…) marked LOOK
3. Random tapping and typing on six screens, then a scan of the saved data for damage
4. Main features: Saved practices, Analysis (computer + phone), Clips, same-time practices, Practices 4 a page, joining per-team copies, saved-board clips, undo/redo, Matchday squads (fill a team's squad, take players out — no option greyed out by mistake — and a lineup for that day follows), injuries (attendance goes by the day it is for), drawing on a clip (with the online planner's page rules), ⚡ Follow by itself (and closing the clip part-way)
5. Opening with no signal (offline copy) and on a slow connection
6. Speed at phone speed: start-up (normal and busy coach) and tap timings
7. Phone layout: anything sticking off the edge of the screen
8. The Windows copy opens without errors

Known test-only noise (not app bugs): "Service Worker registration blocked by Playwright" and "Cannot read properties of undefined (reading 'update')" — both come from the test browser blocking the offline worker. Blocked connections to google/firebase hosts are the test switching sign-in off.

Also test-only: "Failed to load resource: net::ERR_FAILED" in the Follow-by-itself section (the test blocks the player-finder download on purpose) and "net::ERR_TUNNEL_CONNECTION_FAILED" for cdn.jsdelivr.net (the cloud test machine isn't allowed that host). Speed figures on the 2-CPU cloud machine jump around: if one number is high, re-run that part (prof7.py / wall2.py) two or three times before calling it a slowdown.
