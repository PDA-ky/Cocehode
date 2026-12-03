/**
 * Cocehode Lexer (Scanner / Tokenizer) for Node.js.
 */

class LexerError extends Error {
  constructor(message, line, column) {
    super(`[LexerError] Baris ${line}, Kolom ${column}: ${message}`);
    this.name = 'LexerError';
    this.line = line;
    this.column = column;
    this.rawMessage = message;
  }
}

const TokenType = {
  // Keywords
  KEYWORD_NIL: 'KEYWORD_NIL',
  KEYWORD_UMPAMA: 'KEYWORD_UMPAMA',
  KEYWORD_NAMUN_KALAU: 'KEYWORD_NAMUN_KALAU',
  KEYWORD_SELAIN_ITU: 'KEYWORD_SELAIN_ITU',
  KEYWORD_DAN: 'KEYWORD_DAN',
  KEYWORD_ATAU: 'KEYWORD_ATAU',
  KEYWORD_BUKAN: 'KEYWORD_BUKAN',
  KEYWORD_BENAR: 'KEYWORD_BENAR',
  KEYWORD_SALAH: 'KEYWORD_SALAH',
  KEYWORD_KOSONG: 'KEYWORD_KOSONG',

  // Builtins
  KEYWORD_SPILL: 'KEYWORD_SPILL',
  KEYWORD_MASUKKIN: 'KEYWORD_MASUKKIN',
  KEYWORD_BUL: 'KEYWORD_BUL',
  KEYWORD_DES: 'KEYWORD_DES',
  KEYWORD_PANJANG: 'KEYWORD_PANJANG',

  // Loops & Functions
  KEYWORD_SELAMA: 'KEYWORD_SELAMA',
  KEYWORD_UNTUK: 'KEYWORD_UNTUK',
  KEYWORD_DALAM: 'KEYWORD_DALAM',
  KEYWORD_FUNGSI: 'KEYWORD_FUNGSI',
  KEYWORD_KEMBALIKAN: 'KEYWORD_KEMBALIKAN',
  KEYWORD_BERHENTI: 'KEYWORD_BERHENTI',
  KEYWORD_LANJUT: 'KEYWORD_LANJUT',

  // Literals
  INTEGER_LITERAL: 'INTEGER_LITERAL', // .75
  FLOAT_LITERAL: 'FLOAT_LITERAL',     // 9.5
  GHOST_VALUE: 'GHOST_VALUE',         // 75
  STRING_LITERAL: 'STRING_LITERAL',   // "text"
  IDENTIFIER: 'IDENTIFIER',

  // Operators
  ASSIGN: 'ASSIGN',       // =
  PLUS: 'PLUS',           // +
  MINUS: 'MINUS',         // -
  STAR: 'STAR',           // *
  SLASH: 'SLASH',         // /
  PERCENT: 'PERCENT',     // %

  // Comparisons
  EQ: 'EQ',               // ==
  NEQ: 'NEQ',             // !=
  LT: 'LT',               // <
  GT: 'GT',               // >
  LTE: 'LTE',             // <=
  GTE: 'GTE',             // >=

  // Delimiters
  LPAREN: 'LPAREN',       // (
  RPAREN: 'RPAREN',       // )
  LBRACKET: 'LBRACKET',   // [
  RBRACKET: 'RBRACKET',   // ]
  COMMA: 'COMMA',         // ,
  COLON: 'COLON',         // :
  DOT: 'DOT',             // .

  // Structure
  NEWLINE: 'NEWLINE',
  INDENT: 'INDENT',
  DEDENT: 'DEDENT',
  EOF: 'EOF'
};

const KEYWORDS_MAP = {
  nil: TokenType.KEYWORD_NIL,
  umpama: TokenType.KEYWORD_UMPAMA,
  dan: TokenType.KEYWORD_DAN,
  atau: TokenType.KEYWORD_ATAU,
  bukan: TokenType.KEYWORD_BUKAN,
  benar: TokenType.KEYWORD_BENAR,
  salah: TokenType.KEYWORD_SALAH,
  kosong: TokenType.KEYWORD_KOSONG,
  spill: TokenType.KEYWORD_SPILL,
  masukkin: TokenType.KEYWORD_MASUKKIN,
  bul: TokenType.KEYWORD_BUL,
  des: TokenType.KEYWORD_DES,
  panjang: TokenType.KEYWORD_PANJANG,
  selama: TokenType.KEYWORD_SELAMA,
  untuk: TokenType.KEYWORD_UNTUK,
  dalam: TokenType.KEYWORD_DALAM,
  fungsi: TokenType.KEYWORD_FUNGSI,
  kembalikan: TokenType.KEYWORD_KEMBALIKAN,
  berhenti: TokenType.KEYWORD_BERHENTI,
  lanjut: TokenType.KEYWORD_LANJUT,
};

class Lexer {
  constructor(source) {
    this.source = source || '';
    this.length = this.source.length;
    this.pos = 0;
    this.line = 1;
    this.col = 1;
    this.tokens = [];
    this.indentStack = [0];
    this.atLineStart = true;
  }

  peek(offset = 0) {
    const idx = this.pos + offset;
    return idx < this.length ? this.source[idx] : '\0';
  }

  advance() {
    if (this.pos >= this.length) return '\0';
    const ch = this.source[this.pos++];
    if (ch === '\n') {
      this.line++;
      this.col = 1;
    } else {
      this.col++;
    }
    return ch;
  }

  tokenize() {
    this.tokens = [];
    this.pos = 0;
    this.line = 1;
    this.col = 1;
    this.indentStack = [0];
    this.atLineStart = true;

    while (this.pos < this.length) {
      if (this.atLineStart) {
        this.handleIndentation();
        if (this.pos >= this.length) break;
      }

      const ch = this.peek();

      // Skip horizontal whitespace
      if (ch === ' ' || ch === '\t' || ch === '\r') {
        this.advance();
        continue;
      }

      // Comments: # or //
      if (ch === '#' || (ch === '/' && this.peek(1) === '/')) {
        this.skipComment();
        continue;
      }

      // Newlines
      if (ch === '\n') {
        const lineNum = this.line;
        const colNum = this.col;
        this.advance();
        if (this.tokens.length > 0) {
          const lastType = this.tokens[this.tokens.length - 1].type;
          if (lastType !== TokenType.NEWLINE && lastType !== TokenType.INDENT) {
            this.tokens.push({ type: TokenType.NEWLINE, value: '\n', line: lineNum, col: colNum, raw: '\n' });
          }
        }
        this.atLineStart = true;
        continue;
      }

      // 1. Explicit Leading Dot Integer: .<digits> e.g. .75, .0, .100
      if (ch === '.' && /\d/.test(this.peek(1))) {
        this.tokenizeLeadingDotInteger();
        continue;
      }

      // 2. Digits: Float <digits>.<digits> or Ghost Value bare <digits>
      if (/\d/.test(ch)) {
        this.tokenizeNumber();
        continue;
      }

      // 3. Strings
      if (ch === '"' || ch === "'") {
        this.tokenizeString();
        continue;
      }

      // 4. Identifiers & Keywords
      if (/[a-zA-Z_]/.test(ch)) {
        this.tokenizeIdentifierOrKeyword();
        continue;
      }

      // 5. Operators and Delimiters
      this.tokenizeOperatorOrDelimiter();
    }

    // Trailing newline & dedents
    if (this.tokens.length > 0) {
      const lastType = this.tokens[this.tokens.length - 1].type;
      if (lastType !== TokenType.NEWLINE && lastType !== TokenType.DEDENT) {
        this.tokens.push({ type: TokenType.NEWLINE, value: '\n', line: this.line, col: this.col, raw: '\n' });
      }
    }

    while (this.indentStack.length > 1) {
      this.indentStack.pop();
      this.tokens.push({ type: TokenType.DEDENT, value: 0, line: this.line, col: this.col, raw: '' });
    }

    this.tokens.push({ type: TokenType.EOF, value: null, line: this.line, col: this.col, raw: '' });
    return this.tokens;
  }

  handleIndentation() {
    let indent = 0;
    const startLine = this.line;
    const startCol = this.col;

    while (this.pos < this.length) {
      const ch = this.peek();
      if (ch === ' ') {
        indent += 1;
        this.advance();
      } else if (ch === '\t') {
        indent += 4;
        this.advance();
      } else {
        break;
      }
    }

    const ch = this.peek();
    if (ch === '\r' || ch === '\n' || ch === '#' || (ch === '/' && this.peek(1) === '/')) {
      this.atLineStart = ch === '\n';
      return;
    }

    if (this.pos >= this.length) return;

    const currentIndent = this.indentStack[this.indentStack.length - 1];
    if (indent > currentIndent) {
      this.indentStack.push(indent);
      this.tokens.push({ type: TokenType.INDENT, value: indent, line: startLine, col: startCol, raw: ' '.repeat(indent) });
    } else if (indent < currentIndent) {
      while (this.indentStack.length > 1 && indent < this.indentStack[this.indentStack.length - 1]) {
        this.indentStack.pop();
        this.tokens.push({ type: TokenType.DEDENT, value: indent, line: startLine, col: startCol, raw: '' });
      }
      if (indent !== this.indentStack[this.indentStack.length - 1]) {
        throw new LexerError(`Indentasi tidak konsisten (${indent} spasi)`, startLine, startCol);
      }
    }

    this.atLineStart = false;
  }

  skipComment() {
    while (this.pos < this.length && this.peek() !== '\n') {
      this.advance();
    }
  }

  tokenizeLeadingDotInteger() {
    const lineNum = this.line;
    const colNum = this.col;
    let raw = this.advance(); // consume '.'
    let digits = '';

    while (this.pos < this.length && /\d/.test(this.peek())) {
      const d = this.advance();
      digits += d;
      raw += d;
    }

    if (this.peek() === '.') {
      throw new LexerError(`Format angka tidak valid dengan banyak titik: ${raw}.`, lineNum, colNum);
    }

    const val = parseInt(digits, 10);
    this.tokens.push({ type: TokenType.INTEGER_LITERAL, value: val, line: lineNum, col: colNum, raw });
  }

  tokenizeNumber() {
    const lineNum = this.line;
    const colNum = this.col;
    let digits = '';

    while (this.pos < this.length && /\d/.test(this.peek())) {
      digits += this.advance();
    }

    // Check if middle-dot float: <digits>.<digits>
    if (this.peek() === '.' && /\d/.test(this.peek(1))) {
      let raw = digits + this.advance(); // consume '.'
      let frac = '';
      while (this.pos < this.length && /\d/.test(this.peek())) {
        const d = this.advance();
        frac += d;
        raw += d;
      }
      if (this.peek() === '.') {
        throw new LexerError(`Format angka desimal tidak valid dengan banyak titik: ${raw}.`, lineNum, colNum);
      }
      const val = parseFloat(raw);
      this.tokens.push({ type: TokenType.FLOAT_LITERAL, value: val, line: lineNum, col: colNum, raw });
    } else {
      // Bare number without dot -> GhostValue
      const val = parseInt(digits, 10);
      this.tokens.push({ type: TokenType.GHOST_VALUE, value: val, line: lineNum, col: colNum, raw: digits });
    }
  }

  tokenizeString() {
    const quote = this.advance();
    const lineNum = this.line;
    const colNum = this.col;
    let content = '';
    let raw = quote;

    while (this.pos < this.length) {
      const ch = this.peek();
      if (ch === quote) {
        this.advance();
        raw += quote;
        this.tokens.push({ type: TokenType.STRING_LITERAL, value: content, line: lineNum, col: colNum, raw });
        return;
      }
      if (ch === '\n') {
        throw new LexerError('Tanda petik string belum ditutup sebelum akhir baris', lineNum, colNum);
      }
      if (ch === '\\') {
        this.advance();
        raw += '\\';
        const esc = this.advance();
        raw += esc;
        if (esc === 'n') content += '\n';
        else if (esc === 't') content += '\t';
        else if (esc === 'r') content += '\r';
        else if (esc === '\\') content += '\\';
        else if (esc === quote) content += quote;
        else content += esc;
      } else {
        const adv = this.advance();
        content += adv;
        raw += adv;
      }
    }

    throw new LexerError('Tanda petik string belum ditutup hingga akhir file', lineNum, colNum);
  }

  tokenizeIdentifierOrKeyword() {
    const lineNum = this.line;
    const colNum = this.col;
    let word = '';

    while (this.pos < this.length && /[a-zA-Z0-9_]/.test(this.peek())) {
      word += this.advance();
    }

    // Multi-word keyword check: "namun kalau"
    if (word === 'namun') {
      const savePos = this.pos;
      const saveLine = this.line;
      const saveCol = this.col;
      let spaces = '';
      while (this.pos < this.length && (this.peek() === ' ' || this.peek() === '\t')) {
        spaces += this.advance();
      }
      let nextWord = '';
      while (this.pos < this.length && /[a-zA-Z0-9_]/.test(this.peek())) {
        nextWord += this.advance();
      }
      if (nextWord === 'kalau') {
        this.tokens.push({
          type: TokenType.KEYWORD_NAMUN_KALAU,
          value: 'namun kalau',
          line: lineNum,
          col: colNum,
          raw: `${word}${spaces}${nextWord}`
        });
        return;
      }
      this.pos = savePos;
      this.line = saveLine;
      this.col = saveCol;
    }

    // Multi-word keyword check: "selain itu"
    if (word === 'selain') {
      const savePos = this.pos;
      const saveLine = this.line;
      const saveCol = this.col;
      let spaces = '';
      while (this.pos < this.length && (this.peek() === ' ' || this.peek() === '\t')) {
        spaces += this.advance();
      }
      let nextWord = '';
      while (this.pos < this.length && /[a-zA-Z0-9_]/.test(this.peek())) {
        nextWord += this.advance();
      }
      if (nextWord === 'itu') {
        this.tokens.push({
          type: TokenType.KEYWORD_SELAIN_ITU,
          value: 'selain itu',
          line: lineNum,
          col: colNum,
          raw: `${word}${spaces}${nextWord}`
        });
        return;
      }
      this.pos = savePos;
      this.line = saveLine;
      this.col = saveCol;
    }

    if (KEYWORDS_MAP[word]) {
      this.tokens.push({ type: KEYWORDS_MAP[word], value: word, line: lineNum, col: colNum, raw: word });
    } else {
      this.tokens.push({ type: TokenType.IDENTIFIER, value: word, line: lineNum, col: colNum, raw: word });
    }
  }

  tokenizeOperatorOrDelimiter() {
    const lineNum = this.line;
    const colNum = this.col;
    const ch = this.advance();

    if (ch === '=') {
      if (this.peek() === '=') {
        this.advance();
        this.tokens.push({ type: TokenType.EQ, value: '==', line: lineNum, col: colNum, raw: '==' });
      } else {
        this.tokens.push({ type: TokenType.ASSIGN, value: '=', line: lineNum, col: colNum, raw: '=' });
      }
    } else if (ch === '!') {
      if (this.peek() === '=') {
        this.advance();
        this.tokens.push({ type: TokenType.NEQ, value: '!=', line: lineNum, col: colNum, raw: '!=' });
      } else {
        throw new LexerError("Karakter '!' tidak diharapkan (apakah maksud Anda '!=')?", lineNum, colNum);
      }
    } else if (ch === '<') {
      if (this.peek() === '=') {
        this.advance();
        this.tokens.push({ type: TokenType.LTE, value: '<=', line: lineNum, col: colNum, raw: '<=' });
      } else {
        this.tokens.push({ type: TokenType.LT, value: '<', line: lineNum, col: colNum, raw: '<' });
      }
    } else if (ch === '>') {
      if (this.peek() === '=') {
        this.advance();
        this.tokens.push({ type: TokenType.GTE, value: '>=', line: lineNum, col: colNum, raw: '>=' });
      } else {
        this.tokens.push({ type: TokenType.GT, value: '>', line: lineNum, col: colNum, raw: '>' });
      }
    } else if (ch === '+') {
      this.tokens.push({ type: TokenType.PLUS, value: '+', line: lineNum, col: colNum, raw: '+' });
    } else if (ch === '-') {
      this.tokens.push({ type: TokenType.MINUS, value: '-', line: lineNum, col: colNum, raw: '-' });
    } else if (ch === '*') {
      this.tokens.push({ type: TokenType.STAR, value: '*', line: lineNum, col: colNum, raw: '*' });
    } else if (ch === '/') {
      this.tokens.push({ type: TokenType.SLASH, value: '/', line: lineNum, col: colNum, raw: '/' });
    } else if (ch === '%') {
      this.tokens.push({ type: TokenType.PERCENT, value: '%', line: lineNum, col: colNum, raw: '%' });
    } else if (ch === '(') {
      this.tokens.push({ type: TokenType.LPAREN, value: '(', line: lineNum, col: colNum, raw: '(' });
    } else if (ch === ')') {
      this.tokens.push({ type: TokenType.RPAREN, value: ')', line: lineNum, col: colNum, raw: ')' });
    } else if (ch === '[') {
      this.tokens.push({ type: TokenType.LBRACKET, value: '[', line: lineNum, col: colNum, raw: '[' });
    } else if (ch === ']') {
      this.tokens.push({ type: TokenType.RBRACKET, value: ']', line: lineNum, col: colNum, raw: ']' });
    } else if (ch === ',') {
      this.tokens.push({ type: TokenType.COMMA, value: ',', line: lineNum, col: colNum, raw: ',' });
    } else if (ch === ':') {
      this.tokens.push({ type: TokenType.COLON, value: ':', line: lineNum, col: colNum, raw: ':' });
    } else if (ch === '.') {
      this.tokens.push({ type: TokenType.DOT, value: '.', line: lineNum, col: colNum, raw: '.' });
    } else {
      throw new LexerError(`Karakter tidak dikenal: '${ch}'`, lineNum, colNum);
    }
  }
}

module.exports = {
  Lexer,
  LexerError,
  TokenType
};
