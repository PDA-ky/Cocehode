"""
Unit tests for Humanized Error Handling, File Path Resolution, and CLI Extensions.
"""

import json
import os
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from cocehode.errors import humanize_exception
from cocehode.cli import install_vscode_extension, main, resolve_coce_file


class TestErrorsAndCli(unittest.TestCase):

    def test_humanize_value_error_des(self):
        source = 'nil x = des("kk")'
        try:
            from cocehode.runtime import des
            des("kk")
        except Exception as e:
            msg = humanize_exception(e, source_code=source, file_path="test_des.coce")
            self.assertIn("[EROR COCEHODE] Gagal Mengubah Tipe Data!", msg)
            self.assertIn("Nilai 'kk' adalah teks biasa", msg)
            self.assertIn("Fungsi 'des()'", msg)
            self.assertIn("Solusi:", msg)

    def test_humanize_value_error_bul(self):
        source = 'nil x = bul("ss")'
        try:
            from cocehode.runtime import bul
            bul("ss")
        except Exception as e:
            msg = humanize_exception(e, source_code=source, file_path="test_bul.coce")
            self.assertIn("[EROR COCEHODE] Gagal Mengubah Tipe Data!", msg)
            self.assertIn("Nilai 'ss' adalah teks biasa", msg)
            self.assertIn("Fungsi 'bul()'", msg)

    def test_humanize_name_error(self):
        source = 'spill(skor_ujian)'
        try:
            exec("print(skor_ujian)")
        except Exception as e:
            msg = humanize_exception(e, source_code=source, file_path="test_name.coce")
            self.assertIn("[EROR COCEHODE] Variabel Belum Dibuat!", msg)
            self.assertIn("Variabel 'skor_ujian' belum pernah dideklarasikan!", msg)
            self.assertIn("nil skor_ujian = ...", msg)

    def test_humanize_zero_division_error(self):
        source = 'nil h = .10 / .0'
        try:
            _ = 10 / 0
        except Exception as e:
            msg = humanize_exception(e, source_code=source, file_path="test_zero.coce")
            self.assertIn("[EROR COCEHODE] Pembagian dengan Nol!", msg)
            self.assertIn("Angka tidak bisa dibagi dengan nol", msg)

    def test_resolve_coce_file_exact(self):
        # Existing file: examples/01_halo_dunia.coce
        path, err = resolve_coce_file("examples/01_halo_dunia.coce")
        self.assertIsNone(err)
        self.assertIsNotNone(path)
        self.assertTrue(os.path.isabs(path))
        self.assertTrue(os.path.isfile(path))

    def test_resolve_coce_file_auto_append_extension(self):
        # Auto append .coce to examples/01_halo_dunia
        path, err = resolve_coce_file("examples/01_halo_dunia")
        self.assertIsNone(err)
        self.assertIsNotNone(path)
        self.assertTrue(path.endswith("01_halo_dunia.coce"))
        self.assertTrue(os.path.isfile(path))

    def test_resolve_coce_file_not_found(self):
        # Non-existent file
        path, err = resolve_coce_file("contoh_tidak_ada.coce")
        self.assertIsNone(path)
        self.assertIsNotNone(err)
        self.assertIn("File 'contoh_tidak_ada.coce' tidak ditemukan!", err)
        self.assertIn("Dicari di lokasi:", err)
        self.assertIn("[Tips]:", err)

    def test_run_web_detects_the_page_type(self):
        argv = ["cocehode", "run", "web", "form nilai.coce", "--port", "8766", "--open"]
        with patch("sys.argv", argv), patch("cocehode.cli.serve_form_file", return_value=0) as serve:
            with self.assertRaises(SystemExit) as exit_status:
                main()
        self.assertEqual(exit_status.exception.code, 0)
        serve.assert_called_once_with("form nilai.coce", 8766, open_browser=True, auto=True)

    def test_run_preserves_a_single_file_argument(self):
        for name in ("contoh.coce", "web"):
            with self.subTest(name=name), patch("sys.argv", ["cocehode", "run", name]):
                with patch("cocehode.cli.run_file", return_value=0) as run, self.assertRaises(SystemExit):
                    main()
                run.assert_called_once_with(name)

    def test_install_vscode_extension(self):
        with TemporaryDirectory() as user_home:
            with patch("cocehode.cli.os.path.expanduser", return_value=user_home):
                self.assertEqual(install_vscode_extension(), 0)
            dest = os.path.join(user_home, ".vscode", "extensions", "cocehode-lang")
            with open(os.path.join(dest, "package.json"), encoding="utf-8") as manifest_file:
                manifest = json.load(manifest_file)
            language = manifest["contributes"]["languages"][0]
            self.assertIn(".coce", language["extensions"])
            for path in (manifest["icon"], *language["icon"].values()):
                self.assertTrue(os.path.isfile(os.path.join(dest, path)))
            self.assertTrue(os.path.isfile(os.path.join(dest, "syntaxes", "cocehode.tmLanguage.json")))


if __name__ == "__main__":
    unittest.main()
