import os
import sqlite3
import sys
from datetime import datetime

YOL = os.path.join(os.path.dirname(os.path.abspath(sys.executable if getattr(sys, "frozen", False) else __file__)), "oyun_testi.db")
SEMA = """CREATE TABLE IF NOT EXISTS bolum_kaydi (id INTEGER PRIMARY KEY, oyuncu TEXT, tarih TEXT, bolum INTEGER,
olum INTEGER, sure REAL, fps REAL, zorluk REAL, sonuc TEXT)"""


class Kayit:
    def __init__(s, oyuncu=None, yol=YOL):
        s.oyuncu, s.yol = oyuncu, yol

    def ekle(s, bolum, olum, sure, fps, zorluk, sonuc):
        if not s.oyuncu:
            return
        db = sqlite3.connect(s.yol)
        with db:
            db.execute(SEMA)
            db.execute("INSERT INTO bolum_kaydi (oyuncu, tarih, bolum, olum, sure, fps, zorluk, sonuc) VALUES (?,?,?,?,?,?,?,?)",
                       (s.oyuncu, datetime.now().isoformat(" ", "seconds"), bolum, olum, round(sure, 1), round(fps, 1), zorluk, sonuc))
        db.close()

    def oku(s):
        db = sqlite3.connect(s.yol)
        db.execute(SEMA)
        r = db.execute("SELECT oyuncu, bolum, SUM(olum), SUM(sure), AVG(fps), MAX(sonuc='bitti') FROM bolum_kaydi GROUP BY oyuncu, bolum ORDER BY oyuncu, bolum").fetchall()
        db.close()
        return r


def tablo(yol=YOL):
    ad = {}
    satir = ["| Test eden | Bölüm | Ölüm | Süre (sn) | Ort. FPS | Bitirdi |", "|---|---|---|---|---|---|"]
    for oyuncu, bolum, olum, sure, fps, bitti in Kayit(yol=yol).oku():
        k = ad.setdefault(oyuncu, f"Oyuncu {len(ad) + 1}")
        satir.append(f"| {k} | {bolum} | {olum} | {sure:.0f} | {fps:.0f} | {'Evet' if bitti else 'Hayır'} |")
    return "\n".join(satir)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    print(tablo())