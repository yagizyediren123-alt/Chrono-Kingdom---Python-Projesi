import unittest
from concurrent.futures import ProcessPoolExecutor

from ayarlar import BOSS_LEVEL, GROUND, LAST_LEVEL, LH
from bolum import make_level
from tests.gezgin import en_uzak

EK_TOHUM = 20


def dene(is_):
    n, tohum = is_
    return n, tohum, *en_uzak(make_level(n, tohum), n)


class BolumTesti(unittest.TestCase):
    def test_ayni_bolum_hep_ayni(self):
        for n in range(1, LAST_LEVEL + 1):
            self.assertEqual(make_level(n), make_level(n))

    def test_sinirlar(self):
        for n in range(1, LAST_LEVEL + 1):
            for tohum in [None, *range(EK_TOHUM)]:
                L = make_level(n, tohum)
                with self.subTest(bolum=n, tohum=tohum):
                    self.assertEqual(len(L["grid"]), LH)
                    self.assertTrue(all(len(r) == L["lw"] for r in L["grid"]))
                    self.assertTrue(all(r[0] == "#" and r[-1] == "#" for r in L["grid"]))
                    self.assertTrue(all(c == "#" for c in L["grid"][0]))
                    self.assertTrue(0 < L["door_x"] < L["lw"] - 1)
                    self.assertEqual(L["grid"][GROUND][L["door_x"]], "#")
                    for x, y in [*L["chests"], *L["plates"], *((e[1], e[2]) for e in L["enemies"])]:
                        self.assertTrue(0 < x < L["lw"] - 1 and 0 < y < LH)

    def test_kapiya_ulasilir(self):
        for n in range(1, LAST_LEVEL + 1):
            with self.subTest(bolum=n):
                tamam, uzak = en_uzak(make_level(n), n)
                self.assertTrue(tamam, f"en uzak kare {uzak:.0f}")

    def test_kapiya_ulasilir_farkli_tohum(self):
        isler = [(n, t) for n in range(1, LAST_LEVEL + 1) if n != BOSS_LEVEL for t in range(EK_TOHUM)]
        with ProcessPoolExecutor(4) as havuz:
            for n, tohum, tamam, uzak in havuz.map(dene, isler, chunksize=5):
                with self.subTest(bolum=n, tohum=tohum):
                    self.assertTrue(tamam, f"en uzak kare {uzak:.0f}")

    def test_gezgin_kapali_yolu_fark_eder(self):
        L = make_level(1)
        for y in range(LH):
            L["grid"][y][40] = "#"
        self.assertFalse(en_uzak(L, 1)[0])


if __name__ == "__main__":
    unittest.main()