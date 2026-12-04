"""Render the optional static agency template from Cocehode declarations."""

from base64 import b64encode
from functools import lru_cache
from html import escape
from pathlib import Path
import re
from string import Template
from typing import Optional
from urllib.parse import urlsplit

from cocehode.errors import CocehodeStyleError
from cocehode.parser import CallNode, ExprStmtNode, IdentifierNode, ProgramNode, StringLiteralNode


ASSETS = Path(__file__).with_name("site_assets")

SIGNATURES = {
    "situs_agensi": 'situs_agensi("Nama agensi", "Kota, Provinsi")',
    "beranda": 'beranda("Judul", "Judul aksen", "Deskripsi")',
    "layanan": 'layanan("web", "Nama layanan", "Deskripsi")',
    "portofolio": 'portofolio("Judul proyek", "Deskripsi", "https://contoh.id")',
    "kontak": 'kontak("Judul ajakan", "Deskripsi", "halo@contoh.id")',
}

ICONS = {
    "web": '<rect x="3" y="4.5" width="18" height="15" rx="2"/><path d="M3 9h18M7 13h4m-4 3h7"/>',
    "aplikasi": '<rect x="3" y="3" width="7" height="7" rx="1.3"/><rect x="14" y="3" width="7" height="7" rx="1.3"/>'
                '<rect x="3" y="14" width="7" height="7" rx="1.3"/><path d="M14 17.5h7m-3.5-3.5v7"/>',
    "otomasi": '<path d="m13 2-8 12h6l-1 8 9-12h-6l1-8Z"/>',
}


def _named_call(statement) -> Optional[CallNode]:
    if isinstance(statement, ExprStmtNode) and isinstance(statement.expr, CallNode):
        if isinstance(statement.expr.callee, IdentifierNode):
            return statement.expr
    return None


@lru_cache(maxsize=1)
def _site_assets():
    template = Template((ASSETS / "agency.html").read_text(encoding="utf-8"))
    font = b64encode((ASSETS / "outfit-latin.woff2").read_bytes()).decode("ascii")
    fox = b64encode((ASSETS / "agency-fox.webp").read_bytes()).decode("ascii")
    css = (ASSETS / "agency.css").read_text(encoding="utf-8")
    license_text = (ASSETS / "OUTFIT-OFL.txt").read_text(encoding="utf-8")
    font_css = (
        f"/* {license_text} */\n"
        "@font-face{font-family:Outfit;font-style:normal;font-weight:400 900;font-display:swap;"
        f"src:url(data:font/woff2;base64,{font}) format('woff2');}}"
    )
    return template, font_css + css, "data:image/webp;base64," + fox


def _service_card(icon: str, title: str, description: str) -> str:
    return f"""
        <article class="service-card">
            <span class="service-icon" aria-hidden="true"><svg viewBox="0 0 24 24">{ICONS[icon]}</svg></span>
            <h3>{escape(title)}</h3>
            <p>{escape(description)}</p>
        </article>"""


def render_agency_site(program: ProgramNode) -> Optional[str]:
    if not program.statements:
        return None
    first = _named_call(program.statements[0])
    if first is None or first.callee.name != "situs_agensi":
        return None

    sections = {}
    cards = []
    for statement in program.statements:
        call = _named_call(statement)
        if call is None or call.callee.name not in SIGNATURES:
            raise CocehodeStyleError(
                "Perintah ini tidak tersedia dalam templat situs agensi.",
                solution="Gunakan situs_agensi(), beranda(), layanan(), portofolio(), dan kontak().",
                line=statement.line,
            )
        section = call.callee.name
        expected_count = 2 if section == "situs_agensi" else 3
        if len(call.args) != expected_count or any(
            not isinstance(argument, StringLiteralNode) or not argument.value.strip()
            for argument in call.args
        ):
            raise CocehodeStyleError(
                f"{section}() memerlukan {expected_count} teks dalam tanda kutip.",
                solution=SIGNATURES[section],
                line=call.line,
            )
        values = [argument.value.strip() for argument in call.args]
        if section == "layanan":
            if values[0] not in ICONS:
                raise CocehodeStyleError(
                    "Ikon layanan belum dikenal. Pilih web, aplikasi, atau otomasi.",
                    solution=SIGNATURES[section],
                    line=call.line,
                )
            cards.append(_service_card(*values))
        elif section in sections:
            raise CocehodeStyleError(f"Tuliskan {section}() satu kali saja.", line=call.line)
        else:
            sections[section] = (call.line, values)

    for section in ("beranda", "layanan", "portofolio", "kontak"):
        if section not in sections and (section != "layanan" or not cards):
            raise CocehodeStyleError(
                f"Bagian {section}() belum ditulis.", solution=SIGNATURES[section], line=first.line,
            )
    _, (brand, location) = sections["situs_agensi"]
    _, (headline, emphasis, introduction) = sections["beranda"]
    case_line, (project, case_summary, case_url) = sections["portofolio"]
    contact_line, (invitation, contact_summary, email) = sections["kontak"]
    try:
        destination = urlsplit(case_url)
        valid_case_url = destination.scheme == "https" and destination.hostname and not destination.username
    except ValueError:
        valid_case_url = False
    if not valid_case_url:
        raise CocehodeStyleError("Tautan portofolio harus berupa alamat HTTPS.", line=case_line)
    if not re.fullmatch(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", email, re.ASCII):
        raise CocehodeStyleError("Alamat email kontak belum valid.", line=contact_line)

    template, css, image_url = _site_assets()
    return template.substitute(
        brand=escape(brand), location=escape(location), headline=escape(headline),
        emphasis=escape(emphasis), introduction=escape(introduction), cards="".join(cards),
        project=escape(project), case_summary=escape(case_summary), case_url=escape(case_url, quote=True),
        invitation=escape(invitation), contact_summary=escape(contact_summary), email=escape(email, quote=True),
        css=css, hero_image=image_url,
    )
