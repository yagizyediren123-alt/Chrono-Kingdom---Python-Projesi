import math
import os

import pygame

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "chronos_sahne")
MS = [110] * 10 + [120] * 3 + [130] * 10 + [100] * 22 + [160, 120, 90, 90, 90, 140] + [90] * 10 + [100] * 6 + [120] * 15
LINES = {22: "İyi iş çıkardın piyonum.", 66: "Görüşmek üzere kahraman."}
K = os.path.join(os.path.dirname(D), "ana_kotu")
VIL = (320, 74, 150, 176)
SOUND = {27: "timestop", 46: "crystal", 47: "slam", 61: "door", 67: "timestop"}
SHAKE = {46: 8, 47: 6, 48: 6, 49: 5, 50: 4}
FLY, HOLD, WADE_X, VIL_X, FLOOR = 1.8, 2.8, 170, 790, 444
BOX, EDGE, INK = (20, 12, 22), (196, 40, 52), (240, 225, 215)


class Outro:
    def __init__(s, g, x, y):
        s.g = g
        if not hasattr(g, "outro_art"):
            fr = []
            for i in range(1, 83):
                img = pygame.image.load(os.path.join(D, f"chronos_olum_sahnesi_{i}.png")).convert_alpha()
                r = img.get_bounding_rect()
                fr.append((img.subsurface(r).copy(), r.topleft))
            cr = [pygame.transform.scale_by(pygame.image.load(os.path.join(D, f"kristal_suzulme_{i}.png")).convert_alpha(), 2)
                  for i in range(1, 13)]
            hol = {}
            for i in LINES:
                img = pygame.image.load(os.path.join(D, f"chronos_olum_sahnesi_{i + 1}.png")).convert_alpha()
                img.fill((0, 0, 0, 0), VIL)
                hol[i] = pygame.transform.scale_by(img, 2)
            idle = [pygame.transform.scale_by(pygame.image.load(os.path.join(K, f"golge_sol_bekleme_{i}.png")).convert_alpha(), 2)
                    for i in range(1, 9)]
            g.outro_art = fr, cr, hol, idle
        s.frames, s.crys, s.hol, s.idle = g.outro_art
        s.cx, s.cy = x, y
        s.mode, s.t, s.done, s.ft = "walk", 0.0, False, 0.0
        s.ox = g.cam.x
        s.seg = []
        for i, m in enumerate(MS):
            s.seg.append((i, m / 1000, None))
            if i in LINES:
                s.seg.append((i, HOLD, LINES[i]))
        s.k, s.kt, s.seen, s.n = 0, 0.0, set(), 0

    def update(s, dt):
        g, b = s.g, s.g.p.b
        s.t += dt
        s.ft += dt
        g.cam.x += (s.ox - g.cam.x) * min(1, dt * 4)
        tx = s.ox + WADE_X
        if s.mode == "walk":
            d = tx - b.cx
            b.vx = 0.0 if abs(d) < 4 else math.copysign(170, d)
            if b.vx:
                g.p.facing = 1 if d > 0 else -1
            elif s.t > 0.3:
                g.p.facing = 1
                s.mode, s.t = "wait", 0.0
            if s.t > 6:
                b.x = tx - b.w / 2
        else:
            b.vx = 0.0
            g.p.facing = 1
        b.vy = min(b.vy + 1900 * dt, 950)
        g.move(b, dt)
        if s.mode == "wait" and s.t > 0.5:
            s.mode, s.t = "float", 0.0
        elif s.mode == "float" and s.ft > FLY:
            s.mode, s.t = "scene", 0.0
        elif s.mode == "scene":
            s.kt += dt
            while s.k < len(s.seg) and s.kt >= s.seg[s.k][1]:
                s.kt -= s.seg[s.k][1]
                s.k += 1
            if s.k >= len(s.seg):
                s.done = True
                return
            i = s.seg[s.k][0]
            if i not in s.seen:
                s.seen.add(i)
                if i in SOUND:
                    g.ses(SOUND[i])
                if i in SHAKE:
                    g.shake = max(g.shake, SHAKE[i])
            line = s.seg[s.k][2]
            n = min(len(line), int(s.kt * 30) + 1) if line else 0
            if line and n != s.n and n % 2:
                g.ses("blip")
            s.n = n

    def crystal(s, surf, x, y):
        img = s.crys[int(s.g.time * 10) % len(s.crys)]
        surf.blit(img, img.get_rect(center=(int(x), int(y + math.sin(s.g.time * 3) * 4))))

    def draw(s, surf, ox, oy):
        fy = 13 * 32 - oy - FLOOR
        bx = s.ox - ox
        if s.mode != "scene":
            k = min(1.0, s.ft / FLY)
            k = k * k * (3 - 2 * k)
            tx, ty = bx + 480, fy + 276
            x, y = s.cx - ox + (tx - (s.cx - ox)) * k, s.cy - oy + (ty - (s.cy - oy)) * k
            for j in (3, 2, 1):
                kk = max(0.0, k - j * 0.06)
                px = s.cx - ox + (tx - (s.cx - ox)) * kk
                py = s.cy - oy + (ty - (s.cy - oy)) * kk
                surf.fill((70 // j, 120 // j, 200 // j), (int(px), int(py), 4, 4), special_flags=pygame.BLEND_RGB_ADD)
            s.crystal(surf, x, y)
        elif s.mode == "scene" and s.k < len(s.seg):
            i = s.seg[s.k][0]
            if s.seg[s.k][2]:
                surf.blit(s.hol[i], (bx, fy))
                surf.blit(s.idle[int(s.kt / 0.11) % 8], (bx + VIL[0] * 2, fy + VIL[1] * 2))
            else:
                img, (x, y) = s.frames[i]
                surf.blit(pygame.transform.scale_by(img, 2), (bx + x * 2, fy + y * 2))

    def overlay(s, surf):
        k = min(1.0, (s.t if s.mode == "walk" else 1.0) / 0.6) if not s.done else 0
        h = int(46 * k)
        if h:
            surf.fill((0, 0, 0), (0, 0, surf.get_width(), h))
            surf.fill((0, 0, 0), (0, surf.get_height() - h, surf.get_width(), h))
        if s.mode != "scene" or s.k >= len(s.seg) or not s.seg[s.k][2]:
            return
        text, kt = s.seg[s.k][2], s.kt
        n = min(len(text), int(kt * 30) + 1)
        a = min(1.0, kt / 0.15, (HOLD - kt) / 0.25)
        if a <= 0:
            return
        f = s.g.f_m
        full = f.render(text, True, INK)
        img = f.render(text[:n], True, INK)
        w, h = full.get_width() + 36, full.get_height() + 24
        hx = VIL_X + s.ox - s.g.cam.x
        r = pygame.Rect(0, 0, w, h)
        r.midbottom = (hx, 98)
        r.right = min(r.right, surf.get_width() - 12)
        box = pygame.Surface((w + 4, h + 22), pygame.SRCALPHA)
        rr = pygame.Rect(2, 2, w, h)
        pygame.draw.rect(box, EDGE, rr.inflate(4, 4), border_radius=10)
        pygame.draw.rect(box, BOX, rr, border_radius=8)
        tx = hx - r.x + 2
        pygame.draw.polygon(box, EDGE, [(tx - 12, h), (tx + 12, h), (tx + 2, h + 20)])
        pygame.draw.polygon(box, BOX, [(tx - 8, h - 1), (tx + 8, h - 1), (tx + 2, h + 13)])
        box.blit(img, (20, 14))
        box.set_alpha(int(255 * a))
        surf.blit(box, (r.x - 2, r.y - 2))
