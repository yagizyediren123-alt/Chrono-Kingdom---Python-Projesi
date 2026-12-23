import json
import os
import re
import statistics
import sys
import time

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(D))
from arama import sade
from bekci import MODEL, SAF, Bekci, bilmiyor, ollama, temizle


def var(kelime, yanit):
    k = sade(kelime)
    return bool(re.search(rf"(?<!\d){k}(?!\d)" if k[0].isdigit() else rf"\b{k}", sade(yanit)))


def dogru(s, yanit):
    if not s["bilgi"]:
        return bilmiyor(yanit)
    return not bilmiyor(yanit) and all(any(var(k, yanit) for k in grup) for grup in s["beklenen"])


def saf(soru):
    t = time.perf_counter()
    return {"yanit": temizle(ollama(SAF, soru)), "yol": "saf", "sure": time.perf_counter() - t, "kaynak": []}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    with open(os.path.join(D, "sorular.json"), encoding="utf8") as f:
        sorular = json.load(f)
    b = Bekci()
    ollama(SAF, "Merhaba")
    yontem = {"Zaman Bekçisi (RAG + model)": b.cevapla, "Yalnız arama (modelsiz)": lambda q: b.cevapla(q, False), "Yalnız model (RAG yok)": saf}
    sonuc = {ad: [{**f(s["soru"]), "soru": s["soru"], "bilgi": s["bilgi"]} for s in sorular] for ad, f in yontem.items()}
    md = [f"# Zaman Bekçisi değerlendirmesi\n\nModel: {MODEL}, sıcaklık 0. {len(sorular)} soru: {sum(s['bilgi'] for s in sorular)} bilgi tabanı içi, "
          f"{sum(not s['bilgi'] for s in sorular)} dışı.\n", "| Yöntem | Doğru (taban içi) | \"Bilmiyorum\" (taban dışı) | Ort. süre | En uzun |", "|---|---|---|---|---|"]
    for ad, r in sonuc.items():
        for s, x in zip(sorular, r):
            x["dogru"] = dogru(s, x["yanit"])
        ic, dis = [x["dogru"] for x in r if x["bilgi"]], [x["dogru"] for x in r if not x["bilgi"]]
        sure = [x["sure"] for x in r]
        md.append(f"| {ad} | {sum(ic)}/{len(ic)} (%{100 * sum(ic) / len(ic):.0f}) | {sum(dis)}/{len(dis)} (%{100 * sum(dis) / len(dis):.0f}) "
                  f"| {statistics.mean(sure):.2f} sn | {max(sure):.2f} sn |")
    for ad, r in sonuc.items():
        md += [f"\n## {ad}\n", "| Soru | Yanıt | Yol | Süre | Doğru |", "|---|---|---|---|---|"]
        md += [f"| {x['soru']} | {x['yanit'].replace('|', '/')} | {x['yol']} | {x['sure']:.2f} | {'✓' if x['dogru'] else '✗'} |" for x in r]
    with open(os.path.join(D, "sonuclar.md"), "w", encoding="utf8", newline="\n") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md))