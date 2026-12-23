---
name: reverse-engineer-reel
description: Reverse engineer any short-form video (Instagram Reel, TikTok, YouTube Short, LinkedIn video) frame by frame, find the repeated patterns that make it work (cuts, caption style and caption motion, camera moves, transitions, beat grid, sound design, hook), write a teardown, then recreate the style with the user's own story. Works for motion-graphic reels and for talking-head reels with captions, b-roll and split screens. Use this whenever someone shares a reel or video file and wants to understand it, break it down, copy its style, "make one like this", study its editing, captions, music or SFX, or build their own version, even if they don't say "reverse engineer".
---

# Reverse engineer a reel

The goal is not to copy someone's video. It is to see the system behind it (the grid it is timed to, the few moves it repeats, how sound and picture lock together) so the user can rebuild that system around their own story. Great reels feel effortless because they reuse a small set of elements with strict timing; once you can name those elements and their timing, you can recreate the feel with completely different content.

Work in this order. Each step feeds the next, and skipping the frame-by-frame look is the most common reason a recreation feels "close but off".

## 0. Get the video and set up

1. Get the file. If the user gives a URL, try `yt-dlp "<url>" -o source.mp4`. Instagram often needs a login; if it fails, ask the user to download or screen-record it and give you the file. Don't try to get around a platform's login.
2. Check tools: `ffmpeg`, `ffprobe`, `python3`. `breakdown.sh` needs only plain Python; `audio_analysis.py` and `region_changes.py` also need `numpy`. If numpy is missing: `python3 -m pip install numpy` (in a virtual env if the system Python refuses), and run those two with that Python.
3. Make a working folder `<name>-teardown/` next to the video, or in the project folder if the video sits somewhere read-only.

## 1. Break it down frame by frame

Run the bundled script (it never needs the network):

```bash
bash <skill-dir>/scripts/breakdown.sh source.mp4 <name>-teardown
```

It writes:
- `specs.txt`: duration, resolution, fps, audio format.
- `cuts.txt`: every hard cut (scene change) with its time, plus shot lengths. Full-screen wipes and big colour switches also count as cuts here; check them against the sheets. Raise the threshold (third argument, e.g. 0.4) if a talking-head reel reports cuts on every hand gesture. Few or no cuts doesn't mean nothing changes: in many talking-head reels the pace lives in overlays (captions, cards, timers) that hard-cut detection can't see. Time those with `region_changes.py` (below).
- `sheets/sheet_XX.png`: contact sheets at 4 frames per second, 8 seconds per sheet, read left to right, top to bottom. The file `sheets/index.txt` says which seconds each sheet covers.
- `sheets/dense_XX.png`: 10 fps sheets of the first 3 seconds (the hook) so fast motion is visible.
- `audio.wav`, `spectrogram.png` (frequency over time), `waveform.png`.

Then **look at every sheet**, in order. This is the step that matters most. For each second, note what is on screen, what moved, how it moved (ease, speed, direction, overshoot), what text appeared and how (typed, popped, word by word, highlighted), where the camera went (zoom, punch-in, pan), and what changed between shots. If something happens too fast to read at 4 fps, extract frames at full rate for that moment:

```bash
ffmpeg -ss 12.0 -t 1.0 -i source.mp4 -vf "fps=30,scale=270:-1,tile=6x5" moment_12s.png
```

For captions, overlay cards, timers or anything else that changes inside one band of the frame, get exact times instead of guessing from 4 fps sheets:

```bash
python3 <skill-dir>/scripts/region_changes.py source.mp4 Y_TOP Y_BOTTOM --name captions --strip <name>-teardown/captions.png > <name>-teardown/captions_timing.md
```

Pick the band tight around the element (sheets are 240 px wide, so scale by source width / 240); a loose band picks up hands and body movement. The strip image shows the band after every change, so you can read the caption text and its timing together. One caption may log 2 or 3 changes while its entry animation plays; the strip shows which. Run it once per overlay (captions, card, timer).

Write the beat-by-beat timeline as you go (template in `references/teardown-template.md`).

## 2. Break down the sound

```bash
python3 <skill-dir>/scripts/audio_analysis.py <name>-teardown/audio.wav --cuts <name>-teardown/cuts.txt > <name>-teardown/audio_report.md
```

The report gives the tempo and the beat grid (where every 8th note falls), the strongest hits split by kick / clap-snare / hats / melody, a half-second energy map that shows where the bass drops out and slams back, the low/mid/high balance, loudness, and how many cuts land on the beat. On talking-head reels the voice dominates, so treat the tempo as a rough reading of the music bed and trust the cut and caption timing more. With fewer than about 5 cuts, its "cuts vs beat" percentage means little. Read it next to `spectrogram.png`: bass drop-outs show as gaps at the bottom, risers as rising bands, impacts as bright vertical lines.

Then map sound to picture: for each visual event in your timeline, is there a sound at the same moment (whoosh on a move, pop on an appear, click on a tap, boom on a scene change)? Note the ones that are silent too. In talking-head reels also note where the music ducks under the voice and where it stops for emphasis.

If `specs.txt` says the video has no audio (some reels are posted silent, or the sound was stripped in the download), skip the script and infer a sound map from the picture instead: which moves would carry a whoosh, pop, click or impact, and where a beat grid would sit. Mark it as inferred in the teardown.

## 3. Find the repeated patterns

This is the payoff. A reel usually runs on 5 to 10 reusable elements. List each one with how often it appears and its exact settings, using the pattern library table in the template. Look for:

- **Timing grid:** do changes land every beat, every half-beat, every 2 seconds? What is the average shot length?
- **Hook (first 1 to 3 s):** what is said or shown, what moves, how fast the first change comes.
- **Captions:** font, weight, size, case, colour, highlight colour, position, words per line, how they animate (pop, slide, word-by-word colour, scale bounce), and what gets emphasised.
- **Camera and framing:** punch-ins (how much, how often, on which words), cuts between angles, split-screen layouts (what sits on top, what on the bottom, the split ratio).
- **B-roll and screens:** screen recordings, UI mockups, stock clips, and how they enter (slide, scale, mask, blur).
- **Transitions:** cut, whip, zoom-through, morph, wipe, match cut. Which one is the signature?
- **Motion vocabulary:** the 3 to 6 moves everything is built from (e.g. rise with stagger, overshoot pop, ease-in-out slide) and their durations.
- **Colour and type system:** background, ink, one accent, fonts.
- **Sound system:** music genre and tempo, how sections rise and drop, which SFX are tied to which visual moves.
- **Loop or end:** does the last frame lead back into the first? What is the CTA and how does it appear?

Explain *why* each pattern works (attention reset every N seconds, sound confirming motion, contrast before a big moment). That understanding is what lets the user adapt it instead of copying it.

## 4. Write the teardown

Save `<name>-teardown/TEARDOWN.md` using `references/teardown-template.md`. Keep it specific (times, sizes, colours, durations), not adjectives. Credit the original creator at the top (their handle and the link if the user has it; otherwise the file name). Show the user the key findings in chat: the big idea, the top patterns, and the sound map.

## 5. Get the user's spin before recreating

Ask 2 or 3 short questions: what their version is about (their story, product or lesson), what stays (the grid, the transitions, the caption system) and what changes (hero object, colours, fonts, subject). Recreating someone's actual content, characters or music is not the goal and not fair to the creator; recreating the *system* with new content is.

Then ask about sound, because the beat and sound effects carry most of a reel's energy and the plan depends on what they can use:

> For the sound, which of these do you have? ElevenLabs (music and sound effects), Suno or Udio (music), a library like Epidemic Sound or Artlist, a free sound-effects source (Pixabay, Freesound, Mixkit), or none (then I'll plan it around the platform's own trending audio and a few free effects).

- If a tool is connected to Claude in this session (for example an ElevenLabs connector), offer to generate the music and effects directly. Say what each generation will cost in their credits and wait for their OK before spending any.
- If they have a tool but it isn't connected, write ready-to-paste prompts for it (tempo, mood, length, structure, where the drop lands) and the list of effects to make or download.
- If they have nothing, plan around free effects and in-app trending audio, and keep the cue sheet so they can line sounds up in their editor.

If their version needs generated footage (an AI avatar, b-roll they can't film, a scene), ask which video model they use: Higgsfield, ImagineArt or any other.

- If it is connected to Claude in this session, offer to generate the clips directly. Say what each clip will cost in their credits and wait for their OK before spending any. Start with one short test clip, then make the rest once they like it.
- If it isn't connected, write ready-to-paste prompts for each clip (shot, framing, movement, length, 9:16) and add the finished clips to the edit.
- Only put a real person in a generated clip if it is the user themselves or someone who agreed to it.

Whatever they pick for sound, the timing work is the same: music at the reference's tempo, cut so energy changes land on the visual moments, and a cue sheet for every effect.

## 6. Recreate

Pick the guide that matches the reel:
- **Motion graphics / animated text / UI animation** (no camera footage): `references/recreate-motion-graphics.md`. Builds the whole reel in one HTML canvas file rendered frame by frame, using `assets/render-kit/`.
- **Talking head** (a person on camera with captions, punch-ins, b-roll, split screens): `references/recreate-talking-head.md`. Produces a script timed to the pattern, a shot list, a caption style sheet and an edit plan the user can follow in their editor, plus caption and SFX timing files.

Mixed reels (a talking head with animated screens on top) use both: the talking-head guide for the edit, the motion-graphics guide for the animated parts.

## 7. Review and iterate

Before showing a version, check it against the teardown: same grid, same patterns, sound locked to motion, nothing off screen, text readable on a phone. Then expect a few rounds. The fixes people ask for most often, so check them first:
- **"The music is flat / makes me sleepy":** the beat matters more than anything. Use energetic music with a hook, and cut it so sections drop and come back on the big visual moments.
- **"The clicks/SFX don't land":** they are being masked by the music. Duck the music under each hit (a few dB for 100 to 150 ms) instead of only raising the SFX.
- **"The big moment doesn't hit":** build it as rise → stop → impact → restart: pull the bass out for a bar, cut the music for a beat, land the impact in the silence, hold the frame for a second so it sits, then bring the music back.
- **Text too close together, elements cut off at the frame edge, captions too small to read on a phone.**

Keep every version (`v1`, `v2`...) so the user can compare, and change only what they asked for in each round.
