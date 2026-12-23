# Recreate a talking-head reel

Talking-head reels are mostly editing patterns on top of a person speaking: a hook, captions, punch-ins, b-roll or screens, sound on every change, and a CTA. The teardown gives you those patterns with exact settings; recreating means writing a script that fits them and an edit plan that applies them.

## 1. Transcript and pacing
- Get the words: if a transcription tool is available (Whisper, an API, the platform's auto captions), use it with word timings. If not, run `scripts/region_changes.py` on the caption band with `--strip`: it gives the exact time of every caption change and a picture of each one to read the words from.
- Measure pace: words per second (most reels run 2.6 to 3.2), sentence length, where the pauses are, how long the hook is.
- Map the structure with times: hook, setup or problem, body (the steps or story), payoff, CTA. Note how much time each part gets.

## 2. Write the user's script to the same shape
- Same structure and section lengths, the user's own story and words. Ask for their take first; don't invent their opinions.
- Hook in the first 1 to 3 s: say exactly what the video is about, show the result or the surprise on screen at the same time.
- Keep it in the target length: words = seconds x the reference's measured pace (most reels sit between 2.6 and 3.3 words per second; match theirs).
- Output a table: time, spoken line, what is on screen.

## 3. Shot list and layout
- Persistent layers first: anything on screen the whole time (a title bar, a running timer, a progress list, a watermark). In overlay-driven reels these carry the pace, so time every change in them.
From the pattern library:
- Framing: full face, or split screen (person on the bottom half, screens on the top half; note the split ratio).
- Punch-ins: which words get one, how much (often 110 to 120%), how fast (0.1 to 0.2 s), how often (every 2 to 4 s).
- B-roll and screens: what shows on each line (real screen recordings, screenshots animated in, the final result). Use real screens of real tools, not invented UI.
- Transitions between b-roll pieces: slide, scale, mask, whip.

## 4. Caption style sheet
Write the exact settings so it can be rebuilt in any editor (CapCut, Premiere, DaVinci, Descript) or with an ASS subtitle file:
- Font, weight, size at 1080x1920, case, letter spacing, line height.
- Colours: base text, highlight (active word), outline or shadow, background box if any.
- Position (y from the top in px), max words per line, max lines.
- Animation: how a line enters (pop, slide, fade), word-by-word highlight or not, scale bounce on the active word (e.g. 100 to 108% over 0.08 s).
- Emphasis rules: which words get colour, emoji or size (numbers, results, the key verb).

## 5. Sound
Use the sound tools the user named in step 5 of the skill. If they have none, pick music from the platform's in-app library (trending audio helps reach) and free effects, and give them the cue sheet to line everything up.
- Music: genre, tempo, level under the voice (usually -18 to -24 dB below speech), where it stops for emphasis and comes back.
- SFX on every visual change: whoosh on b-roll in and out, pop on captions or stickers, click on taps, riser and impact into the payoff.
- Duck the music under the voice; keep the voice at about -14 LUFS integrated.

## 6. Deliverables
- `SCRIPT.md`: the timed script table.
- `EDIT-PLAN.md`: shot list, layout, punch-ins, b-roll per line, transitions, caption style sheet, music and SFX cue sheet with times.
- `captions.srt`: one entry per caption, timed to the script (the user imports it into CapCut, Premiere, DaVinci or Descript and applies the style sheet). If the target editor supports it, an `.ass` file can carry the styling too.
- `cues.csv`: `time_s, layer, what, notes` for every card swap, punch-in, b-roll in/out, music change and SFX, so the edit can be built line by line.
- Optional: animated screens for the top half built with the motion-graphics guide.
