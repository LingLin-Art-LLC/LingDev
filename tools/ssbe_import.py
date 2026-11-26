#!/usr/bin/env python3
"""ssbe_import.py - brings Soul Symphony Battle Edition's assets into LingDev for its Ling port.

  python tools/ssbe_import.py [path to the Soul-Symphony-Battle-Edition checkout]
      (default ../Soul-Symphony-Battle-Edition; needs ffmpeg and Pillow)

Writes, under LingDev's assets/:
  sfx/battle/<name>.wav        every sound effect, mono 22.05 kHz 16-bit
  sfx/battle/<bank><n>.wav     the voice-over banks (kill_, critical_damage_, gameover_, win_,
                               levelup_, boss_) numbered from 1, plus banks.txt with the counts
  music/battle/soundtrack.ogg  bgm/Soundtrack.mp3 (normal) and bgm/Boss.mp3 (boss room)
  music/battle/boss.ogg
  textures/battle/ball/*.png   12 of the ball textures, 256 px
  textures/battle/rooms/*.png  the first 8 room textures, 256 px (monsters, sword, pickups)
  textures/battle/water.png    the water base texture, 256 px
  models/battle/*.glb          the four landmark models (Khronos glTF samples, CC-BY 4.0)
  fonts/Mine.ttf               the game's UI font
"""
import os, sys, shutil, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "..", "Soul-Symphony-Battle-Edition"))
A = os.path.join(ROOT, "assets")
BANKS = ["kill_", "critical_damage_", "gameover_", "win_", "levelup_", "boss_"]


def ff(args):
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + args, check=True)


def wav(src, dst):
    if not os.path.exists(dst):
        ff(["-i", src, "-ac", "1", "-ar", "22050", "-sample_fmt", "s16", dst])


def img(src, dst, size=256):
    from PIL import Image
    if not os.path.exists(dst):
        Image.open(src).convert("RGB").resize((size, size), Image.LANCZOS).save(dst)


def main():
    if not os.path.isdir(SRC):
        sys.exit("no Soul Symphony Battle Edition checkout at " + SRC)
    sfx = os.path.join(A, "sfx", "battle")
    os.makedirs(sfx, exist_ok=True)
    sd = os.path.join(SRC, "soundfx")
    for f in sorted(os.listdir(sd)):
        if f.lower().endswith(".wav"):
            wav(os.path.join(sd, f), os.path.join(sfx, f.lower()))
    counts = []
    for b in BANKS:
        bd = os.path.join(sd, b)
        clips = sorted(f for f in os.listdir(bd) if f.lower().endswith(".wav")) if os.path.isdir(bd) else []
        for i, f in enumerate(clips):
            wav(os.path.join(bd, f), os.path.join(sfx, "%s%d.wav" % (b, i + 1)))
        counts.append("%s=%d" % (b, len(clips)))
    with open(os.path.join(sfx, "banks.txt"), "w") as fh:
        fh.write("\n".join(counts) + "\n")
    mus = os.path.join(A, "music", "battle")
    os.makedirs(mus, exist_ok=True)
    for name in ("Soundtrack", "Boss"):
        dst = os.path.join(mus, name.lower() + ".ogg")
        if not os.path.exists(dst):
            ff(["-i", os.path.join(SRC, "bgm", name + ".mp3"), "-ac", "2", "-ar", "44100", "-c:a", "libvorbis", "-q:a", "3", dst])
    with open(os.path.join(mus, "CREDITS.txt"), "w", encoding="utf-8") as fh:
        fh.write("Soul Symphony Battle Edition music by Ling Lin (taellinglin): soundtrack.ogg (Soundtrack), boss.ogg (Boss).\n")
    tex = os.path.join(A, "textures", "battle")
    for sub in ("ball", "rooms"):
        os.makedirs(os.path.join(tex, sub), exist_ok=True)
    balls = sorted(f for f in os.listdir(os.path.join(SRC, "graphics", "ball")) if f.endswith(".png"))
    for f in balls[::max(1, len(balls) // 12)][:12]:
        img(os.path.join(SRC, "graphics", "ball", f), os.path.join(tex, "ball", f))
    rooms = sorted(f for f in os.listdir(os.path.join(SRC, "graphics", "rooms")) if f.endswith(".png"))
    for f in rooms[:8]:
        img(os.path.join(SRC, "graphics", "rooms", f), os.path.join(tex, "rooms", f))
    img(os.path.join(SRC, "graphics", "water", "water_base.png"), os.path.join(tex, "water.png"))
    mdl = os.path.join(A, "models", "battle")
    os.makedirs(mdl, exist_ok=True)
    for f in os.listdir(os.path.join(SRC, "graphics", "landmarks")):
        if f.endswith(".glb"):
            shutil.copy2(os.path.join(SRC, "graphics", "landmarks", f), os.path.join(mdl, f))
    with open(os.path.join(mdl, "CREDITS.txt"), "w", encoding="utf-8") as fh:
        fh.write("Avocado, BoomBox, Duck, Lantern: Khronos glTF Sample Models, CC-BY 4.0.\n")
    os.makedirs(os.path.join(A, "fonts"), exist_ok=True)
    shutil.copy2(os.path.join(SRC, "font", "Mine.ttf"), os.path.join(A, "fonts", "Mine.ttf"))
    print("imported from", SRC, "-", ", ".join(counts))


if __name__ == "__main__":
    main()
