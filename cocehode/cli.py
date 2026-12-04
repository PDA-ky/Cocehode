"""
Command Line Interface (CLI) and REPL for the Cocehode programming language.
"""

import argparse
import os
import shutil
import sys
from typing import Optional, Tuple

from cocehode import __version__, transpile_source, get_runtime_globals
from cocehode.errors import humanize_exception
from cocehode.lexer import Lexer, LexerError
from cocehode.parser import Parser, ParserError
from cocehode.transpiler import Transpiler
from cocehode.updates import check_for_update, start_update_notice


def resolve_coce_file(file_path: str) -> Tuple[Optional[str], Optional[str]]:
    """
    Resolve given file path using:
    1. Expand user and resolve absolute path.
    2. Check exact path.
    3. Auto-append .coce extension if not present and check.
    Returns (resolved_path, error_message).
    """
    if not file_path or not file_path.strip():
        return None, "Error: Nama file tidak boleh kosong."

    expanded = os.path.expanduser(file_path.strip())
    abs_path = os.path.abspath(expanded)

    # 1. Check exact path
    if os.path.isfile(abs_path):
        return abs_path, None

    # 2. Check with .coce appended
    if not abs_path.endswith(".coce"):
        with_ext = abs_path + ".coce"
        if os.path.isfile(with_ext):
            return with_ext, None

    # 3. Not found - build humanized informative message
    folder_dir = os.path.dirname(abs_path)
    base_name = os.path.basename(abs_path)
    suggested_name = base_name if base_name.endswith(".coce") else base_name + ".coce"

    error_msg = f"""============================================================
[EROR] File '{base_name}' tidak ditemukan!
============================================================
Dicari di lokasi:
   {folder_dir}

[Tips]:
   1. Pastikan nama file dan foldernya sudah benar.
   2. Buat file baru terlebih dahulu dengan perintah:
      echo spill("Halo Dunia") > {suggested_name}
============================================================"""
    return None, error_msg


def run_file(file_path: str) -> int:
    """Execute a .coce file directly in runtime."""
    resolved_path, err = resolve_coce_file(file_path)
    if not resolved_path:
        print(err, file=sys.stderr)
        return 1

    source = ""
    try:
        with open(resolved_path, "r", encoding="utf-8") as f:
            source = f.read()

        if not source.strip():
            print(f"[Info] File '{os.path.basename(resolved_path)}' masih kosong. Tambahkan kode Cocehode (contoh: spill(\"Halo Dunia\")) untuk melihat hasil eksekusi.")
            return 0

        tokens = Lexer(source).tokenize()
        ast = Parser(tokens).parse()
        from cocehode.parser import UIElementNode, StyleRuleNode
        from cocehode.web_renderer import validate_program_ui

        ui_elements = [s for s in ast.statements if isinstance(s, UIElementNode)]
        style_rules = [s for s in ast.statements if isinstance(s, StyleRuleNode)]
        if ui_elements or style_rules:
            validate_program_ui(ast, source_code=source)

        py_code = transpile_source(source, include_runtime=False)
        env = get_runtime_globals()
        env["__file__"] = resolved_path
        env["__name__"] = "__main__"

        exec(compile(py_code, resolved_path, "exec"), env)

        if ui_elements:
            print(f"[Cocohode Visual Engine] {len(ui_elements)} elemen visual berhasil diproses.")
            print(f"Tips: Jalankan 'cocehode web {os.path.basename(resolved_path)}' untuk melihat tampilan halaman web.")
        return 0

    except Exception as e:
        humanized = humanize_exception(e, source_code=source, file_path=resolved_path)
        print(humanized, file=sys.stderr)
        return 1


def web_file(file_path: str, output_path: Optional[str] = None, open_browser: bool = False) -> int:
    """Compile a .coce file to HTML5 with Visual Syntax Engine and optionally open in browser."""
    resolved_path, err = resolve_coce_file(file_path)
    if not resolved_path:
        print(err, file=sys.stderr)
        return 1

    if output_path is None:
        base, _ = os.path.splitext(resolved_path)
        output_path = base + ".html"
    else:
        output_path = os.path.abspath(os.path.expanduser(output_path))

    source = ""
    try:
        with open(resolved_path, "r", encoding="utf-8") as f:
            source = f.read()

        from cocehode.web_renderer import render_web_from_source

        doc_title = os.path.splitext(os.path.basename(resolved_path))[0].replace("_", " ").title()
        html_content = render_web_from_source(source, title=f"Cocohode - {doc_title}")

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html_content)

        print(f"[Sukses] Berhasil dikompilasi ke halaman web: '{resolved_path}' -> '{output_path}'")
        if open_browser:
            import webbrowser
            webbrowser.open(f"file://{output_path}")
        return 0

    except Exception as e:
        humanized = humanize_exception(e, source_code=source, file_path=resolved_path)
        print(humanized, file=sys.stderr)
        return 1


def build_file(file_path: str, output_path: Optional[str] = None, standalone: bool = False) -> int:
    """Compile a .coce file to Python 3 code or HTML page and save to output file."""
    resolved_path, err = resolve_coce_file(file_path)
    if not resolved_path:
        print(err, file=sys.stderr)
        return 1

    if output_path and (output_path.endswith(".html") or output_path.endswith(".htm")):
        return web_file(file_path, output_path=output_path)

    if output_path is None:
        base, _ = os.path.splitext(resolved_path)
        output_path = base + ".py"
    else:
        output_path = os.path.abspath(os.path.expanduser(output_path))

    source = ""
    try:
        with open(resolved_path, "r", encoding="utf-8") as f:
            source = f.read()

        py_code = transpile_source(source, standalone=standalone, include_runtime=not standalone)

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(py_code)

        print(f"[Sukses] Berhasil dikompilasi: '{resolved_path}' -> '{output_path}'")
        return 0

    except Exception as e:
        humanized = humanize_exception(e, source_code=source, file_path=resolved_path)
        print(humanized, file=sys.stderr)
        return 1


def serve_form_file(file_path: str, port: Optional[int], open_browser: bool = False, *, auto: bool = False) -> int:
    """Run a form on loopback, or preview static pages in automatic mode."""
    from pathlib import Path
    import webbrowser

    from cocehode.web_form import WebForm, iter_form_inputs, make_form_server, make_preview_server
    from cocehode.web_renderer import WebRenderer

    resolved_path, error = resolve_coce_file(file_path)
    if error:
        print(error, file=sys.stderr)
        return 1

    source = ""
    try:
        path = Path(resolved_path)
        source = path.read_text(encoding="utf-8")
        title = path.stem.replace("_", " ").title()
        program = Parser(Lexer(source).tokenize()).parse(visual_text=True)
        if auto and not any(iter_form_inputs(program)):
            title = f"Cocohode - {title}"
            page = WebRenderer(program, title=title).render_full_html()
            local_server = make_preview_server(path, port, source=source, page=page, title=title)
            action = "melihat halaman"
        else:
            form = WebForm(program, title=title)
            local_server = make_form_server(form, port)
            action = "mengisi formulir"

        with local_server as server:
            url = f"http://127.0.0.1:{server.server_port}/"
            print(f"Buka {url} untuk {action}. Tekan Ctrl+C untuk berhenti.", flush=True)
            if open_browser:
                webbrowser.open(url)
            server.serve_forever()
    except KeyboardInterrupt:
        return 0
    except OSError as exc:
        print(f"Gagal menjalankan halaman web: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:
        print(humanize_exception(exc, source_code=source, file_path=resolved_path), file=sys.stderr)
        return 1
    return 0


def install_vscode_extension() -> int:
    """Install the Cocehode language extension to VS Code user extensions directory."""
    package_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.abspath(os.path.join(package_dir, ".."))
    src_dir = os.path.join(project_root, "vscode-cocehode")

    if not os.path.exists(src_dir):
        print(f"[Eror] Folder ekstensi '{src_dir}' tidak ditemukan!", file=sys.stderr)
        return 1

    user_home = os.path.expanduser("~")
    vscode_ext_dir = os.path.join(user_home, ".vscode", "extensions")
    target_dir = os.path.join(vscode_ext_dir, "cocehode-lang")

    try:
        os.makedirs(target_dir, exist_ok=True)
        shutil.copytree(src_dir, target_dir, dirs_exist_ok=True)

        print(f"""============================================================
[SUKSES] Ekstensi VS Code Cocehode Berhasil Terpasang!
============================================================
Lokasi ekstensi:
   {target_dir}

[Langkah Selanjutnya]:
   1. Buka atau Restart aplikasi VS Code kamu.
   2. Buka file '.coce' apa saja.
   3. Sintaks Cocehode akan langsung berwarna indah secara otomatis!
============================================================""")
        return 0
    except Exception as e:
        print(f"[Eror Pemasangan] Gagal menyalin ekstensi: {e}", file=sys.stderr)
        return 1


def start_repl() -> None:
    """Interactive Read-Eval-Print Loop (REPL) for Cocehode."""
    try:
        from cocehode.repl import start_interactive_repl
        start_interactive_repl()
        return
    except ImportError:
        pass

    # Fallback to standard REPL if prompt_toolkit is not installed
    banner = rf"""
  ____ ___   ____ _____ _   _  ___  ____  _____ 
 / ___/ _ \ / ___| ____| | | |/ _ \|  _ \| ____|
| |  | | | | |   |  _| | |_| | | | | | | |  _|  
| |__| |_| | |___| |___|  _  | |_| | |_| | |___ 
 \____\___/ \____|_____|_| |_|\___/|____/|_____|
Cocehode v{__version__} - Interactive REPL (Basic Mode)
Ketik 'keluar()' atau Ctrl+C/Ctrl+D untuk keluar.
"""
    print(banner)
    update_notice = start_update_notice()
    env = get_runtime_globals()
    env["keluar"] = lambda: sys.exit(0)
    env["exit"] = lambda: sys.exit(0)

    while True:
        try:
            line = input("coce> ")
        except (EOFError, KeyboardInterrupt):
            print("\nSampai jumpa!")
            break

        stripped = line.strip()
        if not stripped:
            continue

        if stripped in ("keluar", "keluar()", "exit", "exit()"):
            print("Sampai jumpa!")
            break

        # Check for multi-line block (ends with ':')
        code_lines = [line]
        if stripped.endswith(":"):
            while True:
                try:
                    sub_line = input("...   ")
                except (EOFError, KeyboardInterrupt):
                    break
                if sub_line == "" and (len(code_lines) > 1 and code_lines[-1].strip() == ""):
                    break
                code_lines.append(sub_line)
                if sub_line.strip() == "":
                    break

        full_code = "\n".join(code_lines)

        try:
            try:
                tokens = Lexer(full_code).tokenize()
                parser = Parser(tokens)
                expr_ast = parser._parse_expression()
                parser._skip_newlines()
                if parser._check(parser.tokens[-1].type):  # At EOF
                    transpiler = Transpiler(include_runtime=False)
                    py_expr = transpiler._visit(expr_ast)
                    val = eval(py_expr, env)
                    if val is not None:
                        print(f"=> {val!r}")
                    continue
            except Exception:
                pass

            py_code = transpile_source(full_code, include_runtime=False)
            exec(compile(py_code, "<repl>", "exec"), env)

        except Exception as e:
            print(humanize_exception(e, source_code=full_code, file_path="<repl>"))

    update_notice.set()


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="cocehode",
        description="Cocehode Programming Language: Transpiler, Compiler Engine & CLI",
    )
    parser.add_argument("-v", "--version", action="version", version=f"Cocehode {__version__}")

    subparsers = parser.add_subparsers(dest="command", help="Perintah Cocehode")

    # Command: run
    run_parser = subparsers.add_parser(
        "run",
        help="Jalankan program .coce, halaman statis, atau formulir lokal",
        epilog="Untuk halaman statis atau formulir, gunakan cocehode run web NAMAFILE. Opsi server: --port dan --open.",
    )
    run_parser.add_argument("file", help="Path ke file .coce yang ingin dijalankan")

    # Command: build
    build_parser = subparsers.add_parser("build", help="Kompilasi file .coce menjadi file Python 3 (.py) atau Web (.html)")
    build_parser.add_argument("file", help="Path ke file .coce")
    build_parser.add_argument("-o", "--output", help="Path file output (.py atau .html)")
    build_parser.add_argument(
        "--standalone",
        action="store_true",
        help="Sertakan runtime mandiri di dalam output Python (tanpa dependensi paket cocehode)",
    )

    # Command: web
    web_parser = subparsers.add_parser("web", help="Kompilasi dan buka tampilan web visual (.html)")
    web_parser.add_argument("file", help="Path ke file .coce")
    web_mode = web_parser.add_mutually_exclusive_group()
    web_mode.add_argument("-o", "--output", help="Path file output HTML (.html)")
    web_mode.add_argument("--serve", action="store_true", help="Jalankan formulir Cocehode di browser melalui server lokal")
    web_parser.add_argument("--port", type=int, help="Port lokal untuk run web atau --serve (8765 jika tersedia)")
    web_parser.add_argument("--open", action="store_true", help="Buka langsung di browser")

    # Command: repl
    subparsers.add_parser("repl", help="Mulai sesi interaktif Cocehode REPL")

    update_parser = subparsers.add_parser("update", help="Periksa versi terbaru Cocehode di npm")
    update_parser.add_argument("--version-only", action="store_true", help=argparse.SUPPRESS)
    subparsers.add_parser("upgrade", help="Pasang versi Cocehode terbaru untuk instalasi npm")

    # Command: install-vscode
    subparsers.add_parser(
        "install-vscode",
        help="Pasang ekstensi pewarnaan sintaks Cocehode (.coce) ke VS Code",
    )

    argv = sys.argv[1:]
    # A single file named "web" is still valid for the ordinary run command.
    run_web = argv[:2] == ["run", "web"] and len(argv) > 2 and argv[2:] != ["--"]
    if run_web:
        argv = ["web", *argv[2:]]
    args = parser.parse_args(argv)

    if args.command == "run":
        sys.exit(run_file(args.file))
    elif args.command == "build":
        sys.exit(build_file(args.file, args.output, standalone=args.standalone))
    elif args.command == "web":
        if args.serve:
            sys.exit(serve_form_file(args.file, args.port, open_browser=args.open))
        if run_web and args.output is None:
            sys.exit(serve_form_file(args.file, args.port, open_browser=args.open, auto=True))
        sys.exit(web_file(args.file, args.output, open_browser=args.open))
    elif args.command == "repl":
        start_repl()
    elif args.command == "update":
        sys.exit(check_for_update(quiet=args.version_only))
    elif args.command == "upgrade":
        print("Upgrade otomatis dijalankan dari perintah Cocehode yang dipasang melalui npm.", file=sys.stderr)
        sys.exit(1)
    elif args.command == "install-vscode":
        sys.exit(install_vscode_extension())
    else:
        # Default with no args: launch REPL
        start_repl()


if __name__ == "__main__":
    main()
