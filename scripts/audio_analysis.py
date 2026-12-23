"""Sound breakdown of a reel: tempo, beat grid, hits by instrument band, energy map, balance, cuts vs beat.
Usage: python3 audio_analysis.py audio.wav [--cuts cuts.txt]   (prints a Markdown report)
Needs numpy and ffmpeg (ffmpeg decodes any input to 22.05 kHz mono)."""
import sys, subprocess, numpy as np

def load(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '22050', '-f', 's16le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768, 22050

def main():
    a, sr = load(sys.argv[1])
    cuts = []
    if '--cuts' in sys.argv:
        for l in open(sys.argv[sys.argv.index('--cuts') + 1]):
            if l.strip() and not l.startswith('#'): cuts.append(float(l.split()[0]))
    dur = len(a) / sr; hop = 110; win = 1024
    n = (len(a) - win) // hop
    fr = np.lib.stride_tricks.sliding_window_view(a, win)[::hop][:n] * np.hanning(win)
    S = np.abs(np.fft.rfft(fr, axis=1)); f = np.fft.rfftfreq(win, 1 / sr); t = np.arange(n) * hop / sr + win / 2 / sr

    def flux(lo, hi):
        e = np.log1p(S[:, (f >= lo) & (f < hi)].sum(1) * 20)
        return np.concatenate([[0], np.maximum(0, np.diff(e))])
    full = flux(30, 11000)

    # tempo from autocorrelation of onset strength, then the 8th-note grid phase
    fl = full - full.mean(); ac = np.correlate(fl, fl, 'full')[len(fl) - 1:]
    lag = np.arange(len(ac)) * hop / sr; m = (lag > 0.33) & (lag < 1.0)
    beat = lag[m][np.argmax(ac[m])]
    best = None
    for per in np.linspace(beat * 0.985, beat * 1.015, 41):
        for ph in np.linspace(0, per / 2, 40, endpoint=False):
            idx = (np.arange(ph, dur, per / 2) * sr / hop).astype(int); idx = idx[idx < n]
            sc = full[idx].sum()
            if best is None or sc > best[0]: best = (sc, per, ph)
    _, beat, ph = best; bpm = 60 / beat; eighth = beat / 2

    def onsets(x, k=2.5, gap=0.09):
        thr = np.median(x) + k * x.std(); g = int(gap * sr / hop); out = []
        for i in range(g, len(x) - g):
            if x[i] > thr and x[i] == x[i - g:i + g + 1].max(): out.append(t[i])
        return out
    bands = {'kick/sub (30-120 Hz)': flux(30, 120), 'clap/snare (1.5-5 kHz)': flux(1500, 5000),
             'hats/air (7-11 kHz)': flux(7000, 11000), 'melody/plucks (300-1200 Hz)': flux(300, 1200)}
    def on_grid(ts):
        if not ts: return 0
        d = [abs(((x - ph + eighth / 2) % eighth) - eighth / 2) for x in ts]; return 100 * np.mean([v < 0.035 for v in d])

    P = print
    P(f"# Sound breakdown: {sys.argv[1]}\n")
    P(f"- Duration: {dur:.2f} s")
    P(f"- **Tempo: {bpm:.1f} BPM** (beat every {beat:.3f} s, 8th note every {eighth:.3f} s)")
    P(f"- Beat grid starts at {ph:.3f} s: 8th notes fall at {ph:.3f} + k x {eighth:.3f} s. Time visual changes to this grid.")
    rms = np.sqrt((fr ** 2).mean(1)) + 1e-9
    tot = (S ** 2).sum()
    bal = [('sub <80 Hz', 20, 80), ('bass 80-250', 80, 250), ('low-mid 250-1k', 250, 1000), ('mid 1-4k', 1000, 4000), ('high 4k+', 4000, 11025)]
    P("- Energy balance: " + ", ".join(f"{nm} {100 * (S[:, (f >= lo) & (f < hi)] ** 2).sum() / tot:.0f}%" for nm, lo, hi in bal))
    db = 20 * np.log10(rms)
    P(f"- Dynamics (loud vs quiet moments, p95 - p10): {np.percentile(db, 95) - np.percentile(db, 10):.1f} dB. Above ~15 dB means the track drops out and slams back.")
    try:
        r = subprocess.run(['ffmpeg', '-i', sys.argv[1], '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
        P("- Loudness: " + [l.strip() for l in r.splitlines() if l.strip().startswith('I:')][-1] + " (platforms normalise to about -14 LUFS)")
    except Exception: pass

    P("\n## Hits by band (first 60 listed), and how many sit on the 8th-note grid\n")
    for nm, x in bands.items():
        o = onsets(x)
        P(f"**{nm}**: {len(o)} hits, {on_grid(o):.0f}% on grid")
        P("  " + " ".join(f"{v:.2f}" for v in o[:60]) + "\n")

    P("## Energy map (every 0.5 s): overall level / bass level\n")
    P("A bass value near 0 means the low end is pulled out (tension, a break, or the bar before a drop). A jump back up is a drop or an impact.\n")
    step = int(0.5 * sr / hop); low = S[:, f < 120].sum(1)
    lowdb = 10 * np.log10(low + 1e-9); ref = np.percentile(lowdb, 95)
    rows = []
    for k in range(n // step):
        sl = slice(k * step, (k + 1) * step)
        lv = 20 * np.log10(rms[sl].mean()); bs = max(0, lowdb[sl].mean() - ref + 30)
        rows.append(f"{k * 0.5:5.1f}s {lv:6.1f} dB  bass {'#' * int(bs / 2):15s}")
    P("```\n" + "\n".join(rows) + "\n```")
    big = np.argsort(-(full * (low / low.max() + 0.2)))[:200]; picks = []
    for i in big:
        if all(abs(t[i] - p) > 0.4 for p in picks): picks.append(t[i])
        if len(picks) == 8: break
    P("\nBiggest impacts (likely drops, booms, scene changes): " + ", ".join(f"{p:.2f} s" for p in sorted(picks)))

    if cuts:
        P(f"\n## Cuts vs beat\n\n{len(cuts)} hard cuts; {on_grid(cuts):.0f}% land within 35 ms of an 8th note.")
        P("Cut times: " + " ".join(f"{c:.2f}" for c in cuts))

main()
