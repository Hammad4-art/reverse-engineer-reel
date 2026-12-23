"""Exact change times inside one band of the frame (captions, an overlay card, a timer), at full frame rate.
Hard-cut detection misses these because the rest of the frame stays the same.

Usage: python3 region_changes.py VIDEO Y_TOP Y_BOTTOM [--name captions] [--min 6] [--strip out.png]
  Y_TOP / Y_BOTTOM: the band in pixels of the source video (read it off a contact sheet; sheets are scaled
  to 240 px wide, so multiply by source_width / 240).
  --min: how big a change counts (mean pixel difference, 0-255). Lower it if small captions are missed.
  --strip: also save a picture of the band at every change, stacked, so you can read each caption.
Prints a Markdown table: change time, how long the previous state lasted. Needs numpy and ffmpeg."""
import sys, subprocess, json, numpy as np

a = sys.argv[1:]
if len(a) < 3: sys.exit(__doc__)
V, y0, y1 = a[0], int(a[1]), int(a[2])
opt = lambda k, d: a[a.index(k) + 1] if k in a else d
name, MIN, strip = opt('--name', 'band'), float(opt('--min', 6)), opt('--strip', None)

info = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
       'stream=width,height,r_frame_rate', '-of', 'json', V], capture_output=True, text=True).stdout)['streams'][0]
W, H = info['width'], info['height']; n, d = map(int, info['r_frame_rate'].split('/')); fps = n / d
y0, y1 = max(0, y0), min(H, y1); h = y1 - y0
w2 = 270; h2 = max(2, round(h * w2 / W / 2) * 2)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', V, '-vf', f'crop={W}:{h}:0:{y0},scale={w2}:{h2}', '-f', 'rawvideo',
       '-pix_fmt', 'gray', '-'], capture_output=True, check=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, h2, w2).astype(np.float32)
diff = np.abs(np.diff(F, axis=0)).mean(axis=(1, 2))
idx = [i + 1 for i in range(len(diff)) if diff[i] > MIN and diff[i] >= diff[max(0, i - 2):i + 3].max()]
ch = []
for i in idx:
    if not ch or i - ch[-1] > 2: ch.append(i)
times = [i / fps for i in ch]
print(f"# {name}: {len(times)} changes in band y={y0}-{y1} ({len(F) / fps:.2f} s at {fps:.2f} fps)")
if len(times) > 1:
    gaps = np.diff(times); print(f"# typical hold {np.median(gaps):.2f} s (min {gaps.min():.2f}, max {gaps.max():.2f})")
print("\n| change at (s) | previous held (s) |\n|---|---|")
prev = 0.0
for t in times: print(f"| {t:.3f} | {t - prev:.2f} |"); prev = t
if strip and ch:
    pick = [min(len(F) - 1, i + 2) for i in ch[:80]]  # 2 frames after the change, once it has settled
    sel = '+'.join(f'eq(n\\,{p})' for p in pick)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', V, '-vf', f"select='{sel}',crop={W}:{h}:0:{y0},scale=360:-2,"
                    f"tile=4x{-(-len(pick)//4)}:padding=3:color=red", '-frames:v', '1', strip], check=True)
    print(f"\nStrip of the band after each change: {strip} (left to right, then down; same order as the table)")
