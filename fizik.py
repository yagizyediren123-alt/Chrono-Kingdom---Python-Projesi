import pygame

from ayarlar import GROUND, LH, T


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


class Fizik:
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
