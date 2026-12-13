import os

import pygame

OUT = (31, 26, 26)
GREY = [(66, 92, 107), (96, 117, 129), (111, 130, 141), (127, 144, 154), (143, 161, 174), (155, 173, 183),
        (169, 193, 201), (197, 208, 213), (201, 213, 217), (232, 241, 244)]
HAIR = [(132, 44, 26), (178, 62, 30), (198, 78, 34), (222, 98, 38), (236, 118, 44), (246, 140, 52),
        (252, 160, 62), (255, 184, 80), (255, 196, 96), (255, 220, 140)]
COAT = [(46, 56, 44), (62, 74, 56), (70, 84, 62), (80, 94, 70), (90, 104, 78), (98, 112, 86),
        (110, 124, 94), (128, 142, 106), (136, 150, 112), (160, 172, 130)]
RED = {(103, 32, 32): (80, 94, 70), (143, 56, 56): (172, 216, 192), (71, 21, 21): (58, 70, 54),
       (145, 26, 26): (98, 112, 86), (177, 47, 47): (196, 230, 210), (94, 30, 19): (82, 114, 156),
       (113, 21, 9): (52, 74, 112), (127, 24, 2): (52, 74, 112), (107, 4, 4): (70, 110, 104)}
FUR = {(201, 192, 190): (176, 132, 84), (177, 158, 154): (140, 100, 62), (190, 155, 151): (152, 112, 72),
       (179, 173, 173): (152, 112, 72), (188, 188, 188): (176, 132, 84)}
SKIN = {(242, 218, 210), (255, 240, 239), (247, 211, 202), (242, 186, 173)}
VISOR = (45, 7, 4)
LENS, BAND = (206, 234, 244), (40, 44, 56)
JEANS = {(67, 26, 11): (52, 74, 112), (98, 25, 20): (82, 114, 156)}
BELT_BUCKLE = (244, 142, 62)


def recolor(frame):
    img = frame.copy()
    w, h = img.get_size()
    px = lambda x, y: tuple(img.get_at((x, y)))[:3] if img.get_at((x, y)).a else None
    skin = [(x, y) for x in range(w) for y in range(h) if px(x, y) in SKIN]
    if skin:
        top = min(y for _, y in skin)
        bot = max(y for _, y in skin)
        cx = sum(x for x, _ in skin) / len(skin)
    else:
        top, bot, cx = -1, -1, w / 2
    visor_rows = {y for x in range(w) for y in range(h) if px(x, y) == VISOR and abs(y - top) <= 2}
    helmet = set()
    if skin:
        stack = [(x, y) for x in range(w) for y in range(max(0, top - 2), top + 1)
                 if px(x, y) in GREY and abs(x - cx) < 6]
        while stack:
            p = stack.pop()
            if p in helmet:
                continue
            helmet.add(p)
            x, y = p
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if (abs(q[0] - cx) < 5.5 and top - 8 <= q[1] <= top + 1 and q not in helmet
                        and px(*q) in GREY):
                    stack.append(q)
    for x in range(w):
        for y in range(h):
            c = img.get_at((x, y))
            if not c.a:
                continue
            k = (c.r, c.g, c.b)
            head = (x, y) in helmet
            if k == VISOR and y in visor_rows and abs(x - cx) < 6:
                n = LENS
            elif k in GREY:
                if y in visor_rows and head:
                    n = BAND
                else:
                    n = (HAIR if head else COAT)[GREY.index(k)]
            elif k in RED:
                n = RED[k]
            elif k in FUR:
                n = FUR[k]
            elif k in JEANS and y > bot + 4:
                n = JEANS[k]
            else:
                continue
            img.set_at((x, y), (*n, c.a))
    if helmet:
        spikes(img, helmet)
    return img


def spikes(img, helmet):
    w = img.get_width()
    xs = sorted({x for x, _ in helmet})
    for x in xs[1:-1:3]:
        y0 = min(y for hx, y in helmet if hx == x) - 1
        if y0 < 2 or not img.get_at((x, y0)).a:
            continue
        img.set_at((x, y0), (*HAIR[7], 255))
        img.set_at((x, y0 - 1), (*OUT, 255))
        for dx in (-1, 1):
            if 0 <= x + dx < w and not img.get_at((x + dx, y0)).a:
                img.set_at((x + dx, y0), (*OUT, 255))


def hurt_tint(frame, k):
    img = frame.copy()
    w, h = img.get_size()
    solid = {(x, y) for x in range(w) for y in range(h) if frame.get_at((x, y)).a}
    for x, y in solid:
        c = img.get_at((x, y))
        img.set_at((x, y), (int(c.r + (150 - c.r) * k * 0.6), int(c.g * (1 - k * 0.7)), int(c.b * (1 - k * 0.6)), c.a))
    edge = (237, 13, 13) if k > 0.5 else (107, 4, 4)
    for x, y in solid:
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= q[0] < w and 0 <= q[1] < h and q not in solid:
                img.set_at(q, (*edge, 255))
    return img


ANIMS = [("idle", "Bekleme"), ("walk", "Yürüme"), ("attack01", "Saldırı 1"), ("attack02", "Saldırı 2"),
         ("attack03", "Saldırı 3 (yay)"), ("hurt", "Hasar"), ("death", "Ölüm")]


def build(src_dir, out_dir=None):
    res = {}
    for a, label in ANIMS:
        sheet = pygame.image.load(os.path.join(src_dir, f"soldier-{a}.png")).convert_alpha()
        frames = [recolor(sheet.subsurface((i * 100, 0, 100, 100))) for i in range(sheet.get_width() // 100)]
        if a == "hurt":
            frames[1], frames[2] = hurt_tint(frames[0], 0.75), hurt_tint(frames[0], 0.4)
        res[label] = frames
        if out_dir:
            out = pygame.Surface(sheet.get_size(), pygame.SRCALPHA)
            for i, f in enumerate(frames):
                out.blit(f, (i * 100, 0))
            pygame.image.save(out, os.path.join(out_dir, f"paltolu-{a}.png"))
    return res
