#!/usr/bin/env python3
"""make_dance_audio.py - builds the audio and step charts for the Dance Ling demo.

  python tools/make_dance_audio.py            (from the LingDev folder; needs numpy + librosa)

1. Converts every WAV in assets/music/dance-ling/ (the author's remixes) to mono 22.05 kHz
   assets/music/dance/<id>.wav.
2. Analyses each track with librosa: the beat grid (beat tracking, then a straight-line fit so the
   grid never drifts), the key (chroma), per-beat loudness and onset strength in three bands.
3. Writes assets/charts/<id>.chart: title, bpm, offset, key, length, a per-beat energy curve for
   the visuals, and five step charts (beginner / easy / normal / hard / challenge) quantised to that grid. Notes go where
   the music hits hardest (adaptive to the local loudness, so breakdowns thin out), lanes follow the
   band that hit (bass left / right, mids down, highs up) with no long jacks, jumps land on the
   strongest downbeats and long gaps over sustained sound become freeze (hold) arrows.
4. Synthesises the Rez-style sound effects into assets/sfx/dance/: a pitched hit note (the game
   plays it on a pentatonic scale in the song's key, so hitting arrows adds a melody), hold lock /
   release, miss glitch, combo riser, menu move / select / back, ready riser, go impact, clear and
   fail stingers and the full-combo shimmer.

Chart format (one item per line):
  title=...  artist=...  bpm=...  offset=<first beat, s>  key=<0..11, C=0>  length=<s>
  energy=<per beat 0..1, comma separated>
  kick= / snare= / hat=<time:strength,...>  transients per band, for the visuals
  [beginner] / [easy] / [normal] / [hard] / [challenge]   then   <time s> <lanes, e.g. 0 or 03> <hold length s or 0> <4|8|16|32>
"""
import os, sys, re, subprocess
import numpy as np
import scipy.signal

# librosa 0.9 still calls scipy.signal.hann, which newer scipy only has as scipy.signal.windows.hann
if not hasattr(scipy.signal, "hann"):
    scipy.signal.hann = scipy.signal.windows.hann

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_breaker_audio as mb

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "assets", "music", "dance-ling")
MUS = os.path.join(ROOT, "assets", "music", "dance")
CH = os.path.join(ROOT, "assets", "charts")
SFX = os.path.join(ROOT, "assets", "sfx", "dance")
SR = mb.SR
HOP = 128  # 5.8 ms analysis frames: transients land within a few ms


def song_id(fn):
    base = os.path.splitext(fn)[0].replace("_Master", "")
    return re.sub(r"[^a-z0-9]+", "-", base.lower()).strip("-")


def song_title(fn):
    base = os.path.splitext(fn)[0].replace("_Master", "").replace("_-_", " - ").replace("_", " ")
    base = re.sub(r"\((.*?)\)", lambda m: " (" + re.sub(r"(?<=[a-z])(?=[A-Z])", " ", m.group(1)) + ")", base)
    base = re.sub(r"\s+", " ", base).strip()
    return base.replace("Of The", "of the").replace(" of The ", " of the ")


# ── analysis ─────────────────────────────────────────────────────────────────
def analyse(path):
    import librosa
    y, sr = librosa.load(path, sr=SR, mono=True)
    length = len(y) / sr
    env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=HOP, aggregate=np.median)
    tempo, beats = librosa.beat.beat_track(onset_envelope=env, sr=sr, hop_length=HOP, start_bpm=125, tightness=300)
    bt = librosa.frames_to_time(beats, sr=sr, hop_length=HOP)
    period = float(np.median(np.diff(bt)))
    # keep the tempo in a danceable range
    while 60.0 / period < 88:
        period /= 2
    while 60.0 / period > 185:
        period *= 2
    # straight-line fit of beat index vs time: a grid that never drifts
    idx = np.round((bt - bt[0]) / period)
    slope, icpt = np.polyfit(idx, bt, 1)
    period = float(slope)
    offset = float(icpt % period)
    # bands from a mel spectrogram: lows (kick / bass), mids, highs (hats / leads)
    S = librosa.feature.melspectrogram(y=y, sr=sr, hop_length=HOP, n_mels=64, fmax=11000)
    D = librosa.power_to_db(S, ref=np.max)
    bands = []
    for lo, hi in ((0, 9), (9, 32), (32, 64)):
        b = librosa.onset.onset_strength(S=D[lo:hi], sr=sr, hop_length=HOP)
        bands.append(b / (np.percentile(b, 97) + 1e-9))
    env = env / (np.percentile(env, 97) + 1e-9)
    rms = librosa.feature.rms(y=y, hop_length=HOP)[0]
    rms = rms / (np.percentile(rms, 98) + 1e-9)
    # transients: peaks of the onset curve (full band, then per band for the visuals); each with
    # its strength, so the chart and the effects hit exactly where the audio attacks
    def detect(curve, delta, wait):
        fr = librosa.onset.onset_detect(onset_envelope=curve, sr=sr, hop_length=HOP, delta=delta, wait=wait, units="frames")
        return [(float(librosa.frames_to_time(f, sr=sr, hop_length=HOP)), float(curve[f])) for f in fr]
    onsets = detect(env, 0.06, 6)
    band_onsets = [detect(b, 0.08, 10) for b in bands]
    chroma = librosa.feature.chroma_cqt(y=y, sr=sr, hop_length=HOP * 4).mean(axis=1)
    # Krumhansl major profile, best rotation = the tonic
    prof = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
    key = int(np.argmax([np.corrcoef(np.roll(prof, k), chroma)[0, 1] for k in range(12)]))
    return dict(length=length, period=period, offset=offset, env=env, bands=bands, rms=rms, key=key, onsets=onsets, band_onsets=band_onsets)


def frame_of(t):
    return int(t * SR / HOP)


def window_max(arr, t, w=0.03):
    a, b = max(0, frame_of(t - w)), min(len(arr), frame_of(t + w) + 1)
    return float(arr[a:b].max()) if b > a else 0.0


def window_mean(arr, t0, t1):
    a, b = max(0, frame_of(t0)), min(len(arr), frame_of(t1) + 1)
    return float(arr[a:b].mean()) if b > a else 0.0


# ── charting ─────────────────────────────────────────────────────────────────
DIFFS = {
    # allowed quantisation (4 = quarters, 8 = eighths, 16 = sixteenths), notes per beat, min gap
    # in sixteenths, jump share, hold min gap in beats, salience floor
    "beginner": dict(quant=4, density=0.3, gap=8, jumps=0.0, hold_gap=4.0, floor=0.5),
    "easy": dict(quant=4, density=0.62, gap=4, jumps=0.0, hold_gap=3.0, floor=0.42),
    "normal": dict(quant=8, density=1.15, gap=2, jumps=0.03, hold_gap=2.0, floor=0.34),
    "hard": dict(quant=16, density=1.45, gap=1, jumps=0.08, hold_gap=1.5, floor=0.3),
    "challenge": dict(quant=16, density=2.8, gap=1, jumps=0.13, hold_gap=1.25, floor=0.14),
}


def make_chart(a, diff, seed):
    p = DIFFS[diff]
    rng = np.random.default_rng(seed)
    period, off, length = a["period"], a["offset"], a["length"]
    step = period / 4.0
    n16 = int((length - off - 1.5) / step)
    first = int(np.ceil((2.0 - off) / step))  # nothing in the first two seconds
    cands = []
    # every detected transient is a candidate, timed exactly where the audio attacks; the nearest
    # sixteenth of the beat grid only decides its quantisation class (difficulty + arrow colour)
    for t, s in a["onsets"]:
        if t < 2.0 or t > length - 1.5:
            continue
        k = int(round((t - off) / step))
        dk = abs((t - off) / step - k) * step
        q = 4 if k % 4 == 0 else (8 if k % 2 == 0 else 16)
        if dk > 0.035:
            q = 32  # off the grid (swing, fills): hard only
        if not (q <= p["quant"] or (q == 32 and diff in ("hard", "challenge"))):
            continue
        local = window_mean(a["rms"], t - 4 * period, t + 4 * period)
        loud = window_mean(a["rms"], t - 0.05, t + 0.15)
        if loud < 0.12:
            continue
        sal = min(1.5, s) * (0.55 + 0.45 * min(1.0, loud / (local + 1e-6)))
        weight = {4: 1.0, 8: 0.78, 16: 0.6, 32: 0.45}[q] * (1.12 if k % 16 == 0 else 1.0)
        if sal < p["floor"]:
            continue
        cands.append((sal * weight, k, t, q, sal))
    beats_active = sum(1 for k in range(max(first, 0), n16, 4) if window_mean(a["rms"], off + k * step, off + (k + 4) * step) > 0.12)
    target = int(beats_active * p["density"])
    cands.sort(reverse=True)
    chosen, taken, times = [], set(), []
    for pr, k, t, q, sal in cands:
        if len(chosen) >= target:
            break
        if any(abs(t - u) < p["gap"] * step * 0.92 for u in times):
            continue
        # no more than 4 sixteenths in a row
        if q == 16 and all((k - d) in taken for d in (1, 2, 3, 4)):
            continue
        taken.add(k)
        times.append(t)
        chosen.append((k, t, sal))
    chosen.sort(key=lambda c: c[1])
    # lanes: bass -> left / right, mids -> down, highs -> up; avoid jacks and long same-foot runs
    notes, last, run, prev_two = [], -1, 0, []
    sal_sorted = sorted(c[2] for c in chosen) or [1.0]
    jump_cut = sal_sorted[int(len(sal_sorted) * (1.0 - p["jumps"]))] if p["jumps"] > 0 else 9.9
    for i, (k, t, sal) in enumerate(chosen):
        lo, mid, hi = (window_max(b, t) for b in a["bands"])
        dom = int(np.argmax([lo, mid * 0.9, hi * 0.85]))
        options = {0: [0, 3], 1: [1, 2, 1], 2: [2, 1, 2]}[dom]
        lane = options[int(rng.integers(len(options)))]
        if dom == 0 and last in (0, 3):
            lane = 3 - last if rng.random() < 0.8 else last
        if lane == last:
            run += 1
            if run >= (2 if diff != "easy" else 3):
                lane = int(rng.choice([l for l in range(4) if l != last]))
                run = 0
        else:
            run = 0
        lanes = str(lane)
        if sal >= jump_cut and k % 4 == 0 and i > 0:
            pair = [(0, 3), (1, 2), (0, 2), (1, 3), (0, 1), (2, 3)][int(rng.integers(6))]
            lanes = "%d%d" % pair
        notes.append([t, lanes, 0.0, k])
        last = lane
    # holds: a long gap over sustained sound
    for i, n in enumerate(notes):
        nxt = notes[i + 1][0] if i + 1 < len(notes) else n[0] + 8 * period
        gap = (nxt - n[0]) / period
        if gap >= p["hold_gap"] and len(n[1]) == 1 and rng.random() < 0.55:
            sus = window_mean(a["rms"], n[0] + 0.1, n[0] + period)
            if sus > 0.35:
                beats = min(4.0, np.floor((gap - 0.75) * 2) / 2)
                if beats >= 1.0:
                    n[2] = beats * period
    return notes


def feet(notes, length):
    nps = len(notes) / max(1.0, length)
    return int(np.clip(round(1 + nps * 2.6), 1, 15))


def write_chart(sid, title, a):
    os.makedirs(CH, exist_ok=True)
    period, off = a["period"], a["offset"]
    nb = int((a["length"] - off) / period)
    energy = [window_mean(a["rms"], off + i * period, off + (i + 1) * period) for i in range(nb)]
    lines = [
        "title=" + title,
        "artist=Ling Lin",
        "file=assets/music/" + sid + ".wav",
        "bpm=%.4f" % (60.0 / period),
        "offset=%.4f" % off,
        "key=%d" % a["key"],
        "length=%.3f" % a["length"],
        "energy=" + ",".join("%.2f" % min(1.0, e) for e in energy),
    ]
    # per-band transients for the visuals: kick (lows), snare / clap (mids), hats (highs)
    for bi, name in enumerate(("kick", "snare", "hat")):
        lines.append("%s=%s" % (name, ",".join("%.3f:%.2f" % (t, min(1.5, s)) for t, s in a["band_onsets"][bi])))
    seed = sum(map(ord, sid)) * 7919
    summary = []
    for diff in ("beginner", "easy", "normal", "hard", "challenge"):
        notes = make_chart(a, diff, seed + len(diff))
        lines.append("[%s] feet=%d notes=%d" % (diff, feet(notes, a["length"]), len(notes)))
        for t, lanes, hold, k in notes:
            dk = abs((t - off) / (period / 4) - k) * (period / 4)
            q = 32 if dk > 0.035 else (4 if k % 4 == 0 else (8 if k % 2 == 0 else 16))
            lines.append("%.4f %s %.4f %d" % (t, lanes, hold, q))
        summary.append("%s %d (%d ft)" % (diff, len(notes), feet(notes, a["length"])))
    with open(os.path.join(CH, sid + ".chart"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("chart", sid, "bpm %.1f" % (60.0 / period), "key", a["key"], ", ".join(summary))


def make_music():
    import librosa  # noqa: F401  (fail early with a clear message)
    os.makedirs(MUS, exist_ok=True)
    songs = sorted(f for f in os.listdir(SRC) if f.lower().endswith((".wav", ".ogg", ".flac", ".mp3")))
    with open(os.path.join(MUS, "CREDITS.txt"), "w", encoding="utf-8") as cr:
        cr.write("Dance Ling music: remixes by Ling Lin (taellinglin), from the author's own masters.\n\n")
        for fn in songs:
            sid, title = song_id(fn), song_title(fn)
            dst = os.path.join(MUS, sid + ".wav")
            if not os.path.exists(dst):
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(SRC, fn), "-ac", "1", "-ar", str(SR), "-sample_fmt", "s16", dst], check=True)
            write_chart(sid, title, analyse(dst))
            cr.write("%-34s %s\n" % (sid, title))


# ── sound effects ────────────────────────────────────────────────────────────
def save(name, x, peak=0.85):
    mb.SFX = SFX
    mb.save(name, x, peak)


def fm(f, d, ratio=2.0, index=2.5, decay=9.0):
    t = mb.t_(d)
    mod = np.sin(2 * np.pi * f * ratio * t) * index * np.exp(-decay * 0.6 * t)
    return np.sin(2 * np.pi * f * t + mod) * mb.env(d, 0.002, decay)


def make_sfx():
    os.makedirs(SFX, exist_ok=True)
    t_, env, mix, at, reverb, noise = mb.t_, mb.env, mb.mix, mb.at, mb.reverb, mb.noise
    # the Rez note: a glassy FM pluck at C5 with a soft square under it (pitched by the game)
    d = 0.42
    save("hit", reverb(mix(fm(523.25, d, 2.0, 2.2, 9.0), 0.25 * mb.chip(523.25, d, 0.25) * env(d, 0.002, 14)), 0.3, 0.8))
    # lock-on tick for a freeze arrow, and its release
    d = 0.16
    save("lock", reverb(mix(fm(1046.5, d, 3.0, 1.5, 22.0), 0.4 * mb.bandpass(noise(d), 4000, 3) * env(d, 0.001, 40)), 0.2))
    d = 0.5
    save("release", reverb(mix(fm(783.99, d, 2.0, 1.8, 7.0), at(0.6 * fm(1567.98, 0.3, 2.0, 1.2, 9.0), 0.06, d)), 0.35))
    # miss: a bit-crushed downward glitch
    d = 0.32
    x = mb.sweep(420, 90, d, 0.6) * env(d, 0.001, 8)
    x = np.round(x * 6) / 6 + 0.3 * mb.lowpass(noise(d), 1500) * env(d, 0.001, 18)
    save("miss", reverb(x, 0.15), 0.7)
    # combo milestone: a rising filtered-saw sweep with sparkle
    d = 0.9
    saw = 2 * ((np.cumsum(220 * (4.0 ** (t_(d) / d))) / SR) % 1.0) - 1
    out = saw * np.linspace(0.2, 1, len(saw)) * env(d, 0.01, 2.0)
    for k, semi in enumerate([0, 7, 12, 19, 24]):
        out = mix(out, at(0.35 * mb.bell(1046.5 * 2 ** (semi / 12), 0.4, 0.6), 0.35 + k * 0.08, d))
    save("combo", reverb(mb.lowpass(out, 6000), 0.3))
    # menu
    save("move", reverb(0.6 * fm(1318.5, 0.09, 2.0, 1.0, 30.0), 0.15))
    d = 0.5
    save("select", reverb(mix(fm(659.25, d, 2.0, 2.0, 8.0), at(fm(987.77, 0.4, 2.0, 2.0, 8.0), 0.07, d), at(fm(1318.5, 0.35, 2.0, 2.0, 9.0), 0.14, d)), 0.3))
    d = 0.3
    save("back", reverb(mix(fm(880.0, d, 2.0, 1.5, 12.0), at(fm(587.33, 0.2, 2.0, 1.5, 12.0), 0.08, d)), 0.2))
    # ready: a two-second noise + tone riser; go: the impact
    d = 2.0
    r = mb.sweep(110, 880, d, 2.0) * np.linspace(0, 1, int(SR * d)) ** 2 * 0.6
    r = mix(r, mb.bandpass(noise(d), 3000, 1.5) * np.linspace(0, 1, int(SR * d)) ** 3 * 0.5)
    save("ready", r)
    d = 1.4
    kick = np.sin(2 * np.pi * np.cumsum(np.linspace(150, 40, int(SR * 0.35))) / SR) * env(0.35, 0.001, 9)
    save("go", reverb(mix(at(kick, 0, d), 0.6 * mb.lowpass(noise(d), 4000) * env(d, 0.001, 5), at(0.5 * mb.bell(523.25, 1.0, 1.2), 0.0, d)), 0.4, 1.4))
    # clear / fail stingers, full-combo shimmer
    d = 2.4
    out = np.zeros(int(SR * d))
    for k, semi in enumerate([0, 4, 7, 12, 16, 19, 24]):
        out = mix(out, at(0.5 * fm(523.25 * 2 ** (semi / 12), 0.9, 2.0, 2.0, 4.0), k * 0.09, d))
    save("clear", reverb(out, 0.4, 1.3))
    d = 1.8
    out = np.zeros(int(SR * d))
    for k, semi in enumerate([0, -3, -7, -12]):
        out = mix(out, at(0.6 * mb.chip(392.0 * 2 ** (semi / 12), 0.35, 0.5), k * 0.22, d))
    save("fail", reverb(out, 0.35, 1.2))
    d = 2.6
    out = np.zeros(int(SR * d))
    for k in range(18):
        semi = [0, 4, 7, 11, 12, 16, 19, 23, 24][k % 9] + 12 * (k // 9)
        out = mix(out, at(0.3 * mb.bell(1046.5 * 2 ** (semi / 12), 0.8, 0.7), k * 0.06, d))
    save("full", reverb(out, 0.45, 1.4))


if __name__ == "__main__":
    what = sys.argv[1:] or ["sfx", "music"]
    if "sfx" in what:
        make_sfx()
    if "music" in what:
        make_music()
