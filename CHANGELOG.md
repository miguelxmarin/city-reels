# Changelog

Bump `version` in `.claude-plugin/plugin.json` on every change, or `claude plugin update` won't pick it up.

## 1.1.0 (2026-12-15)
- One-line installers (`install.ps1`, `install.sh`) for people starting from zero: install Claude Code if missing, download the kit as a zip (no Git: plugin installs from GitHub fail without it), install the plugin, start setup. Re-running = update. Tested on Windows with Git hidden.
- Setup asks when to post (or "not yet") before scheduling anything.
- Autopilot schedules itself: `reel.py schedule on|off|status` uses Task Scheduler (Windows) or launchd (Mac) to run `claude -p "/city-reels:autopilot"` in the background. The desktop-app step is gone; setup is two steps. Tested on Windows (daily, twice a day, weekdays, off).

## 1.0.2 (2026-12-15)
- Bundled the original track (assets/song.mp3, 136 BPM, artist's written permission) as the default song: setup no longer asks about music.

## 1.0.1 (2026-12-15)
- Windows + macOS: bash scripts replaced by one Python tool (`reel.py`); Python via uv and ffmpeg downloaded into ~/CityReels/bin, no admin and no Homebrew needed. Install line uses `;` so it runs in PowerShell 5.1 and zsh.
- Tested on Windows from an empty home folder (uv → ffmpeg 9.1 → font → edit → 5/5 spec PASS, unicode path and title).

## 1.0.0 (2026-12-15)
- First packaged version, from the Grok-bot City Reels bundle (Dec 15 rules: toasts, repeats, eyewear, POV, signage, season traps).
- Generation on RealisticAds.ai (Nano Banana stills, Grok Imagine clips); posting through the Composio Python SDK (local file upload, no hosting).
- Setup, new-reel and autopilot skills; edit tested on Windows with synthetic clips.
