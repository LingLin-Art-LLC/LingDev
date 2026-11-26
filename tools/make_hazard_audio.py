#!/usr/bin/env python3
"""make_hazard_audio.py - synthesises the sound effects for the Ling Hazard demo.

  python tools/make_hazard_audio.py            (from the LingDev folder)

Writes assets/sfx/hazard/*.wav (22.05 kHz mono): the laser (the game pitches it by weapon power),
small / big explosions, the asteroid crack, the shield, power-up, smart bomb, hit, the player's
death, the boss warning siren, the boss death, extra life and the menu blips. The music is the Dance
Ling remixes (assets/music/dance + assets/charts), whose transients and energy drive the game.
"""
import os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_breaker_audio as mb

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SFX = os.path.join(ROOT, "assets", "sfx", "hazard")
SR = mb.SR


def save(name, x, peak=0.85):
    mb.SFX = SFX
    mb.save(name, x, peak)


def fm(f0, f1, d, ratio=2.0, index=2.0, decay=8.0):
    t = mb.t_(d)
    f = f0 * (f1 / f0) ** (t / d)
    ph = 2 * np.pi * np.cumsum(f) / SR
    mod = np.sin(ph * ratio) * index * np.exp(-decay * 0.5 * t)
    return np.sin(ph + mod) * mb.env(d, 0.001, decay)


def boom(d, lo, hi, k):
    t = mb.t_(d)
    thump = np.sin(2 * np.pi * np.cumsum(np.linspace(lo * 2.5, lo, len(t))) / SR) * np.exp(-k * 1.5 * t)
    return mb.mix(0.9 * thump, 0.8 * mb.lowpass(mb.noise(d), hi) * np.exp(-k * t))


def main():
    os.makedirs(SFX, exist_ok=True)
    mix, at, reverb, noise, env = mb.mix, mb.at, mb.reverb, mb.noise, mb.env
    save("laser", reverb(mix(fm(1800, 420, 0.14, 1.5, 3.0, 22.0), 0.25 * mb.bandpass(noise(0.05), 5000, 2) * env(0.05, 0.001, 60)), 0.12), 0.6)
    save("crack", reverb(mix(boom(0.35, 70, 2500, 12.0), 0.4 * mb.bandpass(noise(0.12), 1800, 2) * env(0.12, 0.001, 30)), 0.15))
    save("boom", reverb(boom(0.9, 45, 1800, 5.0), 0.25))
    save("bigboom", reverb(mix(boom(2.2, 35, 1400, 2.2), at(0.5 * boom(1.2, 50, 3000, 4.0), 0.12, 2.2)), 0.35, 1.4))
    d = 0.8
    save("shield", reverb(mix(fm(220, 880, d, 3.0, 2.0, 3.0), 0.4 * fm(440, 1760, d, 2.0, 1.0, 4.0)), 0.35))
    d = 0.6
    out = np.zeros(int(SR * d))
    for k, semi in enumerate([0, 4, 7, 12, 16]):
        out = mix(out, at(0.5 * fm(880 * 2 ** (semi / 12), 880 * 2 ** (semi / 12), 0.2, 2.0, 1.5, 12.0), k * 0.05, d))
    save("power", reverb(out, 0.3))
    d = 1.6
    sweep = mb.sweep(1400, 60, d, 0.5) * env(d, 0.002, 2.0)
    save("bomb", reverb(mix(0.6 * sweep, boom(d, 40, 2200, 2.5)), 0.4, 1.3))
    save("hit", reverb(mix(0.6 * mb.chip(220, 0.12, 0.3), 0.6 * mb.lowpass(noise(0.12), 3000) * env(0.12, 0.001, 30)), 0.1))
    d = 1.8
    save("die", reverb(mix(boom(d, 40, 2000, 2.0), 0.5 * mb.sweep(900, 50, d, 0.4) * env(d, 0.002, 1.5)), 0.4, 1.3))
    d = 2.4
    t = mb.t_(d)
    siren = np.sin(2 * np.pi * np.cumsum(600 + 300 * np.sign(np.sin(2 * np.pi * 2.5 * t))) / SR)
    save("warn", reverb(0.6 * siren * np.minimum(1.0, t * 8) * np.minimum(1.0, (d - t) * 4), 0.25), 0.7)
    d = 3.0
    out = boom(d, 30, 1200, 1.4)
    for k in range(6):
        out = mix(out, at(0.6 * boom(0.8, 50 + k * 8, 3000, 5.0), 0.15 + k * 0.22, d))
    save("bossdie", reverb(out, 0.45, 1.5))
    d = 1.0
    out = np.zeros(int(SR * d))
    for k, semi in enumerate([0, 7, 12, 16, 19, 24]):
        out = mix(out, at(0.45 * mb.chip(523.25 * 2 ** (semi / 12), 0.12, 0.5), k * 0.07, d))
    save("life", reverb(out, 0.3))
    save("blip", reverb(0.5 * fm(1320, 1320, 0.08, 2.0, 1.0, 30.0), 0.1))
    save("select", reverb(mix(fm(660, 990, 0.3, 2.0, 2.0, 9.0), at(fm(990, 1320, 0.25, 2.0, 2.0, 10.0), 0.06, 0.4)), 0.25))


if __name__ == "__main__":
    main()
