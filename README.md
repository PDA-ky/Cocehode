# COCEHODE Programming Language (`.coce`)

> **Bahasa Pemrograman Edukasi & Riset Berbasis Sintaks Bahasa Indonesia Natural dengan Transpiler Python 3, CLI, dan REPL.**

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## Instal Cocehode dengan npm

Paket npm tersedia untuk Windows x64. Siapkan [Node.js](https://nodejs.org/) yang sudah menyertakan npm. Runtime Python sudah dibundel di paket Cocehode.

```powershell
npm install -g cocehode
cocehode --version
```

Jika PowerShell memblokir skrip `npm.ps1`, gunakan `npm.cmd install -g cocehode` dan periksa versi dengan `cocehode.cmd --version`.

---

## 📖 Tentang COCEHODE

**COCEHODE** (`.coce`) adalah bahasa pemrograman ekspresif yang dirancang untuk keperluan riset komputasi dan edukasi. Menggunakan kosakata Bahasa Indonesia yang natural dan ramah pemula, COCEHODE memperkenalkan inovasi leksikal unik seperti **Leading-Dot Integer** dan **Ghost Value**.

---

## ✨ Fitur Utama & Spesifikasi Tata Bahasa

### 1. Deklarasi Variabel (`nil`)
Variabel bersifat dinamis (*dynamically typed*) dan dideklarasikan dengan kata kunci `nil`:
```coce
nil nama = "Khayz"
nil ipk = 3.95
nil umur = .21
nil aktif = benar
```

### 2. Tipe Data Numerik & Nilai Unik

| Format Angka | Kategori | Contoh | Hasil Transpilasi Python |
| :--- | :--- | :--- | :--- |
| **Leading Dot** (`.<angka>`) | **Integer** (Bilangan Bulat) | `.75`, `.12`, `.0`, `.100` | `75`, `12`, `0`, `100` (titik awalan dihilangkan) |
| **Middle Dot** (`<angka>.<angka>`) | **Float** (Desimal) | `9.5`, `0.75`, `120.45` | `9.5`, `0.75`, `120.45` |
| **Bare Number** (tanpa titik sama sekali) | **Ghost Value** (Riset Khusus) | `75`, `12` | `GhostValue(75)`, `GhostValue(12)` |

#### Riset Ghost Value
Ghost Value memiliki tipe internal khusus (`GhostValue`) yang mempertahankan identitas numeriknya sebelum dilakukan casting eksplisit melalui `bul()` atau `des()`.

### 3. Fungsi Bawaan (Built-in Functions)
- `spill(...)` ➔ Mencetak output ke terminal (`print()`).
- `masukkin("prompt")` ➔ Membaca input teks dari pengguna (`input()`).
- `bul(...)` ➔ Konversi tipe data ke bilangan bulat (*integer*) (`int()`).
- `des(...)` ➔ Konversi tipe data ke bilangan desimal (*float*) (`float()`).
- `panjang(...)` ➔ Menghitung panjang string atau array (`len()`).

### 4. Struktur Percabangan (Conditionals)
Menggunakan indentasi (4 spasi) dan diakhiri tanda titik dua (`:`):
- `umpama <kondisi>:` ➔ `if <kondisi>:`
- `namun kalau <kondisi>:` ➔ `elif <kondisi>:` *(Token majemuk / multi-word)*
- `selain itu:` ➔ `else:` *(Token majemuk / multi-word)*

Contoh:
```coce
nil nilai = bul(masukkin("Nilai kamu: "))

umpama nilai >= .75:
    spill("Mantap, kamu lolos!")
namun kalau nilai >= .60:
    spill("Sedikit lagi, kamu remedial.")
selain itu:
    spill("Maaf, kamu belum berhasil.")
```

### 5. Operator Logika & Perbandingan
- **Perbandingan:** `==`, `!=`, `<`, `>`, `<=`, `>=`
- **Logika:** `dan` (`and`), `atau` (`or`), `bukan` (`not`)
- **Aritmatika:** `+`, `-`, `*`, `/`, `%`
- **Nilai Literal:** `benar` (`True`), `salah` (`False`), `kosong` (`None`)

### 6. Perulangan & Fungsi Tambahan
- `selama <kondisi>:` ➔ Perulangan `while`
- `untuk <var> dalam <koleksi>:` ➔ Perulangan `for`
- `fungsi <nama>(<params>):` ➔ Definisi fungsi `def`
- `kembalikan <nilai>` ➔ `return`

---

## 🎨 Cocohode Visual Syntax (Engine Tampilan Web)

Kamu bisa membuat halaman web statis dari satu file `.coce` dengan perintah Bahasa Indonesia. Salin contoh ini ke `profil_sekolah.coce`, lalu jalankan `cocehode web profil_sekolah.coce -o profil.html` dan buka `profil.html` di browser.

```coce
.sambutan {
    warna-teks("marun")
    ukuran(32)
}

.pengumuman {
    posisi(tengah)
    warna-teks("putih")
    warna-latar("marun")
    ruang-dalam(16)
    ruang-luar(8)
    sudut(12)
}

judul.1 = "Selamat datang di MTsN Yapintar".kelas-teks("sambutan")
teks = "Di sini kami belajar, berkarya, dan saling membantu."
judul.2 = "Kegiatan sekolah"
judul.3 = "Klub pemrograman"
teks = "Setiap Rabu, kami membuat halaman web dengan Cocehode."
subjudul.4 = "Jadwal pertemuan"
blok("Rabu, pukul 14.30 di lab komputer").kelas("pengumuman")
teks = "Siswa kelas VII, VIII, dan IX boleh ikut."
```

| Perintah | Fungsi |
| :--- | :--- |
| `judul.1`, `judul.2`, `judul.3` | Membuat judul utama, judul bagian, dan judul di dalam bagian (H1–H3). `judul` adalah singkatan untuk `judul.1`. |
| `subjudul.4`, `subjudul.5`, `subjudul.6` | Membuat subjudul yang lebih dalam (H4–H6). `subjudul` adalah singkatan untuk `subjudul.4`. |
| `teks = "…"` | Menambah satu paragraf. Dua baris `teks` menghasilkan dua paragraf sesuai urutan penulisan. |
| `.nama-kelas { … }` | Mendefinisikan sekumpulan aturan gaya yang bisa dipakai kembali. |
| `.kelas-teks("sambutan")` | Menerapkan kelas pada judul, subjudul, atau paragraf. Letakkan langsung setelah kutip penutup teks. Kelas ini opsional. |
| `blok("…").kelas("pengumuman")` | Membuat panel dan menerapkan kelas pada panelnya. |
| `posisi(tengah)` | Menempatkan panel di zona tengah melalui `.kelas()`, atau meratakan tulisan ke tengah melalui `.kelas-teks()`. |
| `ukuran(32)` | Mengatur ukuran tulisan menjadi 32 piksel melalui `.kelas-teks()`. |
| `warna-teks("putih")` | Mengatur warna tulisan. |
| `warna-latar("marun")` | Mengatur warna latar elemen. |
| `ruang-dalam(16)` | Memberi 16 piksel ruang di dalam tepi elemen (`padding`). |
| `ruang-luar(8)` | Memberi 8 piksel ruang di luar tepi elemen (`margin`). |
| `jarak-antar(12)` | Memberi jarak 12 piksel antaranak pada tata letak flex atau grid (`gap`). Blok dengan satu anak belum punya jarak antaranak yang terlihat. |
| `sudut(12)` | Membulatkan sudut elemen dengan radius 12 piksel. |

Isi setelah `=` ditulis dalam tanda kutip. Karakter seperti `<` dan `>` tampil sebagai teks biasa. Angka pada `judul.2` memilih tingkat heading. Gunakan `ukuran(32)` untuk mengubah besar huruf. Angka polos di properti gaya menyatakan piksel, sedangkan di logika Cocehode `nil angka = 16` menghasilkan Ghost Value dan `nil angka = .16` menghasilkan bilangan bulat.

`warna-teks()` dan `warna-latar()` menerima alias `putih`, `hitam`, `merah`, `biru`, `hijau`, dan `marun`, serta nama warna CSS seperti `rebeccapurple` dan kode heksadesimal seperti `"#800000"`. Keempat properti jarak dan sudut menerima angka dari 0 hingga 500 piksel. Ukuran font menerima 1 hingga 500 piksel.

Pada halaman dengan judul atau paragraf, elemen teks mengikuti urutan penulisan. Rangkaian `blok()` dan tombol yang berurutan tetap memakai zona tata letak visualnya di antara bagian teks. Contoh lengkap tersedia di [examples/07_profil_sekolah.coce](examples/07_profil_sekolah.coce).

### 1. Komponen Blok Container (`blok()`)
Komponen `blok()` menghasilkan elemen container atau panel visual. Modifier `.nama(...)` memberikan identitas/ID variabel pada elemen:
```coce
blok("Menu Utama".nama(menu))
    .kelas("menu-blok")
    .kelas-teks("menu-teks")
```

### 2. Aturan Gaya Reusable (Stylesheet Cocohode)
Aturan gaya didefinisikan menggunakan selector class titik (`.nama-kelas { ... }`). Properti visual beradaptasi sesuai konteks elemen:
- Pada **container** (`.kelas(...)`), `warna()` mengatur latar belakang (*background-color*), dan `posisi()` mengatur zona letak elemen di canvas.
- Pada **teks** (`.kelas-teks(...)`), `warna()` mengatur warna font, `ukuran()` mengatur ukuran font (dalam px), dan `posisi()` mengatur perataan (*text-align*).

```coce
.menu-blok {
    posisi(atas-kanan)
    warna(blue)
}

.menu-teks {
    posisi(tengah)
    warna(white)
    ukuran(15)
}
```

### 3. Kosakata Sistem Posisi
Sistem posisi visual mendukung 11 kata kunci letak yang konsisten:
- `atas`, `tengah`, `bawah`
- `kiri`, `kanan`
- `atas-kiri`, `atas-kanan`
- `bawah-kiri`, `bawah-kanan`
- `tengah-kiri`, `tengah-kanan`

Di sisi renderer web, posisi container dipetakan ke dalam canvas layout responsif 3x3 (`grid-template-areas`) dengan flexbox zone containers sehingga elemen yang berada di zona yang sama tersusun rapi tanpa saling menimpa.

### 4. Dukungan Warna & Ukuran
- **Warna**: Mendukung nama warna standar CSS (`blue`, `white`, `green`, `red`, dll.) dan kode hexadecimal (`"#2563EB"`, `"#FFFFFF"`). Nilai warna divalidasi ketat untuk mencegah CSS injection.
- **Ukuran**: Ukuran numerik bulat dalam piksel (contoh `ukuran(15)` -> `15px`). Nilai di luar jangkauan (1 - 500 px) menghasilkan pesan kesalahan yang ramah.

### 5. Komponen Tombol Aksi Bawaan
- **`tombol-s(...)`** (Tombol Submit):
  - Warna dasar hijau (`#10b981`), teks putih, perataan tengah.
  - Memiliki tipe `type="submit"` untuk pengiriman formulir.
  ```coce
  tombol-s("Daftar Sekarang".tengah(n))
  ```
- **`tombol-d(...)`** (Tombol Batal / Keluar):
  - Warna dasar merah (`#ef4444`), teks putih, perataan tengah.
  - Memiliki tipe `type="button"` sehingga aman dari pengiriman formulir secara tidak sengaja.
  ```coce
  tombol-d("Ulangi Lagi".tengah(n))
  ```

### 6. Contoh Program Terpadu (`examples/06_visual_syntax.coce`)
```coce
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
```

---

## 📁 Struktur Proyek

```text
cocehode/
├── cocehode/
│   ├── __init__.py        # High-level API & package exports
│   ├── __main__.py        # python -m cocehode entry point
│   ├── token_types.py     # Definisi TokenType & Token dataclass
│   ├── lexer.py           # Scanner/Tokenizer (multi-word, leading-dot int, indent/dedent)
│   ├── parser.py          # Parser & AST Node definitions
│   ├── transpiler.py      # AST ke Python 3 code generator
│   ├── web_renderer.py    # Renderer HTML5 & CSS3 untuk sintaks visual
│   ├── runtime.py         # GhostValue & UI runtime helper
│   ├── errors.py          # Custom error diagnostics & CocehodeStyleError
│   └── cli.py             # CLI runner, builder, web compiler & REPL
├── examples/
│   ├── 01_halo_dunia.coce
│   ├── 02_cek_kelulusan.coce
│   ├── 03_kalkulator.coce
│   ├── 04_ghost_value.coce
│   ├── 06_visual_syntax.coce
│   └── 07_profil_sekolah.coce
├── tests/
│   ├── test_lexer.py         # Unit test tokenizer & multi-word scanner
│   ├── test_transpiler.py    # Unit test AST parser & transpiler
│   ├── test_execution.py     # Unit test end-to-end runtime execution
│   └── test_visual_syntax.py # Unit test Visual Syntax Engine
├── pyproject.toml         # Konfigurasi build sistem & CLI executable
├── setup.py               # Setup installer
└── README.md              # Dokumentasi lengkap
```

---

## 🚀 Panduan Penggunaan CLI

### Memeriksa dan memasang pembaruan

```powershell
cocehode update
cocehode upgrade
```

`update` memeriksa rilis terbaru di npm. `upgrade` memasang versi yang lebih baru untuk instalasi npm global. Di PowerShell 7, kedua perintah bisa dirangkai dengan `cocehode update && cocehode upgrade`. Di PowerShell 5.1, jalankan pada baris terpisah.

`cocehode repl` menampilkan nomor versi aktif. Jika ada rilis yang lebih baru, REPL akan memberi pemberitahuan. Keluar dari REPL sebelum memasang pembaruan.

### 1. Menjalankan File (`run`)

Simpan `spill("Halo, Cocehode!")` sebagai `halo.coce`, lalu jalankan dari folder tempat file disimpan.

```powershell
cocehode run halo.coce
```

### 2. Mengompilasi File ke Python (`build`)
Mengonversi kode COCEHODE menjadi file Python 3 murni:
```bash
# Kompilasi standar
cocehode build examples/02_cek_kelulusan.coce -o hasil_kelulusan.py

# Kompilasi mandiri (standalone runtime tanpa dependensi)
cocehode build examples/04_ghost_value.coce -o ghost_standalone.py --standalone
```

### 3. Mengompilasi ke Halaman Web Statis (`web`)
Jalankan `cocehode run web NAMAFILE` dan buka alamat yang muncul di terminal (biasanya `http://127.0.0.1:8765/`). Cocehode memilih port kosong jika port bawaan terpakai. Saat perubahan halaman statis disimpan di file `.coce`, browser memperbarui pratinjau secara otomatis selama perintah masih aktif. Tambahkan `--open` untuk membuka browser langsung, atau `--port 8766` untuk menentukan port sendiri.

Untuk menyimpan hasil kompilasi ke file HTML, gunakan `cocehode web`.
```bash
# Kompilasi visual syntax ke file HTML
cocehode web examples/07_profil_sekolah.coce -o profil.html

# Atau langsung buka di peramban (browser) secara otomatis:
cocehode web examples/07_profil_sekolah.coce --open
```

#### Menjalankan formulir nama dan nilai

```bash
cocehode run web examples/08_form_nilai.coce
```

Buka alamat yang muncul di terminal, isi kolom **Nama** dan **Nilai**, lalu klik **Tampilkan hasil**. Tekan `Ctrl+C` di terminal untuk menghentikan server lokal.

Perintah `cocehode web NAMAFILE --serve` juga menjalankan server formulir yang sama.

`nil nama_siswa = masukkin("Nama")` membuat kolom teks. `nil nilai_siswa = des(masukkin("Nilai"))` membuat kolom angka desimal. Letakkan deklarasi kolom di tingkat teratas dan gunakan label yang berbeda untuk setiap kolom. Saat formulir dikirim dengan `tombol-s()`, logika Cocehode berjalan di server lokal dan hasil `spill()` tampil di halaman. Contoh ini menampilkan nama dan nilai yang dikirim serta memeriksa rentang 0–100.

#### Pratinjau situs agensi

```powershell
cocehode run web examples/09_paham_digital_agency.coce --open
```

Edit isi situs di `examples/09_paham_digital_agency.coce` lalu simpan untuk melihat perubahan di browser. Dari checkout repository, `python -m cocehode run web examples/09_paham_digital_agency.coce --open` juga menjalankan contoh ini.

| Perintah | Isi |
| :--- | :--- |
| `situs_agensi(nama, lokasi)` | Pilih templat dan isi nama serta lokasi agensi. Tulis di awal. |
| `beranda(judul, aksen, deskripsi)` | Isi judul utama, bagian judul berwarna oranye, dan pengantar. |
| `layanan(ikon, nama, deskripsi)` | Tambah kartu layanan. Pilihan ikon adalah `web`, `aplikasi`, dan `otomasi`. |
| `portofolio(judul, deskripsi, tautan)` | Tampilkan proyek dan tautan HTTPS ke websitenya. |
| `kontak(judul, deskripsi, email)` | Isi ajakan dan alamat email untuk tombol kontak. |

Isi setiap argumen dengan teks dalam tanda kutip. Ekspor dengan `cocehode web examples/09_paham_digital_agency.coce -o paham-digital-agency.html`. Ekspor menyertakan gambar, ikon, gaya, dan font agar halaman bisa dibuka tanpa sambungan internet.

### 4. Mode Interaktif REPL Penuh Warna (`repl`)
Membuka terminal interaktif canggih COCEHODE dengan pewarnaan sintaks real-time (*syntax highlighting*), auto-completion pintar, auto-indentasi bertingkat, dan histori persisten:
```bash
cocehode repl
```
*(Atau cukup jalankan `cocehode` tanpa argumen)*

#### 🎨 Aturan Pewarnaan Sintaks Real-Time
- **Kata Kunci** (`nil`, `umpama`, `namun kalau`, `selain itu`, dll.): **Kuning Tebal / Bold Yellow**.
- **Fungsi Bawaan** (`spill`, `masukkin`, `bul`, `des`, `panjang`): **Cyan**.
- **Integer Bulat** (`.12`, `.75`, `.100`): **Magenta / Ungu**.
- **Desimal / Float** (`9.5`, `0.75`, `120.45`): **Oranye / Emas**.
- **String Teks** (`"..."` atau `'...'`): **Hijau Cerah**.
- **Ghost Value / Raw Number** (`10`, `42`, `75`): **Putih / Abu-abu Terang**.
- **Operator & Delimiter** (`=`, `+`, `-`, `*`, `/`, `>=`, `<=`, `==`, `:`): **Putih Tebal**.

#### ⚡ Fitur Auto-completion Pintar & Multi-line
1. **Dropdown Otomatis & Tab**: Menampilkan saran sintaks, kata kunci, fungsi bawaan, beserta deskripsinya saat mengetik.
2. **Auto-completion Variabel Dinamis**: Variabel baru yang kamu deklarasikan (misal `nil umur = .21`) langsung otomatis masuk ke daftar rekomendasi dropdown lengkap dengan tipe dan nilainya!
3. **Multi-line Editing**: Mengetik percabangan berakhiran titik dua `:` (seperti `umpama nilai >= .75:`) otomatis mengaktifkan baris baru dengan indentasi 4 spasi (`...   `). Tekan Enter pada baris kosong untuk mengeksekusi seluruh blok.
4. **Perintah Spesial**:
   - `bantuan` / `help`: Menampilkan panduan dan cheat sheet sintaks.
   - `variabel`: Menampilkan tabel seluruh variabel yang sedang aktif di memori beserta tipe datanya.
   - `keluar` / `exit`: Keluar dari REPL.

Contoh sesi REPL:
```text
  ____ ___   ____ _____ _   _  ___  ____  _____ 
 / ___/ _ \ / ___| ____| | | |/ _ \|  _ \| ____|
| |  | | | | |   |  _| | |_| | | | | | | |  _|  
| |__| |_| | |___| |___|  _  | |_| | |_| | |___ 
 \____\___/ \____|_____|_| |_|\___/|____/|_____|
  COCEHODE v1.0.1 - Interactive Colorful REPL
  Syntax Highlighting & Intelligent Autocomplete Active!
  Ketik 'bantuan' untuk panduan, 'variabel' untuk memori, 'keluar' untuk selesai.

COCEHODE > nil x = .50
COCEHODE > nil y = .25
COCEHODE > x + y
=> 75
COCEHODE > nil g = 100
COCEHODE > g
=> GhostValue(100)
COCEHODE > variabel
[+] DAFTAR VARIABEL AKTIF DALAM SESI REPL:
+-----------------------+-----------------------+--------------------------------------------+
| NAMA VARIABEL         | TIPE DATA             | NILAI AKTIF                                |
+-----------------------+-----------------------+--------------------------------------------+
| g                     | GhostValue            | GhostValue(100)                            |
| x                     | Integer (.XX)         | 50                                         |
| y                     | Integer (.XX)         | 25                                         |
+-----------------------+-----------------------+--------------------------------------------+
COCEHODE > keluar
Sampai jumpa!
```

### 5. Memasang Ekstensi Pewarnaan Sintaks di VS Code (`install-vscode`)

Untuk mendapatkan ikon pohon kelapa di file `.coce`, unduh `cocehode-lang-1.0.1.vsix` dari [GitHub Releases](https://github.com/PDA-ky/Cocehode/releases). Buka menu **Extensions** di VS Code, pilih **Install from VSIX…**, lalu buka file `.coce`. Jika tema ikonmu memakai ikon lain, pilih **Seti (Visual Studio Code)** lewat **Preferences: File Icon Theme**.

Agar seluruh file `.coce` yang dibuka di Visual Studio Code langsung berwarna indah secara otomatis, pasang ekstensi resmi Cocehode dengan sekali ketik:
```bash
cocehode install-vscode
```
Perintah ini otomatis menyalin paket ekstensi TextMate Grammar ke direktori ekstensi VS Code (`~/.vscode/extensions/cocehode-lang`). Cukup restart VS Code kamu dan file `.coce` akan langsung memiliki *syntax highlighting* penuh!

---

## 🛑 Humanized Error Handling (Pesan Eror Ramah Pemula)

Semua eror runtime, tipe data, tata bahasa, dan visual stylesheet disajikan dalam format Bahasa Indonesia yang rapi, informatif, dan mudah dipahami:

```text
============================================================
[EROR GAYA COCEHODE] Nilai Posisi Tidak Dikenal!
============================================================
Baris 2 di file 'halaman.coce':
   posisi(kanan-atas-bawah)
          ^^^^^^^^^^^^^^^^
Penyebab:
   Nilai posisi 'kanan-atas-bawah' tidak dikenali dalam sistem Cocohode.

Solusi:
   Gunakan salah satu dari posisi valid berikut:
   atas, tengah, bawah, kiri, kanan,
   atas-kiri, atas-kanan, bawah-kiri, bawah-kanan,
   tengah-kiri, tengah-kanan
============================================================
```

---

## 🧪 Pengembangan dan pengujian

Jika kamu mengembangkan Cocehode dari source, jalankan perintah ini dari folder repository yang sudah di-clone.

```bash
python -m pip install -e .
```

### Menjalankan Unit Tests

Seluruh pengujian dibangun dengan modul `unittest` standar tanpa dependensi eksternal:

```bash
python -m unittest discover tests -v
```

---

## 📄 Lisensi
Didistribusikan di bawah lisensi MIT.
