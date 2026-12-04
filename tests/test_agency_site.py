from pathlib import Path
import unittest

from cocehode.errors import CocehodeStyleError
from cocehode.web_renderer import render_web_from_source


class TestAgencySite(unittest.TestCase):
    def setUp(self):
        example = Path(__file__).resolve().parents[1] / "examples" / "09_paham_digital_agency.coce"
        self.source = example.read_text(encoding="utf-8")

    def test_example_exports_a_self_contained_site(self):
        result = render_web_from_source(self.source)
        self.assertIn("<title>Paham Digital Agency</title>", result)
        self.assertEqual(result.count('class="service-card"'), 3)
        for anchor in ("layanan", "portofolio", "kontak"):
            self.assertIn(f'id="{anchor}"', result)
            self.assertIn(f'href="#{anchor}"', result)
        self.assertIn('href="mailto:halo@pahamdigital.id"', result)
        self.assertIn('href="https://selempangaceh.com"', result)
        self.assertIn("data:image/webp;base64,", result)
        self.assertIn("data:font/woff2;base64,", result)
        self.assertIn("prefers-reduced-motion", result)

    def test_content_is_escaped_and_portfolio_requires_https(self):
        result = render_web_from_source(self.source.replace("Bangun digital yang", "<b>Contoh & teks</b>"))
        self.assertIn("&lt;b&gt;Contoh &amp; teks&lt;/b&gt;", result)
        unsafe_source = self.source.replace("https://selempangaceh.com", "javascript:alert(1)")
        with self.assertRaisesRegex(CocehodeStyleError, "HTTPS"):
            render_web_from_source(unsafe_source)
