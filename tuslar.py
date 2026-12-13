import json
import os

import pygame

ACTIONS = [("left", "Sola Git", pygame.K_a), ("right", "Sağa Git", pygame.K_d), ("up", "Yukarı Vuruş", pygame.K_w),
           ("down", "Aşağı / İn", pygame.K_s), ("jump", "Zıpla", pygame.K_SPACE), ("attack", "Saldırı", -1),
           ("skill", "Blok / Yetenek", -3), ("dash", "Atılma", pygame.K_q), ("weapon", "Silah Değiştir", pygame.K_e),
           ("arrow", "Ok Değiştir", pygame.K_r), ("hp", "Can İksiri", pygame.K_1), ("mp", "Mana İksiri", pygame.K_2),
           ("inv", "Envanter", pygame.K_TAB), ("code", "Kod Gir", pygame.K_RETURN)]
LABEL = {a: l for a, l, _ in ACTIONS}
PATH = os.path.join(os.path.expanduser("~"), ".chrono_kingdom_tuslar.json")
SPECIAL = {pygame.K_SPACE: "Boşluk", pygame.K_RETURN: "Enter", pygame.K_TAB: "Tab", pygame.K_LSHIFT: "Sol Shift",
           pygame.K_RSHIFT: "Sağ Shift", pygame.K_LCTRL: "Sol Ctrl", pygame.K_RCTRL: "Sağ Ctrl", pygame.K_LALT: "Alt",
           pygame.K_UP: "Yukarı Ok", pygame.K_DOWN: "Aşağı Ok", pygame.K_LEFT: "Sol Ok", pygame.K_RIGHT: "Sağ Ok",
           pygame.K_BACKSPACE: "Geri Sil", pygame.K_KP_ENTER: "Num Enter", pygame.K_CAPSLOCK: "Caps Lock"}
MOUSE = {-1: "Fare Sol", -2: "Fare Orta", -3: "Fare Sağ"}
SHORT = {"Boşluk": "Space", "Fare Sol": "M1", "Fare Sağ": "M2", "Fare Orta": "M3"}


class Keys:
    def __init__(s):
        s.reset(save=False)
        try:
            with open(PATH, encoding="utf-8") as f:
                s.map.update({a: int(v) for a, v in json.load(f).items() if a in s.map})
        except (OSError, ValueError):
            pass

    def reset(s, save=True):
        s.map = {a: d for a, _, d in ACTIONS}
        if save:
            s.save()

    def save(s):
        try:
            with open(PATH, "w", encoding="utf-8") as f:
                json.dump(s.map, f)
        except OSError:
            pass

    def set(s, a, v):
        for o, ov in s.map.items():
            if ov == v and o != a:
                s.map[o] = s.map[a]
        s.map[a] = v
        s.save()

    def held(s, a):
        v = s.map[a]
        return pygame.mouse.get_pressed(5)[-v - 1] if v < 0 else pygame.key.get_pressed()[v]

    def hit(s, ev, a):
        v = s.map[a]
        if ev.type in (pygame.KEYDOWN, pygame.KEYUP):
            return ev.key == v
        if ev.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
            return -ev.button == v
        return False

    def name(s, a):
        v = s.map[a]
        if v < 0:
            return MOUSE.get(v, f"Fare {-v}")
        return SPECIAL.get(v) or pygame.key.name(v).upper() or "?"

    def short(s, a):
        n = s.name(a)
        return SHORT.get(n, n)
