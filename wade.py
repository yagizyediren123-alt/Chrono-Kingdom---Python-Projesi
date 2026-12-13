import os
import pygame

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "wade")
SC, AX, GY = 2, 25, 47
SET = {"basic": "kilic", "red": "kilic", "hammer": "balta", "bow": "yay", "lion": "aslanin_yayi",
       "frost": "buzun_yayi", "banner": "sancak"}
ARROW = {"lion": "ok_aslan", "frost": "ok_buz"}


def load(name, n):
    out = []
    for i in range(1, n + 1):
        out.append(pygame.image.load(os.path.join(DIR, f"{name}_{i}.png")).convert_alpha())
    return out


def count(name):
    n = 0
    while os.path.exists(os.path.join(DIR, f"{name}_{n + 1}.png")):
        n += 1
    return n


def load_dive(name):
    d = os.path.join(os.path.dirname(DIR), "dalis")
    out, i = [], 1
    while os.path.exists(os.path.join(d, f"{name}_{i}.png")):
        out.append(pygame.image.load(os.path.join(d, f"{name}_{i}.png")).convert_alpha())
        i += 1
    return out


def hole_art():
    img = pygame.image.load(os.path.join(os.path.dirname(DIR), "dalis", "cikis.png")).convert_alpha()
    return pygame.transform.scale_by(img.subsurface((438, 216, 41, 54)), SC), pygame.transform.scale_by(img.subsurface((448, 178, 20, 19)), SC)


def pack(frames):
    return [pygame.transform.scale_by(f, SC) for f in frames], -AX * SC, -GY * SC


def shifted(f, dy):
    c = pygame.Surface(f.get_size(), pygame.SRCALPHA)
    c.blit(f, (0, dy))
    return c


def squashed(f, k, dark):
    w, h = f.get_size()
    c = pygame.Surface((w, h), pygame.SRCALPHA)
    sq = pygame.transform.scale(f, (int(w * (1 + (1 - k) * 0.3)), max(2, int(h * k))))
    sq.fill((dark, dark, dark), special_flags=pygame.BLEND_RGB_MULT)
    c.blit(sq, ((w - sq.get_width()) // 2, h - sq.get_height()))
    return c


def flash(f, col):
    c = f.copy()
    c.fill(col, special_flags=pygame.BLEND_RGB_ADD)
    return c


def wade_sheets(weapons):
    base = {k: load(k, count(k)) for k in ("jump", "dash", "block")}
    sets = {}
    for w in weapons:
        name = SET.get(w, "kilic")
        idle, atk = load(f"{name}_idle", count(f"{name}_idle")), load(f"{name}_attack", count(f"{name}_attack"))
        sword = name == "kilic"
        i0 = idle[0]
        bare = i0.copy()
        bare.fill((0, 0, 0, 0), (32, 33, 24, 15))
        sets[w] = {
            "idle": pack(idle),
            "walk": pack([shifted(f, -(i % 2)) for i, f in enumerate(idle)]),
            "attack": pack(atk),
            "jump": pack(base["jump"][1:4] if sword else [shifted(i0, 0), shifted(i0, -1)]),
            "dash": pack(base["dash"][1:3] if sword else [i0]),
            "block": pack(base["block"]),
            "spin": pack([bare]),
            "hurt": pack([flash(i0, (200, 200, 200)), flash(i0, (120, 0, 0))]),
            "death": pack([squashed(i0, k, d) for k, d in ((1, 255), (0.75, 200), (0.5, 150), (0.3, 110), (0.18, 90))]),
        }
    for w in sets:
        sets[w]["shoot"] = sets[w if "yay" in SET.get(w, "") else "bow"]["attack"]
    dive = {k: ([pygame.transform.scale_by(f, SC) for f in load_dive(f"dalis_{k}")], -26 * SC, -62 * SC)
            for k in ("hazirlik", "sicrama", "dusus", "inis", "kalkma")}
    dive["toz"] = ([pygame.transform.scale_by(f, SC) for f in load_dive("inis_efekti")], -48 * SC, -24 * SC)
    sets["dive"] = dive
    arrows = {}
    for k in weapons:
        img = pygame.image.load(os.path.join(DIR, ARROW.get(k, "ok_normal") + ".png")).convert_alpha()
        arrows[k] = pygame.transform.scale_by(img, SC)
    return sets, arrows
