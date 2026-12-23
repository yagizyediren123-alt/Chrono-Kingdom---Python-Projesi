import math
import os
import random
import sys

import pygame

from intro import dialog_box, wrap
from ozgun_dusmanlar import mask, render
from tiles import GOLD, METAL, WOOD

W, H = 960, 540
FLOOR = 412
SHOP_X, SHOP_Y = 304, 250
MX, EXIT_X, DROP_X = SHOP_X + 52, 904, 200
KX, BEKCI = 650, "Eski Zaman Bekçisi"
SELAM = "Ben Chronos'tan önceki bekçiyim. Oyunu bilirim: sor, Wade."
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "market_oda")


def shop_frames(kind, n):
    out = []
    for i in range(1, n + 1):
        out.append(pygame.transform.scale_by(pygame.image.load(os.path.join(ASSETS, f"market_{kind}_{i}.png")).convert_alpha(), 2))
    return out


def room_frames(lava):
    names = [f"lav_market_odasi_bos_{i:02d}" for i in range(1, 17)] if lava else [f"market_odasi_bos_{i}" for i in range(1, 9)]
    return [pygame.transform.scale_by(pygame.image.load(os.path.join(ASSETS, n + ".png")).convert(), 2) for n in names]
SELL = (240, 200, 120)

ICON_ROWS = {
    "bottle": ["...cc...", "...cc...", "..gwwg..", ".LLLLLL.", "LLLLLLLL", "LLLLLLLL", "LLLLLLLL", ".LLLLLL."],
    "arrow": [".....HHH", "......HH", ".....S.H", "....S...", "...S....", "FFS.....", "FF......", "F.F....."],
    "helm": ["...MM...", "..MMMM..", ".MMMMMM.", "MMMMMMMM", "MMDDDDMM", "MMMDDMMM", "MMMDDMMM", ".MM..MM."],
    "chest": ["MM....MM", "MMM..MMM", "MMMMMMMM", "MMMMMMMM", ".MMGGMM.", ".MMMMMM.", ".MMMMMM.", "..MMMM.."],
    "gloves": ["..MM.MM.", ".MMMMMM.", ".MMMMMM.", "MMMMMMM.", "MMMMMM..", ".MMMMM..", ".LLLL...", ".LLLL..."],
    "boots": ["MMM.....", "MMM.....", "MMM.....", "MMM.....", "MMMM....", "MMMMMMM.", "MMMMMMMM", "LLLLLLLL"],
}

FIRST = [
    ("Satıcı", "Hey! Buraya pek kimse inmez. Kimsin sen, yabancı?"),
    ("Wade", "Adım Wade. Krallığın Kalbi'ni çalan gücün peşindeyim."),
    ("Satıcı", "Demek o karanlığın peşindesin... Önünde büyük bir güç var. Tek başına zor yenersin."),
    ("Satıcı", "Altının varsa sana yardım ederim. Silah, zırh, iksir... Ne lazımsa bende."),
    ("Wade", "Anlaştık. Bakalım neler var."),
]
GREET = ["Yine sen! Hayattasın demek.", "Karanlık derinleşiyor, Wade. Hazırlıklı ol.",
         "Altının sesini duydum sanki!", "Büyük güç yakın. Zırhını ihmal etme."]
CATS = [("İksirler", ["hp_pot", "mp_pot"]), ("Silahlar", ["red", "hammer", "bow", "lion", "frost", "banner"]),
        ("Oklar", ["fire", "ice", "poison", "elec"]), ("Zırh", ["helm", "chest", "gloves", "boots"])]
ARROW_TXT = {"fire": "Düşmanı 3 sn yakar.", "ice": "Yavaşlatır, 2 isabette dondurur.",
             "poison": "Düşmanı 5 sn zehirler.", "elec": "Yakındaki 2 düşmana sıçrar."}
KIND_TXT = {"sword": "Hızlı yakın dövüş silahı.", "hammer": "Ağır çekiç. Havada sol tık ile yere vurur.",
            "bow": "Uzaktan ok atar.", "banner": "Kraliyet sancağı. Süvarileri çağırır."}


def fit(img, box):
    m = max(img.get_size())
    return pygame.transform.scale_by(img, box // m if m <= box else box / m)


def icon(rows, pal, k=5):
    return pygame.transform.scale_by(render(mask(rows), pal), k)


def item_icons(g):
    m = sys.modules[type(g).__module__]
    ic = {"hp_pot": icon(ICON_ROWS["bottle"], {"c": WOOD[1], "w": (220, 230, 255), "g": (160, 170, 200),
                                               "L": ((255, 120, 120), (210, 40, 60), (130, 20, 40))}),
          "mp_pot": icon(ICON_ROWS["bottle"], {"c": WOOD[1], "w": (220, 230, 255), "g": (160, 170, 200),
                                               "L": ((140, 190, 255), (60, 110, 230), (30, 60, 150))})}
    for k in ("fire", "ice", "poison", "elec"):
        c = m.ARROWS[k][1]
        ic[k] = icon(ICON_ROWS["arrow"], {"H": c, "S": WOOD[1], "F": (240, 240, 240)})
    for k in m.ARMOR:
        ic[k] = icon(ICON_ROWS[k], {"M": METAL, "D": (24, 20, 30), "G": GOLD, "L": WOOD})
    for k in m.WEAPONS:
        ic[k] = g.weapon_art.get(k) or pygame.transform.scale_by(g.icons[k], 44 / max(g.icons[k].get_size()))
    return ic


def item_info(g, k):
    m, p = sys.modules[type(g).__module__], g.p
    if k in ("hp_pot", "mp_pot"):
        return [("Canını" if k == "hp_pot" else "Manayı") + " 50 yeniler.", f"[{1 if k == 'hp_pot' else 2}] tuşu ile iç.",
                f"Sende: x{getattr(p, k)}"]
    if k in m.WEAPONS:
        dmg, _, _, kind = m.WEAPONS[k]
        out = [KIND_TXT[kind], f"Hasar: {dmg}"]
        if k in m.SKILL_NAME:
            out.append(f"Sağ tık: {m.SKILL_NAME[k]} ({m.SKILL_CD[k]} sn)")
        return out
    if k in m.ARMOR:
        return [f"Alınan hasarı %{round(m.ARMOR[k][1] * 100)} azaltır.", f"Toplam zırhın: %{round(p.defense * 100)}"]
    return [ARROW_TXT[k], "10 adet. [R] ile ok seç.", f"Sende: x{p.ammo[k]}"]


class Camp:
    def __init__(s, g):
        s.g, s.m = g, sys.modules[type(g).__module__]
        s.t, s.mode, s.pt = 0.0, "enter", 0.0
        s.wx, s.wy, s.face, s.moving = float(DROP_X), -80.0, 1, False
        s.line, s.n, s.cat, s.sel, s.note, s.note_t = 0, 0.0, 0, 0, "", 0.0
        s.greet = random.choice(GREET)
        s.lava = g.level > s.m.BOSS_LEVEL
        s.room, s.rms = room_frames(s.lava), 0.11 if s.lava else 0.12
        s.shop = {"idle": shop_frames("idle", 8), "talk": shop_frames("talk", 6)}
        s.icons = g.item_icons
        s.kristal = [pygame.image.load(os.path.join(os.path.dirname(ASSETS), "chronos_sahne", f"kristal_suzulme_{i}.png")).convert_alpha()
                     for i in range(1, 13)]
        s.soru, s.adim, s.sayfa = "", "yaz", []
        s.kaynak = ""
        s.wrapped = [wrap(g.f_m, txt) for _, txt in FIRST]

    def items(s):
        return CATS[s.cat][1]

    def key(s):
        its = s.items()
        return its[min(s.sel, len(its) - 1)]

    def say(s, txt):
        s.note, s.note_t = txt, 2.0

    def buy(s):
        s.say(s.g.buy(s.key()))

    def go(s, mode):
        s.mode, s.pt = mode, 0.0

    def near(s):
        if abs(s.wx - MX) < 110:
            return "merchant"
        if abs(s.wx - KX) < 90:
            return "bekci"
        if s.wx > EXIT_X - 90:
            return "exit"
        return None

    def interact(s):
        g = s.g
        w = s.near()
        if w == "merchant":
            s.face = 1
            if g.met:
                s.go("shop")
                g.ses("select")
            else:
                s.line, s.n = 0, 0.0
                s.go("talk")
        elif w == "bekci":
            s.face = 1 if KX > s.wx else -1
            s.soru, s.adim = "", "yaz"
            s.go("sor")
            g.ses("crystal")
        elif w == "exit":
            s.go("leave")
            g.ses("door")

    def advance(s):
        g = s.g
        g.ses("tick")
        if s.n < len(FIRST[s.line][1]):
            s.n = len(FIRST[s.line][1])
        elif s.line + 1 < len(FIRST):
            s.line, s.n = s.line + 1, 0.0
        else:
            g.met = True
            s.greet = "Hoş geldin, Wade. Seç bakalım."
            s.go("shop")

    def goster(s, r):
        rows = wrap(s.g.f_m, r["yanit"])
        s.sayfa = [rows[i:i + 3] for i in range(0, len(rows), 3)]
        s.kaynak = {"model": "Yerel model + bilgi tabanı", "denetim": "Bilgi tabanından alıntı", "esik": "Bilgi tabanında yok",
                    "cevrimdisi": "Ollama kapalı: bilgi tabanından alıntı"}[r["yol"]]
        s.adim, s.n = "yanit", 0.0

    def ileri(s):
        top = sum(len(x) + 1 for x in s.sayfa[0])
        if s.n < top:
            s.n = top
        elif len(s.sayfa) > 1:
            s.sayfa, s.n = s.sayfa[1:], 0.0
        else:
            s.soru, s.adim = "", "yaz"

    def sor_handle(s, ev):
        g = s.g
        if ev.type == pygame.TEXTINPUT and s.adim == "yaz" and s.pt > 0.1 and len(s.soru) < 60:
            s.soru += ev.text
        elif ev.type == pygame.KEYDOWN:
            if ev.key == pygame.K_ESCAPE:
                g.bekci.no += 1
                s.go("free")
                g.ses("tick")
            elif s.adim == "yaz":
                if ev.key == pygame.K_BACKSPACE:
                    s.soru = s.soru[:-1]
                elif ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER) and s.soru.strip():
                    g.bekci.sor(s.soru.strip())
                    s.adim, s.bekle = "bekle", s.t
                    g.ses("select")
            elif s.adim == "yanit" and ev.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_KP_ENTER):
                s.pt = 0.0
                s.ileri()

    def handle(s, ev):
        g = s.g
        if s.mode == "sor":
            s.sor_handle(ev)
            return
        if ev.type == pygame.KEYDOWN:
            k = ev.key
            if s.mode == "talk":
                if k in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_e, pygame.K_KP_ENTER):
                    s.advance()
                elif k == pygame.K_ESCAPE:
                    s.line, s.n = len(FIRST) - 1, 999
                    s.advance()
            elif s.mode == "shop":
                n = len(s.items())
                if k == pygame.K_ESCAPE:
                    s.go("free")
                    g.ses("tick")
                elif k in (pygame.K_a, pygame.K_LEFT, pygame.K_d, pygame.K_RIGHT, pygame.K_TAB):
                    s.cat = (s.cat + (-1 if k in (pygame.K_a, pygame.K_LEFT) else 1)) % len(CATS)
                    s.sel = 0
                    g.ses("tick")
                elif k in (pygame.K_w, pygame.K_UP, pygame.K_s, pygame.K_DOWN):
                    s.sel = (s.sel + (-1 if k in (pygame.K_w, pygame.K_UP) else 1)) % n
                    g.ses("tick")
                elif k in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
                    s.buy()
            elif s.mode == "free" and k in (pygame.K_e, pygame.K_RETURN, pygame.K_SPACE):
                s.interact()
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            if s.mode == "talk":
                s.advance()
            elif s.mode == "shop":
                for i, r in enumerate(s.tab_rects()):
                    if r.collidepoint(ev.pos) and i != s.cat:
                        s.cat, s.sel = i, 0
                        g.ses("tick")
                for i, r in enumerate(s.row_rects()):
                    if r.collidepoint(ev.pos):
                        s.sel = i
                if s.buy_rect().collidepoint(ev.pos):
                    s.buy()
                if s.close_rect().collidepoint(ev.pos):
                    s.go("free")
            elif s.mode == "free":
                s.interact()
        elif ev.type == pygame.MOUSEMOTION and s.mode == "shop":
            for i, r in enumerate(s.row_rects()):
                if r.collidepoint(ev.pos) and s.sel != i:
                    s.sel = i
                    g.ses("tick")

    def update(s, dt):
        g = s.g
        s.t += dt
        s.pt += dt
        s.note_t = max(0.0, s.note_t - dt)
        s.moving = False
        if s.mode == "enter":
            s.wy = min(float(FLOOR), -80 + 0.5 * 1500 * s.pt * s.pt)
            if s.wy >= FLOOR and s.pt < 9:
                s.pt = 9.0
                g.ses("land")
            if s.pt > 9.25:
                s.go("free")
        elif s.mode == "free":
            kp, hk = pygame.key.get_pressed(), g.keys.held
            mv = (hk("right") or kp[pygame.K_RIGHT]) - (hk("left") or kp[pygame.K_LEFT])
            if mv:
                s.face, s.moving = mv, True
                s.wx = max(40.0, min(EXIT_X - 20.0, s.wx + mv * 230 * dt))
        elif s.mode == "talk":
            n0 = int(s.n)
            s.n = min(len(FIRST[s.line][1]), s.n + 42 * dt)
            if int(s.n) // 2 > n0 // 2:
                g.ses("blip")
        elif s.mode == "sor":
            if s.adim == "bekle" and g.bekci.sonuc:
                s.goster(g.bekci.sonuc)
            elif s.adim == "yanit":
                s.n += 42 * dt
        elif s.mode == "leave":
            s.face, s.moving = 1, True
            s.wx += 140 * dt
            if s.pt > 1.0:
                if g.level == 5:
                    g.state, g.burn_t = "burn", 0.0
                else:
                    g.load_level(g.level + 1)

    def sor_ciz(s, surf):
        g = s.g
        renk = (120, 220, 255)
        if s.adim == "yanit":
            dialog_box(g, surf, BEKCI, s.sayfa[0], s.n, sum(len(x) + 1 for x in s.sayfa[0]), s.t, renk, False)
            alt = f"{s.kaynak}    Space: Devam    ESC: Kapat"
        elif s.adim == "bekle":
            dialog_box(g, surf, BEKCI, ["Zamanın içine bakıyorum" + "." * (int(s.t * 3) % 4)], 999, 9999, s.t, renk, False)
            alt = "Oyun beklemez: ESC ile çıkabilirsin."
        else:
            dialog_box(g, surf, BEKCI, wrap(g.f_m, SELAM)[:1] + ["> " + s.soru + ("_" if int(s.t * 2) % 2 else "")], 999, 9999, s.t, renk, False)
            alt = "Sorunu yaz    Enter: Sor    ESC: Kapat    Örnek: Chronos nasıl yenilir?"
        img = g.f_s.render(alt, True, (150, 150, 170))
        surf.blit(img, (W // 2 - img.get_width() // 2, H - 34))

    def draw(s, surf):
        g = s.g
        surf.blit(s.room[int(s.t / s.rms) % len(s.room)], (0, 0))
        sh = pygame.Surface((W, H), pygame.SRCALPHA)
        if s.wy >= FLOOR - 1:
            pygame.draw.ellipse(sh, (0, 0, 0, 90), (s.wx - 24, FLOOR - 6, 48, 12))
        talking = s.mode == "talk" and FIRST[s.line][0] == "Satıcı" and s.n < len(FIRST[s.line][1])
        surf.blit(s.shop["talk"][int(s.t * 7) % 6] if talking else s.shop["idle"][int(s.t * 6) % 8], (SHOP_X, SHOP_Y))
        surf.blit(sh, (0, 0))
        kr = s.kristal[int(s.t * 8) % 12]
        surf.blit(kr, (KX - kr.get_width() // 2, FLOOR - 20 - kr.get_height() + int(4 * math.sin(s.t * 2))))
        if s.wy < FLOOR:
            g.anim(surf, g.dive, "dusus", s.t, 12, True, s.face, s.wx, s.wy)
        else:
            g.anim(surf, g.wade[g.p.sword], "walk" if s.moving else "idle", s.t, 12 if s.moving else 8, True, s.face, s.wx, s.wy)
        if s.mode == "free":
            w = s.near()
            if w:
                txt = {"merchant": "[E] Alışveriş" if g.met else "[E] Konuş", "bekci": "[E] Soru Sor", "exit": f"[E] Bölüm {g.level + 1}'e ilerle"}[w]
                img = g.f_m.render(txt, True, (255, 230, 160))
                x = {"merchant": MX, "bekci": KX}.get(w, EXIT_X - 60) - img.get_width() // 2
                y = 160 + int(3 * math.sin(s.t * 4))
                pygame.draw.rect(surf, (14, 12, 24), (x - 10, y - 6, img.get_width() + 20, img.get_height() + 12))
                pygame.draw.rect(surf, GOLD[1], (x - 10, y - 6, img.get_width() + 20, img.get_height() + 12), 2)
                surf.blit(img, (x, y))
            hint = g.f_s.render(f"{g.keys.name('left')}/{g.keys.name('right')} Yürü    E Etkileşim", True, (150, 150, 170))
            surf.blit(hint, (W - hint.get_width() - 14, 12))
        gold = g.f_m.render(f"Altın: {g.p.gold}", True, (255, 215, 90))
        surf.blit(gold, (14, 12))
        if s.mode == "talk":
            name = FIRST[s.line][0]
            dialog_box(g, surf, name, s.wrapped[s.line], s.n, len(FIRST[s.line][1]), s.t, SELL if name == "Satıcı" else (120, 200, 255), name == "Wade")
        elif s.mode == "sor":
            s.sor_ciz(surf)
        elif s.mode == "shop":
            s.draw_shop(surf)
        fade = 0.0
        if s.mode == "enter":
            fade = max(0.0, 1 - s.pt / 0.4)
        elif s.mode == "leave":
            fade = min(1.0, s.pt / 0.9)
        if fade > 0:
            o = pygame.Surface((W, H))
            o.set_alpha(int(255 * fade))
            surf.blit(o, (0, 0))

    PANEL = pygame.Rect(70, 44, 820, 452)

    def tab_rects(s):
        P = s.PANEL
        return [pygame.Rect(P.x + 24 + i * 194, P.y + 58, 184, 38) for i in range(len(CATS))]

    def row_rects(s):
        P = s.PANEL
        return [pygame.Rect(P.x + 24, P.y + 112 + i * 50, 400, 44) for i in range(len(s.items()))]

    def detail_rect(s):
        P = s.PANEL
        return pygame.Rect(P.x + 440, P.y + 112, P.w - 464, 294)

    def buy_rect(s):
        d = s.detail_rect()
        return pygame.Rect(d.x + 16, d.bottom - 56, d.w - 32, 42)

    def close_rect(s):
        P = s.PANEL
        return pygame.Rect(P.right - 44, P.y + 12, 30, 30)

    def frame(s, surf, r, fill, border, w=2):
        pygame.draw.rect(surf, (24, 16, 20), r.inflate(4, 4))
        pygame.draw.rect(surf, fill, r)
        pygame.draw.rect(surf, border, r, w)

    def draw_shop(s, surf):
        g, m, p = s.g, s.m, s.g.p
        sh = pygame.Surface((W, H), pygame.SRCALPHA)
        sh.fill((0, 0, 0, 150))
        surf.blit(sh, (0, 0))
        P = s.PANEL
        bg = pygame.Surface(P.size, pygame.SRCALPHA)
        bg.fill((16, 13, 26, 245))
        surf.blit(bg, P)
        pygame.draw.rect(surf, (24, 16, 20), P.inflate(6, 6), 3)
        pygame.draw.rect(surf, GOLD[1], P, 3)
        for cx, cy in (P.topleft, P.topright, P.bottomleft, P.bottomright):
            pygame.draw.rect(surf, GOLD[0], (cx - 5, cy - 5, 10, 10))
        surf.blit(g.f_m.render("SATICI", True, SELL), (P.x + 24, P.y + 18))
        surf.blit(g.f_s.render(f'"{s.greet}"', True, (190, 180, 200)), (P.x + 130, P.y + 22))
        gold = g.f_m.render(f"Altın: {p.gold}", True, (255, 215, 90))
        surf.blit(gold, (P.right - gold.get_width() - 60, P.y + 18))
        c = s.close_rect()
        s.frame(surf, c, (40, 20, 28), (200, 80, 80))
        surf.blit(g.f_s.render("X", True, (255, 200, 200)), (c.x + 10, c.y + 8))
        for i, r in enumerate(s.tab_rects()):
            on = i == s.cat
            s.frame(surf, r, (70, 54, 30) if on else (30, 26, 42), GOLD[0] if on else (80, 72, 100))
            img = g.f_m.render(CATS[i][0], True, (255, 230, 160) if on else (170, 165, 190))
            surf.blit(img, (r.centerx - img.get_width() // 2, r.centery - img.get_height() // 2))
        for i, (r, k) in enumerate(zip(s.row_rects(), s.items())):
            on = i == s.sel
            s.frame(surf, r, (58, 48, 80) if on else (28, 24, 40), GOLD[0] if on else (60, 54, 80))
            ic = s.icons[k]
            ic = fit(ic, 36)
            surf.blit(ic, (r.x + 8 + (36 - ic.get_width()) // 2, r.centery - ic.get_height() // 2))
            surf.blit(g.f_m.render(m.NAMES[k], True, (240, 232, 220)), (r.x + 56, r.centery - 9))
            if g.owned(k):
                tag, col = "Sende", (130, 220, 130)
            else:
                tag, col = str(m.PRICES[k]), (255, 215, 90) if p.gold >= m.PRICES[k] else (220, 90, 90)
            img = g.f_m.render(tag, True, col)
            surf.blit(img, (r.right - img.get_width() - 12, r.centery - 9))
        d = s.detail_rect()
        s.frame(surf, d, (24, 20, 36), (80, 72, 100))
        k = s.key()
        big = fit(s.icons[k], 84)
        surf.blit(big, (d.centerx - big.get_width() // 2, d.y + 14))
        nm = g.f_m.render(m.NAMES[k], True, (255, 230, 160))
        surf.blit(nm, (d.centerx - nm.get_width() // 2, d.y + 108))
        y = d.y + 140
        for ln in item_info(g, k):
            for part in wrap(g.f_s, ln, d.w - 30):
                surf.blit(g.f_s.render(part, True, (210, 205, 225)), (d.x + 16, y))
                y += 22
        b = s.buy_rect()
        own, cost = g.owned(k), m.PRICES[k]
        ok = not own and p.gold >= cost
        s.frame(surf, b, (60, 90, 50) if ok else (44, 40, 52), (150, 230, 120) if ok else (90, 84, 100))
        txt = "Sende var" if own else f"Satın Al - {cost} Altın"
        img = g.f_m.render(txt, True, (240, 255, 230) if ok else (150, 145, 160))
        surf.blit(img, (b.centerx - img.get_width() // 2, b.centery - img.get_height() // 2))
        if s.note_t > 0:
            hint = g.f_m.render(s.note, True, (255, 230, 160))
        else:
            hint = g.f_s.render("A/D Kategori    W/S Seç    Enter Satın Al    ESC Kapat", True, (150, 150, 170))
        surf.blit(hint, (P.centerx - hint.get_width() // 2, P.bottom - 30))
