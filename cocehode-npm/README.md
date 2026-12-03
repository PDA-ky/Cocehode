# COCEHODE 🇮🇩

> **Bahasa Pemrograman Intuitif Berbasis Bahasa Indonesia Natural dengan Humanized Error, Leading-Dot Integers, dan Ghost Value.**

[![NPM Version](https://img.shields.io/npm/v/cocehode.svg?style=flat-square&color=cb3837)](https://www.npmjs.com/package/cocehode)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg?style=flat-square)](LICENSE)
[![Node.js Version](https://img.shields.io/badge/node-%3E%3D16.0.0-blue.svg?style=flat-square)](https://nodejs.org/)

---

## ⚡ Instalasi Global & Penggunaan Instan

### 1. Eksekusi Instan via `npx` (Tanpa Perlu Instalasi)
Kamu bisa langsung menjalankan file program `.coce` tanpa install apa pun:
```bash
npx cocehode run program.coce
```

### 2. Instalasi Global via NPM
Pasang secara global di komputermu agar perintah `cocehode` atau `coce` bisa dipanggil kapan saja:
```bash
npm install -g cocehode
```

Setelah terpasang, periksa versinya:
```bash
cocehode --version
# atau
coce -v
```

---

## 🎯 Perintah CLI Lengkap

| Perintah | Deskripsi |
| :--- | :--- |
| `cocehode run <file.coce>` | Menjalankan program `.coce` langsung di memori |
| `cocehode repl` | Membuka interactive REPL terminal penuh warna |
| `cocehode build <file.coce>` | Mengompilasi program ke JavaScript (`.js`) atau Python (`.py`) |
| `cocehode update` | Memperbarui paket Cocehode ke versi rilis terbaru di NPM |
| `cocehode install-vscode` | Memasang ekstensi pewarnaan sintaks ke VS Code lokal |

---

## 📖 Ringkasan Tata Bahasa & Sintaks

### 1. Deklarasi Variabel (`nil`)
```coce
nil nama = "Khayz"
nil ipk = 3.95
nil umur = .21
nil aktif = benar
```

### 2. Tipe Data Numerik Unik
- **Integer (Bilangan Bulat):** Ditulis dengan awalan titik (Leading Dot): `.12`, `.75`, `.0`, `.100`.
- **Float (Desimal):** Ditulis dengan titik desimal standar di tengah: `9.5`, `0.75`, `120.45`.
- **Ghost Value (Riset):** Angka polos tanpa titik: `75`, `12`. Memiliki identitas internal tersendiri sebelum di-cast via `bul()` atau `des()`.

### 3. Fungsi Bawaan (Built-in)
- `spill(...)` ➔ Mencetak output ke terminal (`console.log` / `print`).
- `masukkin("prompt")` ➔ Membaca input teks dari pengguna.
- `bul(...)` ➔ Cast ke bilangan bulat (*integer*).
- `des(...)` ➔ Cast ke bilangan desimal (*float*).
- `panjang(...)` ➔ Menghitung panjang string atau array (*length*).

### 4. Percabangan Kondisi
```coce
nil nama = masukkin("Siapa nama kamu: ")
nil nilai = bul(masukkin("Nilai ujian kamu: "))

umpama nilai >= .75:
    spill("Mantap " + nama + ", kamu lolos!")
namun kalau nilai >= .60:
    spill("Sedikit lagi " + nama + ", kamu harus remedial.")
selain itu:
    spill("Maaf " + nama + ", kamu belum berhasil.")
```

### 5. Perulangan & Fungsi
```coce
# Perulangan while
nil i = .1
selama i <= .5:
    spill("Iterasi ke-", i)
    i = i + .1

# Perulangan for
untuk item dalam ["Kopi", "Teh", "Susu"]:
    spill("Menu:", item)

# Definisi fungsi
fungsi tambah(a, b):
    kembalikan a + b

spill("Hasil 10 + 20 =", tambah(.10, .20))
```

---

## 🛑 Humanized Error Handling

Jika terjadi kesalahan input atau logika, pesan eror disajikan dalam Bahasa Indonesia yang ramah pemula, lengkap dengan nomor baris dan pointer:

```text
============================================================
⚠️  [EROR COCEHODE] Gagal Mengubah Tipe Data!
============================================================
Baris 2 di file 'program.coce':
   nil nilai = des(masukkin("Masukkan angka: "))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
Penyebab:
   Nilai 'kk' adalah teks biasa, bukan angka!
   Fungsi 'des()' hanya bisa menerima angka desimal (contoh: 9.5) atau angka bulat (.75).

Solusi:
   Pastikan input yang dimasukkan berupa angka yang valid.
============================================================
```

---

## 🎨 Pewarnaan Sintaks di Visual Studio Code

Cukup jalankan satu perintah:
```bash
cocehode install-vscode
```
Restart VS Code, dan seluruh file `.coce` kamu akan langsung berwarna!

---

## 🔄 Pembaruan Otomatis

Cocehode secara otomatis memberi tahu saat ada versi baru di NPM. Kamu bisa memperbaruinya kapan saja dengan mengetik:
```bash
cocehode update
```

---

## 📄 Lisensi
Didistribusikan di bawah lisensi MIT. Dibuat dengan dedikasi untuk edukasi komputasi Indonesia oleh **Khayz - Knexu Studio**.
