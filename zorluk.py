import json
import threading

from bekci import ollama

ALT, UST, ADIM = 0.7, 1.3, 0.1
YON = {"kolaylastir": -ADIM, "ayni": 0.0, "zorlastir": ADIM}
DURUM = {"zorlandi": "kolaylastir", "dengeli": "ayni", "rahat": "zorlastir"}
SEMA = {"type": "object", "properties": {"gerekce": {"type": "string"}, "durum": {"type": "string", "enum": list(DURUM)}},
        "required": ["gerekce", "durum"]}
SISTEM = """Bir platform oyununda oyuncunun son bölümde nasıl oynadığını değerlendir.
zorlandi: 2 veya daha çok kez öldü.
dengeli: 1 kez öldü, ya da hiç ölmedi ama canı yüzde 50'nin altında.
rahat: hiç ölmedi ve canı yüzde 50'nin üstünde.
Örnekler:
Oyuncu 3 kez öldü. Kalan canı yüzde 40. -> {"gerekce": "3 kez öldü", "durum": "zorlandi"}
Oyuncu 1 kez öldü. Kalan canı yüzde 80. -> {"gerekce": "1 kez öldü", "durum": "dengeli"}
Oyuncu hiç ölmedi. Kalan canı yüzde 90. -> {"gerekce": "hiç ölmedi, canı yüksek", "durum": "rahat"}
Oyuncu hiç ölmedi. Kalan canı yüzde 10. -> {"gerekce": "hiç ölmedi, canı düşük", "durum": "dengeli"}"""


def anlat(veri):
    olum = f"{veri['olum']} kez öldü" if veri["olum"] else "hiç ölmedi"
    return f"Oyuncu {olum}. Kalan canı yüzde {veri['can'] * 100:.0f}. Bölümü {veri['sure_sn']} saniyede bitirdi."


def sor(veri):
    return DURUM[json.loads(ollama(SISTEM, anlat(veri), SEMA, 20))["durum"]]


def kural(veri):
    if veri["olum"] >= 2:
        return "kolaylastir"
    return "zorlastir" if veri["olum"] == 0 and veri["can"] > 0.5 else "ayni"


def uygula(carpan, oneri, veri):
    if oneri not in YON or (oneri == "zorlastir" and veri["olum"] > 0) or (oneri == "kolaylastir" and veri["olum"] == 0):
        oneri = kural(veri)
    return round(max(ALT, min(UST, carpan + YON[oneri])), 2), oneri


class ZorlukAjani:
    def __init__(s):
        s.acik, s.carpan, s.veri, s.oneri = True, 1.0, None, None

    def sifirla(s):
        s.carpan, s.veri, s.oneri = 1.0, None, None

    def danis(s, veri):
        s.veri, s.oneri = veri, None

        def calis():
            try:
                r = sor(veri)
            except (OSError, ValueError, KeyError, TypeError):
                r = None
            if s.veri is veri:
                s.oneri = r
        if s.acik:
            threading.Thread(target=calis, daemon=True).start()

    def karar(s):
        if not s.acik or not s.veri:
            return None
        eski = s.carpan
        s.carpan, oneri = uygula(s.carpan, s.oneri, s.veri)
        s.veri = None
        return oneri if s.carpan != eski else None

    @property
    def deger(s):
        return s.carpan if s.acik else 1.0