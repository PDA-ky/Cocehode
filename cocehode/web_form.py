"""Serve Cocehode input programs as local browser forms."""

from dataclasses import dataclass
from errno import EADDRINUSE
from functools import partial
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from io import StringIO
from math import isfinite
from pathlib import Path
from secrets import compare_digest, token_urlsafe
import socket
from typing import Dict, Iterator, Optional, Tuple, Union
from urllib.parse import parse_qs

from cocehode.errors import CocehodeStyleError, humanize_exception
from cocehode.lexer import Lexer, LexerError
from cocehode.parser import (
    CallNode, IdentifierNode, Parser, ParserError, ProgramNode, StringLiteralNode, UIElementNode, VarDeclNode,
)
from cocehode.runtime import get_runtime_globals
from cocehode.transpiler import Transpiler
from cocehode.web_renderer import WebRenderer, render_web_from_source


FORM_CSS = """
.cocohode-form-page {
    max-width: 540px;
    margin: auto;
    padding: clamp(18px, 5vw, 36px);
    border: 1px solid #e2e8f0;
    border-radius: 16px;
    background: #fff;
    box-shadow: 0 10px 24px #0f172a12;
    line-height: 1.5;
    overflow-wrap: anywhere;
}
.cocohode-form-page > p { margin-top: 8px; }
.cocohode-form { display: grid; gap: 16px; margin-top: 22px; }
.cocohode-form-label { display: grid; gap: 6px; font-weight: 600; }
.cocohode-form-label input {
    width: 100%;
    min-width: 0;
    padding: 10px 12px;
    border: 1px solid #64748b;
    border-radius: 8px;
    font: inherit;
    font-weight: 400;
}
.cocohode-form input:focus-visible, .cocohode-form button:focus-visible {
    outline: 3px solid #4338ca;
    outline-offset: 3px;
}
.cocohode-form-result { margin-top: 20px; }
.cocohode-form-result output { display: block; white-space: pre-wrap; }
.cocohode-form-error { color: #991b1b; }
"""


def _call_name(node) -> Optional[str]:
    if isinstance(node, CallNode) and isinstance(node.callee, IdentifierNode):
        return node.callee.name
    return None


def iter_form_inputs(program: ProgramNode) -> Iterator[Tuple[VarDeclNode, CallNode, Optional[str]]]:
    """Find top-level declarations that use browser form input."""
    for stmt in program.statements:
        if not isinstance(stmt, VarDeclNode):
            continue
        expr = stmt.value
        cast = _call_name(expr)
        if cast in ("bul", "des") and len(expr.args) == 1:
            expr = expr.args[0]
        else:
            cast = None
        if isinstance(expr, CallNode) and _call_name(expr) == "masukkin":
            yield stmt, expr, cast


@dataclass(frozen=True)
class FormField:
    name: str
    label: str
    cast: Optional[str]

    def normalize(self, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError(f"Isi kolom {self.label} terlebih dahulu.")
        if self.cast == "des":
            value = value.replace(",", ".")
            try:
                if isfinite(float(value)):
                    return value
            except ValueError:
                pass
            raise ValueError(f"Isi kolom {self.label} dengan angka, misalnya 85 atau 85.5.")
        if self.cast == "bul":
            try:
                int(value)
            except ValueError:
                raise ValueError(f"Isi kolom {self.label} dengan bilangan bulat.") from None
        return value

    def render(self, value: str) -> str:
        field_type = 'type="text"' if self.cast is None else 'type="number"'
        step = ' step="any"' if self.cast == "des" else ""
        return (
            f'<label class="cocohode-form-label">{escape(self.label)}'
            f'<input {field_type}{step} name="{escape(self.name)}" value="{escape(value)}" required>'
            f'</label>'
        )


class WebForm:
    def __init__(self, source: Union[str, ProgramNode], title: str):
        ast = Parser(Lexer(source).tokenize()).parse(visual_text=True) if isinstance(source, str) else source
        self.renderer = WebRenderer(ast, title=title)
        self.fields = []
        for stmt, expr, cast in iter_form_inputs(ast):
            if len(expr.args) != 1 or not isinstance(expr.args[0], StringLiteralNode) or not expr.args[0].value.strip():
                raise CocehodeStyleError(
                    message="Kolom formulir memerlukan label dalam tanda kutip.",
                    solution='Contoh: nil nama_siswa = masukkin("Nama")',
                    line=stmt.line,
                )
            label = expr.args[0].value
            if stmt.name == "_coce_token" or any(field.name == stmt.name or field.label == label for field in self.fields):
                raise CocehodeStyleError("Nama variabel dan label setiap kolom harus berbeda.", line=stmt.line)
            self.fields.append(FormField(stmt.name, label, cast))

        if not self.fields:
            raise CocehodeStyleError(
                message="Formulir belum memiliki kolom isian.",
                solution='Tambahkan deklarasi seperti nil nama_siswa = masukkin("Nama").',
            )

        logic = ProgramNode([stmt for stmt in ast.statements if not isinstance(stmt, UIElementNode)])
        self.code = compile(Transpiler(include_runtime=False).transpile(logic), "<formulir-cocehode>", "exec")

    def submit(self, values: Dict[str, str]) -> str:
        answers = {field.label: field.normalize(values.get(field.name, "")) for field in self.fields}
        output = StringIO()

        def read_field(prompt: str) -> str:
            if prompt not in answers:
                raise ValueError("Gunakan label masukkin() yang sudah dideklarasikan sebagai kolom.")
            return answers[prompt]

        env = get_runtime_globals()
        env.update(input=read_field, print=partial(print, file=output))
        exec(self.code, env)
        return output.getvalue().rstrip("\n")

    def render(
        self, token: str, values: Optional[Dict[str, str]] = None, *,
        result: Optional[str] = None, error: str = "",
    ) -> str:
        values = values or {}
        intro = []
        buttons = []
        for element in self.renderer.elements:
            rendered = self.renderer.render_element(element)
            (buttons if element.tag == "tombol-s" else intro).append(rendered)
        if not buttons:
            buttons.append(self.renderer.render_element(UIElementNode(tag="tombol-s", content="Kirim")))
        intro_html = "\n".join(intro)
        fields = "\n".join(field.render(values.get(field.name, "")) for field in self.fields)
        feedback = ""
        if error:
            feedback = f'<p class="cocohode-form-error" role="alert">{escape(error)}</p>'
        elif result:
            feedback = f'<div class="cocohode-form-result"><output aria-label="Hasil">{escape(result)}</output></div>'
        canvas = f'''<main class="cocohode-document cocohode-form-page">
{intro_html}
<form class="cocohode-form" method="post" action="/">
    <input type="hidden" name="_coce_token" value="{escape(token)}">
    {fields}
    {" ".join(buttons)}
</form>
{feedback}
</main>'''
        return self.renderer.render_full_html(canvas_html=canvas, extra_css=FORM_CSS)


class _LocalPageHandler(BaseHTTPRequestHandler):
    timeout = 10

    def check_route(self) -> bool:
        allowed_hosts = {f"127.0.0.1:{self.server.server_port}", f"localhost:{self.server.server_port}"}
        if self.headers.get("Host") not in allowed_hosts:
            self.send_error(403)
            return False
        if self.path != "/":
            self.send_error(404)
            return False
        return True

    def send_page(self, page: str, status: int = 200, *, revision: Optional[str] = None) -> None:
        body = page.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        if revision is not None:
            self.send_header("ETag", f'"{revision}"')
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)


DEFAULT_PREVIEW_PORT = 8765


class _LocalHTTPServer(HTTPServer):
    def server_bind(self) -> None:
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            self.allow_reuse_address = False
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


def _make_local_server(handler, port: Optional[int]) -> HTTPServer:
    if port is not None:
        return _LocalHTTPServer(("127.0.0.1", port), handler)
    try:
        return _LocalHTTPServer(("127.0.0.1", DEFAULT_PREVIEW_PORT), handler)
    except OSError as exc:
        if exc.errno != EADDRINUSE and getattr(exc, "winerror", None) not in (10048, 10013):
            raise
    return _LocalHTTPServer(("127.0.0.1", 0), handler)


LIVE_RELOAD = """<script data-revision="REVISION">
const cocehodeRevision = '"' + document.currentScript.dataset.revision + '"';
async function checkCocehodeRevision() {
    try {
        const response = await fetch(location.pathname, {method: "HEAD", cache: "no-store"});
        if (response.ok && response.headers.get("ETag") !== cocehodeRevision) {
            location.reload();
            return;
        }
    } catch (error) {
        // The local server may be restarting.
    }
    window.setTimeout(checkCocehodeRevision, 1000);
}
window.setTimeout(checkCocehodeRevision, 1000);
</script>"""


def make_preview_server(path: Path, port: Optional[int], *, source: str, page: str, title: str) -> HTTPServer:
    """Keep the local preview in sync with the source file."""
    revision = token_urlsafe(12)

    def refresh_page() -> None:
        nonlocal source, page, revision
        try:
            updated_source = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            return
        if updated_source == source:
            return
        source = updated_source
        try:
            page = render_web_from_source(source, title=title)
        except (CocehodeStyleError, LexerError, ParserError) as exc:
            message = humanize_exception(exc, source_code=source, file_path=str(path))
            page = (
                '<!DOCTYPE html><html lang="id"><head><meta charset="UTF-8">'
                '<title>Kesalahan Cocehode</title></head><body>'
                '<h1>Perbaiki kode Cocehode</h1><p>Simpan kembali file setelah diperbaiki.</p>'
                f'<pre>{escape(message)}</pre></body></html>'
            )
        revision = token_urlsafe(12)

    class PreviewHandler(_LocalPageHandler):
        def log_request(self, code="-", size="-") -> None:
            if self.command != "HEAD" or code != 200:
                super().log_request(code, size)

        def do_GET(self) -> None:
            if self.check_route():
                refresh_page()
                script = LIVE_RELOAD.replace("REVISION", revision)
                self.send_page(page.replace("</body>", script + "</body>", 1), revision=revision)

        do_HEAD = do_GET

    return _make_local_server(PreviewHandler, port)


def make_form_server(form: WebForm, port: Optional[int]) -> HTTPServer:
    """Accept requests for a single local form, with a token for submissions."""
    token = token_urlsafe(24)

    class FormHandler(_LocalPageHandler):
        def do_GET(self) -> None:
            if self.check_route():
                self.send_page(form.render(token))

        def do_POST(self) -> None:
            if not self.check_route():
                return
            if self.headers.get_content_type() != "application/x-www-form-urlencoded":
                self.send_error(415)
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= 16_384:
                    raise ValueError
                data = parse_qs(self.rfile.read(length).decode("utf-8"), keep_blank_values=True,
                                errors="strict", max_num_fields=len(form.fields) + 1)
            except (ValueError, UnicodeError):
                self.send_error(400)
                return

            received = data.get("_coce_token", [""])
            if len(received) != 1 or not compare_digest(received[0].encode("utf-8"), token.encode("utf-8")):
                self.send_error(403)
                return
            values = {field.name: data.get(field.name, [""])[0] for field in form.fields}
            try:
                result = form.submit(values)
            except ValueError as exc:
                self.send_page(form.render(token, values, error=str(exc)), status=400)
            except Exception:
                self.send_page(form.render(token, values, error="Logika Cocehode gagal dijalankan."), status=500)
            else:
                self.send_page(form.render(token, values, result=result))

    return _make_local_server(FormHandler, port)
