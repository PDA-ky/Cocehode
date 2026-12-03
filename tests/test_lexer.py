"""
Unit tests for Cocehode Lexer.
"""

import unittest
from cocehode.token_types import TokenType
from cocehode.lexer import Lexer, LexerError


class TestLexer(unittest.TestCase):

    def test_keywords(self):
        code = "nil spill masukkin bul des panjang benar salah kosong"
        tokens = Lexer(code).tokenize()
        expected = [
            TokenType.KEYWORD_NIL,
            TokenType.KEYWORD_SPILL,
            TokenType.KEYWORD_MASUKKIN,
            TokenType.KEYWORD_BUL,
            TokenType.KEYWORD_DES,
            TokenType.KEYWORD_PANJANG,
            TokenType.KEYWORD_BENAR,
            TokenType.KEYWORD_SALAH,
            TokenType.KEYWORD_KOSONG,
            TokenType.NEWLINE,
            TokenType.EOF,
        ]
        self.assertEqual([t.type for t in tokens], expected)

    def test_multi_word_keywords(self):
        code = "umpama a:\n    pass\nnamun kalau b:\n    pass\nselain itu:\n    pass"
        tokens = Lexer(code).tokenize()
        token_types = [t.type for t in tokens]
        self.assertIn(TokenType.KEYWORD_UMPAMA, token_types)
        self.assertIn(TokenType.KEYWORD_NAMUN_KALAU, token_types)
        self.assertIn(TokenType.KEYWORD_SELAIN_ITU, token_types)

    def test_leading_dot_integers(self):
        code = ".12 .75 .0 .100"
        tokens = Lexer(code).tokenize()
        int_tokens = [t for t in tokens if t.type == TokenType.INTEGER_LITERAL]
        self.assertEqual(len(int_tokens), 4)
        self.assertEqual(int_tokens[0].value, 12)
        self.assertEqual(int_tokens[0].raw, ".12")
        self.assertEqual(int_tokens[1].value, 75)
        self.assertEqual(int_tokens[1].raw, ".75")
        self.assertEqual(int_tokens[2].value, 0)
        self.assertEqual(int_tokens[2].raw, ".0")
        self.assertEqual(int_tokens[3].value, 100)
        self.assertEqual(int_tokens[3].raw, ".100")

    def test_float_literals(self):
        code = "9.5 0.75 120.45"
        tokens = Lexer(code).tokenize()
        float_tokens = [t for t in tokens if t.type == TokenType.FLOAT_LITERAL]
        self.assertEqual(len(float_tokens), 3)
        self.assertEqual(float_tokens[0].value, 9.5)
        self.assertEqual(float_tokens[1].value, 0.75)
        self.assertEqual(float_tokens[2].value, 120.45)

    def test_ghost_values(self):
        code = "75 12 0 999"
        tokens = Lexer(code).tokenize()
        ghost_tokens = [t for t in tokens if t.type == TokenType.GHOST_VALUE]
        self.assertEqual(len(ghost_tokens), 4)
        self.assertEqual(ghost_tokens[0].value, 75)
        self.assertEqual(ghost_tokens[1].value, 12)
        self.assertEqual(ghost_tokens[2].value, 0)
        self.assertEqual(ghost_tokens[3].value, 999)

    def test_operators_and_comparisons(self):
        code = "== != < > <= >= + - * / %"
        tokens = Lexer(code).tokenize()
        expected = [
            TokenType.EQ,
            TokenType.NEQ,
            TokenType.LT,
            TokenType.GT,
            TokenType.LTE,
            TokenType.GTE,
            TokenType.PLUS,
            TokenType.MINUS,
            TokenType.STAR,
            TokenType.SLASH,
            TokenType.PERCENT,
            TokenType.NEWLINE,
            TokenType.EOF,
        ]
        self.assertEqual([t.type for t in tokens], expected)

    def test_logical_operators(self):
        code = "dan atau bukan"
        tokens = Lexer(code).tokenize()
        expected = [
            TokenType.KEYWORD_DAN,
            TokenType.KEYWORD_ATAU,
            TokenType.KEYWORD_BUKAN,
            TokenType.NEWLINE,
            TokenType.EOF,
        ]
        self.assertEqual([t.type for t in tokens], expected)

    def test_strings_and_escapes(self):
        code = '"Halo \\"Dunia\\"\\n"'
        tokens = Lexer(code).tokenize()
        str_token = tokens[0]
        self.assertEqual(str_token.type, TokenType.STRING_LITERAL)
        self.assertEqual(str_token.value, 'Halo "Dunia"\n')

    def test_comments(self):
        code = "# Komentar 1\nnil x = .10 // Komentar 2\n"
        tokens = Lexer(code).tokenize()
        types = [t.type for t in tokens if t.type not in (TokenType.NEWLINE, TokenType.EOF)]
        self.assertEqual(types, [TokenType.KEYWORD_NIL, TokenType.IDENTIFIER, TokenType.ASSIGN, TokenType.INTEGER_LITERAL])

    def test_indentation_and_dedentation(self):
        code = """umpama benar:
    spill("level 1")
    umpama benar:
        spill("level 2")
spill("level 0")"""
        tokens = Lexer(code).tokenize()
        types = [t.type for t in tokens]
        self.assertEqual(types.count(TokenType.INDENT), 2)
        self.assertEqual(types.count(TokenType.DEDENT), 2)

    def test_invalid_syntax_error(self):
        with self.assertRaises(LexerError):
            Lexer(".12.34").tokenize()

        with self.assertRaises(LexerError):
            Lexer('"Unclosed string').tokenize()


if __name__ == "__main__":
    unittest.main()
