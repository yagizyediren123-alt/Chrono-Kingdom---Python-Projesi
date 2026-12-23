import glob
import math
import os
import re
from collections import Counter

KLASOR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bilgi_tabani")
KOK = 5
DURAK = set("""ve ile bir bu şu o da de ki mi mı mu mü ne nedir neler kim kimdir hangi hangisi nasıl neden niçin niye kaç kadar
için gibi olan olur olarak var yok daha en çok az ben sen biz siz bana sana beni seni onu ona oyunda oyun söyle anlat acaba
midir mıdır eder ederim ediyor yapar yaparım yapıyor yapmalıyım olmalı zaman lazım gerekir bütün her ama veya ya hakkında ise""".split())


def sade(t):
    return t.replace("I", "ı").replace("İ", "i").lower().translate(str.maketrans("ığüşöçâîû", "igusocaiu"))


DURAK = {sade(k) for k in DURAK}


def kokler(metin):
    metin = re.sub(r"['’](\w+)", "", sade(metin))
    return [k[:KOK] for k in re.findall(r"\w+", metin) if k not in DURAK and (len(k) > 1 or k.isdigit())]


class Arama:
    def __init__(s, klasor=KLASOR):
        s.belgeler = []
        for yol in sorted(glob.glob(os.path.join(klasor, "*.md"))):
            with open(yol, encoding="utf8") as f:
                baslik, _, govde = f.read().partition("\n")
            s.belgeler.append((os.path.basename(yol)[:-3], baslik.lstrip("# ").strip(), govde.strip()))
        sayim = [Counter(kokler(b) * 2 + kokler(g)) for _, b, g in s.belgeler]
        n = len(sayim)
        df = Counter(k for c in sayim for k in c)
        s.idf = {k: math.log((1 + n) / (1 + v)) + 1 for k, v in df.items()}
        s.bilinmeyen = math.log(1 + n) + 1
        s.vek = [s.vektor(c) for c in sayim]

    def vektor(s, sayim):
        v = {k: (1 + math.log(a)) * s.idf.get(k, s.bilinmeyen) for k, a in sayim.items()}
        boy = math.sqrt(sum(x * x for x in v.values())) or 1
        return {k: x / boy for k, x in v.items()}

    def ara(s, soru, k=3):
        q = s.vektor(Counter(kokler(soru)))
        puan = [(sum(x * v.get(t, 0) for t, x in q.items()), i) for i, v in enumerate(s.vek)]
        return [(p, *s.belgeler[i]) for p, i in sorted(puan, key=lambda a: -a[0])[:k] if p > 0]

    def cumle(s, soru, sonuc):
        q = set(kokler(soru))
        aday = [(sum(s.idf.get(t, 0) for t in q & set(kokler(c))) * p / math.sqrt(1 + len(set(kokler(c)))), -j, c)
                for p, _, _, govde in sonuc for j, c in enumerate(re.split(r"(?<=[.;!?])\s+(?=[A-ZÇĞİÖŞÜ])", govde))]
        return max(aday)[2] if aday else ""