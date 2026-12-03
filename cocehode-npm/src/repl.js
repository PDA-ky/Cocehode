/**
 * Interactive Colorful REPL for Cocehode (Node.js edition).
 */

const readline = require('readline');
const chalk = require('chalk');
const vm = require('vm');
const pkg = require('../package.json');
const { Lexer } = require('./lexer');
const { Parser } = require('./parser');
const { Transpiler } = require('./transpiler');
const { getRuntimeContext, formatHumanizedError, GhostValue } = require('./runtime');

function showCheatSheet() {
  console.log(`
${chalk.cyan.bold('+=============================================================================+')}
${chalk.cyan.bold('|                   PANDUAN & CHEAT SHEET SINTAKS COCEHODE                    |')}
${chalk.cyan.bold('+=============================================================================+')}

  ${chalk.yellow.bold('[1] DEKLARASI VARIABEL:')}
     ${chalk.yellow('nil')} <nama> = <ekspresi>
     ${chalk.green('Contoh:')} nil nama = "Khayz"
             nil ipk = 3.95
             nil umur = .21

  ${chalk.magenta.bold('[2] TIPE DATA NUMERIK & NILAI UNIK:')}
     ${chalk.magenta('.<angka>')}           Integer Bulat (Leading Dot)  -> .75, .12, .0, .100
     ${chalk.yellow('<angka>.<angka>')}   Float Desimal (Middle Dot)   -> 9.5, 0.75, 120.45
     ${chalk.white.bold('<angka polos>')}     GhostValue (Riset Khusus)    -> 75, 12, 100

  ${chalk.cyan.bold('[3] FUNGSI BAWAAN (BUILT-IN):')}
     ${chalk.cyan('spill(...)')}             Mencetak output ke layar (console.log / print)
     ${chalk.cyan('masukkin("prompt")')}    Membaca input teks dari pengguna
     ${chalk.cyan('bul(val)')}              Cast ke bilangan bulat (int)
     ${chalk.cyan('des(val)')}              Cast ke desimal (float)
     ${chalk.cyan('panjang(koleksi)')}      Menghitung panjang string/array (len)

  ${chalk.yellow.bold('[4] STRUKTUR PERCABANGAN (KONDISI):')}
     ${chalk.yellow('umpama')} <kondisi>:
         spill("kondisi terpenuhi")
     ${chalk.yellow('namun kalau')} <kondisi>:
         spill("kondisi alternatif")
     ${chalk.yellow('selain itu')}:
         spill("kondisi default")

  ${chalk.green.bold('[5] PERULANGAN & FUNGSI:')}
     ${chalk.yellow('selama')} <kondisi>:            -> Perulangan while
     ${chalk.yellow('untuk')} i ${chalk.yellow('dalam')} [.1, .2, .3]:  -> Perulangan for
     ${chalk.yellow('fungsi')} tambah(a, b):         -> Definisi fungsi
         ${chalk.yellow('kembalikan')} a + b          -> Return value

  ${chalk.white.bold('[6] PERINTAH REPL KHUSUS:')}
     ${chalk.white.bold('variabel')}                       Lihat semua variabel aktif dalam memori
     ${chalk.white.bold('bantuan')} (atau ${chalk.white.bold('help')})           Tampilkan panduan cheat sheet ini
     ${chalk.white.bold('keluar')} (atau ${chalk.white.bold('exit')})            Keluar dari interactive REPL
`);
}

function showActiveVariables(context) {
  const ignored = new Set(['GhostValue', 'spill', 'masukkin', 'bul', 'des', 'panjang', '_']);
  const varsList = [];

  for (const [k, v] of Object.entries(context)) {
    if (k.startsWith('_') || ignored.has(k)) continue;
    let typeLabel = typeof v;
    if (v instanceof GhostValue) {
      typeLabel = 'GhostValue';
    } else if (typeof v === 'number') {
      typeLabel = Number.isInteger(v) ? 'Integer (.XX)' : 'Float (Desimal)';
    } else if (typeof v === 'string') {
      typeLabel = 'String (Teks)';
    } else if (typeof v === 'boolean') {
      typeLabel = 'Boolean';
    }
    varsList.push({ name: k, type: typeLabel, value: String(v) });
  }

  if (varsList.length === 0) {
    console.log(`\n${chalk.cyan('[Info]')} Belum ada variabel dalam memori. Ketik ${chalk.bold('nil <nama> = <nilai>')} untuk membuat variabel.\n`);
    return;
  }

  console.log(`\n${chalk.cyan.bold('[+] DAFTAR VARIABEL AKTIF DALAM SESI REPL:')}`);
  console.log('+-----------------------+-----------------------+--------------------------------------------+');
  console.log('| NAMA VARIABEL         | TIPE DATA             | NILAI AKTIF                                |');
  console.log('+-----------------------+-----------------------+--------------------------------------------+');
  for (const item of varsList) {
    const n = item.name.padEnd(21).slice(0, 21);
    const t = item.type.padEnd(21).slice(0, 21);
    const val = item.value.padEnd(42).slice(0, 42);
    console.log(`| ${n} | ${t} | ${val} |`);
  }
  console.log('+-----------------------+-----------------------+--------------------------------------------+\n');
}

function startREPL() {
  const banner = `
  ${chalk.cyan('____')} ${chalk.cyan('___')}   ${chalk.cyan('____')} ${chalk.cyan('_____')} ${chalk.cyan('_')}   ${chalk.cyan('_')}  ${chalk.cyan('___')}  ${chalk.cyan('____')}  ${chalk.cyan('_____')} 
 ${chalk.cyan('/ ___/ _ \\ / ___| ____| | | |/ _ \\|  _ \\| ____|')}
${chalk.cyan('| |  | | | | |   |  _| | |_| | | | | | | |  _|')}  
${chalk.cyan('| |__| |_| | |___| |___|  _  | |_| | |_| | |___')} 
 ${chalk.cyan('\\____\\___/ \\____|_____|_| |_|\\___/|____/|_____|')}
  ${chalk.bold('COCEHODE')} v${pkg.version} - ${chalk.green('Interactive NPM REPL')}
  Ketik '${chalk.yellow('bantuan')}' untuk panduan, '${chalk.yellow('variabel')}' untuk memori, '${chalk.yellow('keluar')}' untuk selesai.
`;
  console.log(banner);

  const context = {
    ...getRuntimeContext(),
    _ : null
  };
  vm.createContext(context);

  const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout,
    prompt: chalk.cyan.bold('COCEHODE ') + chalk.yellow.bold('> ')
  });

  let multilineBuffer = [];

  rl.prompt();

  rl.on('line', (line) => {
    const raw = line;
    const trimmed = raw.trim();

    // Check special commands when not in multiline mode
    if (multilineBuffer.length === 0) {
      if (trimmed === 'keluar' || trimmed === 'keluar()' || trimmed === 'exit' || trimmed === 'exit()') {
        console.log(chalk.green('Sampai jumpa!'));
        process.exit(0);
      }
      if (trimmed === 'bantuan' || trimmed === 'bantuan()' || trimmed === 'help' || trimmed === 'help()') {
        showCheatSheet();
        rl.prompt();
        return;
      }
      if (trimmed === 'variabel' || trimmed === 'variabel()') {
        showActiveVariables(context);
        rl.prompt();
        return;
      }
    }

    // Check multiline continuation
    if (trimmed.endsWith(':') || multilineBuffer.length > 0) {
      if (trimmed === '' && multilineBuffer.length > 0 && multilineBuffer[multilineBuffer.length - 1].trim() === '') {
        // Double enter finishes block
        const fullCode = multilineBuffer.join('\n');
        multilineBuffer = [];
        executeCode(fullCode, context);
        rl.setPrompt(chalk.cyan.bold('COCEHODE ') + chalk.yellow.bold('> '));
        rl.prompt();
        return;
      }

      multilineBuffer.push(raw);
      if (trimmed === '' && multilineBuffer.length > 1) {
        // Empty line submits block
        const fullCode = multilineBuffer.join('\n');
        multilineBuffer = [];
        executeCode(fullCode, context);
        rl.setPrompt(chalk.cyan.bold('COCEHODE ') + chalk.yellow.bold('> '));
        rl.prompt();
        return;
      }

      rl.setPrompt(chalk.gray('...   '));
      rl.prompt();
      return;
    }

    if (!trimmed) {
      rl.prompt();
      return;
    }

    executeCode(trimmed, context);
    rl.prompt();
  });

  rl.on('close', () => {
    console.log(chalk.green('\nSampai jumpa!'));
    process.exit(0);
  });
}

function executeCode(code, context) {
  try {
    const lexer = new Lexer(code);
    const tokens = lexer.tokenize();
    const parser = new Parser(tokens);

    // Try evaluating as an expression first
    try {
      const exprAst = parser.parseExpression();
      parser.skipNewlines();
      if (parser.check('EOF')) {
        const transpiler = new Transpiler({ target: 'js' });
        const jsExpr = transpiler.visitJS(exprAst);
        const res = vm.runInContext(jsExpr, context);
        if (res !== undefined) {
          context._ = res;
          console.log(chalk.cyan('=>'), res instanceof GhostValue ? res.toString() : res);
        }
        return;
      }
    } catch (e) {
      // Fallback to full statement program
    }

    const ast = new Parser(new Lexer(code).tokenize()).parse();
    const transpiler = new Transpiler({ target: 'js' });
    const jsCode = transpiler.transpile(ast);
    vm.runInContext(jsCode, context);
  } catch (err) {
    console.log(formatHumanizedError(err, code, '<repl>'));
  }
}

module.exports = {
  startREPL
};
