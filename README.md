# City Reels

Retro-game "how [City] must feel like..." Reels, made and posted to your Instagram by Claude Code. Set it up once and a new reel goes out every day.

## Setup: two steps, about 15 minutes, nothing to learn

**You need:** an Instagram **Business or Creator** account (a free switch in the Instagram app) and about $10 for AI video credit (one reel ≈ $2). Everything else gets set up for you.

**1. Get Claude.** Sign up at [claude.ai](https://claude.ai) and choose the **Pro** plan. Claude Code comes with it.

**2. Paste one line.** Open a terminal (Mac: press Cmd+Space, type *Terminal*. Windows: press Start, type *PowerShell*), paste the line for your computer and press Enter:

- Mac: `curl -fsSL https://raw.githubusercontent.com/miguelxmarin/city-reels/main/install.sh | bash`
- Windows: `irm https://raw.githubusercontent.com/miguelxmarin/city-reels/main/install.ps1 | iex`

It installs Claude Code and City Reels (no Git or admin password needed), then opens Claude. Log in with your Claude account, and Claude walks you through the rest: three sign-in links (RealisticAds for the video credit, Composio for posting, Instagram), your first reel (shown to you before it posts), and when you want it to post. Then it schedules itself.

Your computer needs to be on at the scheduled time; if it was asleep, the run starts when it wakes.

## Using it
Just talk to Claude inside the `CityReels` folder:
- "make a reel for Zermatt"
- "post it" (when a reel is waiting for review)
- "switch to automatic posting" · "post twice a day" · "pause autopilot" · "use a new song" · "add Bali to the list"

## Updates
Paste the same line again. Your settings, list, history and connections stay as they are.

## What it does
Researches the city (what's real this season), writes 7 shot prompts using rules learned from real posts, makes stills and image-to-video clips on RealisticAds.ai, edits them to a beat grid with a retro grade, checks every frame, and posts through Composio. It stops if a reel would go over your spend cap and never posts the same city twice.

## Music
The kit includes its song (used with the artist's written permission), and every edit is cut to its beat. To use your own, tell Claude "use a new song".

## Where things live
`~/CityReels/`: `config.json` (your choices), `cities.txt` (queue), `history.json` (what's posted), `reels/<city>/` (every file of every reel), `autopilot.log`.
