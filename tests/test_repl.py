"""
Unit tests for Cocehode REPL components: Pygments Lexer and Completer.
"""

import unittest
from pygments import lex
from pygments.token import Keyword, Name, String, Number, Operator, Punctuation
from prompt_toolkit.document import Document

from cocehode.repl import (
    CocehodeLexer,
    CocehodeCompleter,
    show_cheat_sheet,
    show_active_variables,
)
from cocehode.runtime import GhostValue


class TestRepl(unittest.TestCase):

    def test_pygments_lexer_keywords(self):
        code = "nil umpama namun kalau selain itu"
        tokens = [t for t, v in lex(code, CocehodeLexer()) if v.strip()]
        self.assertEqual(tokens, [Keyword, Keyword, Keyword, Keyword])

    def test_pygments_lexer_builtins(self):
        code = "spill masukkin bul des panjang"
        tokens = [t for t, v in lex(code, CocehodeLexer()) if v.strip()]
        self.assertEqual(tokens, [Name.Builtin] * 5)

    def test_pygments_lexer_numeric_rules(self):
        # 1. Leading-dot integer -> Number.Integer
        # 2. Middle-dot float -> Number.Float
        # 3. Bare number -> Number (Ghost Value)
        code = ".75 9.5 75"
        tokens = [t for t, v in lex(code, CocehodeLexer()) if v.strip()]
        self.assertEqual(tokens, [Number.Integer, Number.Float, Number])

    def test_pygments_lexer_operators_and_strings(self):
        code = 'nil s = "halo" + \'dunia\''
        tokens = [t for t, v in lex(code, CocehodeLexer()) if v.strip()]
        self.assertIn(Operator, tokens)
        self.assertIn(String.Double, tokens)
        self.assertIn(String.Single, tokens)

    def test_completer_static_suggestions(self):
        env = {}
        completer = CocehodeCompleter(env)
        doc = Document("spil", cursor_position=4)
        completions = list(completer.get_completions(doc, None))
        texts = [c.text for c in completions]
        self.assertIn("spill()", texts)

        doc2 = Document("umpa", cursor_position=4)
        completions2 = list(completer.get_completions(doc2, None))
        texts2 = [c.text for c in completions2]
        self.assertIn("umpama", texts2)

    def test_completer_dynamic_variables(self):
        env = {
            "nama": "Khayz",
            "nilai": 85,
            "ipk": 3.95,
            "ghost": GhostValue(75),
        }
        completer = CocehodeCompleter(env)

        # Autocomplete variable 'nam'
        doc = Document("nam", cursor_position=3)
        completions = list(completer.get_completions(doc, None))
        texts = [c.text for c in completions]
        self.assertIn("nama", texts)

        # Autocomplete variable 'gho'
        doc2 = Document("gho", cursor_position=3)
        completions2 = list(completer.get_completions(doc2, None))
        texts2 = [c.text for c in completions2]
        self.assertIn("ghost", texts2)
        meta2 = [c.display_meta_text for c in completions2 if c.text == "ghost"][0]
        self.assertIn("GhostValue", meta2)

    def test_displays_do_not_crash(self):
        env = {"umur": 21, "g": GhostValue(75)}
        # Test that these functions execute smoothly without exceptions
        show_cheat_sheet()
        show_active_variables(env)
        show_active_variables({})


if __name__ == "__main__":
    unittest.main()
