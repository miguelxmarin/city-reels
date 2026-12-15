# City Reels

Retro-game "how [City] must feel like..." Reels, made and posted to your Instagram by Claude Code. Set it up once and a new reel goes out every day.

## Setup (about 15 minutes, nothing to learn)

**You need:** a Claude Pro or Max plan · an Instagram **Business or Creator** account · $10 on RealisticAds.ai (one reel ≈ $2).

**1. Install Claude Code.** Open a terminal and paste one line:

- Mac / Linux: `curl -fsSL https://claude.ai/install.sh | bash`
- Windows (PowerShell): `irm https://claude.ai/install.ps1 | iex`

Then type `claude` and log in.

**2. Install City Reels.** Paste this in the same terminal:

```
claude plugin marketplace add miguelxmarin/city-reels; claude plugin install city-reels@city-reels; claude "/city-reels:setup"
```

Works the same on Windows and Mac, no admin password. Claude installs everything else (Python, ffmpeg, the font) and walks you through three sign-ins: RealisticAds, Composio (free) and Instagram. Then it makes your first reel and asks you before posting it.

**3. Turn on autopilot.** In the Claude desktop app: **Scheduled → New task**, choose the `CityReels` folder, prompt `/city-reels:autopilot`, daily. Done.

## Using it
Just talk to Claude inside the `CityReels` folder:
- "make a reel for Zermatt"
- "post it" (when a reel is waiting for review)
- "switch to automatic posting" · "pause autopilot" · "use a new song" · "add Bali to the list"

## Updates
`claude plugin update city-reels`. Your song, list, history and connections stay as they are.

## What it does
Researches the city (what's real this season), writes 7 shot prompts using rules learned from real posts, makes stills and image-to-video clips on RealisticAds.ai, edits them to a beat grid with a retro grade, checks every frame, and posts through Composio. It stops if a reel would go over your spend cap and never posts the same city twice.

## Music
The kit includes its song (used with the artist's written permission), and every edit is cut to its beat. To use your own, tell Claude "use a new song".

## Where things live
`~/CityReels/`: `config.json` (your choices), `cities.txt` (queue), `history.json` (what's posted), `reels/<city>/` (every file of every reel), `autopilot.log`.
