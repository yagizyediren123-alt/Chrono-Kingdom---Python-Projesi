import unittest

import macera
from ayarlar import ARMOR, SLOW_K, T, WEAPONS
from fizik import Body
from varliklar import Enemy, Proj

DT = 1 / 60


class SavasTesti(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g = macera.Game()

    def setUp(self):
        g = self.g
        g.new_game()
        g.state, g.enemies, g.boss = "play", [], None
        g.zorluk.carpan = 1.0
        self.e = Enemy("g", 10, 12)
        g.enemies = [self.e]

    def yuru(self, buz):
        g, e = self.g, Enemy("c", 10, 12)
        e.dir = 1
        g.p.b.x = 60 * T
        if buz:
            g.apply(e, Proj(0, 0, 1, 0, elem="ice"))
        x = e.b.x
        for _ in range(30):
            g.update_enemy(e, DT)
        return e.b.x - x

    def test_duvar_carpismasi(self):
        g = self.g
        g.grid[12][8] = "#"
        b = Body(7 * T - 4, 13 * T - 56, 24, 56)
        b.vx = 600
        self.assertTrue(g.move(b, DT * 2))
        self.assertLessEqual(b.x + b.w, 8 * T)

    def test_zemine_oturma(self):
        g, b = self.g, Body(3 * T, 9 * T, 24, 56)
        for _ in range(120):
            b.vy = min(b.vy + macera.GRAV * DT, macera.MAXFALL)
            g.move(b, DT)
        self.assertTrue(b.ground)
        self.assertEqual(b.y + b.h, 13 * T)

    def test_buz_yavaslatir(self):
        self.assertAlmostEqual(self.yuru(True) / self.yuru(False), SLOW_K, delta=0.03)

    def test_iki_buz_dondurur(self):
        g, e = self.g, self.e
        buz = Proj(0, 0, 1, 0, elem="ice")
        g.apply(e, buz)
        self.assertEqual(e.frozen, 0)
        g.apply(e, buz)
        self.assertEqual((e.frozen, e.stun), (1.0, 1.0))

    def sure_hasari(self, elem):
        g, e = self.g, self.e
        g.apply(e, Proj(0, 0, 1, 0, elem=elem))
        for _ in range(60 * 8):
            g.status(e, DT)
        return e.maxhp - e.hp

    def test_yanma_ve_zehir(self):
        self.assertIn(self.sure_hasari("fire"), (12, 14))
        self.setUp()
        self.assertIn(self.sure_hasari("poison"), (10, 11))

    def test_zirh_hasari_azaltir(self):
        g = self.g
        g.p.armor = set(ARMOR)
        g.hurt_player(20, 0)
        self.assertEqual(g.p.hp, 100 - 13)

    def test_dokunulmazlik(self):
        g = self.g
        g.hurt_player(20, 0)
        g.hurt_player(20, 0)
        self.assertEqual(g.p.hp, 80)

    def test_savusturma(self):
        g, p = self.g, self.g.p
        p.mp, p.block_t, p.facing = 50, 0.1, 1
        g.hurt_player(20, p.b.cx + 30, src=self.e)
        self.assertEqual((p.hp, p.mp), (100, 70))
        self.assertGreater(self.e.stun, 1)

    def test_seviye_ve_silah(self):
        p = self.g.p
        self.g.gain(250, 0)
        self.assertEqual((p.lvl, p.maxhp, p.dmg), (3, 120, WEAPONS["basic"][0] + 2))

    def test_satin_alma(self):
        g = self.g
        g.p.gold = 100
        g.buy("red")
        self.assertEqual((g.p.gold, g.p.sword), (0, "red"))
        g.buy("hammer")
        self.assertNotIn("hammer", g.p.weapons)


if __name__ == "__main__":
    unittest.main()