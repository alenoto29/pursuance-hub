"""Equivalent of starnet test/credpool.test.js (sections A-G), in seconds instead of ms."""
import unittest

from _helpers import Clock
from box.credpool import CredPool


class CredPoolTest(unittest.TestCase):
    def setUp(self):
        self.clk = Clock(1)

    def test_a_dedupe_order_drop_empties(self):
        p = CredPool(self.clk)
        self.assertEqual(p.order(['a', 'b', 'a', '', None, 'c']), ['a', 'b', 'c'])
        self.assertEqual(p.order([]), [])

    def test_b_cap_at_8(self):
        p = CredPool(self.clk)
        self.assertEqual(len(p.order(['k%d' % i for i in range(10)])), 8)

    def test_c_penalized_sinks(self):
        p = CredPool(self.clk, cooldown_s=1)
        self.clk.t = 5
        p.penalize('a')
        self.assertEqual(p.order(['a', 'b', 'c']), ['b', 'c', 'a'])
        self.assertEqual(p.cooling_until('a'), 6)
        self.assertEqual(p.cooling_until('b'), 0)

    def test_d_cooldown_expires(self):
        p = CredPool(self.clk, cooldown_s=1)
        self.clk.t = 5
        p.penalize('a')
        self.clk.t = 5.999
        self.assertEqual(p.order(['a', 'b']), ['b', 'a'])
        self.clk.t = 6.001
        self.assertEqual(p.order(['a', 'b']), ['a', 'b'])
        self.assertEqual(p.cooling_until('a'), 0)

    def test_e_cooled_by_soonest(self):
        p = CredPool(self.clk, cooldown_s=1)
        self.clk.t = 1.0; p.penalize('a')
        self.clk.t = 1.5; p.penalize('b')
        self.clk.t = 1.6
        self.assertEqual(p.order(['a', 'b', 'c']), ['c', 'a', 'b'])

    def test_f_all_cooled_never_empty(self):
        p = CredPool(self.clk, cooldown_s=1)
        self.clk.t = 1.0; p.penalize('a')
        self.clk.t = 1.2; p.penalize('b')
        self.clk.t = 1.3
        self.assertEqual(p.order(['a', 'b']), ['a', 'b'])

    def test_g_explicit_ttl_and_clamp(self):
        p = CredPool(self.clk, cooldown_s=1, max_cooldown_s=10)
        self.clk.t = 0
        p.penalize('a', 3); self.assertEqual(p.cooling_until('a'), 3)
        p.penalize('b'); self.assertEqual(p.cooling_until('b'), 1)
        p.penalize('c', 999999999); self.assertEqual(p.cooling_until('c'), 10)
        p.penalize('d', -5); self.assertEqual(p.cooling_until('d'), 1)

    def test_default_ceiling_is_one_hour(self):
        p = CredPool(self.clk)
        self.clk.t = 0
        p.penalize('A', 9_999_999)
        self.assertEqual(p.cooling_until('A'), 3600)


if __name__ == '__main__':
    unittest.main()
