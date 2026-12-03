/**
 * Cocehode Runtime Engine & Humanized Error Formatter for Node.js.
 */

const fs = require('fs');
const path = require('path');

class GhostValue {
  constructor(raw) {
    if (raw instanceof GhostValue) {
      this.value = raw.value;
    } else if (typeof raw === 'string') {
      const parsedInt = parseInt(raw, 10);
      this.value = isNaN(parsedInt) ? parseFloat(raw) : parsedInt;
    } else {
      this.value = raw;
    }
    this.isGhost = true;
  }

  valueOf() {
    return this.value;
  }

  toString() {
    return `GhostValue(${this.value})`;
  }

  [Symbol.for('nodejs.util.inspect.custom')]() {
    return `GhostValue(${this.value})`;
  }
}

class CocehodeRuntimeError extends Error {
  constructor(title, message, solution, line = 0, column = 0) {
    super(message);
    this.name = 'CocehodeRuntimeError';
    this.title = title;
    this.solution = solution;
    this.line = line;
    this.column = column;
  }
}

function spill(...args) {
  // Map arguments so GhostValues and primitives display nicely
  const mapped = args.map(arg => {
    if (arg instanceof GhostValue) {
      return `GhostValue(${arg.value})`;
    }
    return arg;
  });
  console.log(...mapped);
}

function masukkin(promptText = '') {
  if (promptText) {
    process.stdout.write(promptText);
  }
  const buf = Buffer.alloc(1);
  let str = '';
  while (true) {
    try {
      const bytesRead = fs.readSync(0, buf, 0, 1, null);
      if (bytesRead === 0) break;
      const ch = buf.toString('utf8');
      if (ch === '\n') break;
      if (ch !== '\r') str += ch;
    } catch (e) {
      break;
    }
  }
  return str;
}

function bul(val) {
  if (val instanceof GhostValue) {
    return parseInt(val.value, 10);
  }
  if (typeof val === 'number') {
    return Math.trunc(val);
  }
  if (typeof val === 'string') {
    const trimmed = val.trim();
    const num = Number(trimmed);
    if (!isNaN(num) && trimmed !== '') {
      return Math.trunc(num);
    }
  }
  throw new CocehodeRuntimeError(
    'Gagal Mengubah Tipe Data!',
    `Nilai '${val}' adalah teks biasa, bukan angka!\n   Fungsi 'bul()' hanya bisa menerima angka bulat (contoh: .75 atau 75).`,
    "Pastikan input yang dimasukkan ke 'bul()' berupa angka yang valid."
  );
}

function des(val) {
  if (val instanceof GhostValue) {
    return parseFloat(val.value);
  }
  if (typeof val === 'number') {
    return val;
  }
  if (typeof val === 'string') {
    const trimmed = val.trim();
    const num = Number(trimmed);
    if (!isNaN(num) && trimmed !== '') {
      return num;
    }
  }
  throw new CocehodeRuntimeError(
    'Gagal Mengubah Tipe Data!',
    `Nilai '${val}' adalah teks biasa, bukan angka!\n   Fungsi 'des()' hanya bisa menerima angka desimal (contoh: 9.5) atau angka bulat (.75).`,
    "Pastikan input yang dimasukkan ke 'des()' berupa angka yang valid."
  );
}

function panjang(val) {
  if (val === null || val === undefined) return 0;
  if (typeof val === 'string' || Array.isArray(val)) {
    return val.length;
  }
  if (typeof val === 'object') {
    return Object.keys(val).length;
  }
  return String(val).length;
}

function formatHumanizedError(err, sourceCode = '', filePath = '') {
  const fileName = filePath ? path.basename(filePath) : 'skrip.coce';
  let lineNo = err.line || 0;
  let title = err.title || 'Terjadi Eror Pada Program!';
  let cause = err.message || String(err);
  let solution = err.solution || 'Periksa kembali sintaks dan nilai pada baris terkait.';

  // Attempt to parse line number from stack if not explicitly provided
  if (!lineNo && err.stack) {
    const match = err.stack.match(/<anonymous>:(\d+):(\d+)/) || err.stack.match(/:(\d+):(\d+)/);
    if (match) {
      lineNo = parseInt(match[1], 10);
    }
  }

  // Handle standard JS errors
  if (err instanceof ReferenceError) {
    title = 'Variabel Belum Dibuat!';
    const varMatch = err.message.match(/(\w+) is not defined/);
    const varName = varMatch ? varMatch[1] : 'yang dipanggil';
    cause = `Variabel '${varName}' belum pernah dideklarasikan!`;
    solution = `Gunakan 'nil ${varName} = ...' terlebih dahulu sebelum memanggil atau menggunakannya.`;
  } else if (err.message && err.message.includes('division by zero')) {
    title = 'Pembagian dengan Nol!';
    cause = 'Angka tidak bisa dibagi dengan nol (.0 atau 0)!';
    solution = "Pastikan nilai pembagi (angka setelah tanda '/') tidak bernilai nol.";
  } else if (err instanceof TypeError && !err.title) {
    title = 'Tipe Data Tidak Cocok!';
    cause = `Operasi tidak dapat dilakukan pada tipe data yang berbeda (${err.message}).`;
    solution = "Gunakan 'spill(a, b)' dengan tanda koma atau pastikan tipe data sesuai.";
  } else if (err.name === 'LexerError' || err.name === 'ParserError') {
    if (err.message && err.message.toLowerCase().includes('indent')) {
      title = 'Kesalahan Indentasi!';
      cause = "Blok kode di bawah 'umpama:', 'namun kalau:', 'selain itu:', atau 'fungsi:' harus menjorok 4 spasi ke dalam!";
      solution = 'Gunakan 4 spasi yang konsisten di awal setiap baris dalam blok kode.';
    } else {
      title = 'Kesalahan Tata Bahasa (Sintaks)!';
      cause = err.rawMessage || err.message;
      solution = "Periksa kembali kata kunci, penutup tanda kurung '()', atau titik dua ':'.";
    }
  }

  let codeSnippet = '';
  let pointer = '';
  if (sourceCode && lineNo > 0) {
    const lines = sourceCode.split('\n');
    if (lineNo <= lines.length) {
      const rawLine = lines[lineNo - 1];
      const leadingSpaces = rawLine.length - rawLine.trimStart().length;
      codeSnippet = `   ${rawLine}`;
      pointer = ' '.repeat(leadingSpaces + 3) + '^'.repeat(Math.max(rawLine.trim().length, 1));
    }
  }

  const output = [
    '============================================================',
    `⚠️  [EROR COCEHODE] ${title}`,
    '============================================================',
    lineNo > 0 ? `Baris ${lineNo} di file '${fileName}':` : `Di file '${fileName}':`
  ];

  if (codeSnippet) output.push(codeSnippet);
  if (pointer) output.push(pointer);

  output.push(
    'Penyebab:',
    `   ${cause}`,
    '',
    'Solusi:',
    `   ${solution}`,
    '============================================================'
  );

  return output.join('\n');
}

function getRuntimeContext() {
  return {
    GhostValue,
    spill,
    masukkin,
    bul,
    des,
    panjang
  };
}

module.exports = {
  GhostValue,
  spill,
  masukkin,
  bul,
  des,
  panjang,
  formatHumanizedError,
  getRuntimeContext,
  CocehodeRuntimeError
};
