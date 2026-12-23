import os
import tempfile
import unittest
from unittest import mock

import bekci
from ayarlar import ARMOR, PRICES, WEAPONS
from kayit import Kayit, tablo
from zorluk import ALT, UST, uygula


class AjanTesti(unittest.TestCase):
    def setUp(self):
        self.b = bekci.Bekci()

    def test_bilgi_tabani_oyunla_ayni(self):
        metin = {b[0]: b[2] for b in self.b.arama.belgeler}
        self.assertGreaterEqual(len(metin), 15)
        for k in ("hammer", "lion", "frost", "banner"):
            govde = next(m for m in metin.values() if WEAPONS[k][2] in m and str(PRICES[k]) in m)
            self.assertIn(WEAPONS[k][2], govde)
        for ad, oran in ARMOR.values():
            self.assertIn(f"yüzde {round(oran * 100)}", metin["11_zirh"])
            self.assertIn(ad, metin["11_zirh"])

    def test_getirme(self):
        self.assertEqual(self.b.arama.ara("Chronos'un kaç canı var?")[0][1], "18_chronos")

    def test_ilgisiz_soru_modele_gitmez(self):
        with mock.patch("bekci.ollama") as m:
            r = self.b.cevapla("Fransa'nın başkenti neresi?")
        m.assert_not_called()
        self.assertEqual(r["yanit"], bekci.BILMIYORUM)

    def test_uydurma_sayi_elenir(self):
        with mock.patch("bekci.ollama", return_value="Chronos'un 9999 canı var."):
            r = self.b.cevapla("Chronos'un kaç canı var?")
        self.assertEqual(r["yol"], "denetim")
        self.assertNotIn("9999", r["yanit"])

    def test_ollama_kapaliyken_calisir(self):
        with mock.patch("bekci.ollama", side_effect=OSError):
            r = self.b.cevapla("Ateş Oku düşmanı kaç saniye yakar?")
        self.assertEqual(r["yol"], "cevrimdisi")
        self.assertIn("3 saniye", r["yanit"])

    def test_zorluk_sinirlari(self):
        self.assertEqual(uygula(ALT, "kolaylastir", {"olum": 5, "can": 0.1})[0], ALT)
        self.assertEqual(uygula(UST, "zorlastir", {"olum": 0, "can": 1})[0], UST)
        self.assertEqual(uygula(1.0, "zorlastir", {"olum": 3, "can": 1}), (0.9, "kolaylastir"))
        self.assertEqual(uygula(1.0, "uçur", {"olum": 1, "can": 1}), (1.0, "ayni"))

    def test_kayit(self):
        with tempfile.TemporaryDirectory() as d:
            yol = os.path.join(d, "t.db")
            k = Kayit("Ali", yol)
            k.ekle(1, 2, 61.0, 60, 1.0, "birakti")
            k.ekle(1, 1, 30.0, 60, 1.0, "bitti")
            Kayit(None, yol).ekle(1, 9, 9, 9, 1, "bitti")
            self.assertIn("| Oyuncu 1 | 1 | 3 | 91 | 60 | Evet |", tablo(yol))


if __name__ == "__main__":
    unittest.main()