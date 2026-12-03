"""
Lexer (Scanner / Tokenizer) for the Cocehode programming language.
"""

from typing import List, Optional
from cocehode.token_types import TokenType, Token


class LexerError(Exception):
    def __init__(self, message: str, line: int, column: int):
        super().__init__(f"LexerError at line {line}, col {column}: {message}")
        self.message = message
        self.line = line
        self.column = column


class Lexer:
    KEYWORDS = {
        "nil": TokenType.KEYWORD_NIL,
        "umpama": TokenType.KEYWORD_UMPAMA,
        "dan": TokenType.KEYWORD_DAN,
        "atau": TokenType.KEYWORD_ATAU,
        "bukan": TokenType.KEYWORD_BUKAN,
        "benar": TokenType.KEYWORD_BENAR,
        "salah": TokenType.KEYWORD_SALAH,
        "kosong": TokenType.KEYWORD_KOSONG,
        "spill": TokenType.KEYWORD_SPILL,
        "masukkin": TokenType.KEYWORD_MASUKKIN,
        "bul": TokenType.KEYWORD_BUL,
        "des": TokenType.KEYWORD_DES,
        "panjang": TokenType.KEYWORD_PANJANG,
        "selama": TokenType.KEYWORD_SELAMA,
        "untuk": TokenType.KEYWORD_UNTUK,
        "dalam": TokenType.KEYWORD_DALAM,
        "fungsi": TokenType.KEYWORD_FUNGSI,
        "kembalikan": TokenType.KEYWORD_KEMBALIKAN,
        "berhenti": TokenType.KEYWORD_BERHENTI,
        "lanjut": TokenType.KEYWORD_LANJUT,
        "blok": TokenType.KEYWORD_BLOK,
        "tombol-s": TokenType.KEYWORD_TOMBOL_S,
        "tombol-d": TokenType.KEYWORD_TOMBOL_D,
        "kelas": TokenType.KEYWORD_KELAS,
        "kelas-teks": TokenType.KEYWORD_KELAS_TEKS,
        "posisi": TokenType.KEYWORD_POSISI,
        "warna": TokenType.KEYWORD_WARNA,
        "ukuran": TokenType.KEYWORD_UKURAN,
        "nama": TokenType.KEYWORD_NAMA,
        "tengah": TokenType.KEYWORD_TENGAH,
    }

    def __init__(self, source_code: str):
        self.source = source_code
        self.length = len(source_code)
        self.pos = 0
        self.line = 1
        self.col = 1
        self.tokens: List[Token] = []
        self.indent_stack: List[int] = [0]
        self.at_line_start = True
        self.brace_level = 0

    def _peek(self, offset: int = 0) -> str:
        idx = self.pos + offset
        if idx < self.length:
            return self.source[idx]
        return "\0"

    def _advance(self) -> str:
        if self.pos >= self.length:
            return "\0"
        ch = self.source[self.pos]
        self.pos += 1
        if ch == "\n":
            self.line += 1
            self.col = 1
        else:
            self.col += 1
        return ch

    def tokenize(self) -> List[Token]:
        self.tokens = []
        self.pos = 0
        self.line = 1
        self.col = 1
        self.indent_stack = [0]
        self.at_line_start = True
        self.brace_level = 0

        while self.pos < self.length:
            if self.at_line_start:
                self._handle_indentation()
                if self.pos >= self.length:
                    break

            ch = self._peek()

            # Skip spaces within a line
            if ch in (" ", "\t", "\r"):
                self._advance()
                continue

            # Comments: single-line starting with # or //
            if ch == "#" or (ch == "/" and self._peek(1) == "/"):
                self._skip_comment()
                continue

            # Newlines
            if ch == "\n":
                line_num = self.line
                col_num = self.col
                self._advance()
                if self.tokens and self.tokens[-1].type not in (
                    TokenType.NEWLINE,
                    TokenType.INDENT,
                ):
                    self.tokens.append(Token(TokenType.NEWLINE, "\n", line_num, col_num, "\n"))
                self.at_line_start = True
                continue

            # Leading dot integer check: .<digits> e.g. .75, .0, .100
            if ch == "." and self._peek(1).isdigit():
                self._tokenize_leading_dot_integer()
                continue

            # Digits: either float <digits>.<digits> or GhostValue <digits>
            if ch.isdigit():
                self._tokenize_number()
                continue

            # Strings
            if ch in ('"', "'"):
                self._tokenize_string()
                continue

            # Identifiers and keywords (including multi-word keywords)
            if ch.isalpha() or ch == "_":
                self._tokenize_identifier_or_keyword()
                continue

            # Operators and Delimiters
            self._tokenize_operator_or_delimiter()

        # Emit remaining DEDENT tokens at EOF
        if self.tokens and self.tokens[-1].type not in (TokenType.NEWLINE, TokenType.DEDENT):
            self.tokens.append(Token(TokenType.NEWLINE, "\n", self.line, self.col, "\n"))

        while len(self.indent_stack) > 1:
            self.indent_stack.pop()
            self.tokens.append(Token(TokenType.DEDENT, None, self.line, self.col, ""))

        self.tokens.append(Token(TokenType.EOF, None, self.line, self.col, ""))
        return self.tokens

    def _handle_indentation(self) -> None:
        if self.brace_level > 0:
            self.at_line_start = False
            return

        indent = 0
        start_pos = self.pos
        start_line = self.line
        start_col = self.col

        while self.pos < self.length:
            ch = self._peek()
            if ch == " ":
                indent += 1
                self._advance()
            elif ch == "\t":
                indent += 4
                self._advance()
            else:
                break

            # Handle blank lines or comment-only lines
        ch = self._peek()
        if ch in ("\r", "\n") or ch == "#" or (ch == "/" and self._peek(1) == "/"):
            # Empty or comment-only line; do not process indent changes
            self.at_line_start = (ch == "\n")
            return

        if self.pos >= self.length:
            return

        current_indent = self.indent_stack[-1]
        if indent > current_indent:
            self.indent_stack.append(indent)
            self.tokens.append(Token(TokenType.INDENT, indent, start_line, start_col, " " * indent))
        elif indent < current_indent:
            while len(self.indent_stack) > 1 and indent < self.indent_stack[-1]:
                self.indent_stack.pop()
                self.tokens.append(Token(TokenType.DEDENT, indent, start_line, start_col, ""))
            if indent != self.indent_stack[-1]:
                raise LexerError(f"Inconsistent indentation ({indent} spaces)", start_line, start_col)

        self.at_line_start = False

    def _skip_comment(self) -> None:
        while self.pos < self.length and self._peek() != "\n":
            self._advance()

    def _tokenize_leading_dot_integer(self) -> None:
        line_num = self.line
        col_num = self.col
        raw = self._advance()  # consume '.'

        digits = ""
        while self.pos < self.length and self._peek().isdigit():
            ch = self._advance()
            digits += ch

        raw += digits

        # Disallow double dot like .12.3
        if self._peek() == ".":
            raise LexerError(f"Invalid numeric literal with multiple dots: {raw + '.'}", line_num, col_num)

        val = int(digits)
        self.tokens.append(Token(TokenType.INTEGER_LITERAL, val, line_num, col_num, raw))

    def _tokenize_number(self) -> None:
        line_num = self.line
        col_num = self.col
        digits = ""

        while self.pos < self.length and self._peek().isdigit():
            digits += self._advance()

        # Check if float with dot: <digits>.<digits>
        if self._peek() == "." and self._peek(1).isdigit():
            raw = digits + self._advance()  # consume '.'
            frac_digits = ""
            while self.pos < self.length and self._peek().isdigit():
                frac_digits += self._advance()
            raw += frac_digits

            if self._peek() == ".":
                raise LexerError(f"Invalid float literal with multiple dots: {raw + '.'}", line_num, col_num)

            val = float(raw)
            self.tokens.append(Token(TokenType.FLOAT_LITERAL, val, line_num, col_num, raw))
        else:
            # Bare digits without dot -> GHOST_VALUE
            raw = digits
            val = int(digits)
            self.tokens.append(Token(TokenType.GHOST_VALUE, val, line_num, col_num, raw))

    def _tokenize_string(self) -> None:
        quote = self._advance()
        line_num = self.line
        col_num = self.col
        content = ""
        raw = quote

        # Check for triple quotes
        is_triple = False
        if self._peek() == quote and self._peek(1) == quote:
            self._advance()
            self._advance()
            raw += quote + quote
            is_triple = True

        while self.pos < self.length:
            ch = self._peek()
            if is_triple:
                if ch == quote and self._peek(1) == quote and self._peek(2) == quote:
                    self._advance()
                    self._advance()
                    self._advance()
                    raw += quote * 3
                    self.tokens.append(Token(TokenType.STRING_LITERAL, content, line_num, col_num, raw))
                    return
            else:
                if ch == quote:
                    self._advance()
                    raw += quote
                    self.tokens.append(Token(TokenType.STRING_LITERAL, content, line_num, col_num, raw))
                    return
                elif ch == "\n":
                    raise LexerError("Unterminated string literal before end of line", line_num, col_num)

            if ch == "\\":
                self._advance()
                raw += "\\"
                esc = self._advance()
                raw += esc
                if esc == "n":
                    content += "\n"
                elif esc == "t":
                    content += "\t"
                elif esc == "r":
                    content += "\r"
                elif esc == "\\":
                    content += "\\"
                elif esc == quote:
                    content += quote
                else:
                    content += esc
            else:
                adv = self._advance()
                content += adv
                raw += adv

        raise LexerError("Unclosed string literal reaching EOF", line_num, col_num)

    def _tokenize_identifier_or_keyword(self) -> None:
        line_num = self.line
        col_num = self.col
        word = ""

        while self.pos < self.length:
            ch = self._peek()
            if ch.isalnum() or ch == "_":
                word += self._advance()
            elif ch == "-" and (self._peek(1).isalnum() or self._peek(1) == "_"):
                word += self._advance()  # consume '-'
                while self.pos < self.length and (self._peek().isalnum() or self._peek() == "_"):
                    word += self._advance()
            else:
                break

        # Multi-word keyword check:
        # "namun kalau"
        if word == "namun":
            save_pos = self.pos
            save_line = self.line
            save_col = self.col
            spaces = ""
            while self.pos < self.length and self._peek() in (" ", "\t"):
                spaces += self._advance()

            # Check next word
            next_word = ""
            while self.pos < self.length and (self._peek().isalnum() or self._peek() == "_"):
                next_word += self._advance()

            if next_word == "kalau":
                raw = f"{word}{spaces}{next_word}"
                self.tokens.append(Token(TokenType.KEYWORD_NAMUN_KALAU, "namun kalau", line_num, col_num, raw))
                return
            else:
                # Rollback
                self.pos = save_pos
                self.line = save_line
                self.col = save_col

        # "selain itu"
        if word == "selain":
            save_pos = self.pos
            save_line = self.line
            save_col = self.col
            spaces = ""
            while self.pos < self.length and self._peek() in (" ", "\t"):
                spaces += self._advance()

            # Check next word
            next_word = ""
            while self.pos < self.length and (self._peek().isalnum() or self._peek() == "_"):
                next_word += self._advance()

            if next_word == "itu":
                raw = f"{word}{spaces}{next_word}"
                self.tokens.append(Token(TokenType.KEYWORD_SELAIN_ITU, "selain itu", line_num, col_num, raw))
                return
            else:
                # Rollback
                self.pos = save_pos
                self.line = save_line
                self.col = save_col

        if word in self.KEYWORDS:
            self.tokens.append(Token(self.KEYWORDS[word], word, line_num, col_num, word))
        else:
            self.tokens.append(Token(TokenType.IDENTIFIER, word, line_num, col_num, word))

    def _tokenize_operator_or_delimiter(self) -> None:
        line_num = self.line
        col_num = self.col
        ch = self._advance()

        # Two-character operators
        if ch == "=":
            if self._peek() == "=":
                self._advance()
                self.tokens.append(Token(TokenType.EQ, "==", line_num, col_num, "=="))
            else:
                self.tokens.append(Token(TokenType.ASSIGN, "=", line_num, col_num, "="))
        elif ch == "!":
            if self._peek() == "=":
                self._advance()
                self.tokens.append(Token(TokenType.NEQ, "!=", line_num, col_num, "!="))
            else:
                raise LexerError(f"Unexpected character '!' (did you mean '!=')?", line_num, col_num)
        elif ch == "<":
            if self._peek() == "=":
                self._advance()
                self.tokens.append(Token(TokenType.LTE, "<=", line_num, col_num, "<="))
            else:
                self.tokens.append(Token(TokenType.LT, "<", line_num, col_num, "<"))
        elif ch == ">":
            if self._peek() == "=":
                self._advance()
                self.tokens.append(Token(TokenType.GTE, ">=", line_num, col_num, ">="))
            else:
                self.tokens.append(Token(TokenType.GT, ">", line_num, col_num, ">"))
        elif ch == "+":
            self.tokens.append(Token(TokenType.PLUS, "+", line_num, col_num, "+"))
        elif ch == "-":
            self.tokens.append(Token(TokenType.MINUS, "-", line_num, col_num, "-"))
        elif ch == "*":
            self.tokens.append(Token(TokenType.STAR, "*", line_num, col_num, "*"))
        elif ch == "/":
            self.tokens.append(Token(TokenType.SLASH, "/", line_num, col_num, "/"))
        elif ch == "%":
            self.tokens.append(Token(TokenType.PERCENT, "%", line_num, col_num, "%"))
        elif ch == "(":
            self.tokens.append(Token(TokenType.LPAREN, "(", line_num, col_num, "("))
        elif ch == ")":
            self.tokens.append(Token(TokenType.RPAREN, ")", line_num, col_num, ")"))
        elif ch == "[":
            self.tokens.append(Token(TokenType.LBRACKET, "[", line_num, col_num, "["))
        elif ch == "]":
            self.tokens.append(Token(TokenType.RBRACKET, "]", line_num, col_num, "]"))
        elif ch == "{":
            self.brace_level += 1
            self.tokens.append(Token(TokenType.LBRACE, "{", line_num, col_num, "{"))
        elif ch == "}":
            self.brace_level = max(0, self.brace_level - 1)
            self.tokens.append(Token(TokenType.RBRACE, "}", line_num, col_num, "}"))
        elif ch == ",":
            self.tokens.append(Token(TokenType.COMMA, ",", line_num, col_num, ","))
        elif ch == ":":
            self.tokens.append(Token(TokenType.COLON, ":", line_num, col_num, ":"))
        elif ch == ".":
            self.tokens.append(Token(TokenType.DOT, ".", line_num, col_num, "."))
        else:
            raise LexerError(f"Unexpected character: {ch!r}", line_num, col_num)
