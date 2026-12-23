import heapq

from ayarlar import ACC_AIR, ACC_GROUND, BOSS_LEVEL, DJUMP, GRAV, GROUND, JUMP, LH, MAXFALL, RUN, T
from fizik import Body, Fizik

DT = 1 / 60
HAMLE = [(yon, zipla, cift, birak) for yon in (1, -1, 0) for zipla, cift in ((False, None), (True, None), (True, 0.2), (True, 0.36), (True, 0.5))
         for birak in (9.0, 0.3) if yon or zipla]


class Dunya(Fizik):
    def __init__(s, L, n):
        s.grid, s.lw, s.lava = L["grid"], L["lw"], n > BOSS_LEVEL
        s.gate, s.gate_x, s.exit_x = False, L["gate_x"], L.get("exit_x") or L["lw"] - 1
        s.room, s.pdy, s.door_x = None, 16 if L["deco"].get("room") else 0, L["door_x"]
        s.crumbles = {(x, y): [0, 0.0] for y in range(LH) for x in range(s.lw) if s.grid[y][x] == "c"}

    def islak(s, b):
        return any(0 <= y < LH and 0 <= x < s.lw and s.grid[y][x] == "~" for x, y in s.tiles(b.rect))

    def olu(s, b):
        return s.on_spikes(b.rect.inflate(-6, -4)) or b.y > LH * T or (s.lava and s.islak(b))

    def oyna(s, x, y, hamle):
        yon, zipla, cift, birak = hamle
        b, t, havada = Body(x, y, 24, 56), 0.0, False
        s.move(b, DT)
        if zipla:
            b.vy = -JUMP
        while t < 3:
            t += DT
            mv = yon if t < birak else 0
            b.vx += (mv * RUN * (0.6 if s.islak(b) else 1) - b.vx) * min(1, DT * (ACC_GROUND if b.ground else ACC_AIR))
            if cift and t >= cift:
                b.vy, cift = -DJUMP, None
            b.vy = min(b.vy + GRAV * DT, MAXFALL)
            s.move(b, DT)
            if s.olu(b):
                return None
            havada = havada or not b.ground
            if b.ground and (t > 0.12 if zipla or havada else t > 0.15):
                return b.x, b.y
        return None


def en_uzak(L, n):
    d = Dunya(L, n)
    bas = (3.0 * T, float(GROUND * T - 56))
    kuyruk, gorulen, uzak = [(-bas[0], bas)], {(3, bas[1])}, bas[0]
    while kuyruk:
        _, (x, y) = heapq.heappop(kuyruk)
        uzak = max(uzak, x)
        if x + 12 >= d.door_x * T + T / 2 - 26:
            return True, uzak / T
        for h in HAMLE:
            r = d.oyna(x, y, h)
            if r and (k := (int(r[0] // 16), int(r[1] // 16))) not in gorulen:
                gorulen.add(k)
                heapq.heappush(kuyruk, (-r[0], r))
    return False, uzak / T