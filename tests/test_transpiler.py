"""
Unit tests for Cocehode Parser & Transpiler.
"""

import unittest
from cocehode import transpile_source


class TestTranspiler(unittest.TestCase):

    def test_variable_declarations(self):
        source = """nil x = .75
nil f = 9.5
nil g = 75
nil s = "halo"
nil b = benar
nil k = kosong
"""
        code = transpile_source(source, include_runtime=False)
        self.assertIn("x = 75", code)
        self.assertIn("f = 9.5", code)
        self.assertIn("g = GhostValue(75)", code)
        self.assertIn("s = 'halo'", code)
        self.assertIn("b = True", code)
        self.assertIn("k = None", code)

    def test_builtins_mapping(self):
        source = """spill("Output")
nil i = bul("10")
nil f = des("3.14")
nil l = panjang("tes")
nil inp = masukkin("Prompt: ")
"""
        code = transpile_source(source, include_runtime=False)
        self.assertIn("print('Output')", code)
        self.assertIn("i = int('10')", code)
        self.assertIn("f = float('3.14')", code)
        self.assertIn("l = len('tes')", code)
        self.assertIn("inp = input('Prompt: ')", code)

    def test_conditionals_transpilation(self):
        source = """umpama x > .50:
    spill("besar")
namun kalau x == .50:
    spill("sama")
selain itu:
    spill("kecil")
"""
        code = transpile_source(source, include_runtime=False)
        self.assertIn("if (x > 50):", code)
        self.assertIn("elif (x == 50):", code)
        self.assertIn("else:", code)

    def test_logical_operators_transpilation(self):
        source = """umpama a dan bukan b atau c:
    spill("ok")
"""
        code = transpile_source(source, include_runtime=False)
        self.assertIn("and", code)
        self.assertIn("or", code)
        self.assertIn("not", code)

    def test_loops_and_functions(self):
        source = """selama x < .10:
    x = x + .1

untuk i dalam [ .1, .2, .3 ]:
    spill(i)

fungsi tambah(a, b):
    kembalikan a + b
"""
        code = transpile_source(source, include_runtime=False)
        self.assertIn("while (x < 10):", code)
        self.assertIn("for i in [1, 2, 3]:", code)
        self.assertIn("def tambah(a, b):", code)
        self.assertIn("return (a + b)", code)

    def test_standalone_header(self):
        source = "nil x = 75\n"
        code = transpile_source(source, standalone=True)
        self.assertIn("Cocehode Standalone Runtime Header", code)
        self.assertIn("class GhostValue:", code)


if __name__ == "__main__":
    unittest.main()
