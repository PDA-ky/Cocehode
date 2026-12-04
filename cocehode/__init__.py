"""
Cocehode Programming Language: Transpiler, Compiler Engine & Runtime.
"""

from cocehode.token_types import TokenType, Token
from cocehode.lexer import Lexer, LexerError
from cocehode.parser import Parser, ParserError, StyleRuleNode, UIElementNode, MethodCallNode, StringModifierNode
from cocehode.transpiler import Transpiler
from cocehode.runtime import (
    GhostValue,
    spill,
    masukkin,
    bul,
    des,
    panjang,
    blok,
    tombol_s,
    tombol_d,
    UIElement,
    UIBlock,
    UIButton,
    get_runtime_globals,
)
from cocehode.errors import CocehodeError, CocehodeStyleError
from cocehode.web_renderer import WebRenderer, render_web_from_source, validate_program_ui

__version__ = "1.0.1"


def transpile_source(source_code: str, standalone: bool = False, include_runtime: bool = True) -> str:
    """Transpile Cocehode source code to Python 3 code string."""
    tokens = Lexer(source_code).tokenize()
    ast = Parser(tokens).parse()
    transpiler = Transpiler(include_runtime=include_runtime, standalone=standalone)
    return transpiler.transpile(ast)


def execute_source(source_code: str, custom_globals: dict = None) -> dict:
    """Transpile and execute Cocehode source code directly in memory."""
    py_code = transpile_source(source_code, include_runtime=False)
    env = get_runtime_globals()
    if custom_globals:
        env.update(custom_globals)
    exec(py_code, env)
    return env


def start_interactive_repl():
    """Launch the interactive Cocehode REPL."""
    from cocehode.repl import start_interactive_repl as _start
    return _start()


__all__ = [
    "TokenType",
    "Token",
    "Lexer",
    "LexerError",
    "Parser",
    "ParserError",
    "StyleRuleNode",
    "UIElementNode",
    "MethodCallNode",
    "StringModifierNode",
    "Transpiler",
    "GhostValue",
    "spill",
    "masukkin",
    "bul",
    "des",
    "panjang",
    "blok",
    "tombol_s",
    "tombol_d",
    "UIElement",
    "UIBlock",
    "UIButton",
    "get_runtime_globals",
    "transpile_source",
    "execute_source",
    "start_interactive_repl",
    "WebRenderer",
    "render_web_from_source",
    "validate_program_ui",
    "CocehodeError",
    "CocehodeStyleError",
    "__version__",
]
