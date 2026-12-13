import sys

import pygame

from intro import wrap
from kamp import fit, item_info
from tiles import GOLD

P = pygame.Rect(130, 46, 700, 448)
SLOT = 72
ARMOR_ORDER = ("helm", "chest", "gloves", "boots")
ARMOR_LABEL = ("Miğfer", "Göğüs", "Eldiven", "Çizme")


class Inventory:
    def __init__(s, g):
        s.g, s.m = g, sys.modules[type(g).__module__]
        s.col, s.row = 0, 0

    def rect(s, col, row):
        if col < 0:
            return pygame.Rect(P.x + 24, P.y + 84 + row * 80, 64, 64)
        y = P.y + 84 + row * (SLOT + 8) + (18 if row == 3 else 0)
        return pygame.Rect(P.x + 120 + col * (SLOT + 8), y, SLOT, SLOT)

    def cells(s):
        return [(c, r) for r in range(4) for c in (-1, 0, 1, 2)]

    def item(s, col, row):
        p = s.g.p
        if col < 0:
            k = ARMOR_ORDER[row]
            return k if k in p.armor else None
        if row == 3:
            return p.weapons[col] if col < len(p.weapons) else None
        sl = p.slots()
        i = row * 3 + col
        return sl[i] if i < len(sl) else None

    def action(s, col, row, k):
        p, m = s.g.p, s.m
        if k is None:
            return None
        if col < 0:
            return "Çıkar"
        if row == 3:
            return "Çantaya koy" if k == p.sword else "Eline al"
        if k in m.WEAPONS:
            return "Kuşan"
        if k in m.ARMOR:
            return "Giy"
        if k in ("hp_pot", "mp_pot"):
            return "İç"
        return "Seçili" if p.arrow == k else "Seç"

    def use(s):
        g, p, m = s.g, s.g.p, s.m
        col, row = s.col, s.row
        k = s.item(col, row)
        act = s.action(col, row, k)
        if act is None:
            return
        full = len(p.slots()) >= 9
        if act == "Çıkar":
            if full:
                return s.fail("Envanter dolu.")
            p.armor.discard(k)
            p.bag.append(k)
        elif act == "Çantaya koy":
            if full or len(p.weapons) <= 1:
                return s.fail("Elinde en az bir silah kalmalı." if not full else "Envanter dolu.")
            p.weapons.remove(k)
            p.bag.append(k)
            p.sword = p.weapons[0]
        elif act == "Eline al":
            p.sword = k
        elif act == "Kuşan":
            i = p.bag.index(k)
            if len(p.weapons) < 3:
                p.bag.pop(i)
                p.weapons.append(k)
            else:
                j = p.weapons.index(p.sword)
                p.bag[i], p.weapons[j] = p.weapons[j], k
            p.sword = k
        elif act == "Giy":
            p.bag.remove(k)
            p.armor.add(k)
        elif act == "İç":
            hp = k == "hp_pot"
            if (p.hp >= p.maxhp) if hp else (p.mp >= p.maxmp):
                return s.fail("Zaten dolu.")
            setattr(p, k, getattr(p, k) - 1)
            if hp:
                p.hp = min(p.maxhp, p.hp + 50)
            else:
                p.mp = min(p.maxmp, p.mp + 50)
            g.ses("potion")
            return
        elif act == "Seç":
            p.arrow = k
        else:
            return
        p.block_t = -1.0
        g.ses("select")

    def fail(s, txt):
        s.g.say(txt, 1.2)
        s.g.ses("error")

    def handle(s, ev):
        g = s.g
        if ev.type == pygame.KEYDOWN:
            k = ev.key
            if k in (pygame.K_TAB, pygame.K_ESCAPE) or g.keys.hit(ev, "inv"):
                g.state = "play"
                g.ses("tick")
            elif k in (pygame.K_a, pygame.K_LEFT):
                s.col = max(-1, s.col - 1)
            elif k in (pygame.K_d, pygame.K_RIGHT):
                s.col = min(2, s.col + 1)
            elif k in (pygame.K_w, pygame.K_UP):
                s.row = max(0, s.row - 1)
            elif k in (pygame.K_s, pygame.K_DOWN):
                s.row = min(3, s.row + 1)
            elif k in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_e, pygame.K_KP_ENTER):
                s.use()
        elif ev.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
            for c, r in s.cells():
                if s.rect(c, r).collidepoint(ev.pos):
                    s.col, s.row = c, r
                    if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                        s.use()

    def draw_slot(s, surf, r, k, on, mark=None, ghost=None):
        g, p = s.g, s.g.p
        pygame.draw.rect(surf, (24, 16, 20), r.inflate(4, 4))
        pygame.draw.rect(surf, (52, 44, 72) if on else (28, 24, 40), r)
        border = GOLD[0] if on else mark or (70, 62, 92)
        pygame.draw.rect(surf, border, r, 2)
        if k is None and ghost:
            img = fit(g.item_icons[ghost], r.w - 22).copy()
            img.fill((60, 56, 76), special_flags=pygame.BLEND_RGB_MULT)
            img.set_alpha(140)
            surf.blit(img, img.get_rect(center=r.center))
        if k is None:
            return
        ic = g.item_icons[k]
        img = fit(ic, r.w - 18)
        surf.blit(img, img.get_rect(center=r.center))
        n = getattr(p, k) if k in ("hp_pot", "mp_pot") else p.ammo.get(k)
        if n:
            t = g.f_s.render(str(n), True, (255, 255, 255))
            surf.blit(t, (r.right - t.get_width() - 5, r.bottom - t.get_height() - 4))

    def draw(s, surf):
        g, p, m = s.g, s.g.p, s.m
        sh = pygame.Surface((surf.get_width(), surf.get_height()), pygame.SRCALPHA)
        sh.fill((0, 0, 0, 150))
        surf.blit(sh, (0, 0))
        bg = pygame.Surface(P.size, pygame.SRCALPHA)
        bg.fill((16, 13, 26, 245))
        surf.blit(bg, P)
        pygame.draw.rect(surf, (24, 16, 20), P.inflate(6, 6), 3)
        pygame.draw.rect(surf, GOLD[1], P, 3)
        for cx, cy in (P.topleft, P.topright, P.bottomleft, P.bottomright):
            pygame.draw.rect(surf, GOLD[0], (cx - 5, cy - 5, 10, 10))
        surf.blit(g.f_m.render("ENVANTER", True, (240, 200, 120)), (P.x + 24, P.y + 18))
        used = len(p.slots())
        cap = g.f_m.render(f"{used}/9", True, (220, 90, 90) if used >= 9 else (200, 195, 215))
        surf.blit(cap, (P.x + 360 - cap.get_width(), P.y + 18))
        info = g.f_s.render(f"Zırh %{round(p.defense * 100)}    Altın {p.gold}", True, (255, 215, 90))
        surf.blit(info, (P.right - info.get_width() - 24, P.y + 24))
        surf.blit(g.f_s.render("Ekipman", True, (160, 155, 180)), (P.x + 24, P.y + 62))
        surf.blit(g.f_s.render("Çanta", True, (160, 155, 180)), (P.x + 120, P.y + 62))
        surf.blit(g.f_s.render("Eldeki silahlar", True, (160, 155, 180)), (P.x + 120, s.rect(0, 3).y - 22))
        for c, r in s.cells():
            k = s.item(c, r)
            on = (c, r) == (s.col, s.row)
            mark = (130, 220, 130) if r == 3 and c >= 0 and k == p.sword else None
            s.draw_slot(surf, s.rect(c, r), k, on, mark, ARMOR_ORDER[r] if c < 0 else None)
        d = pygame.Rect(P.x + 380, P.y + 84, P.w - 404, 330)
        pygame.draw.rect(surf, (24, 16, 20), d.inflate(4, 4))
        pygame.draw.rect(surf, (24, 20, 36), d)
        pygame.draw.rect(surf, (80, 72, 100), d, 2)
        k = s.item(s.col, s.row)
        if k is None:
            txt = f"Boş {ARMOR_LABEL[s.row].lower()} yuvası" if s.col < 0 else "Boş yuva"
            img = g.f_s.render(txt, True, (130, 125, 150))
            surf.blit(img, img.get_rect(center=d.center))
        else:
            big = fit(g.item_icons[k], 84)
            surf.blit(big, (d.centerx - big.get_width() // 2, d.y + 14))
            nm = g.f_m.render(m.NAMES[k], True, (255, 230, 160))
            surf.blit(nm, (d.centerx - nm.get_width() // 2, d.y + 108))
            y = d.y + 140
            for ln in item_info(g, k):
                for part in wrap(g.f_s, ln, d.w - 30):
                    surf.blit(g.f_s.render(part, True, (210, 205, 225)), (d.x + 16, y))
                    y += 22
            act = s.action(s.col, s.row, k)
            b = pygame.Rect(d.x + 16, d.bottom - 54, d.w - 32, 40)
            pygame.draw.rect(surf, (24, 16, 20), b.inflate(4, 4))
            pygame.draw.rect(surf, (60, 90, 50), b)
            pygame.draw.rect(surf, (150, 230, 120), b, 2)
            t = g.f_m.render(f"[Enter] {act}", True, (240, 255, 230))
            surf.blit(t, t.get_rect(center=b.center))
        if g.msg_t > 0:
            hint = g.f_m.render(g.msg, True, (255, 200, 140))
        else:
            hint = g.f_s.render("WASD / Fare Seç    Enter / Tık Kullan    Tab Kapat", True, (150, 150, 170))
        surf.blit(hint, (P.centerx - hint.get_width() // 2, P.bottom - 26))
