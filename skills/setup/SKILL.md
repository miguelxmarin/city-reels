---
name: setup
description: One-time City Reels setup. Installs ffmpeg/Python/fonts, connects RealisticAds.ai and Instagram (Composio), picks a city list, makes and posts the first test reel, then asks when to post and schedules itself. Use for "set up city reels", "install", "start".
---

# City Reels setup

Goal: from nothing to the first reel live on Instagram, with the user only clicking links and pasting one key. **Do every technical step yourself.** Talk to the user in short plain sentences, one action at a time, and say what's happening while installs run. Re-running setup is safe: skip steps that are already done.

## 1. Workspace and tools (you do it, no admin password needed on Windows or Mac)
Works the same on Windows (PowerShell or Git Bash) and macOS (zsh). Everything goes into `~/CityReels/` (Windows: `C:\Users\<name>\CityReels`). `R` below = absolute path of `../new-reel/scripts/reel.py` next to this skill.
Always pass **absolute paths** to programs: PowerShell does not expand `~` for them.
1. Create `~/CityReels/reels/`.
2. **uv** (gets Python without admin rights), only if `uv --version` fails:
   - macOS/Linux: `curl -LsSf https://astral.sh/uv/install.sh | sh` → `~/.local/bin/uv`
   - Windows: `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"` → `%USERPROFILE%\.local\bin\uv.exe`
   - Use the full path to uv in this session (PATH only updates in a new terminal).
3. **Python + libraries:** `uv venv ~/CityReels/.venv --python 3.12`, then `uv pip install --python <PY> pillow composio`.
   `<PY>` = `~/CityReels/.venv/Scripts/python.exe` on Windows, `~/CityReels/.venv/bin/python` on macOS/Linux. Use `<PY>` for every script from now on; save it in config as `python`.
4. **ffmpeg:** `<PY> R install-ffmpeg` (Windows and Mac: downloads ffmpeg + ffprobe into `~/CityReels/bin`; Apple Silicon and Intel are both handled).
5. **Font:** `<PY> R font` (Poppins SemiBold, SIL Open Font License).
6. Check: `<PY> R doctor`. Everything but the Composio key should be ready.

## 2. RealisticAds.ai (images and video)
The plugin already adds the `realisticads` server. Call `get_balance`.
- If it isn't signed in, tell the user: **"Type `/mcp`, pick realisticads, choose Authenticate, and sign in with Google. Then say done."**
- If the balance is under $5: "Top up $10 at realisticads.ai (one reel costs about $2)." Wait.

## 3. Instagram (Composio)
1. Ask: "Is your Instagram a **Business or Creator** account? (Instagram app → Settings → Account type and tools → Switch to professional account. Free, 30 seconds.)"
2. "Open **dashboard.composio.dev**, sign up free, go to Settings → API Keys, copy your key and paste it here."
3. Save it as `COMPOSIO_API_KEY=<key>` in `~/CityReels/.env`. Never print the key back.
4. Run `<PY> <new-reel skill>/scripts/instagram.py connect` in the background, show the user the link it prints, and say "Open it and approve Instagram." Wait for `connected`, then run `whoami` and confirm the username with the user.

## 4. Song (nothing to do)
The kit ships its own track (`../new-reel/assets/song.mp3`, 11.39 s, 136 BPM, used with the artist's written permission), and the edit is cut to its beats. Don't ask about music. Only if the user later wants their own: save it as `~/CityReels/song.mp3`, run `<PY> R song-start ~/CityReels/song.mp3`, and save `song` + `song_start` in config.

## 5. Choices (one AskUserQuestion with these 3 questions)
First say in one line: "Autopilot runs on this computer, so it needs to be on (asleep is fine, it catches up when it wakes)."
- **Autopilot: when should I post?** Every day at 9:00 (recommended) · Twice a day, 9:00 and 18:00 · 3 times a week (Mon, Wed, Fri at 9:00) · Not yet, I'll turn it on later. A custom time typed in "Other" is fine.
- **Review:** "Show me each reel before it posts" (`ask`) or "Post automatically" (`auto`). The first reel always waits for a yes either way.
- **Spend cap per reel:** $3 (recommended) · $5.
Write `~/CityReels/cities.txt` with 30 luxury destinations, **alpine first** (alpine reels have performed best so far): e.g. Zermatt, St. Moritz, Courchevel, Verbier, Kitzbühel, Cortina d'Ampezzo, Gstaad, Aspen, Val d'Isère, Lech, then lakes, coasts and cities (Monaco, Lake Como, Capri, Dubai, Mykonos, Tulum…). The user can edit it any time.
Add to `config.json` (the scripts already saved `ffmpeg`, `ffprobe`, `font`; merge, don't overwrite): `python`, `approval`, `max_usd_per_reel`, `posts_done: 0`.
Create `history.json` as `[]`.

## 6. Permissions for unattended runs
Write `~/CityReels/.claude/settings.json`:
```json
{ "permissions": { "allow": ["Bash", "PowerShell", "Read", "Write", "Edit", "WebSearch", "WebFetch",
  "mcp__plugin_city-reels_realisticads", "mcp__realisticads"] } }
```

## 7. First reel
Run the **new-reel** skill on the first city. It asks the user before this first post. When it's live, show the link.

## 8. Autopilot (only what the user chose in step 5)
- Every day: `<PY> R schedule on --times 09:00` · Twice a day: `--times 09:00,18:00` · 3 times a week: `--times 09:00 --days mon,wed,fri` · a custom time: use it.
- **Not yet:** schedule nothing. Say: "Whenever you want it, just tell me 'turn on autopilot'."

This uses the computer's own scheduler (Task Scheduler on Windows, launchd on Mac). Each run starts Claude Code in the background with the **autopilot** skill and logs to `~/CityReels/autopilot-run.log`. Confirm with `<PY> R schedule status` and tell the user the next run time.
Close with: "You're done. To change anything, just tell me: another time, more alpine, pause."
Later requests: "turn on autopilot" / "post at 7 instead" → `schedule on` with the new times; "pause" / "stop autopilot" → `<PY> R schedule off`.
