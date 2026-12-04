"""
Interactive Colorful REPL for the Cocehode programming language.
Features real-time syntax highlighting, intelligent auto-completion,
dynamic variable suggestions, multi-line support, and persistent history.
"""

import os
import sys
from typing import Dict, Any, List

from pygments.lexer import RegexLexer, words
from pygments.token import (
    Keyword,
    Name,
    String,
    Number,
    Operator,
    Punctuation,
    Comment,
    Whitespace,
)

from prompt_toolkit import PromptSession
from prompt_toolkit.completion import Completer, Completion
from prompt_toolkit.formatted_text import HTML
from prompt_toolkit.history import FileHistory
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.lexers import PygmentsLexer
from prompt_toolkit.patch_stdout import patch_stdout
from prompt_toolkit.styles import style_from_pygments_dict, merge_styles, Style

from cocehode import __version__, transpile_source, get_runtime_globals
from cocehode.lexer import Lexer, LexerError
from cocehode.parser import Parser, ParserError
from cocehode.transpiler import Transpiler
from cocehode.updates import start_update_notice


# ============================================================================
# 1. Pygments Lexer for Cocehode Syntax Highlighting
# ============================================================================

class CocehodeLexer(RegexLexer):
    """
    Pygments Lexer for real-time syntax highlighting in Cocehode REPL.
    """
    name = "Cocehode"
    aliases = ["cocehode", "coce"]
    filenames = ["*.coce"]

    tokens = {
        "root": [
            # Whitespace
            (r"\s+", Whitespace),

            # Comments: # or //
            (r"(#|//).*$", Comment.Single),

            # Multi-word keywords (prioritized before single words)
            (r"\b(namun\s+kalau|selain\s+itu)\b", Keyword),

            # Single-word Keywords
            (
                words(
                    (
                        "nil",
                        "umpama",
                        "dan",
                        "atau",
                        "bukan",
                        "benar",
                        "salah",
                        "kosong",
                        "selama",
                        "untuk",
                        "dalam",
                        "fungsi",
                        "kembalikan",
                        "berhenti",
                        "lanjut",
                    ),
                    prefix=r"\b",
                    suffix=r"\b",
                ),
                Keyword,
            ),

            # Built-in Functions
            (
                words(
                    ("spill", "masukkin", "bul", "des", "panjang"),
                    prefix=r"\b",
                    suffix=r"\b",
                ),
                Name.Builtin,
            ),

            # REPL special commands
            (
                words(
                    ("bantuan", "help", "variabel", "keluar", "exit"),
                    prefix=r"\b",
                    suffix=r"\b",
                ),
                Name.Builtin.Pseudo,
            ),

            # Numeric Literals:
            # 1. Explicit Integer Literals with leading dot (.<digits>): .12, .75, .100
            (r"\.\d+", Number.Integer),

            # 2. Decimal / Float Literals (<digits>.<digits>): 9.5, 0.75, 120.45
            (r"\d+\.\d+", Number.Float),

            # 3. Ghost Values / Bare Numbers (<digits>): 10, 42, 75
            (r"\b\d+\b", Number),

            # Strings
            (r'"(\\\\|\\"|[^"])*"', String.Double),
            (r"'(\\\\|\\'|[^'])*'", String.Single),

            # Operators
            (r"(==|!=|<=|>=|<|>|=|\+|-|\*|/|%)", Operator),

            # Delimiters and Punctuation (colons, parentheses, brackets, commas)
            (r"(:|\(|\)|\[|\]|,)", Punctuation),

            # Identifiers & Variables
            (r"[a-zA-Z_]\w*", Name.Variable),
        ]
    }


# ============================================================================
# 2. Color Theme & Styling
# ============================================================================

COCEHODE_PYGMENTS_STYLE = {
    # 1. Keywords (nil, umpama, namun kalau, selain itu): Bold Yellow
    Keyword: "bold #f1fa8c",

    # 2. Built-in Functions (spill, masukkin, bul, des): Cyan
    Name.Builtin: "bold #8be9fd",
    Name.Builtin.Pseudo: "bold #50fa7b",

    # 3. Explicit Integer Literals (.12, .75, .100): Magenta / Purple
    Number.Integer: "bold #bd93f9",

    # 4. Decimal / Float Literals (9.5, 87.5): Orange / Gold
    Number.Float: "bold #ffb86c",

    # 5. Strings ("text" or 'text'): Bright Green
    String: "#50fa7b",
    String.Double: "#50fa7b",
    String.Single: "#50fa7b",

    # 6. Ghost Values / Raw Numbers (10, 42): Light Gray or White
    Number: "#f8f8f2",

    # 7. Operators & Delimiters (=, +, -, *, /, >=, <=, ==, :): White / Bold
    Operator: "bold #ffffff",
    Punctuation: "bold #ffffff",

    # Comments and variable identifiers
    Comment: "italic #6272a4",
    Comment.Single: "italic #6272a4",
    Name.Variable: "#e6e6e6",
}

COCEHODE_UI_STYLE = Style.from_dict({
    # Prompt colors
    "prompt": "bold #8be9fd",
    "prompt.name": "bold #8be9fd",
    "prompt.arrow": "bold #f1fa8c",
    "continuation": "bold #6272a4",

    # Auto-completion dropdown menu
    "completion-menu.completion": "bg:#282a36 #f8f8f2",
    "completion-menu.completion.current": "bg:#44475a #50fa7b bold",
    "completion-menu.meta.completion": "bg:#21222c #8be9fd",
    "completion-menu.meta.completion.current": "bg:#44475a #f1fa8c bold",
    "scrollbar.background": "bg:#282a36",
    "scrollbar.button": "bg:#6272a4",
})

COCEHODE_THEME = merge_styles([style_from_pygments_dict(COCEHODE_PYGMENTS_STYLE), COCEHODE_UI_STYLE])


# ============================================================================
# 3. Smart Auto-completion Completer
# ============================================================================

class CocehodeCompleter(Completer):
    """
    Intelligent auto-complete dropdown for Cocehode:
    - Keywords & multi-word syntax
    - Standard functions with parameters
    - Dynamic Variable Auto-complete: Automatically adds newly declared
      variables in the active session into the suggestion list.
    """

    STATIC_SUGGESTIONS = [
        # Keywords
        ("nil", "Kata kunci", "Deklarasi variabel baru (nil x = ...)"),
        ("umpama", "Percabangan", "Blok kondisi if (umpama <kondisi>:)"),
        ("namun kalau", "Percabangan", "Blok alternatif elif (namun kalau <kondisi>:)"),
        ("selain itu", "Percabangan", "Blok default else (selain itu:)"),
        ("dan", "Operator logika", "Logika AND (kondisi1 dan kondisi2)"),
        ("atau", "Operator logika", "Logika OR (kondisi1 atau kondisi2)"),
        ("bukan", "Operator logika", "Logika NOT (bukan kondisi)"),
        ("benar", "Literal boolean", "Nilai logika True"),
        ("salah", "Literal boolean", "Nilai logika False"),
        ("kosong", "Literal kosong", "Nilai None / kosong"),
        ("selama", "Perulangan", "Perulangan while (selama <kondisi>:)"),
        ("untuk", "Perulangan", "Perulangan for (untuk <var> dalam <list>:)"),
        ("dalam", "Kata kunci", "Operator iterasi (dalam)"),
        ("fungsi", "Deklarasi", "Definisi fungsi (fungsi nama(params):)"),
        ("kembalikan", "Fungsi", "Return nilai dari fungsi"),
        ("berhenti", "Kontrol alur", "Hentikan perulangan (break)"),
        ("lanjut", "Kontrol alur", "Lanjutkan ke iterasi berikut (continue)"),

        # Built-in functions
        ("spill()", "Fungsi bawaan", "Cetak output ke terminal"),
        ("masukkin()", "Fungsi bawaan", "Ambil input teks dari user"),
        ("bul()", "Fungsi bawaan", "Cast ke bilangan bulat / int"),
        ("des()", "Fungsi bawaan", "Cast ke desimal / float"),
        ("panjang()", "Fungsi bawaan", "Hitung panjang string atau koleksi"),

        # Special REPL commands
        ("bantuan", "Perintah REPL", "Tampilkan panduan dan cheat sheet sintaks"),
        ("variabel", "Perintah REPL", "Lihat semua variabel aktif di memori"),
        ("keluar", "Perintah REPL", "Keluar dari sesi interaktif"),
        ("help", "Perintah REPL", "Alias untuk perintah bantuan"),
        ("exit", "Perintah REPL", "Alias untuk perintah keluar"),
    ]

    IGNORED_ENV_NAMES = {
        "GhostValue", "spill", "masukkin", "bul", "des", "panjang",
        "get_runtime_globals", "__builtins__", "__file__", "__name__",
        "keluar", "exit", "bantuan", "help", "variabel"
    }

    def __init__(self, env: Dict[str, Any]):
        self.env = env

    def get_completions(self, document, complete_event):
        word = document.get_word_before_cursor(WORD=False)
        line_before = document.current_line_before_cursor.rstrip()

        # Collect dynamic variables from the live active environment
        dynamic_suggestions = []
        for var_name, var_val in self.env.items():
            if var_name.startswith("_") or var_name in self.IGNORED_ENV_NAMES:
                continue

            # Determine human-friendly type name
            if hasattr(var_val, "is_ghost") and var_val.is_ghost:
                type_name = "GhostValue"
            elif isinstance(var_val, int):
                type_name = "Integer"
            elif isinstance(var_val, float):
                type_name = "Float"
            elif isinstance(var_val, str):
                type_name = "String"
            elif isinstance(var_val, bool):
                type_name = "Boolean"
            else:
                type_name = type(var_val).__name__

            val_repr = repr(var_val)
            if len(val_repr) > 25:
                val_repr = val_repr[:22] + "..."

            dynamic_suggestions.append(
                (var_name, "Variabel Aktif", f"{type_name} = {val_repr}")
            )

        # Multi-word special case for "namun kalau" and "selain itu"
        if line_before.endswith("namun"):
            yield Completion(
                text="kalau",
                start_position=0,
                display="kalau",
                display_meta="[Percabangan] Lengkapi 'namun kalau'",
            )
            return

        if line_before.endswith("selain"):
            yield Completion(
                text="itu",
                start_position=0,
                display="itu",
                display_meta="[Percabangan] Lengkapi 'selain itu'",
            )
            return

        all_suggestions = self.STATIC_SUGGESTIONS + dynamic_suggestions

        for text, category, meta in all_suggestions:
            clean_lookup = text.rstrip("()")
            # Match if current word is a prefix or contained
            if not word or clean_lookup.lower().startswith(word.lower()) or (word.lower() in clean_lookup.lower()):
                yield Completion(
                    text=text,
                    start_position=-len(word),
                    display=text,
                    display_meta=f"[{category}] {meta}",
                )


# ============================================================================
# 4. Helper Displays (Cheat Sheet & Active Variables Table)
# ============================================================================

def show_cheat_sheet() -> None:
    """Print a colorful, formatted cheat sheet of Cocehode syntax."""
    cyan = "\033[96m"
    yellow = "\033[93m"
    green = "\033[92m"
    magenta = "\033[95m"
    bold = "\033[1m"
    reset = "\033[0m"

    print(f"""
{cyan}{bold}+=============================================================================+
|                   PANDUAN & CHEAT SHEET SINTAKS COCEHODE                    |
+=============================================================================+{reset}

  {yellow}{bold}[1] DEKLARASI VARIABEL:{reset}
     {yellow}nil{reset} <nama> = <ekspresi>
     {green}Contoh:{reset} nil nama = "Khayz"
             nil ipk = 3.95
             nil umur = .21

  {magenta}{bold}[2] TIPE DATA NUMERIK & NILAI UNIK:{reset}
     {magenta}.<angka>{reset}           Integer Bulat (Leading Dot)  -> .75, .12, .0, .100
     {yellow}<angka>.<angka>{reset}   Float Desimal (Middle Dot)   -> 9.5, 0.75, 120.45
     {bold}<angka polos>{reset}     GhostValue (Riset Khusus)    -> 75, 12, 100

  {cyan}{bold}[3] FUNGSI BAWAAN (BUILT-IN):{reset}
     {cyan}spill(...){reset}             Mencetak output ke layar (print)
     {cyan}masukkin("prompt"){reset}    Membaca input teks dari pengguna (input)
     {cyan}bul(val){reset}              Cast ke bilangan bulat (int)
     {cyan}des(val){reset}              Cast ke desimal (float)
     {cyan}panjang(koleksi){reset}      Menghitung panjang string/array (len)

  {yellow}{bold}[4] STRUKTUR PERCABANGAN (KONDISI):{reset}
     {yellow}umpama{reset} <kondisi>:
         spill("kondisi terpenuhi")
     {yellow}namun kalau{reset} <kondisi>:
         spill("kondisi alternatif")
     {yellow}selain itu{reset}:
         spill("kondisi default")

  {green}{bold}[5] PERULANGAN & FUNGSI:{reset}
     {yellow}selama{reset} <kondisi>:            -> Perulangan while
     {yellow}untuk{reset} i {yellow}dalam{reset} [.1, .2, .3]:  -> Perulangan for
     {yellow}fungsi{reset} tambah(a, b):         -> Definisi fungsi def
         {yellow}kembalikan{reset} a + b          -> Return value

  {bold}[6] PERINTAH REPL KHUSUS:{reset}
     {bold}variabel{reset}                       Lihat semua variabel aktif dalam memori
     {bold}bantuan{reset} (atau {bold}help{reset})           Tampilkan panduan cheat sheet ini
     {bold}keluar{reset} (atau {bold}exit{reset})            Keluar dari interactive REPL
""")


def show_active_variables(env: Dict[str, Any]) -> None:
    """Display all currently stored user variables in active memory."""
    ignored = CocehodeCompleter.IGNORED_ENV_NAMES
    vars_list = []

    for k, v in env.items():
        if k.startswith("_") or k in ignored:
            continue
        if hasattr(v, "is_ghost") and v.is_ghost:
            type_label = "GhostValue"
        elif isinstance(v, int):
            type_label = "Integer (.XX)"
        elif isinstance(v, float):
            type_label = "Float (Desimal)"
        elif isinstance(v, str):
            type_label = "String (Teks)"
        elif isinstance(v, bool):
            type_label = "Boolean"
        else:
            type_label = type(v).__name__
        vars_list.append((k, type_label, repr(v)))

    cyan = "\033[96m"
    bold = "\033[1m"
    reset = "\033[0m"

    if not vars_list:
        print(f"\n{cyan}[Info] Belum ada variabel dalam memori.{reset} Ketik {bold}nil <nama> = <nilai>{reset} untuk membuat variabel.\n")
        return

    print(f"\n{cyan}{bold}[+] DAFTAR VARIABEL AKTIF DALAM SESI REPL:{reset}")
    print("+-----------------------+-----------------------+--------------------------------------------+")
    print("| NAMA VARIABEL         | TIPE DATA             | NILAI AKTIF                                |")
    print("+-----------------------+-----------------------+--------------------------------------------+")
    for name, vtype, val in sorted(vars_list, key=lambda x: x[0]):
        print(f"| {name:<21} | {vtype:<21} | {val:<42} |")
    print("+-----------------------+-----------------------+--------------------------------------------+\n")


# ============================================================================
# 5. Interactive REPL Runner
# ============================================================================

def start_interactive_repl() -> None:
    """
    Launch the high-performance colorful Cocehode REPL with prompt_toolkit.
    """
    history_file = os.path.expanduser("~/.cocehode_history")
    history = FileHistory(history_file)

    env = get_runtime_globals()
    env["__name__"] = "__main__"
    env["keluar"] = lambda: sys.exit(0)
    env["exit"] = lambda: sys.exit(0)

    completer = CocehodeCompleter(env)
    pygments_lexer = PygmentsLexer(CocehodeLexer)

    # Key bindings for intelligent multi-line block editing
    kb = KeyBindings()

    @kb.add("enter")
    def _(event):
        buffer = event.current_buffer
        text = buffer.document.text
        current_line = buffer.document.current_line
        lines = text.split("\n")

        # 1. If line ends with a colon ':', automatically indent 4 spaces
        if current_line.rstrip().endswith(":"):
            current_indent = len(current_line) - len(current_line.lstrip())
            next_indent = " " * (current_indent + 4)
            buffer.insert_text("\n" + next_indent)
            return

        # 2. If currently inside a multi-line block
        if len(lines) > 1:
            # If the user is on a non-empty line, continue with current indent
            if current_line.strip():
                indent = " " * (len(current_line) - len(current_line.lstrip()))
                buffer.insert_text("\n" + indent)
                return
            else:
                # If on a blank line, submit and execute the multi-line block!
                buffer.validate_and_handle()
                return

        # 3. Single-line expression, statement, or command: execute immediately!
        buffer.validate_and_handle()

    session = PromptSession(
        lexer=pygments_lexer,
        completer=completer,
        style=COCEHODE_THEME,
        history=history,
        key_bindings=kb,
        complete_while_typing=True,
        multiline=True,
    )

    # Colorful ASCII banner
    banner = rf"""
  ____ ___   ____ _____ _   _  ___  ____  _____ 
 / ___/ _ \ / ___| ____| | | |/ _ \|  _ \| ____|
| |  | | | | |   |  _| | |_| | | | | | | |  _|  
| |__| |_| | |___| |___|  _  | |_| | |_| | |___ 
 \____\___/ \____|_____|_| |_|\___/|____/|_____|
  COCEHODE v{__version__} - Interactive Colorful REPL
  Syntax Highlighting & Intelligent Autocomplete Active!
  Ketik 'bantuan' untuk panduan, 'variabel' untuk memori, 'keluar' untuk selesai.
"""
    print(banner)
    update_notice = start_update_notice()

    prompt_prefix = HTML("<ansicyan><b>COCEHODE</b></ansicyan> <ansiyellow><b>&gt;</b></ansiyellow> ")
    continuation_prefix = HTML("<ansibrightblack><b>...   </b></ansibrightblack>")

    while True:
        try:
            with patch_stdout():
                user_input = session.prompt(
                    prompt_prefix,
                    prompt_continuation=lambda width, line_number, is_soft_wrap: continuation_prefix,
                )
        except (EOFError, KeyboardInterrupt):
            print("\nSampai jumpa!")
            break

        code = user_input.strip()
        if not code:
            continue

        # Handle special commands
        if code in ("keluar", "keluar()", "exit", "exit()"):
            print("Sampai jumpa!")
            break

        if code in ("bantuan", "bantuan()", "help", "help()"):
            show_cheat_sheet()
            continue

        if code in ("variabel", "variabel()"):
            show_active_variables(env)
            continue

        # Try evaluating as an expression first (to print output like Python's interactive mode)
        evaluated_as_expr = False
        try:
            tokens = Lexer(code).tokenize()
            parser = Parser(tokens)
            expr_ast = parser._parse_expression()
            parser._skip_newlines()
            # If input consists strictly of a single expression ending at EOF
            if parser._peek().type == parser.tokens[-1].type:
                transpiler = Transpiler(include_runtime=False)
                py_expr = transpiler._visit(expr_ast)
                result = eval(py_expr, env)
                if result is not None:
                    env["_"] = result
                    print(f"=> {result!r}")
                evaluated_as_expr = True
        except Exception:
            evaluated_as_expr = False

        if evaluated_as_expr:
            continue

        # Execute as statement / program block
        try:
            py_code = transpile_source(code, include_runtime=False)
            exec(compile(py_code, "<repl>", "exec"), env)
        except Exception as e:
            from cocehode.errors import humanize_exception
            print(humanize_exception(e, source_code=code, file_path="<repl>"))

    update_notice.set()


if __name__ == "__main__":
    start_interactive_repl()
