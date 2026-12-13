import math
import random

import pygame

from tiles import OUT, ST, WOOD, METAL, art

T, W_ = 32, 960
GROUND_Y = 13 * T
AME = ((236, 190, 255), (178, 104, 240), (110, 56, 178))
TEAL = ((210, 255, 245), (96, 232, 214), (34, 150, 150))
ROCK = ((96, 86, 116), (66, 58, 86), (42, 36, 58))
WATER = ((150, 210, 255), (70, 140, 230), (36, 80, 170))
FIRE = ((255, 246, 190), (255, 190, 70), (230, 90, 30))


def spikes(rnd, cols, n, hmin, hmax, down, w=24, h=None):
    h = h or hmax + 2
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    hi, mid, lo = cols
    xs = sorted(rnd.randint(2, w - 6) for _ in range(n))
    for i, x in enumerate(xs):
        bw, ln = rnd.randint(2, 3), rnd.randint(hmin, hmax)
        tip = x + rnd.randint(-1, 1)
        if down:
            pts = [(x - bw, 0), (x + bw, 0), (tip, ln)]
        else:
            pts = [(x - bw, h - 1), (x + bw, h - 1), (tip, h - 1 - ln)]
        pygame.draw.polygon(s, mid, pts)
        pygame.draw.polygon(s, OUT, pts, 1)
        pygame.draw.line(s, hi, (x - bw + 1, pts[0][1]), (tip, pts[2][1] + (-2 if down else 2)))
        pygame.draw.line(s, lo, (x + bw - 1, pts[1][1]), (tip, pts[2][1] + (-2 if down else 2)))
    return pygame.transform.scale_by(s, 2)


def make_cart():
    p = {"K": OUT, "H": METAL[0], "M": METAL[1], "L": METAL[2], "W": WOOD[0], "w": WOOD[1], "d": WOOD[2],
         "o": (70, 64, 84), "t": TEAL[1], "a": AME[1]}
    return art(["...ooto..oaoo...", "..oooooootooooo.", ".KKKKKKKKKKKKKK.", "KHHHHHHHHHHHHHHK", "KMWWWMWWWWMWWWMK",
                "KMWwwMwwwwMwwdMK", "KMwddMdwwdMwddMK", "KLLLLLLLLLLLLLLK", ".KKKKKKKKKKKKKK.", "..KHMK....KHMK..",
                "..KMLK....KMLK..", "...KK......KK..."], p)


def make_torch():
    p = {"K": OUT, "W": WOOD[0], "w": WOOD[1], "M": METAL[1], "L": METAL[2]}
    base = art(["KMMMMK", ".KWwK.", ".KWwK.", ".KWwK.", "..Kw..", "..KK.."], p)
    flames = []
    for f in range(3):
        fl = pygame.Surface((6, 7), pygame.SRCALPHA)
        sway = (0, 1, -1)[f]
        pygame.draw.polygon(fl, FIRE[2], [(0, 6), (5, 6), (3 + sway, 0)])
        pygame.draw.polygon(fl, FIRE[1], [(1, 6), (4, 6), (3 + sway, 2)])
        fl.set_at((2, 5), FIRE[0])
        fl.set_at((3, 5), FIRE[0])
        flames.append(pygame.transform.scale_by(fl, 2))
    return base, flames


def make_lantern():
    p = {"K": OUT, "M": METAL[1], "L": METAL[2], "Y": FIRE[0], "y": FIRE[1]}
    return art(["..KK..", ".KMMK.", "KMKKMK", "KYyyYK", "KyYYyK", "KYyyYK", "KMKKMK", ".KLLK."], p)


def make_chest_glint():
    s = pygame.Surface((5, 5), pygame.SRCALPHA)
    for x, y in ((2, 0), (2, 1), (0, 2), (1, 2), (3, 2), (4, 2), (2, 3), (2, 4)):
        s.set_at((x, y), (255, 255, 230))
    s.set_at((2, 2), (255, 255, 255))
    return pygame.transform.scale_by(s, 2)


def shaft_surface(w0, w1, h):
    s = pygame.Surface((w1 + 140, h))
    for y in range(0, h, 2):
        k = y / h
        cx = 20 + k * 120
        hw = (w0 + (w1 - w0) * k) / 2
        a = (1 - int(k * 6) / 6 * 0.7)
        pygame.draw.line(s, (int(16 * a), int(18 * a), int(30 * a)), (cx - hw, y), (cx + hw, y), 2)
        pygame.draw.line(s, (int(30 * a), int(32 * a), int(48 * a)), (cx - hw * 0.35, y), (cx + hw * 0.35, y), 2)
    return s


class Cave:
    def __init__(s):
        rnd = random.Random(5)
        s.ame = [spikes(rnd, AME, rnd.randint(3, 5), 5, 13, True) for _ in range(6)]
        s.teal = [spikes(rnd, TEAL, rnd.randint(3, 5), 4, 11, False) for _ in range(6)]
        s.stal = [spikes(rnd, ROCK, rnd.randint(2, 4), 8, 22, True, 20) for _ in range(8)]
        s.trap_stal = spikes(random.Random(9), ((150, 140, 170), ROCK[0], ROCK[2]), 1, 20, 20, True, 12)
        s.cart = make_cart()
        s.torch, s.flames = make_torch()
        s.lantern = make_lantern()
        s.glint = make_chest_glint()
        s.shafts = {}

    def setup(s, g, deco, n):
        rnd = random.Random(n * 131 + 7)
        s.g, s.deco = g, deco
        s.ceil = [next((ty for ty in range(len(g.grid)) if g.grid[ty][tx] != "#"), 1) * T for tx in range(g.lw)]
        s.hang, s.ground_bits, s.torches, s.motes = [], [], [], []
        s.shaft_x, s.falls = [], []
        if deco.get("room"):
            return
        stal_x = {x for x in deco["stals"]}
        for tx in range(3, g.lw - 3):
            if tx in stal_x:
                continue
            r = rnd.random()
            if r < 0.16:
                s.hang.append((tx * T + rnd.randint(0, 12), s.ceil[tx], "ame", rnd.randrange(6)))
            elif r < 0.5:
                s.hang.append((tx * T + rnd.randint(0, 12), s.ceil[tx], "stal", rnd.randrange(8)))
        for tx in range(4, g.lw - 4):
            for ty in range(2, len(g.grid) - 1):
                if g.grid[ty][tx] == "#" and g.grid[ty - 1][tx] == " " and rnd.random() < 0.07:
                    s.ground_bits.append((tx * T + rnd.randint(-4, 12), ty * T, rnd.randrange(6)))
        last = -99
        for tx in range(8, g.lw - 8):
            if tx - last > 14 and rnd.random() < 0.12:
                gy = next((ty for ty in range(3, len(g.grid)) if g.grid[ty][tx] != " "), None)
                if gy and g.grid[gy][tx] == "#":
                    s.torches.append((tx * T + 16, gy * T - 86))
                    last = tx
        s.shaft_x, tx = [], 6 + rnd.randint(0, 20)
        while tx < g.lw - 10:
            s.shaft_x.append(tx * T + rnd.randint(0, T))
            tx += rnd.randint(18, 46)
        s.motes = [[rnd.random(), rnd.random(), rnd.uniform(0, 6.3)] for _ in range(14)]
        s.falls = [(x * T + T * w // 2 - 14, s.ceil[x + w // 2], 28) for x, w in deco["pools"]]

    def back(s, surf, ox, oy, t):
        for x, top, w in s.falls:
            fx = x - ox
            if -60 < fx < W_ + 60:
                s.draw_fall(surf, fx, top - oy, GROUND_Y - top + 6, w, t)
        for x0, w, row in s.deco["scaffolds"]:
            x, y = x0 * T - ox, row * T - oy
            if -260 < x < W_ + 60:
                for px in (x + 6, x + w * T - 18):
                    pygame.draw.rect(surf, OUT, (px - 2, y, 16, GROUND_Y - row * T + 2))
                    pygame.draw.rect(surf, WOOD[1], (px, y, 12, GROUND_Y - row * T))
                    pygame.draw.rect(surf, WOOD[0], (px, y, 4, GROUND_Y - row * T))
                    pygame.draw.rect(surf, WOOD[2], (px + 10, y, 2, GROUND_Y - row * T))
                for a in ((x + 18, y + 12), (x + w * T - 18, y + 12)):
                    pygame.draw.line(surf, OUT, a, (x + w * T // 2, y + 70), 6)
                    pygame.draw.line(surf, WOOD[2], a, (x + w * T // 2, y + 70), 3)
                lx = x + w * T // 2 - 6
                sw = math.sin(t * 2 + x0) * 3
                pygame.draw.line(surf, OUT, (lx + 6, y + T), (lx + 6 + sw, y + T + 22), 2)
                surf.blit(s.lantern, (lx + sw, y + T + 22))
        for x, y in s.torches:
            tx = x - ox
            if -40 < tx < W_ + 40:
                surf.blit(s.torch, (tx - 6, y - oy + 12))
                surf.blit(s.flames[int(t * 10 + x) % 3], (tx - 6, y - oy - 2))

    def draw_fall(s, surf, x, y, h, w, t):
        pygame.draw.rect(surf, OUT, (x - 2, y, w + 4, h))
        pygame.draw.rect(surf, WATER[2], (x, y, w, h))
        for i in range(0, w, 4):
            off = (t * (260 + (i * 37) % 90) + i * 53) % 48
            col = WATER[1] if (i // 4) % 2 else WATER[0]
            for yy in range(int(-48 + off), h, 48):
                ln = 14 + (i * 7) % 12
                pygame.draw.rect(surf, col, (x + i, y + max(0, yy), 2 if col == WATER[0] else 4, max(0, min(ln, h - max(0, yy)))))
        for k in range(6):
            a = t * 9 + k * 1.7
            r = 4 + (k % 3) * 2
            pygame.draw.circle(surf, WATER[0], (int(x + w / 2 + math.cos(a) * (w / 2 + 6)), int(y + h - 8 - abs(math.sin(a)) * 12)), r // 2 + 1)

    def front(s, surf, ox, oy, t):
        g = s.g
        for x, top, kind, i in s.hang:
            hx = x - ox
            if -60 < hx < W_ + 60:
                surf.blit(s.ame[i] if kind == "ame" else s.stal[i], (hx - 12, top - oy - 2))
        for x, y, i in s.ground_bits:
            gx = x - ox
            if -60 < gx < W_ + 60:
                img = s.teal[i]
                surf.blit(img, (gx - 12, y - oy - img.get_height() + 2))
        for st in g.stals:
            if st[3]:
                continue
            jit = random.randint(-2, 2) if st[2] > 0 else 0
            surf.blit(s.trap_stal, (st[0] - ox - 12 + jit, st[1] - oy - 2))
        for x0, x1, cx, d in g.carts:
            a, b = x0 - ox, x1 - ox
            if b < -40 or a > W_ + 40:
                continue
            y = GROUND_Y - oy
            pygame.draw.line(surf, OUT, (a, y - 3), (b, y - 3), 4)
            pygame.draw.line(surf, METAL[1], (a, y - 4), (b, y - 4), 2)
            for k in range(int(a) - int(a) % 16, int(b), 16):
                pygame.draw.rect(surf, WOOD[2], (k, y - 2, 8, 3))
            for e in (a, b):
                pygame.draw.rect(surf, OUT, (e - 6, y - 18, 12, 18))
                pygame.draw.rect(surf, (200, 60, 50), (e - 4, y - 16, 8, 14))
                pygame.draw.rect(surf, (250, 240, 220), (e - 4, y - 11, 8, 3))
            img = s.cart if d > 0 else pygame.transform.flip(s.cart, True, False)
            bob = 2 if int(t * 14) % 2 else 0
            surf.blit(img, (cx - ox - 16, y - 24 - bob))

    def water(s, surf, ox, oy, t):
        for x0, w in s.deco["pools"]:
            x, y = x0 * T - ox, GROUND_Y - oy
            if x > W_ + 20 or x + w * T < -20:
                continue
            body = pygame.Surface((w * T, T), pygame.SRCALPHA)
            body.fill((50, 110, 210, 120))
            for i in range(0, w * T, 4):
                wy = int(3 + math.sin(t * 4 + i * 0.12) * 2)
                pygame.draw.rect(body, (*WATER[0], 210), (i, wy, 4, 2))
                pygame.draw.rect(body, (*WATER[1], 140), (i, wy + 2, 4, 2))
            for k in range(4):
                bx = (k * 47 + t * 20) % (w * T)
                by = T - (t * 18 + k * 9) % T
                body.set_at((int(bx), int(by)), (210, 240, 255, 200))
            surf.blit(body, (x, y))

    def lights(s, light, ox, oy, t):
        for x, top, kind, i in s.hang:
            if kind == "ame" and -120 < x - ox < W_ + 120:
                light(x - ox, top - oy + 14, 90, (120, 60, 170))
        for x, y, i in s.ground_bits:
            if -120 < x - ox < W_ + 120:
                light(x - ox, y - oy - 10, 80, (30, 130, 130))
        for x, y in s.torches:
            if -200 < x - ox < W_ + 200:
                k = 0.9 + 0.1 * math.sin(t * 11 + x)
                light(x - ox, y - oy, int(150 * k), (210, 130, 50))
        for x0, w, row in s.deco["scaffolds"]:
            lx = x0 * T + w * T // 2 - ox
            if -200 < lx < W_ + 200:
                light(lx, row * T + T + 30 - oy, 160, (220, 160, 70))
        for x, top, w in s.falls:
            if -200 < x - ox < W_ + 200:
                for yy in range(int(top), GROUND_Y, 90):
                    light(x + w / 2 - ox, yy - oy, 110, (40, 80, 150))
                light(x + w / 2 - ox, GROUND_Y - oy, 150, (50, 100, 170))
        for sx in s.shaft_x:
            if -300 < sx - ox < W_ + 300:
                light(sx + 120 - ox, GROUND_Y - oy - 20, 150, (90, 100, 150))

    def glow(s, surf, ox, oy, t):
        for sx in s.shaft_x:
            x = sx - ox
            if not -320 < x < W_ + 40:
                continue
            top = s.ceil[min(len(s.ceil) - 1, int(sx) // T)]
            h = GROUND_Y - top
            if h not in s.shafts:
                s.shafts[h] = shaft_surface(26, 90, h)
            surf.blit(s.shafts[h], (x - 20, top - oy), special_flags=pygame.BLEND_RGB_ADD)
            for fx, fy, ph in s.motes:
                k = (fy + t * 0.05) % 1
                mx = x + k * 120 + (fx - 0.5) * (26 + 64 * k) + math.sin(t + ph) * 4
                my = top - oy + k * h
                a = int(120 + 120 * math.sin(t * 3 + ph))
                if a > 60:
                    surf.fill((a, a, min(255, a + 30)), (int(mx), int(my), 2, 2), special_flags=pygame.BLEND_RGB_ADD)
        for x, y, i in s.ground_bits:
            gx = x - ox
            if -60 < gx < W_ + 60 and int(t * 2 + x) % 7 == 0:
                surf.blit(s.glint, (gx - 4 + (x * 3) % 10, y - oy - 22), special_flags=pygame.BLEND_RGB_ADD)
