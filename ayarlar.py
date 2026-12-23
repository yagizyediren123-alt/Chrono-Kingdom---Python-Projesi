import lavmob

W, H, T, FPS = 960, 540, 32, 60
GRAV, MAXFALL = 1900, 950
RUN, JUMP, DJUMP, ACC_GROUND, ACC_AIR = 270, 680, 600, 20, 12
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
SLOW_T, SLOW_K = 2.0, 0.6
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
