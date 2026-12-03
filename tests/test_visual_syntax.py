"""
Unit and integration tests for Cocohode Visual Syntax Engine.
Tests all requirements specified in Directive Prompt:
1. Parsing of blok(), tombol-s(), tombol-d()
2. Method chaining .nama(), .kelas(), .kelas-teks(), .tengah()
3. Stylesheet class parsing (.class-name { ... })
4. Position, color, and size validations
5. Container position vs text alignment separation
6. Default colors and submit behaviors for tombol-s and tombol-d
7. Reusability of classes across multiple elements
8. Full unified program compilation to HTML/CSS
9. Humanized Indonesian error diagnostics
"""

from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from cocehode.cli import web_file
from cocehode.lexer import Lexer, LexerError
from cocehode.parser import (
    Parser,
    ParserError,
    StyleRuleNode,
    UIElementNode,
    MethodCallNode,
)
from cocehode.errors import CocehodeStyleError, humanize_exception
from cocehode.web_renderer import (
    WebRenderer,
    render_web_from_source,
    validate_program_ui,
    VALID_POSITIONS,
)
from cocehode.runtime import GhostValue, blok, tombol_s, tombol_d, get_runtime_globals
from cocehode import transpile_source, execute_source


class TestVisualSyntax(unittest.TestCase):

    def test_01_style_rule_parsing(self):
        """Test parsing of Cocohode stylesheet rules (.class { ... })."""
        code = """
.menu-blok {
    posisi(atas-kanan)
    warna(blue)
}

.menu-teks {
    posisi(tengah)
    warna(white)
    ukuran(15)
}
"""
        tokens = Lexer(code).tokenize()
        ast = Parser(tokens).parse()
        self.assertEqual(len(ast.statements), 2)
        s1, s2 = ast.statements[0], ast.statements[1]

        self.assertIsInstance(s1, StyleRuleNode)
        self.assertEqual(s1.name, "menu-blok")
        self.assertEqual(s1.properties["posisi"], "atas-kanan")
        self.assertEqual(s1.properties["warna"], "blue")

        self.assertIsInstance(s2, StyleRuleNode)
        self.assertEqual(s2.name, "menu-teks")
        self.assertEqual(s2.properties["posisi"], "tengah")
        self.assertEqual(s2.properties["warna"], "white")
        self.assertEqual(s2.properties["ukuran"], 15)

    def test_02_blok_parsing_and_method_chaining(self):
        """Test blok() node creation, .nama(menu), and multiline method chaining."""
        code = """
blok("Menu Utama".nama(menu))
    .kelas("menu-blok")
    .kelas-teks("menu-teks")
"""
        tokens = Lexer(code).tokenize()
        ast = Parser(tokens).parse()
        self.assertEqual(len(ast.statements), 1)
        el = ast.statements[0]

        self.assertIsInstance(el, UIElementNode)
        self.assertEqual(el.tag, "blok")
        self.assertEqual(el.content, "Menu Utama")
        self.assertEqual(el.name_var, "menu")
        self.assertEqual(el.container_class, "menu-blok")
        self.assertEqual(el.text_class, "menu-teks")

    def test_03_buttons_parsing_and_defaults(self):
        """Test tombol-s() and tombol-d() parsing with .tengah(n)."""
        code = """
tombol-s("Daftar Sekarang".tengah(n))
tombol-d("Ulangi Lagi".tengah(n))
"""
        tokens = Lexer(code).tokenize()
        ast = Parser(tokens).parse()
        self.assertEqual(len(ast.statements), 2)

        btn_s, btn_d = ast.statements[0], ast.statements[1]
        self.assertIsInstance(btn_s, UIElementNode)
        self.assertEqual(btn_s.tag, "tombol-s")
        self.assertEqual(btn_s.content, "Daftar Sekarang")
        self.assertEqual(btn_s.alignment, "tengah")

        self.assertIsInstance(btn_d, UIElementNode)
        self.assertEqual(btn_d.tag, "tombol-d")
        self.assertEqual(btn_d.content, "Ulangi Lagi")
        self.assertEqual(btn_d.alignment, "tengah")

    def test_04_reusable_class_styling(self):
        """Test that multiple elements can use the same style class."""
        code = """
.menu-blok {
    posisi(atas-kanan)
    warna(blue)
}

.menu-teks {
    posisi(tengah)
    warna(white)
    ukuran(15)
}

blok("Menu Utama".nama(menu))
    .kelas("menu-blok")
    .kelas-teks("menu-teks")

blok("Tentang Kami".nama(tentang))
    .kelas("menu-blok")
    .kelas-teks("menu-teks")

blok("Kontak".nama(kontak))
    .kelas("menu-blok")
    .kelas-teks("menu-teks")
"""
        tokens = Lexer(code).tokenize()
        ast = Parser(tokens).parse()
        styles, elements = validate_program_ui(ast)

        self.assertEqual(len(styles), 2)
        self.assertEqual(len(elements), 3)
        for el in elements:
            self.assertEqual(el.container_class, "menu-blok")
            self.assertEqual(el.text_class, "menu-teks")

    def test_05_position_validation_error(self):
        """Test that invalid position keyword triggers informative CocehodeStyleError."""
        code = """
.menu-blok {
    posisi(kanan-atas-bawah)
    warna(blue)
}
"""
        tokens = Lexer(code).tokenize()
        ast = Parser(tokens).parse()
        with self.assertRaises(CocehodeStyleError) as ctx:
            validate_program_ui(ast)

        err_msg = str(ctx.exception)
        self.assertIn("kanan-atas-bawah", err_msg)
        self.assertIn("Posisi", ctx.exception.title)

    def test_06_color_validation_hex_and_name(self):
        """Test valid colors (hex & named) and rejection of invalid colors/injection."""
        # Valid colors
        code_valid = """
.warna-1 {
    warna(blue)
}
.warna-2 {
    warna("#2563EB")
}
"""
        tokens = Lexer(code_valid).tokenize()
        ast = Parser(tokens).parse()
        styles, _ = validate_program_ui(ast)
        self.assertEqual(styles["warna-1"].properties["warna"], "blue")
        self.assertEqual(styles["warna-2"].properties["warna"], "#2563EB")

        # Invalid color injection attempt
        code_invalid = """
.warna-bad {
    warna("blue; background: url(bad)")
}
"""
        tokens2 = Lexer(code_invalid).tokenize()
        ast2 = Parser(tokens2).parse()
        with self.assertRaises(CocehodeStyleError) as ctx:
            validate_program_ui(ast2)
        self.assertIn("Warna Tidak Valid", ctx.exception.title)

    def test_07_size_validation(self):
        """Test font size validation: positive pixel numbers accepted, invalid rejected."""
        code_valid = """
.teks-ok {
    ukuran(18)
}
"""
        tokens = Lexer(code_valid).tokenize()
        ast = Parser(tokens).parse()
        styles, _ = validate_program_ui(ast)
        self.assertEqual(styles["teks-ok"].properties["ukuran"], 18)

        # Invalid size (negative or non-numeric)
        code_invalid = """
.teks-bad {
    ukuran(-5)
}
"""
        tokens2 = Lexer(code_invalid).tokenize()
        ast2 = Parser(tokens2).parse()
        with self.assertRaises(CocehodeStyleError) as ctx:
            validate_program_ui(ast2)
        self.assertIn("Ukuran Font Tidak Valid", ctx.exception.title)

    def test_08_undefined_class_reference_error(self):
        """Test that referencing an undefined class produces friendly diagnostic."""
        code = """
blok("Test".nama(t))
    .kelas("kelas-gaib")
"""
        tokens = Lexer(code).tokenize()
        ast = Parser(tokens).parse()
        with self.assertRaises(CocehodeStyleError) as ctx:
            validate_program_ui(ast)
        self.assertIn("kelas-gaib", str(ctx.exception))
        self.assertIn("Kelas Container Tidak Ditemukan", ctx.exception.title)

    def test_09_container_position_vs_text_alignment(self):
        """Test that container position maps to grid zone and text position maps to text-align."""
        code = """
.kotak {
    posisi(atas-kanan)
    warna(blue)
}
.label {
    posisi(tengah)
    warna(white)
}
blok("Halo")
    .kelas("kotak")
    .kelas-teks("label")
"""
        html_out = render_web_from_source(code)
        # Container style check: .kotak has background-color: blue
        self.assertIn(".kotak {", html_out)
        self.assertIn("background-color: blue;", html_out)

        # Text style check: .label has text-align: center and color: white
        self.assertIn(".label-text", html_out)
        self.assertIn("color: white;", html_out)
        self.assertIn("text-align: center;", html_out)

        # Canvas positioning zone check: top-right zone contains the element
        self.assertIn("cocohode-zone-top-right", html_out)
        self.assertIn("Halo", html_out)

    def test_10_tombol_s_and_tombol_d_html_characteristics(self):
        """
        Test that tombol-s generates type='submit' with green background,
        and tombol-d generates type='button' with red background.
        """
        code = """
tombol-s("Daftar Sekarang".tengah(n))
tombol-d("Batal Aksi".tengah(n))
"""
        html_out = render_web_from_source(code)

        # tombol-s checks
        self.assertIn('<button type="submit"', html_out)
        self.assertIn('cocohode-btn-submit', html_out)
        self.assertIn('.cocohode-btn-submit {', html_out)
        self.assertIn('#10b981', html_out)  # green

        # tombol-d checks
        self.assertIn('<button type="button"', html_out)
        self.assertIn('cocohode-btn-cancel', html_out)
        self.assertIn('.cocohode-btn-cancel {', html_out)
        self.assertIn('#ef4444', html_out)  # red

    def test_11_full_unified_program_render(self):
        """Test the complete unified program from prompt Section 10."""
        code = """
.menu-blok {
    posisi(atas-kanan)
    warna(blue)
}

.menu-teks {
    posisi(tengah)
    warna(white)
    ukuran(15)
}

blok("Menu Utama".nama(menu))
    .kelas("menu-blok")
    .kelas-teks("menu-teks")

blok("Tentang Kami".nama(tentang))
    .kelas("menu-blok")
    .kelas-teks("menu-teks")

tombol-s("Daftar Sekarang".tengah(n))
tombol-d("Ulangi Lagi".tengah(n))
"""
        html_out = render_web_from_source(code, title="Cocohode Unified Test")
        self.assertIn("<!DOCTYPE html>", html_out)
        self.assertIn("Cocohode Unified Test", html_out)
        self.assertIn('id="menu"', html_out)
        self.assertIn('id="tentang"', html_out)
        self.assertIn("Menu Utama", html_out)
        self.assertIn("Tentang Kami", html_out)
        self.assertIn("Daftar Sekarang", html_out)
        self.assertIn("Ulangi Lagi", html_out)
        self.assertIn(".menu-blok", html_out)
        self.assertIn(".menu-teks", html_out)

    def test_12_python_transpilation_and_runtime_backward_compatibility(self):
        """Test that Python transpiler and runtime execute UI constructs without breaking."""
        code = """
nil x = .10 + .20
blok("Menu Utama".nama(menu))
    .kelas("menu-blok")
    .kelas-teks("menu-teks")

spill("Hasil:", x)
"""
        # 1. Transpile to Python
        py_code = transpile_source(code)
        self.assertIn("blok('Menu Utama')", py_code)
        self.assertIn(".kelas('menu-blok')", py_code)
        self.assertIn(".kelas_teks('menu-teks')", py_code)

        # 2. Execute in memory
        env = execute_source(code)
        self.assertEqual(env["x"], 30)
        self.assertIn("menu", env)
        self.assertEqual(env["menu"].tag, "blok")
        self.assertEqual(env["menu"].content, "Menu Utama")
        self.assertEqual(env["menu"]._container_class, "menu-blok")
        self.assertEqual(env["menu"]._text_class, "menu-teks")

    def test_13_humanized_error_box_output(self):
        """Test that CocehodeStyleError formats into humanized Indonesian box."""
        err = CocehodeStyleError(
            title="Posisi Visual Tidak Dikenal",
            message="Nilai posisi 'kiri-atas-bawah' tidak dikenal.",
            solution="Periksa nilai posisi yang tersedia.",
            line=2,
            column=5,
        )
        box = humanize_exception(err, source_code=".kotak {\n    posisi(kiri-atas-bawah)\n}\n")
        self.assertIn("[EROR COCEHODE] Posisi Visual Tidak Dikenal", box)
        self.assertIn("Penyebab:", box)
        self.assertIn("Solusi:", box)
        self.assertIn("posisi(kiri-atas-bawah)", box)


class TestVisualText(unittest.TestCase):
    def test_all_heading_levels(self):
        source = '''judul.1 = "Selamat datang"
judul.2="Tentang Yapintar"
judul.3  =  "Kegiatan sekolah"
subjudul.4 = "Kegiatan kelas"
subjudul.5 = "Jadwal mingguan"
subjudul.6 = "Catatan"
'''
        result = render_web_from_source(source)
        headings = [
            "Selamat datang", "Tentang Yapintar", "Kegiatan sekolah",
            "Kegiatan kelas", "Jadwal mingguan", "Catatan",
        ]
        positions = [result.index(f"<h{n}>{text}</h{n}>") for n, text in enumerate(headings, 1)]
        self.assertEqual(positions, sorted(positions))
        self.assertEqual(result.count("<h1>"), 1)

    def test_short_forms_and_ordered_paragraphs(self):
        source = '''judul = "Halo"
teks = "Nama kamu siapa?"
teks = "Selamat belajar Cocehode!"
blok("Papan informasi")
subjudul = "Catatan"
'''
        result = render_web_from_source(source)
        positions = [result.index(text) for text in (
            "<h1>Halo</h1>", "<p>Nama kamu siapa?</p>", "<p>Selamat belajar Cocehode!</p>",
            "Papan informasi", "<h4>Catatan</h4>",
        )]
        self.assertEqual(positions, sorted(positions))
        self.assertEqual(result.count("<p>"), 2)

    def test_escapes_html_and_leaves_strings_and_comments_alone(self):
        source = '''# judul.4 = "Ini komentar"
judul.1 = "<b>Halo</b> & .1" // subjudul.3 = "Ini juga komentar"
teks = 'judul.1 = "contoh" <script>'
'''
        result = render_web_from_source(source)
        self.assertIn("<h1>&lt;b&gt;Halo&lt;/b&gt; &amp; .1</h1>", result)
        self.assertIn("<p>judul.1 = &quot;contoh&quot; &lt;script&gt;</p>", result)
        self.assertNotIn("<script>", result)

    def test_new_styles_on_document_text_and_blocks(self):
        source = '''.kartu {
    warna-teks("putih")
    warna-latar("marun")
    ruang-dalam(16)
    ruang-luar(24)
    jarak-antar(12)
    sudut(0)
    posisi(tengah)
    ukuran(20)
}
.warna-css {
    warna-teks(rebeccapurple)
    warna-latar("#1234")
}
judul.1 = "Halo".kelas-teks("kartu")
subjudul.4 = "Jadwal".kelas-teks("kartu")
teks = "Isi".kelas-teks("warna-css")
blok("Papan informasi").kelas("kartu")
'''
        result = render_web_from_source(source)
        for expected in (
            '<h1 class="kartu-text">Halo</h1>', '<h4 class="kartu-text">Jadwal</h4>',
            '<p class="warna-css-text">Isi</p>', '<div class="cocohode-block kartu">',
            "color: white;", "background-color: maroon;", "padding: 16px;",
            "margin: 24px;", "gap: 12px;", "border-radius: 0px;",
            "text-align: center;", "font-size: 20px;",
            "color: rebeccapurple;", "background-color: #1234;",
        ):
            with self.subTest(expected=expected):
                self.assertIn(expected, result)

    def test_new_style_validation_points_at_property(self):
        for prop in (
            'warna-teks("puti")', 'warna-latar("red; color: blue")',
            "ruang-dalam(-1)", 'ruang-luar("12")', "jarak-antar(501)", "sudut(besar)",
        ):
            with self.subTest(prop=prop):
                with self.assertRaises(CocehodeStyleError) as error:
                    render_web_from_source(f".kartu {{\n    {prop}\n}}")
                self.assertEqual(error.exception.line, 2)

    def test_invalid_heading_levels_report_source_and_correct_examples(self):
        with TemporaryDirectory() as temp:
            source_path = Path(temp, "halaman.coce")
            output_path = Path(temp, "halaman.html")
            for declaration, solution, example in (
                ('judul.4 = "Halo"', "Untuk judul, gunakan .1, .2, atau .3.", 'judul.1 = "Selamat datang"'),
                ('subjudul.3 = "Halo"', "Untuk subjudul, gunakan .4, .5, atau .6.", 'subjudul.4 = "Selamat datang"'),
            ):
                with self.subTest(declaration=declaration):
                    source_path.write_text(f"# Contoh\n{declaration}\n", encoding="utf-8")
                    with redirect_stderr(StringIO()) as stderr:
                        self.assertEqual(web_file(str(source_path), str(output_path)), 1)
                    for expected in ("Baris 2 di file 'halaman.coce'", declaration, solution, example):
                        self.assertIn(expected, stderr.getvalue())
                    self.assertFalse(output_path.exists())

    def test_rejects_non_string_expressions(self):
        for declaration in ('judul.2 = .5', 'teks = nama', 'teks = "a" + "b"'):
            with self.subTest(declaration=declaration), self.assertRaises(CocehodeStyleError):
                render_web_from_source(declaration)

    def test_ordinary_number_and_assignment_semantics(self):
        source = 'nil judul = .1\njudul = .2\nnil subjudul = 1.5\nnil teks = 16\n'
        env = execute_source(source)
        self.assertIs(type(env["judul"]), int)
        self.assertEqual(env["judul"], 2)
        self.assertEqual(env["subjudul"], 1.5)
        self.assertIsInstance(env["teks"], GhostValue)
        result = render_web_from_source('nil judul = .1\nnil subjudul = 1.5\nnil teks = 16\njudul.1 = "Halo"')
        self.assertIn("<h1>Halo</h1>", result)

    def test_original_visual_example_file(self):
        path = Path(__file__).resolve().parents[1] / "examples" / "06_visual_syntax.coce"
        result = render_web_from_source(path.read_text(encoding="utf-8"))
        self.assertIn('<main class="cocohode-canvas">', result)
        self.assertIn('<div class="cocohode-block menu-blok" id="menu">', result)
        self.assertIn("background-color: blue;", result)
        self.assertIn("font-size: 15px;", result)
        self.assertIn('<button type="submit"', result)
        self.assertIn('<button type="button"', result)


if __name__ == "__main__":
    unittest.main()
