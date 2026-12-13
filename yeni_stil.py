import math
import pygame

K = (26, 8, 30)
PAL = {
    "k": K, "w": (255, 255, 255),
    "1": (58, 62, 92), "2": (104, 112, 146), "3": (166, 176, 204), "4": (232, 238, 252),
    "r": (128, 8, 14), "R": (204, 36, 40), "p": (255, 112, 92),
    "s": (250, 220, 196), "S": (232, 176, 146), "d": (196, 128, 104), "q": (240, 140, 140),
    "h": (90, 48, 34), "H": (150, 92, 44),
    "b": (28, 36, 84), "B": (48, 78, 150), "c": (92, 132, 204),
    "g": (150, 96, 14), "G": (232, 182, 64), "y": (255, 240, 170),
    "o": (58, 26, 18), "O": (121, 71, 8),
}

WADE = {
    "head": [
        "........rRp.....",
        "......rrRRRp....",
        ".....12rRRR3....",
        "....1223rR443...",
        "...11223334432..",
        "...112233333432.",
        "...12hhHHHHhh32.",
        "...1hHHHHHHHHh2.",
        "...1hssHssHsss2.",
        "...1sskssssks1..",
        "...1sqssssssq1..",
        "....1sssdsssS1..",
        ".....1SSSSSS1...",
    ],
    "torso": [
        ".1234432.",
        "B123443cB",
        "BB12332cB",
        "BBB1221cB",
        "ggggGyGgg",
        "BBBBBBBcB",
        "BBcBBBcBB",
        "bBBbBBBbB",
    ],
    "leg": [
        "1221",
        "1221",
        "OOOO",
        "oOOO.",
        "oOOOO",
        "ooooo",
    ],
    "arm": [
        "234",
        "234",
        "BcB",
        "BcB",
        "BBB",
        "OOO",
        "OGO",
    ],
    "sword": [
        "..4..",
        ".434.",
        ".434.",
        ".434.",
        ".434.",
        ".434.",
        ".434.",
        ".434.",
        ".434.",
        ".434.",
        "gGyGg",
        "..h..",
        "..H..",
        "..G..",
    ],
}

ORC_PAL = dict(PAL)
ORC_PAL.update({
    "1": (40, 26, 22), "2": (84, 52, 34), "3": (130, 84, 48), "4": (176, 124, 70),
    "B": (64, 58, 52), "b": (36, 32, 30), "c": (98, 92, 82),
    "n": (40, 70, 30), "N": (70, 120, 50), "m": (110, 160, 70), "M": (164, 204, 104),
    "e": (255, 70, 40), "W": (240, 236, 220),
})
ORC = {
    "head": [
        "......rRr.......",
        ".....rRRRr......",
        "....nNrRrNm.....",
        "...nNmmmmmMm....",
        "..nNmmmmmmmMm...",
        "nnNmmmmmmmmmMmn.",
        ".nNkemmmmkemmn..",
        "..nNmmmmmmmmMn..",
        "..nNmWmmmmWmMn..",
        "..nNmWkkkkWmmn..",
        "...nNmmmmmmmn...",
        "....nnNNNNnn....",
    ],
    "torso": [
        "NmM2332MmN",
        "Nm123432mN",
        "Nm123432MN",
        ".n12332Mn.",
        ".gggGgggg.",
        ".BBBBBBcB.",
        ".BcBBBcBB.",
        ".bBBbBBbB.",
    ],
    "leg": [
        "bBBb",
        "bBBb",
        "1221",
        "11222",
        "12233",
        "11111",
    ],
    "arm": [
        "NmMm",
        "NmMm",
        "Nmmm",
        "NmMm",
        "2332",
        "NmmM",
        "NMMm",
    ],
    "sword": [
        "..344..",
        ".34443.",
        "3444443",
        "3443443",
        "34.H.43",
        "...H...",
        "...H...",
        "...h...",
        "...H...",
        "...H...",
        "...h...",
        "...H...",
        "...O...",
    ],
}

MERCHANT = [
    ".........1223...........",
    ".......112233332........",
    "......11223333432.......",
    ".....1122333334432......",
    "....11223333333443......",
    "...112230000000033......",
    "..oo1220sssssss0232oo...",
    ".oOO1200HHHHHHH00221OOo.",
    ".oOO120sskssskss0221OHo.",
    ".oOO120sqsssssqs0221OHo.",
    ".oOO1200sVVdVVs00221OHo.",
    ".oOO120VVWWWWWVV0221OHo.",
    ".oOO12VVWWWWWWWWV021OHo.",
    ".oOO12VWWWWkWWWWV021OHo.",
    ".oOO12VVWWWWWWWVV221OHo.",
    ".oOO122VVWWWWWVV3221OHo.",
    ".oOO1222VVVWVVV33221OHo.",
    ".oOO12223VVVVV333221OHo.",
    ".oOO122233gGg3333221OHo.",
    ".oOO12223ggyGg333221OHo.",
    "..oo122233gGg33332211o..",
    "...1122233333333332211..",
    "...112223333333333322...",
    "...1122233333333333221..",
    "..11222333333333333322..",
    "..11222333333333333322..",
    "..112222333333333332221.",
    ".1122222333333333332221.",
    ".1122222333333333333221.",
    ".11222223333333333322211",
    ".1111122222222222221111.",
    "...ooOO..........OOoo...",
]
MER_PAL = dict(PAL)
MER_PAL.update({
    "0": (16, 34, 24), "1": (30, 62, 40), "2": (52, 104, 62), "3": (88, 150, 82), "4": (150, 204, 116),
    "V": (128, 128, 146), "W": (214, 214, 226),
})
LANTERN = [
    ".k.",
    "kgk",
    "gyg",
    "yGy",
    "gyg",
    "kgk",
]

BAT_PAL = {"k": K, "1": (44, 16, 70), "2": (74, 32, 112), "3": (110, 56, 160), "4": (150, 92, 200),
           "e": (255, 230, 120), "w": (255, 255, 255)}
BAT = [
    [
        "1.................1",
        "21..............12.",
        "321....1.1....123..",
        ".3321..2224.12333..",
        "..33322ewe2233.....",
        "...3.32222.3.3.....",
        "........w.w........",
    ],
    [
        "...................",
        "...............111.",
        "211....1.1...12332.",
        "33321..2224.13333..",
        ".333322ewe2233.....",
        "..3..32222.3.......",
        "........w.w........",
    ],
    [
        "...................",
        "...................",
        ".......1.1.........",
        "....1..2224..1.....",
        ".1223322ewe22333.1.",
        "1233333.2222.33333.",
        "33.3.3..w.w.3..3.33",
    ],
    [
        "...................",
        "...................",
        ".......1.1.........",
        ".......2224........",
        "......22ewe22......",
        "....1232222.321....",
        "...12333w.w.3321...",
        "..123.3.....3.321..",
        "..2.3.........3.3..",
    ],
]


def grid(rows, pal):
    w = max(len(r) for r in rows)
    s = pygame.Surface((w, len(rows)), pygame.SRCALPHA)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in pal:
                s.set_at((x, y), pal[ch])
    return s


def outline(s, col=K):
    w, h = s.get_size()
    o = pygame.Surface((w + 2, h + 2), pygame.SRCALPHA)
    o.blit(s, (1, 1))
    pts = []
    for y in range(h + 2):
        for x in range(w + 2):
            if o.get_at((x, y))[3]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w + 2 and 0 <= ny < h + 2 and o.get_at((nx, ny))[3] > 100:
                    pts.append((x, y))
                    break
    for p in pts:
        o.set_at(p, col)
    return o


def part(rows, pal):
    return outline(grid(rows, pal))


def diag_sword(pal, n=10):
    s = pygame.Surface((n + 8, n + 8), pygame.SRCALPHA)
    x0, y0 = 4, n + 3
    for i in range(1, n + 1):
        s.set_at((x0 + i, y0 - i), pal["3"] if i < n else pal["4"])
        if i < n:
            s.set_at((x0 + i + 1, y0 - i), pal["4"])
    for j, c in zip(range(-2, 3), "gGyGg"):
        s.set_at((x0 + j, y0 + j), pal[c])
    for k, c in zip(range(1, 5), "hHhG"):
        s.set_at((x0 - k, y0 + k), pal[c])
    return outline(s), (x0 + 1 - 1 + 1, y0 + 1)


class Humanoid:
    def __init__(s, spec, pal):
        s.pal = pal
        s.head = part(spec["head"], pal)
        s.torso = part(spec["torso"], pal)
        s.leg = part(spec["leg"], pal)
        s.arm = part(spec["arm"], pal)
        s.sword = part(spec["sword"], pal)
        s.sword_h = pygame.transform.rotate(s.sword, -90)
        s.dsword, s.dgrip = diag_sword(pal)
        s.dsword_dn = pygame.transform.flip(s.dsword, False, True)
        s.arm_h = pygame.transform.rotate(s.arm, 90)
        s.tw = s.torso.get_width()
        s.hw = s.head.get_width()

    def frame(s, pose, i):
        W, H = 64, 56
        c = pygame.Surface((W, H), pygame.SRCALPHA)
        ax, gy = 26, 50
        bob = lx = ly = rx = ry = ab = af = 0
        lean = 0
        weapon = "up"
        arm_up = 0
        smear = False
        flash = False
        if pose == "idle":
            bob = (0, 0, 1, 1)[i]
            af = ab = bob
        elif pose == "walk":
            ph = i / 6 * math.tau
            lx = round(2 * math.sin(ph))
            rx = -lx
            ly = -1 if math.cos(ph) > 0.3 else 0
            ry = -1 if math.cos(ph) < -0.3 else 0
            bob = -1 if i in (1, 4) else 0
            ab, af = bob, bob
        elif pose == "attack":
            lean = (-1, -1, 2, 1)[i]
            rx = (0, 0, 2, 2)[i]
            lx = (0, 0, -1, -1)[i]
            weapon = ("back", "high", "fwd", "down")[i]
            arm_up = (-3, -6, 0, 1)[i]
            smear = i == 2
        elif pose == "jump":
            if i == 0:
                ly, lx, ry, rx = -3, -1, -2, 2
                ab, af = -1, -2
            else:
                ly, ry, lx, rx = 0, 1, -1, 1
                ab = af = -3
        elif pose == "bow":
            weapon = "bow"
            rx, lx = 1, -1
        elif pose == "hurt":
            lean = -2
            rx, lx = -1, -2
            bob = 1
            weapon = "back"
            arm_up = -1
            flash = i == 1
        legh = s.leg.get_height()
        th = s.torso.get_height()
        legy = gy - legh + 1
        ty = legy - th + 3 + bob
        hy = ty - s.head.get_height() + 3
        tx = ax - s.tw // 2 + lean
        hx = ax - s.hw // 2 + 2 + lean
        c.blit(s.arm, (tx - 2, ty + ab))
        c.blit(s.leg, (ax - 5 + lx, legy + ly))
        c.blit(s.leg, (ax - 1 + rx, legy + ry))
        c.blit(s.torso, (tx, ty))
        hand = (tx + s.tw - 2, ty + s.arm.get_height() - 2 + af + arm_up)
        if weapon == "bow":
            c.blit(s.arm_h, (tx + s.tw - 3, ty + 2))
            hx, hy = tx + s.tw + s.arm_h.get_width() - 3, ty + 4
            c.blit(bow_img(s.pal, i), (hx - 5, hy - 9))
        elif weapon == "fwd":
            c.blit(s.arm_h, (tx + s.tw - 3, ty + 2))
            hand = (tx + s.tw + s.arm_h.get_width() - 4, ty + 3)
            c.blit(s.sword_h, (hand[0] - 2, hand[1] - s.sword_h.get_height() // 2 + 1))
        else:
            if weapon == "up":
                c.blit(s.sword, (hand[0] - s.sword.get_width() // 2 + 2, hand[1] - s.sword.get_height() + 4))
            elif weapon == "high":
                c.blit(s.sword, (hand[0] - s.sword.get_width() // 2 + 1, hand[1] - s.sword.get_height() + 3))
            elif weapon == "back":
                f = pygame.transform.flip(s.dsword, True, False)
                c.blit(f, (hand[0] - f.get_width() + 5, hand[1] - f.get_height() + 5))
            elif weapon == "down":
                c.blit(s.dsword_dn, (hand[0] - 4, hand[1] - 5))
            c.blit(s.arm, (tx + s.tw - 4, ty + af + arm_up))
        c.blit(s.head, (hx, hy))
        if weapon == "high":
            c.blit(s.sword, (hand[0] - s.sword.get_width() // 2 + 3, hand[1] - s.sword.get_height() + 3))
            c.blit(s.arm, (tx + s.tw - 4, ty + af + arm_up))
        if smear:
            cx, cy = tx + s.tw - 2, ty + 3
            for a in range(-70, 75, 3):
                for r, col in ((20, (255, 255, 255, 230)), (19, (200, 230, 255, 170)), (18, (140, 190, 255, 110))):
                    x = cx + round(r * math.cos(math.radians(a)) * 0.9)
                    y = cy + round(r * math.sin(math.radians(a)) * 0.8)
                    if 0 <= x < W and 0 <= y < H and not c.get_at((x, y))[3]:
                        c.set_at((x, y), col)
        if flash:
            for y in range(H):
                for x in range(W):
                    q = c.get_at((x, y))
                    if q[3]:
                        c.set_at((x, y), (255, 255, 255, q[3]))
        return c


def bow_img(pal, i):
    s = pygame.Surface((16, 17), pygame.SRCALPHA)
    cx, cy = 5, 8
    pull = (2, 4, 0)[i]
    for y in range(-7, 8):
        x = cx + round(3 * math.sqrt(max(0, 1 - (y / 7.5) ** 2)))
        s.set_at((x, cy + y), pal["H"] if y < 0 else pal["h"])
        if abs(y) < 2:
            s.set_at((x + 1, cy + y), pal["g"])
    top, bot, mid = (cx, cy - 7), (cx, cy + 7), (cx - pull, cy)
    pygame.draw.line(s, (230, 230, 240), top, mid)
    pygame.draw.line(s, (230, 230, 240), bot, mid)
    if i < 2:
        pygame.draw.line(s, pal["H"], (mid[0], cy), (cx + 8, cy))
        s.set_at((cx + 9, cy), pal["4"])
        s.set_at((cx + 8, cy - 1), pal["3"])
        s.set_at((cx + 8, cy + 1), pal["3"])
        s.set_at((mid[0], cy - 1), pal["R"])
    return outline(s)


def place(img, W=64, H=56, ax=27, gy=51):
    r = img.get_bounding_rect()
    c = pygame.Surface((W, H), pygame.SRCALPHA)
    c.blit(img, (ax - r.centerx, gy - r.bottom), r)
    return c


def death_frames(h):
    a = h.frame("hurt", 0)
    k = pygame.Surface(a.get_size(), pygame.SRCALPHA)
    k.blit(a, (-1, 4))
    lie = place(pygame.transform.rotate(h.frame("idle", 0), 90))
    return [a, k, lie, lie, lie]


def blob(i):
    sq = (0, 1, 2, 1)[i]
    rx, ry = 11 + sq, 9 - sq
    W, H = 32, 24
    s = pygame.Surface((W, H), pygame.SRCALPHA)
    cx, cy = 16, H - 2 - ry
    tones = [(90, 4, 14), (148, 10, 22), (206, 34, 40), (250, 92, 84)]
    for y in range(H):
        for x in range(W):
            dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            if dy > 0:
                dy *= 0.8
            d = dx * dx + dy * dy
            if d <= 1:
                l = 1 - d - 0.6 * (dx + dy) * 0.6
                t = 0 if l < 0.15 else 1 if l < 0.5 else 2 if l < 0.95 else 3
                s.set_at((x, y), tones[t])
    for x in range(W):
        y = H - 2
        if s.get_at((x, y - 1))[3]:
            s.set_at((x, y), tones[0])
    ey = cy - 1
    for ex in (cx - 4, cx + 3):
        for p, col in (((0, 0), K), ((1, 0), K), ((0, 1), K), ((1, 1), K), ((0, 0), (255, 255, 255))):
            s.set_at((ex + p[0], ey + p[1]), col)
    for x in range(cx - 3, cx + 4):
        s.set_at((x, cy + 3), K)
    for x in (cx - 2, cx + 1):
        s.set_at((x, cy + 4), (255, 240, 220))
    s.set_at((cx - 6, cy - ry + 3), (255, 220, 210))
    s.set_at((cx - 5, cy - ry + 2), (255, 220, 210))
    if i == 2:
        s.set_at((cx - rx - 1, H - 3), tones[1])
        s.set_at((cx + rx + 1, H - 4), tones[1])
    return outline(s)


def merchant(i, talk=False):
    m = grid(MERCHANT, MER_PAL)
    if talk and i % 2:
        m.set_at((11, 13), K)
        m.set_at((12, 13), K)
        m.set_at((11, 14), (120, 30, 30))
    m = outline(m)
    W, H = 40, 44
    c = pygame.Surface((W, H), pygame.SRCALPHA)
    bob = (0, 0, 1, 1)[i % 4]
    c.blit(m, (6, H - m.get_height() + bob - 1))
    lan = outline(grid(LANTERN, PAL))
    sw = (0, 1, 0, -1)[i % 4]
    if talk:
        sw = (0, -1)[i % 2]
    lx, ly = 30 + sw, 22 + bob
    for y in range(ly - 4, ly):
        c.set_at((31, y), (60, 40, 30))
    glow = pygame.Surface((W, H), pygame.SRCALPHA)
    for r, a in ((9, 30), (6, 50), (4, 70)):
        pygame.draw.circle(glow, (255, 210, 120, a), (lx + 2, ly + 4), r)
    c.blit(glow, (0, 0))
    c.blit(lan, (lx, ly))
    return c


def bat(i):
    return outline(grid(BAT[i], BAT_PAL))


def game_sheets():
    def pack(frames, sc, ax, gy):
        return ([pygame.transform.scale_by(f, sc) for f in frames], -ax * sc, -gy * sc)

    out = {}
    for key, spec, pal in (("hero", WADE, PAL), ("k", ORC, ORC_PAL)):
        h = Humanoid(spec, pal)
        fr = lambda p, n: [h.frame(p, i) for i in range(n)]
        at = fr("attack", 4)
        out[key] = {
            "idle": pack(fr("idle", 4), 2, 27, 51),
            "walk": pack(fr("walk", 6), 2, 27, 51),
            "attack01": pack([at[1], at[2], at[2], at[3], at[3], at[3]], 2, 27, 51),
            "attack02": pack([at[0], at[1], at[1], at[1], at[2], at[3]], 2, 27, 51),
            "attack03": pack([h.frame("bow", 0), h.frame("bow", 1), h.frame("bow", 1), h.frame("bow", 2)], 2, 27, 51),
            "hurt": pack(fr("hurt", 2), 2, 27, 51),
            "death": pack(death_frames(h), 2, 27, 51),
            "jump": pack(fr("jump", 2), 2, 27, 51),
        }
        if key == "k":
            out[key]["attack01"] = pack([at[0], at[1], at[1], at[1]], 2, 27, 51)
            out[key]["attack02"] = pack([at[2], at[2], at[3]], 2, 27, 51)
    bl = [blob(i) for i in range(4)]
    dead = []
    for f in (0.7, 0.45, 0.25):
        w, hh = bl[2].get_size()
        sq = pygame.transform.scale(bl[2], (int(w * (1 + (1 - f) * 0.4)), max(2, int(hh * f))))
        c = pygame.Surface((w + 12, hh), pygame.SRCALPHA)
        c.blit(sq, ((w + 12 - sq.get_width()) // 2, hh - sq.get_height()))
        dead.append(c)
    padded = []
    for f in bl:
        c = pygame.Surface((f.get_width() + 12, f.get_height()), pygame.SRCALPHA)
        c.blit(f, (6, 0))
        padded.append(c)
    out["c"] = {"idle": pack(padded, 2, 23, 25), "walk": pack(padded, 2, 23, 25),
                "hurt": pack([padded[2]], 2, 23, 25), "death": pack(dead, 2, 23, 25)}
    return out


def merchant_frames(sc=4):
    fr = [merchant(i) for i in range(4)] + [merchant(i, True) for i in range(2)]
    r = fr[0].get_bounding_rect().unionall([f.get_bounding_rect() for f in fr[1:]])
    return [pygame.transform.scale_by(f.subsurface(r), sc) for f in fr], ((31 - r.x) * sc, (26 - r.y) * sc)


def sheet(path, scale=4):
    pygame.font.init()
    f = pygame.font.SysFont("segoeui,arial", 22, bold=True)
    wade = Humanoid(WADE, PAL)
    orc = Humanoid(ORC, ORC_PAL)
    rows = [
        ("Wade - bekleme", [wade.frame("idle", i) for i in range(4)]),
        ("Wade - yürüme", [wade.frame("walk", i) for i in range(6)]),
        ("Wade - saldırı", [wade.frame("attack", i) for i in range(4)]),
        ("Wade - zıplama / hasar", [wade.frame("jump", i) for i in range(2)] + [wade.frame("hurt", i) for i in range(2)]),
        ("Satıcı - bekleme / konuşma", [merchant(i) for i in range(4)] + [merchant(i, True) for i in range(2)]),
        ("Kan Canavarı", [blob(i) for i in range(4)]),
        ("Ork - yürüme / saldırı", [orc.frame("walk", i) for i in (0, 2, 3, 5)] + [orc.frame("attack", i) for i in range(4)]),
        ("Yarasa", [bat(i) for i in range(4)]),
    ]
    crops = []
    for name, frs in rows:
        r = frs[0].get_bounding_rect()
        for fr in frs[1:]:
            r = r.union(fr.get_bounding_rect())
        r.inflate_ip(2, 2)
        crops.append((name, [fr.subsurface(r.clip(fr.get_rect())) for fr in frs]))
    W = max(48 + sum(fr.get_width() * scale + 12 for fr in frs) for _, frs in crops)
    H = sum(80 + frs[0].get_height() * scale for _, frs in crops) + 20
    out = pygame.Surface((W, H))
    out.fill((34, 26, 44))
    y = 20
    for name, frs in crops:
        out.blit(f.render(name, True, (255, 230, 170)), (24, y))
        y += 40
        x = 24
        for fr in frs:
            big = pygame.transform.scale_by(fr, scale)
            pygame.draw.rect(out, (48, 40, 64), (x, y, big.get_width(), big.get_height()))
            out.blit(big, (x, y))
            x += big.get_width() + 12
        y += big.get_height() + 40
    pygame.image.save(out, path)
    return out


if __name__ == "__main__":
    import sys
    sheet(sys.argv[1] if len(sys.argv) > 1 else "yeni_stil_onizleme.png")
