/**
 * Cocehode AST Parser for Node.js.
 */

const { TokenType } = require('./lexer');

class ParserError extends Error {
  constructor(message, line = 0, column = 0) {
    super(`[ParserError] Baris ${line}, Kolom ${column}: ${message}`);
    this.name = 'ParserError';
    this.line = line;
    this.column = column;
    this.rawMessage = message;
  }
}

class Parser {
  constructor(tokens) {
    this.tokens = tokens;
    this.pos = 0;
  }

  peek(offset = 0) {
    const idx = this.pos + offset;
    return idx < this.tokens.length ? this.tokens[idx] : this.tokens[this.tokens.length - 1];
  }

  match(...types) {
    if (types.includes(this.peek().type)) {
      this.advance();
      return true;
    }
    return false;
  }

  check(type) {
    return this.peek().type === type;
  }

  advance() {
    const tok = this.peek();
    if (this.pos < this.tokens.length) {
      this.pos++;
    }
    return tok;
  }

  consume(type, errorMsg) {
    if (this.check(type)) {
      return this.advance();
    }
    const tok = this.peek();
    throw new ParserError(`${errorMsg} (didapat ${tok.type} '${tok.value}')`, tok.line, tok.col);
  }

  skipNewlines() {
    while (this.check(TokenType.NEWLINE)) {
      this.advance();
    }
  }

  parse() {
    const statements = [];
    this.skipNewlines();

    while (!this.check(TokenType.EOF)) {
      const stmt = this.parseStatement();
      if (stmt) {
        statements.push(stmt);
      }
      this.skipNewlines();
    }

    return { type: 'Program', statements };
  }

  parseStatement() {
    this.skipNewlines();
    const tok = this.peek();

    if (tok.type === TokenType.KEYWORD_NIL) {
      return this.parseVarDecl();
    }
    if (tok.type === TokenType.KEYWORD_UMPAMA) {
      return this.parseIfStatement();
    }
    if (tok.type === TokenType.KEYWORD_SELAMA) {
      return this.parseWhileStatement();
    }
    if (tok.type === TokenType.KEYWORD_UNTUK) {
      return this.parseForStatement();
    }
    if (tok.type === TokenType.KEYWORD_FUNGSI) {
      return this.parseFunctionDef();
    }
    if (tok.type === TokenType.KEYWORD_KEMBALIKAN) {
      return this.parseReturnStatement();
    }
    if (tok.type === TokenType.KEYWORD_BERHENTI) {
      this.advance();
      this.match(TokenType.NEWLINE);
      return { type: 'Break', line: tok.line };
    }
    if (tok.type === TokenType.KEYWORD_LANJUT) {
      this.advance();
      this.match(TokenType.NEWLINE);
      return { type: 'Continue', line: tok.line };
    }

    // Either assignment (x = ...) or expression statement (spill(...))
    const expr = this.parseExpression();

    if (this.match(TokenType.ASSIGN)) {
      const assignTok = this.peek(-1);
      const valExpr = this.parseExpression();
      this.match(TokenType.NEWLINE);
      return { type: 'Assign', target: expr, value: valExpr, line: assignTok.line };
    }

    this.match(TokenType.NEWLINE);
    return { type: 'ExprStmt', expr, line: expr.line || tok.line };
  }

  parseVarDecl() {
    const nilTok = this.consume(TokenType.KEYWORD_NIL, "Diharapkan keyword 'nil'");
    const nameTok = this.consume(TokenType.IDENTIFIER, "Diharapkan nama variabel setelah 'nil'");
    this.consume(TokenType.ASSIGN, "Diharapkan tanda '=' pada deklarasi variabel");
    const valExpr = this.parseExpression();
    this.match(TokenType.NEWLINE);
    return { type: 'VarDecl', name: nameTok.value, value: valExpr, line: nilTok.line };
  }

  parseBlock() {
    this.consume(TokenType.COLON, "Diharapkan tanda titik dua ':' di akhir header blok");
    const statements = [];

    if (this.match(TokenType.NEWLINE)) {
      this.skipNewlines();
      this.consume(TokenType.INDENT, 'Diharapkan blok kode berindentasi (4 spasi)');
      while (!this.check(TokenType.DEDENT) && !this.check(TokenType.EOF)) {
        this.skipNewlines();
        if (this.check(TokenType.DEDENT) || this.check(TokenType.EOF)) break;
        const stmt = this.parseStatement();
        if (stmt) statements.push(stmt);
        this.skipNewlines();
      }
      this.consume(TokenType.DEDENT, 'Diharapkan akhir blok kode');
    } else {
      // Single line inline statement
      const stmt = this.parseStatement();
      if (stmt) statements.push(stmt);
    }

    return statements;
  }

  parseIfStatement() {
    const umpamaTok = this.consume(TokenType.KEYWORD_UMPAMA, "Diharapkan 'umpama'");
    const condition = this.parseExpression();
    const thenBranch = this.parseBlock();

    const elifBranches = [];
    this.skipNewlines();

    while (this.match(TokenType.KEYWORD_NAMUN_KALAU)) {
      const elifTok = this.peek(-1);
      const elifCond = this.parseExpression();
      const elifBody = this.parseBlock();
      elifBranches.push({ condition: elifCond, body: elifBody, line: elifTok.line });
      this.skipNewlines();
    }

    let elseBranch = null;
    if (this.match(TokenType.KEYWORD_SELAIN_ITU)) {
      elseBranch = this.parseBlock();
    }

    return {
      type: 'If',
      condition,
      thenBranch,
      elifBranches,
      elseBranch,
      line: umpamaTok.line
    };
  }

  parseWhileStatement() {
    const selamaTok = this.consume(TokenType.KEYWORD_SELAMA, "Diharapkan 'selama'");
    const condition = this.parseExpression();
    const body = this.parseBlock();
    return { type: 'While', condition, body, line: selamaTok.line };
  }

  parseForStatement() {
    const untukTok = this.consume(TokenType.KEYWORD_UNTUK, "Diharapkan 'untuk'");
    const varTok = this.consume(TokenType.IDENTIFIER, "Diharapkan nama variabel setelah 'untuk'");
    this.consume(TokenType.KEYWORD_DALAM, "Diharapkan kata kunci 'dalam' pada perulangan untuk");
    const iterable = this.parseExpression();
    const body = this.parseBlock();
    return { type: 'For', varName: varTok.value, iterable, body, line: untukTok.line };
  }

  parseFunctionDef() {
    const fungsiTok = this.consume(TokenType.KEYWORD_FUNGSI, "Diharapkan 'fungsi'");
    const nameTok = this.consume(TokenType.IDENTIFIER, 'Diharapkan nama fungsi');
    this.consume(TokenType.LPAREN, "Diharapkan '(' setelah nama fungsi");
    const params = [];

    if (!this.check(TokenType.RPAREN)) {
      const p = this.consume(TokenType.IDENTIFIER, 'Diharapkan nama parameter');
      params.push(p.value);
      while (this.match(TokenType.COMMA)) {
        const nextP = this.consume(TokenType.IDENTIFIER, 'Diharapkan nama parameter');
        params.push(nextP.value);
      }
    }
    this.consume(TokenType.RPAREN, "Diharapkan ')' setelah daftar parameter");
    const body = this.parseBlock();
    return { type: 'FunctionDef', name: nameTok.value, params, body, line: fungsiTok.line };
  }

  parseReturnStatement() {
    const retTok = this.consume(TokenType.KEYWORD_KEMBALIKAN, "Diharapkan 'kembalikan'");
    let valExpr = null;
    if (!this.check(TokenType.NEWLINE) && !this.check(TokenType.EOF) && !this.check(TokenType.DEDENT)) {
      valExpr = this.parseExpression();
    }
    this.match(TokenType.NEWLINE);
    return { type: 'Return', value: valExpr, line: retTok.line };
  }

  // Precedence Parsing
  parseExpression() {
    return this.parseLogicalOr();
  }

  parseLogicalOr() {
    let expr = this.parseLogicalAnd();
    while (this.match(TokenType.KEYWORD_ATAU)) {
      const tok = this.peek(-1);
      const right = this.parseLogicalAnd();
      expr = { type: 'BinaryOp', left: expr, op: 'atau', right, line: tok.line };
    }
    return expr;
  }

  parseLogicalAnd() {
    let expr = this.parseEquality();
    while (this.match(TokenType.KEYWORD_DAN)) {
      const tok = this.peek(-1);
      const right = this.parseEquality();
      expr = { type: 'BinaryOp', left: expr, op: 'dan', right, line: tok.line };
    }
    return expr;
  }

  parseEquality() {
    let expr = this.parseComparison();
    while (this.match(TokenType.EQ, TokenType.NEQ)) {
      const tok = this.peek(-1);
      const right = this.parseComparison();
      expr = { type: 'BinaryOp', left: expr, op: tok.value, right, line: tok.line };
    }
    return expr;
  }

  parseComparison() {
    let expr = this.parseTerm();
    while (this.match(TokenType.LT, TokenType.LTE, TokenType.GT, TokenType.GTE)) {
      const tok = this.peek(-1);
      const right = this.parseTerm();
      expr = { type: 'BinaryOp', left: expr, op: tok.value, right, line: tok.line };
    }
    return expr;
  }

  parseTerm() {
    let expr = this.parseFactor();
    while (this.match(TokenType.PLUS, TokenType.MINUS)) {
      const tok = this.peek(-1);
      const right = this.parseFactor();
      expr = { type: 'BinaryOp', left: expr, op: tok.value, right, line: tok.line };
    }
    return expr;
  }

  parseFactor() {
    let expr = this.parseUnary();
    while (this.match(TokenType.STAR, TokenType.SLASH, TokenType.PERCENT)) {
      const tok = this.peek(-1);
      const right = this.parseUnary();
      expr = { type: 'BinaryOp', left: expr, op: tok.value, right, line: tok.line };
    }
    return expr;
  }

  parseUnary() {
    if (this.match(TokenType.KEYWORD_BUKAN, TokenType.MINUS, TokenType.PLUS)) {
      const tok = this.peek(-1);
      const operand = this.parseUnary();
      const op = tok.type === TokenType.KEYWORD_BUKAN ? 'bukan' : tok.value;
      return { type: 'UnaryOp', op, operand, line: tok.line };
    }
    return this.parsePostfix();
  }

  parsePostfix() {
    let expr = this.parsePrimary();

    while (true) {
      if (this.match(TokenType.LPAREN)) {
        const lparenTok = this.peek(-1);
        const args = [];
        if (!this.check(TokenType.RPAREN)) {
          args.push(this.parseExpression());
          while (this.match(TokenType.COMMA)) {
            args.push(this.parseExpression());
          }
        }
        this.consume(TokenType.RPAREN, "Diharapkan ')' setelah daftar argumen");
        expr = { type: 'Call', callee: expr, args, line: lparenTok.line };
      } else if (this.match(TokenType.LBRACKET)) {
        const lbracketTok = this.peek(-1);
        const indexExpr = this.parseExpression();
        this.consume(TokenType.RBRACKET, "Diharapkan ']' setelah indeks");
        expr = { type: 'Index', target: expr, index: indexExpr, line: lbracketTok.line };
      } else {
        break;
      }
    }

    return expr;
  }

  parsePrimary() {
    const tok = this.peek();

    if (tok.type === TokenType.INTEGER_LITERAL) {
      this.advance();
      return { type: 'IntegerLiteral', value: tok.value, raw: tok.raw, line: tok.line };
    }
    if (tok.type === TokenType.FLOAT_LITERAL) {
      this.advance();
      return { type: 'FloatLiteral', value: tok.value, raw: tok.raw, line: tok.line };
    }
    if (tok.type === TokenType.GHOST_VALUE) {
      this.advance();
      return { type: 'GhostValueLiteral', value: tok.value, raw: tok.raw, line: tok.line };
    }
    if (tok.type === TokenType.STRING_LITERAL) {
      this.advance();
      return { type: 'StringLiteral', value: tok.value, line: tok.line };
    }
    if (tok.type === TokenType.KEYWORD_BENAR) {
      this.advance();
      return { type: 'BooleanLiteral', value: true, line: tok.line };
    }
    if (tok.type === TokenType.KEYWORD_SALAH) {
      this.advance();
      return { type: 'BooleanLiteral', value: false, line: tok.line };
    }
    if (tok.type === TokenType.KEYWORD_KOSONG) {
      this.advance();
      return { type: 'NullLiteral', value: null, line: tok.line };
    }

    const builtinsMap = {
      [TokenType.KEYWORD_SPILL]: 'spill',
      [TokenType.KEYWORD_MASUKKIN]: 'masukkin',
      [TokenType.KEYWORD_BUL]: 'bul',
      [TokenType.KEYWORD_DES]: 'des',
      [TokenType.KEYWORD_PANJANG]: 'panjang'
    };

    if (builtinsMap[tok.type]) {
      const name = builtinsMap[tok.type];
      this.advance();
      return { type: 'Identifier', name, line: tok.line };
    }

    if (tok.type === TokenType.IDENTIFIER) {
      this.advance();
      return { type: 'Identifier', name: tok.value, line: tok.line };
    }

    if (this.match(TokenType.LPAREN)) {
      const expr = this.parseExpression();
      this.consume(TokenType.RPAREN, "Diharapkan ')' setelah ekspresi");
      return expr;
    }

    if (this.match(TokenType.LBRACKET)) {
      const lbracketTok = this.peek(-1);
      const elements = [];
      if (!this.check(TokenType.RBRACKET)) {
        elements.push(this.parseExpression());
        while (this.match(TokenType.COMMA)) {
          if (this.check(TokenType.RBRACKET)) break;
          elements.push(this.parseExpression());
        }
      }
      this.consume(TokenType.RBRACKET, "Diharapkan ']' setelah elemen list");
      return { type: 'ListLiteral', elements, line: lbracketTok.line };
    }

    throw new ParserError(`Token tidak diharapkan dalam ekspresi: ${tok.type} ('${tok.value}')`, tok.line, tok.col);
  }
}

module.exports = {
  Parser,
  ParserError
};
