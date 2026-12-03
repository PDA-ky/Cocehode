/**
 * Cocehode Core Library Entrypoint for Node.js.
 */

const vm = require('vm');
const { Lexer, LexerError, TokenType } = require('./lexer');
const { Parser, ParserError } = require('./parser');
const { Transpiler } = require('./transpiler');
const {
  GhostValue,
  spill,
  masukkin,
  bul,
  des,
  panjang,
  getRuntimeContext,
  formatHumanizedError,
  CocehodeRuntimeError
} = require('./runtime');
const { startREPL } = require('./repl');
const { checkUpdate, runUpdate } = require('./updater');

/**
 * Transpile Cocehode source code to target language (JavaScript or Python).
 */
function transpileSource(sourceCode, options = { target: 'js' }) {
  const tokens = new Lexer(sourceCode).tokenize();
  const ast = new Parser(tokens).parse();
  const transpiler = new Transpiler(options);
  return transpiler.transpile(ast);
}

/**
 * Execute Cocehode source code directly in memory.
 */
function executeSource(sourceCode, customContext = {}) {
  const jsCode = transpileSource(sourceCode, { target: 'js' });
  const context = {
    ...getRuntimeContext(),
    ...customContext
  };
  vm.createContext(context);
  vm.runInContext(jsCode, context);
  return context;
}

module.exports = {
  Lexer,
  LexerError,
  TokenType,
  Parser,
  ParserError,
  Transpiler,
  GhostValue,
  spill,
  masukkin,
  bul,
  des,
  panjang,
  getRuntimeContext,
  formatHumanizedError,
  CocehodeRuntimeError,
  transpileSource,
  executeSource,
  startREPL,
  checkUpdate,
  runUpdate
};
