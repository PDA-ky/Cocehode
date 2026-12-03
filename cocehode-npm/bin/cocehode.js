#!/usr/bin/env node

/**
 * Cocehode Global CLI Executable for Node.js / NPM.
 */

const fs = require('fs');
const path = require('path');
const os = require('os');
const { Command } = require('commander');
const chalk = require('chalk');

const pkg = require('../package.json');
const {
  transpileSource,
  executeSource,
  startREPL,
  checkUpdate,
  runUpdate,
  formatHumanizedError
} = require('../src/index');

// Check for updates in the background
checkUpdate();

const program = new Command();

program
  .name('cocehode')
  .description('Bahasa Pemrograman Intuitif Berbasis Bahasa Indonesia dengan Humanized Error & Syntax Unik')
  .version(`Cocehode v${pkg.version}`, '-v, --version', 'Tampilkan versi Cocehode terkini');

/**
 * Resolve file path with:
 * 1. Absolute resolution & user home expansion.
 * 2. Auto-append .coce extension if needed.
 * 3. Humanized informative error if not found.
 */
function resolveCoceFile(filePath) {
  if (!filePath || !filePath.trim()) {
    return { path: null, error: 'Error: Nama file tidak boleh kosong.' };
  }

  let raw = filePath.trim();
  if (raw.startsWith('~')) {
    raw = path.join(os.homedir(), raw.slice(1));
  }
  const absPath = path.resolve(raw);

  // 1. Exact path
  if (fs.existsSync(absPath) && fs.statSync(absPath).isFile()) {
    return { path: absPath, error: null };
  }

  // 2. Check with .coce appended
  if (!absPath.endsWith('.coce')) {
    const withExt = absPath + '.coce';
    if (fs.existsSync(withExt) && fs.statSync(withExt).isFile()) {
      return { path: withExt, error: null };
    }
  }

  // 3. Informative error message
  const folderDir = path.dirname(absPath);
  const baseName = path.basename(absPath);
  const suggestedName = baseName.endsWith('.coce') ? baseName : baseName + '.coce';

  const errorMsg = [
    '============================================================',
    `❌ File '${baseName}' tidak ditemukan!`,
    '============================================================',
    'Dicari di lokasi:',
    `   ${folderDir}`,
    '',
    '💡 Tips:',
    '   1. Pastikan nama file dan foldernya sudah benar.',
    '   2. Buat file baru terlebih dahulu dengan perintah:',
    `      echo spill("Halo Dunia") > ${suggestedName}`,
    '============================================================'
  ].join('\n');

  return { path: null, error: errorMsg };
}

// Command: run
program
  .command('run <file>')
  .description('Jalankan file .coce langsung di memori dengan runtime Node.js')
  .action((file) => {
    const { path: resolvedPath, error } = resolveCoceFile(file);
    if (!resolvedPath) {
      console.error(chalk.red(error));
      process.exit(1);
    }

    let source = '';
    try {
      source = fs.readFileSync(resolvedPath, 'utf8');

      if (!source.trim()) {
        console.log(chalk.yellow(`[Info] File '${path.basename(resolvedPath)}' masih kosong. Tambahkan kode Cocehode (contoh: spill("Halo Dunia")) untuk melihat hasil eksekusi.`));
        process.exit(0);
      }

      executeSource(source);
    } catch (err) {
      console.error(formatHumanizedError(err, source, resolvedPath));
      process.exit(1);
    }
  });

// Command: build
program
  .command('build <file>')
  .description('Kompilasi file .coce menjadi file target JavaScript (.js) atau Python (.py)')
  .option('-o, --output <path>', 'Path file output hasil kompilasi')
  .action((file, options) => {
    const { path: resolvedPath, error } = resolveCoceFile(file);
    if (!resolvedPath) {
      console.error(chalk.red(error));
      process.exit(1);
    }

    let outPath = options.output;
    let target = 'js';

    if (!outPath) {
      const ext = path.extname(resolvedPath);
      outPath = resolvedPath.slice(0, -ext.length) + '.js';
    } else {
      outPath = path.resolve(outPath);
      if (outPath.endsWith('.py')) {
        target = 'python';
      }
    }

    let source = '';
    try {
      source = fs.readFileSync(resolvedPath, 'utf8');
      const compiled = transpileSource(source, { target, standalone: true });
      fs.writeFileSync(outPath, compiled, 'utf8');
      console.log(chalk.green.bold(`[Sukses] Berhasil dikompilasi: '${resolvedPath}' -> '${outPath}'`));
    } catch (err) {
      console.error(formatHumanizedError(err, source, resolvedPath));
      process.exit(1);
    }
  });

// Command: repl
program
  .command('repl')
  .description('Mulai sesi interaktif Cocehode REPL di terminal')
  .action(() => {
    startREPL();
  });

// Command: update
program
  .command('update')
  .description('Perbarui paket Cocehode ke versi rilis terbaru dari NPM registry')
  .action(() => {
    runUpdate();
  });

// Command: install-vscode
program
  .command('install-vscode')
  .description('Pasang ekstensi pewarnaan sintaks Cocehode (.coce) ke VS Code lokal')
  .action(() => {
    const srcDir = path.resolve(__dirname, '..', 'syntaxes');
    const grammarFile = path.join(srcDir, 'cocehode.tmLanguage.json');

    if (!fs.existsSync(grammarFile)) {
      console.error(chalk.red('[Eror] File TextMate grammar tidak ditemukan!'));
      process.exit(1);
    }

    const vscodeExtDir = path.join(os.homedir(), '.vscode', 'extensions', 'cocehode-lang');
    const targetSyntaxesDir = path.join(vscodeExtDir, 'syntaxes');

    try {
      fs.mkdirSync(targetSyntaxesDir, { recursive: true });

      // Copy package.json & language-configuration if present
      const pkgExt = {
        name: 'cocehode-lang',
        displayName: 'Cocehode Language Support',
        description: 'Syntax Highlighting & Language Support for Cocehode (.coce)',
        version: pkg.version,
        publisher: 'cocehode',
        engines: { vscode: '^1.60.0' },
        categories: ['Programming Languages'],
        contributes: {
          languages: [
            {
              id: 'cocehode',
              aliases: ['Cocehode', 'coce'],
              extensions: ['.coce'],
              configuration: './language-configuration.json'
            }
          ],
          grammars: [
            {
              language: 'cocehode',
              scopeName: 'source.coce',
              path: './syntaxes/cocehode.tmLanguage.json'
            }
          ]
        }
      };

      const langConfig = {
        comments: { lineComment: '#' },
        brackets: [['{', '}'], ['[', ']'], ['(', ')']],
        autoClosingPairs: [
          { open: '{', close: '}' },
          { open: '[', close: ']' },
          { open: '(', close: ')' },
          { open: '"', close: '"' },
          { open: "'", close: "'" }
        ]
      };

      fs.writeFileSync(path.join(vscodeExtDir, 'package.json'), JSON.stringify(pkgExt, null, 2), 'utf8');
      fs.writeFileSync(path.join(vscodeExtDir, 'language-configuration.json'), JSON.stringify(langConfig, null, 2), 'utf8');
      fs.copyFileSync(grammarFile, path.join(targetSyntaxesDir, 'cocehode.tmLanguage.json'));

      console.log(`
============================================================
✅ [SUKSES] Ekstensi VS Code Cocehode Berhasil Terpasang!
============================================================
Lokasi ekstensi:
   ${vscodeExtDir}

💡 Langkah Selanjutnya:
   1. Buka atau Restart aplikasi VS Code kamu.
   2. Buka file '.coce' apa saja.
   3. Sintaks Cocehode akan langsung berwarna indah secara otomatis!
============================================================
`);
    } catch (err) {
      console.error(chalk.red('[Eror Pemasangan] Gagal memasang ekstensi:'), err.message);
      process.exit(1);
    }
  });

// Default action with no arguments: start REPL
if (process.argv.length <= 2) {
  startREPL();
} else {
  program.parse(process.argv);
}
