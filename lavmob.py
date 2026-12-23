import math
import os
import random

import pygame

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "lav_moblar")
T = 32
KINDS = "hzirm"
SPEC = {
    "h": ("lav_kopegi", 54, "kosu", {"walk": ("kosu", (90,) * 4), "attack": ("atlayip_saldirma", (110, 130, 80, 80, 70, 90, 110, 110)),
                                     "death": ("olum", (70, 110, 110, 140, 140, 120, 120))}),
    "z": ("zirhli_tank", 69, "agir_yurume", {"walk": ("agir_yurume", (200, 160, 160, 200, 160, 160)),
                                             "attack": ("kalkan_vurusu", (160, 220, 70, 120, 140, 160)),
                                             "death": ("olum", (70, 120, 140, 110, 220, 130, 130))}),
    "i": ("ucan_seytan", None, "ucus", {"walk": ("ucus", (110,) * 4), "attack": ("ates_atma", (120, 120, 140, 70, 110, 120)),
                                        "death": ("olum", (70, 110, 90, 90, 160, 120, 120))}),
    "r": ("tirpanli_olu", 104, "suzulme", {"walk": ("suzulme", (150,) * 4), "melee": ("yakin_dovus", (130, 150, 60, 80, 110, 120, 120)),
                                           "throw": ("tirpan_firlatma", (130, 160, 70, 120)), "idle": ("bos_bekleme", (150, 150)),
                                           "catch": ("tirpan_yakalama", (80, 120, 140)), "death": ("olum", (70, 120, 120, 120, 160, 120, 120))}),
    "m": ("lav_kostebegi", 36, "bomba_atma", {"rise": ("ortaya_cikma", (110,) * 8), "attack": ("bomba_atma", (120, 120, 110, 150, 70, 110, 120)),
                                              "death": ("olum", (70, 110, 110, 120, 140, 120, 140))}),
}
CFG = {"h": (70, 58, 16), "z": (74, 124, 22), "i": (50, 64, 14), "r": (60, 132, 20), "m": (58, 50, 14)}
HPS = {"h": 60, "z": 150, "i": 45, "r": 110, "m": 50}
REW = {"h": (30, 20), "z": (60, 40), "i": (35, 25), "r": (55, 35), "m": (30, 20)}
FIRE = ((255, 214, 107), (240, 138, 42), (226, 56, 38))


def load(n):
    return pygame.image.load(os.path.join(D, n + ".png")).convert_alpha()


def seq(name):
    out, i = [], 0
    while os.path.exists(os.path.join(D, f"{name}_{i}.png")):
        out.append(load(f"{name}_{i}"))
        i += 1
    return out


def x2(img):
    return pygame.transform.scale_by(img, 2)


def sheets():
    out, ms = {}, {}
    for k, (pre, foot, ref, anims) in SPEC.items():
        raw = {a: seq(f"{pre}_{n}") for a, (n, _) in anims.items()}
        rf = seq(f"{pre}_{ref}")
        r = rf[0].get_bounding_rect().unionall([f.get_bounding_rect() for f in rf[1:]])
        gy = foot if foot is not None else r.bottom
        out[k] = {a: ([x2(f) for f in fr], -r.centerx * 2, -gy * 2) for a, fr in raw.items()}
        out[k]["hurt"] = out[k]["attack" if "attack" in out[k] else "walk"]
        ms[k] = {a: m for a, (_, m) in anims.items()}
    return out, ms


def extras():
    img = {"ates_topu": [x2(f) for f in seq("mermi_ates_topu")], "ates_bombasi": [x2(f) for f in seq("mermi_ates_bombasi")]}
    sc = [x2(f) for f in seq("mermi_donen_tirpan")]
    fx = {}
    for n in ("mermi_patlama", "mermi_patlama_buyuk"):
        fr = [x2(f) for f in seq(n)]
        w, h = fr[0].get_size()
        fx[n] = (fr, None, (-w // 2, -h // 2))
    return img, sc, fx


def frame(ms, el, loop=False):
    tot = sum(ms) / 1000
    if loop:
        el %= tot
    acc = 0.0
    for i, m in enumerate(ms):
        acc += m / 1000
        if el < acc:
            return i
    return len(ms) - 1


def floor_ahead(g, b, d):
    ax = b.x + b.w + 2 if d > 0 else b.x - 2
    tx, fy = int(ax) // T, int(b.y + b.h + 1) // T
    return g.solid(tx, fy) and not g.solid(tx, fy - 1)


def start(g, e, state, t):
    e.state, e.t, e.at, e.fired = state, t, g.time, False


def el(g, e):
    return g.time - getattr(e, "at", g.time)


def update(g, e, dt, dx, dy):
    b = e.b
    k = e.kind
    if k == "i":
        imp(g, e, dt, dx, dy)
        return True
    if e.stun > 0:
        b.vx = 0
        return False
    face = 1 if dx > 0 else -1
    if k == "h":
        if e.state == "patrol":
            if abs(dx) < 420 and abs(dy) < 120:
                e.dir = face
                b.vx = e.dir * 150 if floor_ahead(g, b, e.dir) else 0
                if e.cd <= 0 and abs(dx) < 230 and abs(dy) < 70:
                    start(g, e, "wind", 0.24)
            else:
                b.vx = e.dir * 90
        elif e.state == "wind":
            b.vx = 0
            if e.t <= 0:
                e.state, e.t = "lunge", 0.32
                b.vy = -380
                g.ses("dash")
        elif e.state == "lunge":
            b.vx = e.dir * 440
            if e.t <= 0 and b.ground:
                e.state, e.t = "rec", 0.22
        else:
            b.vx = 0
            if e.t <= 0:
                e.state, e.cd = "patrol", 1.3
    elif k == "z":
        near = abs(dx) < 340 and abs(dy) < 110
        if e.state == "patrol":
            b.vx = e.dir * 42 if not near or floor_ahead(g, b, e.dir) else 0
            if near and dx * e.dir < 0:
                start(g, e, "turn", 1.0)
            elif near and e.cd <= 0 and abs(dx) < 110:
                start(g, e, "bash", 0.87)
        elif e.state == "turn":
            b.vx = 0
            if e.t <= 0:
                e.dir, e.state = -e.dir, "patrol"
        elif e.state == "bash":
            t = el(g, e)
            b.vx = e.dir * 160 if 0.38 < t < 0.5 else 0
            if 0.45 < t < 0.6 and not e.fired:
                hb = pygame.Rect(b.cx + (10 if e.dir > 0 else -100), b.y + 20, 90, b.h - 30)
                if hb.colliderect(g.p.b.rect):
                    e.fired = True
                    g.hurt_player(24, b.cx, src=e)
                    g.p.b.vx = e.dir * 520
                if not e.fired and t > 0.45:
                    e.fired = True
                    g.shake = max(g.shake, 5)
                    g.burst(b.cx + e.dir * 60, b.cy, (255, 220, 120), 10, 220, 3)
                    g.ses("block")
            if e.t <= 0:
                e.state, e.cd = "patrol", 1.2
        if e.state in ("patrol", "bash") and abs(b.vx) > 0 and b.ground:
            i = frame(g.ms["z"]["walk"], g.time + e.phase, True)
            if i in (0, 3) and getattr(e, "step", -1) != i:
                if abs(dx) < 520:
                    g.shake = max(g.shake, 2)
                for _ in range(5):
                    g.parts.append([b.cx + random.uniform(-30, 30), b.y + b.h - 2, random.uniform(-60, 60), -random.uniform(20, 60),
                                    0.4, 0.4, random.choice(((110, 70, 60), (80, 50, 44))), 4, 200])
            e.step = i
    elif k == "r":
        sc = any(q["owner"] is e for q in g.scythes)
        if e.state == "patrol":
            if abs(dx) < 520 and abs(dy) < 140:
                e.dir = face
                b.vx = e.dir * 60 if abs(dx) > 70 and floor_ahead(g, b, e.dir) else 0
                if e.cd <= 0 and abs(dx) < 115 and abs(dy) < 90:
                    start(g, e, "melee", 0.79)
                elif e.cd <= 0 and 170 < abs(dx) < 460 and abs(dy) < 120 and not sc:
                    start(g, e, "throw", 0.48)
            else:
                b.vx = e.dir * 45
        elif e.state == "melee":
            b.vx = 0
            t = el(g, e)
            if 0.34 < t < 0.5 and not e.fired:
                hb = pygame.Rect(b.cx + (0 if e.dir > 0 else -120), b.y + 10, 120, b.h - 10)
                if hb.colliderect(g.p.b.rect):
                    e.fired = True
                    g.hurt_player(22, b.cx, src=e)
            if e.t <= 0:
                e.state, e.cd = "patrol", 1.1
        elif e.state == "throw":
            b.vx = 0
            if el(g, e) > 0.29 and not e.fired:
                e.fired = True
                g.scythes.append({"x": b.cx + e.dir * 40, "y": b.y + 56, "d": e.dir, "go": 0.0, "hold": 0.0, "ph": "out", "owner": e, "t": 0.0})
                g.ses("dash")
            if e.t <= 0:
                e.state = "wait"
        elif e.state == "wait":
            b.vx = 0
            e.dir = face
            if not sc:
                start(g, e, "catch", 0.34)
        else:
            b.vx = 0
            if e.t <= 0:
                e.state, e.cd = "patrol", 1.6
    elif k == "m":
        b.vx = 0
        if e.state == "under":
            e.rise = 0.0
            if abs(dx) < 360 and abs(dy) < 200:
                start(g, e, "rise", 0.88)
                e.rise, e.dir = 1.0, face
                g.ses("slam")
                g.shake = max(g.shake, 4)
                for _ in range(16):
                    g.parts.append([b.cx + random.uniform(-24, 24), b.y + b.h, random.uniform(-160, 160), -random.uniform(160, 360),
                                    0.6, 0.6, random.choice(((110, 60, 40), (80, 44, 30), FIRE[1])), random.randint(3, 6), 1200])
        elif e.state == "rise":
            if e.t <= 0:
                e.state, e.cd = "idle", 0.4
        elif e.state == "idle":
            e.dir = face
            if e.cd <= 0 and abs(dx) < 560 and abs(dy) < 260:
                start(g, e, "throw", 0.8)
        else:
            if el(g, e) > 0.5 and not e.fired:
                e.fired = True
                pb = g.p.b
                x0, y0 = b.cx + e.dir * 20, b.y + 4
                tf = max(0.6, min(1.2, abs(pb.cx - x0) / 380))
                vx = (pb.cx - x0) / tf
                vy = (pb.y + pb.h - 10 - y0 - 0.5 * 900 * tf * tf) / tf
                g.lob(x0, y0, vx, vy)
            if e.t <= 0:
                e.state, e.cd = "idle", random.uniform(1.8, 2.6)
    return False


def imp(g, e, dt, dx, dy):
    b, pb = e.b, g.p.b
    e.dir = 1 if dx > 0 else -1
    if e.stun > 0 or e.frozen > 0:
        return
    near = abs(dx) < 620 and abs(dy) < 400
    if near:
        side = -1 if dx > 0 else 1
        tx = pb.cx + side * 170 - b.w / 2
        ty = pb.y - 150 + math.sin(g.time * 2 + e.phase) * 18
    else:
        tx = b.x + e.dir * 40
        ty = b.y + math.sin(g.time * 2 + e.phase) * 10
    slow = 0.6 if e.slow > 0 else 1
    vx = max(-130, min(130, (tx - b.x) * 2)) * slow + e.kx
    vy = max(-110, min(110, (ty - b.y) * 2)) * slow
    nx, ny = b.x + vx * dt, max(2 * T, b.y + vy * dt)
    if not g.solid(int(nx + b.w / 2) // T, int(ny + b.h / 2) // T):
        b.x, b.y = nx, ny
    if e.state == "patrol" and near and e.cd <= 0:
        start(g, e, "cast", 0.68)
    elif e.state == "cast":
        if el(g, e) > 0.38 and not e.fired:
            e.fired = True
            x0, y0 = b.cx + e.dir * 30, b.cy - 6
            d = math.hypot(pb.cx - x0, pb.cy - y0) or 1
            g.fireball(x0, y0, (pb.cx - x0) / d * 300, (pb.cy - y0) / d * 300)
        if e.t <= 0:
            e.state, e.cd = "patrol", random.uniform(1.8, 2.6)
    if e.hittable and b.rect.colliderect(pb.rect):
        g.hurt_player(e.dmg, b.cx, src=e)


def update_scythes(g, dt):
    pb = g.p.b.rect
    keep = []
    for q in g.scythes:
        o = q["owner"]
        q["t"] += dt
        if o.hp <= 0:
            continue
        if q["ph"] == "out":
            v = 80 + 520 * (1 - q["go"] / 320)
            q["x"] += q["d"] * v * dt
            q["go"] += v * dt
            if q["go"] >= 320 or g.solid(int(q["x"]) // T, int(q["y"]) // T):
                q["ph"] = "hold"
        elif q["ph"] == "hold":
            q["hold"] += dt
            if q["hold"] >= 1.0:
                q["ph"] = "back"
        else:
            hx, hy = o.b.cx + o.dir * 40, o.b.y + 56
            ddx, ddy = hx - q["x"], hy - q["y"]
            d = math.hypot(ddx, ddy)
            if d < 22:
                continue
            q["x"] += ddx / d * 480 * dt
            q["y"] += ddy / d * 480 * dt
        if pb.colliderect(pygame.Rect(q["x"] - 26, q["y"] - 26, 52, 52)):
            g.hurt_player(18, q["x"])
        if random.random() < 0.4:
            g.parts.append([q["x"] + random.uniform(-20, 20), q["y"] + random.uniform(-20, 20), 0, 0, 0.3, 0.3, (170, 190, 220), 2, 0])
        keep.append(q)
    g.scythes = keep


def draw_scythes(g, surf, ox, oy):
    for q in g.scythes:
        img = g.scythe[int(q["t"] * 20) % len(g.scythe)]
        if q["d"] < 0:
            img = pygame.transform.flip(img, True, False)
        surf.blit(img, img.get_rect(center=(int(q["x"] - ox), int(q["y"] - oy))))


def draw(g, surf, e, ox, oy):
    sp, ms, b = g.sheets[e.kind], g.ms[e.kind], e.b
    k, st, t = e.kind, e.state, el(g, e)
    a, loop, tt = "walk", True, g.time + e.phase
    if k == "h" and st in ("wind", "lunge", "rec"):
        a, loop, tt = "attack", False, t
    elif k == "z":
        if st == "bash":
            a, loop, tt = "attack", False, t
        elif st == "turn" or abs(b.vx) < 1:
            tt = e.phase
    elif k == "i" and st == "cast":
        a, loop, tt = "attack", False, t
    elif k == "r":
        if st in ("melee", "throw", "catch"):
            a, loop, tt = st, False, t
        elif st == "wait" or abs(b.vx) < 1:
            a = "idle"
    elif k == "m":
        if st == "rise":
            a, loop, tt = "rise", False, t
        elif st == "throw":
            a, loop, tt = "attack", False, t
        else:
            a, loop, tt = "attack", False, 0
    frames, offx, offy = sp[a]
    img = frames[frame(ms[a], tt, loop)]
    warn = st in ("wind", "cast") or (k == "z" and st == "bash" and t < 0.38) or (k == "r" and st == "melee" and t < 0.3)
    img = g.tinted(img, e, warn)
    turn = k == "z" and st == "turn"
    d = e.dir
    if turn and e.t < 0.5:
        d = -d
    if d < 0:
        img = pygame.transform.flip(img, True, False)
        offx = -offx - img.get_width()
    x, y = b.cx - ox + offx, b.y + b.h - oy + offy
    if k == "i":
        y += math.sin(g.time * 5 + e.phase) * 3
    if turn:
        x += random.randint(-1, 1)
    surf.blit(img, (x, y))
    bx, by = b.x - ox, b.y - oy
    pygame.draw.rect(surf, (60, 10, 10), (bx, by - 14, b.w, 4))
    pygame.draw.rect(surf, (220, 40, 40), (bx, by - 14, b.w * e.hp / e.maxhp, 4))
