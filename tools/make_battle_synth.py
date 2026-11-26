#!/usr/bin/env python3
"""make_battle_synth.py - synthesises Soul Symphony Battle Edition's ambient loops for its Ling port.

  python tools/make_battle_synth.py

Writes seamless mono 22.05 kHz loops into assets/sfx/battle/ (demo_battle.ling copies them into the
project's assets/sfx/):
  pu_arp.wav       soft shimmering arpeggios (power-ups)
  bh_shepard.wav   a low, endlessly falling Shepard tone through a comb and a low-pass (black holes
                   that pull)
  bh_shepard_up.wav  the same, endlessly rising (black holes that blow)
  sig_angler.wav   the creatures' signals: sonar pings,
  sig_jelly.wav    glassy chord swells,
  sig_eel.wav      a slithering FM wobble,
  sig_isopod.wav   chittering clicks,
  sig_squid.wav    an eerie, beating low moan
  tech_spread.wav  the technique drops' voices: a bright fanning arpeggio (SPREAD),
  tech_layer.wav   octaves stacked and staggered (LAYERS),
  tech_phase.wav   an arpeggio phasing against its detuned twin (PHASE),
  tech_beam.wav    a pulsing filtered hum (BEAM),
  rk_arsenal.wav   a metallic FM-bell arpeggio (the rocket mods)
  bomb_mod.wav     a low dorian arpeggio over a sub hum (the bomb mods)
Every loop is rendered so its end runs straight into its start (filters and echoes are run round the
loop twice and the second pass kept).
"""
import os
import wave
import numpy as np

SR = 22050
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "sfx", "battle")
rng = np.random.default_rng(7)


def save(name, x, peak=0.8):
    x = x / max(1e-9, np.max(np.abs(x))) * peak
    with wave.open(os.path.join(OUT, name), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def loop_filter(x, f):
    """run a stateful filter f over the loop twice, keep the second pass (seamless)."""
    y = f(np.concatenate([x, x]))
    return y[len(x):]


def onepole_lp(x, hz):
    a = np.exp(-2 * np.pi * hz / SR)
    y = np.zeros_like(x)
    s = 0.0
    for i in range(len(x)):
        s = (1 - a) * x[i] + a * s
        y[i] = s
    return y


def comb(x, delay_s, g):
    d = int(delay_s * SR)
    y = np.copy(x)
    for i in range(d, len(x)):
        y[i] += g * y[i - d]
    return y


def circ_delay(x, delay_s, g, taps=4):
    """echoes that wrap round the loop."""
    y = np.copy(x)
    for k in range(1, taps + 1):
        y += (g ** k) * np.roll(x, int(delay_s * k * SR))
    return y


def t_of(sec):
    return np.arange(int(sec * SR)) / SR


def pu_arp():
    sec = 4.0
    t = t_of(sec)
    x = np.zeros_like(t)
    # A major pentatonic, high and soft, 8 notes a second up and down
    notes = [880.0, 987.8, 1108.7, 1318.5, 1480.0, 1760.0, 1975.5, 2217.5]
    seq = notes + notes[-2:0:-1]
    step = 0.125
    for k in range(int(sec / step)):
        f = seq[k % len(seq)]
        t0 = k * step
        n = t - t0
        n = np.where(n < 0, n + sec, n)  # wrap the tails round the loop
        env = np.where(n < 0.006, n / 0.006, np.exp(-(n - 0.006) / 0.32))
        for det in (0.0, 2.1, -1.7):
            x += env * (np.sin(2 * np.pi * (f + det) * n) + 0.25 * np.sin(2 * np.pi * 2 * (f + det) * n)) / 3
    # shimmer: slow tremolo and wrapped echoes
    x *= 0.8 + 0.2 * np.sin(2 * np.pi * 3.0 * t / sec * 4)
    x = circ_delay(x, 0.375, 0.45, 5)
    return x


def bh_shepard(rising=False):
    sec = 8.0
    t = t_of(sec)
    x = np.zeros_like(t)
    octaves = 7
    f0 = 30.0
    lo, hi = np.log2(f0), np.log2(f0 * 2 ** octaves)
    for k in range(octaves):
        # each partial falls one octave per loop; partial k becomes k - 1 exactly at the loop end
        lf = np.log2(f0) + k + (t / sec if rising else 1 - t / sec)
        f = 2 ** lf
        phase = 2 * np.pi * np.cumsum(f) / SR
        # the bell over log-frequency fades the top in and the bottom out
        c = (lf - lo) / (hi - lo)
        amp = np.exp(-((c - 0.45) ** 2) / (2 * 0.16 ** 2))
        x += amp * np.sin(phase)
    # phases differ between partials at the wrap; a tiny crossfade hides the seam
    x = x + 0.0
    fade = int(0.05 * SR)
    w = np.linspace(0, 1, fade)
    x[:fade] = x[:fade] * w + x[-fade:] * (1 - w)
    x = loop_filter(x, lambda s: comb(s, 1 / 55.0, 0.62))
    x = loop_filter(x, lambda s: onepole_lp(onepole_lp(s, 520.0), 700.0))
    x *= 0.85 + 0.15 * np.sin(2 * np.pi * t / sec * 2)
    return x


def sig_angler():
    sec = 2.4
    t = t_of(sec)
    x = np.zeros_like(t)
    for t0, g in ((0.0, 1.0), (0.55, 0.35), (1.1, 0.12)):
        n = t - t0
        n = np.where(n < 0, n + sec, n)
        f = 1250.0 * (1 - 0.18 * (1 - np.exp(-n * 6)))
        x += g * np.exp(-n / 0.22) * np.sin(2 * np.pi * np.cumsum(f) / SR) * (n < 1.4)
    return loop_filter(x, lambda s: onepole_lp(s, 3000.0))


def sig_jelly():
    sec = 3.2
    t = t_of(sec)
    x = np.zeros_like(t)
    for f, ph in ((523.3, 0.0), (659.3, 1.0), (784.0, 2.0), (1046.5, 3.0), (1318.5, 4.0)):
        x += np.sin(2 * np.pi * f * t) * (0.5 + 0.5 * np.sin(2 * np.pi * t / sec + ph)) ** 2
    x *= 0.6 + 0.4 * np.sin(2 * np.pi * 2 * t / sec) ** 2
    return circ_delay(x, 0.4, 0.4, 3)


def sig_eel():
    sec = 2.0
    t = t_of(sec)
    idx = 2.5 + 2.0 * np.sin(2 * np.pi * t / sec * 2)
    mod = np.sin(2 * np.pi * 330.0 * t)
    car = 2 * np.pi * np.cumsum(165.0 + 25.0 * np.sin(2 * np.pi * t / sec * 3)) / SR
    x = np.sin(car + idx * mod)
    x *= 0.5 + 0.5 * np.sin(2 * np.pi * t / sec * 4) ** 2
    return loop_filter(x, lambda s: onepole_lp(s, 1400.0))


def sig_isopod():
    sec = 1.6
    t = t_of(sec)
    x = np.zeros_like(t)
    k = 0
    tt = 0.0
    while tt < sec - 0.02:
        n0 = int(tt * SR)
        ln = int(0.006 * SR)
        click = rng.standard_normal(ln) * np.exp(-np.arange(ln) / (0.0015 * SR))
        x[n0:n0 + ln] += click * (0.5 + 0.5 * rng.random())
        tt += 0.035 + 0.05 * rng.random() + (0.25 if k % 7 == 6 else 0.0)
        k += 1
    # a resonant body: a short comb
    return loop_filter(x, lambda s: comb(s, 1 / 1800.0, 0.7))


def sig_squid():
    sec = 6.0
    t = t_of(sec)
    f = 58.0 + 9.0 * np.sin(2 * np.pi * t / sec) + 3.0 * np.sin(2 * np.pi * 3 * t / sec)
    x = np.zeros_like(t)
    for det in (0.0, 0.7, -0.45):
        ph = 2 * np.pi * np.cumsum(f + det) / SR
        for h in range(1, 9):
            x += np.sin(h * ph) / h * (1.0 if h < 4 else 0.6)
    # a hollow vowel (two slow formants) and a breath of noise
    x = loop_filter(x, lambda s: onepole_lp(s, 380.0))
    breath = loop_filter(rng.standard_normal(len(t)), lambda s: onepole_lp(s, 900.0)) * 0.25
    x = x + breath * (0.5 + 0.5 * np.sin(2 * np.pi * t / sec + 1.0))
    x *= 0.55 + 0.45 * np.sin(2 * np.pi * t / sec - 1.2) ** 2
    return circ_delay(x, 0.75, 0.35, 3)


def arp(sec, step, notes, voice, env_tau=0.18):
    t = t_of(sec)
    x = np.zeros_like(t)
    for k in range(int(round(sec / step))):
        f = notes[k % len(notes)]
        n = t - k * step
        n = np.where(n < 0, n + sec, n)
        env = np.where(n < 0.004, n / 0.004, np.exp(-(n - 0.004) / env_tau))
        x += env * voice(f, n)
    return x


def tech_spread():
    # a major 9 fanning up and out, square-ish (odd harmonics), 140 bpm sixteenths
    root = 440.0
    ratios = [1, 5 / 4, 3 / 2, 15 / 8, 9 / 4, 3, 15 / 4, 9 / 2]
    notes = [root * r for r in ratios] + [root * r for r in ratios[-2:0:-1]]
    sq = lambda f, n: np.sin(2 * np.pi * f * n) + np.sin(2 * np.pi * 3 * f * n) / 5 + np.sin(2 * np.pi * 5 * f * n) / 12
    x = arp(60 / 140 * 8, 60 / 140 / 4, notes, sq, 0.12)
    return circ_delay(x, 60 / 140 * 0.75, 0.35, 3)


def tech_layer():
    # one figure in three octaves at once, each octave a sixteenth behind the last
    sec = 60 / 120 * 8
    base = [261.6, 329.6, 392.0, 493.9]
    voice = lambda f, n: np.sin(2 * np.pi * f * n) + 0.3 * np.sin(4 * np.pi * f * n)
    x = np.zeros(int(sec * SR))
    for o, g in ((1, 1.0), (2, 0.6), (4, 0.35)):
        part = arp(sec, 60 / 120 / 4, [f * o for f in base], voice, 0.22)
        x += g * np.roll(part, int(o.bit_length() * 60 / 120 / 4 * SR))
    return x


def tech_phase():
    # an arpeggio and its slowly detuning twin: the beating sweeps (the 4th dimension, heard)
    sec = 4.0
    t = t_of(sec)
    notes = [349.2, 440.0, 523.3, 659.3, 523.3, 440.0]
    a = arp(sec, 0.125, notes, lambda f, n: np.sin(2 * np.pi * f * n), 0.25)
    det = 1.0 + 0.012 * np.sin(2 * np.pi * t / sec)
    b = arp(sec, 0.125, notes, lambda f, n: np.sin(2 * np.pi * f * 1.006 * n), 0.25)
    x = a + b * det
    return circ_delay(x, 0.25, 0.4, 4)


def tech_beam():
    # a hum: a sawtooth drone through a low-pass that pumps on the eighth notes
    sec = 60 / 120 * 4
    t = t_of(sec)
    x = np.zeros_like(t)
    for h in range(1, 14):
        x += np.sin(2 * np.pi * 110.0 * h * t) / h
        x += np.sin(2 * np.pi * 110.4 * h * t) / h * 0.5
    pump = 0.35 + 0.65 * np.exp(-((t % 0.25) / 0.07))
    y = np.zeros_like(x)
    s = 0.0
    for i in range(len(x)):
        a = np.exp(-2 * np.pi * (300.0 + 2200.0 * pump[i]) / SR)
        s = (1 - a) * x[i] + a * s
        y[i] = s
    return y * (0.6 + 0.4 * pump)


def rk_arsenal():
    # metallic FM bells, a minor arpeggio, quick
    notes = [523.3, 622.3, 784.0, 1046.5, 784.0, 622.3]
    bell = lambda f, n: np.sin(2 * np.pi * f * n + 2.2 * np.exp(-n * 8) * np.sin(2 * np.pi * f * 1.414 * n))
    x = arp(60 / 150 * 4, 60 / 150 / 4, notes, bell, 0.16)
    return circ_delay(x, 60 / 150 * 0.5, 0.3, 3)


def bomb_mod():
    sec = 60 / 100 * 4
    t = t_of(sec)
    notes = [110.0, 130.8, 146.8, 164.8, 196.0, 164.8, 146.8, 130.8]
    x = arp(sec, sec / 8, notes, lambda f, n: np.sin(2 * np.pi * f * n) + 0.5 * np.sin(2 * np.pi * 2.01 * f * n) + 0.25 * np.sin(2 * np.pi * 3 * f * n), 0.35)
    x += 0.6 * np.sin(2 * np.pi * 55.0 * t) * (0.7 + 0.3 * np.sin(2 * np.pi * t / sec * 2))
    return loop_filter(circ_delay(x, sec / 8 * 1.5, 0.35, 3), lambda s: onepole_lp(s, 1600.0))


def main():
    os.makedirs(OUT, exist_ok=True)
    save("pu_arp.wav", pu_arp(), 0.6)
    save("bh_shepard.wav", bh_shepard(), 0.85)
    save("bh_shepard_up.wav", bh_shepard(True), 0.85)
    save("sig_angler.wav", sig_angler(), 0.6)
    save("sig_jelly.wav", sig_jelly(), 0.55)
    save("sig_eel.wav", sig_eel(), 0.55)
    save("sig_isopod.wav", sig_isopod(), 0.6)
    save("sig_squid.wav", sig_squid(), 0.85)
    save("tech_spread.wav", tech_spread(), 0.5)
    save("tech_layer.wav", tech_layer(), 0.5)
    save("tech_phase.wav", tech_phase(), 0.5)
    save("tech_beam.wav", tech_beam(), 0.6)
    save("rk_arsenal.wav", rk_arsenal(), 0.5)
    save("bomb_mod.wav", bomb_mod(), 0.6)
    print("wrote 14 loops to", OUT)


if __name__ == "__main__":
    main()
