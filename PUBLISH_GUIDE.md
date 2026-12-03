# 🚀 PANDUAN PUBLISH COCEHODE KE NPM (NPMJS.COM)

Panduan langkah-demi-langkah bagi **Bang Khayz** untuk mempublikasikan paket `cocehode` ke registri NPM global sehingga dapat diakses oleh developer di seluruh dunia via `npm install -g cocehode` atau `npx cocehode`.

---

## 📋 Prasyarat Sebelum Publish

1. Pastikan Anda sudah memiliki akun di [npmjs.com](https://www.npmjs.com/). Jika belum, daftar secara gratis.
2. Pastikan email akun NPM Anda sudah terverifikasi dan 2FA (Two-Factor Authentication) aktif (opsional namun sangat disarankan).

---

## 🛠️ Langkah-Langkah Publikasi

### Langkah 1: Masuk ke Folder NPM Package
Buka terminal dan arahkan ke folder paket:
```bash
cd cocehode-npm
```

### Langkah 2: Login ke Akun NPM
Jalankan perintah ini di terminal (hanya perlu dilakukan sekali di komputer Anda):
```bash
npm login
```
Masukkan:
- **Username NPM**
- **Password NPM**
- **Email**
- **Kode OTP (One-Time Password)** yang dikirim ke email atau authenticator app Anda.

Untuk memverifikasi bahwa login berhasil:
```bash
npm whoami
# Output akan menampilkan username NPM Anda
```

### Langkah 3: Uji Coba Paket Secara Lokal (Local Symlink)
Sebelum mengunggah ke internet, uji eksekusi lokal di komputer Anda:
```bash
npm link
```
Setelah dijalankan, perintah `cocehode` dan `coce` sudah langsung aktif di terminal global komputer Anda!
Uji beberapa perintah:
```bash
cocehode --version
cocehode run examples/01_halo.coce
cocehode run examples/02_cek_kelulusan.coce
```

*(Jika ingin mencabut link lokal nantinya, ketik: `npm unlink -g cocehode`)*

### Langkah 4: Publikasikan ke Registri NPM Global! 🌍
Ketik perintah berikut untuk mempublikasikan paket ke seluruh dunia:
```bash
npm publish --access public
```

🎉 **Selamat!** Paket Anda kini telah resmi online di:
`https://www.npmjs.com/package/cocehode`

Sekarang siapa pun di dunia dapat langsung menjalankannya tanpa install:
```bash
npx cocehode run program.coce
```
Atau menginstalnya secara permanen:
```bash
npm install -g cocehode
```

---

## 🔄 Alur Rilis Pembaruan (Update Versi Berikutnya)

Jika di masa mendatang Bang Khayz menambahkan fitur baru atau memperbaiki bug, ikuti alur cepat 3 langkah ini:

### 1. Masuk ke folder paket
```bash
cd cocehode-npm
```

### 2. Naikkan Versi (Semantic Versioning)
Gunakan salah satu perintah otomatis NPM:
- **Perbaikan Bug / Patch (v1.0.0 ➔ v1.0.1):**
  ```bash
  npm version patch
  ```
- **Fitur Baru / Minor (v1.0.0 ➔ v1.1.0):**
  ```bash
  npm version minor
  ```
- **Perubahan Besar / Breaking Changes (v1.0.0 ➔ v2.0.0):**
  ```bash
  npm version major
  ```

### 3. Publish Ulang
```bash
npm publish
```

Sistem `cocehode update` yang telah kita bangun akan otomatis mendeteksi rilis baru ini pada komputer seluruh pengguna di dunia dan menampilkan notifikasi update!

---

## 💡 Troubleshooting & Tips

- **Eror 403 `You do not have permission to publish "cocehode"`:**  
  Jika nama `cocehode` ternyata sudah diambil oleh orang lain di NPM, Anda bisa mengubah field `"name"` di `package.json` menjadi nama organisasi / scoped package, contoh:
  `"@khayz/cocehode"` atau `"cocehode-lang"`.
  Lalu publish dengan:
  `npm publish --access public`
- **File apa saja yang diunggah ke NPM?**  
  File konfigurasi `.npmignore` telah disiapkan agar hanya file penting (`bin/`, `src/`, `syntaxes/`, `examples/`, `package.json`, `README.md`) yang diunggah. Folder `node_modules` tidak akan ikut terunggah sehingga proses publish sangat cepat dan ringan.
