/**
 * Cocehode Transpiler Engine for Node.js.
 * Transpiles Cocehode AST into clean, executable JavaScript (or Python).
 */

class Transpiler {
  constructor(options = {}) {
    this.target = options.target || 'js'; // 'js' or 'python'
    this.standalone = options.standalone !== undefined ? options.standalone : false;
    this.indent = 0;
    this.indentStr = '  ';
  }

  getIndent() {
    return this.indentStr.repeat(this.indent);
  }

  transpile(ast) {
    if (this.target === 'python') {
      return this.transpileToPython(ast);
    }
    return this.transpileToJS(ast);
  }

  transpileToJS(ast) {
    const body = this.visitJS(ast);
    if (!this.standalone) {
      return body.trim() + '\n';
    }

    const header = [
      '// --- Cocehode Compiled JavaScript ---',
      'let { GhostValue, spill, masukkin, bul, des, panjang } = {};',
      'try {',
      '  ({ GhostValue, spill, masukkin, bul, des, panjang } = require("cocehode"));',
      '} catch (_err) {',
      '  // Fallback standalone runtime',
      '  GhostValue = class {',
      '    constructor(val) { this.value = (val && val._isGhost) ? val.value : val; this._isGhost = true; }',
      '    toString() { return String(this.value); }',
      '    valueOf() { return this.value; }',
      '  };',
      '  spill = (...args) => console.log(...args.map(a => (a && a._isGhost ? a.value : a)));',
      '  bul = (val) => Math.round(Number(val && val._isGhost ? val.value : val));',
      '  des = (val) => Number(val && val._isGhost ? val.value : val);',
      '  panjang = (val) => (val ? val.length : 0);',
      '  masukkin = (prompt = "") => {',
      '    const fs = require("fs");',
      '    if (prompt) process.stdout.write(String(prompt));',
      '    let res = "", buf = Buffer.alloc(1);',
      '    while (true) {',
      '      try { if (fs.readSync(0, buf, 0, 1, null) === 0) break; } catch(e) { break; }',
      '      const ch = buf.toString("utf8");',
      '      if (ch === "\\n") break;',
      '      if (ch !== "\\r") res += ch;',
      '    }',
      '    return res;',
      '  };',
      '}',
      '// -------------------------------------\n'
    ].join('\n');

    return header + body.trim() + '\n';
  }

  visitJS(node) {
    if (!node) return '';

    switch (node.type) {
      case 'Program':
        return node.statements.map(stmt => this.visitJS(stmt)).join('\n');

      case 'VarDecl':
        return `${this.getIndent()}let ${node.name} = ${this.visitJS(node.value)};`;

      case 'Assign':
        return `${this.getIndent()}${this.visitJS(node.target)} = ${this.visitJS(node.value)};`;

      case 'ExprStmt':
        return `${this.getIndent()}${this.visitJS(node.expr)};`;

      case 'If': {
        const cond = this.visitJS(node.condition);
        let out = `${this.getIndent()}if (${cond}) {\n${this.visitBlockJS(node.thenBranch)}\n${this.getIndent()}}`;

        for (const elif of node.elifBranches) {
          const elifCond = this.visitJS(elif.condition);
          out += ` else if (${elifCond}) {\n${this.visitBlockJS(elif.body)}\n${this.getIndent()}}`;
        }

        if (node.elseBranch) {
          out += ` else {\n${this.visitBlockJS(node.elseBranch)}\n${this.getIndent()}}`;
        }
        return out;
      }

      case 'While': {
        const cond = this.visitJS(node.condition);
        return `${this.getIndent()}while (${cond}) {\n${this.visitBlockJS(node.body)}\n${this.getIndent()}}`;
      }

      case 'For': {
        const iter = this.visitJS(node.iterable);
        return `${this.getIndent()}for (let ${node.varName} of ${iter}) {\n${this.visitBlockJS(node.body)}\n${this.getIndent()}}`;
      }

      case 'FunctionDef': {
        const params = node.params.join(', ');
        return `${this.getIndent()}function ${node.name}(${params}) {\n${this.visitBlockJS(node.body)}\n${this.getIndent()}}`;
      }

      case 'Return':
        return `${this.getIndent()}return ${node.value ? this.visitJS(node.value) : ''};`;

      case 'Break':
        return `${this.getIndent()}break;`;

      case 'Continue':
        return `${this.getIndent()}continue;`;

      // Expressions
      case 'IntegerLiteral':
        return String(node.value);

      case 'FloatLiteral':
        return String(node.value);

      case 'GhostValueLiteral':
        return `new GhostValue(${node.value})`;

      case 'StringLiteral':
        return JSON.stringify(node.value);

      case 'BooleanLiteral':
        return node.value ? 'true' : 'false';

      case 'NullLiteral':
        return 'null';

      case 'Identifier':
        return node.name;

      case 'BinaryOp': {
        const left = this.visitJS(node.left);
        const right = this.visitJS(node.right);
        let op = node.op;
        if (op === 'dan') op = '&&';
        if (op === 'atau') op = '||';
        return `(${left} ${op} ${right})`;
      }

      case 'UnaryOp': {
        const operand = this.visitJS(node.operand);
        if (node.op === 'bukan') {
          return `(!${operand})`;
        }
        return `(${node.op}${operand})`;
      }

      case 'Call': {
        const callee = this.visitJS(node.callee);
        const args = node.args.map(a => this.visitJS(a)).join(', ');
        return `${callee}(${args})`;
      }

      case 'ListLiteral': {
        const elements = node.elements.map(e => this.visitJS(e)).join(', ');
        return `[${elements}]`;
      }

      case 'Index': {
        const target = this.visitJS(node.target);
        const index = this.visitJS(node.index);
        return `${target}[${index}]`;
      }

      default:
        throw new Error(`Tipe AST node tidak dikenali: ${node.type}`);
    }
  }

  visitBlockJS(statements) {
    if (!statements || statements.length === 0) return '';
    this.indent++;
    const lines = statements.map(s => this.visitJS(s));
    this.indent--;
    return lines.join('\n');
  }

  // Transpile to Python target
  transpileToPython(ast) {
    const lines = [
      '# --- Cocehode Compiled Python Script ---',
      'class GhostValue:',
      '    def __init__(self, raw): self.value = raw.value if isinstance(raw, GhostValue) else raw',
      '    def __repr__(self): return f"GhostValue({self.value})"',
      '    def __int__(self): return int(self.value)',
      '    def __float__(self): return float(self.value)',
      '    def __eq__(self, o): return self.value == (o.value if isinstance(o, GhostValue) else o)',
      '    def __add__(self, o): return GhostValue(self.value + (o.value if isinstance(o, GhostValue) else o))',
      '    def __sub__(self, o): return GhostValue(self.value - (o.value if isinstance(o, GhostValue) else o))',
      '    def __mul__(self, o): return GhostValue(self.value * (o.value if isinstance(o, GhostValue) else o))',
      '    def __truediv__(self, o): return GhostValue(self.value / (o.value if isinstance(o, GhostValue) else o))',
      '',
      'spill = print',
      'masukkin = input',
      'bul = lambda v: int(v.value if isinstance(v, GhostValue) else v)',
      'des = lambda v: float(v.value if isinstance(v, GhostValue) else v)',
      'panjang = len',
      '# --------------------------------------\n'
    ];
    lines.push(this.visitPython(ast));
    return lines.join('\n');
  }

  visitPython(node) {
    if (!node) return '';

    const pyIndent = '    '.repeat(this.indent);

    switch (node.type) {
      case 'Program':
        return node.statements.map(s => this.visitPython(s)).join('\n');

      case 'VarDecl':
        return `${pyIndent}${node.name} = ${this.visitPython(node.value)}`;

      case 'Assign':
        return `${pyIndent}${this.visitPython(node.target)} = ${this.visitPython(node.value)}`;

      case 'ExprStmt':
        return `${pyIndent}${this.visitPython(node.expr)}`;

      case 'If': {
        const cond = this.visitPython(node.condition);
        let out = `${pyIndent}if ${cond}:\n${this.visitBlockPython(node.thenBranch)}`;
        for (const elif of node.elifBranches) {
          const elifCond = this.visitPython(elif.condition);
          out += `\n${pyIndent}elif ${elifCond}:\n${this.visitBlockPython(elif.body)}`;
        }
        if (node.elseBranch) {
          out += `\n${pyIndent}else:\n${this.visitBlockPython(node.elseBranch)}`;
        }
        return out;
      }

      case 'While': {
        const cond = this.visitPython(node.condition);
        return `${pyIndent}while ${cond}:\n${this.visitBlockPython(node.body)}`;
      }

      case 'For': {
        const iter = this.visitPython(node.iterable);
        return `${pyIndent}for ${node.varName} in ${iter}:\n${this.visitBlockPython(node.body)}`;
      }

      case 'FunctionDef': {
        const params = node.params.join(', ');
        return `${pyIndent}def ${node.name}(${params}):\n${this.visitBlockPython(node.body)}`;
      }

      case 'Return':
        return `${pyIndent}return ${node.value ? this.visitPython(node.value) : ''}`;

      case 'Break':
        return `${pyIndent}break`;

      case 'Continue':
        return `${pyIndent}continue`;

      case 'IntegerLiteral':
        return String(node.value);

      case 'FloatLiteral':
        return String(node.value);

      case 'GhostValueLiteral':
        return `GhostValue(${node.value})`;

      case 'StringLiteral':
        return JSON.stringify(node.value);

      case 'BooleanLiteral':
        return node.value ? 'True' : 'False';

      case 'NullLiteral':
        return 'None';

      case 'Identifier':
        return node.name;

      case 'BinaryOp': {
        let op = node.op;
        if (op === 'dan') op = 'and';
        if (op === 'atau') op = 'or';
        return `(${this.visitPython(node.left)} ${op} ${this.visitPython(node.right)})`;
      }

      case 'UnaryOp': {
        if (node.op === 'bukan') {
          return `(not ${this.visitPython(node.operand)})`;
        }
        return `(${node.op}${this.visitPython(node.operand)})`;
      }

      case 'Call': {
        const callee = this.visitPython(node.callee);
        const args = node.args.map(a => this.visitPython(a)).join(', ');
        return `${callee}(${args})`;
      }

      case 'ListLiteral': {
        const elements = node.elements.map(e => this.visitPython(e)).join(', ');
        return `[${elements}]`;
      }

      case 'Index':
        return `${this.visitPython(node.target)}[${this.visitPython(node.index)}]`;

      default:
        return '';
    }
  }

  visitBlockPython(statements) {
    if (!statements || statements.length === 0) {
      return '    '.repeat(this.indent + 1) + 'pass';
    }
    this.indent++;
    const lines = statements.map(s => this.visitPython(s));
    this.indent--;
    return lines.join('\n');
  }
}

module.exports = {
  Transpiler
};
