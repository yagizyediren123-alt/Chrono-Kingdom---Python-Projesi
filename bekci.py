import json
import os
import re
import threading
import time
import urllib.request

from arama import Arama, sade

ADRES = os.environ.get("OLLAMA_ADRES", "http://127.0.0.1:11434")
MODEL = os.environ.get("CHRONO_MODEL", "qwen2.5:3b")
ESIK = 0.20
BILMIYORUM = "Bunu bilmiyorum."
SISTEM = ("Sen Chrono Kingdom oyunundaki Eski Zaman Bekçisi'sin. Oyuncu Wade'in sorusunu Türkçe, en fazla iki kısa cümleyle yanıtla. "
          "YALNIZCA verilen BİLGİ metnini kullan, hiçbir şey ekleme ve sayıları aynen yaz. "
          f"Yanıt BİLGİ metninde yoksa sadece şunu yaz: {BILMIYORUM}")
SAF = "Chrono Kingdom adlı Python oyunuyla ilgili soruyu Türkçe, en fazla iki kısa cümleyle yanıtla. Bilmiyorsan 'Bunu bilmiyorum.' yaz."


def ollama(sistem, soru, bicim=None, sure=60, uzunluk=120):
    veri = {"model": MODEL, "stream": False, "keep_alive": "10m", "options": {"temperature": 0, "seed": 7, "num_predict": uzunluk},
            "messages": [{"role": "system", "content": sistem}, {"role": "user", "content": soru}]}
    if bicim:
        veri["format"] = bicim
    ist = urllib.request.Request(ADRES + "/api/chat", json.dumps(veri).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(ist, timeout=sure) as c:
        return json.load(c)["message"]["content"].strip()


def temizle(t):
    t = re.sub(r"[*_`#]", "", " ".join(t.split()))
    return t.translate(str.maketrans({"’": "'", "‘": "'", "“": '"', "”": '"', "–": "-"}))


def bilmiyor(t):
    return "bilmiyorum" in sade(t)


def sayilar(t):
    return set(re.findall(r"\d+(?:[.,]\d+)?", t))


def denetle(yanit, soru, baglam):
    return sayilar(yanit) <= sayilar(baglam) | sayilar(soru)


class Bekci:
    def __init__(s):
        s.arama = Arama()
        s.is_, s.no, s.sonuc = None, 0, None

    def cevapla(s, soru, llm=True):
        t0 = time.perf_counter()
        bulunan = s.arama.ara(soru)
        son = lambda yanit, yol: {"yanit": yanit, "yol": yol, "sure": time.perf_counter() - t0,
                                  "kaynak": [b[1] for b in bulunan], "puan": bulunan[0][0] if bulunan else 0.0}
        if not bulunan or bulunan[0][0] < ESIK:
            return son(BILMIYORUM, "esik")
        alinti = s.arama.cumle(soru, bulunan)
        if not llm:
            return son(alinti, "alinti")
        baglam = "\n\n".join(f"[{b[2]}] {b[3]}" for b in bulunan)
        try:
            yanit = temizle(ollama(SISTEM, f"BİLGİ:\n{baglam}\n\nSORU: {soru}"))
        except (OSError, ValueError, KeyError):
            return son(alinti, "cevrimdisi")
        if not yanit or bilmiyor(yanit):
            return son(BILMIYORUM, "model")
        if not denetle(yanit, soru, baglam):
            return son(alinti, "denetim")
        return son(yanit, "model")

    def isit(s):
        def calis():
            try:
                ollama(SISTEM, "Merhaba", sure=180, uzunluk=1)
            except (OSError, ValueError, KeyError):
                pass
        threading.Thread(target=calis, daemon=True).start()

    def sor(s, soru):
        s.no += 1
        s.sonuc, no = None, s.no

        def calis():
            r = s.cevapla(soru)
            if no == s.no:
                s.sonuc = r
        s.is_ = threading.Thread(target=calis, daemon=True)
        s.is_.start()