import random

import pygame

OUT = (24, 16, 20)
ST = ((112, 106, 128), (80, 74, 98), (56, 50, 72))
MORT = (38, 32, 50)
MOSS = ((150, 204, 104), (96, 152, 68), (58, 100, 48))
METAL = ((226, 230, 240), (160, 166, 186), (98, 102, 124))
WOOD = ((168, 112, 64), (124, 80, 46), (86, 54, 32))
GOLD = ((255, 230, 130), (226, 170, 54), (150, 96, 30))
NST = ((60, 72, 116), (40, 49, 86), (26, 31, 58))
NMORT = (13, 15, 32)
FROST = ((150, 205, 250), (70, 120, 200), (36, 62, 120))
LST = ((96, 46, 30), (66, 32, 22), (44, 21, 16))
LMORT = (20, 9, 9)
LCRUST = ((150, 70, 38), (118, 52, 28), (80, 36, 22))


def brick(v, st=ST, mort=MORT):
    rnd = random.Random(v)
    s = pygame.Surface((16, 16))
    s.fill(mort)
    for row in range(2):
        off = 4 if row else 0
        for bx in range(off - 8, 16, 8):
            d = rnd.randint(-6, 6)
            hi, mid, lo = (tuple(max(0, min(255, c + d)) for c in col) for col in st)
            y0 = row * 8
            pygame.draw.rect(s, mid, (bx, y0, 7, 7))
            pygame.draw.line(s, hi, (bx, y0), (bx + 6, y0))
            pygame.draw.line(s, hi, (bx, y0), (bx, y0 + 5))
            pygame.draw.line(s, lo, (bx + 1, y0 + 6), (bx + 6, y0 + 6))
            pygame.draw.line(s, lo, (bx + 6, y0 + 1), (bx + 6, y0 + 6))
            if rnd.random() < 0.5:
                s.set_at((bx + rnd.randint(2, 4), y0 + rnd.randint(2, 4)), lo)
            if rnd.random() < 0.25:
                cx = bx + rnd.randint(2, 4)
                for k in range(3):
                    s.set_at((cx + k // 2, y0 + 2 + k), mort)
    return s


def art(rows, pal):
    s = pygame.Surface((len(rows[0]), len(rows)), pygame.SRCALPHA)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != ".":
                s.set_at((x, y), pal[ch])
    return pygame.transform.scale_by(s, 2)


class Tiles:
    def __init__(s, navy=False):
        s.cache = {}
        s.lava = navy == "lava"
        s.st, s.mort, s.moss, s.spark = (LST, LMORT, LCRUST, (240, 138, 42)) if s.lava else \
            (NST, NMORT, FROST, (255, 255, 255)) if navy else (ST, MORT, MOSS, (210, 240, 160))
        s.teeth = (58, 29, 21) if s.lava else (28, 34, 64) if navy else (56, 50, 72)
        mp = {"K": OUT, "H": METAL[0], "M": METAL[1], "L": METAL[2]}
        s.spike = art(["................", "................", "................", "................",
                       "...K.......K....", "..KHK.....KHK...", "..KHK..K..KHK..K", ".KHML.KHK.KHML.K",
                       ".KHML.KHK.KHML.K", "KHHMLLKHMKHHMLLK", "KHMMLLHMLKHMMLLK", "KHMMLLHMLLHMMLLK",
                       "HMMMLLHMMLHMMMLL", "HMMMLLHMMLHMMMLL", "KKKKKKKKKKKKKKKK", "KKKKKKKKKKKKKKKK"], mp)
        s.drip = art(["KKKKKK", "KHMMLK", ".KMLK.", ".KML.", "..KK.", "..K.."], {"K": OUT, "H": s.st[0], "M": s.st[1], "L": s.st[2]})
        wp = {"K": OUT, "W": WOOD[0], "w": WOOD[1], "d": WOOD[2], "G": GOLD[0], "g": GOLD[1], "o": GOLD[2], "B": (20, 14, 18)}
        door = ["....KKKKKKKK....", "..KKggggggggKK..", ".KgGGGGGGGGGGgK.", ".KgKKKKKKKKKKgK.", "KgKWwdWwdWwdWKgK",
                "KgKWwdWwdWwdWKgK", "KgKWwdWwdWwdWKgK", "KgKWwdWwdWwdWKgK", "KgKWwdWwdWwdWKgK", "KgKKKKKKKKKKKKgK",
                "KgKWwdWwdWwdWKgK", "KgKWwdWwdWwdWKgK", "KgKWwdWwdWwGgKgK", "KgKWwdWwdWwoGKgK", "KgKWwdWwdWwdWKgK",
                "KgKWwdWwdWwdWKgK", "KgKKKKKKKKKKKKgK", "KgKWwdWwdWwdWKgK", "KgKWwdWwdWwdWKgK", "KgKWwdWwdWwdWKgK",
                "KgKWwdWwdWwdWKgK", "KgKWwdWwdWwdWKgK", "KgKWwdWwdWwdWKgK", "KgKKKKKKKKKKKKgK", "KoooooooooooooooK"[:16]]
        door += ["KgKWwdWwdWwdWKgK"] * 6 + ["KKKKKKKKKKKKKKKK"]
        s.door = art(door, wp)
        s.door_locked = s.door.copy()
        s.door_locked.fill((90, 70, 80), special_flags=pygame.BLEND_RGB_MULT)
        s.bar = art(["KK", "HK", "MK", "MK", "LK", "LK", "MK", "MK"], mp)
        cp = {**wp, "B": (14, 8, 12)}
        base = ["KGGGGGGKKGGGGGGK", "KWwwwwKGGKwwwwdK", "KWwwwwKgoKwwwwdK", "KWwwwwwKKwwwwwdK", "KWwwwwwwwwwwwwdK",
                "KGGGGGGGGGGGGGGK", "KddddddddddddddK", "KKKKKKKKKKKKKKKK"]
        s.chest = [art(["..KKKKKKKKKKKK..", ".KWWWWWWWWWWWWK.", "KWwwwwwwwwwwwwwK", "KwwwwwwwwwwwwwdK"] + base, cp),
                   art([".KKKKKKKKKKKKKK.", "KWWWWWWWWWWWWWWK", "KGGGGGGGGGGGGGGK", "KBBBBgBBBBBBgBBK"] + base, cp)]
        s.plate = art(["................", ".KKKKKKKKKKKKKK.", "KHMMMMMMMMMMMMLK", "KLLLLLLLLLLLLLLK"], mp)
        s.stairs = s.make_stairs()
        s.grate = s.stairs.copy()
        s.grate.fill((0, 0, 0, 0))
        for x in range(4, 92, 12):
            pygame.draw.rect(s.grate, OUT, (x - 1, 0, 6, 14))
            pygame.draw.rect(s.grate, METAL[1], (x, 0, 4, 12))
            pygame.draw.line(s.grate, METAL[0], (x, 0), (x, 11))
        pygame.draw.rect(s.grate, OUT, (0, 2, 96, 6))
        pygame.draw.rect(s.grate, METAL[2], (1, 3, 94, 4))

    def make_stairs(s):
        st = pygame.Surface((96, 64), pygame.SRCALPHA)
        st.fill((6, 4, 10))
        for i in range(6):
            k = 1.25 - i * 0.16
            x0, y0 = 6 + i * 15, 4 + i * 10
            hi, mid, lo = (tuple(min(255, int(c * k)) for c in col) for col in ST)
            pygame.draw.rect(st, mid, (x0, y0, 96 - x0, 10))
            pygame.draw.line(st, hi, (x0, y0), (95, y0), 2)
            pygame.draw.line(st, lo, (x0, y0 + 9), (95, y0 + 9))
            pygame.draw.line(st, OUT, (x0, y0), (x0, y0 + 9))
        shade = pygame.Surface((96, 64), pygame.SRCALPHA)
        for y in range(64):
            pygame.draw.line(shade, (6, 4, 10, int(min(230, max(0, (y - 30) * 7)))), (0, y), (95, y))
        st.blit(shade, (0, 0))
        pygame.draw.rect(st, OUT, (0, 0, 96, 64), 2)
        pygame.draw.rect(st, ST[2], (2, 0, 92, 3))
        return st

    def get(s, up, down, left, right, v):
        key = (up, down, left, right, v % 4)
        if key not in s.cache:
            t = brick(v % 4, s.st, s.mort).copy()
            rnd = random.Random(v)
            if up:
                for x in range(16):
                    depth = 3 + (rnd.random() < 0.35) + (rnd.random() < 0.15) - (s.st is NST)
                    t.set_at((x, 0), OUT)
                    for y in range(1, depth + 1):
                        t.set_at((x, y), s.moss[0] if y == 1 else s.moss[2] if y == depth else s.moss[1])
                    t.set_at((x, depth + 1), OUT if depth > 3 else t.get_at((x, depth + 1)))
                for x in range(1, 16, 5):
                    t.set_at((x + rnd.randint(0, 2), 1), s.spark)
            if s.lava and v % 4 in (1, 3):
                x, y = rnd.randint(3, 12), rnd.randint(5 if up else 2, 8)
                for k in range(rnd.randint(4, 7)):
                    if 0 <= x < 16 and y < 15:
                        t.set_at((x, y), (226, 56, 38) if k % 3 else (240, 138, 42))
                    x, y = (x + rnd.choice((-1, 1)), y) if rnd.random() < 0.4 else (x, y + 1)
            if down:
                pygame.draw.line(t, s.st[2], (0, 14), (15, 14))
                pygame.draw.line(t, OUT, (0, 15), (15, 15))
            if left:
                pygame.draw.line(t, OUT, (0, 0), (0, 15))
            if right:
                pygame.draw.line(t, OUT, (15, 0), (15, 15))
            s.cache[key] = pygame.transform.scale_by(t, 2)
        return s.cache[key]


def backdrop(W, H):
    w, h = W // 2, H // 2
    sky = pygame.Surface((w, h))
    top, bot = (34, 30, 46), (12, 10, 18)
    bands = 8
    for y in range(h):
        f = y / h * bands
        b, frac = int(f), f - int(f)
        lerp = lambda k: tuple(int(top[i] + (bot[i] - top[i]) * k / bands) for i in range(3))
        c0, c1 = lerp(b), lerp(b + 1)
        for x in range(w):
            sky.set_at((x, y), c1 if frac > 0.75 and (x + y) % 2 else c0)
    sky = pygame.transform.scale_by(sky, 2)
    rnd = random.Random(3)
    layers = []
    for (col, edge), n in ((((46, 42, 58), (58, 54, 72)), 9), (((30, 27, 40), (40, 36, 52)), 7)):
        lay = pygame.Surface((w * 2, h), pygame.SRCALPHA)
        for _ in range(n):
            x, sw = rnd.randint(0, w * 2), rnd.randint(20, 60)
            for pts in ([(x, 0), (x + sw, 0), (x + sw // 2, rnd.randint(45, 130))],
                        [(x + 30, h), (x + 30 + sw * 1.4, h), (x + 30 + sw * 0.7, h - rnd.randint(60, 150))]):
                steps = [(round(px / 2) * 2, round(py / 2) * 2) for px, py in pts]
                pygame.draw.polygon(lay, col, steps)
                pygame.draw.line(lay, edge, steps[0], steps[2])
        pygame.draw.rect(lay, col, (0, 0, w * 2, 14))
        if col[0] > 40:
            for _ in range(30):
                lay.set_at((rnd.randrange(w * 2), rnd.randrange(14, h)), rnd.choice(((90, 200, 230), (170, 110, 230))))
        layers.append(pygame.transform.scale_by(lay, 2))
    return sky, layers


def backdrop2(W, H):
    w, h = W // 2, H // 2
    sky = pygame.Surface((w, h))
    top, mid, bot = (26, 22, 48), (40, 30, 70), (10, 8, 18)
    for y in range(h):
        k = y / h
        a, b, f = (top, mid, k / 0.55) if k < 0.55 else (mid, bot, (k - 0.55) / 0.45)
        band = int(f * 6) / 6
        c0 = tuple(int(a[i] + (b[i] - a[i]) * band) for i in range(3))
        c1 = tuple(int(a[i] + (b[i] - a[i]) * min(1, band + 1 / 6)) for i in range(3))
        for x in range(w):
            sky.set_at((x, y), c1 if (f * 6) % 1 > 0.7 and (x + y) % 2 else c0)
    sky = pygame.transform.scale_by(sky, 2)
    rnd = random.Random(11)
    layers = []
    far = pygame.Surface((w * 2, h), pygame.SRCALPHA)
    col, edge = (44, 40, 72), (60, 54, 94)
    x = 0
    while x < w * 2:
        pw = rnd.randint(18, 34)
        pygame.draw.rect(far, col, (x, 0, pw, h))
        pygame.draw.line(far, edge, (x, 0), (x, h), 2)
        gap = rnd.randint(50, 90)
        pygame.draw.rect(far, col, (x + pw, 0, gap, 22))
        pygame.draw.ellipse(far, (0, 0, 0, 0), (x + pw, 6, gap, 34))
        pygame.draw.arc(far, edge, (x + pw, 6, gap, 34), 0, 3.14159, 2)
        for wy in range(30, h, 26):
            pygame.draw.rect(far, (90, 70, 140), (x + pw // 2 - 2, wy, 4, 6))
        x += pw + gap
    layers.append(far)
    midl = pygame.Surface((w * 2, h), pygame.SRCALPHA)
    col, edge = (32, 28, 52), (46, 40, 72)
    for _ in range(26):
        x, sw = rnd.randint(0, w * 2), rnd.randint(10, 26)
        top_ = rnd.random() < 0.55
        ln = rnd.randint(40, 120)
        pts = [(x, 0), (x + sw, 0), (x + sw // 2, ln)] if top_ else [(x, h), (x + sw, h), (x + sw // 2, h - ln)]
        steps = [(round(px / 2) * 2, round(py / 2) * 2) for px, py in pts]
        pygame.draw.polygon(midl, col, steps)
        pygame.draw.line(midl, edge, steps[0], steps[2], 2)
    pygame.draw.rect(midl, col, (0, 0, w * 2, 10))
    for _ in range(40):
        midl.set_at((rnd.randrange(w * 2), rnd.randrange(12, h)), rnd.choice(((90, 200, 230), (170, 110, 230))))
    layers.append(midl)
    near = pygame.Surface((w * 2, h), pygame.SRCALPHA)
    col, edge = (20, 18, 32), (34, 30, 52)
    for _ in range(7):
        x = rnd.randint(0, w * 2)
        pw = rnd.randint(14, 22)
        y0 = rnd.randint(int(h * 0.35), int(h * 0.6))
        pygame.draw.rect(near, col, (x, y0, pw, h - y0))
        pygame.draw.rect(near, edge, (x - 3, y0, pw + 6, 5))
        pygame.draw.line(near, edge, (x, y0 + 5), (x, h), 1)
        for cy in range(0, rnd.randint(30, 80), 4):
            near.set_at((x + pw + 12 + (cy // 4) % 2, cy), edge)
    layers.append(near)
    return sky, [pygame.transform.scale_by(l, 2) for l in layers]
