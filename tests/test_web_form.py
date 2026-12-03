from pathlib import Path
import unittest

from cocehode.web_form import WebForm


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


if __name__ == "__main__":
    unittest.main()
