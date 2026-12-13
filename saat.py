import math
import os
import random

import pygame

from magara import spikes
from tiles import GOLD, NMORT, NST, OUT, brick

T, W, H = 32, 960, 540
F = 13 * T
OY = F - 444
ICE = ((225, 245, 255), (130, 200, 250), (60, 110, 200))
STONE = ((92, 104, 150), (66, 76, 118), (44, 50, 84))
NAVY = ((52, 68, 140), (34, 46, 104), (22, 28, 66))
ROOM = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "chronos", "oda.png")
RUNES = (["..X..", ".X.X.", "X...X", ".X.X.", "..X.."], ["XXXXX", "X...X", ".X.X.", "..X..", "XXXXX"],
         ["X...X", ".X.X.", "..X..", ".X.X.", "X...X"], [".XXX.", "X.X.X", "XXXXX", "X.X.X", ".XXX."])


def up(s):
    return pygame.transform.scale_by(s, 2)


def rune(rows, col):
    s = pygame.Surface((5, 5))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c == "X":
                s.set_at((x, y), col)
    return up(s)


def banner():
    s = pygame.Surface((18, 62), pygame.SRCALPHA)
    pygame.draw.rect(s, OUT, (0, 0, 18, 4))
    pygame.draw.rect(s, GOLD[1], (1, 1, 16, 2))
    pygame.draw.polygon(s, OUT, [(1, 3), (16, 3), (16, 61), (9, 54), (1, 61)])
    pygame.draw.polygon(s, NAVY[1], [(2, 4), (15, 4), (15, 58), (9, 52), (2, 58)])
    pygame.draw.line(s, NAVY[0], (3, 4), (3, 57))
    pygame.draw.line(s, NAVY[2], (14, 4), (14, 57))
    for y in (6, 48):
        pygame.draw.line(s, GOLD[1], (3, y), (14, y))
    pygame.draw.polygon(s, GOLD[0], [(5, 18), (12, 18), (9, 26)])
    pygame.draw.polygon(s, GOLD[1], [(5, 34), (12, 34), (9, 26)])
    pygame.draw.line(s, GOLD[2], (4, 17), (13, 17))
    pygame.draw.line(s, GOLD[2], (4, 35), (13, 35))
    return up(s)


def sconce():
    s = pygame.Surface((10, 10), pygame.SRCALPHA)
    pygame.draw.polygon(s, OUT, [(0, 2), (9, 2), (7, 7), (2, 7)])
    pygame.draw.polygon(s, GOLD[1], [(1, 3), (8, 3), (6, 6), (3, 6)])
    pygame.draw.line(s, GOLD[0], (1, 3), (8, 3))
    pygame.draw.rect(s, OUT, (4, 7, 2, 3))
    return up(s)


class ClockRoom:
    def __init__(s, g, gate, lw, ex):
        s.gate, s.lw, s.ex = gate, lw, ex
        s.a0, s.a1 = (gate + 1) * T, ex * T
        s.cx = (s.a0 + s.a1) // 2
        s.ct = s.rt = 0.0
        rnd = random.Random(55)
        s.ice = [spikes(rnd, ICE, rnd.randint(2, 4), 6, 16, True) for _ in range(6)]
        s.flame = [spikes(rnd, ICE, 3, 6, 11, False, 14) for _ in range(3)]
        s.runes = [rune(r, (255, 200, 90) if i % 2 else (110, 170, 255)) for i, r in enumerate(RUNES)]
        s.sconces = list(range(5 * T, gate * T - T, 7 * T)) + list(range((ex + 3) * T, (lw - 3) * T, 5 * T))
        s.static = s.build()
        s.orbs = [[rnd.uniform(s.a0 + 40, s.a1 - 40), rnd.uniform(140, F - 60), rnd.uniform(0, 6.3), rnd.uniform(4, 7)] for _ in range(8)]
        s.pillars = (s.a0 + 226, s.a0 + 740)

    def build(s):
        surf = pygame.Surface((s.lw * T, 17 * T))
        for y in range(0, 17 * T, T):
            for x in list(range(0, s.a0, T)) + list(range((s.ex + 1) * T, s.lw * T, T)):
                b = up(brick(x // T * 5 + y // T * 3 + 1, NST, NMORT))
                b.fill((70, 76, 100), special_flags=pygame.BLEND_RGB_MULT)
                surf.blit(b, (x, y))
        room = up(pygame.image.load(ROOM).convert())
        surf.fill(room.get_at((10, room.get_height() - 1)), (s.a0, 0, (s.ex + 1) * T - s.a0, 17 * T))
        surf.blit(room, (s.a0, OY))
        ban = banner()
        for bx in range(10 * T, s.gate * T - 2 * T, 14 * T):
            surf.blit(ban, (bx, 6 * T + 4))
        for x in range(2 * T, s.gate * T, 3 * T + 8):
            if (x // 40) % 3 == 0:
                surf.blit(s.ice[(x // 7) % 6], (x, 6 * T - 2))
        gx = s.gate * T
        for side in (-14, T + 2):
            pygame.draw.rect(surf, OUT, (gx + side - 2, 6 * T, 16, F - 6 * T))
            pygame.draw.rect(surf, STONE[1], (gx + side, 6 * T, 12, F - 6 * T))
            pygame.draw.rect(surf, STONE[0], (gx + side, 6 * T, 3, F - 6 * T))
        sc = sconce()
        for x in s.sconces:
            surf.blit(sc, (x - 10, 10 * T))
        return surf

    def update(s, dt, g):
        s.rt += dt
        if g.timestop <= 0:
            s.ct += dt * (4 if g.boss and g.boss.rage > 1 else 1)
        for o in s.orbs:
            o[1] -= 14 * dt
            if o[1] < 60:
                o[1] = F - 30

    def hands(s, surf, cx, cy):
        h = pygame.Surface((80, 80), pygame.SRCALPHA)
        c = 40
        for ang, ln, w, col in ((s.ct * 0.08, 20, 3, (230, 150, 50)), (s.ct * 0.9, 33, 2, (255, 110, 60) if s.rage else (250, 190, 80))):
            a = ang - math.pi / 2
            e = (c + math.cos(a) * ln, c + math.sin(a) * ln)
            pygame.draw.line(h, OUT, (c, c), e, w + 2)
            pygame.draw.line(h, col, (c, c), e, w)
        pygame.draw.circle(h, OUT, (c, c), 4)
        pygame.draw.circle(h, (255, 220, 110), (c, c), 3)
        surf.blit(up(h), (cx - 80, cy - 80))

    def back(s, surf, ox, oy, gate_open, rage=False, door=0.0):
        s.rage = rage
        surf.blit(s.static, (-ox, -oy))
        ex, oy = int(s.ex * T - ox), int(oy)
        if -40 < ex < W + 40:
            pygame.draw.rect(surf, (10, 12, 24), (ex, 6 * T - oy, T, F - 6 * T))
            if door < 1:
                top, hgt = 6 * T - oy, F - 6 * T - int(door * (F - 6 * T))
                for i in range(4):
                    pygame.draw.rect(surf, OUT, (ex + 1 + i * 8, top, 6, hgt))
                    pygame.draw.rect(surf, (130, 140, 170), (ex + 2 + i * 8, top, 4, hgt - 2))
                    pygame.draw.polygon(surf, (130, 140, 170), [(ex + 2 + i * 8, top + hgt - 2), (ex + 6 + i * 8, top + hgt - 2), (ex + 4 + i * 8, top + hgt + 4)])
                for yy in range(top + 20, top + hgt - 8, 44):
                    pygame.draw.rect(surf, OUT, (ex, yy, T, 6))
                    pygame.draw.rect(surf, (96, 104, 136), (ex + 1, yy + 1, T - 2, 4))
            pygame.draw.rect(surf, OUT, (ex - 4, 6 * T - 8 - oy, T + 8, 10))
            pygame.draw.rect(surf, STONE[1], (ex - 3, 6 * T - 7 - oy, T + 6, 8))
        cx = s.a0 + 480 - ox
        if -300 < cx < W + 300:
            s.hands(surf, cx, 210 + OY - oy)
        for o in s.orbs:
            x, y = o[0] - ox + math.sin(s.rt + o[2]) * 10, o[1] - oy
            if -20 < x < W + 20:
                pygame.draw.circle(surf, (150, 200, 255), (int(x), int(y)), int(o[3]), 1)
        gx = s.gate * T - ox
        if gate_open and -40 < gx < W + 40:
            for i in range(4):
                pygame.draw.rect(surf, OUT, (gx + 1 + i * 8, 6 * T - oy, 6, 44))
                pygame.draw.rect(surf, (130, 140, 170), (gx + 2 + i * 8, 6 * T - oy, 4, 42))
            pygame.draw.rect(surf, OUT, (gx, 6 * T + 40 - oy, T, 6))
        for x in s.sconces:
            sx = x - ox
            if -40 < sx < W + 40:
                surf.blit(s.flame[int(s.rt * 8 + x) % 3], (sx - 14, 10 * T - 32 - oy))

    def lights(s, light, ox, oy):
        cx = s.cx - ox
        if -400 < cx < W + 400:
            light(cx, 208 + OY - oy, 320, (120, 100, 60))
            light(cx, F - 70 - oy, 200, (60, 90, 200))
        for px in s.pillars:
            k = 0.9 + 0.1 * math.sin(s.rt * 9 + px)
            light(px - ox, 216 + OY - oy, int(170 * k), (60, 110, 230))
        for x in s.sconces:
            if -200 < x - ox < W + 200:
                light(x - ox, 10 * T - 20 - oy, 140, (60, 100, 220))

    def glow(s, surf, ox, oy):
        for x in list(range(4 * T, s.gate * T, 3 * T)) + list(range((s.ex + 2) * T, (s.lw - 1) * T, 3 * T)):
            surf.blit(s.runes[(x // 96) % 4], (x - ox, F + 6 - oy), special_flags=pygame.BLEND_RGB_ADD)
        cx = s.cx - ox
        if -400 < cx < W + 400:
            a = 0.5 + 0.5 * math.sin(s.rt * 2)
            ring = pygame.Surface((240, 120))
            for i, rr in enumerate((70, 92, 112)):
                st = s.rt * (0.8 if i % 2 else -0.6) + i
                for j in range(3):
                    pygame.draw.arc(ring, (10, 25, int(40 + 40 * a)), (120 - rr, 60 - rr * 0.3, rr * 2, rr * 0.6), st + j * 2.1, st + j * 2.1 + 1.2, 2)
            surf.blit(ring, (cx - 120, F - 60 - oy), special_flags=pygame.BLEND_RGB_ADD)
