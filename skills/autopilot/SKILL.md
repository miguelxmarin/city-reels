---
name: autopilot
description: Unattended City Reels run for a scheduled task. Makes the next city's reel and posts it if approval is "auto", or leaves it ready for review. Runs from the OS schedule set by `reel.py schedule on`, or when the user says "run autopilot".
---

# City Reels autopilot

Run with nobody watching. Never ask questions; when blocked, write the reason to `~/CityReels/autopilot.log` and stop.

1. Read `~/CityReels/config.json`. If `paused` is true, stop.
2. If a reel in `reels/*/final/` is waiting for review (`status.txt` = `waiting`), log "waiting for review: <city>" and stop. One waiting reel at a time.
3. Run `get_balance`. If it's below `max_usd_per_reel`, log "top up RealisticAds" and stop.
4. Run the **new-reel** skill on the next city in `cities.txt`, with these changes:
   - Don't show prompts or wait for anyone.
   - At step 8: if `approval` is `auto` **and** `posts_done` ≥ 1, post. Otherwise write `waiting` to `final/status.txt` and stop. The user posts it later by saying "post it".
   - If the cut still fails the cut check after rerolls, don't post: write `failed: <reason>` to `status.txt`.
5. Append one line to `autopilot.log`: date, city, posted/waiting/failed, permalink, cost.
