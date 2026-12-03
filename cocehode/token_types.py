"""
Token definitions for the Cocehode programming language.
"""

from enum import Enum, auto
from dataclasses import dataclass
from typing import Any, Optional


class TokenType(Enum):
    # Keywords
    KEYWORD_NIL = auto()           # nil
    KEYWORD_UMPAMA = auto()        # umpama
    KEYWORD_NAMUN_KALAU = auto()   # namun kalau
    KEYWORD_SELAIN_ITU = auto()    # selain itu
    KEYWORD_DAN = auto()           # dan
    KEYWORD_ATAU = auto()          # atau
    KEYWORD_BUKAN = auto()         # bukan
    KEYWORD_BENAR = auto()         # benar
    KEYWORD_SALAH = auto()         # salah
    KEYWORD_KOSONG = auto()        # kosong

    # Built-in Function Keywords
    KEYWORD_SPILL = auto()         # spill
    KEYWORD_MASUKKIN = auto()      # masukkin
    KEYWORD_BUL = auto()           # bul
    KEYWORD_DES = auto()           # des
    KEYWORD_PANJANG = auto()       # panjang

    # Extended Control Flow / Loop Keywords
    KEYWORD_SELAMA = auto()        # selama (while)
    KEYWORD_UNTUK = auto()         # untuk (for)
    KEYWORD_DALAM = auto()         # dalam (in)
    KEYWORD_FUNGSI = auto()        # fungsi (def)
    KEYWORD_KEMBALIKAN = auto()    # kembalikan (return)
    KEYWORD_BERHENTI = auto()      # berhenti (break)
    KEYWORD_LANJUT = auto()        # lanjut (continue)

    # Visual Syntax & UI Component Keywords
    KEYWORD_BLOK = auto()          # blok
    KEYWORD_TOMBOL_S = auto()      # tombol-s
    KEYWORD_TOMBOL_D = auto()      # tombol-d
    KEYWORD_KELAS = auto()         # kelas
    KEYWORD_KELAS_TEKS = auto()    # kelas-teks
    KEYWORD_POSISI = auto()        # posisi
    KEYWORD_WARNA = auto()         # warna
    KEYWORD_UKURAN = auto()        # ukuran
    KEYWORD_NAMA = auto()          # nama
    KEYWORD_TENGAH = auto()        # tengah

    # Literals
    INTEGER_LITERAL = auto()       # .<digits> e.g. .75, .12, .0
    FLOAT_LITERAL = auto()         # <digits>.<digits> e.g. 9.5, 0.75
    GHOST_VALUE = auto()           # Bare digits without leading dot e.g. 75, 12
    STRING_LITERAL = auto()        # "text" or 'text'
    IDENTIFIER = auto()            # Variable or function names

    # Operators
    ASSIGN = auto()                # =
    PLUS = auto()                  # +
    MINUS = auto()                 # -
    STAR = auto()                  # *
    SLASH = auto()                 # /
    PERCENT = auto()               # %

    # Comparisons
    EQ = auto()                    # ==
    NEQ = auto()                   # !=
    LT = auto()                    # <
    GT = auto()                    # >
    LTE = auto()                   # <=
    GTE = auto()                   # >=

    # Delimiters
    LPAREN = auto()                # (
    RPAREN = auto()                # )
    LBRACKET = auto()              # [
    RBRACKET = auto()              # ]
    LBRACE = auto()                # {
    RBRACE = auto()                # }
    COMMA = auto()                 # ,
    COLON = auto()                 # :
    DOT = auto()                   # .

    # Layout & File Structure
    NEWLINE = auto()
    INDENT = auto()
    DEDENT = auto()
    EOF = auto()


@dataclass
class Token:
    type: TokenType
    value: Any
    line: int
    column: int
    raw: str = ""

    def __repr__(self) -> str:
        return f"Token({self.type.name}, value={self.value!r}, line={self.line}, col={self.column})"
