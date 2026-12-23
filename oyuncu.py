import pygame

from ayarlar import ARMOR, ARROWS, SKILL_CD, WEAPONS
from fizik import Body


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
