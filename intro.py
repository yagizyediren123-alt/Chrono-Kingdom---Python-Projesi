import math
import os
import random

import pygame

from tiles import GOLD, brick

W, H = 960, 540
FLOOR = 330
WADE_X, PRIN_X, PED_X = 400, 580, 770
TORCHES = (150, 470, 870)

LINES = [
    ("Prenses", "Wade... sonunda geldin."),
    ("Prenses", "Bu gece büyük bir güç kaleye girdi ve Krallığın Kalbi'ni çaldı."),
    ("Prenses", "Kalp olmadan krallık karanlığa gömülecek. Zaman bile durmaya başladı."),
    ("Wade", "Onu kim aldı, Prensesim?"),
    ("Prenses", "İzleri Nightfall Mağarası'na gidiyor. Kalbi geri getir, Wade."),
    ("Wade", "Söz veriyorum. Krallığın Kalbi'ni geri alacağım."),
]


def asset_image(name):
    return pygame.image.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", name)).convert_alpha()


def glow(r, col):
    s = pygame.Surface((r * 2, r * 2))
    for i in range(r, 0, -2):
        k = (1 - i / r) ** 1.6
        pygame.draw.circle(s, tuple(int(c * k) for c in col), (r, r), i)
    return s


def wrap(f, txt, width=W - 120):
    lines, cur = [], ""
    for w in txt.split():
        cand = (cur + " " + w).strip()
        if f.render(cand, True, (255, 255, 255)).get_width() > width and cur:
            lines.append(cur)
            cur = w
        else:
            cur = cand
    return lines + [cur]


def dialog_box(g, surf, name, rows, n, total, t, col, left):
    box = pygame.Rect(30, H - 168, W - 60, 124)
    bg = pygame.Surface(box.size, pygame.SRCALPHA)
    bg.fill((14, 12, 24, 230))
    surf.blit(bg, box)
    pygame.draw.rect(surf, (24, 16, 20), box.inflate(6, 6), 3)
    pygame.draw.rect(surf, GOLD[1], box, 3)
    pygame.draw.rect(surf, GOLD[2], box.inflate(-8, -8), 1)
    for cx, cy in (box.topleft, box.topright, box.bottomleft, box.bottomright):
        pygame.draw.rect(surf, GOLD[0], (cx - 5, cy - 5, 10, 10))
    tag = g.f_m.render(name, True, col)
    tx = box.x + 24 if left else box.right - tag.get_width() - 24
    pygame.draw.rect(surf, (14, 12, 24), (tx - 10, box.y - 16, tag.get_width() + 20, tag.get_height() + 8))
    pygame.draw.rect(surf, GOLD[1], (tx - 10, box.y - 16, tag.get_width() + 20, tag.get_height() + 8), 2)
    surf.blit(tag, (tx, box.y - 12))
    rest, y = int(n), box.y + 30
    for ln in rows:
        part = ln[:max(0, rest)]
        rest -= len(ln) + 1
        if part:
            surf.blit(g.f_m.render(part, True, (240, 232, 220)), (box.x + 30, y))
        y += 30
    if n >= total and int(t * 3) % 2:
        x, yy = box.right - 30, box.bottom - 22
        pygame.draw.polygon(surf, GOLD[0], [(x - 7, yy - 5), (x + 7, yy - 5), (x, yy + 3)])

class Intro:
    def __init__(s, g):
        s.g, s.t, s.phase, s.pt = g, 0.0, "in", 0.0
        s.wx, s.wface, s.line, s.n = -60.0, 1, 0, 0.0
        s.room = s.build_room()
        s.prin = {k: [pygame.transform.scale_by(asset_image(f"canli/prenses_{k}_{i}.png"), 2) for i in range(1, n + 1)]
                  for k, n in (("idle", 4), ("talk", 5))}
        s.heart = pygame.transform.scale_by(asset_image("kalp.png"), 3)
        s.g_torch, s.g_moon, s.g_heart = glow(170, (255, 170, 90)), glow(150, (90, 120, 200)), glow(90, (200, 40, 60))
        s.light = pygame.Surface((W, H))
        s.motes = [[random.uniform(0, W), random.uniform(60, FLOOR), random.uniform(0, 6)] for _ in range(40)]
        s.wrapped = [wrap(g.f_m, txt) for _, txt in LINES]

    def build_room(s):
        r = pygame.Surface((W, H))
        for y in range(0, FLOOR, 32):
            for x in range(0, W, 32):
                b = pygame.transform.scale_by(brick(x // 32 * 7 + y // 32 * 3), 2)
                b.fill((150, 140, 170), special_flags=pygame.BLEND_RGB_MULT)
                r.blit(b, (x, y))
        for x in (60, 330, 640, 910):
            pygame.draw.rect(r, (52, 46, 66), (x - 22, 0, 44, FLOOR))
            pygame.draw.rect(r, (78, 70, 96), (x - 22, 0, 6, FLOOR))
            pygame.draw.rect(r, (30, 26, 40), (x + 16, 0, 6, FLOOR))
            for y in (FLOOR - 30, 40):
                pygame.draw.rect(r, (96, 88, 116), (x - 28, y, 56, 14))
                pygame.draw.rect(r, (24, 16, 20), (x - 28, y, 56, 14), 2)
        for x in (195, 785):
            win = pygame.Rect(x - 50, 50, 100, 160)
            pygame.draw.rect(r, (24, 16, 20), win.inflate(16, 16), border_top_left_radius=58, border_top_right_radius=58)
            pygame.draw.rect(r, (20, 26, 58), win, border_top_left_radius=50, border_top_right_radius=50)
            for i in range(18):
                rnd = random.Random(i + x)
                r.set_at((win.x + rnd.randint(6, 94), win.y + rnd.randint(20, 180)), (200, 210, 255))
            pygame.draw.circle(r, (220, 230, 255), (x + 18, 96), 18)
            pygame.draw.circle(r, (20, 26, 58), (x + 26, 90), 15)
            pygame.draw.line(r, (24, 16, 20), (x, 50), (x, 210), 6)
            pygame.draw.line(r, (24, 16, 20), (x - 50, 130), (x + 50, 130), 6)
            pygame.draw.rect(r, (96, 88, 116), (x - 62, 210, 124, 12))
        for x in (330, 640):
            pygame.draw.rect(r, (24, 16, 20), (x - 34, 70, 68, 150))
            pygame.draw.rect(r, (150, 28, 40), (x - 30, 72, 60, 140))
            pygame.draw.polygon(r, (150, 28, 40), [(x - 30, 212), (x + 30, 212), (x, 242)])
            pygame.draw.rect(r, GOLD[1], (x - 30, 72, 60, 6))
            pygame.draw.rect(r, GOLD[1], (x - 30, 72, 4, 140))
            pygame.draw.rect(r, GOLD[1], (x + 26, 72, 4, 140))
            pygame.draw.circle(r, GOLD[0], (x, 140), 14, 3)
            pygame.draw.line(r, GOLD[0], (x, 126), (x, 154), 3)
        for y in range(FLOOR, H, 32):
            for x in range(0, W, 32):
                b = pygame.transform.scale_by(brick(x // 32 * 5 + y // 32 + 11), 2)
                b.fill((120, 110, 130), special_flags=pygame.BLEND_RGB_MULT)
                r.blit(b, (x, y))
        pygame.draw.rect(r, (24, 16, 20), (0, FLOOR, W, 4))
        pygame.draw.rect(r, (120, 24, 36), (90, FLOOR + 4, W - 180, 18))
        pygame.draw.rect(r, (170, 40, 50), (90, FLOOR + 4, W - 180, 4))
        pygame.draw.rect(r, GOLD[1], (90, FLOOR + 22, W - 180, 3))
        px = PED_X
        pygame.draw.rect(r, (24, 16, 20), (px - 38, FLOOR - 16, 76, 18))
        pygame.draw.rect(r, (96, 88, 116), (px - 36, FLOOR - 14, 72, 14))
        pygame.draw.rect(r, (24, 16, 20), (px - 24, FLOOR - 76, 48, 62))
        pygame.draw.rect(r, (80, 74, 98), (px - 22, FLOOR - 74, 44, 60))
        pygame.draw.rect(r, (112, 106, 128), (px - 22, FLOOR - 74, 6, 60))
        pygame.draw.rect(r, (24, 16, 20), (px - 34, FLOOR - 92, 68, 18))
        pygame.draw.rect(r, (112, 106, 128), (px - 32, FLOOR - 90, 64, 14))
        pygame.draw.rect(r, GOLD[1], (px - 32, FLOOR - 78, 64, 3))
        for x in TORCHES:
            pygame.draw.rect(r, (24, 16, 20), (x - 6, 178, 12, 34))
            pygame.draw.rect(r, (124, 80, 46), (x - 4, 180, 8, 30))
            pygame.draw.rect(r, (24, 16, 20), (x - 12, 170, 24, 10))
            pygame.draw.rect(r, (160, 166, 186), (x - 10, 172, 20, 6))
        return r


    def go(s, ph):
        s.phase, s.pt = ph, 0.0

    def finish(s):
        g = s.g
        g.state = "play"
        g.say("Bölüm 1 - Nightfall Mağarası", 3.0)

    def advance(s):
        s.g.ses("tick")
        if s.phase == "in":
            s.wx = WADE_X
            s.go("talk")
        elif s.phase == "talk":
            if s.n < len(LINES[s.line][1]):
                s.n = len(LINES[s.line][1])
            elif s.line + 1 < len(LINES):
                s.line, s.n = s.line + 1, 0.0
            else:
                s.wface = -1
                s.go("out")
        elif s.phase == "card" and s.pt > 0.6:
            s.finish()

    def handle(s, ev):
        if ev.type == pygame.KEYDOWN:
            if ev.key == pygame.K_ESCAPE:
                s.finish()
            elif ev.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_e):
                s.advance()
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            s.advance()

    def update(s, dt):
        s.t += dt
        s.pt += dt
        for m in s.motes:
            m[0] += math.sin(s.t * 0.7 + m[2]) * 6 * dt
            m[1] -= 8 * dt
            if m[1] < 40:
                m[1] = FLOOR
        if s.phase == "in":
            s.wx = min(WADE_X, s.wx + 120 * dt)
            if s.wx >= WADE_X and s.pt > 1.2:
                s.go("talk")
        elif s.phase == "talk":
            n0 = int(s.n)
            s.n = min(len(LINES[s.line][1]), s.n + 42 * dt)
            if int(s.n) // 2 > n0 // 2:
                s.g.ses("blip")
        elif s.phase == "out":
            s.wx -= 130 * dt
            if s.pt > 2.6:
                s.go("card")
                s.g.ses("door")
        elif s.phase == "card" and s.pt > 3.2:
            s.finish()

    def draw(s, surf):
        g = s.g
        if s.phase == "card":
            surf.fill((0, 0, 0))
            a = min(1, s.pt / 0.6, max(0, (3.2 - s.pt) / 0.6))
            for f, txt, y, col in ((g.f_b, "NIGHTFALL MAĞARASI", H // 2 - 40, (150, 170, 255)), (g.f_m, "Bölüm 1", H // 2 + 40, (220, 200, 160))):
                img = f.render(txt, True, col)
                img.set_alpha(int(255 * a))
                surf.blit(img, (W // 2 - img.get_width() // 2, y - img.get_height() // 2))
            return
        surf.blit(s.room, (0, 0))
        hs = g.sheets["hero"]
        moving = s.phase == "out" or (s.phase == "in" and s.wx < WADE_X)
        hb = pygame.Surface((W, H), pygame.SRCALPHA)
        pygame.draw.ellipse(hb, (0, 0, 0, 90), (s.wx - 24, FLOOR - 6, 48, 12))
        pygame.draw.ellipse(hb, (0, 0, 0, 90), (PRIN_X - 40, FLOOR - 7, 80, 14))
        surf.blit(hb, (0, 0))
        g.anim(surf, hs, "walk" if moving else "idle", s.t, 12 if moving else 8, True, s.wface, s.wx, FLOOR)
        talking = s.phase == "talk" and LINES[s.line][0] == "Prenses" and s.n < len(LINES[s.line][1])
        pi = s.prin["talk"][int(s.t * 9) % 5] if talking else s.prin["idle"][int(s.t * 4) % 4]
        surf.blit(pygame.transform.flip(pi, True, False), (PRIN_X - pi.get_width() // 2, FLOOR - pi.get_height() + 2))
        pulse = 0.5 + 0.5 * math.sin(s.t * 2.4)
        hrt = s.heart.copy()
        hrt.set_alpha(int(80 + 70 * pulse))
        surf.blit(hrt, (PED_X - hrt.get_width() // 2, FLOOR - 92 - hrt.get_height() - 6 - int(3 * pulse)))
        L = s.light
        L.fill((96, 88, 120))
        for x in (195, 785):
            L.blit(s.g_moon, (x - 150, 130 - 150), special_flags=pygame.BLEND_RGB_ADD)
        fl = []
        for i, x in enumerate(TORCHES):
            k = 0.85 + 0.15 * math.sin(s.t * 9 + i * 2) + random.uniform(-0.05, 0.05)
            fl.append(k)
            gs = pygame.transform.scale_by(s.g_torch, k)
            L.blit(gs, (x - gs.get_width() // 2, 160 - gs.get_height() // 2), special_flags=pygame.BLEND_RGB_ADD)
        hg = s.g_heart.copy()
        hg.fill((int(120 + 135 * pulse),) * 3, special_flags=pygame.BLEND_RGB_MULT)
        L.blit(hg, (PED_X - 90, FLOOR - 130 - 90), special_flags=pygame.BLEND_RGB_ADD)
        surf.blit(L, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
        for i, x in enumerate(TORCHES):
            k = fl[i]
            for j, (c, rw, rh) in enumerate((((200, 60, 20), 9, 20), ((255, 150, 40), 6, 14), ((255, 240, 170), 3, 7))):
                h = int(rh * k)
                pygame.draw.ellipse(surf, c, (x - rw, 170 - h, rw * 2, h + 4))
            gs = pygame.transform.scale_by(s.g_torch, 0.35 * k)
            surf.blit(gs, (x - gs.get_width() // 2, 160 - gs.get_height() // 2), special_flags=pygame.BLEND_RGB_ADD)
        for m in s.motes:
            a = int(90 + 80 * math.sin(s.t * 2 + m[2]))
            surf.fill((a, a, int(a * 0.8)), (int(m[0]), int(m[1]), 2, 2), special_flags=pygame.BLEND_RGB_ADD)
        if s.phase == "talk":
            name = LINES[s.line][0]
            dialog_box(g, surf, name, s.wrapped[s.line], s.n, len(LINES[s.line][1]), s.t, (210, 170, 255) if name == "Prenses" else (120, 200, 255), name == "Wade")
        fade = 0
        if s.phase == "in":
            fade = max(0, 1 - s.pt / 1.0)
        elif s.phase == "out":
            fade = min(1, max(0, (s.pt - 1.2) / 1.4))
        if fade > 0:
            o = pygame.Surface((W, H))
            o.set_alpha(int(255 * fade))
            surf.blit(o, (0, 0))
        if s.phase != "out":
            img = g.f_s.render("Space/Tık: Devam    ESC: Geç", True, (150, 150, 170))
            surf.blit(img, (W - img.get_width() - 14, 10))
        bar = int(36 * min(1, s.t / 0.8))
        pygame.draw.rect(surf, (0, 0, 0), (0, 0, W, bar))
        pygame.draw.rect(surf, (0, 0, 0), (0, H - bar, W, bar))
