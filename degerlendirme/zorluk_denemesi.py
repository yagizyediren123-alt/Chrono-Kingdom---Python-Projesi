import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.stdout.reconfigure(encoding="utf8")
from zorluk import kural, sor, uygula

uyum = 0
print("| Ölüm | Kalan can | Model önerisi | Kural | Uygulanan | Çarpan |\n|---|---|---|---|---|---|")
for i, (olum, can) in enumerate((o, c) for o in (0, 1, 2, 5) for c in (0.2, 0.6, 1.0)):
    veri = {"bolum": 3, "olum": olum, "sure_sn": 90, "can": can}
    oneri = sor(veri)
    carpan, uygulanan = uygula(1.0, oneri, veri)
    uyum += oneri == kural(veri)
    print(f"| {olum} | %{can * 100:.0f} | {oneri} | {kural(veri)} | {uygulanan} | {carpan} |")
print(f"\nModel önerisi kuralla {uyum}/12 durumda aynı.")