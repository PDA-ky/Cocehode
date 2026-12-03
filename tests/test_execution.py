"""
Unit tests for Cocehode Runtime Execution and GhostValue behavior.
"""

import io
import sys
import unittest
from cocehode import execute_source
from cocehode.runtime import GhostValue, bul, des, panjang, spill, masukkin


class TestExecution(unittest.TestCase):

    def test_variable_assignment_and_arithmetic(self):
        source = """nil a = .15
nil b = .25
nil c = a + b
nil d = a * b
"""
        env = execute_source(source)
        self.assertEqual(env["a"], 15)
        self.assertEqual(env["b"], 25)
        self.assertEqual(env["c"], 40)
        self.assertEqual(env["d"], 375)

    def test_ghost_value_semantics(self):
        source = """nil g = 75
nil c_bul = bul(g)
nil c_des = des(g)
nil g_add = g + .25
"""
        env = execute_source(source)
        g = env["g"]
        self.assertIsInstance(g, GhostValue)
        self.assertTrue(g.is_ghost)
        self.assertEqual(repr(g), "GhostValue(75)")
        self.assertEqual(env["c_bul"], 75)
        self.assertIsInstance(env["c_bul"], int)
        self.assertEqual(env["c_des"], 75.0)
        self.assertIsInstance(env["c_des"], float)
        self.assertEqual(env["g_add"].value, 100)

    def test_conditional_execution_passing(self):
        source = """nil nilai = .85
nil status = ""
umpama nilai >= .75:
    status = "lolos"
namun kalau nilai >= .60:
    status = "remedial"
selain itu:
    status = "gagal"
"""
        env = execute_source(source)
        self.assertEqual(env["status"], "lolos")

    def test_conditional_execution_remedial(self):
        source = """nil nilai = .65
nil status = ""
umpama nilai >= .75:
    status = "lolos"
namun kalau nilai >= .60:
    status = "remedial"
selain itu:
    status = "gagal"
"""
        env = execute_source(source)
        self.assertEqual(env["status"], "remedial")

    def test_conditional_execution_failed(self):
        source = """nil nilai = .45
nil status = ""
umpama nilai >= .75:
    status = "lolos"
namun kalau nilai >= .60:
    status = "remedial"
selain itu:
    status = "gagal"
"""
        env = execute_source(source)
        self.assertEqual(env["status"], "gagal")

    def test_loops_execution(self):
        source = """nil total = .0
nil i = .1
selama i <= .5:
    total = total + i
    i = i + .1
"""
        env = execute_source(source)
        self.assertEqual(env["total"], 15)  # 1+2+3+4+5

    def test_function_execution(self):
        source = """fungsi kali_dua(n):
    kembalikan n * .2

nil hasil = kali_dua(.21)
"""
        env = execute_source(source)
        self.assertEqual(env["hasil"], 42)

    def test_builtins_spill_and_panjang(self):
        source = """nil teks = "cocehode"
nil len_teks = panjang(teks)
spill("Panjang:", len_teks)
"""
        captured_output = io.StringIO()
        old_stdout = sys.stdout
        try:
            sys.stdout = captured_output
            env = execute_source(source)
        finally:
            sys.stdout = old_stdout

        self.assertEqual(env["len_teks"], 8)
        self.assertIn("Panjang: 8", captured_output.getvalue())


if __name__ == "__main__":
    unittest.main()
