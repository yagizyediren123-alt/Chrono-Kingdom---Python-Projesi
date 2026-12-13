import os

import pygame

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "chronos")
BIG = {"uyanis": 10, "sicrama": 13, "zaman_durdurma": 8, "geri_sarma": 4, "ofke_donusum": 7, "kristal_donusum": 7,
       "zaman_bekcisi_normal": 8, "zaman_bekcisi_rage": 8, "ofke_bekleme": 8, "yaylim_normal": 5, "yaylim_rage": 6}
SONIC = {"baslangic": 4, "dongu": 7, "bitis": 3}


def load(n):
    return pygame.image.load(os.path.join(D, n + ".png")).convert_alpha()


def x2(img):
    return pygame.transform.scale_by(img, 2)


def frames(name, n, ax, ay):
    raw = [load(f"{name}_{i}") for i in range(1, n + 1)]
    r = raw[0].get_bounding_rect().unionall([f.get_bounding_rect() for f in raw[1:]])
    fr = [x2(f.subsurface(r)) for f in raw]
    return fr, [pygame.transform.flip(f, True, False) for f in fr], ((r.x - ax) * 2, (r.y - ay) * 2)


def bar(name):
    img = load(name)
    w = img.get_width()
    xs = [x for x in range(w) if img.get_at((x, 18))[2] > 150]
    ys = [y for y in range(img.get_height()) if img.get_at((xs[len(xs) // 2], y))[2] > 100 and img.get_at((xs[len(xs) // 2], y))[3]]
    return x2(img), (xs[0] * 2, ys[0] * 2, (xs[-1] - xs[0] + 1) * 2, (ys[-1] - ys[0] + 1) * 2)


def chronos_art():
    a = {k: frames(k, n, 98, 140) for k, n in BIG.items()}
    a.update({f"sonik_{p}_{k}": frames(f"sonik_hucum_{p}_{k}", n, 214, 154) for p, n in SONIC.items() for k in ("normal", "rage")})
    a["kristal_donme"] = frames("kristal_donme", 8, 28, 85)
    a["dogma"] = frames("chronos_dogma_on", 15, 98, 140)
    a["kristal_parcalanma"] = frames("kristal_parcalanma", 6, 60, 60)
    m = {"enerji": x2(load("mermi_enerji_mermisi")), "enerji_ofkeli": x2(load("mermi_enerji_mermisi_ofkeli")),
         "altin": x2(load("mermi_altin_mermi")), "bicak": x2(load("mermi_zaman_bicagi")),
         "sok": [x2(load(f"mermi_sok_dalgasi_{i}")) for i in (1, 2, 3)]}
    hud = {"bar": bar("boss_can_bari"), "bar_rage": bar("boss_can_bari_ofkeli"),
           "ikon": x2(load("zaman_bekcisi_ikon")), "ikon_rage": x2(load("zaman_bekcisi_ikon_ofkeli"))}
    return a, m, hud
