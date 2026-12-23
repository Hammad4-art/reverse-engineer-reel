# Recreate a motion-graphics reel in code

Build the whole reel as one HTML file that draws any moment on a canvas, render it frame by frame with headless Chrome, then add music and SFX with ffmpeg. No After Effects, no timeline editor, and every timing is exact, which is what makes motion and sound lock together.

## 1. The render kit
Copy `assets/render-kit/` into the project. It has:
- `index.html`: a 1080x1920 canvas, `window.render(t)` draws the frame at time `t` (seconds), easing helpers, a per-character text helper, and sub-frame motion blur.
- `render.js`: opens `index.html` in Chrome and saves every frame as a JPEG.
- `shots.js`: renders a few chosen moments for quick checks.

Setup: `npm i puppeteer-core` in the kit folder (or set `NODE_PATH` to a `node_modules` that already has it) and point `CHROME` (env var) at an installed Chrome or Chromium if the default path is wrong.

Fonts: the kit loads Poppins from Google Fonts, which needs internet. Offline, the page warns in the render log (`FONT NOT LOADED`) and falls back to a system font. To work offline, put the font file in the kit folder and load it with `@font-face`, or pick an installed font.

## 2. Rules that make it look professional
- **`render(t)` is a pure function of time.** No state carried between frames; every element computes its position from `t`. This lets you render any frame, in any order, and fix one scene without touching the rest.
- **Put everything on the beat grid.** Use the BPM and grid start from the audio report. At 120 BPM an 8th note is 0.25 s: start and end moves on multiples of it.
- **One hero object.** Most great motion reels follow one thing (a dot, a cursor, a line) through every scene; transitions are that object morphing, zooming through, or wiping. Write the hero's path first (a list of moves with start, end, position, easing), then hang scenes off it.
- **Motion blur:** average 5 to 7 sub-frames over half a frame (the kit does this). It is the difference between "web animation" and "video".
- **But keep discrete events sharp.** Blur samples times a few milliseconds apart, so anything that switches instantly (a typed letter appearing, a caret blink, a hard cut between scenes, a word swap) shows as a double image. Decide those from `TF`, the frame-centre time the kit passes to `scene()`, and use `t` only for continuous motion (positions, scales, fades).
- **Ease everything.** Ease-out expo for arrivals, ease-in for exits, a small overshoot (back easing) for pops.
- **Stagger text** per character or per word (10 to 20 ms), rising from the baseline.
- **Exit before the next thing enters.** Overlapping text is the most common bug; give exits 0.08 to 0.1 s.
- **Keep everything inside the frame,** labels and tags included, with safe margins for the platform UI (about 120 px at the bottom, 220 px on the right on Instagram).
- **Check with contact sheets** of your own render (`breakdown.sh` works on your output too) before every full render.

## 3. Render and encode
```bash
node render.js 0 30 1 out             # frames 0..30 s into out/
ffmpeg -framerate 30 -i out/o_%04d.jpg -i mix.wav -c:v libx264 -crf 16 -pix_fmt yuv420p \
  -c:a aac -b:a 256k -shortest -movflags +faststart final.mp4
```
If a render crashes on one frame, fix the bug and resume from that second; frames already rendered stay valid because `render(t)` is pure.

## 4. Music
Use the sound tools the user named in step 5 of the skill (ElevenLabs, Suno, a library, free effects, or none). With a connected tool, quote the credit cost and wait for their OK before generating.
- The beat is the most important part. Energetic and fun beats calm every time for this style: a hook from second one, punchy kick and claps, plucks, risers, a drop.
- Generate or license a track at the reel's tempo (e.g. ask a music generator for "120 BPM, energetic, playful, punchy kick, bouncy plucks, stop-time breaks, big drop"). Then cut it to the picture: line up its kicks with your grid and place its sections so the energy changes on the visual moments.
- Never use the original creator's music.

## 5. Sound design
Make a cue sheet, one line per sound: `time name gain_dB align_s`. `align_s` is where the sound's own peak sits inside its file, so the peak lands exactly on the visual moment (measure it once per file, after choosing the sound files; leave 0 until then).
- Whoosh on moves and slide-ins, pop on appears, click on taps, tick on counters, boom on scene changes, riser into big moments.
- **Duck the music under punchy SFX** (3 to 7 dB for about 120 ms) so clicks and pops cut through. Raising the SFX alone doesn't work: the limiter pushes them back down.
- **Build big moments as rise → stop → impact → restart:** pull the bass out of the music for the bar before (high-pass at about 350 Hz), cut the music for a beat, land the impact in the silence, hold the frame for about a second so it sits (a slow push-in and a glow keep it alive), then bring the music back on a downbeat.
- Set loudness last, in a separate pass: measure, then gain to about -14 LUFS with a limiter at about -1 dBTP. A live loudness filter inside the mix squashes your hits.
- If you use ffmpeg's `sidechaincompress` for ducking, check the music stem runs the full length: it stops when the trigger stream ends. Padding the trigger with silence, or ducking in Python, avoids it.
