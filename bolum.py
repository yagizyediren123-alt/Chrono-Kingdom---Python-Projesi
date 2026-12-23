import random

from ayarlar import BOSS_LEVEL, GOLEMS_PER_LEVEL, GROUND, LH, T


def boss_level():
    gate = 36
    ex = gate + 30
    lw = ex + 15
    g = [[" "] * lw for _ in range(LH)]
    for x in range(lw):
        g[0][x] = "#"
        for y in range(GROUND, LH):
            g[y][x] = "#"
        if x <= gate or x >= ex:
            for y in range(1, 6):
                g[y][x] = "#"
    for y in range(LH):
        g[y][0] = g[y][lw - 1] = "#"
    for x0, n in ((gate + 3, 5), (gate + 25, 4)):
        for i in range(n):
            g[8][x0 + i] = "="
    deco = {"pools": [], "scaffolds": [], "carts": [], "stals": [], "islands": [], "room": True}
    return {"grid": g, "lw": lw, "enemies": [], "door_x": lw - 4, "chests": [], "plates": [], "deco": deco,
            "gate_x": gate, "boss": (ex - 11, GROUND - 1), "exit_x": ex}


def make_level(n, tohum=None):
    if n == BOSS_LEVEL:
        return boss_level()
    rnd = random.Random(n * 7919 if tohum is None else tohum)
    lw = min(250, 70 + 30 * n)
    boss = n == BOSS_LEVEL
    lava = n > BOSS_LEVEL
    g = [[" "] * lw for _ in range(LH)]
    for y in range(LH):
        g[y][0] = g[y][lw - 1] = "#"
    for x in range(lw):
        g[0][x] = "#"
        for y in range(GROUND, LH):
            g[y][x] = "#"
    end = lw - (38 if boss else 10)
    x, chests, plates, perch = 14, [], [], []
    deco = {"pools": [], "scaffolds": [], "carts": [], "stals": [], "islands": [], "vents": [], "drips": [], "jumpers": []}
    feats = ["pit", "spikes", "plat", "climb", "pool", "island", "hill", "scaffold"]
    feats += ["trap", "cart", "stal"] if n >= 2 else []
    feats += ["crumble"] if n >= 3 else []
    if lava:
        feats = ["pit", "vent", "plat", "climb", "pool", "island", "hill", "scaffold", "trap", "drip", "crumble", "vent", "pit", "drip"]
    cap, last = [2] * lw, None
    while x < end - 14:
        f = rnd.choice([q for q in feats if q != last])
        last = f
        w = 4
        if f == "pool":
            w = rnd.randint(4, 6)
            for i in range(w):
                g[GROUND][x + i] = "~"
            deco["pools"].append((x, w))
            if lava and rnd.random() < 0.6:
                deco["jumpers"].append(((x + w / 2) * T, GROUND * T + 10, rnd.uniform(0, 3)))
        elif f == "island":
            w = rnd.randint(3, 4)
            row = rnd.choice((8, 9))
            for i in range(w):
                g[row][x + 1 + i] = "#"
            deco["islands"].append((x + 1, w, row))
            top = (x + 1 + w // 2, row - 1)
            if row == 9 and rnd.random() < 0.6:
                for i in range(w):
                    g[6][x + w + 2 + i] = "#"
                deco["islands"].append((x + w + 2, w, 6))
                chests.append((x + w + 2 + w // 2, 5))
                perch.append(top)
                w = w * 2 + 3
            else:
                (chests if rnd.random() < 0.5 else perch).append(top)
                w += 2
        elif f == "hill":
            w = rnd.randint(5, 8)
            for i in range(w):
                g[GROUND - 1][x + i] = "#"
            if w >= 7:
                for i in range(2, w - 2):
                    g[GROUND - 2][x + i] = "#"
            perch.append((x + w // 2, GROUND - (3 if w >= 7 else 2)))
        elif f == "scaffold":
            w = 6
            for i in range(w):
                g[GROUND - 4][x + i] = "="
            deco["scaffolds"].append((x, w, GROUND - 4))
            if rnd.random() < 0.5:
                chests.append((x + w // 2, GROUND - 5))
        elif f == "cart":
            w = rnd.randint(10, 13)
            deco["carts"].append((x, x + w))
        elif f == "stal":
            w = 7
            deco["stals"] += [x + 2, x + 4 + rnd.randint(0, 2)]
        elif f == "crumble":
            w = rnd.randint(5, 6)
            for i in range(w):
                g[GROUND][x + i] = "c"
                g[GROUND + 1][x + i] = " "
                g[GROUND + 2][x + i] = "^"
        elif f == "pit":
            w = rnd.randint(3, 4)
            for i in range(w):
                g[GROUND][x + i] = g[GROUND + 1][x + i] = " "
                g[GROUND + 2][x + i] = "^"
            if lava and rnd.random() < 0.7:
                deco["jumpers"].append(((x + w / 2) * T, (GROUND + 2) * T - 6, rnd.uniform(0, 3)))
        elif f == "vent":
            w = rnd.randint(4, 7)
            deco["vents"] += [x + 1, x + w - 2] if w >= 6 else [x + w // 2]
        elif f == "drip":
            w = 6
            deco["drips"] += [x + 1, x + 4]
        elif f == "spikes":
            w = rnd.randint(2, 3)
            for i in range(w):
                g[GROUND][x + i] = "^"
        elif f == "plat":
            w = rnd.randint(5, 7)
            for i in range(w):
                g[10][x + i] = "#"
            perch.append((x + w // 2, 9))
            if rnd.random() < 0.5:
                ch = rnd.choice("#=")
                for i in range(w - 2):
                    g[7][x + i + 3] = ch
        elif f == "climb":
            w = 11
            for row, x0, x1 in ((10, 0, 3), (7, 3, 6), (4, 6, 11)):
                for i in range(x0, x1):
                    g[row][x + i] = "#"
            for i in range(w):
                cap[x + i] = 1
            chests.append((x + 9, 3))
            perch.append((x + 7, 3))
        elif f == "trap":
            w = 5
            plates.append((x + 2, GROUND - 1))
        x += w + rnd.randint(4, 9)
    for i in range(end, lw):
        cap[i] = 1
    x = 1
    while x < lw - 1:
        seg, k = rnd.randint(3, 9), rnd.choice((0, 1, 1, 2))
        for i in range(x, min(lw - 1, x + seg)):
            for y in range(1, min(k, cap[i]) + 1):
                g[y][i] = "#"
        x += seg
    spots =[x for x in range(16, end) if g[GROUND][x] == "#" and g[GROUND - 1][x] == " "]
    picks = rnd.sample(spots, min((end - 14) // 19, len(spots)))
    pool = "hhzrmii" if lava else "cckw" if n == 1 else "cskwdd" if n >= 4 else "cskw"
    deck = list("hzrmi") * 3 + list("hi")
    if lava:
        rnd.shuffle(deck)
    enemies = [(deck[i % len(deck)] if lava else rnd.choice(pool), x, GROUND - 1) for i, x in enumerate(picks)]
    enemies += [(rnd.choice("hi" if lava else "ck" if n < 4 else "ckd"), px, py) for px, py in perch if rnd.random() < 0.35]
    if n >= 4:
        ground = [i for i, e in enumerate(enemies) if e[2] == GROUND - 1]
        for i in rnd.sample(ground, min(2 if lava else GOLEMS_PER_LEVEL, len(ground))):
            enemies[i] = ("l" if lava else rnd.choice("gl"), enemies[i][1], GROUND - 1)
    if rnd.random() < 0.5 and spots:
        chests.append((rnd.choice(spots), GROUND - 1))
    return {"grid": g, "lw": lw, "enemies": enemies, "door_x": lw - 4, "chests": chests, "plates": plates, "deco": deco,
            "gate_x": lw - 37 if boss else None, "boss": (lw - 12, GROUND - 1) if boss else None}
