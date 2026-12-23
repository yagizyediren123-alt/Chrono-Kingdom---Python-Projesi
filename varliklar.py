import random

from ayarlar import BH, BOSS_HP, BW, ENEMY_CFG, ENEMY_HP, ENEMY_HPS, T
from fizik import Body


class Proj:
    def __init__(s, x, y, vx, vy, r=7, dmg=15, grav=0, wave=False, color=(255, 130, 50), friendly=False,
                 kind="ball", pierce=False, ghost=False, life=5.0, elem=None, chill=False):
        s.x, s.y, s.vx, s.vy, s.r, s.dmg, s.grav, s.wave, s.color = x, y, vx, vy, r, dmg, grav, wave, color
        s.friendly, s.kind, s.pierce, s.ghost, s.life, s.elem, s.chill = friendly, kind, pierce, ghost, life, elem, chill
        s.dead, s.hits = False, set()


class Mob:
    def init_status(s):
        s.burn = s.poison = s.dot = s.frozen = s.flash = s.stun = s.slow = 0.0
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
