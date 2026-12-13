import os

import pygame

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "moblar")
SPEC = {
    "c": ("kan_canavari", {"walk": "yurume", "idle": "yurume", "run": "kosma", "jump": "ziplama", "death": "olum"}),
    "s": ("bitki", {"idle": "bekleme", "walk": "bekleme", "attack01": ("hazirlanma", "ates"), "death": "olum"}),
    "k": ("ork", {"walk": "yurume", "idle": "savunmasiz", "attack01": "hazirlanma", "attack02": "atilma",
                  "jump": "ziplama", "death": "olum"}),
    "w": ("solucan", {"idle": "bekleme", "walk": "bekleme", "rise": "cikis", "sink": "girme", "death": "olum"}),
    "g": ("tas_golem", {"walk": "yurume", "idle": "yurume", "rise": "yumruk_kaldirma", "slam": "yere_vurma", "death": "olum"}),
    "l": ("lav_golem", {"walk": "yurume", "idle": "yurume", "rise": "yumruk_kaldirma", "slam": "yere_vurma", "death": "olum"}),
    "d": ("iblis_atli", {"walk": "dortnala", "idle": "bekleme", "attack01": "kilic_kaldirma", "attack02": "hucum",
                         "jump": "ziplama", "death": "olum"}),
}


def load(n):
    return pygame.image.load(os.path.join(D, n + ".png")).convert_alpha()


def seq(name):
    out, i = [], 1
    while os.path.exists(os.path.join(D, f"{name}_{i}.png")):
        out.append(load(f"{name}_{i}"))
        i += 1
    return out


def x2(img):
    return pygame.transform.scale_by(img, 2)


def mob_sheets():
    out = {}
    for k, (pre, anims) in SPEC.items():
        raw = {a: sum((seq(f"{pre}_{n}") for n in (v if isinstance(v, tuple) else (v,))), []) for a, v in anims.items()}
        ref = raw["walk"]
        r = ref[0].get_bounding_rect().unionall([f.get_bounding_rect() for f in ref[1:]])
        ax, gy = r.centerx, r.bottom
        raw["hurt"] = raw["walk"][:1]
        out[k] = {a: ([x2(f) for f in fr], -ax * 2, -gy * 2) for a, fr in raw.items()}
    return out


def mob_extras():
    raw = seq("hucum_sovalyesi_dortnala")
    r = raw[0].get_bounding_rect().unionall([f.get_bounding_rect() for f in raw[1:]])
    hw = max(r.centerx - r.left, r.right - r.centerx)
    knight = []
    for f in raw:
        c = pygame.Surface((hw * 2, r.bottom), pygame.SRCALPHA)
        c.blit(f, (hw - r.centerx, 0))
        knight.append(x2(c))
    img = {"tohum": [x2(f) for f in seq("tohum_mermisi")], "sok_tas": [x2(f) for f in seq("tas_golem_sok_dalgasi")],
           "sok_lav": [x2(f) for f in seq("lav_golem_sok_dalgasi")], "isaret": [x2(f) for f in seq("isaret")],
           "fiskirma": [x2(f) for f in seq("toprak_fiskirmasi")]}
    return knight, img
