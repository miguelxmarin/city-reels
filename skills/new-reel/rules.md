# City Reels rules (each one cost a rework; don't relax them)

## The format
- 9:16, 1080×1920, 30 fps, **341 frames (11.37 s)**, 7 shots on the grid **55/39/54/52/39/51/51** frames.
- Title on frames 0–29: `how <City> must feel like...` (only the place name capitalized). Caption = the same text. No emoji, no hashtags, no flag.
- Look: `assets/STYLE_LOCKED.txt`, appended **verbatim** after the scene line. Never add or "improve" style words (an extra anchor once turned the look into Minecraft).

## Shot list (in this order)
1 heroic opener · 2 POV from a vehicle that fits the place · 3–6 four different real activities (mix sitting, sliding, eating, gliding, dancing; never four walks) · 7 night finale with real motion.

## Scene-line rules
1. **Real.** Every activity, place and vehicle is something a visitor can really do or see there **this season**. One source link per shot in the brief. No source → swap the shot.
2. **Vehicle fits the place:** snowcat or sleigh in the Alps, Riva boat on Capri, supercar in Dubai. Never a vintage SUV or convertible where it makes no sense.
3. **Season traps:** check closures, off-season lifts, race weeks and market end dates for the posting week.
4. **Rear view or POV.** Lead with "Rear view, camera behind them: the backs of …, never their faces". POV says "No hands, no arms, no people visible."
5. **Wardrobe for every person** (colour + garment). Distinct cast per shot, men and women balanced, no elderly people, no Hawaiian shirts.
6. **End every scene line with "No signs, no lettering or logos."**
7. **Night and indoor lines say "no sunglasses or eyewear"** (the style block asks for NPC sunglasses). Indoor lines start "Indoors, no sky,".
8. **At most one toast per reel**, held low, **only in shot 7**. Zero is fine. Other natural drink moments say "No drinks".
9. **No repeats from the last 3 reels** (`~/CityReels/history.json`): poses, setups, vehicles, finales.
10. People small in frame, full body: landmark in the upper half, people in the lower half.

## Clip (image-to-video) prompt
Scene line + one gentle camera line + this tail:
`Every person stays in frame and visible the whole time; nobody disappears or appears; natural speed. Correct number of arms, hands and legs; faces stay stable. Keep exactly the same rough pixelated low-poly retro game look as the first frame; nothing becomes smooth or realistic. No HUD, no text, no signs or logos appear.`
Camera moves: slow push-in (food, hangouts), slow pull-back (seated, landscapes), chase cam behind a vehicle, slow tracking behind walkers. Never sprinting, jumping crowds, whip-pans or shaky handheld.

## Still check (before paying for any clip)
Reject a still with: extra or missing limbs, faces to camera, hands in a POV, any lettering/HUD/logo, sky in an indoor shot, sunglasses at night, warped bodies, a cut-off vehicle.

## Cut check (look at `final/qa/sheet.jpg`: row N = shot N, early/mid/late)
Reroll a shot if a person vanishes, appears, morphs or warps, text appears, or the finale is frozen. A minor flaw on a ≤1.5 s shot is a keep. Max 2 clip generations per shot; after that use a slow zoom on the still (`ffmpeg zoompan`) for shots 1–6.

## Editing
Never speed clips up. 24→30 fps is frame duplication only (the script does it).
