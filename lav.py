import math
import os
import random

import pygame

from magara import spikes
from tiles import OUT

T, W_ = 32, 960
GY = 13 * T
LAVA = ((255, 241, 234), (255, 214, 107), (240, 138, 42), (226, 56, 38), (148, 2, 6), (102, 12, 16))
ROCK = ((126, 60, 35), (87, 41, 26), (58, 29, 21))
AMBER = ((255, 214, 107), (240, 138, 42), (179, 60, 20))
SEGS = ((47, 124), (136, 206), (274, 437))
VENT, VWARN, VFIRE = 3.6, 2.0, 2.7
JUMP, JV, JG = 2.8, 820, 1500
DRIP, DG = 2.2, 1300
_halo = {}


def halo(r, col):
    k = (r, col)
    if k not in _halo:
        s = pygame.Surface((r * 2, r * 2))
        for i in range(r, 0, -2):
            f = (1 - i / r) ** 2
            pygame.draw.circle(s, tuple(int(c * f) for c in col), (r, r), i)
        _halo[k] = s
    return _halo[k]


def ball():
    s = pygame.Surface((12, 12), pygame.SRCALPHA)
    pygame.draw.circle(s, OUT, (6, 6), 6)
    pygame.draw.circle(s, LAVA[3], (6, 6), 5)
    pygame.draw.circle(s, LAVA[2], (5, 5), 3)
    pygame.draw.rect(s, LAVA[1], (4, 3, 2, 2))
    s.set_at((4, 3), LAVA[0])
    for x, y in ((8, 8), (9, 6), (3, 8)):
        s.set_at((x, y), LAVA[4])
    return pygame.transform.scale_by(s, 2)


def drop():
    s = pygame.Surface((5, 8), pygame.SRCALPHA)
    for y, (a, b) in enumerate(((2, 2), (2, 2), (1, 3), (1, 3), (0, 4), (0, 4), (0, 4), (1, 3))):
        for x in range(a, b + 1):
            s.set_at((x, y), LAVA[2] if x in (a, b) else LAVA[1])
    s.set_at((2, 5), LAVA[0])
    return pygame.transform.scale_by(s, 2)


def grate():
    s = pygame.Surface((16, 4), pygame.SRCALPHA)
    s.fill(OUT)
    pygame.draw.rect(s, ROCK[2], (1, 0, 14, 3))
    for x in range(2, 14, 3):
        pygame.draw.rect(s, OUT, (x, 1, 2, 2))
    return pygame.transform.scale_by(s, 2)


class LavaCave:
    def __init__(s, folder):
        w = sum(b - a for a, b in SEGS)
        s.bw, s.bg = w * 2, []
        for i in range(16):
            img = pygame.image.load(os.path.join(folder, f"lav_magara_{i:02d}.png")).convert()
            st = pygame.Surface((w * 2, 222))
            x = 0
            for a, b in SEGS:
                st.blit(img, (x, 0), (a, 0, b - a, 222))
                x += b - a
            st.blit(pygame.transform.flip(st.subsurface((0, 0, w, 222)).copy(), True, False), (w, 0))
            st.fill((190, 160, 160), special_flags=pygame.BLEND_RGB_MULT)
            s.bg.append(st)
        s.view, s.big = pygame.Surface((481, 222)), pygame.Surface((962, 444))
        rnd = random.Random(12)
        s.stal = [spikes(rnd, ROCK, rnd.randint(2, 4), 8, 22, True, 20) for _ in range(8)]
        s.hot = [spikes(rnd, (LAVA[2], ROCK[0], ROCK[2]), rnd.randint(1, 2), 10, 18, True, 14) for _ in range(4)]
        s.amber = [spikes(rnd, AMBER, rnd.randint(3, 5), 4, 12, False) for _ in range(6)]
        s.ball, s.drop, s.grate = ball(), drop(), grate()
        s.ball_dn = pygame.transform.flip(s.ball, False, True)

    def setup(s, g, deco, n):
        rnd = random.Random(n * 977 + 3)
        s.g, s.deco = g, deco
        grid = g.grid
        s.ceil = [next((ty for ty in range(len(grid)) if grid[ty][tx] != "#"), 1) * T for tx in range(g.lw)]
        s.pits, run = [], None
        for tx in range(g.lw + 1):
            pit = tx < g.lw and grid[GY // T + 2][tx] == "^"
            if pit and run is None:
                run = tx
            elif not pit and run is not None:
                s.pits.append((run, tx - run))
                run = None
        s.pools = deco.get("pools", [])
        s.vents = [(tx * T + 16, i * 1.37 % VENT) for i, tx in enumerate(deco.get("vents", []))]
        s.jumpers = deco.get("jumpers", [])
        s.drips = []
        for i, tx in enumerate(deco.get("drips", [])):
            top = s.ceil[tx]
            gy = next((ty * T for ty in range(top // T, len(grid)) if grid[ty][tx] in "#=c"), GY)
            s.drips.append([tx * T + 16, top, gy, i * 0.83 % DRIP, False])
        s.hang, s.bits = [], []
        for tx in range(3, g.lw - 3):
            r = rnd.random()
            if r < 0.1:
                s.hang.append((tx * T + rnd.randint(0, 12), s.ceil[tx], True, rnd.randrange(4)))
            elif r < 0.42:
                s.hang.append((tx * T + rnd.randint(0, 12), s.ceil[tx], False, rnd.randrange(8)))
        for tx in range(4, g.lw - 4):
            for ty in range(2, len(grid) - 1):
                if grid[ty][tx] == "#" and grid[ty - 1][tx] == " " and rnd.random() < 0.06:
                    s.bits.append((tx * T + rnd.randint(-4, 12), ty * T, rnd.randrange(6)))
        s.falls = [((x + w // 2) * T - 10, s.ceil[x + w // 2], 20) for x, w in s.pools if w >= 5]
        src = [((x + w / 2) * T, GY + 2 * T - 8, w * T) for x, w in s.pits] + [((x + w / 2) * T, GY + 6, w * T) for x, w in s.pools]
        src += [(x, GY, 30) for x, _ in s.vents]
        s.embers = []
        for x, y, w in src:
            for _ in range(5):
                s.embers.append((x + rnd.uniform(-w / 2, w / 2), y, rnd.random(), rnd.uniform(90, 220), rnd.uniform(0.25, 0.6)))
        for _ in range(g.lw // 3):
            s.embers.append((rnd.uniform(0, g.lw * T), GY, rnd.random(), rnd.uniform(140, 320), rnd.uniform(0.12, 0.3)))

    def phase(s, off, t):
        return (t + off) % VENT

    def pillar(s, p):
        if p < VFIRE:
            return 0.0
        e = p - VFIRE
        return 118 * min(1.0, e / 0.12) * (1.0 if e < 0.65 else max(0.0, (VENT - VFIRE - e) / 0.25))

    def jump(s, x, sy, ph, t):
        tl = (t + ph) % JUMP
        air = 2 * JV / JG
        if tl > air:
            return None, tl - air
        return sy - (JV * tl - 0.5 * JG * tl * tl), JV - JG * tl

    def update(s, g, dt):
        t, pb = g.time, g.p.b.rect
        for x, off in s.vents:
            p = s.phase(off, t)
            h = s.pillar(p)
            if h > 10:
                if pb.colliderect(pygame.Rect(x - 14, GY - h, 28, h)):
                    g.hurt_player(18, x)
                if random.random() < 0.5:
                    g.parts.append([x + random.uniform(-10, 10), GY - h * random.uniform(0.4, 1), random.uniform(-60, 60),
                                    -random.uniform(80, 200), 0.5, 0.5, random.choice(LAVA[1:4]), 3, -100])
            elif VWARN < p and random.random() < 0.35:
                g.parts.append([x + random.uniform(-12, 12), GY - 2, random.uniform(-20, 20), -random.uniform(60, 140),
                                0.4, 0.4, random.choice(LAVA[2:4]), 2, 0])
            if p < dt * 1.5 + VFIRE and p >= VFIRE and abs(x - pb.centerx) < 600:
                g.shake = max(g.shake, 3)
                g.ses("dash")
        for x, sy, ph in s.jumpers:
            y, v = s.jump(x, sy, ph, t)
            if y is None:
                if v < dt:
                    for _ in range(10):
                        g.parts.append([x + random.uniform(-10, 10), sy, random.uniform(-90, 90), -random.uniform(120, 300),
                                        0.6, 0.6, random.choice(LAVA[1:4]), 3, 900])
                continue
            if pb.colliderect(pygame.Rect(x - 11, y - 11, 22, 22)):
                g.hurt_player(16, x)
            if random.random() < 0.6:
                g.parts.append([x + random.uniform(-6, 6), y + random.uniform(-6, 6), 0, 0, 0.35, 0.35, random.choice(LAVA[1:4]), 3, 0])
        for d in s.drips:
            x, top, gy, off, _ = d
            tl = (t + off) % DRIP
            if tl < 0.9:
                d[4] = False
                continue
            y = top + 10 + 0.5 * DG * (tl - 0.9) ** 2
            if y >= gy:
                if not d[4]:
                    d[4] = True
                    for _ in range(8):
                        g.parts.append([x + random.uniform(-4, 4), gy - 2, random.uniform(-110, 110), -random.uniform(80, 220),
                                        0.45, 0.45, random.choice(LAVA[1:4]), 3, 900])
                continue
            if pb.colliderect(pygame.Rect(x - 6, y - 8, 12, 16)):
                g.hurt_player(14, x)

    def back(s, surf, ox, oy, t):
        o = (ox * 0.3 / 2) % s.bw
        i = int(o)
        img = s.bg[int(t / 0.09) % 16]
        s.view.blit(img, (-i, 0))
        s.view.blit(img, (s.bw - i, 0))
        pygame.transform.scale(s.view, (962, 444), s.big)
        surf.blit(s.big, (-int((o - i) * 2), -30 - int(oy * 0.2)))
        surf.fill((14, 5, 5), (0, 414 - int(oy * 0.2), W_, 140))
        for x, top, w in s.falls:
            fx = x - ox
            if -60 < fx < W_ + 60:
                s.draw_fall(surf, fx, top - oy, GY - top + 8, w, t)

    def draw_fall(s, surf, x, y, h, w, t):
        pygame.draw.rect(surf, LAVA[4], (x - 2, y, w + 4, h))
        pygame.draw.rect(surf, LAVA[3], (x, y, w, h))
        for i in range(2, w - 2, 4):
            off = (t * (200 + (i * 37) % 70) + i * 53) % 32
            for yy in range(int(-32 + off), h, 32):
                ln = 10 + (i * 7) % 10
                a = max(0, yy)
                pygame.draw.rect(surf, LAVA[2], (x + i, y + a, 4, max(0, min(ln, h - a))))
                if 6 < i < w - 8:
                    pygame.draw.rect(surf, LAVA[1], (x + i, y + a + 2, 2, max(0, min(ln // 2, h - a - 2))))
        for k in range(5):
            a = t * 8 + k * 1.9
            pygame.draw.rect(surf, LAVA[1 + k % 2], (int(x + w / 2 + math.cos(a) * (w / 2 + 5)), int(y + h - 10 - abs(math.sin(a)) * 12), 4, 4))

    def front(s, surf, ox, oy, t):
        for x, top, hot, i in s.hang:
            hx = x - ox
            if -60 < hx < W_ + 60:
                surf.blit(s.hot[i] if hot else s.stal[i], (hx - 12, top - oy - 2))
        for x, y, i in s.bits:
            gx = x - ox
            if -60 < gx < W_ + 60:
                img = s.amber[i]
                surf.blit(img, (gx - 12, y - oy - img.get_height() + 2))
        for x, off in s.vents:
            vx = x - ox
            if -60 < vx < W_ + 60:
                p = s.phase(off, t)
                surf.blit(s.grate, (vx - 16, GY - oy - 4))
                heat = 1.0 if p >= VFIRE else max(0.0, (p - VWARN) / (VFIRE - VWARN))
                if heat > 0:
                    c = LAVA[1] if heat > 0.7 and int(t * 20) % 2 else LAVA[2] if heat > 0.3 else LAVA[3]
                    for k in range(4, 28, 6):
                        surf.fill(c, (vx - 16 + k, GY - oy - 2, 2, 2))
        for x, top, gy, off, _ in s.drips:
            dx = x - ox
            if not -40 < dx < W_ + 40:
                continue
            surf.blit(s.hot[0], (dx - 7, top - oy - 2))
            tl = (t + off) % DRIP
            if tl < 0.9:
                k = tl / 0.9
                img = pygame.transform.scale_by(s.drop, 0.4 + 0.6 * k)
                surf.blit(img, img.get_rect(midtop=(dx, top - oy + 14)))

    def water(s, surf, ox, oy, t):
        for x0, w in s.pools:
            x = x0 * T - ox
            if -20 < x + w * T and x < W_ + 20:
                s.body(surf, x, GY - oy + 6, w * T, T + 20, t, x0)
        for x0, w in s.pits:
            x = x0 * T - ox
            if -20 < x + w * T and x < W_ + 20:
                s.body(surf, x, GY + 2 * T - oy - 10, w * T, 2 * T + 10, t, x0)
        for x, off in s.vents:
            vx = x - ox
            if -60 < vx < W_ + 60:
                h = s.pillar(s.phase(off, t))
                if h > 0:
                    s.flame(surf, vx, GY - oy, h, t, x)
        for x, sy, ph in s.jumpers:
            if not -60 < x - ox < W_ + 60:
                continue
            y, v = s.jump(x, sy, ph, t)
            if y is None:
                continue
            for k in (1, 2, 3):
                ty = y + v * 0.018 * k
                if ty < sy:
                    r = 8 - k * 2
                    surf.fill(LAVA[k], (int(x - ox - r / 2), int(ty - oy - r / 2), r, r))
            img = s.ball if v > 0 else s.ball_dn
            surf.blit(img, img.get_rect(center=(int(x - ox), int(y - oy))))
        for x, top, gy, off, _ in s.drips:
            tl = (t + off) % DRIP
            if tl >= 0.9:
                y = top + 10 + 0.5 * DG * (tl - 0.9) ** 2
                if y < gy:
                    surf.blit(s.drop, s.drop.get_rect(midtop=(int(x - ox), int(y - oy))))

    def body(s, surf, x, y, w, h, t, seed):
        x, y = int(x), int(y)
        for i in range(0, w, 4):
            wave = math.sin((i + seed * 31) / 10 + t * 3) * 2 + math.sin((i + seed * 17) / 4.6 - t * 5)
            top = y + int(wave) // 2 * 2
            surf.fill(LAVA[4], (x + i, top + 18, 4, y + h - top - 18))
            surf.fill(LAVA[3], (x + i, top + 8, 4, 10))
            surf.fill(LAVA[2], (x + i, top + 2, 4, 6))
            surf.fill(LAVA[1], (x + i, top, 4, 2))
            if (i // 4 * 7 + int(t * 6)) % 11 == 0:
                surf.fill(LAVA[0], (x + i, top, 4, 2))
            if (i // 4 + int(t * 3)) % 5 == 0:
                surf.fill(LAVA[2], (x + i, top + 22, 4, 2))
        for k in range(max(1, w // 48)):
            p = (t * 0.9 + k * 0.37 + seed * 0.13) % 1
            bx = x + int((k * 53 + seed * 29) % max(8, w - 8)) // 2 * 2 + 4
            if p < 0.5:
                r = 2 + int(p * 8) // 2 * 2
                surf.fill(LAVA[2], (bx - r, y - r + 2, r * 2, r))
                surf.fill(LAVA[1], (bx - r + 2, y - r + 2, 2, 2))
            elif p < 0.62:
                for dx, dy in ((-6, -4), (6, -4), (-2, -8), (3, -10)):
                    surf.fill(LAVA[1], (bx + dx, y + dy, 2, 2))

    def flame(s, surf, cx, base, h, t, seed):
        for y in range(0, int(h), 4):
            k = y / h
            wob = math.sin(t * 26 + y * 0.22 + seed) * 3 * k
            hw = 14 * (1 - k * 0.6) + math.sin(t * 38 + y * 0.5) * 2
            for col, f in ((LAVA[3], 1.0), (LAVA[2], 0.66), (LAVA[1], 0.36), (LAVA[0], 0.14)):
                ww = int(hw * f) // 2 * 2
                if ww > 0:
                    surf.fill(col, (int(cx + wob - ww) // 2 * 2, int(base - y - 4), ww * 2, 4))
        for j in range(3):
            ly = base - h - 4 - (t * 160 + j * 13) % 22
            lx = cx + math.sin(t * 17 + j * 2.1) * 8
            surf.fill(LAVA[2 + j % 2], (int(lx) // 2 * 2, int(ly), 4, 4))

    def lights(s, light, ox, oy, t):
        for x0, w in s.pools:
            cx = (x0 + w / 2) * T - ox
            if -300 < cx < W_ + 300:
                light(cx, GY - oy, int(w * T * 0.9), (230, 90, 30))
        for x0, w in s.pits:
            cx = (x0 + w / 2) * T - ox
            if -300 < cx < W_ + 300:
                light(cx, GY + T - oy, int(max(130, w * T)), (230, 90, 30))
        for x, top, w in s.falls:
            if -200 < x - ox < W_ + 200:
                for yy in range(int(top), GY, 90):
                    light(x + w / 2 - ox, yy - oy, 110, (200, 70, 20))
        for x, off in s.vents:
            vx = x - ox
            if -200 < vx < W_ + 200:
                p = s.phase(off, t)
                h = s.pillar(p)
                if h > 0:
                    light(vx, GY - h / 2 - oy, int(90 + h), (255, 140, 40))
                elif p > VWARN:
                    light(vx, GY - oy, 70, (200, 50, 20))
                else:
                    light(vx, GY - oy, 40, (120, 30, 10))
        for x, sy, ph in s.jumpers:
            y, v = s.jump(x, sy, ph, t)
            if y is not None and -200 < x - ox < W_ + 200:
                light(x - ox, y - oy, 120, (255, 130, 40))
        for x, y, i in s.bits:
            if -120 < x - ox < W_ + 120:
                light(x - ox, y - oy - 10, 80, (170, 90, 20))
        for x, top, hot, i in s.hang:
            if hot and -120 < x - ox < W_ + 120:
                light(x - ox, top - oy + 16, 60, (150, 50, 10))
        for x, top, gy, off, _ in s.drips:
            if -120 < x - ox < W_ + 120:
                light(x - ox, top - oy + 16, 70, (180, 70, 20))

    def glow(s, surf, ox, oy, t):
        for x0, y0, ph, span, spd in s.embers:
            p = (t * spd + ph) % 1
            x = x0 + math.sin(p * 9 + ph * 6) * 7 - ox
            if not -10 < x < W_ + 10:
                continue
            y = y0 - p * span - oy
            c = LAVA[1] if p < 0.3 else LAVA[2] if p < 0.65 else LAVA[3]
            k = 1 - p
            surf.fill(tuple(int(v * k) for v in c), (int(x), int(y), 2, 2), special_flags=pygame.BLEND_RGB_ADD)
        for x, off in s.vents:
            vx = x - ox
            if -100 < vx < W_ + 100:
                h = s.pillar(s.phase(off, t))
                if h > 0:
                    g = halo(48, (120, 50, 10))
                    for yy in (GY - oy - 20, GY - oy - h * 0.6):
                        surf.blit(g, (vx - 48, yy - 48), special_flags=pygame.BLEND_RGB_ADD)
        for x, sy, ph in s.jumpers:
            y, v = s.jump(x, sy, ph, t)
            if y is not None and -100 < x - ox < W_ + 100:
                surf.blit(halo(28, (120, 50, 10)), (x - ox - 28, y - oy - 28), special_flags=pygame.BLEND_RGB_ADD)
