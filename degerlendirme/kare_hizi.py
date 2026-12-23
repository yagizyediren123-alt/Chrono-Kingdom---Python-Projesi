import os
import platform
import statistics
import sys
import time

if "--pencere" not in sys.argv:
    os.environ["SDL_VIDEODRIVER"] = os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.stdout.reconfigure(encoding="utf8")
import pygame

import macera

KARE = 360
g = macera.Game()
print(f"\nİşlemci: {platform.processor()}  Python {platform.python_version()}  pygame-ce {pygame.version.ver}")
print("\n| Bölüm | Ort. kare (ms) | %95 kare (ms) | En uzun (ms) | Ort. FPS (sınırsız) |\n|---|---|---|---|---|")
for n in range(1, macera.LAST_LEVEL + 1):
    g.p = macera.Player()
    g.load_level(n)
    sure = []
    for i in range(KARE + 30):
        pygame.event.pump()
        g.state, g.p.hp, g.p.inv = "play", 100, 1.0
        g.p.b.vx = 270
        t = time.perf_counter()
        g.time += 1 / 60
        g.update(1 / 60)
        g.draw()
        pygame.display.flip()
        if i >= 30:
            sure.append((time.perf_counter() - t) * 1000)
    sure.sort()
    print(f"| {n} | {statistics.mean(sure):.2f} | {sure[int(KARE * 0.95)]:.2f} | {sure[-1]:.2f} | {1000 / statistics.mean(sure):.0f} |")