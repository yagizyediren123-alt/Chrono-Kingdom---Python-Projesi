import math
import os
import random
import sys

import pygame

from hud import orb
from intro import Intro
from kamp import Camp, item_icons
from envanter import Inventory
from sfx import Audio
from pixfont import PixelFont
from tiles import Tiles, backdrop, backdrop2
from yeni_stil import bat as yeni_bat, game_sheets
from wade import hole_art, wade_sheets
from magara import Cave
from lav import LavaCave
import lavmob
from sahne import Outro
from saat import ClockRoom
from chronos import chronos_art
from mobs import mob_extras, mob_sheets
from tuslar import ACTIONS, LABEL, Keys

W, H, T, FPS = 960, 540, 32, 60
GRAV, MAXFALL = 1900, 950
LH, GROUND, LAST_LEVEL, BOSS_LEVEL = 17, 13, 10, 5
TITLE, SUBTITLE, HERO = "CHRONO KINGDOM", "Krallığın Kalbi", "Wade Chrono Santess"
WEAPONS = {"basic": (5, (235, 235, 245), "Kılıç", "sword"), "red": (10, (230, 50, 50), "Kırmızı Kılıç", "sword"),
           "hammer": (15, (190, 150, 255), "Savaşın Kudreti", "hammer"), "bow": (5, (160, 105, 55), "Yay", "bow"),
           "lion": (10, (245, 190, 40), "Aslanın Yayı", "bow"), "frost": (8, (150, 220, 255), "Buzun Yayı", "bow"),
           "banner": (20, (220, 56, 48), "Kraliyet Sancağı", "banner")}
SKILL_CD = {"hammer": 10, "lion": 15, "frost": 12, "banner": 30}
SKILL_NAME = {"hammer": "Dönüş", "lion": "Aslan Kükremesi", "frost": "Buz Yağmuru", "banner": "Süvari Hücumu"}
RIDERS, RIDER_DMG, RIDER_SPD = 4, 20, 560
ARROWS = {"normal": ("Normal Ok", (235, 235, 235)), "fire": ("Ateş Oku", (255, 120, 40)), "ice": ("Buz Oku", (140, 220, 255)),
          "poison": ("Zehir Oku", (120, 220, 70)), "elec": ("Elektrik Oku", (255, 240, 90))}
ENEMY_HP = 20
ENEMY_HPS = {"g": 200, "l": 200, "d": 80}
REWARD = {"g": 60, "l": 60, "d": 40}
GOLD_REWARD = {"g": 40, "l": 40, "d": 30}
ENEMY_CFG = {"c": (52, 40, 15), "s": (40, 78, 15), "k": (40, 80, 15), "w": (34, 80, 15),
             "g": (88, 84, 20), "l": (88, 84, 20), "d": (84, 96, 20)}
ENEMY_CFG.update(lavmob.CFG)
ENEMY_HPS.update(lavmob.HPS)
REWARD.update({k: v[0] for k, v in lavmob.REW.items()})
GOLD_REWARD.update({k: v[1] for k, v in lavmob.REW.items()})
BW, BH = 110, 150
BOSS_HP, GOLEMS_PER_LEVEL, SHOCK_CD, TS_KNIVES = 250, 3, (5.0, 6.0), 8
PRICES = {"hp_pot": 50, "mp_pot": 50, "red": 100, "hammer": 150, "bow": 80, "lion": 250, "frost": 200,
          "banner": 300, "fire": 30, "ice": 30, "poison": 30, "elec": 30,
          "helm": 120, "chest": 200, "gloves": 80, "boots": 100}
ARMOR = {"helm": ("Demir Miğfer", 0.08), "chest": ("Demir Göğüslük", 0.15), "gloves": ("Demir Eldiven", 0.06),
         "boots": ("Demir Çizme", 0.06)}
NAMES = {"hp_pot": "Can İksiri", "mp_pot": "Mana İksiri", **{k: v[2] for k, v in WEAPONS.items()},
         **{k: v[0] for k, v in ARROWS.items() if k != "normal"}, **{k: v[0] for k, v in ARMOR.items()}}


def norm(text):
    return " ".join(text.translate(str.maketrans("ıİIşŞğĞüÜöÖçÇ", "iiissgguuoocc")).lower().split())


CODES = {norm(v): k for k, v in NAMES.items()}
PAL = {"K": (20, 16, 36), "H": (176, 80, 40), "h": (232, 140, 72), "S": (252, 200, 160), "s": (204, 136, 104),
       "E": (24, 24, 72), "B": (16, 104, 232), "b": (8, 56, 160), "W": (248, 248, 248), "L": (140, 80, 32),
       "P": (64, 52, 100), "O": (124, 64, 28), "G": (252, 192, 56), "X": (110, 110, 128)}
EPAL = {"K": (20, 16, 36), "X": (188, 188, 204), "D": (72, 72, 96), "R": (232, 40, 48), "M": (132, 56, 200),
        "W": (248, 248, 248), "G": (48, 184, 72), "g": (24, 120, 56), "Y": (252, 196, 40), "y": (184, 124, 20),
        "C": (56, 200, 252), "c": (24, 104, 200)}
ENEMY_SPR = {
    "c": ["..K.......KK....", ".KXK.....KXXK...", ".KXK......KXK...", "..KXK....KXK....", "...KXKKKKXK.....",
          "KK.KXXXXXXXK.KK.", "KXKXXKXXXKXXKXXK", "KXXXXKXXXKXXXXK.", ".KKXXXXXXXXXKK..", "...KXXXXXXXXK...",
          "....KKKKKKKK...."],
    "s": ["....KKKKKK......", "..KKRRRRRRKK....", ".KRRRRRRRRRRK...", "KRRKKKKKRRRRRK..", "KRKMMMMMKRRRRK..",
          "KRKMMWMMMKRRK...", "KRKMMMMMMKRK....", "KRRKMMMMKRRK....", ".KRRKKKKRRK.....", "..KKRRRRKK......",
          "....KKGGK.......", ".....KGK........", "..KK.KGK..KK....", ".KGGKKGKKGGK....", "KGGGGKGKGGGGK...",
          ".KKGGKGKGGKK....", "...KKKGKKK......", "....KKKKK......."],
    "k": ["..........KRRRK.", ".........KRKKK..", "..........KRK...", "......KKKKKDK...", "....KKDDDDDDDK..",
          "..KKDDDDDRDDDK..", ".KDDDDDDRRRDDK..", "KKKKKKDDDRDDDK..", ".KRRRKKDDDDDK...", "..KKKKDDDDKK....",
          "...KKKKKKK......", ".KMMKXXXXXKMMK..", "KMMMKXXKXXKMMMK.", "KXXKXXKKKXXKXXK.", "KXXKXXXKXXXKXXK.",
          "KXXKXXXKXXXKXXK.", ".KK.KXXXXXXK.KK.", "....KMMKKMMK....", "....KMMK.KMMK...", "....KMK...KMK...",
          "...KXXK..KXXK...", "..KXXXK..KXXXK..", "..KKKKK..KKKKK.."],
    "w": ["......KKKKK...", "....KKGGGGGK..", "..KKGGGKKKGGK.", ".KGGGGGGKGGGGK", "KGKKKKKGGGGGGK",
          "KGKMMMMKKGGGGK", "KGGKMMMMMKGGK.", ".KGGKKKKKGGGK.", "..KKKKGGGGGK..", "......KGGGGK..",
          ".....KGGgGK...", ".....KGgGGK...", "......KGGgGK..", "......KGgGGK..", ".....KGGgGK...",
          ".....KGgGGK...", "......KGGgGK..", "......KGgGGK..", ".....KGGgGK...", ".....KGgGGK...",
          "......KGGgGK..", "......KGgGGK..", ".....KGGgGK...", ".....KKKKKK..."],
}
NPAL = {"O": (34, 26, 44), "w": (250, 250, 250), "R": (236, 74, 72), "r": (172, 40, 54), "M": (164, 94, 224),
        "V": (116, 214, 104), "v": (62, 154, 72), "u": (34, 98, 54)}
PLANT = [".....OOOOOO.....", "...OORRRRRROO...", "..ORRRRRRRRRRO..", ".ORRrOOOOOOrRRO.", ".ORrOMwMMwMOrRO.",
         "ORRrOMMMMMMOrRRO", "ORRrOMMMMMMOrRRO", ".ORrOMwMMwMOrRO.", ".ORRrOOOOOOrRRO.", "..ORRRrrrrRRRO..",
         "...OOORRRROOO...", "......OVvO......", "...OO.OVvO.OO...", "..OVVOOVvOOVVO..", ".OVvVVOVvOVVvVO.",
         "..OOvVOVvOVvOO..", "....OOOVvOOO....", ".....OVvVvO.....", "....OOOOOOOO...."]
WORM = ["...OOOOO....", "..OVVVVVO...", ".OVVOOOVVO..", "OVVOMMMOVVO.", "OVOMwMwMOVO.", "OVOMMMMMOVO.",
        "OVVOMMMOVVO.", ".OvVOOOVvO..", "..OvVVVvO...", "..OVvvvVO...", "..OOOOOOO...", "..OVVVVVO...",
        "..OvVVVvO...", "..OOOOOOO...", "..OVVVVVO...", "..OvVVVvO...", "..OOOOOOO...", "..OVVVVVO...",
        "..OvuuuvO...", "...OOOOO...."]
HAMMER = ["....K......", "...KWK.....", "KKKKKKKKKK.", "KXXXKWKXXK.", "KXXXXKXXXXK", "KXXXXKXXXXK",
          "KXXXKWKXXK.", "KKKKKKKKKK.", "....KLK....", "....KLK....", "....KLK....", "....KLK....",
          "....KLK....", "....KLK....", "...KGGGK...", "....KGK....", ".....K....."]
SWORD = ["..K.", ".KWK", ".KWK", ".KWK", ".KWK", ".KWK", ".KWK", ".KWK", ".KWK", "KGGK", ".KLK", ".KLK", "..K."]
BOW = ["KK....", "KWK...", ".KWK..", ".KWK..", "..KWK.", "..KWK.", "..KWK.", "..KGK.", "..KGK.", "..KWK.",
       "..KWK.", "..KWK.", ".KWK..", ".KWK..", "KWK...", "KK...."]
BANNER = ["..KKKKKKK..", ".KYYYYYYYK.", "..KKKBKKK..", "KKKKKBKKKKK", "KBRRRRRRRBK", ".KRRRyRRRK.", ".KRRyyyRRK.",
          ".KRyRyRyRK.", ".KRRyyyRRK.", ".KRRRyRRRK.", ".KRRyRyRRK.", ".KDRRRRRDK.", "..KDRRRDK..", "...KDBDK...",
          "....KBK....", "....KBK....", "....KBK....", "....KBK....", "...KKBKK...", "....KKK...."]
BANNER_PAL = {"R": (214, 52, 48), "D": (150, 30, 36), "Y": (250, 196, 40), "y": (255, 232, 90), "B": (120, 80, 50)}
BOW_GRIP = {"bow": (90, 60, 30), "lion": (220, 50, 40), "frost": (240, 250, 255)}
HERO_TOP = [
    "........KK........", "....KK.KhHK..KK...", "...KhHKHhHHKKHK...", "..KHhHHHHHHHHHK...", ".KHHHHhHHHHHHHHK..",
    "KHHHHHHHHHHHHHHHK.", ".KKHHHHHHHHHHHHHKK", "..KHHHHSSSSSHHHK..", "..KHHHSSSSKKSHK...", "..KHHSSSSSWESSK...",
    "...KHSSSSSWESSK...", "...KsSSSSSSSSsK...", "....KsSSSSKKSK....", ".....KssSSSSK.....", "....KKBWWWBKK.....",
    "...KBBBWWWBBBK....", "..KBBbBBWBBBbBK...", "..KBbBBBWBBBBbK...", "..KBbBBBBBBBBbK...", "..KSKBBBBBBBKSK...",
    "..KSKBLLLLLBKSK...", "...K.KBBBBBK.K....",
]
LEGS = {
    "idle": [".....KPPPPPPK.....", ".....KPPKKPPK.....", ".....KPPK.KPPK....", ".....KPPK.KPPK....",
             ".....KPK...KPK....", ".....KOOK..KOOK...", "....KOOOK..KOOOK..", "....KKKKK..KKKKK.."],
    "run": [".....KPPPPPPK.....", "....KPPKKKPPK.....", "...KPPK...KPPK....", "..KPPK.....KPPK...",
            "..KPK.......KPK...", ".KOOK.......KOOK..", "KOOOK.......KOOOK.", "KKKKK.......KKKKK."],
    "jump": [".....KPPPPPPK.....", ".....KPPKKPPPK....", "....KPPK..KPPK....", "....KPPK..KOOK....",
             "....KOOK..KOOOK...", "...KOOOK..KKKKK...", "...KKKKK..........", ".................."],
}


def shade(c, d):
    return tuple(max(0, min(255, v + d)) for v in c)


def sprite(rows, pal, scale=2):
    surf = pygame.Surface((max(len(r) for r in rows), len(rows)), pygame.SRCALPHA)
    at = lambda x, y: rows[y][x] if 0 <= y < len(rows) and 0 <= x < len(rows[y]) else "."
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c in pal:
                col = pal[c]
                if c != "K":
                    col = shade(col, 40) if at(x, y - 1) in ".K" else shade(col, -45) if at(x, y + 1) in ".K" else col
                surf.set_at((x, y), col)
    return pygame.transform.scale_by(surf, scale)


def rim(img, col=(150, 190, 255), d=2):
    img = img.copy()
    w, h = img.get_size()
    on = lambda x, y: 0 <= x < w and 0 <= y < h and img.get_at((x, y)).a > 0
    edge = [(x, y) for x in range(w) for y in range(h) if on(x, y) and (not on(x - d, y) or not on(x, y - d))]
    for x, y in edge:
        c = img.get_at((x, y))
        img.set_at((x, y), ((c.r + col[0]) // 2, (c.g + col[1]) // 2, (c.b + col[2]) // 2, c.a))
    return img


GLOWS = {}


def glow(r, col):
    k = (r, col)
    if k not in GLOWS:
        g = pygame.Surface((r * 2, r * 2))
        for i in range(r, 0, -2):
            f = (1 - i / r) ** 1.5
            pygame.draw.circle(g, [int(v * f) for v in col], (r, r), i)
        GLOWS[k] = g
    return GLOWS[k]


def band_glow(r, col):
    k = (r, col)
    if k not in BGLOWS:
        g = pygame.Surface((r * 2, r * 2))
        for y in range(r * 2):
            for x in range(r * 2):
                d = math.hypot(x - r + 0.5, y - r + 0.5) / r
                if d < 1:
                    f = (1 - d) ** 1.2 * 4
                    lv = min(4, int(f) + (1 if f % 1 > 0.5 and (x + y) % 2 else 0)) / 4
                    g.set_at((x, y), [int(v * lv) for v in col])
        BGLOWS[k] = g
    return BGLOWS[k]


ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
AMB = (44, 42, 64)
AMB2 = (54, 48, 92)
GFX2 = True
BGLOWS = {}
CRY = ((80, 220, 255), (190, 110, 255), (110, 255, 170))


def flat(rows, pal, scale):
    w = max(len(r) for r in rows)
    surf = pygame.Surface((w, len(rows)), pygame.SRCALPHA)
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c in pal:
                surf.set_at((x, y), pal[c])
    return pygame.transform.scale_by(surf, scale)


def mirror(rows):
    return [r + r[::-1] for r in rows]


def font(size, bold=False):
    for n in ("segoeui", "arial", "dejavusans"):
        f = pygame.font.match_font(n, bold=bold)
        if f:
            return pygame.font.Font(f, size)
    return pygame.font.Font(None, size + 6)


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


def make_level(n):
    if n == BOSS_LEVEL:
        return boss_level()
    rnd = random.Random(n * 7919)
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

class Body:
    def __init__(s, x, y, w, h):
        s.x, s.y, s.w, s.h = float(x), float(y), w, h
        s.vx = s.vy = 0.0
        s.ground = False

    @property
    def rect(s):
        return pygame.Rect(int(s.x), int(s.y), s.w, s.h)

    @property
    def cx(s):
        return s.x + s.w / 2

    @property
    def cy(s):
        return s.y + s.h / 2


class Proj:
    def __init__(s, x, y, vx, vy, r=7, dmg=15, grav=0, wave=False, color=(255, 130, 50), friendly=False,
                 kind="ball", pierce=False, ghost=False, life=5.0, elem=None, chill=False):
        s.x, s.y, s.vx, s.vy, s.r, s.dmg, s.grav, s.wave, s.color = x, y, vx, vy, r, dmg, grav, wave, color
        s.friendly, s.kind, s.pierce, s.ghost, s.life, s.elem, s.chill = friendly, kind, pierce, ghost, life, elem, chill
        s.dead, s.hits = False, set()


class Player:
    def __init__(s):
        s.maxmp = 100
        s.hp, s.mp = 100, 100.0
        s.gold = s.exp = 0
        s.hp_pot = s.mp_pot = 1
        s.sword, s.weapons = "basic", ["basic"]
        s.ammo = {k: 0 for k in ARROWS if k != "normal"}
        s.arrow = "normal"
        s.armor, s.bag = set(), []
        s.place(0, 0)

    def place(s, x, y):
        s.b = Body(x, y, 24, 56)
        s.facing = 1
        s.iframes = s.coyote = s.jbuf = s.dash_t = s.dash_cd = s.atk_t = s.atk_cd = s.stun = s.bow_t = 0.0
        s.block_t = -1.0
        s.spin_t = s.spin_tick = s.flip_t = 0.0
        s.djump = True
        s.cds = {k: 0.0 for k in SKILL_CD}
        s.slam = False
        s.atk_dir, s.air_dash, s.hit = "side", True, set()
        s.safe = (x, y)

    def save(s):
        return s.gold, s.exp, s.hp_pot, s.mp_pot, s.sword, list(s.weapons), dict(s.ammo), s.arrow, set(s.armor), list(s.bag)

    def load(s, d):
        s.gold, s.exp, s.hp_pot, s.mp_pot, s.sword, weapons, ammo, s.arrow, armor, bag = d
        s.weapons, s.ammo, s.armor, s.bag = list(weapons), dict(ammo), set(armor), list(bag)
        s.hp, s.mp = s.maxhp, s.maxmp

    @property
    def lvl(s):
        return 1 + s.exp // 100

    @property
    def maxhp(s):
        return 100 + 10 * (s.lvl - 1)

    @property
    def dmg(s):
        return WEAPONS[s.sword][0] + s.lvl - 1

    def slots(s):
        return s.bag + [k for k in ("hp_pot", "mp_pot") if getattr(s, k) > 0] + [k for k, v in s.ammo.items() if v > 0]

    def needs_slot(s, k):
        if k in WEAPONS:
            return len(s.weapons) >= 3
        if k in ARMOR:
            return False
        return (s.ammo[k] if k in s.ammo else getattr(s, k)) <= 0

    @property
    def defense(s):
        return sum(ARMOR[k][1] for k in s.armor)

    @property
    def kind(s):
        return WEAPONS[s.sword][3]

    def attack_rect(s):
        b = s.b
        if s.atk_dir == "up":
            return pygame.Rect(b.cx - 30, b.y - 52, 60, 58)
        if s.atk_dir == "down":
            return pygame.Rect(b.cx - 30, b.y + b.h - 6, 60, 58)
        return pygame.Rect(b.cx if s.facing > 0 else b.cx - 64, b.cy - 30, 64, 52)


class Mob:
    def init_status(s):
        s.burn = s.poison = s.dot = s.frozen = s.flash = s.stun = 0.0
        s.chill = 0


class Enemy(Mob):
    def __init__(s, kind, tx, ty):
        w, h, s.dmg = ENEMY_CFG[kind]
        s.kind = kind
        s.hp = s.maxhp = ENEMY_HPS.get(kind, ENEMY_HP)
        s.b = Body(tx * T + (T - w) / 2, ty * T + T - h, w, h)
        s.dir = random.choice((-1, 1))
        s.state = {"s": "idle", "w": "under", "m": "under"}.get(kind, "patrol")
        s.t = s.cd = s.kx = s.leap = 0.0
        s.rise = 0.0 if kind in "wm" else 1.0
        s.phase = random.uniform(0, 6.28)
        s.init_status()

    @property
    def hittable(s):
        return s.rise > 0.5


class Boss(Mob):
    NAME = "CHRONOS"

    def __init__(s, tx, ty):
        s.b = Body(tx * T, ty * T + T - BH, BW, BH)
        s.b.drop = True
        s.hp = s.maxhp = BOSS_HP
        s.state, s.t, s.dir, s.last, s.volleys = "sleep", 0.0, -1, None, 0
        s.since_ts, s.rewound, s.chits = 0, False, 0
        s.ps, s.at, s.wake_at, s.rw_at, s.rage_at = None, 0.0, -9.0, -9.0, None
        s.init_status()

    @property
    def rage(s):
        return 1.35 if s.hp <= s.maxhp / 2 else 1.0


class Game:
    def __init__(s):
        pygame.mixer.pre_init(44100, -16, 2, 256)
        pygame.init()
        s.audio = Audio()
        s.ses = s.audio.play
        pygame.display.set_caption(f"{TITLE}: {SUBTITLE}")
        pygame.display.set_icon(pygame.transform.scale(pygame.image.load(os.path.join(ASSETS, "kalp.png")), (32, 32)))
        s.screen = pygame.display.set_mode((W, H), pygame.SCALED)
        s.clock = pygame.time.Clock()
        s.hero = {}
        for k, legs in LEGS.items():
            img = rim(sprite(HERO_TOP + legs, PAL))
            s.hero[k] = (img, pygame.transform.flip(img, True, False))
        s.wsprites = {}
        for k, (_, c, _, kind) in WEAPONS.items():
            rows = HAMMER if kind == "hammer" else BOW if kind == "bow" else BANNER if kind == "banner" else SWORD
            s.wsprites[k] = sprite(rows, {**PAL, "W": c, "G": BOW_GRIP.get(k, PAL["G"]), **(BANNER_PAL if kind == "banner" else {})})
        s.sheets = {}
        knight, s.mimg = mob_extras()
        s.knight = {1: knight, -1: [pygame.transform.flip(f, True, False) for f in knight]}
        levels = ((70, 52, 18), (44, 32, 12), (24, 17, 6))
        ghost = [[pygame.mask.from_surface(f).to_surface(setcolor=c, unsetcolor=(0, 0, 0)) for f in knight] for c in levels]
        s.knight_ghost = {1: ghost, -1: [[pygame.transform.flip(f, True, False) for f in lv] for lv in ghost]}
        s.icons = {}
        for k, sw in s.wsprites.items():
            img = pygame.transform.rotate(sw, -45)
            s.icons[k] = pygame.transform.scale_by(img, 44 / max(img.get_size()))
        s.weapon_art = {}
        for k in WEAPONS:
            fp = os.path.join(ASSETS, f"silah_{k}.png")
            if os.path.exists(fp):
                s.weapon_art[k] = pygame.image.load(fp).convert_alpha()
                s.icons[k] = pygame.transform.scale_by(s.weapon_art[k], 3)
        s.esprites = {}
        for k, rows in ENEMY_SPR.items():
            img = flat({"s": PLANT, "w": WORM}[k], NPAL, 3) if k in "sw" else sprite(rows, EPAL, 3)
            img = rim(img, (190, 160, 255), 3)
            s.esprites[k] = (img, pygame.transform.flip(img, True, False))
        s.cart, s.cimg, s.chud = chronos_art()
        s.cimg.update(s.mimg)
        s.scythes = []
        s.sheets.update(game_sheets())
        s.sheets.update(mob_sheets())
        lsh, s.ms = lavmob.sheets()
        s.sheets.update(lsh)
        limg, s.scythe, lfx = lavmob.extras()
        s.cimg.update(limg)
        s.cart.update(lfx)
        s.wade, s.arrow_img = wade_sheets(WEAPONS)
        s.sheets["hero"] = s.wade["red"]
        s.dive = s.wade.pop("dive")
        s.hole, s.hole_arrow = hole_art()
        s.spin_img = pygame.transform.rotate(pygame.transform.scale_by(s.weapon_art["hammer"], 3), -45)
        s.slam_at = -9.0
        s.atk_at = s.bow_at = -9.0
        s.prev_atk = s.prev_bow = 0.0
        s.lightmap = pygame.Surface((W, H))
        s.was_ground, s.land_at = True, -1.0
        s.fog = pygame.Surface((W * 2, 220), pygame.SRCALPHA)
        for _ in range(40):
            fx, fy, fw = random.uniform(0, W * 2 - 200), random.uniform(40, 180), random.uniform(120, 300)
            pygame.draw.ellipse(s.fog, (110, 70, 190, 10), (fx, fy, fw, fw * 0.35))
        s.code, s.met, s.god = "", False, False
        s.keys, s.wait, s.set_from, s.reset_at = Keys(), None, "menu", -9.0
        s.item_icons = item_icons(s)
        s.menu_heart = pygame.transform.scale_by(pygame.image.load(os.path.join(ASSETS, "kalp.png")).convert_alpha(), 2)
        s.f_s, s.f_m, s.f_b = PixelFont(1.5), PixelFont(2), PixelFont(5)
        art = pygame.image.load(os.path.join(ASSETS, "menu", "ana_menu.png")).convert()
        heart = pygame.Surface((7, 6), pygame.SRCALPHA)
        for x in range(7):
            for y in range(6):
                c = art.get_at((41 + x, 124 + y))
                if c.r > 120:
                    heart.set_at((x, y), c)
        art.fill((16, 3, 9), (36, 112, 183, 87))
        s.menu_bg, s.menu_dot = pygame.transform.scale_by(art, 2), pygame.transform.scale_by(heart, 2)
        art.fill((16, 3, 9), (6, 204, 247, 61))
        s.menu_dim = pygame.transform.scale_by(art, 2)
        s.menu_dim.fill((34, 28, 30), special_flags=pygame.BLEND_RGB_MULT)
        s.time = 0.0
        s.state, s.sel = "menu", 0
        s.shake_on, s.fullscreen = True, False
        s.msg, s.msg_t, s.shake, s.hitstop = "", 0.0, 0.0, 0.0
        s.sky, s.layers = backdrop(W, H)
        s.sky2, s.layers2 = backdrop2(W, H)
        s.lm_small = pygame.Surface((W // 4, H // 4))
        bat = [yeni_bat(i) for i in range(4)]
        s.bat_img = {k: [pygame.transform.scale_by(im, k - 1) for im in bat] for k in (2, 3)}
        s.tileset, s.tiles_navy = Tiles(), Tiles(True)
        s.stone, s.room, s.amb = Cave(), None, AMB2
        s.cave, s.lava = s.stone, False
        s.lavacave, s.tiles_lava = LavaCave(os.path.join(ASSETS, "lav")), Tiles("lava")
        s.fog_lava = pygame.Surface((W * 2, 220), pygame.SRCALPHA)
        for _ in range(40):
            fx, fy, fw = random.uniform(0, W * 2 - 200), random.uniform(40, 180), random.uniform(120, 300)
            pygame.draw.ellipse(s.fog_lava, (200, 70, 30, 9), (fx, fy, fw, fw * 0.35))
        s.f_fall = PixelFont(9)
        s.p = Player()
        s.load_level(1)
        s.state = "menu"

    def new_game(s):
        s.p, s.met = Player(), False
        s.load_level(1)

    def load_level(s, n):
        L = make_level(n)
        s.level, s.grid, s.lw = n, L["grid"], L["lw"]
        s.lava = n > BOSS_LEVEL
        s.cave = s.lavacave if s.lava else s.stone
        s.spawns, s.door_x, s.gate_x = L["enemies"], L["door_x"], L["gate_x"]
        s.exit_x, s.exit_t = L.get("exit_x") or s.lw - 1, None
        s.enemies = [Enemy(*e) for e in s.spawns]
        for e in s.enemies:
            e.hp = e.maxhp = int(e.maxhp * (1 + 0.12 * max(0, n - BOSS_LEVEL)))
        s.chests = [[cx * T + T // 2, cy * T + T, False] for cx, cy in L["chests"]]
        s.plates = [[px * T + T // 2, py * T + T, 0.0, 0.0] for px, py in L["plates"]]
        s.boss = Boss(*L["boss"]) if L["boss"] else None
        s.arena = s.gate = False
        s.projs, s.parts, s.pops, s.erupts, s.lasers, s.bolts = [], [], [], [], [], []
        s.riders, s.banner_t, s.dash_trail, s.rings, s.booms, s.scythes = [], 0.0, [], [], [], []
        s.timestop = s.flash_t = 0.0
        s.p.place(3 * T, GROUND * T - 56)
        rnd = random.Random(n * 7)
        s.crystals, s.corpses = [], []
        s.bats = [[rnd.uniform(0, s.lw * T), rnd.uniform(60, 300), rnd.uniform(0, 6.3), rnd.uniform(40, 90) * rnd.choice((-1, 1)),
                   rnd.choice((0.55, 0.7, 0.85))] for _ in range(14)]
        for tx in range(4, s.lw - 2) if not L["deco"].get("room") and not s.lava else ():
            for ty in range(1, LH - 1):
                if s.grid[ty][tx] != "#":
                    continue
                if s.grid[ty - 1][tx] == " " and rnd.random() < 0.08:
                    s.crystals.append((tx * T + rnd.randint(8, T - 8), ty * T, rnd.choice(CRY), 1))
                elif s.grid[ty + 1][tx] == " " and rnd.random() < 0.04:
                    s.crystals.append((tx * T + rnd.randint(8, T - 8), ty * T + T, rnd.choice(CRY), -1))
        deco = L["deco"]
        s.crumbles = {(tx, ty): [0, 0.0] for ty in range(LH) for tx in range(s.lw) if s.grid[ty][tx] == "c"}
        for e in s.enemies:
            s.unstick(e.b)
        s.carts = [[a * T + 16, b * T - 16, a * T + 16 + rnd.uniform(0, (b - a) * T - 32), rnd.choice((-1, 1))] for a, b in deco["carts"]]
        s.cave.setup(s, deco, n)
        s.stals = [[tx * T + 16, s.cave.ceil[tx], 0.0, False] for tx in deco["stals"]]
        s.smokes, s.cracks, s.wet, s.fx = [], [], False, []
        s.room = ClockRoom(s, s.gate_x, s.lw, s.exit_x) if deco.get("room") else None
        s.amb = (150, 160, 205) if s.room else (120, 82, 76) if s.lava else AMB2
        s.pdy = 16 if s.room else 0
        s.snap = s.p.save()
        s.cam = pygame.Vector2(0, LH * T - H)
        b = s.p.b
        ty = GROUND - 2
        while ty > 1 and not s.hits(Body(b.x, (ty - 1) * T, b.w, b.h)):
            ty -= 1
        b.y, b.vy = float(ty * T), 0.0
        s.state, s.land_t, s.landed = "land", 0.0, None
        s.say(f"Bölüm {n}")

    def say(s, text, t=2.0):
        s.msg, s.msg_t = text, t

    def pop(s, text, x, y, col):
        s.pops.append([text, x, y, 1.2, col])

    def solid(s, tx, ty):
        if tx < 0 or tx >= s.lw:
            return True
        if ty < 0 or ty >= LH:
            return False
        if s.gate and tx == s.gate_x and 1 <= ty < GROUND:
            return True
        if s.room and tx == s.exit_x and 1 <= ty < GROUND and s.door_open() < 0.8:
            return True
        c = s.grid[ty][tx]
        return c == "#" or (c == "c" and s.crumbles[(tx, ty)][0] >= 0)

    def door_open(s):
        return 0.0 if s.exit_t is None else max(0.0, min(1.0, (s.time - s.exit_t) / 1.2))

    def unstick(s, b):
        x0, bottom = b.x, b.y + b.h
        for k in (0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6):
            b.x = x0 + k * T
            if not s.hits(b) and s.solid(int(b.cx) // T, int(bottom) // T):
                return
        b.x = x0
        while b.h > 40 and s.hits(b):
            b.h -= 4
            b.y += 4

    def plank(s, b, prev):
        ty = int(b.y + b.h - s.pdy) // T
        if not 0 <= ty < LH or prev > ty * T + s.pdy + 2:
            return False
        return any(0 <= tx < s.lw and s.grid[ty][tx] == "=" for tx in range(int(b.x) // T, int(b.x + b.w - 1) // T + 1))

    def tiles(s, r):
        for ty in range(r.top // T, (r.bottom - 1) // T + 1):
            for tx in range(r.left // T, (r.right - 1) // T + 1):
                yield tx, ty

    def hits(s, b):
        return any(s.solid(tx, ty) for tx, ty in s.tiles(b.rect))

    def on_spikes(s, r):
        return any(0 <= ty < LH and 0 <= tx < s.lw and s.grid[ty][tx] == "^" for tx, ty in s.tiles(r))

    def ground_y(s, x, y0):
        tx = int(x) // T
        for ty in range(max(1, int(y0) // T), LH):
            if s.solid(tx, ty):
                return ty * T
        return None

    def move(s, b, dt):
        hx = False
        b.x += b.vx * dt
        if s.hits(b):
            if b.vx > 0:
                b.x, hx = (int(b.x + b.w - 1) // T) * T - b.w, True
            elif b.vx < 0:
                b.x, hx = (int(b.x) // T + 1) * T, True
        prev = b.y + b.h
        b.y += b.vy * dt
        b.ground = False
        if s.hits(b):
            if b.vy > 0:
                b.y, b.ground = (int(b.y + b.h - 1) // T) * T - b.h, True
            elif b.vy < 0:
                b.y = (int(b.y) // T + 1) * T
            b.vy = 0
        elif b.vy >= 0 and not getattr(b, "drop", False) and s.plank(b, prev):
            b.y, b.ground, b.vy = float((int(b.y + b.h - s.pdy) // T) * T + s.pdy - b.h), True, 0
        elif b.vy >= 0 and any(s.solid(tx, ty) for tx, ty in s.tiles(b.rect.move(0, 1))):
            b.y, b.ground, b.vy = float(int(b.y)), True, 0
        return hx

    def impact(s, x, y, power=1.0):
        lines = []
        for d in (-1, 1):
            for _ in range(2 if power < 1 else 3):
                pts, cx, cy = [(x, y + 1)], x, y + 1
                for _ in range(random.randint(4, 7)):
                    cx += d * random.randint(6, 16) * power
                    cy = y + 1 + min(14, max(0, cy - y + random.choice((-2, 0, 2, 4))))
                    pts.append((cx, cy))
                lines.append(pts)
        s.cracks.append([x, y, 1.8, lines])
        for _ in range(int(14 * power)):
            life = random.uniform(0.7, 1.3)
            s.smokes.append([x + random.uniform(-24, 24), y - random.uniform(0, 8), random.uniform(-190, 190) * power,
                             -random.uniform(10, 80), random.uniform(7, 13) * power, life, life, random.choice((0, 1, 2))])
        for _ in range(int(16 * power)):
            s.parts.append([x + random.uniform(-14, 14), y - 4, random.uniform(-260, 260) * power, -random.uniform(180, 460) * power,
                            0.9, 0.9, random.choice(((112, 106, 128), (80, 74, 98), (58, 100, 48), (140, 130, 120))), random.randint(4, 7), 1500])

    def burst(s, x, y, col, n=10, spd=200, size=4, grav=600):
        for _ in range(n):
            a, v, life = random.uniform(0, 6.283), random.uniform(0.3, 1) * spd, random.uniform(0.3, 0.7)
            s.parts.append([x, y, math.cos(a) * v, math.sin(a) * v, life, life, col, size, grav])

    def hurt_player(s, dmg, sx, src=None, proj=None, force=False):
        p = s.p
        if s.god or s.state != "play" or (p.iframes > 0 and not force):
            return
        shock = proj is not None and proj.kind == "shock"
        guarding = p.block_t >= 0
        if guarding and not force and not shock and (sx - p.b.cx) * p.facing >= -8:
            if p.block_t <= 0.2:
                p.mp = min(p.maxmp, p.mp + 20)
                p.iframes, s.hitstop, s.shake = 0.35, 0.12, 5
                s.burst(p.b.cx + p.facing * 16, p.b.cy, (255, 230, 120), 18, 280)
                s.say("PARRY!", 0.7)
                s.ses("parry")
                if src:
                    src.stun, src.flash = 1.2, 0.1
                    if isinstance(src, Enemy):
                        src.kx = p.facing * 320
                if proj and not proj.wave:
                    proj.friendly, proj.vx, proj.vy = True, -proj.vx * 1.4, -proj.vy * 1.4
                    proj.dmg, proj.hits = max(10, p.dmg * 2), set()
                return
            if p.mp >= 10:
                p.mp -= 10
                p.hp -= 0 if proj else dmg // 4
                if proj:
                    proj.dead = True
                p.iframes, s.shake = 0.4, 3
                p.b.vx = -p.facing * 200
                s.burst(p.b.cx + p.facing * 16, p.b.cy, (90, 150, 255), 10, 180)
                s.ses("block")
                if p.hp <= 0:
                    s.die()
                return
        p.hp -= max(1, round(dmg * (1 - p.defense)))
        p.iframes, p.dash_t, p.stun, p.block_t = 0.9, 0, 0.25, -1.0
        p.b.vx = 340 if p.b.cx > sx else -340
        p.b.vy = -380
        if shock and guarding:
            p.stun = 1.0
            s.say("SERSEMLEDİN!", 1.0)
            for k in range(4):
                s.pops.append(["*", p.b.cx - 20 + k * 12, p.b.y - 16, 1.0, (255, 240, 120)])
        s.hitstop, s.shake = 0.09, 9
        s.burst(p.b.cx, p.b.cy, (200, 30, 40), 14)
        s.ses("hurt")
        if p.hp <= 0:
            s.die()

    def die(s):
        if s.god:
            s.p.hp = s.p.maxhp
            return
        s.state, s.dead_t = "dead", 2.5
        s.ses("death")
        s.burst(s.p.b.cx, s.p.b.cy, (150, 30, 40), 40, 300, 5)

    def targets(s):
        return [e for e in s.enemies if e.hittable and e.hp > 0] + ([s.boss] if s.boss and s.boss.state != "sleep" else [])

    def damage(s, e, dmg, kx=0, melee=False, quiet=False):
        if isinstance(e, Boss) and e.state == "crystal":
            if melee:
                e.chits += 1
                e.flash, s.hitstop, s.shake = 0.15, 0.08, 6
                s.burst(e.b.cx, e.b.cy, (90, 210, 255), 14, 260)
                s.pop(f"{e.chits}/3", e.b.cx - 10, e.b.y - 20, (120, 220, 255))
                s.ses("crystal")
                if e.chits >= 3:
                    s.boss_die(e)
            return
        if e.hp <= 0 or dmg <= 0:
            return
        if isinstance(e, Enemy) and e.kind == "z" and not quiet and \
                ((kx * e.dir < 0) if kx else ((s.p.b.cx - e.b.cx) * e.dir > 0)):
            s.burst(e.b.cx + e.dir * 40, e.b.cy, (255, 220, 120), 12, 260, 3)
            s.pop("KALKAN", e.b.cx - 30, e.b.y - 24, (200, 200, 220))
            s.hitstop, s.shake = max(s.hitstop, 0.04), max(s.shake, 3)
            s.ses("block")
            return
        e.hp -= dmg
        e.flash = 0.12
        if quiet:
            s.pop(str(dmg), e.b.cx, e.b.y - 6, (255, 170, 90))
        else:
            s.hitstop, s.shake = max(s.hitstop, 0.05), max(s.shake, 4)
            s.burst(e.b.cx, e.b.cy, (255, 240, 220), 8, 250, 3)
            s.ses("hit")
        if isinstance(e, Enemy):
            e.kx = kx * (0.15 if e.kind in "gl" else 1)
            if e.hp <= 0:
                rw, gd = REWARD.get(e.kind, 25), GOLD_REWARD.get(e.kind, 20)
                s.gain(rw, gd)
                s.pop(f"+{rw} EXP  +{gd} Altın", e.b.x - 30, e.b.y - 10, (255, 215, 90))
                s.burst(e.b.cx, e.b.cy, (255, 200, 80), 20, 220)
                s.ses("kill")
        elif e.hp <= 0:
            if e.rewound:
                s.boss_die(e)
            else:
                s.to_crystal(e)

    def apply(s, e, pr):
        if pr.elem == "fire":
            e.burn = 3.0
        elif pr.elem == "poison":
            e.poison = 5.0
        elif pr.elem == "elec":
            dist = lambda o: math.hypot(o.b.cx - e.b.cx, o.b.cy - e.b.cy)
            for o in sorted((o for o in s.targets() if o is not e and dist(o) < 180), key=dist)[:2]:
                s.bolts.append([e.b.cx, e.b.cy, o.b.cx, o.b.cy, 0.25])
                s.damage(o, 3, quiet=True)
        if pr.elem == "ice" or pr.chill:
            e.chill += 1
            if e.chill >= 2:
                e.chill, e.stun, e.frozen = 0, max(e.stun, 1.0), 1.0
                s.burst(e.b.cx, e.b.cy, (170, 230, 255), 12, 160)

    def status(s, e, dt):
        e.frozen = max(0.0, e.frozen - dt)
        if e.burn <= 0 and e.poison <= 0:
            return
        e.burn, e.poison = max(0.0, e.burn - dt), max(0.0, e.poison - dt)
        e.dot -= dt
        if random.random() < 0.3:
            col = (255, 130, 40) if e.burn > 0 else (120, 220, 70)
            s.parts.append([e.b.x + random.uniform(0, e.b.w), e.b.y + random.uniform(0, e.b.h), 0, -60, 0.4, 0.4, col, 4, 0])
        if e.dot <= 0:
            e.dot = 0.5
            s.damage(e, (2 if e.burn > 0 else 0) + (1 if e.poison > 0 else 0), quiet=True)

    def to_crystal(s, e):
        b = e.b
        e.b = Body(b.cx - 40, b.y + b.h - 110, 80, 110)
        e.b.drop = True
        e.state, e.t, e.chits, e.hp = "crystal", 30.0, 0, 0
        s.lasers = []
        s.shake, s.hitstop = 14, 0.2
        s.burst(b.cx, b.cy, (240, 190, 40), 40, 300, 5)
        s.say("Kristali 30 sn içinde 3 kez yakın dövüşle vur!", 3)
        s.ses("crystal")

    def rewind(s, e):
        x = max((s.gate_x + 1) * T, min(e.b.cx - 50, s.exit_x * T - 100))
        e.b = Body(x, GROUND * T - BH, BW, BH)
        e.rw_at, e.b.drop = s.time, True
        e.hp, e.rewound, e.state, e.t = e.maxhp // 2, True, "idle", 1.5
        s.flash_t, s.shake = 0.8, 10
        s.say("CHRONOS ZAMANI GERİ SARDI!", 3)
        s.ses("timestop")

    def gain(s, exp, gold):
        p = s.p
        lv = p.lvl
        p.exp += exp
        p.gold += gold
        s.ses("coin")
        if p.lvl > lv:
            s.ses("levelup")
            p.hp = min(p.maxhp, p.hp + 10 * (p.lvl - lv))
            s.burst(p.b.cx, p.b.cy, (255, 226, 130), 40, 320, 4)
            for k in range(3):
                s.rings.append([p.b.cx, p.b.y + p.b.h, -k * 0.12])
            s.say(f"SEVİYE {p.lvl}!  +10 Can  +1 Hasar", 2.5)

    def boss_die(s, e):
        s.boss, s.gate, s.exit_t = None, False, s.time + 1.5
        s.gain(200, 100)
        if e.state == "crystal":
            s.exit_t, s.shake, s.hitstop = None, 10, 0.2
            s.burst(e.b.cx, e.b.cy, (90, 200, 255), 30, 260, 4)
            s.ses("crystal")
            s.outro, s.state = Outro(s, e.b.cx, e.b.cy), "outro"
            s.projs, s.lasers, s.erupts = [], [], []
            s.p.atk_t = s.p.dash_t = 0
            s.p.block_t = -1.0
        else:
            s.shake, s.hitstop = 20, 0.3
            s.burst(e.b.cx, e.b.cy, (90, 200, 255), 80, 420, 6)
            s.ses("boom")
        s.say(f"{e.NAME} YENİLDİ!  +200 EXP  +100 Altın", 3.5)

    def time_stop(s):
        s.timestop = 2.0
        pb = s.p.b
        n = TS_KNIVES
        for i in range(n):
            a = i * math.tau / n
            x, y = pb.cx + math.cos(a) * 230, pb.cy + math.sin(a) * 170
            d = math.hypot(pb.cx - x, pb.cy - y) or 1
            pr = Proj(x, y, (pb.cx - x) / d * 420, (pb.cy - y) / d * 420, 6, 15, color=(210, 220, 235), kind="knife", ghost=True, life=2.0)
            pr.img = "bicak"
            s.projs.append(pr)
        s.say("ZAMAN DURDU!", 2)
        s.ses("timestop")

    def grant(s, k):
        p = s.p
        if k in WEAPONS:
            if k in p.weapons or k in p.bag:
                return
            if len(p.weapons) >= 3:
                p.bag.append(k)
            else:
                p.weapons.append(k)
                p.sword = k
        elif k in p.ammo:
            p.ammo[k] += 10
            p.arrow = k
        elif k in ARMOR:
            p.armor.add(k)
        else:
            setattr(p, k, getattr(p, k) + 1)

    def owned(s, k):
        return k in s.p.weapons or k in s.p.armor or k in s.p.bag

    def has_room(s, k):
        return not s.p.needs_slot(k) or len(s.p.slots()) < 9

    def buy(s, k):
        p = s.p
        if s.owned(k):
            s.ses("error")
            return "Bu zaten sende."
        if p.gold < PRICES[k]:
            s.ses("error")
            return "Yeterli altının yok."
        if not s.has_room(k):
            s.ses("error")
            return "Envanter dolu (9/9)."
        p.gold -= PRICES[k]
        s.grant(k)
        s.ses("coin")
        return f"{NAMES[k]} alındı!"

    def items(s):
        if s.state == "menu":
            return [("Başla", "start"), ("Ayarlar", "settings"), ("Çıkış", "quit")]
        if s.state == "settings":
            au = s.audio
            return [(f"Müzik: {'Açık' if au.music_on else 'Kapalı'}", "music"), (f"Efektler: {'Açık' if au.sfx_on else 'Kapalı'}", "sfx"),
                    (f"Ekran Sarsıntısı: {'Açık' if s.shake_on else 'Kapalı'}", "shake"),
                    (f"Tam Ekran: {'Açık' if s.fullscreen else 'Kapalı'}", "fs"), ("Tuş Atama", "keys"),
                    ("Sıfırlandı!" if s.time - s.reset_at < 1.5 else "Ayarları Sıfırla", "reset"), ("Geri", "back")]
        if s.state == "keys":
            return [(f"{l}: " + ("Tuşa bas..." if s.wait == a else s.keys.name(a)), "bind:" + a) for a, l, _ in ACTIONS] + \
                [("Varsayılana Dön", "kreset"), ("Geri", "kback")]
        if s.state == "pause":
            return [("Devam", "resume"), ("Ayarlar", "settings"), ("Ana Menü", "main")]
        if s.state == "win":
            return [("Ana Menü", "main")]
        return []

    def buttons(s):
        if s.state == "keys":
            return [(pygame.Rect(W // 2 - 390 + (i % 2) * 400, 150 + (i // 2) * 42, 380, 34), lbl, act) for i, (lbl, act) in enumerate(s.items())]
        it = s.items()
        if s.state == "menu":
            return [(pygame.Rect(108, 234 + i * 56, 298, 42), lbl, act) for i, (lbl, act) in enumerate(it)]
        step = 58 if len(it) <= 5 else 50 if len(it) == 6 else 44
        return [(pygame.Rect(W // 2 - 170, 220 + i * step, 340, min(42, step - 6)), lbl, act) for i, (lbl, act) in enumerate(it)]

    def do(s, act):
        p = s.p
        s.ses("select")
        if act == "start":
            s.new_game()
            s.intro, s.state = Intro(s), "intro"
        elif act == "settings":
            s.set_from, s.state, s.sel = "pause" if s.state == "pause" else "menu", "settings", 0
        elif act == "quit":
            pygame.quit()
            sys.exit()
        elif act == "music":
            s.audio.toggle_music()
        elif act == "sfx":
            s.audio.sfx_on = not s.audio.sfx_on
        elif act == "shake":
            s.shake_on = not s.shake_on
        elif act == "fs":
            s.fullscreen = not s.fullscreen
            pygame.display.toggle_fullscreen()
        elif act == "back":
            s.state, s.sel = s.set_from, 0
        elif act == "main":
            s.state, s.sel = "menu", 0
        elif act == "reset":
            if not s.audio.music_on:
                s.audio.toggle_music()
            s.audio.sfx_on, s.shake_on = True, True
            if s.fullscreen:
                s.fullscreen = False
                pygame.display.toggle_fullscreen()
            s.keys.reset()
            s.reset_at = s.time
        elif act == "resume":
            s.state = "play"
        elif act == "keys":
            s.state, s.sel, s.wait = "keys", 0, None
        elif act.startswith("bind:"):
            s.wait = act[5:]
        elif act == "kreset":
            s.keys.reset()
            s.say("Tuşlar varsayılana döndü.", 1.5)
        elif act == "kback":
            s.state, s.sel, s.wait = "settings", 4, None

    def switch(s, d):
        p = s.p
        if len(p.weapons) > 1 and p.spin_t <= 0 and not p.slam:
            p.sword = p.weapons[(p.weapons.index(p.sword) + d) % len(p.weapons)]
            p.block_t = -1.0
            s.say(WEAPONS[p.sword][2], 1.0)

    def cycle_arrow(s):
        p = s.p
        order = [k for k in ARROWS if k == "normal" or p.ammo[k] > 0]
        p.arrow = order[(order.index(p.arrow) + 1) % len(order)] if p.arrow in order else "normal"
        s.say(ARROWS[p.arrow][0], 1.0)

    def redeem(s):
        item = CODES.get(norm(s.code))
        s.state = "play"
        lv = norm(s.code).replace(" ", "")
        if lv.startswith("bolum") and lv[5:].isdigit():
            n = int(lv[5:])
            if 1 <= n <= LAST_LEVEL:
                s.load_level(n)
                s.ses("levelup")
            else:
                s.say(f"Bölüm 1-{LAST_LEVEL} arası olmalı.", 1.5)
                s.ses("error")
        elif norm(s.code) == "olumsuzluk":
            s.god = not s.god
            s.p.hp = s.p.maxhp
            s.say("ÖLÜMSÜZLÜK AÇIK!" if s.god else "Ölümsüzlük kapandı.", 1.5)
            s.ses("levelup")
        elif item and not s.has_room(item):
            s.say("Envanter dolu (9/9).", 1.5)
            s.ses("error")
        elif item:
            s.grant(item)
            s.say(f"{NAMES[item]} eklendi!", 1.5)
            s.ses("levelup")
        else:
            s.say("Geçersiz kod.", 1.5)
            s.ses("error")

    def primary(s):
        p = s.p
        if p.block_t >= 0 or p.dash_t > 0 or p.atk_cd > 0 or p.stun > 0 or p.spin_t > 0 or p.slam:
            return
        if p.kind == "bow":
            s.shoot()
            return
        if p.kind == "banner":
            s.secondary()
            return
        if p.kind == "hammer" and not p.b.ground:
            p.slam, p.b.vy, p.atk_cd = True, MAXFALL, 0.7
            s.ses("swing_big")
            return
        p.atk_dir = "up" if s.keys.held("up") else "down" if s.keys.held("down") and not p.b.ground else "side"
        p.atk_t, p.atk_cd = (0.2, 0.7) if p.kind == "hammer" else (0.14, 0.32)
        p.hit = set()
        s.ses("swing_big" if p.kind == "hammer" else "swing")

    def shoot(s):
        p, b = s.p, s.p.b
        arrow = p.arrow
        elem = None if arrow == "normal" else arrow
        if elem:
            p.ammo[elem] -= 1
            if p.ammo[elem] <= 0:
                p.arrow = "normal"
        pr = Proj(b.cx + p.facing * 14, b.y + 26, p.facing * 720, -30, 5, p.dmg, 250, color=ARROWS[arrow][1],
                  friendly=True, kind="arrow", elem=elem, chill=p.sword == "frost")
        pr.art = p.sword
        s.projs.append(pr)
        p.atk_cd, p.bow_t = 0.4, 0.25
        s.ses("bow")

    def secondary(s):
        p, b, f = s.p, s.p.b, s.p.facing
        if p.sword not in SKILL_CD:
            p.block_t = 0.0
            return
        if p.cds[p.sword] > 0 or p.slam or p.spin_t > 0:
            return
        p.cds[p.sword] = SKILL_CD[p.sword]
        if p.sword == "banner":
            gy = b.y + b.h
            s.riders = [[b.cx - f * (440 + i * 120), gy + (i % 2) * 6, f, set(), 0.0, False] for i in range(RIDERS)]
            s.banner_t, s.shake = 1.6, 6
            s.burst(b.cx, b.y - 30, (255, 215, 110), 30, 260, 4)
            s.say("HÜCUM!", 1.5)
            s.ses("horn")
        elif p.sword == "hammer":
            p.spin_t, p.spin_tick = 2.5, 0.0
            s.ses("swing_big")
        elif p.sword == "lion":
            s.projs.append(Proj(b.cx + f * 24, b.cy - 4, f * 520, 0, 28, 40, color=(250, 170, 40), friendly=True,
                                kind="lion", pierce=True, ghost=True, life=1.6))
            s.shake, p.bow_t = 8, 0.4
            s.ses("roar")
        else:
            for i in range(10):
                s.projs.append(Proj(b.cx + f * (50 + i * 28) + random.uniform(-10, 10), max(T + 8, b.y - 180 - i * 14),
                                    0, 650, 5, 8, color=ARROWS["ice"][1], friendly=True, kind="arrow", elem="ice"))
            p.bow_t = 0.4
            s.ses("magic")

    def handle(s, ev):
        p = s.p
        if s.state in ("intro", "camp", "inv"):
            getattr(s, s.state).handle(ev)
            return
        if s.state in ("burn", "outro"):
            return
        if s.state == "descend":
            return
        if s.state == "code":
            if ev.type == pygame.TEXTINPUT and len(s.code) < 30:
                s.code += ev.text
            elif ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_BACKSPACE:
                    s.code = s.code[:-1]
                elif ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    s.redeem()
                elif ev.key == pygame.K_ESCAPE:
                    s.state = "play"
            return
        if s.state == "keys" and s.wait:
            if ev.type == pygame.KEYDOWN:
                if ev.key != pygame.K_ESCAPE:
                    s.keys.set(s.wait, ev.key)
                    s.say(f"{LABEL[s.wait]}: {s.keys.name(s.wait)}", 1.2)
                s.wait = None
                s.ses("select")
            elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button in (1, 2, 3):
                s.keys.set(s.wait, -ev.button)
                s.say(f"{LABEL[s.wait]}: {s.keys.name(s.wait)}", 1.2)
                s.wait = None
                s.ses("select")
            return
        if s.state == "play" and s.timestop > 0 and not (ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE):
            return
        if ev.type == pygame.MOUSEWHEEL and s.state == "play":
            s.switch(-1 if ev.y > 0 else 1)
            return
        menu = s.state in ("menu", "settings", "pause", "win", "keys")
        if ev.type == pygame.MOUSEMOTION and menu:
            for i, (r, _, _) in enumerate(s.buttons()):
                if r.collidepoint(ev.pos) and s.sel != i:
                    s.sel = i
                    s.ses("tick")
        elif menu and ev.type == pygame.MOUSEBUTTONDOWN:
            if ev.button == 1:
                for r, _, act in s.buttons():
                    if r.collidepoint(ev.pos):
                        s.do(act)
                        return
        elif ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
            if s.state == "play":
                s.state, s.sel = "pause", 0
            elif s.state == "pause":
                s.state = "play"
            elif s.state == "settings":
                s.do("back")
            elif s.state == "keys":
                s.do("kback")
            elif s.state == "menu":
                s.do("quit")
        elif menu and ev.type == pygame.KEYDOWN:
            k, n = ev.key, len(s.items())
            if k in (pygame.K_w, pygame.K_UP):
                s.sel = (s.sel - 1) % n
                s.ses("tick")
            elif k in (pygame.K_s, pygame.K_DOWN):
                s.sel = (s.sel + 1) % n
                s.ses("tick")
            elif k in (pygame.K_RETURN, pygame.K_SPACE):
                s.do(s.items()[min(s.sel, n - 1)][1])
        elif ev.type in (pygame.KEYUP, pygame.MOUSEBUTTONUP):
            if s.keys.hit(ev, "skill"):
                p.block_t = -1.0
            if s.keys.hit(ev, "jump") and s.state == "play" and p.b.vy < 0:
                p.b.vy *= 0.45
        elif s.state == "play" and ev.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
            K = lambda act: s.keys.hit(ev, act)
            if K("attack"):
                s.primary()
            elif K("skill"):
                if p.dash_t <= 0:
                    s.secondary()
            elif K("jump"):
                p.jbuf = 0.13
            elif K("dash"):
                if p.block_t < 0 and p.stun <= 0 and p.dash_cd <= 0 and p.mp >= 10 and (p.b.ground or p.air_dash):
                    p.dash_t, p.dash_cd, p.iframes = 0.17, 0.5, max(p.iframes, 0.2)
                    s.burst(p.b.cx, p.b.cy, (255, 215, 110), 12, 220, 3)
                    p.mp -= 10
                    p.air_dash = p.b.ground
                    p.atk_t = 0
                    s.ses("dash")
            elif K("weapon"):
                s.switch(1)
            elif K("arrow"):
                s.cycle_arrow()
            elif K("inv"):
                s.inv, s.state = Inventory(s), "inv"
                s.ses("select")
            elif K("code") or (ev.type == pygame.KEYDOWN and ev.key == pygame.K_KP_ENTER):
                s.state, s.code = "code", ""
            elif K("hp"):
                if p.hp_pot and p.hp < p.maxhp:
                    p.hp_pot -= 1
                    p.hp = min(p.maxhp, p.hp + 50)
                    s.burst(p.b.cx, p.b.cy, (230, 60, 70), 16, 160)
                    s.ses("potion")
            elif K("mp"):
                if p.mp_pot and p.mp < p.maxmp:
                    p.mp_pot -= 1
                    p.mp = min(p.maxmp, p.mp + 50)
                    s.burst(p.b.cx, p.b.cy, (80, 140, 255), 16, 160)
                    s.ses("potion")

    def update_player(s, dt):
        p, b = s.p, s.p.b
        hk = s.keys.held
        mv = hk("right") - hk("left")
        b.drop = hk("down")
        wet = any(0 <= ty < LH and 0 <= tx < s.lw and s.grid[ty][tx] == "~" for tx, ty in s.tiles(b.rect))
        if wet and not s.wet:
            s.ses("djump")
            cols = ((255, 214, 107), (240, 138, 42), (226, 56, 38)) if s.lava else ((150, 210, 255), (90, 160, 240))
            for _ in range(14):
                s.parts.append([b.cx + random.uniform(-14, 14), GROUND * T, random.uniform(-120, 120), -random.uniform(120, 300),
                                0.5, 0.5, random.choice(cols), 3, 900])
        s.wet = wet
        for a in ("iframes", "dash_cd", "atk_cd", "stun", "jbuf", "atk_t", "bow_t", "flip_t"):
            setattr(p, a, max(0.0, getattr(p, a) - dt))
        for k in p.cds:
            p.cds[k] = max(0.0, p.cds[k] - dt)
        if p.block_t >= 0:
            p.block_t += dt
            if not s.keys.held("skill"):
                p.block_t = -1.0
        else:
            p.mp = min(p.maxmp, p.mp + 8 * dt)
        if b.ground:
            p.coyote, p.air_dash, p.djump = 0.1, True, True
        else:
            p.coyote = max(0.0, p.coyote - dt)
        if p.dash_t > 0:
            p.dash_t -= dt
            b.vx, b.vy = p.facing * 640, 0
        elif p.stun <= 0:
            if mv and p.atk_t <= 0:
                p.facing = mv
            spd = 270 * (0.35 if p.block_t >= 0 else 0.55 if p.atk_t > 0 and b.ground else 1) * (0.8 if p.kind == "hammer" else 1) * (0.6 if wet else 1) * (1.45 if p.spin_t > 0 else 1)
            b.vx += (mv * spd - b.vx) * min(1, dt * (20 if b.ground else 12))
        if p.jbuf > 0 and p.coyote > 0:
            b.vy, p.coyote, p.jbuf = -680, 0, 0
            s.burst(b.cx, b.y + b.h, (140, 140, 150), 6, 90, 3, 0)
            s.ses("jump")
        elif p.jbuf > 0 and p.djump and p.dash_t <= 0 and p.stun <= 0:
            b.vy, p.djump, p.jbuf, p.flip_t = -600, False, 0, 0.35
            s.rings.append([b.cx, b.y + b.h, 0.0])
            s.burst(b.cx, b.y + b.h, (255, 226, 130), 14, 200, 3, 0)
            s.ses("djump")
        if p.dash_t <= 0:
            b.vy = MAXFALL if p.slam else min(b.vy + GRAV * dt, MAXFALL)
        s.move(b, dt)
        if p.slam and b.ground:
            p.slam, s.slam_at = False, s.time
            area = pygame.Rect(b.cx - 90, b.y + b.h - 60, 180, 64)
            for e in s.targets():
                if area.colliderect(e.b.rect):
                    s.damage(e, p.dmg, 300 if e.b.cx > b.cx else -300, melee=True)
            s.shake = 12
            s.ses("slam")
            s.impact(b.cx + p.facing * 22, b.y + b.h)
        if p.spin_t > 0:
            p.spin_t -= dt
            p.spin_tick -= dt
            if p.spin_tick <= 0:
                p.spin_tick, p.hit = 0.3, set()
                if b.ground:
                    s.burst(b.cx, b.y + b.h, (170, 150, 190), 8, 220, 3)
            if b.ground:
                d = random.choice((-1, 1))
                s.parts.append([b.cx + d * random.uniform(10, 40), b.y + b.h - 4, d * random.uniform(80, 200), -random.uniform(30, 120),
                                0.4, 0.4, random.choice(((150, 140, 130), (120, 110, 100), (176, 40, 52))), random.randint(3, 5), 500])
            area = b.rect.inflate(200, 70)
            for e in s.targets():
                if id(e) not in p.hit and area.colliderect(e.b.rect):
                    p.hit.add(id(e))
                    s.damage(e, p.dmg * 2 // 3, 250 if e.b.cx > b.cx else -250, melee=True)
        if b.ground:
            by = int(b.y + b.h + 1) // T
            if s.solid(int(b.x) // T, by) and s.solid(int(b.x + b.w - 1) // T, by) and not s.on_spikes(b.rect):
                p.safe = (b.x, b.y)
        if s.on_spikes(b.rect.inflate(-6, -4)) or b.y > LH * T or (s.lava and wet):
            if s.lava:
                s.burst(b.cx, b.y + b.h, (255, 140, 40), 22, 280, 4)
            s.hurt_player(25 if s.lava else 20, b.cx, force=True)
            if s.state == "play":
                b.x, b.y = p.safe
                b.vx = b.vy = 0
            return
        if p.atk_t > 0:
            r = p.attack_rect()
            pogo = False
            for e in s.targets():
                if id(e) not in p.hit and r.colliderect(e.b.rect):
                    p.hit.add(id(e))
                    s.damage(e, p.dmg, p.facing * 260 if p.atk_dir == "side" else 0, melee=True)
                    pogo = True
            if p.atk_dir == "down" and (pogo or s.on_spikes(r)):
                b.vy, p.air_dash, p.atk_t = -560, True, 0
        if s.boss and not s.arena and b.x > (s.gate_x + 1) * T + 8:
            s.arena = s.gate = True
            s.boss.state, s.boss.t, s.boss.wake_at = "idle", 2.0, s.time
            s.shake = 10
            s.say(s.boss.NAME, 2.5)
            s.ses("boss")
        if not s.boss and b.ground and abs(b.cx - s.door_x * T - T / 2) < 26:
            s.state, s.desc_t, s.sel = "descend", 0.0, 0
            b.vx = b.vy = 0.0
            s.ses("door")

    def update_enemy(s, e, dt):
        s.status(e, dt)
        b, pb = e.b, s.p.b
        e.flash, e.t, e.cd, e.stun = max(0, e.flash - dt), e.t - dt, e.cd - dt, max(0, e.stun - dt)
        e.kx *= max(0, 1 - 10 * dt)
        dx, dy = pb.cx - b.cx, pb.cy - b.cy
        if e.kind in lavmob.KINDS:
            if lavmob.update(s, e, dt, dx, dy):
                return
        elif e.stun > 0:
            b.vx = 0
        elif e.kind == "c":
            b.vx = e.dir * 70
        elif e.kind == "s":
            b.vx = 0
            e.dir = 1 if dx > 0 else -1
            if e.state == "idle" and e.cd <= 0 and abs(dx) < 480 and abs(dy) < 220:
                e.state, e.t = "wind", 0.4
            elif e.state == "wind" and e.t <= 0:
                d = math.hypot(dx, dy) or 1
                pr = Proj(b.cx + e.dir * 22, b.y + 22, dx / d * 250, dy / d * 250, color=(150, 220, 90))
                pr.img = "tohum"
                s.projs.append(pr)
                e.state, e.cd = "idle", 1.8
        elif e.kind == "w":
            s.worm(e, dt, dx)
        elif e.kind in "gl":
            s.golem(e, dx, dy)
        elif e.state == "patrol":
            b.vx = e.dir * (95 if e.kind == "d" else 55)
            if e.cd <= 0 and abs(dx) < 260 and abs(dy) < 60:
                e.state, e.t, e.dir = "wind", 0.45, (1 if dx > 0 else -1)
        elif e.state == "wind":
            b.vx = 0
            if e.t <= 0:
                e.state, e.t = "lunge", 0.35
        elif e.state == "lunge":
            b.vx = e.dir * 500
            if e.t <= 0:
                e.state, e.t = "rec", 0.5
        else:
            b.vx = 0
            if e.t <= 0:
                e.state, e.cd = "patrol", 1.0
        if e.leap and e.stun <= 0:
            b.vx = e.leap
        b.vx += e.kx
        b.vy = min(b.vy + GRAV * dt, MAXFALL)
        hx = s.move(b, dt)
        if b.ground and b.vy >= 0:
            e.leap = 0.0
        if e.kind == "d" and b.ground and abs(b.vx) > 60:
            if random.random() < 0.5:
                s.parts.append([b.cx - e.dir * random.uniform(10, 36), b.y + b.h - 3, -e.dir * random.uniform(30, 110), -random.uniform(20, 70),
                                0.45, 0.45, random.choice(((150, 130, 110), (110, 95, 85))), random.randint(3, 5), 200])
            if random.random() < 0.3:
                s.parts.append([b.cx + e.dir * 26, b.y + 8, -e.dir * 50, -40, 0.4, 0.4, random.choice(((255, 140, 50), (255, 214, 96))), 2, -100])
        if e.kind in "ckdglhzr" and b.ground and abs(e.kx) < 30 and not e.leap:
            ax = b.x + b.w + 1 if e.dir > 0 else b.x - 1
            tx, fy = int(ax) // T, int(b.y + b.h + 1) // T
            if hx or not s.solid(tx, fy):
                toward = (dx > 0) == (e.dir > 0)
                if e.kind in "ckd" and not hx and dy > 40 and abs(dx) < 300 and toward and e.stun <= 0:
                    b.vy, e.leap = -380, e.dir * 200.0
                elif e.kind in "ckd" and not hx and s.gap_ahead(tx, fy, e.dir):
                    b.vy, e.leap = -640, e.dir * 230.0
                elif e.state == "lunge":
                    e.state, e.t = "rec", 0.5
                elif e.state == "patrol" and (e.kind not in "hzr" or abs(b.vx) > 1):
                    e.dir = -e.dir
        if b.y > LH * T:
            e.hp = 0
        if e.stun <= 0 and e.hittable and b.rect.colliderect(pb.rect):
            s.hurt_player(25 if e.state == "lunge" else e.dmg, b.cx, src=e)

    def gap_ahead(s, tx, fy, d):
        for i in range(1, 6):
            x = tx + i * d
            if any(s.solid(x, fy - k) for k in range(1, 4)):
                return False
            if s.solid(x, fy):
                return True
        return False

    def golem(s, e, dx, dy):
        b = e.b
        if e.state == "patrol":
            b.vx = e.dir * 35
            if abs(dx) < 520 and abs(dy) < 140:
                e.dir = 1 if dx > 0 else -1
                if e.cd <= 0:
                    e.state, e.t, b.vx = "wind", 0.6, 0
        elif e.state == "wind":
            b.vx = 0
            if e.t <= 0:
                lava = e.kind == "l"
                col = (255, 140, 50) if lava else (196, 186, 168)
                e.state, e.t = "slam", 0.6
                pr = Proj(b.cx + e.dir * 46, b.y + b.h - 18, e.dir * 360, 0, 16, 20, color=col, kind="shock", life=1.8)
                pr.img = "sok_lav" if lava else "sok_tas"
                s.projs.append(pr)
                s.shake = max(s.shake, 10)
                s.ses("slam")
                s.burst(b.cx + e.dir * 30, b.y + b.h, col, 18, 240, 4)
        else:
            b.vx = 0
            if e.t <= 0:
                e.state, e.cd = "patrol", random.uniform(*SHOCK_CD)

    def worm(s, e, dt, dx):
        b = e.b
        b.vx = 0
        e.dir = 1 if dx > 0 else -1
        if e.state == "under":
            e.rise = max(0.0, e.rise - dt * 4)
            if e.t <= 0 and abs(dx) < 450:
                ptx = int(s.p.b.cx) // T
                spots = [tx for tx in range(ptx - 8, ptx + 9) if 4 <= abs(tx - ptx) and 0 < tx < s.lw - 1
                         and s.grid[GROUND][tx] == "#" and s.grid[GROUND - 1][tx] == " "]
                if spots:
                    tx = random.choice(spots)
                    b.x, b.y = tx * T + (T - b.w) / 2, GROUND * T - b.h
                e.state, e.t = "rise", 0.5
                s.burst(b.cx, GROUND * T, (110, 100, 90), 12, 160, 4)
        elif e.state == "rise":
            e.rise = min(1.0, e.rise + dt * 2.5)
            if e.t <= 0:
                e.state, e.t = "aim", 1.0
                pb = s.p.b
                for x in (pb.cx, b.cx + random.choice((-1, 1)) * random.uniform(80, 260)):
                    gy = s.ground_y(x, pb.y + pb.h - 4)
                    if gy is not None and not s.solid(int(x) // T, gy // T - 1):
                        s.erupts.append([x, gy, 1.0, False])
        elif e.state == "aim":
            if e.t <= 0:
                e.state, e.t = "hold", 1.5
        elif e.state == "hold":
            if e.t <= 0:
                e.state, e.t = "sink", 0.4
        else:
            e.rise = max(0.0, e.rise - dt * 2.5)
            if e.t <= 0:
                e.state, e.t = "under", random.uniform(1.2, 2.2)

    def fireball(s, x, y, vx, vy):
        pr = Proj(x, y, vx, vy, 9, 16, color=(255, 140, 40), kind="fire", life=4.0)
        pr.img = "ates_topu"
        s.projs.append(pr)

    def lob(s, x, y, vx, vy):
        pr = Proj(x, y, vx, vy, 9, 20, 900, color=(255, 120, 30), kind="bomb", life=4.0)
        pr.img = "ates_bombasi"
        s.projs.append(pr)

    def explode(s, pr):
        big = pr.kind == "bomb"
        s.fx.append(("mermi_patlama_buyuk" if big else "mermi_patlama", pr.x, pr.y - (14 if big else 0), s.time))
        s.burst(pr.x, pr.y, (255, 160, 50), 16 if big else 8, 260, 4)
        s.shake = max(s.shake, 6 if big else 3)
        if big:
            s.ses("slam")
            if not pr.friendly and math.hypot(s.p.b.cx - pr.x, s.p.b.cy - pr.y) < 70:
                s.hurt_player(20, pr.x)

    def update_boss(s, dt):
        bo = s.boss
        if not bo or bo.state == "sleep":
            return
        s.status(bo, dt)
        if s.boss is not bo:
            return
        b, pb = bo.b, s.p.b
        bo.flash, bo.t, bo.stun = max(0, bo.flash - dt), bo.t - dt, max(0, bo.stun - dt)
        if bo.state == "crystal":
            if b.ground and random.random() < dt:
                b.vy = -620
            b.vx = 300 * bo.dir
            b.vy = min(b.vy + GRAV * dt, MAXFALL)
            if s.move(b, dt):
                bo.dir = -bo.dir
            if b.rect.colliderect(pb.rect):
                s.hurt_player(15, b.cx)
            if bo.t <= 0:
                s.rewind(bo)
            return
        m = bo.rage
        if bo.stun > 0:
            b.vx *= 0.8
        elif bo.state == "idle":
            b.vx *= 0.8
            bo.dir = 1 if pb.cx > b.cx else -1
            if bo.t <= 0:
                opts = ["timestop"] if bo.since_ts >= 3 else [x for x in ("charge", "leap", "volley") if x != bo.last]
                a = random.choice(opts)
                bo.last, bo.since_ts = a, 0 if a == "timestop" else bo.since_ts + 1
                if a == "charge":
                    bo.state, bo.t = "cwind", 0.6 / m
                elif a == "leap":
                    bo.state, bo.t = "leap", 0.15
                    b.vy = -820
                    b.vx = max(-600, min(600, (pb.cx - b.cx) / 0.85))
                elif a == "volley":
                    bo.state, bo.t, bo.volleys = "vwind", 0.5 / m, 2 if m > 1 else 1
                else:
                    bo.state, bo.t = "tswind", 0.7
        elif bo.state == "tswind":
            b.vx = 0
            if bo.t <= 0:
                s.time_stop()
                bo.state, bo.t = "idle", 1.6
        elif bo.state == "cwind":
            b.vx = 0
            if bo.t <= 0:
                bo.state = "charge"
        elif bo.state == "charge":
            b.vx = bo.dir * 560 * m
        elif bo.state == "vwind":
            b.vx = 0
            if bo.t <= 0:
                n = 7 if m > 1 else 5
                base = math.atan2(pb.cy - (b.y + 30), pb.cx - b.cx)
                for i in range(n):
                    a = base + (i - (n - 1) / 2) * 0.2
                    pr = Proj(b.cx, b.y + 30, math.cos(a) * 300, math.sin(a) * 300, 8, 20, color=(255, 140, 60) if m > 1 else (80, 200, 255))
                    pr.img = "enerji_ofkeli" if m > 1 else "enerji"
                    s.projs.append(pr)
                bo.volleys -= 1
                bo.state, bo.t = ("vwind", 0.45) if bo.volleys > 0 else ("idle", 1.0 / m)
        b.vy = min(b.vy + GRAV * dt, MAXFALL)
        hx = s.move(b, dt)
        if bo.state == "charge" and hx:
            bo.state, bo.t, b.vx = "idle", 0.9 / m, 0
            s.shake = 12
            if m > 1:
                for _ in range(5):
                    pr = Proj(random.uniform((s.gate_x + 2) * T, (s.exit_x - 1) * T), T * 1.5, 0, 0, 10, 20, 900, color=(240, 190, 40))
                    pr.img = "altin"
                    s.projs.append(pr)
        elif bo.state == "leap" and bo.t <= 0 and b.ground:
            for d in (-1, 1):
                pr = Proj(b.cx, b.y + b.h - 14, d * 380 * m, 0, 12, 20, wave=True)
                pr.img = "sok"
                s.projs.append(pr)
            bo.state, bo.t, b.vx = "idle", 0.8 / m, 0
            s.shake = 14
        if bo.stun <= 0 and b.rect.colliderect(pb.rect):
            s.hurt_player(25, b.cx, src=bo)

    def update_props(s, dt):
        pr = s.p.b.rect
        for ch in s.chests:
            if not ch[2] and pr.colliderect(pygame.Rect(ch[0] - 16, ch[1] - 24, 32, 24)):
                ch[2] = True
                gold = random.randint(20, 50)
                s.gain(0, gold)
                s.pop(f"+{gold} Altın", ch[0] - 30, ch[1] - 50, (255, 215, 90))
                s.burst(ch[0], ch[1] - 16, (255, 215, 90), 24, 240, 4)
        for pl in s.plates:
            pl[2] = max(0.0, pl[2] - dt)
            if pl[3] > 0:
                pl[3] -= dt
                if pl[3] <= 0:
                    for k in (-1, 0, 1):
                        s.projs.append(Proj(pl[0] + k * 40 + random.uniform(-8, 8), T * 1.3, 0, 0, 11, 15, 1500,
                                            color=(150, 140, 130), kind="rock", life=3.0))
            elif pl[2] <= 0 and s.p.b.ground and pr.colliderect(pygame.Rect(pl[0] - 16, pl[1] - 8, 32, 8)):
                pl[2], pl[3] = 4.0, 0.45
                s.shake = max(s.shake, 5)
                s.ses("block")
                for _ in range(10):
                    s.parts.append([pl[0] + random.uniform(-60, 60), T * 1.1, 0, random.uniform(40, 120), 0.6, 0.6, (120, 110, 100), 3, 400])
        b = s.p.b
        for c in s.carts:
            c[2] += c[3] * 230 * dt
            if not c[0] <= c[2] <= c[1]:
                c[2], c[3] = max(c[0], min(c[1], c[2])), -c[3]
                s.parts.append([c[2] + c[3] * -16, GROUND * T - 10, -c[3] * 80, -90, 0.3, 0.3, (255, 210, 120), 3, 300])
            if pr.colliderect(pygame.Rect(c[2] - 26, GROUND * T - 30, 52, 30)):
                s.hurt_player(15, c[2] - c[3] * 40)
            if random.random() < 0.3:
                s.parts.append([c[2] - c[3] * 20, GROUND * T - 4, -c[3] * random.uniform(30, 90), -random.uniform(20, 80),
                                0.25, 0.25, (255, 200, 100), 2, 300])
        for st in s.stals:
            if st[3]:
                continue
            if st[2] > 0:
                st[2] -= dt
                if st[2] <= 0:
                    st[3] = True
                    s.projs.append(Proj(st[0], st[1] + 20, 0, 0, 12, 20, 1700, color=(120, 110, 140), kind="stal", life=3.0))
            elif abs(b.cx - st[0]) < 70 and b.y > st[1]:
                st[2] = 0.35
                s.ses("crystal")
            elif random.random() < 0.02:
                s.parts.append([st[0] + random.uniform(-6, 6), st[1] + 30, 0, 40, 0.8, 0.8, (110, 100, 130), 2, 300])
        feet = [(tx, int(b.y + b.h + 2) // T) for tx in range(int(b.x) // T, int(b.x + b.w - 1) // T + 1)]
        for key, cr in s.crumbles.items():
            if cr[0] == 0 and b.ground and key in feet:
                cr[0], cr[1] = 1, 0.45
                s.ses("block")
            elif cr[0] == 1:
                cr[1] -= dt
                if cr[1] <= 0:
                    cr[0], cr[1] = -1, 3.5
                    for _ in range(8):
                        s.parts.append([key[0] * T + random.uniform(0, T), key[1] * T + random.uniform(0, T), random.uniform(-60, 60),
                                        random.uniform(-40, 60), 0.9, 0.9, random.choice(((112, 106, 128), (80, 74, 98))), 6, 900])
            elif cr[0] == -1:
                cr[1] -= dt
                if cr[1] <= 0 and not pr.colliderect(pygame.Rect(key[0] * T, key[1] * T, T, T)):
                    cr[0] = 0
        for q in s.smokes:
            q[0] += q[2] * dt
            q[1] += q[3] * dt
            q[2] *= 0.93
            q[3] = q[3] * 0.93 - 14 * dt
            q[4] += 26 * dt
            q[5] -= dt
        s.smokes = [q for q in s.smokes if q[5] > 0]
        for q in s.cracks:
            q[2] -= dt
        s.cracks = [q for q in s.cracks if q[2] > 0]

    def update_descend(s, dt):
        b = s.p.b
        s.desc_t += dt
        t, cx = s.desc_t, s.door_x * T + T / 2
        if 0.2 < t < 0.42 and not s.p.b.vy:
            b.vy = -330
            s.ses("jump")
        if t > 0.2:
            b.x += (cx - b.cx) * min(1, dt * 8)
            b.vy += GRAV * dt
            b.y += b.vy * dt
        s.parts = [q for q in s.parts if q[4] > 0]
        if s.desc_t > 1.6:
            if s.level >= LAST_LEVEL:
                s.state, s.sel = "win", 0
            elif (s.level % 2 or s.level == BOSS_LEVEL + 1) and s.level != BOSS_LEVEL:
                s.load_level(s.level + 1)
            else:
                s.camp, s.state = Camp(s), "camp"

    def update_land(s, dt):
        b = s.p.b
        s.land_t += dt
        if s.landed is None:
            b.vx, b.vy = 0.0, min(b.vy + GRAV * dt, MAXFALL)
            s.move(b, dt)
            if b.ground:
                s.landed, s.shake = s.land_t, 10
                s.impact(b.cx, b.y + b.h, 0.6)
                s.ses("slam")
        elif s.land_t - s.landed > 0.8:
            s.state = "play"

    def update(s, dt):
        if s.state in ("intro", "camp"):
            getattr(s, s.state).update(dt)
            return
        if s.state == "burn":
            s.burn_t += dt
            if s.burn_t > 4.3:
                s.load_level(BOSS_LEVEL + 1)
            return
        s.msg_t = max(0, s.msg_t - dt)
        s.shake = max(0, s.shake - dt * 40)
        s.flash_t = max(0, s.flash_t - dt)
        if s.hitstop > 0:
            s.hitstop -= dt
            return
        if s.state == "dead":
            s.dead_t -= dt
            if s.dead_t <= 0:
                s.p.load(s.snap)
                s.load_level(s.level)
        if s.state == "descend":
            s.update_descend(dt)
        if s.state == "land":
            s.update_land(dt)
        if s.state == "outro":
            s.outro.update(dt)
            for q in s.parts:
                q[3] += q[8] * dt
                q[0] += q[2] * dt
                q[1] += q[3] * dt
                q[4] -= dt
            s.parts = [q for q in s.parts if q[4] > 0]
            if s.outro.done:
                s.state, s.exit_t, s.outro = "play", s.time, None
        if s.state != "play":
            return
        if s.room:
            s.room.update(dt, s)
        if s.timestop > 0:
            s.timestop -= dt
            if s.timestop <= 0:
                s.say("Zaman akıyor!", 1.0)
            return
        s.update_player(dt)
        s.update_props(dt)
        if s.lava:
            s.cave.update(s, dt)
        for e in s.enemies:
            s.update_enemy(e, dt)
        s.update_boss(dt)
        pb = s.p.b.rect
        for q in s.erupts:
            q[2] -= dt
            if not q[3] and q[2] <= 0:
                q[3], q[2] = True, 0.5
                s.burst(q[0], q[1], (110, 100, 90), 10, 180, 4)
            elif q[3] and pb.colliderect(pygame.Rect(q[0] - 22, q[1] - 96, 44, 96)):
                s.hurt_player(20, q[0])
        s.erupts = [q for q in s.erupts if q[2] > 0]
        for q in s.lasers:
            q[1] -= dt
            if not q[2] and q[1] <= 0:
                q[2], q[1] = True, 0.3
                s.shake = 6
            elif q[2] and q[0].colliderect(pb):
                s.hurt_player(20, q[0].centerx)
        s.lasers = [q for q in s.lasers if not (q[2] and q[1] <= 0)]
        for pr in s.projs:
            pr.vy += pr.grav * dt
            pr.x += pr.vx * dt
            pr.y += pr.vy * dt
            pr.life -= dt
            if pr.life <= 0 or (not pr.ghost and s.solid(int(pr.x) // T, int(pr.y) // T)) or pr.y > LH * T:
                pr.dead = True
                s.burst(pr.x, pr.y, pr.color, 5, 120, 3)
                if pr.kind == "stal":
                    s.impact(pr.x, (int(pr.y) // T) * T, 0.6)
                    s.shake = max(s.shake, 6)
                    s.ses("slam")
            elif pr.friendly:
                for e in s.targets():
                    if id(e) not in pr.hits and e.b.rect.inflate(pr.r, pr.r).collidepoint(pr.x, pr.y):
                        pr.hits.add(id(e))
                        s.damage(e, pr.dmg, 200 if pr.vx > 0 else -200)
                        s.apply(e, pr)
                        if not pr.pierce:
                            pr.dead = True
                            break
            elif pb.inflate(pr.r, pr.r).collidepoint(pr.x, pr.y) and s.p.iframes <= 0:
                s.hurt_player(pr.dmg, pr.x, proj=pr)
                pr.dead = not pr.friendly
            if pr.kind == "lion" and random.random() < 0.6:
                s.parts.append([pr.x - pr.vx * 0.04, pr.y + random.uniform(-20, 20), 0, 0, 0.4, 0.4, (250, 120, 30), 8, 0])
        for pr in s.projs:
            if pr.dead and pr.kind in ("fire", "bomb"):
                s.explode(pr)
        s.projs = [pr for pr in s.projs if not pr.dead]
        lavmob.update_scythes(s, dt)
        s.banner_t = max(0.0, s.banner_t - dt)
        for r in s.riders:
            r[0] += r[2] * RIDER_SPD * dt
            r[4] += dt
            if not r[5] and r[2] * (r[0] - s.p.b.cx) > -40:
                r[5] = True
                s.booms.append([r[0] + r[2] * 60, r[1] - 50, 0.0, r[2]])
                s.shake = max(s.shake, 7)
                if r is s.riders[0]:
                    s.ses("dash")
                for _ in range(14):
                    a = random.uniform(-1.2, 1.2)
                    s.parts.append([r[0] + r[2] * 60, r[1] - 50, r[2] * math.cos(a) * random.uniform(200, 420), math.sin(a) * 260,
                                    0.35, 0.35, random.choice(((255, 255, 240), (255, 226, 130), (190, 230, 255))), 2, 0])
            hb = pygame.Rect(r[0] - 40, r[1] - 90, 80, 90)
            for e in s.targets():
                if id(e) not in r[3] and hb.colliderect(e.b.rect):
                    r[3].add(id(e))
                    s.damage(e, RIDER_DMG, kx=r[2] * 300)
                    s.burst(e.b.cx, e.b.cy, (255, 215, 110), 16, 300, 3)
                    s.shake = max(s.shake, 5)
            for _ in range(2):
                if random.random() < 0.6:
                    s.parts.append([r[0] - r[2] * random.uniform(5, 45), r[1] - 3, -r[2] * random.uniform(40, 130), -random.uniform(20, 90),
                                    0.5, 0.5, random.choice(((170, 150, 120), (130, 115, 95))), random.randint(3, 6), 200])
            if random.random() < 0.35:
                s.parts.append([r[0] + r[2] * 84, r[1] - 62, -r[2] * 40, random.uniform(-30, 30), 0.3, 0.3, (255, 226, 130), 2, 0])
        for q in s.booms:
            q[2] += dt
            q[0] += q[3] * RIDER_SPD * 0.5 * dt
        s.booms = [q for q in s.booms if q[2] < 0.35]
        for q in s.rings:
            q[2] += dt
        s.rings = [q for q in s.rings if q[2] < 0.4]
        for q in s.dash_trail:
            q[3] -= dt
        s.dash_trail = [q for q in s.dash_trail if q[3] > 0]
        pp = s.p
        if pp.dash_t > 0:
            for _ in range(2):
                s.parts.append([pp.b.cx - pp.facing * random.uniform(0, 20), pp.b.y + random.uniform(8, pp.b.h - 6), -pp.facing * random.uniform(60, 160),
                                random.uniform(-20, 20), 0.3, 0.3, random.choice(((255, 226, 130), (255, 255, 230))), 2, 0])
            if pp.b.ground:
                s.parts.append([pp.b.cx - pp.facing * 10, pp.b.y + pp.b.h - 3, -pp.facing * random.uniform(40, 120), -random.uniform(20, 70),
                                0.4, 0.4, random.choice(((170, 150, 120), (130, 115, 95))), random.randint(3, 5), 200])
        if s.banner_t > 0 and random.random() < 0.5:
            pb = s.p.b
            s.parts.append([pb.cx + random.uniform(-16, 16), pb.y - 40, random.uniform(-20, 20), -60, 0.6, 0.6, (255, 220, 120), 2, 0])
        s.riders = [r for r in s.riders if r[4] < 2.8]
        for e in s.enemies:
            if e.hp <= 0 and e.kind in s.sheets and e.b.y < LH * T:
                s.corpses.append([e.kind, e.b.cx, e.b.y + e.b.h, e.dir, 0.0])
        for c in s.corpses:
            c[4] += dt
            if c[0] == "i":
                gy = s.ground_y(c[1], c[2] - 4)
                c[2] = min(gy if gy is not None else c[2], c[2] + 420 * dt)
        s.corpses = [c for c in s.corpses if c[4] < 1.6]
        s.enemies = [e for e in s.enemies if e.hp > 0]
        for q in s.bolts:
            q[4] -= dt
        s.bolts = [q for q in s.bolts if q[4] > 0]
        for q in s.parts:
            q[2] *= 0.96
            q[3] += q[8] * dt
            q[0] += q[2] * dt
            q[1] += q[3] * dt
            q[4] -= dt
        s.parts = [q for q in s.parts if q[4] > 0]
        for q in s.pops:
            q[2] -= 30 * dt
            q[3] -= dt
        s.pops = [q for q in s.pops if q[3] > 0]
        tx = s.p.b.cx - W / 2 + s.p.facing * 60
        ty = s.p.b.cy - H / 2 - 40
        s.cam.x += (tx - s.cam.x) * min(1, dt * 6)
        s.cam.y += (ty - s.cam.y) * min(1, dt * 6)
        s.cam.x = max(s.gate_x * T + 12 if s.arena else 0, min(s.cam.x, ((s.exit_x + 1) * T if s.boss else s.lw * T) - W))
        s.cam.y = max(0, min(s.cam.y, LH * T - H))

    def tinted(s, img, m, warn=False):
        if m.flash > 0:
            col, mode = (255, 255, 255), pygame.BLEND_RGB_MAX
        else:
            mode = pygame.BLEND_RGB_MULT
            col = (150, 220, 255) if m.frozen > 0 else (255, 230, 90) if m.stun > 0 else (255, 90, 90) if warn \
                else (255, 170, 120) if m.burn > 0 else (160, 255, 140) if m.poison > 0 else None
            if not col:
                return img
        img = img.copy()
        img.fill(col, special_flags=mode)
        return img

    def draw_world(s, surf, ox, oy):
        if s.room:
            s.room.back(surf, ox, oy, not s.gate, bool(s.boss and s.boss.rage > 1), s.door_open())
        else:
            surf.blit(s.sky2 if GFX2 else s.sky, (0, 0))
            for lay, k in () if s.lava else zip(*((s.layers2, (0.12, 0.3, 0.55)) if GFX2 else (s.layers, (0.2, 0.45)))):
                o = -(ox * k) % (W * 2)
                surf.blit(lay, (o - W * 2, 0))
                surf.blit(lay, (o, 0))
        if GFX2 and not s.room and not s.lava:
            for bx, by, ph, sp, k in s.bats:
                x = (bx + s.time * sp - ox * k) % (W + 200) - 100
                y = by + math.sin(s.time * 2.2 + ph) * 26 - oy * k * 0.3
                img = s.bat_img[2 if k < 0.8 else 3][int(s.time * 12 + ph * 3) % 4]
                surf.blit(pygame.transform.flip(img, sp < 0, False), (x, y))
        s.cave.back(surf, ox, oy, s.time)
        x0, y0 = int(ox) // T, int(oy) // T
        open_ = lambda a, b: 0 <= b < LH and 0 <= a < s.lw and s.grid[b][a] not in "#c"
        for ty in range(max(0, y0), min(LH, y0 + H // T + 2)):
            for tx in range(max(0, x0), min(s.lw, x0 + W // T + 2)):
                c = s.grid[ty][tx]
                x, y = tx * T - ox, ty * T - oy
                if s.room and s.gate_x < tx < s.exit_x and c in "#=":
                    continue
                ts = s.tiles_navy if s.room else s.tiles_lava if s.lava else s.tileset
                if c == "#":
                    down = open_(tx, ty + 1)
                    surf.blit(ts.get(open_(tx, ty - 1), down, open_(tx - 1, ty), open_(tx + 1, ty), tx * 7 + ty * 13), (x, y))
                    if down and s.grid[ty + 1][tx] == " " and (tx * 5) % 3 == 0:
                        surf.blit(ts.drip, (x + 10, y + T))
                    if down and ty >= 5 and ty < GROUND - 1 and s.grid[ty + 1][tx] == " ":
                        k = (tx * 3 + ty) % 4
                        pts = [(x + 2, y + T), (x + T - 2, y + T), (x + T // 2 + (k - 2) * 2, y + T + 12 + k * 4)]
                        pygame.draw.polygon(surf, ts.teeth, pts)
                        pygame.draw.polygon(surf, (24, 16, 20), pts, 2)
                        if k % 2 and not s.room and not s.lava:
                            pygame.draw.line(surf, (58, 100, 48), (x + 6 + k * 4, y + T), (x + 6 + k * 4, y + T + 10 + k * 3), 2)
                elif c == "c":
                    st, tm = s.crumbles[(tx, ty)]
                    if st >= 0:
                        jx = random.randint(-2, 2) if st == 1 else 0
                        surf.blit(ts.get(open_(tx, ty - 1), True, True, True, tx), (x + jx, y))
                        for a, b in (((6, 4), (14, 14)), ((14, 14), (10, 26)), ((22, 6), (18, 18))):
                            pygame.draw.line(surf, (24, 16, 20), (x + jx + a[0], y + a[1]), (x + jx + b[0], y + b[1]), 2)
                elif c == "=":
                    pygame.draw.rect(surf, (24, 16, 20), (x, y, T, 12))
                    pygame.draw.rect(surf, (168, 112, 64), (x + 1, y + 2, T - 2, 4))
                    pygame.draw.rect(surf, (124, 80, 46), (x + 1, y + 6, T - 2, 4))
                    pygame.draw.rect(surf, (86, 54, 32), (x + T - 6, y + 2, 2, 8))
                    surf.fill((160, 166, 186), (x + 4, y + 4, 2, 2))
                elif c == "^" and not s.lava:
                    surf.blit(s.tileset.spike, (x, y))
        for cx, cy, t, lines in s.cracks:
            for pts in lines:
                pp = [(px - ox, py - oy) for px, py in pts]
                pygame.draw.lines(surf, (24, 16, 20), False, pp, 3 if t > 0.6 else 2)
                pygame.draw.lines(surf, (150, 140, 170), False, [(px + 1, py + 2) for px, py in pp], 1)
        if s.gate:
            gx = s.gate_x * T - ox
            for i in range(4):
                for yy in range(T, GROUND * T, 16):
                    surf.blit(s.tileset.bar, (gx + 2 + i * 8, yy - oy))
        dx, dy = s.door_x * T + T // 2 - 48 - ox, GROUND * T - oy
        hr = s.hole.get_rect(midtop=(dx + 48, dy - 8))
        surf.blit(s.hole, hr)
        tail = s.hole.subsurface((0, hr.h - 24, hr.w, 24))
        for y in range(hr.bottom, H, 24):
            surf.blit(tail, (hr.x, y))
        for cx, cy, opened in s.chests:
            surf.blit(s.tileset.chest[opened], (cx - 16 - ox, cy - 24 - oy))
        for px, py, cd, fuse in s.plates:
            surf.blit(s.tileset.plate, (px - 16 - ox, py - 6 - oy + (2 if cd > 3.4 else 0)))
        if s.boss:
            surf.blit(s.tileset.grate, (dx, dy - 4))
        else:
            surf.blit(s.hole_arrow, s.hole_arrow.get_rect(midbottom=(dx + 48, dy - 30 + 6 * math.sin(s.time * 4))))
        pygame.draw.rect(surf, (24, 16, 20), (dx - 22, dy - 74, 8, 74))
        pygame.draw.rect(surf, (124, 80, 46), (dx - 20, dy - 72, 4, 72))
        pygame.draw.rect(surf, (24, 16, 20), (dx - 28, dy - 92, 20, 22))
        pygame.draw.rect(surf, (255, 190, 90), (dx - 25, dy - 88, 14, 15))
        pygame.draw.rect(surf, (255, 240, 180), (dx - 21, dy - 84, 6, 7))
        for x, gy, t, active in s.erupts:
            ex, ey = x - ox, gy - oy
            if active:
                fr = s.cimg["fiskirma"]
                img = fr[min(len(fr) - 1, int((0.5 - t) * len(fr) / 0.5))]
            else:
                img = s.cimg["isaret"][int(s.time * 8) % 2]
            surf.blit(img, img.get_rect(midbottom=(ex, ey + 2)))
        for r, t, active in s.lasers:
            rr = r.move(-ox, -oy)
            if active:
                pygame.draw.rect(surf, (120, 220, 255), rr)
                pygame.draw.rect(surf, (255, 255, 255), rr.inflate(-10 if rr.w < rr.h else 0, -10 if rr.h < rr.w else 0))
            else:
                line = pygame.Surface(rr.size, pygame.SRCALPHA)
                line.fill((230, 40, 40, 70 + int(70 * abs(math.sin(s.time * 12)))))
                surf.blit(line, rr.topleft)
        if GFX2:
            lm = s.lm_small
            lm.fill(s.amb)
            light = lambda x, y, r, col: lm.blit(band_glow(max(2, r // 4), col), (x / 4 - r // 4, y / 4 - r // 4), special_flags=pygame.BLEND_RGB_ADD)
        else:
            lm = s.lightmap
            lm.fill(AMB)
            light = lambda x, y, r, col: lm.blit(glow(r, col), (x - r, y - r), special_flags=pygame.BLEND_RGB_ADD)
        adds = []
        for x, y, col, d in s.crystals:
            cx, cy = x - ox, y - oy
            if GFX2 and d > 0 and -60 < cx < W + 60 and -60 < cy < H + 60:
                for o, hh in ((-7, 8), (3, 12), (11, 6)):
                    pygame.draw.rect(surf, (24, 16, 20), (cx + o - 1, cy - hh, 4, hh))
                    pygame.draw.rect(surf, (200, 210, 190), (cx + o, cy - hh, 2, hh))
                    pygame.draw.ellipse(surf, (24, 16, 20), (cx + o - 6, cy - hh - 6, 14, 8))
                    pygame.draw.ellipse(surf, (90, 230, 210), (cx + o - 5, cy - hh - 5, 12, 6))
                    surf.set_at((int(cx + o - 1), int(cy - hh - 4)), (220, 255, 250))
                light(cx, cy - 8, 90, (60, 170, 160))
                adds.append((cx, cy - 10, 10, (30, 90, 80)))
            elif not GFX2 and -120 < cx < W + 120 and -120 < cy < H + 120:
                for o, h in ((0, 34), (-9, 20), (9, 16)):
                    pts = [(cx + o - 4, cy), (cx + o, cy - d * h), (cx + o + 4, cy)]
                    pygame.draw.polygon(surf, col, pts)
                    pygame.draw.line(surf, shade(col, 70), (cx + o - 1, cy - d * 3), (cx + o, cy - d * (h - 3)), 2)
                    pygame.draw.polygon(surf, (28, 20, 30), pts, 1)
                light(cx, cy - d * 10, 120, tuple(v * 2 // 3 for v in col))
                adds.append((cx, cy - d * 10, 16, tuple(v // 3 for v in col)))
        s.cave.front(surf, ox, oy, s.time)
        s.cave.lights(light, ox, oy, s.time)
        if s.room:
            s.room.lights(light, ox, oy)
        for k, x, y, d, t in s.corpses:
            s.anim(surf, s.sheets[k], "death", t, 8, False, d, x - ox, y - oy, alpha=int(255 * min(1, (1.6 - t) * 2)))
        for e in s.enemies:
            s.draw_enemy(surf, e, ox, oy)
        lavmob.draw_scythes(s, surf, ox, oy)
        if s.boss:
            s.draw_boss(surf, ox, oy)
            light(s.boss.b.cx - ox, s.boss.b.cy - oy - 40, 300, (70, 150, 230))
        s.draw_fx(surf, ox, oy)
        if s.state == "descend":
            surf.set_clip(pygame.Rect(0, 0, W, GROUND * T - oy))
        s.draw_player(surf, ox, oy)
        surf.set_clip(None)
        s.cave.water(surf, ox, oy, s.time)
        for r in s.riders:
            i, d = int(r[4] * 14) % len(s.knight[1]), r[2]
            a = max(0.0, min(1.0, r[4] * 4, (2.8 - r[4]) * 3))
            kw, kh = s.knight[1][0].get_size()
            fx, fy = r[0] - ox - kw // 2, r[1] - oy - kh
            sh = pygame.Surface((90, 12), pygame.SRCALPHA)
            pygame.draw.ellipse(sh, (0, 0, 0, int(110 * a)), sh.get_rect())
            surf.blit(sh, (r[0] - ox - 45 + d * 8, r[1] - oy - 7))
            img = s.knight[d][i].copy()
            img.set_alpha(int(255 * a))
            surf.blit(img, (fx, fy))
            light(r[0] - ox, r[1] - oy - 40, 150, (200, 160, 80))
        if s.banner_t > 0:
            light(s.p.b.cx - ox, s.p.b.y - oy - 30, 190, (210, 170, 70))
        light(s.p.b.cx - ox, s.p.b.cy - oy, 260, (255, 235, 200))
        light(dx - 18, dy - 80, 150, (220, 160, 70))
        light(dx + 48, dy + 16, 120, (240, 180, 100))
        for cx, cy, opened in s.chests:
            if not opened:
                light(cx - ox, cy - 12 - oy, 90, (200, 160, 60))
        for x, gy, t, active in s.erupts:
            light(x - ox, gy - oy, 70, (160, 30, 30) if not active else (40, 120, 50))
        for r, t, active in s.lasers:
            rr = r.move(-ox, -oy)
            light(rr.centerx, rr.centery, 150 if active else 60, (90, 180, 230) if active else (120, 20, 20))
        for pr in s.projs:
            s.draw_proj(surf, pr, ox, oy)
            x, y = int(pr.x - ox), int(pr.y - oy)
            c = (240, 120, 40) if pr.kind == "lion" or pr.wave else (120, 220, 255) if pr.friendly and pr.kind not in ("arrow", "knife") else pr.color
            big = pr.kind == "lion"
            light(x, y, 180 if big else 80, tuple(v * 3 // 4 for v in c))
            adds.append((x, y, 50 if big else 18, tuple(v // 2 for v in c)))
        for x1, y1, x2, y2, t in s.bolts:
            pts = [(x1 - ox + (x2 - x1) * i / 6 + (random.uniform(-8, 8) if 0 < i < 6 else 0),
                    y1 - oy + (y2 - y1) * i / 6 + (random.uniform(-8, 8) if 0 < i < 6 else 0)) for i in range(7)]
            pygame.draw.lines(surf, (255, 240, 90), False, pts, 3)
            pygame.draw.lines(surf, (255, 255, 255), False, pts, 1)
            light((x1 + x2) / 2 - ox, (y1 + y2) / 2 - oy, 120, (200, 190, 80))
        surf.blit(pygame.transform.scale(lm, (W, H)) if GFX2 else lm, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
        s.cave.glow(surf, ox, oy, s.time)
        if s.state == "outro":
            s.outro.draw(surf, ox, oy)
        if s.room:
            s.room.glow(surf, ox, oy)
        for x, y, vx, vy, r, life, ml, sh in s.smokes:
            k = life / ml
            rr = int(r)
            puff = pygame.Surface((rr * 2 + 4, rr * 2 + 4), pygame.SRCALPHA)
            base = ((120, 112, 130), (100, 92, 110), (140, 130, 140))[sh]
            pygame.draw.circle(puff, (*base, int(170 * k)), (rr + 2, rr + 2), rr)
            pygame.draw.circle(puff, (min(255, base[0] + 40), min(255, base[1] + 40), min(255, base[2] + 40), int(120 * k)),
                               (rr, rr - rr // 3), max(2, rr // 2))
            surf.blit(puff, (x - ox - rr - 2, y - oy - rr - 2))
        adds.append((dx + 48, dy + 18, 64, (70, 52, 30)))
        for xx in (dx, dx + 94):
            pygame.draw.line(surf, (200, 150, 80) if not s.boss else (110, 110, 130), (xx, dy), (xx, dy + 40), 2)
        for x, y, r, col in adds:
            surf.blit(glow(r, col), (x - r, y - r), special_flags=pygame.BLEND_RGB_ADD)
        for m_, gx, gy, life in s.dash_trail:
            k = (life / 0.28) ** 2
            if k > 0.8:
                continue
            surf.blit(m_.to_surface(setcolor=(int(170 * k), int(126 * k), int(46 * k)), unsetcolor=(0, 0, 0)), (gx - ox, gy - oy),
                      special_flags=pygame.BLEND_RGB_ADD)
        for bx, by, bt, bd in s.booms:
            k = (1 - bt / 0.35) ** 0.5
            for j, (col, w) in enumerate((((255, 255, 255), 4), ((255, 226, 140), 3), ((170, 220, 255), 2))):
                rad = 20 + (bt - j * 0.04) * 520
                if rad <= 8:
                    continue
                c = tuple(int(v * k) for v in col)
                rr = pygame.Rect(0, 0, rad * 0.55, rad * 1.5)
                rr.center = (bx - ox, by - oy)
                pygame.draw.arc(surf, c, rr, -1.25 if bd > 0 else 1.9, 1.25 if bd > 0 else 4.4, w)
                rr.w = rad * 0.3
                rr.center = (bx - ox - bd * rad * 0.2, by - oy)
                pygame.draw.arc(surf, tuple(v // 2 for v in c), rr, -1.1 if bd > 0 else 2.0, 1.1 if bd > 0 else 4.2, 1)
        for rx, ry, rt in s.rings:
            if rt < 0:
                continue
            k = max(0.0, 1 - rt / 0.4)
            rw = 16 + rt * 220
            pygame.draw.ellipse(surf, (int(255 * k), int(220 * k), int(120 * k)), (rx - ox - rw / 2, ry - oy - rw * 0.15, rw, rw * 0.3), 2)
        if s.p.dash_t > 0:
            pb, d = s.p.b, s.p.facing
            for k in range(3):
                ly = pb.y - oy + 14 + k * 14 + int(s.time * 60 + k * 7) % 4 * 2
                lx = pb.cx - ox - d * (26 + k * 10)
                pygame.draw.line(surf, (255, 240, 200), (lx, ly), (lx - d * (24 + k * 8), ly), 2)
        for r in s.riders:
            n = len(s.knight[1])
            i, d = int(r[4] * 14) % n, r[2]
            if 0.15 < r[4] < 2.6:
                kw, kh = s.knight[1][0].get_size()
                fx, fy = r[0] - ox - kw // 2, r[1] - oy - kh
                for k in (1, 2, 3):
                    surf.blit(s.knight_ghost[d][k - 1][(i - k) % n], (fx - d * k * 22, fy), special_flags=pygame.BLEND_RGB_ADD)
                s.sonic_cone(surf, r[0] - ox + d * kw * 0.42, r[1] - oy - kh * 0.45, d, r[4])
                for k in range(3):
                    ly = r[1] - oy - 34 - k * 16 + (i + k * 5) % 4 * 3
                    lx = r[0] - ox - d * (70 + k * 14)
                    pygame.draw.line(surf, (255, 240, 200), (lx, ly), (lx - d * (26 + k * 8), ly), 2)
        for k2, sp, yy in ((0.7, 18, H - 220), (0.4, -10, H - 330)):
            fo = -(ox * k2 + s.time * sp) % (W * 2)
            for k in (0, -W * 2):
                surf.blit(s.fog_lava if s.lava else s.fog, (fo + k, yy))
        for q in s.parts:
            sz = max(1, int(q[7] * q[4] / q[5]))
            pygame.draw.rect(surf, q[6], (q[0] - ox - sz / 2, q[1] - oy - sz / 2, sz, sz))
        for text, x, y, t, col in s.pops:
            img = s.f_s.render(text, True, col)
            img.set_alpha(int(255 * min(1, t * 2)))
            surf.blit(img, (x - ox, y - oy))

    def draw_proj(s, surf, pr, ox, oy):
        x, y = int(pr.x - ox), int(pr.y - oy)
        sp = math.hypot(pr.vx, pr.vy) or 1
        ux, uy = pr.vx / sp, pr.vy / sp
        im = getattr(pr, "img", None)
        if im:
            img = s.cimg[im]
            if isinstance(img, list):
                img = img[int(s.time * 12) % len(img)]
            if im in ("bicak", "tohum", "ates_topu"):
                img = pygame.transform.rotate(img, -math.degrees(math.atan2(pr.vy, pr.vx)))
                surf.blit(img, img.get_rect(center=(x, y)))
            elif im.startswith("sok"):
                img = img if pr.vx > 0 else pygame.transform.flip(img, True, False)
                surf.blit(img, img.get_rect(midbottom=(x, y + pr.r + 2)))
            else:
                surf.blit(img, img.get_rect(center=(x, y)))
        elif pr.kind == "stal":
            surf.blit(s.cave.trap_stal, (x - 12, y - 22))
        elif pr.kind == "arrow" and hasattr(pr, "art"):
            img = pygame.transform.rotate(s.arrow_img[pr.art], -math.degrees(math.atan2(pr.vy, pr.vx)))
            surf.blit(img, img.get_rect(center=(x - ux * 8, y - uy * 8)))
            if pr.elem:
                pygame.draw.circle(surf, pr.color, (x, y), 4)
        elif pr.kind in ("arrow", "knife"):
            n = 18 if pr.kind == "arrow" else 14
            tail = (x - ux * n, y - uy * n)
            pygame.draw.line(surf, (20, 16, 36), tail, (x, y), 5)
            pygame.draw.line(surf, (200, 160, 110) if pr.kind == "arrow" else (225, 230, 240), tail, (x, y), 3)
            pygame.draw.circle(surf, pr.color, (x, y), 4)
        elif pr.kind == "lion":
            f = 1 if pr.vx > 0 else -1
            for i in range(10):
                a = i * math.tau / 10 + s.time * 3
                pygame.draw.polygon(surf, (240, 110, 30), [(x + math.cos(a - 0.3) * 26, y + math.sin(a - 0.3) * 26),
                                                           (x + math.cos(a) * 42, y + math.sin(a) * 42),
                                                           (x + math.cos(a + 0.3) * 26, y + math.sin(a + 0.3) * 26)])
            pygame.draw.circle(surf, (220, 60, 30), (x, y), 28)
            pygame.draw.circle(surf, (252, 196, 60), (x + f * 6, y + 2), 18)
            pygame.draw.circle(surf, (20, 16, 36), (x + f * 12, y - 4), 3)
            pygame.draw.circle(surf, (20, 16, 36), (x + f * 2, y - 4), 3)
            pygame.draw.polygon(surf, (120, 50, 20), [(x + f * 22, y + 4), (x + f * 15, y + 10), (x + f * 24, y + 11)])
        elif pr.kind == "shock":
            d = 1 if pr.vx > 0 else -1
            gy = y + 18
            for i in range(5):
                px = x - d * i * 10
                hh = 36 - i * 6 + 4 * math.sin(s.time * 30 + i)
                pygame.draw.polygon(surf, (31, 26, 26), [(px - 7, gy), (px, gy - hh - 3), (px + 7, gy)])
                pygame.draw.polygon(surf, pr.color, [(px - 5, gy), (px, gy - hh), (px + 5, gy)])
                pygame.draw.line(surf, (255, 255, 255), (px, gy - hh + 3), (px - 2, gy - 4), 1)
        elif pr.wave:
            pygame.draw.ellipse(surf, (255, 120, 40), (x - 10, y - 18, 20, 34))
        else:
            c = (120, 220, 255) if pr.friendly else pr.color
            pygame.draw.circle(surf, (20, 16, 36), (x, y), pr.r + 4)
            pygame.draw.circle(surf, c, (x, y), pr.r + 2)
            pygame.draw.circle(surf, (255, 255, 255), (x - 2, y - 2), max(2, pr.r // 3))

    def anim(s, surf, sp, a, t, fps, loop, facing, fx, fy, mob=None, warn=False, sx=1.0, sy=1.0, alpha=255, rot=0):
        frames, offx, offy = sp[a]
        i = int(max(0.0, t) * fps)
        img = frames[i % len(frames) if loop else min(i, len(frames) - 1)]
        if mob is not None:
            img = s.tinted(img, mob, warn)
        if (sx, sy) != (1, 1):
            img = pygame.transform.scale(img, (int(img.get_width() * sx), int(img.get_height() * sy)))
            offx, offy = offx * sx, offy * sy
        if facing < 0:
            img = pygame.transform.flip(img, True, False)
            offx = -offx - img.get_width()
        if alpha < 255:
            img = img.copy()
            img.set_alpha(alpha)
        if rot:
            c0 = (fx + offx + img.get_width() / 2, fy + offy + img.get_height() / 2)
            img = pygame.transform.rotate(img, rot)
            surf.blit(img, img.get_rect(center=c0))
            return
        surf.blit(img, (fx + offx, fy + offy))

    def draw_enemy(s, surf, e, ox, oy):
        if e.rise <= 0:
            return
        if e.kind in lavmob.KINDS:
            lavmob.draw(s, surf, e, ox, oy)
            return
        b = e.b
        if e.kind in s.sheets:
            sp = s.sheets[e.kind]
            if e.kind == "w" and e.state != "hold" and e.state != "aim":
                a, t, fps, loop = ("rise", 0.5 - e.t, 10, False) if e.state == "rise" else ("sink", 0.4 - e.t if e.state == "sink" else 9, 10, False)
            elif e.kind == "w":
                a, t, fps, loop = "idle", s.time + e.phase, 8, True
            elif e.flash > 0:
                a, t, fps, loop = "hurt", 0.3 - e.flash, 14, False
            elif not b.ground and "jump" in sp and abs(b.vy) > 60:
                a, t, fps, loop = "jump", 0 if b.vy < 0 else 1, 1, False
            elif e.kind == "s" and e.state == "wind":
                a, t, fps, loop = "attack01", 0.4 - e.t, len(sp["attack01"][0]) / 0.4, False
            elif e.kind in "gl" and e.state in ("wind", "slam"):
                a, t, fps, loop = ("rise", 0.6 - e.t, 4 / 0.6, False) if e.state == "wind" else ("slam", 0.6 - e.t, 3 / 0.6, False)
            elif e.kind in "kd" and e.state in ("wind", "lunge"):
                a, t, fps, loop = ("attack01", 0.45 - e.t, 8, False) if e.state == "wind" else ("attack02", 0.35 - e.t, 18, False)
            elif e.kind == "s" or (e.kind == "k" and e.state == "rec"):
                a, t, fps, loop = "idle", s.time + e.phase, 8, True
            else:
                a, t, fps, loop = "walk", s.time + e.phase, 12 if e.kind == "d" else 8, True
            s.anim(surf, sp, a, t, fps, loop, e.dir, b.cx - ox, b.y + b.h - oy, e, e.state in ("wind", "aim"))
            x, y = b.x - ox, b.y - oy
            pygame.draw.rect(surf, (60, 10, 10), (x, y - 14, b.w, 4))
            pygame.draw.rect(surf, (220, 40, 40), (x, y - 14, b.w * e.hp / e.maxhp, 4))
            return
        img = s.tinted(s.esprites[e.kind][0 if e.dir < 0 else 1], e, e.state in ("wind", "aim"))
        if e.flash > 0:
            img = pygame.transform.scale(img, (int(img.get_width() * 1.15), int(img.get_height() * 0.87)))
        w, h = img.get_size()
        cx, bottom = b.cx - ox, b.y + b.h - oy
        t = s.time + e.phase
        if e.kind == "c":
            sq = math.sin(t * 9) * 0.14
            img = pygame.transform.scale(img, (int(w * (1 + sq)), int(h * (1 - sq))))
            surf.blit(img, (cx - img.get_width() / 2, bottom - img.get_height()))
        else:
            if e.kind == "s":
                fn = lambda y: math.sin(t * 2.5) * 8 * (1 - y / h) ** 1.5
            elif e.kind == "w":
                fn = lambda y: math.sin(t * 6 - y * 0.08) * 5
            else:
                fn = lambda y: math.sin(t * 12 + y * 0.3) * 2.5 if y > h * 0.7 else 0
            vis = int(h * e.rise)
            for y in range(0, vis, 3):
                surf.blit(img, (cx - w / 2 + fn(y), bottom - vis + y), pygame.Rect(0, y, w, 3))
        if e.kind == "k":
            lunge = e.state == "lunge"
            sw = pygame.transform.rotate(s.wsprites["basic"], -90 * e.dir if lunge else 0)
            hx = cx + e.dir * (30 if lunge else 22)
            surf.blit(sw, (hx - sw.get_width() / 2, b.y - oy + (40 if lunge else 24) - sw.get_height() / 2))
        if e.rise >= 1:
            x, y = b.x - ox, b.y - oy
            pygame.draw.rect(surf, (60, 10, 10), (x, y - 10, b.w, 4))
            pygame.draw.rect(surf, (220, 40, 40), (x, y - 10, b.w * e.hp / e.maxhp, 4))

    def draw_boss(s, surf, ox, oy):
        bo, b = s.boss, s.boss.b
        if bo.state != bo.ps:
            bo.ps, bo.at = bo.state, s.time
        if bo.rage > 1 and bo.rage_at is None and bo.state != "crystal":
            bo.rage_at = s.time
        el, st, m = s.time - bo.at, bo.state, bo.rage
        k = "rage" if m > 1 else "normal"
        bob = math.sin(s.time * 3) * 5
        if st == "sleep":
            return
        if st == "crystal":
            a, i = ("kristal_donusum", int(el * 10)) if el < 0.7 else ("kristal_donme", int(el * 12) % 8)
            bob = 0
        elif s.time - bo.wake_at < 1.52:
            a, i, bob = "dogma", lavmob.frame((100, 90, 90, 90, 90, 90, 70, 100, 100, 100, 110, 120, 120, 120, 140), s.time - bo.wake_at), 0
        elif s.time - bo.rw_at < 0.6:
            a, i = "geri_sarma", int((s.time - bo.rw_at) * 7)
        elif bo.rage_at is not None and s.time - bo.rage_at < 0.7:
            a, i = "ofke_donusum", int((s.time - bo.rage_at) * 10)
        elif st == "cwind":
            a, i = f"sonik_baslangic_{k}", int(el * 4 / (0.6 / m))
        elif st == "charge":
            a, i = f"sonik_dongu_{k}", int(el / 0.07) % 7
        elif st == "idle" and bo.last == "charge" and el < 0.24:
            a, i = f"sonik_bitis_{k}", int(el / 0.08)
        elif st == "leap":
            a, i = "sicrama", 2 + int(el * 10)
        elif st == "idle" and bo.last == "leap" and el < 0.35:
            a, i = "sicrama", 9 + int(el * 12)
        elif st == "vwind":
            n = len(s.cart[f"yaylim_{k}"][0])
            a, i = f"yaylim_{k}", int(el * n / (0.5 / m))
        elif st == "tswind" or s.timestop > 0:
            a, i = "zaman_durdurma", int((s.time - bo.at) * 11) if st == "tswind" else 7
        else:
            a, i = "ofke_bekleme" if m > 1 else "zaman_bekcisi_normal", int(s.time * 8) % 8
        fr, fl, (dx, dy) = s.cart[a]
        i = max(0, min(i, len(fr) - 1))
        img = (fr if bo.dir > 0 else fl)[i]
        if bo.dir < 0:
            dx = -dx - img.get_width()
        img = s.tinted(img, bo, st in ("vwind", "tswind"))
        x, y = b.cx - ox + dx, b.y + b.h - oy + dy + (0 if a == "kristal_donme" else 12) + bob
        if bo.flash > 0:
            w, h = img.get_size()
            img = pygame.transform.scale(img, (int(w * 1.06), int(h * 0.95)))
            x, y = x - w * 0.03, y + h * 0.05
        surf.blit(img, (x, y))

    def draw_fx(s, surf, ox, oy):
        keep = []
        for a, x, y, t0 in s.fx:
            fr, _, (dx, dy) = s.cart[a]
            i = int((s.time - t0) * 12)
            if i < len(fr):
                surf.blit(fr[i], (x - ox + dx, y - oy + dy))
                keep.append((a, x, y, t0))
        s.fx = keep

    def spin_axe(s, surf, fx, gy, th):
        c = math.cos(th)
        img = s.spin_img if c >= 0 else pygame.transform.flip(s.spin_img, True, False)
        img = pygame.transform.scale(img, (max(4, int(img.get_width() * max(0.15, abs(c)))), img.get_height()))
        surf.blit(img, img.get_rect(center=(fx + c * 54, gy - 24 + math.sin(th) * 5)))

    def tornado(s, surf, fx, gy, th, front):
        cols = ((176, 40, 52), (205, 205, 225), (120, 112, 140), (232, 70, 60), (90, 70, 100))
        tw = pygame.Surface((200, 130), pygame.SRCALPHA)
        if not front:
            pygame.draw.polygon(tw, (120, 104, 130, 90), [(88, 120), (112, 120), (155, 22), (45, 22)])
        for i in range(10):
            yy = 120 - 6 - i * 10
            rw = 12 + i * 5
            cx = 100 + math.sin(s.time * 17 + i * 0.7) * (2 + i * 0.6)
            rect = pygame.Rect(cx - rw, yy - 6, rw * 2, 12)
            for j in range(3):
                a0 = (th * 1.3 + i * 0.55 + j * 2.094) % 6.283
                mid = (a0 + 0.75) % 6.283
                if (mid > math.pi) == front:
                    pygame.draw.arc(tw, (*cols[(i + j) % 5], 235 if front else 170), rect, a0, a0 + 1.5, 5)
        surf.blit(tw, (fx - 100, gy - 120))

    def draw_player(s, surf, ox, oy):
        p, b = s.p, s.p.b
        hs = s.wade[p.sword]
        if s.state == "dead":
            s.anim(surf, hs, "death", 2.5 - s.dead_t, 8, False, p.facing, b.cx - ox, b.y + b.h - oy)
            return
        if s.state in ("land", "descend"):
            fx, fy = b.cx - ox, b.y + b.h - oy
            if s.state == "descend":
                t = s.desc_t
                a, t, fps = ("hazirlik", t, 10) if t < 0.2 else ("sicrama", t - 0.2, 9) if t < 0.42 else ("dusus", t, 12)
            elif s.landed is None:
                a, t, fps = "dusus", s.land_t, 12
            else:
                t = s.land_t - s.landed
                if t < 0.3:
                    s.anim(surf, s.dive, "toz", t, 10, False, p.facing, fx, fy)
                a, t, fps = ("inis", t, 10) if t < 0.45 else ("kalkma", t - 0.45, 9)
            s.anim(surf, s.dive, a, t, fps, a == "dusus", p.facing, fx, fy)
            return
        if p.atk_t > 0 and s.prev_atk <= 0:
            s.atk_at = s.time
        if p.bow_t > 0 and s.prev_bow <= 0:
            s.bow_at = s.time
        s.prev_atk, s.prev_bow = p.atk_t, p.bow_t
        if p.iframes > 0 and p.dash_t <= 0 and p.block_t < 0 and int(p.iframes * 20) % 2:
            return
        x, y, f = b.x - ox, b.y - oy, p.facing
        sc = WEAPONS[p.sword][1]
        ta, tb = s.time - s.atk_at, s.time - s.bow_at
        if p.stun > 0:
            a, t, fps, loop = "hurt", p.stun, 10, False
        elif tb < 0.4:
            a, t, fps, loop = "shoot", tb, 10, False
        elif p.spin_t > 0:
            a, t, fps, loop = "spin", 0, 1, False
        elif p.slam:
            a, t, fps, loop = "attack", 0, 1, False
        elif p.kind == "hammer" and s.time - s.slam_at < 0.32:
            a, t, fps, loop = "attack", 2 + (s.time - s.slam_at) / 0.11, 1, False
        elif p.kind == "banner" and s.banner_t > 1.1:
            a, t, fps, loop = "attack", 1.6 - s.banner_t, 8, False
        elif ta < 0.35:
            a, t, fps, loop = "attack", ta, len(hs["attack"][0]) / 0.35, False
        elif p.block_t >= 0:
            a, t, fps, loop = "block", 1 if p.block_t <= 0.12 else 0, 1, False
        elif p.dash_t > 0:
            a, t, fps, loop = "dash", s.time, 14, True
        elif not b.ground:
            a, t, fps, loop = "jump", 0 if b.vy < -150 else 1 if b.vy < 150 else 2, 1, False
        elif abs(b.vx) > 40:
            a, t, fps, loop = "walk", s.time, 12, True
        else:
            a, t, fps, loop = "idle", s.time, 8, True
        if b.ground and not s.was_ground:
            s.land_at = s.time
        s.was_ground = b.ground
        k = max(0.0, 0.14 - (s.time - s.land_at)) / 0.14 * 0.22
        sx, sy = (1 + k, 1 - k) if k else (1, 1)
        if not b.ground:
            sy = 1 + min(0.18, abs(b.vy) / 3000)
            sx = 1 / sy
        elif p.atk_t > 0:
            sx, sy = 1.08, 0.94
        rot = -f * 360 * (1 - p.flip_t / 0.35) if p.flip_t > 0 else 0
        spin = p.kind == "hammer" and p.spin_t > 0
        if spin:
            th = s.time * 26
            c, dep = math.cos(th), math.sin(th)
            f, sx, sy, rot = (1 if c >= 0 else -1), max(0.2, abs(c)), 1.0 + 0.06 * math.sin(s.time * 40), 0
            fx, gy = b.cx - ox + math.sin(s.time * 31) * 2, y + b.h
            s.tornado(surf, fx, gy, th, False)
            if dep < 0:
                s.spin_axe(surf, fx, gy, th)
        if p.slam:
            for i in range(4):
                lx = b.cx - ox - 24 + i * 16
                pygame.draw.line(surf, (215, 190, 255), (lx, y - 30 - i % 2 * 14), (lx, y - 6), 2)
        s.anim(surf, hs, a, t, fps, loop, f, b.cx - ox, y + b.h, sx=sx, sy=sy, rot=rot, alpha=150 if spin else 255)
        if spin:
            s.tornado(surf, fx, gy, th, True)
            if dep >= 0:
                s.spin_axe(surf, fx, gy, th)
        if p.dash_t > 0 or p.flip_t > 0:
            frames, offx, offy = hs[a]
            i = int(max(0.0, t) * fps)
            img = frames[i % len(frames) if loop else min(i, len(frames) - 1)]
            if f < 0:
                img, offx = pygame.transform.flip(img, True, False), -offx - img.get_width()
            gx, gy = b.cx + offx, b.y + b.h + offy
            if rot:
                c0 = (gx + img.get_width() / 2, gy + img.get_height() / 2)
                img = pygame.transform.rotate(img, rot)
                gx, gy = c0[0] - img.get_width() / 2, c0[1] - img.get_height() / 2
            if not s.dash_trail or math.hypot(s.dash_trail[-1][1] - gx, s.dash_trail[-1][2] - gy) > 14:
                s.dash_trail.append([pygame.mask.from_surface(img), gx, gy, 0.28])
        if p.kind == "banner":
            el = 1.6 - s.banner_t
            if 0 < el < 0.6 and s.banner_t > 0:
                rr = int(16 + el * 170)
                ring = pygame.Surface((rr * 2 + 4, rr * 2 + 4), pygame.SRCALPHA)
                pygame.draw.circle(ring, (255, 220, 120, int(220 * (1 - el / 0.6))), (rr + 2, rr + 2), rr, 3)
                surf.blit(ring, (b.cx - ox - rr - 2, y - 6 - rr - 2))
        if p.atk_t > 0 and p.kind == "hammer":
            r = p.attack_rect().move(-ox, -oy)
            a = {"up": (0, math.pi), "down": (math.pi, 2 * math.pi)}.get(p.atk_dir, (-1.4, 1.4) if f > 0 else (1.75, 4.55))
            sm = pygame.Surface(r.size, pygame.SRCALPHA)
            hw, hh = r.w / 2, r.h / 2
            ts = [a[0] + (a[1] - a[0]) * i / 12 for i in range(13)]
            outer = [(hw + math.cos(t) * hw, hh - math.sin(t) * hh) for t in ts]
            inner = [(hw + math.cos(t) * hw * 0.55, hh - math.sin(t) * hh * 0.55) for t in reversed(ts)]
            pygame.draw.polygon(sm, (*sc, 130), outer + inner)
            pygame.draw.lines(sm, (255, 255, 255, 230), False, outer, 3)
            surf.blit(sm, r)

    def bar(s, surf, x, y, w, h, v, col):
        pygame.draw.rect(surf, (30, 20, 25), (x, y, w, h))
        pygame.draw.rect(surf, col, (x, y, w * max(0, v), h))
        pygame.draw.rect(surf, (200, 190, 170), (x - 1, y - 1, w + 2, h + 2), 1)

    def text(s, surf, f, txt, x, y, col=(230, 220, 210), center=False):
        img = f.render(txt, True, col)
        if img.get_width() > W - 20:
            img = pygame.transform.scale(img, (W - 20, int(img.get_height() * (W - 20) / img.get_width())))
        surf.blit(img, (x - img.get_width() // 2 if center else x, y))

    def draw_hud(s, surf):
        p = s.p
        for kind, v, r, x, y, label, col in (("hp", p.hp / p.maxhp, 14, 6, 6, f"Can {max(0, int(p.hp))}/{p.maxhp}", (255, 225, 220)),
                                             ("mp", p.mp / p.maxmp, 10, 148, 30, f"Mana {int(p.mp)}/{p.maxmp}", (215, 232, 255))):
            img = pygame.transform.scale_by(orb(kind, v, s.time, r), 3)
            surf.blit(img, (x, y))
            t = s.f_s.render(label, True, col)
            cx = x + img.get_width() // 2 - t.get_width() // 2
            surf.blit(t, (cx, y + img.get_height() - 20))
        tx = 290
        ammo = "∞" if p.arrow == "normal" else str(p.ammo[p.arrow])
        s.text(surf, s.f_s, HERO, tx, 10, (250, 210, 120))
        n = s.keys.name
        s.text(surf, s.f_s, f"Seviye {p.lvl}   EXP {p.exp % 100}/100   Altın {p.gold}   Zırh %{round(p.defense * 100)}   [{n('hp')}] Can x{p.hp_pot}   [{n('mp')}] Mana x{p.mp_pot}", tx, 34)
        s.bar(surf, tx, 128, 220, 4, p.exp % 100 / 100, (240, 200, 80))
        s.text(surf, s.f_s, f"[{n('weapon')}] {WEAPONS[p.sword][2]} ({p.dmg} hasar)", tx, 58, (210, 200, 240))
        if p.sword in SKILL_CD:
            cd = p.cds[p.sword]
            s.text(surf, s.f_s, f"{SKILL_NAME[p.sword]}: " + ("Hazır" if cd <= 0 else f"{math.ceil(cd)}s"), tx + 24, 80,
                   (140, 240, 160) if cd <= 0 else (200, 190, 200))
        s.text(surf, s.f_s, f"[{n('arrow')}] {ARROWS[p.arrow][0]} ({ammo})", tx, 104 if p.sword in SKILL_CD else 80, ARROWS[p.arrow][1])
        lv = s.f_m.render(f"Bölüm {s.level}", True, (250, 210, 120))
        surf.blit(lv, (W - lv.get_width() - 14, 12))
        for i in range(3):
            r = pygame.Rect(20 + i * 66, H - 76, 56, 56)
            k = p.weapons[i] if i < len(p.weapons) else None
            pygame.draw.rect(surf, (24, 22, 36), r, border_radius=8)
            pygame.draw.rect(surf, (240, 200, 120) if k == p.sword else (110, 100, 120), r, 3 if k == p.sword else 2, border_radius=8)
            if k:
                ic = s.icons[k]
                surf.blit(ic, ic.get_rect(center=r.center))
        bo = s.boss
        if bo and bo.state == "crystal":
            s.text(surf, s.f_m, f"KRİSTAL  {bo.chits}/3 vuruş  —  {max(0, math.ceil(bo.t))} sn", W // 2, H - 62, (120, 220, 255), True)
            s.bar(surf, W // 2 - 260, H - 32, 520, 12, bo.t / 30, (80, 200, 255))
        elif bo and bo.state != "sleep":
            img, (bx, by, bw, bh) = s.chud["bar_rage" if bo.rage > 1 else "bar"]
            x0, y0 = W // 2 - img.get_width() // 2, H - 66
            surf.blit(img, (x0, y0))
            f = max(0.0, bo.hp / bo.maxhp)
            surf.fill((20, 16, 34), (x0 + bx + int(bw * f), y0 + by, bw - int(bw * f), bh))

    def draw_buttons(s, surf):
        for i, (r, lbl, _) in enumerate(s.buttons()):
            on = i == s.sel
            for c, k in zip(((237, 177, 94), (179, 117, 17), (142, 16, 24)) if on else ((106, 42, 58), (58, 18, 30), (42, 10, 22)), (0, 2, 4)):
                surf.fill(c, r.inflate(-2 * k, -2 * k))
            surf.fill((192, 40, 56) if on else (62, 18, 32), (r.x + 4, r.y + 4, r.w - 8, 2))
            if on and s.state == "menu":
                hy = r.centery - 6 + int(2 * math.sin(s.time * 4))
                surf.blit(s.menu_dot, (r.x - 26, hy))
                surf.blit(s.menu_dot, (r.right + 12, hy))
            big = len(lbl) < 22
            img = (s.f_m if big else s.f_s).render(lbl, True, (255, 224, 138) if on else (232, 212, 200))
            if img.get_width() > r.w - 16:
                img = pygame.transform.scale(img, (r.w - 16, int(img.get_height() * (r.w - 16) / img.get_width())))
            surf.blit(img, img.get_rect(center=r.center))

    def draw_hint(s, surf):
        box = pygame.Rect(12, 408, 494, 122)
        surf.fill((106, 42, 58), box)
        surf.fill((18, 4, 10), box.inflate(-4, -4))
        surf.fill((179, 117, 17), (box.x + 2, box.y + 2, box.w - 4, 2))
        k = s.keys.short
        rows = [[(f"{k('left')}/{k('right')}", "Hareket"), (k("jump"), "Zıpla"), (k("attack"), "Saldırı")],
                [(k("skill"), "Blok/Yetenek"), (k("dash"), "Atılma"), (f"{k('hp')}/{k('mp')}", "İksir")],
                [(k("weapon"), "Silah"), (k("arrow"), "Ok"), (k("inv"), "Envanter"), (k("code"), "Kod")]]
        for j, row in enumerate(rows):
            line = pygame.Surface((2000, 28), pygame.SRCALPHA)
            x = 0
            for key, lbl in row:
                t = s.f_m.render(key, True, (255, 224, 138))
                cw = t.get_width() + 4
                line.fill((237, 177, 94), (x, 3, cw, 22))
                line.fill((90, 20, 36), (x, 5, cw, 18))
                line.fill((179, 117, 17), (x, 23, cw, 2))
                line.blit(t, (x + 2, 0))
                x += cw + 8
                t = s.f_m.render(lbl, True, (232, 212, 200))
                line.blit(t, (x, 0))
                x += t.get_width() + 22
            line = line.subsurface((0, 0, x - 22, 28))
            if line.get_width() > box.w - 28:
                line = pygame.transform.scale(line, (box.w - 28, 28))
            surf.blit(line, (box.x + 14, box.y + 9 + j * 36))

    def sonic_cone(s, surf, nx, ny, d, t):
        cone = pygame.Surface((320, 200), pygame.SRCALPHA)
        cx, cy = (290, 100) if d > 0 else (30, 100)
        for k in range(3):
            ph = (t * 5 + k / 3) % 1
            l, a, o = 50 + ph * 190, int(150 * (1 - ph) ** 1.5), -d * ph * 24
            pygame.draw.lines(cone, (235, 245, 255, a), False, [(cx - d * l + o, cy - l * 0.45), (cx + o + d * 6, cy), (cx - d * l + o, cy + l * 0.45)], 2)
        bow = pygame.Rect(0, 0, 34, 96)
        bow.center = (cx + d * 8, cy)
        pygame.draw.arc(cone, (255, 255, 255, 190), bow, -1.0 if d > 0 else 2.14, 1.0 if d > 0 else 4.28, 2)
        surf.blit(cone, (nx - cx, ny - cy))

    def shade_screen(s, surf, a=170):
        o = pygame.Surface((W, H), pygame.SRCALPHA)
        o.fill((0, 0, 0, a))
        surf.blit(o, (0, 0))

    def draw(s):
        surf = s.screen
        if s.state in ("intro", "camp"):
            getattr(s, s.state).draw(surf)
            pygame.display.flip()
            return
        if s.state == "burn":
            s.draw_fall(surf, s.burn_t)
            pygame.display.flip()
            return
        sh = s.shake if s.shake_on else 0
        ox, oy = s.cam.x + random.uniform(-sh, sh), s.cam.y + random.uniform(-sh, sh)
        if s.state in ("keys", "settings") and s.set_from == "menu":
            surf.blit(s.menu_dim, (0, 0))
            s.text(surf, s.f_b, "TUŞ ATAMA" if s.state == "keys" else "AYARLAR", W // 2, 60 if s.state == "keys" else 110, (255, 224, 138), True)
        elif s.state == "menu":
            surf.blit(s.menu_bg, (0, 0))
            s.draw_hint(surf)
        else:
            s.draw_world(surf, ox, oy)
            if s.timestop > 0:
                surf.fill((150, 150, 200), special_flags=pygame.BLEND_RGB_MULT)
            if s.flash_t > 0:
                o = pygame.Surface((W, H), pygame.SRCALPHA)
                o.fill((170, 220, 255, int(200 * s.flash_t / 0.8)))
                surf.blit(o, (0, 0))
            if s.state == "outro":
                s.outro.overlay(surf)
            else:
                s.draw_hud(surf)
            if s.state == "code":
                s.shade_screen(surf, 120)
                box = pygame.Rect(W // 2 - 220, H // 2 - 60, 440, 120)
                pygame.draw.rect(surf, (24, 22, 36), box, border_radius=10)
                pygame.draw.rect(surf, (240, 200, 120), box, 2, border_radius=10)
                s.text(surf, s.f_s, "Kod gir (eşya adı):", box.x + 20, box.y + 14)
                s.text(surf, s.f_m, s.code + ("_" if int(s.time * 2) % 2 else ""), box.x + 20, box.y + 44, (255, 230, 160))
                s.text(surf, s.f_s, "Enter: Onayla    ESC: İptal", box.x + 20, box.y + 88, (150, 150, 170))
            elif s.state == "pause":
                s.shade_screen(surf)
                s.text(surf, s.f_b, "DURAKLATILDI", W // 2, 120, center=True)
            elif s.state == "keys":
                s.shade_screen(surf, 210)
                s.text(surf, s.f_b, "TUŞ ATAMA", W // 2, 60, (240, 200, 120), True)
            elif s.state == "settings":
                s.shade_screen(surf, 190)
                s.text(surf, s.f_b, "AYARLAR", W // 2, 110, (240, 200, 120), True)
            elif s.state == "dead":
                s.shade_screen(surf, int(min(200, (2.5 - s.dead_t) * 200)))
                s.text(surf, s.f_b, "ÖLDÜN", W // 2, H // 2 - 40, (170, 20, 30), True)
            elif s.state == "descend":
                s.shade_screen(surf, int(255 * min(1, max(0, (s.desc_t - 0.7) / 0.8))))
            elif s.state == "inv":
                s.inv.draw(surf)
            elif s.state == "win":
                s.shade_screen(surf, 200)
                s.text(surf, s.f_b, "ZAFER", W // 2, 100, (240, 190, 90), True)
                s.text(surf, s.f_m, f"EXP {s.p.exp}    Altın {s.p.gold}", W // 2, 180, center=True)
        s.draw_buttons(surf)
        if s.state == "keys":
            s.text(surf, s.f_s, "Değiştirmek için seç ve Enter'a bas, sonra yeni tuşa ya da fare tuşuna bas.  ESC: iptal / geri",
                   W // 2, H - 40, (150, 150, 170), True)
        if s.msg_t > 0 and s.state not in ("menu", "settings", "inv", "keys"):
            img = s.f_m.render(s.msg, True, (240, 220, 200))
            img.set_alpha(int(255 * min(1, s.msg_t)))
            surf.blit(img, (W // 2 - img.get_width() // 2, 190 if s.state == "play" else H - 80))
        pygame.display.flip()

    def draw_fall(s, surf, t):
        surf.fill((8, 3, 4))
        k = min(1.0, t / 1.6)
        for y in range(0, H, 6):
            v = (y / H) ** 2 * k
            surf.fill((int(90 * v), int(22 * v), int(8 * v)), (0, y, W, 6))
        rnd = random.Random(4)
        for side in (-1, 1):
            for i in range(14):
                yy = (i * 60 - t * 820) % (H + 120) - 60
                w = 60 + rnd.randint(0, 70)
                x = 0 if side < 0 else W - w
                pygame.draw.rect(surf, (38, 18, 14), (x, yy, w, 62))
                pygame.draw.rect(surf, (66, 32, 22), (x + (w - 6 if side < 0 else 0), yy, 6, 62))
                if i % 3 == 0:
                    cx = x + (w - 18 if side < 0 else 12)
                    pygame.draw.line(surf, (226, 56, 38), (cx, yy + 10), (cx + 4, yy + 30), 2)
        for i in range(36):
            x = rnd.uniform(90, W - 90)
            ln = rnd.uniform(40, 140)
            yy = (rnd.uniform(0, H + 200) - t * rnd.uniform(1100, 1800)) % (H + 200) - 100
            c = rnd.choice(((120, 50, 20), (180, 80, 30), (90, 30, 16)))
            pygame.draw.line(surf, tuple(int(v * k) for v in c), (x, yy), (x, yy + ln), 2)
        for i in range(40):
            x = rnd.uniform(0, W) + math.sin(t * 3 + i) * 10
            yy = (rnd.uniform(0, H) - t * rnd.uniform(300, 700)) % H
            surf.fill(rnd.choice(((255, 214, 107), (240, 138, 42), (226, 56, 38))), (int(x), int(yy), 3, 3))
        wy = -60 + min(1.0, t / 0.9) * (H * 0.26 + 60) + max(0.0, t - 3.6) ** 2 * 520
        s.anim(surf, s.dive, "dusus", t, 12, True, 1, W / 2 + math.sin(t * 2.2) * 24, wy)
        a = max(0.0, min(1.0, (t - 0.9) / 0.5, (3.8 - t) / 0.5))
        if a > 0:
            img = s.f_fall.render("BURN PALACE", True, (255, 150, 60))
            r = img.get_rect(center=(W / 2 + random.uniform(-2, 2) * a, H / 2 + 50 + random.uniform(-2, 2) * a))
            g = pygame.Surface((r.w + 120, r.h + 80))
            g.fill((0, 0, 0))
            for j in range(8):
                v = a * ((j + 1) / 8) ** 1.5
                pygame.draw.ellipse(g, (int(170 * v), int(50 * v), int(12 * v)), g.get_rect().inflate(-j * 40, -j * 10))
            surf.blit(g, (r.x - 60, r.y - 40), special_flags=pygame.BLEND_RGB_ADD)
            img = img.copy()
            img.set_alpha(int(255 * a))
            surf.blit(img, r)
        if t > 3.9:
            s.shade_screen(surf, int(255 * min(1.0, (t - 3.9) / 0.4)))

    def track_for(s):
        if s.state in ("menu", "intro", "win", "camp", "burn") or (s.state in ("settings", "keys") and s.set_from == "menu"):
            return "menu"
        if s.boss and s.boss.state != "sleep":
            return "boss"
        return "level"

    def run(s):
        while True:
            dt = min(s.clock.tick(FPS) / 1000, 1 / 30)
            s.time += dt
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    s.do("quit")
                s.handle(ev)
            s.update(dt)
            s.audio.music(s.track_for())
            s.draw()


def crash_report():
    import traceback
    txt = traceback.format_exc()
    base = os.path.dirname(os.path.abspath(sys.executable if getattr(sys, "frozen", False) else __file__))
    try:
        with open(os.path.join(base, "hata_kaydi.txt"), "w", encoding="utf8") as fh:
            fh.write(txt)
    except OSError:
        pass
    if os.name == "nt":
        import ctypes
        ctypes.windll.user32.MessageBoxW(0, txt[-1800:], f"{TITLE} - Hata", 0x10)


if __name__ == "__main__":
    try:
        Game().run()
    except SystemExit:
        raise
    except BaseException:
        crash_report()
        raise
