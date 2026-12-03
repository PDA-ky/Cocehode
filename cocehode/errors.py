"""
Humanized Custom Error Handling for Cocehode.
Translates technical runtime and syntax errors into beginner-friendly Bahasa Indonesia
with line numbers, code snippets, caret pointers, and actionable solutions.
"""

import os
import re
import sys
import traceback
from typing import Optional, Tuple


class CocehodeError(Exception):
    """Base class for all humanized Cocehode errors."""

    def __init__(
        self,
        title: str,
        message: str,
        solution: str,
        line: int = 0,
        column: int = 0,
        code_snippet: str = "",
        file_path: str = "",
    ):
        super().__init__(message)
        self.title = title
        self.message = message
        self.solution = solution
        self.line = line
        self.column = column
        self.code_snippet = code_snippet
        self.file_path = file_path


class CocehodeValueError(CocehodeError):
    """Raised when data type conversion fails (e.g. bul or des)."""
    pass


class CocehodeNameError(CocehodeError):
    """Raised when an undeclared variable is accessed."""
    pass


class CocehodeZeroDivisionError(CocehodeError):
    """Raised on division by zero."""
    pass


class CocehodeTypeError(CocehodeError):
    """Raised when incompatible types are operated on."""
    pass


class CocehodeIndentationError(CocehodeError):
    """Raised when indentation is inconsistent or missing."""
    pass


class CocehodeStyleError(CocehodeError):
    """Raised when style, property, or visual element validation fails."""
    def __init__(
        self,
        message: str,
        solution: str = "Periksa kembali sintaks gaya dan nilai properti yang digunakan.",
        line: int = 0,
        column: int = 0,
        title: str = "Kesalahan Gaya Visual (Style Error)",
        file_path: str = "",
    ):
        super().__init__(
            title=title,
            message=message,
            solution=solution,
            line=line,
            column=column,
            file_path=file_path,
        )


def extract_code_snippet(source_code: str, line_no: int) -> Tuple[str, str]:
    """
    Given source code and a 1-indexed line number, return the code line
    and an intelligent caret pointer string.
    """
    if not source_code or line_no <= 0:
        return "", ""

    lines = source_code.splitlines()
    if 1 <= line_no <= len(lines):
        raw_line = lines[line_no - 1]
        stripped = raw_line.strip()
        leading_spaces = len(raw_line) - len(raw_line.lstrip())

        # Build pointer line
        pointer_len = max(len(stripped), 1)
        pointer = " " * (leading_spaces + 3) + "^" * pointer_len
        formatted_line = f"   {raw_line}"
        return formatted_line, pointer

    return "", ""


def format_humanized_box(
    title: str,
    file_path: str,
    line_no: int,
    code_snippet: str,
    pointer: str,
    cause: str,
    solution: str,
) -> str:
    """Format an error into a clean, humanized box in Bahasa Indonesia."""
    file_display = os.path.basename(file_path) if file_path else "skrip.coce"
    location_str = f"Baris {line_no} di file '{file_display}':" if line_no > 0 else f"Di file '{file_display}':"

    lines = [
        "============================================================",
        f"[EROR COCEHODE] {title}",
        "============================================================",
        location_str,
    ]

    if code_snippet:
        lines.append(code_snippet)
    if pointer:
        lines.append(pointer)

    lines.extend([
        "Penyebab:",
        f"   {cause}",
        "",
        "Solusi:",
        f"   {solution}",
        "============================================================",
    ])

    return "\n".join(lines)


def humanize_exception(
    exc: Exception,
    source_code: Optional[str] = None,
    file_path: Optional[str] = None,
) -> str:
    """
    Inspect an exception (custom or standard Python exception) and format
    it into an informative, friendly message in Bahasa Indonesia.
    """
    line_no = 0
    tb = exc.__traceback__

    # Determine line number from traceback: find caller frame outside internal runtime
    if tb:
        curr_tb = tb
        best_line = None
        while curr_tb:
            frame = curr_tb.tb_frame
            fn = frame.f_code.co_filename
            if file_path and (fn == file_path or os.path.basename(fn) == os.path.basename(file_path)):
                best_line = curr_tb.tb_lineno
            elif not fn.endswith("runtime.py") and not fn.endswith("errors.py"):
                best_line = curr_tb.tb_lineno
            curr_tb = curr_tb.tb_next
        if best_line is not None:
            line_no = best_line
        else:
            line_no = tb.tb_lineno

    # If it's a LexerError or ParserError with explicit line
    if hasattr(exc, "line") and exc.line:
        line_no = exc.line

    # Extract code snippet and pointer if source_code is provided
    code_line = ""
    pointer = ""
    if source_code and line_no > 0:
        code_line, pointer = extract_code_snippet(source_code, line_no)

    # 1. Custom Cocehode Error
    if isinstance(exc, CocehodeError):
        return format_humanized_box(
            title=exc.title,
            file_path=file_path or exc.file_path,
            line_no=line_no or exc.line,
            code_snippet=code_line or exc.code_snippet,
            pointer=pointer,
            cause=exc.message,
            solution=exc.solution,
        )

    # 2. ValueError (e.g. from bul or des conversion)
    if isinstance(exc, ValueError):
        err_str = str(exc)
        if any(p in err_str.lower() for p in ("could not convert", "invalid literal", "string to float", "string to int")):
            # Extract the offending value
            val_match = re.search(r"['\"](.*)['\"]", err_str)
            bad_val = val_match.group(1) if val_match else "input"

            is_float = "float" in err_str.lower()
            func_name = "des()" if is_float else "bul()"
            expected_type = (
                "angka desimal (contoh: 9.5) atau angka bulat (.75)"
                if is_float
                else "angka bulat (contoh: .75 atau 75)"
            )

            cause = (
                f"Nilai '{bad_val}' adalah teks biasa, bukan angka!\n"
                f"   Fungsi '{func_name}' hanya bisa menerima {expected_type}."
            )
            solution = f"Pastikan input yang dimasukkan berupa angka yang valid."
            title = "Gagal Mengubah Tipe Data!"

            # Try to highlight the des(...) or bul(...) call in code line
            if code_line and ("des(" in code_line or "bul(" in code_line):
                call_match = re.search(r"(des|bul)\([^)]*\)", code_line)
                if call_match:
                    start_pos = call_match.start()
                    length = call_match.end() - start_pos
                    pointer = " " * start_pos + "^" * length

            return format_humanized_box(
                title=title,
                file_path=file_path or "",
                line_no=line_no,
                code_snippet=code_line,
                pointer=pointer,
                cause=cause,
                solution=solution,
            )

    # 3. NameError (Undeclared variable)
    if isinstance(exc, NameError):
        err_str = str(exc)
        var_match = re.search(r"name ['\"](\w+)['\"] is not defined", err_str)
        var_name = var_match.group(1) if var_match else "yang dipanggil"

        cause = f"Variabel '{var_name}' belum pernah dideklarasikan!"
        solution = f"Gunakan 'nil {var_name} = ...' terlebih dahulu sebelum memanggil atau menggunakannya."
        title = "Variabel Belum Dibuat!"

        if code_line and var_name in code_line:
            idx = code_line.find(var_name)
            pointer = " " * idx + "^" * len(var_name)

        return format_humanized_box(
            title=title,
            file_path=file_path or "",
            line_no=line_no,
            code_snippet=code_line,
            pointer=pointer,
            cause=cause,
            solution=solution,
        )

    # 4. ZeroDivisionError (Division by zero)
    if isinstance(exc, ZeroDivisionError):
        cause = "Angka tidak bisa dibagi dengan nol (.0 atau 0)!"
        solution = "Pastikan nilai pembagi (angka setelah tanda '/') tidak bernilai nol."
        title = "Pembagian dengan Nol!"

        if code_line and "/" in code_line:
            idx = code_line.find("/")
            pointer = " " * idx + "^"

        return format_humanized_box(
            title=title,
            file_path=file_path or "",
            line_no=line_no,
            code_snippet=code_line,
            pointer=pointer,
            cause=cause,
            solution=solution,
        )

    # 5. TypeError (Incompatible types)
    if isinstance(exc, TypeError):
        err_str = str(exc)
        cause = (
            "Operasi tidak bisa dilakukan pada tipe data yang berbeda!\n"
            f"   Detail: {err_str}"
        )
        solution = (
            "Jika ingin menggabungkan teks dengan angka, gunakan 'spill(a, b)' dengan tanda koma,\n"
            "   atau pastikan kedua sisi operator memiliki tipe data yang cocok."
        )
        title = "Tipe Data Tidak Cocok!"

        return format_humanized_box(
            title=title,
            file_path=file_path or "",
            line_no=line_no,
            code_snippet=code_line,
            pointer=pointer,
            cause=cause,
            solution=solution,
        )

    # 6. Indentation / LexerError / ParserError
    from cocehode.lexer import LexerError
    from cocehode.parser import ParserError

    if isinstance(exc, (LexerError, ParserError)):
        err_str = str(exc)
        if "indentation" in err_str.lower() or "indent" in err_str.lower():
            title = "Kesalahan Indentasi!"
            cause = "Blok kode di bawah 'umpama:', 'namun kalau:', 'selain itu:', atau 'fungsi:' harus menjorok 4 spasi ke dalam!"
            solution = "Gunakan 4 spasi yang konsisten di awal setiap baris dalam blok percabangan atau fungsi."
        else:
            title = "Kesalahan Tata Bahasa (Sintaks)!"
            cause = getattr(exc, "message", str(exc))
            solution = "Periksa kembali ejaan kata kunci, tanda titik dua ':', atau penutup tanda kurung."

        return format_humanized_box(
            title=title,
            file_path=file_path or "",
            line_no=line_no,
            code_snippet=code_line,
            pointer=pointer,
            cause=cause,
            solution=solution,
        )

    # Fallback generic exception
    return format_humanized_box(
        title="Terjadi Eror Saat Menjalankan Program!",
        file_path=file_path or "",
        line_no=line_no,
        code_snippet=code_line,
        pointer=pointer,
        cause=str(exc),
        solution="Periksa kembali baris kode terkait dan pastikan semua nilai sudah benar.",
    )
