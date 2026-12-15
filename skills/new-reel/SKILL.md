---
name: new-reel
description: Make and post one "how [City] must feel like..." retro-game Instagram Reel end to end (research, stills and clips on RealisticAds.ai, edit, QA, post via Composio). Use for "make a reel for <city>", "next city", "new reel".
---

# New City Reel

Everything lives in `~/CityReels/` (Windows: `C:\Users\<name>\CityReels`). Works the same on Windows and macOS: every step is a Python script, no bash needed. `<PY>` = `python` from `config.json`; `R` = absolute path of `scripts/reel.py` next to this file. Read `rules.md` (next to this file) once before writing prompts.

If `~/CityReels/config.json` is missing, run the **setup** skill first and stop.

`config.json` holds: `song`, `song_start`, `font`, `python`, `approval` (`ask` | `auto`), `max_usd_per_reel`, `image_model`, `video_model`, `posts_done`.

## 1. Pick the city
Given by the user, or the first not-yet-done line in `~/CityReels/cities.txt`. Slug = lowercase ASCII with dashes. Folder: `~/CityReels/reels/<slug>/` with `stills/ clips/ final/`.

## 2. Research (3 web searches, sent in parallel)
Top things to do there this month · signature activity, food and night scene · season traps (closures, events this week). Write `brief.md`, about 10 lines: the fitting vehicle and what would look wrong, the traps, then 7 shot lines (opener, vehicle POV, four real activities, night finale), each with a source link and what people wear. Read `~/CityReels/history.json` first and skip anything that repeats the last 3 reels.

## 3. Prompts
For each shot write `prompts/NN.txt` = one plain scene line + blank line + `assets/STYLE_LOCKED.txt` verbatim. Then check all 7 against `rules.md` in one pass and fix them. Show the user the 7 scene lines only if `approval` is `ask`, and don't wait: keep going unless they object.

## 4. Quote, then spend
- First run only: call RealisticAds `list_models`; pick the best **Nano Banana** image model (9:16) and **Grok Imagine** image-to-video (if missing: Omni Flash with `first_frame_url`). Save both ids to `config.json` and never list models again.
- Call `get_balance`. Quote: 7 stills + 7 clips + ~3 retries. If the quote exceeds `max_usd_per_reel` or the balance, stop and tell the user (top-up link: realisticads.ai).

## 5. Stills
`generate` the 7 stills (9:16) with the prompt files. Save every generation id as you get it in `ids.json`. Download each result: `<PY> R fetch <url> <reel>/stills/NN.png`. Then `<PY> R sheet <reel>` and look at `stills/sheet.jpg`.
Apply the still check in `rules.md`; regenerate a failed still once.

## 6. Clips
For each still, `generate` with the video model: start image = the still's result URL from step 5 (no upload needed), prompt per `rules.md` "Clip prompt", 6 s, 720p. **Send at most 4 at a time**; send the rest as they finish. If one fails with an internal error, resend a shorter prompt without the place name. Download: `<PY> R fetch <url> <reel>/clips/NN_raw.mp4`.

## 7. Edit and check
```
<PY> R edit <reel> "<City>"                # title "how <City> must feel like...", song/font/start from config
<PY> R verify <reel>/final/<slug>_short.mp4
```
All checks must PASS. Look at `final/qa/sheet.jpg` and `final/qa/frame010.jpg` and apply the cut check in `rules.md`. Reroll a bad shot's clip (max 2 per shot), then re-run the edit.

## 8. Post
- **Always ask before the first ever post** (`posts_done` = 0), and whenever `approval` is `ask`: show the video path and the 7-frame sheet, then wait for a yes.
- Post: `<PY> <skill>/scripts/instagram.py post <final video> "how <City> must feel like..."`. The script refuses to post a caption that is already live.
- Append `{city, slug, date, vehicle, finale, activities, permalink, cost_usd}` to `history.json`, mark the city done in `cities.txt`, and add 1 to `posts_done`.

## 9. Report (5 lines max)
Permalink · cost of this reel (from the generation ids) · balance left · anything rerolled · next city.
