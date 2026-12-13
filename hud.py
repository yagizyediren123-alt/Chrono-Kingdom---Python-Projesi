import math

import pygame

OUT = (24, 16, 20)
GOLD = ((255, 230, 130), (226, 170, 54), (150, 96, 30))
RAMPS = {"hp": (((255, 120, 110), (214, 36, 46), (132, 14, 34)), ((92, 40, 50), (62, 24, 36), (42, 16, 26))),
         "mp": (((140, 214, 255), (52, 120, 232), (28, 52, 140)), ((52, 56, 96), (36, 38, 70), (24, 24, 48)))}
ICONS = {"hp": [".XX..XX.", "XXXXXXXX", "XXXXXXXX", ".XXXXXX.", "..XXXX..", "...XX..."],
         "mp": ["...X...", "..XXX..", ".XXXXX.", "XXXXXXX", ".XXXXX.", "..XXX..", "...X..."]}
N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
N8 = N4 + ((1, 1), (-1, -1), (1, -1), (-1, 1))


def icon(c, mask, x, y, ramp):
    p = {(a, b) for b, r in enumerate(mask) for a, ch in enumerate(r) if ch == "X"}
    h = len(mask)
    ring = {(a + dx, b + dy) for a, b in p for dx, dy in N4} - p
    for a, b in {(a + dx, b + dy) for a, b in ring for dx, dy in N8} - p - ring:
        c.set_at((x + a, y + b), OUT)
    for a, b in ring:
        c.set_at((x + a, y + b), GOLD[0] if b <= h / 2 and (a, b + 1) in p else GOLD[2] if b > h * 0.6 else GOLD[1])
    for a, b in p:
        top = (a, b - 1) not in p or ((a - 1, b) not in p and b < h / 2)
        c.set_at((x + a, y + b), ramp[0] if top else ramp[2] if (a + 1, b) not in p or (a, b + 1) not in p else ramp[1])
    c.set_at((x + min(a for a, b in p if b == 1) + 1, y + 1), (255, 255, 255))


def orb(kind, v, t, r):
    ramp, empty = RAMPS[kind]
    mask = ICONS[kind]
    iw, ih = len(mask[0]), len(mask)
    size = 2 * r + 14
    c = pygame.Surface((size, size + ih + 4), pygame.SRCALPHA)
    cx, cy = size // 2, ih + 8 + r
    pygame.draw.circle(c, OUT, (cx, cy), r + 3)
    pygame.draw.circle(c, GOLD[2], (cx, cy), r + 2)
    pygame.draw.circle(c, GOLD[1], (cx, cy), r + 1)
    pygame.draw.arc(c, GOLD[0], (cx - r - 1, cy - r - 1, 2 * r + 3, 2 * r + 3), 1.9, 3.0, 1)
    pygame.draw.circle(c, empty[2], (cx, cy), r)
    top = cy + r - round(2 * r * max(0.0, min(1.0, v)))
    for yy in range(max(top - 1, cy - r), cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            d = (xx - cx) ** 2 + (yy - cy) ** 2
            if d <= r * r:
                wv = round(math.sin(xx * 0.55 + t * 3))
                if yy >= top + wv:
                    c.set_at((xx, yy), ramp[0] if yy <= top + wv else ramp[2] if d > (r - 2) ** 2 and xx > cx - 2 else ramp[1])
    for i in range(2):
        by = cy + r - 2 - int((t * 9 + i * 7) % (2 * r))
        bx = cx - 3 + i * 6
        if by > top + 1 and (bx - cx) ** 2 + (by - cy) ** 2 < (r - 1) ** 2:
            c.set_at((bx, by), ramp[0])
    pygame.draw.arc(c, (255, 255, 255), (cx - r + 2, cy - r + 2, r, r), 1.8, 2.8, 1)
    c.set_at((cx - r // 2 + 1, cy - r // 2 + 3), (255, 255, 255))
    nw = 7
    pygame.draw.rect(c, OUT, (cx - nw // 2 - 1, cy - r - 6, nw + 2, 6))
    pygame.draw.rect(c, GOLD[1], (cx - nw // 2, cy - r - 5, nw, 4))
    pygame.draw.line(c, GOLD[0], (cx - nw // 2, cy - r - 5), (cx + nw // 2, cy - r - 5))
    for s in (-1, 1):
        wx = cx + s * (nw // 2 + 2)
        for i, (dx, dy) in enumerate(((0, 0), (s, -1), (2 * s, -1), (3 * s, 0), (3 * s, 1), (2 * s, 2))):
            c.set_at((wx + dx, cy - r - 4 + dy), GOLD[1] if i < 4 else GOLD[2])
    icon(c, mask, cx - iw // 2, cy - r - 6 - ih, ramp)
    return c
