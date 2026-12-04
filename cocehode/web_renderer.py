"""
Web Renderer for Cocohode Visual Syntax.
Compiles Cocohode UI elements (blok, tombol-s, tombol-d) and stylesheet rules
into clean, production-ready, accessible, and responsive HTML5 and CSS3.
"""

import html
import re
from itertools import groupby
from typing import Dict, List, Optional, Set, Tuple, Any

from cocehode.errors import CocehodeStyleError
from cocehode.parser import ASTNode, ProgramNode, StyleRuleNode, UIElementNode


VALID_POSITIONS: Set[str] = {
    "atas",
    "tengah",
    "bawah",
    "kiri",
    "kanan",
    "atas-kiri",
    "atas-kanan",
    "bawah-kiri",
    "bawah-kanan",
    "tengah-kiri",
    "tengah-kanan",
}

# https://www.w3.org/TR/css-color-4/#named-colors
NAMED_COLORS = set("""
    aliceblue antiquewhite aqua aquamarine azure beige bisque black blanchedalmond
    blue blueviolet brown burlywood cadetblue chartreuse chocolate coral cornflowerblue
    cornsilk crimson cyan darkblue darkcyan darkgoldenrod darkgray darkgreen darkgrey
    darkkhaki darkmagenta darkolivegreen darkorange darkorchid darkred darksalmon
    darkseagreen darkslateblue darkslategray darkslategrey darkturquoise darkviolet
    deeppink deepskyblue dimgray dimgrey dodgerblue firebrick floralwhite forestgreen
    fuchsia gainsboro ghostwhite gold goldenrod gray green greenyellow grey honeydew
    hotpink indianred indigo ivory khaki lavender lavenderblush lawngreen lemonchiffon
    lightblue lightcoral lightcyan lightgoldenrodyellow lightgray lightgreen lightgrey
    lightpink lightsalmon lightseagreen lightskyblue lightslategray lightslategrey
    lightsteelblue lightyellow lime limegreen linen magenta maroon mediumaquamarine
    mediumblue mediumorchid mediumpurple mediumseagreen mediumslateblue mediumspringgreen
    mediumturquoise mediumvioletred midnightblue mintcream mistyrose moccasin navajowhite
    navy oldlace olive olivedrab orange orangered orchid palegoldenrod palegreen
    paleturquoise palevioletred papayawhipp peachpuff peru pink plum powderblue
    purple rebeccapurple red rosybrown royalblue saddlebrown salmon sandybrown seagreen
    seashell sienna silver skyblue slateblue slategray slategrey snow springgreen
    steelblue tan teal thistle tomato turquoise violet wheat white whitesmoke yellow
    yellowgreen transparent currentcolor
""".split())

COLOR_ALIASES = {
    "putih": "white", "hitam": "black", "merah": "red",
    "biru": "blue", "hijau": "green", "marun": "maroon",
}
COLOR_PROPERTIES = {"warna-teks": "color", "warna-latar": "background-color"}
LENGTH_PROPERTIES = {
    "ruang-dalam": "padding", "ruang-luar": "margin",
    "jarak-antar": "gap", "sudut": "border-radius",
}
TEXT_TAGS = {"h1", "h2", "h3", "h4", "h5", "h6", "p"}

HEX_COLOR_REGEX = re.compile(r"^#([0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")
IDENTIFIER_REGEX = re.compile(r"^[a-zA-Z_][a-zA-Z0-9_-]*$")


def is_valid_color(val: Any, *, legacy: bool = True) -> bool:
    """Validate color string as hex code or recognized CSS color name."""
    if not isinstance(val, str):
        return False
    clean_val = val.strip().lower()
    if clean_val.startswith("#"):
        return bool(HEX_COLOR_REGEX.match(clean_val))
    if clean_val in NAMED_COLORS:
        return True
    # Older warna() rules also accept unrecognized alphabetic names.
    return legacy and bool(re.fullmatch(r"[a-zA-Z]+", clean_val))


def resolve_color(value: str) -> str:
    color = value.strip().lower()
    return COLOR_ALIASES.get(color, color)


def is_valid_size(val: Any) -> Tuple[bool, Optional[float]]:
    """Validate numeric font size in pixels."""
    try:
        num = float(val)
        if 1 <= num <= 500:
            return True, num
        return False, None
    except (ValueError, TypeError):
        return False, None


def validate_program_ui(ast: ProgramNode, source_code: str = "") -> Tuple[Dict[str, StyleRuleNode], List[UIElementNode]]:
    """
    Validate all stylesheet rules and UI elements in the AST.
    Returns (styles_dict, elements_list).
    Raises CocehodeStyleError with friendly Indonesian messages on failure.
    """
    styles: Dict[str, StyleRuleNode] = {}
    elements: List[UIElementNode] = []

    # 1. Collect and validate all style rules first
    for stmt in ast.statements:
        if isinstance(stmt, StyleRuleNode):
            # Check properties
            for prop_name, prop_val in stmt.properties.items():
                if prop_name == "posisi":
                    pos_str = str(prop_val).strip()
                    if pos_str not in VALID_POSITIONS:
                        valid_list = ", ".join(sorted(VALID_POSITIONS))
                        raise CocehodeStyleError(
                            title="Posisi Visual Tidak Dikenal",
                            message=f"Nilai posisi '{pos_str}' pada kelas '.{stmt.name}' tidak dikenal.",
                            solution=f"Gunakan salah satu dari posisi yang sah:\n   {valid_list}",
                            line=stmt.line,
                            column=stmt.column,
                        )

                elif prop_name == "warna":
                    col_str = str(prop_val).strip()
                    if not is_valid_color(col_str):
                        raise CocehodeStyleError(
                            title="Warna Tidak Valid",
                            message=f"Nilai warna '{col_str}' pada kelas '.{stmt.name}' tidak valid.",
                            solution="Gunakan nama warna CSS (contoh: blue, white, green) atau kode heksadesimal (contoh: #2563EB).",
                            line=stmt.line,
                            column=stmt.column,
                        )

                elif prop_name == "ukuran":
                    valid, num = is_valid_size(prop_val)
                    if not valid:
                        raise CocehodeStyleError(
                            title="Ukuran Font Tidak Valid",
                            message=f"Nilai ukuran font '{prop_val}' pada kelas '.{stmt.name}' tidak valid.",
                            solution="Masukkan angka positif antara 1 hingga 500 piksel (contoh: ukuran(15)).",
                            line=stmt.line,
                            column=stmt.column,
                        )

                elif prop_name in COLOR_PROPERTIES or prop_name in LENGTH_PROPERTIES:
                    line, column = stmt.property_locations.get(prop_name, (stmt.line, stmt.column))
                    if prop_name in COLOR_PROPERTIES:
                        if not isinstance(prop_val, str) or not is_valid_color(resolve_color(prop_val), legacy=False):
                            raise CocehodeStyleError(
                                title="Warna Tidak Valid",
                                message=f"Nilai '{prop_val}' pada {prop_name} di kelas '.{stmt.name}' tidak valid.",
                                solution=f'Gunakan nama warna atau kode heksadesimal. Contoh: {prop_name}("marun") atau {prop_name}("#800000").',
                                line=line,
                                column=column,
                            )
                    elif not isinstance(prop_val, (int, float)) or not 0 <= prop_val <= 500:
                        raise CocehodeStyleError(
                            title="Jarak atau Sudut Tidak Valid",
                            message=f"Nilai '{prop_val}' pada {prop_name} di kelas '.{stmt.name}' tidak valid.",
                            solution=f"Masukkan angka dari 0 hingga 500 piksel. Contoh: {prop_name}(16).",
                            line=line,
                            column=column,
                        )

            styles[stmt.name] = stmt

        elif isinstance(stmt, UIElementNode):
            elements.append(stmt)
        elif hasattr(stmt, "expr") and isinstance(stmt.expr, UIElementNode):
            elements.append(stmt.expr)
        elif hasattr(stmt, "value") and isinstance(stmt.value, UIElementNode):
            elements.append(stmt.value)

    # 2. Validate UI element class references and variable names
    for el in elements:
        # Validate container class
        if el.container_class and el.container_class not in styles:
            raise CocehodeStyleError(
                title="Kelas Container Tidak Ditemukan",
                message=f"Elemen '{el.tag}' mereferensikan kelas '{el.container_class}', tetapi kelas tersebut belum didefinisikan.",
                solution=f"Definisikan kelas terlebih dahulu dengan sintaks:\n   .{el.container_class} {{\n       posisi(atas-kanan)\n       warna(blue)\n   }}",
                line=el.line,
            )

        # Validate text class
        if el.text_class and el.text_class not in styles:
            raise CocehodeStyleError(
                title="Kelas Teks Tidak Ditemukan",
                message=f"Elemen '{el.tag}' mereferensikan kelas teks '{el.text_class}', tetapi kelas tersebut belum didefinisikan.",
                solution=f"Definisikan kelas tipografi dengan sintaks:\n   .{el.text_class} {{\n       posisi(tengah)\n       warna(white)\n       ukuran(15)\n   }}",
                line=el.line,
            )

        # Validate variable name
        if el.name_var:
            if not IDENTIFIER_REGEX.match(el.name_var):
                raise CocehodeStyleError(
                    title="Nama Identitas Variabel Tidak Sah",
                    message=f"Nama variabel '.nama({el.name_var})' tidak sah sebagai identitas elemen.",
                    solution="Gunakan huruf, angka, atau garis bawah/strip yang diawali dengan huruf (contoh: .nama(menu_utama)).",
                    line=el.line,
                )

    return styles, elements


class WebRenderer:
    """
    Renders Cocohode AST to modern responsive HTML and CSS.
    """

    POSITION_ZONE_MAP = {
        "atas-kiri": "top-left",
        "atas": "top-center",
        "atas-kanan": "top-right",
        "tengah-kiri": "mid-left",
        "kiri": "mid-left",
        "tengah": "mid-center",
        "tengah-kanan": "mid-right",
        "kanan": "mid-right",
        "bawah-kiri": "bot-left",
        "bawah": "bot-center",
        "bawah-kanan": "bot-right",
    }

    ZONE_NAMES = [
        "top-left", "top-center", "top-right",
        "mid-left", "mid-center", "mid-right",
        "bot-left", "bot-center", "bot-right",
    ]

    def __init__(self, ast: ProgramNode, title: str = "Aplikasi Visual Cocohode"):
        self.ast = ast
        self.title = title
        self.styles, self.elements = validate_program_ui(ast)
        self.has_document_text = any(el.tag in TEXT_TAGS for el in self.elements)

    def _determine_element_zone(self, el: UIElementNode) -> str:
        """Determine which canvas zone this element belongs to based on its container class."""
        if el.container_class and el.container_class in self.styles:
            style = self.styles[el.container_class]
            pos = style.properties.get("posisi")
            if pos and pos in self.POSITION_ZONE_MAP:
                return self.POSITION_ZONE_MAP[pos]
        # Default positioning zone if not styled
        if el.tag in ("tombol-s", "tombol-d"):
            return "bot-center"
        return "mid-center"

    def render_css(self) -> str:
        """Generate CSS rules based on defined Cocohode classes."""
        css_lines = [
            "/* === Generated by Cocohode Visual Syntax Engine === */",
            ":root {",
            "    --cocohode-font-family: system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;",
            "}",
            "* { box-sizing: border-box; margin: 0; padding: 0; }",
            "body {",
            "    font-family: var(--cocohode-font-family);",
            "    background-color: #f8fafc;",
            "    color: #0f172a;",
            "    min-height: 100vh;",
            "    display: flex;",
            "    flex-direction: column;",
            "    align-items: center;",
            "    justify-content: center;",
            "    padding: 24px;",
            "}",
            ".cocohode-wrapper {",
            "    width: 100%;",
            "    max-width: 900px;",
            "}",
            ".cocohode-header {",
            "    margin-bottom: 20px;",
            "    text-align: center;",
            "}",
            ".cocohode-header h1 {",
            "    font-size: 24px;",
            "    font-weight: 700;",
            "    color: #1e293b;",
            "    letter-spacing: -0.025em;",
            "}",
            "/* Canvas 3x3 Responsive Grid */",
            ".cocohode-canvas {",
            "    background: #ffffff;",
            "    border: 1px solid #e2e8f0;",
            "    border-radius: 16px;",
            "    padding: 32px;",
            "    box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.05), 0 8px 10px -6px rgba(0, 0, 0, 0.01);",
            "    display: grid;",
            "    grid-template-areas:",
            "        'top-left    top-center    top-right'",
            "        'mid-left    mid-center    mid-right'",
            "        'bot-left    bot-center    bot-right';",
            "    grid-template-columns: 1fr 1fr 1fr;",
            "    grid-template-rows: auto auto auto;",
            "    gap: 24px;",
            "    min-height: 480px;",
            "}",
            "@media (max-width: 640px) {",
            "    .cocohode-canvas {",
            "        grid-template-areas:",
            "            'top-center'",
            "            'top-left'",
            "            'top-right'",
            "            'mid-center'",
            "            'mid-left'",
            "            'mid-right'",
            "            'bot-center'",
            "            'bot-left'",
            "            'bot-right';",
            "        grid-template-columns: 1fr;",
            "        min-height: auto;",
            "    }",
            "}",
            "/* Zone flex containers prevent elements from overlapping */",
            ".cocohode-zone {",
            "    display: flex;",
            "    flex-direction: column;",
            "    gap: 14px;",
            "}",
            ".cocohode-zone-top-left { grid-area: top-left; align-items: flex-start; }",
            ".cocohode-zone-top-center { grid-area: top-center; align-items: center; }",
            ".cocohode-zone-top-right { grid-area: top-right; align-items: flex-end; }",
            ".cocohode-zone-mid-left { grid-area: mid-left; align-items: flex-start; justify-content: center; }",
            ".cocohode-zone-mid-center { grid-area: mid-center; align-items: center; justify-content: center; }",
            ".cocohode-zone-mid-right { grid-area: mid-right; align-items: flex-end; justify-content: center; }",
            ".cocohode-zone-bot-left { grid-area: bot-left; align-items: flex-start; justify-content: flex-end; }",
            ".cocohode-zone-bot-center { grid-area: bot-center; align-items: center; justify-content: flex-end; }",
            ".cocohode-zone-bot-right { grid-area: bot-right; align-items: flex-end; justify-content: flex-end; }",
            "",
            "/* Base Element Styles */",
            ".cocohode-block {",
            "    display: inline-flex;",
            "    align-items: center;",
            "    padding: 14px 22px;",
            "    border-radius: 10px;",
            "    background-color: #f1f5f9;",
            "    color: #1e293b;",
            "    font-weight: 500;",
            "    min-width: 140px;",
            "    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08);",
            "    transition: transform 0.15s ease, box-shadow 0.15s ease;",
            "}",
            ".cocohode-block:hover {",
            "    transform: translateY(-2px);",
            "    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);",
            "}",
            ".cocohode-btn {",
            "    display: inline-flex;",
            "    align-items: center;",
            "    justify-content: center;",
            "    padding: 12px 24px;",
            "    border-radius: 8px;",
            "    font-weight: 600;",
            "    border: none;",
            "    cursor: pointer;",
            "    text-decoration: none;",
            "    min-width: 140px;",
            "    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.06);",
            "    transition: all 0.2s ease;",
            "}",
            ".cocohode-btn:active {",
            "    transform: scale(0.98);",
            "}",
            "/* Tombol-s (Submit Button) Defaults: Green, White text, Centered */",
            ".cocohode-btn-submit {",
            "    background-color: #10b981;",
            "    color: #ffffff;",
            "}",
            ".cocohode-btn-submit:hover {",
            "    background-color: #059669;",
            "    box-shadow: 0 4px 12px rgba(16, 185, 129, 0.35);",
            "}",
            "/* Tombol-d (Exit/Cancel Button) Defaults: Red, White text, Centered */",
            ".cocohode-btn-cancel {",
            "    background-color: #ef4444;",
            "    color: #ffffff;",
            "}",
            ".cocohode-btn-cancel:hover {",
            "    background-color: #dc2626;",
            "    box-shadow: 0 4px 12px rgba(239, 68, 68, 0.35);",
            "}",
            "",
            "/* Typography & Text Span */",
            ".cocohode-text {",
            "    display: inline-block;",
            "    width: 100%;",
            "}",
            "",
        ]

        if self.has_document_text:
            css_lines.extend([
                ".cocohode-document {",
                "    display: flex;",
                "    flex-direction: column;",
                "    gap: 14px;",
                "    padding: clamp(16px, 5vw, 40px);",
                "    border: 1px solid #e2e8f0;",
                "    border-radius: 16px;",
                "    background-color: #ffffff;",
                "    line-height: 1.5;",
                "    overflow-wrap: anywhere;",
                "}",
                ".cocohode-document .cocohode-canvas {",
                "    min-height: auto;",
                "    gap: 0;",
                "    padding: 0;",
                "    border: 0;",
                "    background: transparent;",
                "    box-shadow: none;",
                "}",
                "",
            ])
        css_lines.append("/* === User Defined Classes === */")

        # Render custom styles defined in Cocohode
        for class_name, rule in self.styles.items():
            # 1. Container class selector: .name
            # Container properties: warna -> background-color
            container_rules = []
            if "warna" in rule.properties:
                container_rules.append(f"    background-color: {rule.properties['warna']};")

            css_lines.append(f".{class_name} {{")
            if container_rules:
                css_lines.extend(container_rules)
            css_lines.append("}")

            # 2. Text class selector: .name-text or used as text class
            # Text properties: warna -> color, ukuran -> font-size, posisi -> text-align
            text_rules = []
            if "warna" in rule.properties:
                text_rules.append(f"    color: {rule.properties['warna']};")
            if "ukuran" in rule.properties:
                text_rules.append(f"    font-size: {rule.properties['ukuran']}px;")
            if "posisi" in rule.properties:
                pos = str(rule.properties["posisi"]).strip()
                if "tengah" in pos:
                    text_rules.append("    text-align: center;")
                elif "kanan" in pos:
                    text_rules.append("    text-align: right;")
                elif "kiri" in pos:
                    text_rules.append("    text-align: left;")

            css_lines.append(f".{class_name}-text, span.{class_name} {{")
            if text_rules:
                css_lines.extend(text_rules)
            css_lines.append("}")
            explicit_rules = []
            for prop_name, value in rule.properties.items():
                if prop_name in COLOR_PROPERTIES:
                    explicit_rules.append(f"    {COLOR_PROPERTIES[prop_name]}: {resolve_color(value)};")
                elif prop_name in LENGTH_PROPERTIES:
                    explicit_rules.append(f"    {LENGTH_PROPERTIES[prop_name]}: {value}px;")
            if explicit_rules:
                css_lines.append(f".{class_name}, span.{class_name}, .cocohode-document .{class_name}-text {{")
                css_lines.extend(explicit_rules)
                css_lines.append("}")
            css_lines.append("")

        return "\n".join(css_lines)

    def render_element(self, el: UIElementNode) -> str:
        """Render a single UI element to semantic HTML."""
        content_str = html.escape(str(el.content))
        if el.tag in TEXT_TAGS:
            class_attr = f' class="{html.escape(el.text_class)}-text"' if el.text_class else ""
            return f"<{el.tag}{class_attr}>{content_str}</{el.tag}>"

        # Build text span classes
        text_classes = ["cocohode-text"]
        if el.text_class:
            text_classes.append(el.text_class)
            text_classes.append(f"{el.text_class}-text")
        if el.alignment == "tengah":
            text_classes.append("cocohode-align-center")

        text_span = f'<span class="{" ".join(text_classes)}">{content_str}</span>'

        # ID attribute from .nama(var)
        id_attr = f' id="{html.escape(el.name_var)}"' if el.name_var else ""

        if el.tag == "blok":
            classes = ["cocohode-block"]
            if el.container_class:
                classes.append(el.container_class)
            return f'<div class="{" ".join(classes)}"{id_attr}>{text_span}</div>'

        elif el.tag == "tombol-s":
            classes = ["cocohode-btn", "cocohode-btn-submit"]
            if el.container_class:
                classes.append(el.container_class)
            return f'<button type="submit" class="{" ".join(classes)}"{id_attr}>{text_span}</button>'

        elif el.tag == "tombol-d":
            classes = ["cocohode-btn", "cocohode-btn-cancel"]
            if el.container_class:
                classes.append(el.container_class)
            return f'<button type="button" class="{" ".join(classes)}"{id_attr}>{text_span}</button>'

        return ""

    def render_canvas(self) -> str:
        """Render the text in source order, with grids for consecutive legacy elements."""
        if not self.has_document_text:
            return self._render_grid(self.elements)

        lines = ['<main class="cocohode-document">']
        for is_text, elements in groupby(self.elements, key=lambda el: el.tag in TEXT_TAGS):
            if is_text:
                lines.extend(f"    {self.render_element(el)}" for el in elements)
            else:
                lines.append(self._render_grid(list(elements), tag="div"))
        lines.append("</main>")
        return "\n".join(lines)

    def _render_grid(self, elements: List[UIElementNode], tag: str = "main") -> str:
        """Render the 3x3 layout canvas with elements grouped by zone."""
        # Group elements into zones
        zones: Dict[str, List[str]] = {z: [] for z in self.ZONE_NAMES}

        for el in elements:
            zone_key = self._determine_element_zone(el)
            rendered_el = self.render_element(el)
            zones[zone_key].append(f"        {rendered_el}")

        # Build canvas HTML
        lines = [f'<{tag} class="cocohode-canvas">']
        for zone in self.ZONE_NAMES:
            el_list = zones[zone]
            lines.append(f'    <div class="cocohode-zone cocohode-zone-{zone}">')
            if el_list:
                lines.extend(el_list)
            lines.append('    </div>')
        lines.append(f'</{tag}>')
        return "\n".join(lines)

    def render_full_html(self, *, canvas_html: Optional[str] = None, extra_css: str = "") -> str:
        """Generate a complete, self-contained HTML5 document."""
        if canvas_html is None:
            from cocehode.agency_site import render_agency_site

            agency_page = render_agency_site(self.ast)
            if agency_page is not None:
                return agency_page

        css = self.render_css() + extra_css
        if canvas_html is None:
            canvas_html = self.render_canvas()
        header = "" if self.has_document_text else f"""        <header class="cocohode-header">
            <h1>{html.escape(self.title)}</h1>
        </header>
"""

        return f"""<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{html.escape(self.title)}</title>
    <style>
{css}
    </style>
</head>
<body>
    <div class="cocohode-wrapper">
{header}{canvas_html}
    </div>
</body>
</html>
"""


def render_web_from_source(source_code: str, title: str = "Aplikasi Visual Cocohode") -> str:
    """Convenience function: tokenizes, parses, validates, and renders HTML from Cocohode code."""
    from cocehode.lexer import Lexer
    from cocehode.parser import Parser

    tokens = Lexer(source_code).tokenize()
    ast = Parser(tokens).parse(visual_text=True)
    renderer = WebRenderer(ast, title=title)
    return renderer.render_full_html()
