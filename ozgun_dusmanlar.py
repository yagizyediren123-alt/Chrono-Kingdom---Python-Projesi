import math
import random

import pygame

from paltolu_asker import hurt_tint

OUT = (31, 26, 26)
WHITE = (250, 250, 250)


def mask(rows):
    return {(x, y): c for y, r in enumerate(rows) for x, c in enumerate(r) if c != "."}


def render(m, pal):
    if not m:
        return pygame.Surface((1, 1), pygame.SRCALPHA)
    w = max(x for x, _ in m) + 3
    h = max(y for _, y in m) + 3
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    for (x, y), c in m.items():
        v = pal[c]
        if isinstance(v[0], tuple):
            hi, mid, lo = v
            up, dn, rt = (x, y - 1) in m, (x, y + 1) in m, (x + 1, y) in m
            col = hi if not up else lo if (not dn or not rt) else mid
        else:
            col = v
        s.set_at((x + 1, y + 1), col)
    for x in range(w):
        for y in range(h):
            if not s.get_at((x, y)).a and any((x - 1 + dx, y - 1 + dy) in m for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                s.set_at((x, y), OUT)
    return s


def put(canvas, part, x, y):
    canvas.blit(part, (round(x) - 1, round(y) - 1))


def line_mask(points, c, width=2):
    m = {}
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(n + 1):
            x, y = round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)
            for k in range(width):
                m[(x + k, y)] = c
    return m


def shift(m, dx, dy):
    return {(x + dx, y + dy): c for (x, y), c in m.items()}


def crescent(w, h, col, thick=3):
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.ellipse(s, col, (0, 0, w, h))
    pygame.draw.ellipse(s, (0, 0, 0, 0), (-thick * 2, thick, w, h - thick * 2))
    s.fill((0, 0, 0, 0), (0, 0, w // 3, h))
    return s


def wave_fx(w, col, h=6):
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.ellipse(s, col, (0, 0, w, h * 2), 2)
    return s


def particles(n, w, h, cols, seed):
    rnd = random.Random(seed)
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    for _ in range(n):
        s.set_at((rnd.randrange(w), rnd.randrange(h)), rnd.choice(cols))
    return s


def hurt_set(f, back=None):
    b = back or f
    return [f, hurt_tint(b, 0.75), hurt_tint(b, 0.4), f]


GOLEM_PAL = {
    "stone": {"S": ((214, 208, 196), (156, 150, 140), (98, 94, 98)), "s": (66, 62, 70),
              "M": ((150, 204, 104), (100, 156, 70), (60, 102, 48)), "E": (120, 238, 255), "e": (210, 252, 255)},
    "lava": {"S": ((104, 82, 84), (70, 54, 60), (42, 32, 42)), "s": (255, 140, 44),
             "M": ((255, 214, 96), (246, 128, 42), (176, 60, 28)), "E": (255, 236, 110), "e": (255, 255, 210)},
}
G_TORSO = mask(["....MMMMMMM.....", "..MMMSSSSSMMM...", ".MSSSSSSSSSSSM..", "SSSSSSSSSSSSSSS.", "SSSSSsSSSSSSSSSS",
                "SSSSSSsSSSSSSSSS", "SSSSSSsSSSSSSSSS", "SSSSSSSSSSssSSSS", ".SSSSSSSSSSSSSS.", ".SSSSSSSSSSSSSS.",
                "..SSSSSSSSSSSS..", "...SSSSSSSSSS..."])
G_HEAD = mask([".SSSSSS.", "SSSSSSSS", "SSSSSSEE", "SSSsSSSS", ".SSSSSS."])
G_ARM = mask([".SSSS.", "SSSSSS", "SSSSSS", ".SSSS.", "..SS..", ".SSSS.", ".SsSS.", ".SSSS.", ".SSSS.", "SSSSSS",
              "SSSSSS", "SSsSSS", "SSSSSS", ".SSSS."])
G_LEG = mask(["SSSSS.", "SSSSS.", ".SSSS.", ".SSSS.", "SSSSSS", "SSSSSS"])
G_RUBBLE = mask(["....SS..........", "...SSSS....MM...", "..SSsSS...SSSS..", ".SSSSSSSS.SSsSSS.", "SSSSsSSSSSSSSSSS",
                 "SSSSSSSSSSSsSSSS"])
G_POOL = mask(["....sssssss.....", "..sseessseess...", ".ssssssssssssss.", "SsssssssssssssS.", ".SSSSSSSSSSSSS.."])


def golem(kind):
    pal = GOLEM_PAL[kind]
    lava = kind == "lava"
    glow = dict(pal, E=pal["e"])
    P = lambda m, p=pal: render(m, p)
    torso, head, arm, leg = P(G_TORSO), P(G_HEAD), P(G_ARM), P(G_LEG)
    head_g = P(G_HEAD, glow)
    arm_up = pygame.transform.flip(arm, False, True)
    arm_fwd = pygame.transform.rotate(arm, 90)
    W, H, bx, by = 56, 46, 18, 28
    fxcol = (255, 170, 60) if lava else WHITE
    dust_cols = [(255, 200, 80), (255, 120, 40)] if lava else [(190, 184, 170), (150, 146, 138)]

    def pose(dy=0, l1=(0, 0), l2=(0, 0), back=(-3, 1), front=(12, 2), fa=None, ba=None, hd=None, dx=0, fx=(), eye=False):
        c = pygame.Surface((W, H), pygame.SRCALPHA)
        put(c, ba or arm, bx + back[0] + dx, by + back[1] + dy)
        put(c, leg, bx + 2 + l1[0] + dx, by + 11 + l1[1])
        put(c, leg, bx + 9 + l2[0] + dx, by + 11 + l2[1])
        put(c, torso, bx + dx, by + dy)
        put(c, head_g if eye else head, bx + 9 + (hd or (0, 0))[0] + dx, by - 3 + dy + (hd or (0, 0))[1])
        put(c, fa or arm, bx + front[0] + dx, by + front[1] + dy)
        for img, x, y in fx:
            c.blit(img, (x + dx, y))
        return c

    a = {}
    a["Bekleme"] = [pose((0, 0, 1, 1, 1, 0)[i], eye=i in (2, 3)) for i in range(6)]
    steps = [((0, -2), (0, 0)), ((1, -1), (-1, 0)), ((1, 0), (-1, 0)), ((0, 0), (0, 0)),
             ((0, 0), (0, -2)), ((-1, 0), (1, -1)), ((-1, 0), (1, 0)), ((0, 0), (0, 0))]
    a["Ağır Yürüyüş"] = []
    for i, (l1, l2) in enumerate(steps):
        fx = [(particles(10, 18, 3, dust_cols, i), bx - 2, H - 3)] if i in (3, 7) else []
        a["Ağır Yürüyüş"].append(pose(1 if i in (3, 7) else 0, l1, l2, back=(-3, 1 - (i % 4 == 1)),
                                      front=(12, 2 - (i % 4 == 3)), fx=fx))
    up_b, up_f = (-1, -13), (10, -13)
    a["Yer Sarsma"] = [
        pose(1, back=(-2, 3), front=(11, 4)),
        pose(-1, ba=arm_up, fa=arm_up, back=(-1, -8), front=(10, -8)),
        pose(-2, ba=arm_up, fa=arm_up, back=up_b, front=up_f, eye=True),
        pose(-2, ba=arm_up, fa=arm_up, back=up_b, front=up_f, eye=True, hd=(0, -1)),
        pose(3, back=(2, 7), front=(13, 7), fx=[(wave_fx(20, fxcol), bx - 10, H - 6), (wave_fx(20, fxcol), bx + 14, H - 6),
                                                 (particles(14, 30, 6, dust_cols, 9), bx - 6, H - 10)]),
        pose(3, back=(2, 7), front=(13, 7), fx=[(wave_fx(30, fxcol, 8), bx - 18, H - 8), (wave_fx(30, fxcol, 8), bx + 16, H - 8),
                                                 (particles(10, 40, 10, dust_cols, 10), bx - 10, H - 14)]),
        pose(1, back=(-2, 3), front=(11, 4)),
    ]
    a["Yumruk"] = [
        pose(0, front=(8, 1), dx=-1),
        pose(1, front=(6, 0), dx=-2, eye=True),
        pose(0, (1, 0), (2, 0), fa=arm_fwd, front=(15, 5), dx=2,
             fx=[(crescent(14, 18, fxcol), bx + 26, by - 2)]),
        pose(0, (1, 0), (2, 0), fa=arm_fwd, front=(15, 5), dx=2,
             fx=[(crescent(12, 14, fxcol, 2), bx + 28, by)]),
        pose(0, front=(12, 2), dx=1),
        pose(0),
    ]
    base = pose(0)
    a["Hasar"] = [base, hurt_tint(pose(0, dx=-1), 0.75), hurt_tint(pose(0, dx=-1), 0.4), base]
    if lava:
        hot = dict(pal, S=((255, 200, 90), (230, 110, 40), (150, 50, 30)))
        t2 = render(G_TORSO, hot)
        melt = pose(0)
        a["Ölüm"] = [
            hurt_tint(base, 0.2),
            _with(pose(0, eye=True), [(t2, bx, by)]),
            _with(pose(1), [(t2, bx, by + 1), (particles(16, 20, 8, dust_cols, 3), bx - 2, H - 9)]),
            _squash(melt, 0.6, W, H),
            _squash(melt, 0.3, W, H, extra=[(render(G_POOL, pal), bx - 1, H - 6)]),
            _single(render(G_POOL, pal), bx - 1, H - 6, W, H),
        ]
    else:
        crack = dict(pal, s=pal["e"])
        tc = render(G_TORSO, crack)
        rub = render(G_RUBBLE, pal)
        dust = [(particles(24, 34, 10, dust_cols, 4), bx - 8, H - 12)]
        a["Ölüm"] = [
            hurt_tint(base, 0.2),
            _with(pose(0, eye=True), [(tc, bx, by)]),
            _parts(W, H, [(arm, bx - 6, by + 5), (leg, bx + 1, by + 12), (leg, bx + 10, by + 12), (tc, bx, by + 3),
                          (arm, bx + 16, by + 6), (head, bx + 13, by - 6)]),
            _parts(W, H, [(pygame.transform.rotate(arm, 90), bx - 14, H - 8), (tc.subsurface((0, 0, 9, 14)), bx - 2, by + 8),
                          (tc.subsurface((9, 0, 9, 14)), bx + 10, by + 9), (pygame.transform.rotate(arm, -90), bx + 18, H - 8),
                          (head, bx + 24, H - 7)]),
            _parts(W, H, [(rub, bx, H - 8), (head, bx + 22, H - 7)] + dust),
            _parts(W, H, [(rub, bx, H - 8)]),
        ]
    return a


def _with(f, items):
    f = f.copy()
    for img, x, y in items:
        put(f, img, x, y)
    return f


def _parts(W, H, items):
    c = pygame.Surface((W, H), pygame.SRCALPHA)
    for img, x, y in items:
        put(c, img, x, y)
    return c


def _single(img, x, y, W, H):
    return _parts(W, H, [(img, x, y)])


def _squash(f, k, W, H, extra=()):
    r = f.get_bounding_rect()
    img = pygame.transform.scale(f.subsurface(r), (int(r.w * (1 + (1 - k) * 0.5)), max(2, int(r.h * k))))
    c = pygame.Surface((W, H), pygame.SRCALPHA)
    for e, x, y in extra:
        put(c, e, x, y)
    c.blit(img, (r.centerx - img.get_width() // 2, H - img.get_height()))
    return c


HORSES = {
    "dark": {"H": ((124, 102, 140), (80, 62, 98), (48, 36, 62)), "h": ((66, 52, 80), (44, 34, 56), (28, 20, 38)),
             "M": (255, 132, 44), "m": (255, 214, 96), "E": (255, 226, 100), "n": (22, 18, 26),
             "Q": ((96, 66, 70), (66, 44, 50), (42, 28, 34)), "B": ((96, 78, 110), (62, 48, 76), (38, 28, 48)),
             "Y": (255, 150, 50)},
    "brown": {"H": ((206, 148, 94), (158, 104, 62), (106, 66, 42)), "h": ((150, 104, 64), (110, 72, 44), (76, 48, 30)),
              "M": ((86, 60, 46), (62, 42, 34), (42, 28, 24)), "m": ((120, 86, 60), (86, 60, 46), (62, 42, 34)),
              "E": (28, 22, 28), "n": (48, 38, 36), "Q": ((172, 112, 66), (128, 80, 46), (88, 54, 34)),
              "B": ((106, 152, 234), (64, 102, 198), (42, 64, 138)), "Y": (246, 206, 86)},
}
H_BODY = ["...HHHHHHHHHHHHHHHHH....", ".HHHHHHHHHHHHHHHHHHHHH..", "HHHHHHHHHHHHHHHHHHHHHHH.",
          "HHHHHHHHHHHHHHHHHHHHHHHH", "HHHHHHHHHHHHHHHHHHHHHHHH", "HHHHHHHHHHHHHHHHHHHHHHH.",
          ".HHHHHHHHHHHHHHHHHHHHHH.", "..HHHHHH..HHHHHHHHHHHH..", "...HHHH......HHHHHHHH..."]
H_BARD = ["...HHHHHHHHHHHHHHHHH....", ".HHHHHHHHHHHHHHHHHHHHH..", "HBBBBBBBBBBBBBBBBBBBBHH.",
          "HBBBBBBBBBBBBBBBBBBBBBHH", "HBBYBBBBBBYBBBBBBBYBBBHH", "HBBBBBBBBBBBBBBBBBBBBBH.",
          ".YBYBYBYBYBYBYBYBYBYBYH.", "..HHHHHH..HHHHHHHHHHHH..", "...HHHH......HHHHHHHH..."]
H_NECK = [".....H.......", "....MHH......", "...MHHHH.....", "..MMHHEHHH...", "..MHHHHHHHHH.", ".MMHHHH.HHHHn",
          ".MHHHH...HH..", "MMHHHH.......", "MHHHHH.......", "MHHHHHH......", "HHHHHHH......", ".HHHHH......."]
SADDLE = mask(["Q......QQ", "QQQQQQQQ."])
HX, HY = 10, 12


def thick(points, c, w):
    m = {}
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        horiz = abs(x1 - x0) > abs(y1 - y0)
        for i in range(n + 1):
            x, y = round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)
            for k in range(w):
                m[(x, y + k) if horiz else (x + k, y)] = c
    return m


def leg_mask(hip, knee, hoof, c):
    m = thick([(0, 0), knee], c, 3)
    m.update(thick([knee, hoof], c, 2))
    for k in range(3):
        m[(hoof[0] + k, hoof[1])] = "n"
    return shift(m, *hip)


def tail_mask(flow, sway):
    pts = [(0, 0), (-4, 1), (-8, 3 + sway)] if flow else [(0, 0), (-2, 3), (-2 + sway, 6), (-2 + sway * 2, 9)]
    m = thick(pts, "M", 2)
    for i, p in enumerate(pts[1:]):
        if i % 2 == 0:
            m[p] = "m"
    return shift(m, 1, 1)


HIPS = [(4, 6), (6, 6), (18, 6), (20, 6)]
STAND = [((-1, 5), (0, 11)), ((-1, 5), (0, 11)), ((0, 5), (0, 11)), ((0, 5), (0, 11))]
FRONT = [((3, 4), (6, 9)), ((2, 5), (3, 11)), ((0, 5), (0, 11)), ((-2, 5), (-4, 10)),
         ((-2, 4), (-5, 7)), ((1, 4), (-2, 6)), ((3, 3), (2, 6)), ((4, 3), (6, 6))]
HIND = [((2, 5), (4, 10)), ((1, 5), (1, 11)), ((-1, 5), (-3, 11)), ((-3, 5), (-6, 9)),
        ((-3, 4), (-5, 6)), ((-1, 4), (-3, 5)), ((1, 4), (0, 6)), ((2, 4), (4, 8))]
FOLD = [((3, 3), (-1, 4)), ((3, 3), (-1, 4)), ((3, 2), (0, 4)), ((3, 2), (0, 4))]
PAW = ((3, 3), (4, 7))


def gallop(i, n=8):
    f = i * 8 / n
    a = f - int(f)

    def lp(seq, k):
        p, q = seq[int(k) % 8], seq[(int(k) + 1) % 8]
        return tuple(tuple(round(p[j][c] + (q[j][c] - p[j][c]) * a) for c in (0, 1)) for j in (0, 1))

    return [lp(HIND, f), lp(HIND, f + 1), lp(FRONT, f + 4), lp(FRONT, f + 5)]


def bob16(i, n=16, ph=0.0):
    return round(math.sin(i / n * math.tau + ph))


def place(c, m, pal):
    mx, my = min(x for x, _ in m), min(y for _, y in m)
    put(c, render(shift(m, -mx, -my), pal), HX + mx, HY + my)


def horse_img(kind, legs, t=0, neck=(0, 0), tail=(False, 0), bard=False):
    pal = dict(HORSES[kind])
    if kind == "dark" and t % 2:
        pal["M"], pal["m"] = pal["m"], pal["M"]
    c = pygame.Surface((60, 40), pygame.SRCALPHA)
    for idx, col in (((0, 2), "h"), ((1, 3), "H")):
        m = {}
        for i in idx:
            m.update(leg_mask(HIPS[i], *legs[i], col))
        place(c, m, pal)
    m = shift(tail_mask(*tail), 0, 0)
    m.update(shift(mask(H_NECK), 16 + neck[0], -9 + neck[1]))
    m.update(mask(H_BARD if bard else H_BODY))
    place(c, m, pal)
    put(c, render(SADDLE, pal), HX + 4, HY - 2)
    return c


DEMON = mask(["W.....W...", "WW...WW...", ".WDDDDW...", "..DDDDD...", ".DDDrDrD..", ".DDDDDDD..", "..DDDDD...",
              ".CAAAAAA..", "CCAAaAAAA.", "CCAAAAAAA.", "CCAAaAAA..", "CC.AAAAA..", "C..AAAAA..", "...LLLLL..",
              "...LL.LL..", "......LL..", "......LLL."])
KNIGHT = mask(["...PP.....", "..PPKK....", "..KKKKK...", ".KKKKKKK..", ".KKKKkkK..", ".KKKKKKK..", "..KKKKK...",
               ".AAAAAAA..", "AAAAAAAAA.", "AABBBBBAA.", "AABBYBBA..", ".BBBBBBB..", ".BBBBBBB..", "..LLLLLL..",
               "..LL..LL..", "......LL..", "......LLL."])
RIDER_PAL = {
    "demon": {"W": ((252, 246, 230), (226, 214, 190), (180, 166, 140)), "D": ((128, 76, 130), (90, 50, 96), (60, 32, 68)),
              "r": (255, 70, 40), "C": ((170, 50, 50), (124, 32, 40), (84, 20, 30)),
              "A": ((90, 78, 112), (58, 50, 78), (38, 32, 54)), "a": (255, 130, 44),
              "L": ((90, 78, 112), (58, 50, 78), (38, 32, 54))},
    "knight": {"P": ((255, 116, 104), (222, 52, 52), (150, 30, 38)), "K": ((236, 242, 250), (176, 186, 202), (112, 120, 144)),
               "k": (30, 26, 36), "A": ((218, 226, 238), (154, 164, 184), (98, 106, 130)),
               "B": ((112, 158, 238), (68, 106, 198), (42, 66, 138)), "Y": (246, 206, 86),
               "L": ((176, 186, 202), (126, 134, 154), (84, 90, 110))},
}
HAND = (7, 9)


def weapon(kind, ang):
    s = pygame.Surface((64, 64), pygame.SRCALPHA)
    cx = cy = 32
    d = (math.cos(ang), -math.sin(ang))
    p = lambda k, side=0: (cx + d[0] * k - d[1] * side, cy + d[1] * k + d[0] * side)
    if kind == "knight":
        pen = [p(16), p(21), p(18, 5)]
        pygame.draw.polygon(s, OUT, pen)
        pygame.draw.polygon(s, (70, 110, 210), [p(17, 0.5), p(20, 0.5), p(18, 3.6)])
        pygame.draw.line(s, OUT, p(-7), p(26), 4)
        pygame.draw.line(s, (154, 102, 58), p(-6), p(21), 2)
        pygame.draw.line(s, (232, 238, 248), p(21), p(25), 2)
        pygame.draw.circle(s, OUT, p(3), 4)
        pygame.draw.circle(s, (170, 180, 198), p(3), 3)
        pygame.draw.circle(s, (236, 242, 250), p(3, -1), 1)
    else:
        pygame.draw.line(s, OUT, p(-4), p(15), 5)
        pygame.draw.line(s, (255, 140, 48), p(2), p(14), 3)
        pygame.draw.line(s, (255, 238, 150), p(3), p(12), 1)
        pygame.draw.line(s, (60, 44, 60), p(-3), p(1), 2)
        pygame.draw.line(s, OUT, p(1, -4), p(1, 4), 4)
        pygame.draw.line(s, (200, 160, 70), p(1, -3), p(1, 3), 2)
    pygame.draw.circle(s, OUT, (cx, cy), 2)
    s.set_at((cx, cy), (200, 200, 210))
    return s


CW, CH, BX, BY, GROUND = 86, 56, 18, 26, 45


def mount(who, h, rider, ang=None, dy=0, rdx=0, rdy=0, ox=0, fx=(), alpha=255):
    c = pygame.Surface((CW, CH), pygame.SRCALPHA)
    c.blit(h, (BX - HX + ox, BY - HY + dy))
    rx, ry = BX + 5 + rdx + ox, BY - 14 + dy + rdy
    put(c, rider, rx, ry)
    if ang is not None:
        c.blit(weapon(who, ang), (rx + HAND[0] - 32, ry + HAND[1] - 32))
    for img, x, y in fx:
        c.blit(img, (x + ox, y))
    if alpha < 255:
        d = pygame.Surface((CW, CH), pygame.SRCALPHA)
        c.set_alpha(alpha)
        d.blit(c, (0, 0))
        return d
    return c


def ground_place(c, img, x):
    r = img.get_bounding_rect()
    c.blit(img.subsurface(r), (x, GROUND - r.h))


def cavalry(who):
    hk = "dark" if who == "demon" else "brown"
    bard = who == "knight"
    rider = render(DEMON if who == "demon" else KNIGHT, RIDER_PAL[who])
    H = lambda legs, t=0, neck=(0, 0), tail=(False, 0): horse_img(hk, legs, t, neck, tail, bard)
    rest = 1.45 if who == "knight" else 1.25
    dust_c = [(176, 164, 150), (130, 120, 112)]
    fire = [(255, 214, 96), (255, 132, 44)]
    a = {}
    breath = (0, 0, 1, 1, 1, 0)
    sway = (0, 1, 1, 0, -1, -1)
    a["Bekleme"] = []
    for i in range(6):
        legs = list(STAND)
        if i in (3, 4):
            legs[3] = PAW
        a["Bekleme"].append(mount(who, H(legs, i, (0, (0, 0, 1, 1, 0, -1)[i]), (False, sway[i])), rider,
                                  rest + (0.04 if breath[i] else 0), dy=breath[i] // 2, rdy=breath[i]))
    a["Dörtnala"] = []
    for i in range(16):
        fx = [(particles(8, 10, 3, dust_c, i), BX - 2, GROUND - 3)] if i in (2, 10) else []
        a["Dörtnala"].append(mount(who, H(gallop(i, 16), i // 2, (1, bob16(i, ph=0.8)), (True, round(math.sin(i / 16 * math.tau)))),
                                   rider, rest - 0.25, dy=bob16(i), rdx=1, rdy=bob16(i, ph=-1.2), fx=fx))
    if who == "knight":
        speed = particles(14, 18, 6, [WHITE, (200, 212, 232)], 3)
        tipx = BX + 5 + HAND[0] + 26
        a["Mızrak Hücumu"] = [
            mount(who, H(STAND), rider, rest),
            mount(who, H([STAND[0], STAND[1], STAND[2], PAW], 1, (0, -1)), rider, 0.9, rdx=-1),
            mount(who, H(gallop(0), 2, (1, 0), (True, 0)), rider, 0.1, dy=1, rdx=1),
            mount(who, H(gallop(2), 3, (1, 1), (True, 1)), rider, 0.0, rdx=2, ox=3, fx=[(speed, BX - 14, BY - 6)]),
            mount(who, H(gallop(4), 4, (1, 0), (True, 0)), rider, 0.0, dy=-1, rdx=3, ox=6,
                  fx=[(speed, BX - 16, BY - 4), (crescent(12, 16, WHITE, 3), tipx - 2, BY - 13),
                      (particles(8, 10, 12, [WHITE, (255, 230, 150)], 5), tipx + 2, BY - 12)]),
            mount(who, H(gallop(6), 5, (1, 1), (True, 1)), rider, 0.05, rdx=2, ox=5,
                  fx=[(crescent(10, 12, (220, 228, 240), 2), tipx - 1, BY - 11)]),
            mount(who, H(STAND), rider, 0.8, ox=2),
        ]
    else:
        swing = BX + 5 + HAND[0] + 4
        a["Alev Kılıç"] = [
            mount(who, H(STAND), rider, rest),
            mount(who, H(STAND, 1, (0, -1)), rider, 2.3, rdx=-1, fx=[(particles(5, 8, 8, fire, 1), BX + 4, BY - 20)]),
            mount(who, H([STAND[0], STAND[1], STAND[2], PAW], 0, (0, -2)), rider, 2.8, rdx=-2, rdy=-1,
                  fx=[(particles(7, 10, 8, fire, 2), BX, BY - 22)]),
            mount(who, H(gallop(2), 1, (1, 0), (True, 0)), rider, -0.2, rdx=2, ox=2,
                  fx=[(crescent(18, 26, (255, 170, 60), 4), swing + 8, BY - 22), (particles(12, 12, 20, fire, 4), swing + 18, BY - 20)]),
            mount(who, H(gallop(4), 0, (1, 1), (True, 1)), rider, -0.8, rdx=2, ox=3,
                  fx=[(crescent(14, 20, (255, 226, 130), 2), swing + 10, BY - 16), (particles(8, 14, 16, fire, 5), swing + 16, BY - 14)]),
            mount(who, H(STAND, 1), rider, 0.7, ox=1),
        ]
    base = a["Bekleme"][0]
    knock = mount(who, H(STAND, 1, (-1, -2), (False, -1)), rider, rest + 0.3, rdx=-2, ox=-2)
    a["Hasar"] = [base, hurt_tint(knock, 0.75), hurt_tint(knock, 0.4), base]
    flung = pygame.transform.rotate(rider, 70)
    lying_r = pygame.transform.rotate(rider, 90)
    wpn_ground = weapon(who, 0.0)
    whole = mount(who, H(STAND, 1, (0, -2), (False, 1)), rider, rest + 0.4)

    def frame(parts, alpha=255):
        c = pygame.Surface((CW, CH), pygame.SRCALPHA)
        for kind, img, x, y in parts:
            if kind == "g":
                ground_place(c, img, x)
            else:
                c.blit(img, (x, y))
        if alpha < 255:
            c.set_alpha(alpha)
            d = pygame.Surface((CW, CH), pygame.SRCALPHA)
            d.blit(c, (0, 0))
            return d
        return c

    rear1 = pygame.transform.rotate(whole, 22)
    rear2 = pygame.transform.rotate(H(STAND, 0, (0, -3), (False, 1)), 34)
    down = H(FOLD, 1, (2, 6), (False, 2))
    dh = BY - HY + 6
    dust = particles(26, 46, 7, dust_c, 6)
    a["Ölüm"] = [
        hurt_tint(base, 0.2),
        frame([("g", rear1, BX - 12, 0)]),
        frame([("g", rear2, BX - 4, 0), ("f", flung, 2, 4), ("f", weapon(who, 2.2), -14, -18)]),
        frame([("f", down, BX - HX, dh), ("g", lying_r, 1, 0), ("f", wpn_ground, -10, GROUND - 34)]),
        frame([("f", down, BX - HX, dh), ("g", lying_r, 1, 0), ("f", wpn_ground, -10, GROUND - 34),
               ("f", dust, BX - 6, GROUND - 7)]),
        frame([("f", down, BX - HX, dh), ("g", lying_r, 1, 0), ("f", wpn_ground, -10, GROUND - 34)], 110),
    ]
    return a



def charge_frames():
    rider = render(KNIGHT, RIDER_PAL["knight"])
    return [mount("knight", horse_img("brown", gallop(i, 16), i // 2, (1, bob16(i, ph=0.8)), (True, round(math.sin(i / 16 * math.tau))), True),
                  rider, 0.0, dy=bob16(i), rdx=2, rdy=bob16(i, ph=-1.2)) for i in range(16)]
ENEMIES = [
    ("Taş Golem", "Kambur kaya gövde, yosun sırt. Ağır yürüyüş, iki elle yer sarsma, ileri yumruk; ölünce çatlayıp moloza döner.",
     lambda: golem("stone")),
    ("Lav Golemi", "Aynı iskelet; bazalt kabuk, lav çatlakları. Yer sarsmada lav dalgası, yumrukta alev izi; ölünce eriyerek lav gölüne döner.",
     lambda: golem("lava")),
    ("Atlı Şeytan", "Alev yeleli kara at + pelerinli boynuzlu iblis. Gerçek dörtnala döngüsü, alev kılıç savurma; ölümde at şahlanır, iblis fırlar.",
     lambda: cavalry("demon")),
    ("Atlı Şövalye (insan)", "Mavi örtülü doru at + tüylü miğferli şövalye, flamalı mızrak. Mızrak hücumu; ölümde at şahlanır, şövalye düşer.",
     lambda: cavalry("knight")),
]
