from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from unittest.mock import patch
from urllib.request import Request, urlopen

from cocehode.cli import main
from cocehode.web_form import WebForm, make_preview_server
from cocehode.web_renderer import render_web_from_source


class TestWebForm(unittest.TestCase):
    def setUp(self):
        path = Path(__file__).resolve().parents[1] / "examples" / "08_form_nilai.coce"
        self.form = WebForm(path.read_text(encoding="utf-8"), title="Formulir nilai siswa")

    def test_example_renders_two_labeled_fields_and_submit_button(self):
        page = self.form.render("token-uji")
        self.assertIn('<form class="cocohode-form" method="post" action="/">', page)
        self.assertIn('>Nama<input type="text" name="nama_siswa"', page)
        self.assertIn('>Nilai<input type="number" step="any" name="nilai_siswa"', page)
        self.assertIn('type="submit"', page)
        self.assertIn("Tampilkan hasil", page)

    def test_backend_reads_values_and_runs_cocehode_branch(self):
        self.assertEqual(self.form.submit({"nama_siswa": " Aisyah ", "nilai_siswa": "87,5"}),
                         "Nama: Aisyah\nNilai: 87.5")
        self.assertEqual(self.form.submit({"nama_siswa": "Aisyah", "nilai_siswa": "101"}),
                         "Nilai harus antara 0 dan 100.")

    def test_backend_rejects_missing_values_and_nonfinite_numbers(self):
        with self.assertRaisesRegex(ValueError, "Isi kolom Nama"):
            self.form.submit({"nama_siswa": "  ", "nilai_siswa": "85"})
        for value in ("belum dinilai", "NaN", "Infinity"):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "Isi kolom Nilai"):
                self.form.submit({"nama_siswa": "Aisyah", "nilai_siswa": value})

    def test_entered_text_and_result_are_escaped(self):
        values = {"nama_siswa": '<b>"Aisyah"</b>', "nilai_siswa": "85"}
        page = self.form.render("token-uji", values, result=self.form.submit(values))
        self.assertIn('value="&lt;b&gt;&quot;Aisyah&quot;&lt;/b&gt;"', page)
        self.assertIn("Nama: &lt;b&gt;&quot;Aisyah&quot;&lt;/b&gt;", page)
        self.assertNotIn('<b>"Aisyah"</b>', page)


class TestRunWeb(unittest.TestCase):
    def test_static_block_prints_local_url_without_overwriting_html(self):
        with TemporaryDirectory() as folder:
            source = Path(folder) / "kamu.coce"
            source.write_text(
                '.kotak { warna-latar("marun") }\n'
                '# nil nama = masukkin("Nama")\n'
                'blok("Halo, Cocehode!").kelas("kotak")\n',
                encoding="utf-8",
            )
            existing_html = source.with_suffix(".html")
            existing_html.write_text("HTML lama", encoding="utf-8")

            with patch("sys.argv", ["cocehode", "run", "web", str(source.with_suffix(""))]), \
                    patch("webbrowser.open") as browser, \
                    patch("cocehode.web_form.make_preview_server") as make_server, \
                    patch("cocehode.web_form.make_form_server") as make_form_server, \
                    redirect_stdout(StringIO()) as output, self.assertRaises(SystemExit) as result:
                server = make_server.return_value.__enter__.return_value
                server.server_port = 8765
                main()

            self.assertEqual(result.exception.code, 0)
            self.assertIn("Halo, Cocehode!", make_server.call_args.kwargs["page"])
            self.assertEqual(make_server.call_args.args, (source, None))
            self.assertIn("http://127.0.0.1:8765/", output.getvalue())
            self.assertEqual(existing_html.read_text(encoding="utf-8"), "HTML lama")
            server.serve_forever.assert_called_once()
            browser.assert_not_called()
            make_form_server.assert_not_called()

    def test_form_still_uses_local_server_and_honors_port_and_open(self):
        source = Path(__file__).resolve().parents[1] / "examples" / "08_form_nilai.coce"
        with patch("sys.argv", ["cocehode", "run", "web", str(source), "--port", "8766", "--open"]), \
                patch("webbrowser.open") as browser, \
                patch("cocehode.web_form.make_form_server") as make_server, redirect_stdout(StringIO()), \
                self.assertRaises(SystemExit) as result:
            server = make_server.return_value.__enter__.return_value
            server.server_port = 8766
            main()

        self.assertEqual(result.exception.code, 0)
        form, port = make_server.call_args.args
        self.assertEqual([field.name for field in form.fields], ["nama_siswa", "nilai_siswa"])
        self.assertEqual(port, 8766)
        server.serve_forever.assert_called_once()
        browser.assert_called_once_with("http://127.0.0.1:8766/")

    def test_invalid_form_label_still_reports_the_form_error(self):
        with TemporaryDirectory() as folder:
            source = Path(folder) / "formulir.coce"
            source.write_text('nil nilai = des(masukkin(""))\n', encoding="utf-8")
            with patch("sys.argv", ["cocehode", "run", "web", str(source)]), \
                    redirect_stderr(StringIO()) as errors, self.assertRaises(SystemExit) as result:
                main()

        self.assertEqual(result.exception.code, 1)
        self.assertIn("Kolom formulir memerlukan label dalam tanda kutip.", errors.getvalue())


class TestLivePreview(unittest.TestCase):
    def test_browser_can_detect_saves_and_render_again_after_a_syntax_error(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "halaman.coce"
            source = 'judul.1 = "Sebelum disimpan"'
            path.write_text(source, encoding="utf-8")
            title = "Pratinjau"
            page = render_web_from_source(source, title=title)
            with make_preview_server(path, 0, source=source, page=page, title=title) as server:
                url = f"http://127.0.0.1:{server.server_port}/"
                thread = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01})
                thread.start()
                try:
                    with urlopen(url, timeout=3) as response:
                        original_tag = response.headers["ETag"]
                        original_page = response.read().decode()
                    self.assertIn(f'data-revision={original_tag}', original_page)
                    self.assertIn("Sebelum disimpan", original_page)

                    path.write_text('judul.4 = "<rusak>"', encoding="utf-8")
                    with urlopen(Request(url, method="HEAD"), timeout=3) as response:
                        error_tag = response.headers["ETag"]
                        self.assertEqual(response.read(), b"")
                    self.assertNotEqual(error_tag, original_tag)
                    with urlopen(url, timeout=3) as response:
                        self.assertIn("Perbaiki kode Cocehode", response.read().decode())

                    path.write_text('judul.1 = "Sesudah disimpan"', encoding="utf-8")
                    with urlopen(url, timeout=3) as response:
                        self.assertNotEqual(response.headers["ETag"], error_tag)
                        self.assertIn("Sesudah disimpan", response.read().decode())
                finally:
                    server.shutdown()
                    thread.join(timeout=3)

    def test_automatic_port_uses_another_address_when_occupied(self):
        preview = {"source": "", "page": "", "title": "Preview"}
        path = Path("halaman.coce")
        with make_preview_server(path, 0, **preview) as first:
            with patch("cocehode.web_form.DEFAULT_PREVIEW_PORT", first.server_port):
                with make_preview_server(path, None, **preview) as second:
                    self.assertNotEqual(first.server_port, second.server_port)


if __name__ == "__main__":
    unittest.main()
