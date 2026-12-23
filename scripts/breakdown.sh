#!/usr/bin/env bash
# Frame-by-frame breakdown of a short video.
# Usage: bash breakdown.sh VIDEO OUTDIR [scene_threshold=0.30]
# Needs ffmpeg + ffprobe. Writes specs, cut list, contact sheets, audio, spectrogram, waveform.
set -euo pipefail
V="$1"; O="$2"; THR="${3:-0.30}"
mkdir -p "$O/sheets"

# 1. Specs
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$V")
{
  echo "file: $(basename "$V")"
  echo "duration_s: $DUR"
  ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_frames -of default=nw=1 "$V"
  A=$(ffprobe -v error -select_streams a:0 -show_entries stream=codec_name,sample_rate,channels -of default=nw=1 "$V")
  [ -n "$A" ] && echo "$A" || echo "audio: NONE (silent video, no sound files will be made)"
  AD=$(ffprobe -v error -select_streams a:0 -show_entries stream=duration -of csv=p=0 "$V")
  [ -n "$AD" ] && python3 -c "import sys;v,a=float(sys.argv[1]),float(sys.argv[2]);print(f'audio_duration_s: {a:.2f}'+(f'  (WARNING: {v-a:.2f}s shorter than the video; audio times may need offsetting)' if v-a>0.3 else ''))" "$DUR" "$AD"
} > "$O/specs.txt"

# 2. Hard cuts (scene changes) and shot lengths
ffmpeg -hide_banner -i "$V" -vf "select='gt(scene,$THR)',showinfo" -an -f null - 2>&1 \
  | grep -o 'pts_time:[0-9.]*' | cut -d: -f2 > "$O/.cuts_raw" || true
python3 - "$O/.cuts_raw" "$DUR" > "$O/cuts.txt" <<'PY'
import sys
c=[float(x) for x in open(sys.argv[1]).read().split()]; d=float(sys.argv[2])
b=[0.0]+c+[d]; L=[b[i+1]-b[i] for i in range(len(b)-1)]
print(f"# {len(c)} hard cuts in {d:.2f}s | shots: {len(L)} | average shot {sum(L)/len(L):.2f}s | cuts per 10s: {10*len(c)/d:.1f}")
print("# time_s  shot_length_before_s")
for i,t in enumerate(c): print(f"{t:.3f}  {L[i]:.3f}")
if not c: print("# no hard cuts: one continuous shot (motion graphics or a single take). Changes happen by motion, look at the sheets.")
PY
rm -f "$O/.cuts_raw"

# 3. Contact sheets: 4 fps, 8 x 4 tiles = 8 s per sheet; plus a 10 fps sheet of the hook (first 3 s)
ffmpeg -v error -y -i "$V" -vf "fps=4,scale=240:-2,tile=8x4:padding=4:color=0x888888" "$O/sheets/sheet_%02d.png"
ffmpeg -v error -y -t 3 -i "$V" -vf "fps=10,scale=240:-2,tile=10x3:padding=4:color=0x888888" "$O/sheets/dense_01.png"
python3 - "$DUR" > "$O/sheets/index.txt" <<'PY'
import sys,math
d=float(sys.argv[1])
print("Each sheet: 32 frames at 4 fps = 8 s, read left to right, top to bottom (row = 2 s).")
for i in range(math.ceil(d/8)): print(f"sheet_{i+1:02d}.png: {i*8:.0f}s to {min(d,(i+1)*8):.1f}s")
print("dense_01.png: the hook, 0 to 3 s at 10 fps (row = 1 s)")
PY

# 4. Audio, spectrogram, waveform
if ffprobe -v error -select_streams a:0 -show_entries stream=codec_name -of csv=p=0 "$V" | grep -q .; then
  ffmpeg -v error -y -i "$V" -vn -ac 1 -ar 22050 "$O/audio.wav"
  ffmpeg -v error -y -i "$O/audio.wav" -lavfi "showspectrumpic=s=1600x400:legend=1:scale=log:fscale=log" "$O/spectrogram.png"
  ffmpeg -v error -y -i "$O/audio.wav" -lavfi "showwavespic=s=1600x240:colors=0xFE5900" -frames:v 1 "$O/waveform.png"
fi
echo "done: $O"
cat "$O/specs.txt"; head -1 "$O/cuts.txt"; cat "$O/sheets/index.txt"
