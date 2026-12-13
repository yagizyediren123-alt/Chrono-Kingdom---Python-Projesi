import math
import os
import random
import wave
from array import array

import pygame

SR = 22050
DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sesler")
VERSION = "1"


def osc(kind, p):
    p %= 1.0
    if kind == "sq":
        return 1.0 if p < 0.5 else -1.0
    if kind == "pl":
        return 1.0 if p < 0.25 else -1.0
    if kind == "tri":
        return 4 * abs(p - 0.5) - 1
    if kind == "saw":
        return 2 * p - 1
    return math.sin(p * math.tau)


def tone(f0, dur, kind="sq", vol=0.5, f1=None, a=0.004, curve=1.0, vib=0.0, hold=0.0):
    n, f1 = int(dur * SR), f1 or f0
    out, ph, att = [0.0] * n, 0.0, a * SR + 1
    for i in range(n):
        k = i / n
        f = f0 + (f1 - f0) * k
        if vib:
            f *= 1 + vib * math.sin(i / SR * 34)
        ph += f / SR
        e = min(1.0, i / att) * (1.0 if k < hold else (1 - (k - hold) / (1 - hold)) ** curve)
        out[i] = osc(kind, ph) * e * vol
    return out


def noise(dur, vol=0.5, lp0=0.5, lp1=None, curve=1.0, a=0.002, seed=1):
    rnd, n = random.Random(seed), int(dur * SR)
    lp1 = lp0 if lp1 is None else lp1
    out, y, att = [0.0] * n, 0.0, a * SR + 1
    for i in range(n):
        k = i / n
        lp = lp0 + (lp1 - lp0) * k
        y += lp * (rnd.uniform(-1, 1) - y)
        out[i] = y / max(0.12, math.sqrt(lp / 2)) * min(1.0, i / att) * (1 - k) ** curve * vol
    return out


def mix(*parts):
    n = max(int(o * SR) + len(p) for o, p in parts)
    out = [0.0] * n
    for o, p in parts:
        s = int(o * SR)
        for i, v in enumerate(p):
            out[s + i] += v
    return out


def note(m):
    return 440 * 2 ** ((m - 69) / 12)


def kick():
    return mix((0, tone(130, 0.16, "sine", 0.9, 38, curve=1.5)), (0, noise(0.02, 0.3, 0.6)))


def snare():
    return mix((0, noise(0.14, 0.45, 0.7, 0.3, 2)), (0, tone(220, 0.07, "tri", 0.3, 160)))


def hat():
    return noise(0.035, 0.18, 0.95, 0.95, 2, seed=7)


SFX = {
    "swing": lambda: noise(0.13, 0.5, 0.08, 0.55, 1.6, 0.03),
    "swing_big": lambda: mix((0, noise(0.22, 0.6, 0.05, 0.35, 1.4, 0.05)), (0, tone(140, 0.2, "sine", 0.3, 70))),
    "hit": lambda: mix((0, tone(170, 0.11, "sine", 0.9, 55, curve=1.4)), (0, noise(0.06, 0.55, 0.8, 0.3, 2))),
    "kill": lambda: mix((0, noise(0.18, 0.4, 0.5, 0.1, 2)), (0, tone(660, 0.07, "sq", 0.18)), (0.06, tone(440, 0.07, "sq", 0.16)),
                        (0.12, tone(220, 0.14, "sq", 0.14))),
    "hurt": lambda: mix((0, tone(320, 0.22, "sq", 0.3, 110)), (0, noise(0.12, 0.35, 0.5, 0.1, 2))),
    "jump": lambda: tone(260, 0.12, "pl", 0.2, 520, curve=1.5),
    "djump": lambda: mix((0, tone(420, 0.16, "tri", 0.35, 900)), (0.05, tone(1300, 0.12, "sine", 0.15, 1800))),
    "dash": lambda: mix((0, noise(0.2, 0.55, 0.05, 0.8, 1.2, 0.04)), (0, tone(300, 0.18, "sine", 0.25, 900))),
    "bow": lambda: mix((0, tone(520, 0.12, "tri", 0.45, 260, curve=2)), (0, noise(0.08, 0.3, 0.3, 0.9, 2))),
    "parry": lambda: mix(*[(0, tone(f, 0.5, "sine", 0.28, curve=2.2)) for f in (1180, 1730, 2470, 3150)], (0, noise(0.04, 0.4, 0.9))),
    "block": lambda: mix((0, tone(480, 0.16, "sq", 0.18, 420, curve=2)), (0, tone(710, 0.16, "sine", 0.2, curve=2)), (0, noise(0.06, 0.3, 0.6))),
    "slam": lambda: mix((0, tone(95, 0.45, "sine", 1.0, 30, curve=1.3)), (0, noise(0.4, 0.6, 0.12, 0.03, 1.2))),
    "coin": lambda: mix((0, tone(988, 0.06, "sq", 0.15, hold=0.6)), (0.06, tone(1319, 0.18, "sq", 0.15, curve=1.6))),
    "levelup": lambda: mix(*[(i * 0.08, tone(note(m), 0.22, "tri", 0.4, curve=1.4)) for i, m in enumerate((72, 76, 79, 84, 88))],
                           (0.4, tone(note(91), 0.4, "pl", 0.12, vib=0.01))),
    "potion": lambda: mix(*[(i * 0.05, tone(300 + i * 140, 0.06, "sine", 0.35, 500 + i * 160)) for i in range(5)]),
    "timestop": lambda: mix((0, tone(900, 0.9, "sine", 0.4, 90, vib=0.04)), (0, noise(0.7, 0.3, 0.02, 0.4, 1.5, 0.2)),
                            (0.75, tone(1568, 0.8, "sine", 0.25, curve=2))),
    "horn": lambda: mix(*[(o, tone(note(m), d, "saw", 0.22, vib=0.006, hold=0.6)) for o, m, d in
                          ((0, 60, 0.18), (0.18, 67, 0.18), (0.36, 72, 0.5))],
                        *[(0.5 + i * 0.11, kick()) for i in range(6)]),
    "magic": lambda: mix((0, noise(0.35, 0.3, 0.9, 0.2, 1.2)), *[(i * 0.04, tone(1200 + i * 220, 0.15, "sine", 0.15)) for i in range(6)]),
    "roar": lambda: mix((0, noise(0.5, 0.6, 0.05, 0.02, 1.0, 0.06)), (0, tone(110, 0.5, "saw", 0.25, 70, vib=0.05))),
    "crystal": lambda: mix(*[(0, tone(f, 0.35, "sine", 0.3, curve=2)) for f in (1400, 2100, 2950)]),
    "boom": lambda: mix((0, tone(70, 1.2, "sine", 1.0, 25, curve=1.2)), (0, noise(1.1, 0.8, 0.2, 0.01, 1.1)),
                        (0.15, noise(0.6, 0.4, 0.06, 0.01, 1.5, seed=4))),
    "death": lambda: mix(*[(i * 0.18, tone(note(m), 0.3, "tri", 0.4, curve=1.2)) for i, m in enumerate((64, 60, 57, 52))]),
    "door": lambda: mix(*[(i * 0.1, tone(note(m), 0.5, "tri", 0.3, curve=1.6)) for i, m in enumerate((67, 71, 74, 79))]),
    "select": lambda: tone(880, 0.07, "pl", 0.18, 1320),
    "tick": lambda: tone(660, 0.03, "pl", 0.12),
    "error": lambda: tone(200, 0.18, "sq", 0.18, 150, hold=0.5),
    "blip": lambda: tone(520, 0.025, "pl", 0.07),
    "boss": lambda: mix((0, tone(55, 1.4, "saw", 0.4, 50, vib=0.02, hold=0.3)), (0, noise(1.2, 0.5, 0.03, 0.01, 1.2)),
                        (0.1, tone(58, 1.3, "saw", 0.3, 52, hold=0.3))),
}


def song(bpm, prog, seed, lead="pl", drums=True, arp=True, lead_vol=0.13, bass="tri"):
    rnd = random.Random(seed)
    step = 60 / bpm / 2
    bars = len(prog) * 2
    n = int(bars * 8 * step * SR) + SR
    buf = [0.0] * n
    k, sn, ht = kick(), snare(), hat()

    def add(t, smp):
        s = int(t * SR)
        for i, v in enumerate(smp):
            if s + i < n:
                buf[s + i] += v

    scale = (0, 3, 5, 7, 10, 12, 15)
    cache = {}

    def tn(m, d, kind, vol, **kw):
        key = (m, round(d, 4), kind, vol, tuple(sorted(kw.items())))
        if key not in cache:
            cache[key] = tone(note(m), d, kind, vol, **kw)
        return cache[key]

    melody = []
    for b, (root, minor) in enumerate(prog):
        beat = 0
        while beat < 8:
            d = rnd.choice((1, 2, 2, 3, 4)) if beat < 6 else 8 - beat
            d = min(d, 8 - beat)
            m = root + 12 + rnd.choice(scale) if rnd.random() > 0.18 else None
            melody.append((b, beat, d, m))
            beat += d
    for rep in range(2):
        for b, (root, minor) in enumerate(prog):
            t0 = (rep * len(prog) + b) * 8 * step
            third = 3 if minor else 4
            ch = (root, root + third, root + 7, root + 12)
            for i in range(8):
                add(t0 + i * step, tn(root - 12 + (7 if i % 4 == 2 else 0), step * 0.95, bass, 0.32, curve=0.6))
                if arp:
                    add(t0 + i * step, tn(ch[i % 4] + 12, step * 0.9, "pl", 0.06, curve=1.5))
                if drums:
                    if i in (0, 4) or (i == 7 and b % 2):
                        add(t0 + i * step, k)
                    if i in (2, 6):
                        add(t0 + i * step, sn)
                    add(t0 + i * step, ht)
        for b, beat, d, m in melody:
            if m is not None:
                t = (rep * len(prog) + b) * 8 * step + beat * step
                add(t, tn(m + (12 if rep and rnd.random() < 0.15 else 0), d * step * 0.95, lead, lead_vol, vib=0.006, hold=0.5, curve=1.2))
    return buf[:int(bars * 8 * step * SR)]


MUSIC = {
    "menu": lambda: song(84, [(57, 1), (53, 0), (48, 0), (55, 0), (57, 1), (53, 0), (52, 0), (52, 0)], 11, lead="tri",
                         drums=False, lead_vol=0.2),
    "level": lambda: song(126, [(50, 1), (46, 0), (48, 0), (45, 0), (50, 1), (46, 0), (43, 1), (45, 0)], 5),
    "boss": lambda: song(152, [(52, 1), (52, 1), (48, 0), (50, 0), (52, 1), (55, 0), (53, 0), (47, 0)], 9, lead="saw",
                         lead_vol=0.1, bass="saw"),
}


def save(path, smp):
    peak = max(1.0, max(abs(v) for v in smp))
    data = array("h", (int(v / peak * 30000) for v in smp))
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())


def build():
    os.makedirs(DIR, exist_ok=True)
    stamp = os.path.join(DIR, "v" + VERSION)
    fresh = not os.path.exists(stamp)
    for name, fn in {**{f"sfx_{k}": v for k, v in SFX.items()}, **{f"muzik_{k}": v for k, v in MUSIC.items()}}.items():
        p = os.path.join(DIR, name + ".wav")
        if fresh or not os.path.exists(p):
            save(p, fn())
    open(stamp, "w").close()


VOL = {"hit": 0.7, "swing": 0.5, "blip": 0.5, "kill": 0.7, "slam": 0.8, "boom": 0.9, "coin": 0.5, "dash": 0.6, "jump": 0.5}


class Audio:
    def __init__(s):
        s.ok, s.snd, s.track, s.sfx_on, s.music_on = False, {}, None, True, True
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(SR, -16, 1, 512)
            build()
        except (pygame.error, OSError):
            return
        pygame.mixer.set_num_channels(24)
        for k in SFX:
            snd = pygame.mixer.Sound(os.path.join(DIR, f"sfx_{k}.wav"))
            snd.set_volume(VOL.get(k, 0.65))
            s.snd[k] = snd
        s.ok = True

    def play(s, k):
        if s.ok and s.sfx_on and k in s.snd:
            s.snd[k].play()

    def music(s, name):
        if not s.ok or name == s.track:
            return
        s.track = name
        pygame.mixer.music.fadeout(400)
        if name and s.music_on:
            pygame.mixer.music.load(os.path.join(DIR, f"muzik_{name}.wav"))
            pygame.mixer.music.set_volume(0.45)
            pygame.mixer.music.play(-1, fade_ms=800)

    def toggle_music(s):
        s.music_on = not s.music_on
        t, s.track = s.track, None
        if s.music_on:
            s.music(t)
        else:
            pygame.mixer.music.fadeout(300)
            s.track = t
