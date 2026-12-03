"""
Parser and AST definitions for the Cocehode programming language.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Any, Tuple, Dict, Union
from cocehode.errors import CocehodeStyleError
from cocehode.token_types import TokenType, Token


class ParserError(Exception):
    def __init__(self, message: str, line: int = 0, column: int = 0):
        super().__init__(f"ParserError at line {line}, col {column}: {message}")
        self.message = message
        self.line = line
        self.column = column


# ============================================================================
# AST Node Definitions
# ============================================================================

class ASTNode:
    pass


@dataclass
class StyleRuleNode(ASTNode):
    name: str
    properties: Dict[str, Any]
    line: int = 0
    column: int = 0
    property_locations: Dict[str, Tuple[int, int]] = field(default_factory=dict)


@dataclass
class MethodCallNode(ASTNode):
    target: ASTNode
    method: str
    args: List[ASTNode]
    line: int = 0


@dataclass
class StringModifierNode(ASTNode):
    text: str
    modifiers: List[Tuple[str, List[ASTNode]]]
    name_var: Optional[str] = None
    alignment: Optional[str] = None
    line: int = 0


@dataclass
class UIElementNode(ASTNode):
    tag: str  # "blok", "tombol-s", "tombol-d", "h1"–"h6", "p"
    content: Any
    container_class: Optional[str] = None
    text_class: Optional[str] = None
    name_var: Optional[str] = None
    alignment: Optional[str] = None
    line: int = 0


@dataclass
class ProgramNode(ASTNode):
    statements: List[ASTNode]


@dataclass
class VarDeclNode(ASTNode):
    name: str
    value: ASTNode
    line: int = 0


@dataclass
class AssignNode(ASTNode):
    target: ASTNode  # IdentifierNode or IndexNode
    value: ASTNode
    line: int = 0


@dataclass
class IfBranch:
    condition: ASTNode
    body: List[ASTNode]
    line: int = 0


@dataclass
class IfNode(ASTNode):
    condition: ASTNode
    then_branch: List[ASTNode]
    elif_branches: List[IfBranch]
    else_branch: Optional[List[ASTNode]]
    line: int = 0


@dataclass
class WhileNode(ASTNode):
    condition: ASTNode
    body: List[ASTNode]
    line: int = 0


@dataclass
class ForNode(ASTNode):
    var_name: str
    iterable: ASTNode
    body: List[ASTNode]
    line: int = 0


@dataclass
class FunctionDefNode(ASTNode):
    name: str
    params: List[str]
    body: List[ASTNode]
    line: int = 0


@dataclass
class ReturnNode(ASTNode):
    value: Optional[ASTNode]
    line: int = 0


@dataclass
class BreakNode(ASTNode):
    line: int = 0


@dataclass
class ContinueNode(ASTNode):
    line: int = 0


@dataclass
class ExprStmtNode(ASTNode):
    expr: ASTNode
    line: int = 0


# Expressions

@dataclass
class IntegerLiteralNode(ASTNode):
    value: int
    raw: str
    line: int = 0


@dataclass
class FloatLiteralNode(ASTNode):
    value: float
    raw: str
    line: int = 0


@dataclass
class GhostValueNode(ASTNode):
    value: int
    raw: str
    line: int = 0


@dataclass
class StringLiteralNode(ASTNode):
    value: str
    line: int = 0


@dataclass
class BooleanLiteralNode(ASTNode):
    value: bool
    line: int = 0


@dataclass
class NoneLiteralNode(ASTNode):
    line: int = 0


@dataclass
class IdentifierNode(ASTNode):
    name: str
    line: int = 0


@dataclass
class BinaryOpNode(ASTNode):
    left: ASTNode
    op: str
    right: ASTNode
    line: int = 0


@dataclass
class UnaryOpNode(ASTNode):
    op: str
    operand: ASTNode
    line: int = 0


@dataclass
class CallNode(ASTNode):
    callee: ASTNode
    args: List[ASTNode]
    line: int = 0


@dataclass
class ListNode(ASTNode):
    elements: List[ASTNode]
    line: int = 0


@dataclass
class IndexNode(ASTNode):
    target: ASTNode
    index: ASTNode
    line: int = 0


# ============================================================================
# Parser Implementation
# ============================================================================

class Parser:
    HEADING_LEVELS = {"judul": (".1", ".2", ".3"), "subjudul": (".4", ".5", ".6")}

    BUILTIN_NAME_MAP = {
        TokenType.KEYWORD_SPILL: "spill",
        TokenType.KEYWORD_MASUKKIN: "masukkin",
        TokenType.KEYWORD_BUL: "bul",
        TokenType.KEYWORD_DES: "des",
        TokenType.KEYWORD_PANJANG: "panjang",
        TokenType.KEYWORD_BLOK: "blok",
        TokenType.KEYWORD_TOMBOL_S: "tombol-s",
        TokenType.KEYWORD_TOMBOL_D: "tombol-d",
        TokenType.KEYWORD_KELAS: "kelas",
        TokenType.KEYWORD_KELAS_TEKS: "kelas-teks",
        TokenType.KEYWORD_POSISI: "posisi",
        TokenType.KEYWORD_WARNA: "warna",
        TokenType.KEYWORD_UKURAN: "ukuran",
        TokenType.KEYWORD_NAMA: "nama",
        TokenType.KEYWORD_TENGAH: "tengah",
    }

    def _is_identifier_or_keyword(self, tok: Token) -> bool:
        if tok.type == TokenType.IDENTIFIER:
            return True
        if tok.type in self.BUILTIN_NAME_MAP:
            return True
        return False

    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0
        self.chain_indent_count = 0

    def _peek(self, offset: int = 0) -> Token:
        idx = self.pos + offset
        if idx < len(self.tokens):
            return self.tokens[idx]
        return self.tokens[-1]

    def _match(self, *types: TokenType) -> bool:
        if self._peek().type in types:
            self._advance()
            return True
        return False

    def _check(self, token_type: TokenType) -> bool:
        return self._peek().type == token_type

    def _advance(self) -> Token:
        tok = self._peek()
        if self.pos < len(self.tokens):
            self.pos += 1
        return tok

    def _consume(self, token_type: TokenType, error_msg: str) -> Token:
        if self._check(token_type):
            return self._advance()
        tok = self._peek()
        raise ParserError(f"{error_msg} (got {tok.type.name} {tok.value!r})", tok.line, tok.column)

    def _skip_newlines(self) -> None:
        while self._check(TokenType.NEWLINE):
            self._advance()

    def parse(self, *, visual_text: bool = False) -> ProgramNode:
        statements: List[ASTNode] = []
        self._skip_newlines()

        while not self._check(TokenType.EOF):
            stmt = self._parse_visual_text_declaration() if visual_text else None
            if stmt is None:
                stmt = self._parse_statement()
            if stmt:
                statements.append(stmt)
            self._skip_newlines()

        return ProgramNode(statements=statements)

    def _parse_visual_text_declaration(self) -> Optional[UIElementNode]:
        name = self._peek()
        if name.type != TokenType.IDENTIFIER or name.value not in ("judul", "subjudul", "teks"):
            return None
        suffix = self._peek(1)
        if suffix.type not in (TokenType.ASSIGN, TokenType.INTEGER_LITERAL):
            return None
        if suffix.line != name.line:
            return None

        levels = self.HEADING_LEVELS.get(name.value, ())
        example = f'{name.value}{levels[0] if levels else ""} = "Selamat datang"'
        self._advance()
        tag = "p"
        if suffix.type == TokenType.INTEGER_LITERAL:
            if suffix.raw not in levels:
                instruction = (
                    f"Untuk {name.value}, gunakan {levels[0]}, {levels[1]}, atau {levels[2]}."
                    if levels else "Tulis teks tanpa tingkat judul."
                )
                raise CocehodeStyleError(
                    title="Tingkat Judul Tidak Valid",
                    message=f"Tingkat '{suffix.raw}' tidak berlaku untuk '{name.value}'.",
                    solution=f"{instruction} Contoh: {example}",
                    line=suffix.line,
                    column=suffix.column,
                )
            self._advance()
            tag = f"h{suffix.value}"
        elif levels:
            tag = f"h{levels[0][1:]}"

        if not self._match(TokenType.ASSIGN) or not self._check(TokenType.STRING_LITERAL):
            raise CocehodeStyleError(
                title="Teks Visual Perlu Tanda Kutip",
                message="Tuliskan satu teks dalam tanda kutip setelah tanda '='.",
                solution=f"Contoh: {example}",
                line=name.line,
                column=name.column,
            )
        content = self._advance().value
        text_class = None
        if self._check(TokenType.DOT) and self._peek(1).type == TokenType.KEYWORD_KELAS_TEKS:
            self._advance()
            self._advance()
            self._consume(TokenType.LPAREN, "Gunakan '(' setelah .kelas-teks")
            text_class = self._consume(TokenType.STRING_LITERAL, "Apit nama kelas dengan tanda kutip").value
            self._consume(TokenType.RPAREN, "Gunakan ')' setelah nama kelas")
        if not self._match(TokenType.NEWLINE):
            extra = self._peek()
            raise CocehodeStyleError(
                title="Deklarasi Teks Visual Tidak Valid",
                message="Satu baris memuat satu teks dengan pilihan .kelas-teks(\"nama-kelas\").",
                solution=f'Contoh: {example} atau {example}.kelas-teks("nama-kelas")',
                line=extra.line,
                column=extra.column,
            )
        return UIElementNode(tag=tag, content=content, text_class=text_class, line=name.line)

    def _parse_statement(self) -> ASTNode:
        self._skip_newlines()
        tok = self._peek()

        # Check for style rule definition: .class-name { ... }
        if tok.type == TokenType.DOT:
            next1 = self._peek(1)
            next2 = self._peek(2)
            if self._is_identifier_or_keyword(next1) and next2.type == TokenType.LBRACE:
                return self._parse_style_rule()

        if tok.type == TokenType.KEYWORD_NIL:
            return self._parse_var_decl()

        if tok.type == TokenType.KEYWORD_UMPAMA:
            return self._parse_if_statement()

        if tok.type == TokenType.KEYWORD_SELAMA:
            return self._parse_while_statement()

        if tok.type == TokenType.KEYWORD_UNTUK:
            return self._parse_for_statement()

        if tok.type == TokenType.KEYWORD_FUNGSI:
            return self._parse_function_def()

        if tok.type == TokenType.KEYWORD_KEMBALIKAN:
            return self._parse_return_statement()

        if tok.type == TokenType.KEYWORD_BERHENTI:
            self._advance()
            self._match(TokenType.NEWLINE)
            return BreakNode(line=tok.line)

        if tok.type == TokenType.KEYWORD_LANJUT:
            self._advance()
            self._match(TokenType.NEWLINE)
            return ContinueNode(line=tok.line)

        # Either assignment (x = ...) or expression statement (spill(...))
        expr = self._parse_expression()

        # Check if expr is a UI element (blok, tombol-s, tombol-d)
        ui_node = self._try_normalize_ui_element(expr)
        if ui_node:
            expr = ui_node

        # Check for assignment
        if self._match(TokenType.ASSIGN):
            assign_tok = self._peek(-1)
            value = self._parse_expression()
            ui_val = self._try_normalize_ui_element(value)
            if ui_val:
                value = ui_val
            self._match(TokenType.NEWLINE)
            while self.chain_indent_count > 0:
                self._skip_newlines()
                if self._match(TokenType.DEDENT):
                    self.chain_indent_count -= 1
                else:
                    break
            if not isinstance(expr, (IdentifierNode, IndexNode)):
                raise ParserError("Invalid assignment target", expr.line if hasattr(expr, "line") else assign_tok.line)
            return AssignNode(target=expr, value=value, line=assign_tok.line)

        self._match(TokenType.NEWLINE)
        while self.chain_indent_count > 0:
            self._skip_newlines()
            if self._match(TokenType.DEDENT):
                self.chain_indent_count -= 1
            else:
                break

        if ui_node:
            return ui_node

        line = expr.line if hasattr(expr, "line") else tok.line
        return ExprStmtNode(expr=expr, line=line)

    def _parse_var_decl(self) -> VarDeclNode:
        nil_tok = self._consume(TokenType.KEYWORD_NIL, "Expected 'nil'")
        name_tok = self._consume(TokenType.IDENTIFIER, "Expected variable name after 'nil'")
        self._consume(TokenType.ASSIGN, "Expected '=' in variable declaration")
        val_expr = self._parse_expression()
        ui_node = self._try_normalize_ui_element(val_expr)
        if ui_node:
            val_expr = ui_node
        self._match(TokenType.NEWLINE)
        while self.chain_indent_count > 0:
            self._skip_newlines()
            if self._match(TokenType.DEDENT):
                self.chain_indent_count -= 1
            else:
                break
        return VarDeclNode(name=name_tok.value, value=val_expr, line=nil_tok.line)

    def _parse_block(self) -> List[ASTNode]:
        """Parse block after colon. Supports both indented block and single-line statement."""
        self._consume(TokenType.COLON, "Expected ':' after block header")
        statements: List[ASTNode] = []

        if self._match(TokenType.NEWLINE):
            self._skip_newlines()
            self._consume(TokenType.INDENT, "Expected indented block")
            while not self._check(TokenType.DEDENT) and not self._check(TokenType.EOF):
                self._skip_newlines()
                if self._check(TokenType.DEDENT) or self._check(TokenType.EOF):
                    break
                stmt = self._parse_statement()
                if stmt:
                    statements.append(stmt)
                self._skip_newlines()
            self._consume(TokenType.DEDENT, "Expected dedent at end of block")
        else:
            # Inline single statement
            stmt = self._parse_statement()
            if stmt:
                statements.append(stmt)

        return statements

    def _parse_if_statement(self) -> IfNode:
        umpama_tok = self._consume(TokenType.KEYWORD_UMPAMA, "Expected 'umpama'")
        condition = self._parse_expression()
        then_branch = self._parse_block()

        elif_branches: List[IfBranch] = []
        self._skip_newlines()

        while self._match(TokenType.KEYWORD_NAMUN_KALAU):
            elif_tok = self._peek(-1)
            elif_cond = self._parse_expression()
            elif_body = self._parse_block()
            elif_branches.append(IfBranch(condition=elif_cond, body=elif_body, line=elif_tok.line))
            self._skip_newlines()

        else_branch: Optional[List[ASTNode]] = None
        if self._match(TokenType.KEYWORD_SELAIN_ITU):
            else_branch = self._parse_block()

        return IfNode(
            condition=condition,
            then_branch=then_branch,
            elif_branches=elif_branches,
            else_branch=else_branch,
            line=umpama_tok.line,
        )

    def _parse_while_statement(self) -> WhileNode:
        selama_tok = self._consume(TokenType.KEYWORD_SELAMA, "Expected 'selama'")
        condition = self._parse_expression()
        body = self._parse_block()
        return WhileNode(condition=condition, body=body, line=selama_tok.line)

    def _parse_for_statement(self) -> ForNode:
        untuk_tok = self._consume(TokenType.KEYWORD_UNTUK, "Expected 'untuk'")
        var_tok = self._consume(TokenType.IDENTIFIER, "Expected variable name after 'untuk'")
        self._consume(TokenType.KEYWORD_DALAM, "Expected 'dalam' in for loop")
        iterable = self._parse_expression()
        body = self._parse_block()
        return ForNode(var_name=var_tok.value, iterable=iterable, body=body, line=untuk_tok.line)

    def _parse_function_def(self) -> FunctionDefNode:
        fungsi_tok = self._consume(TokenType.KEYWORD_FUNGSI, "Expected 'fungsi'")
        name_tok = self._consume(TokenType.IDENTIFIER, "Expected function name")
        self._consume(TokenType.LPAREN, "Expected '(' after function name")
        params: List[str] = []
        if not self._check(TokenType.RPAREN):
            param_tok = self._consume(TokenType.IDENTIFIER, "Expected parameter name")
            params.append(param_tok.value)
            while self._match(TokenType.COMMA):
                param_tok = self._consume(TokenType.IDENTIFIER, "Expected parameter name")
                params.append(param_tok.value)
        self._consume(TokenType.RPAREN, "Expected ')' after parameters")
        body = self._parse_block()
        return FunctionDefNode(name=name_tok.value, params=params, body=body, line=fungsi_tok.line)

    def _parse_return_statement(self) -> ReturnNode:
        ret_tok = self._consume(TokenType.KEYWORD_KEMBALIKAN, "Expected 'kembalikan'")
        val_expr = None
        if not self._check(TokenType.NEWLINE) and not self._check(TokenType.EOF) and not self._check(TokenType.DEDENT):
            val_expr = self._parse_expression()
        self._match(TokenType.NEWLINE)
        return ReturnNode(value=val_expr, line=ret_tok.line)

    # ------------------------------------------------------------------------
    # Expression Parsing (Precedence Hierarchy)
    # ------------------------------------------------------------------------

    def _parse_expression(self) -> ASTNode:
        return self._parse_logical_or()

    def _parse_logical_or(self) -> ASTNode:
        expr = self._parse_logical_and()
        while self._match(TokenType.KEYWORD_ATAU):
            tok = self._peek(-1)
            right = self._parse_logical_and()
            expr = BinaryOpNode(left=expr, op="atau", right=right, line=tok.line)
        return expr

    def _parse_logical_and(self) -> ASTNode:
        expr = self._parse_equality()
        while self._match(TokenType.KEYWORD_DAN):
            tok = self._peek(-1)
            right = self._parse_equality()
            expr = BinaryOpNode(left=expr, op="dan", right=right, line=tok.line)
        return expr

    def _parse_equality(self) -> ASTNode:
        expr = self._parse_comparison()
        while self._match(TokenType.EQ, TokenType.NEQ):
            tok = self._peek(-1)
            right = self._parse_comparison()
            expr = BinaryOpNode(left=expr, op=tok.value, right=right, line=tok.line)
        return expr

    def _parse_comparison(self) -> ASTNode:
        expr = self._parse_term()
        while self._match(TokenType.LT, TokenType.LTE, TokenType.GT, TokenType.GTE):
            tok = self._peek(-1)
            right = self._parse_term()
            expr = BinaryOpNode(left=expr, op=tok.value, right=right, line=tok.line)
        return expr

    def _parse_term(self) -> ASTNode:
        expr = self._parse_factor()
        while self._match(TokenType.PLUS, TokenType.MINUS):
            tok = self._peek(-1)
            right = self._parse_factor()
            expr = BinaryOpNode(left=expr, op=tok.value, right=right, line=tok.line)
        return expr

    def _parse_factor(self) -> ASTNode:
        expr = self._parse_unary()
        while self._match(TokenType.STAR, TokenType.SLASH, TokenType.PERCENT):
            tok = self._peek(-1)
            right = self._parse_unary()
            expr = BinaryOpNode(left=expr, op=tok.value, right=right, line=tok.line)
        return expr

    def _parse_unary(self) -> ASTNode:
        if self._match(TokenType.KEYWORD_BUKAN, TokenType.MINUS, TokenType.PLUS):
            tok = self._peek(-1)
            operand = self._parse_unary()
            op = "bukan" if tok.type == TokenType.KEYWORD_BUKAN else tok.value
            return UnaryOpNode(op=op, operand=operand, line=tok.line)
        return self._parse_postfix()

    def _parse_postfix(self) -> ASTNode:
        expr = self._parse_primary()

        while True:
            # Function Call
            if self._match(TokenType.LPAREN):
                lparen_tok = self._peek(-1)
                args: List[ASTNode] = []
                if not self._check(TokenType.RPAREN):
                    args.append(self._parse_expression())
                    while self._match(TokenType.COMMA):
                        args.append(self._parse_expression())
                self._consume(TokenType.RPAREN, "Expected ')' after arguments")
                expr = CallNode(callee=expr, args=args, line=lparen_tok.line)
            # Indexing: expr[index]
            elif self._match(TokenType.LBRACKET):
                lbracket_tok = self._peek(-1)
                index_expr = self._parse_expression()
                self._consume(TokenType.RBRACKET, "Expected ']' after index")
                expr = IndexNode(target=expr, index=index_expr, line=lbracket_tok.line)
            # Method call or chaining (.method(...))
            elif self._check_method_call():
                expr = self._parse_dot_method_call(expr)
            else:
                break

        return expr

    def _parse_primary(self) -> ASTNode:
        tok = self._peek()

        if tok.type == TokenType.INTEGER_LITERAL:
            self._advance()
            return IntegerLiteralNode(value=tok.value, raw=tok.raw, line=tok.line)

        if tok.type == TokenType.FLOAT_LITERAL:
            self._advance()
            return FloatLiteralNode(value=tok.value, raw=tok.raw, line=tok.line)

        if tok.type == TokenType.GHOST_VALUE:
            self._advance()
            return GhostValueNode(value=tok.value, raw=tok.raw, line=tok.line)

        if tok.type == TokenType.STRING_LITERAL:
            self._advance()
            return StringLiteralNode(value=tok.value, line=tok.line)

        if tok.type == TokenType.KEYWORD_BENAR:
            self._advance()
            return BooleanLiteralNode(value=True, line=tok.line)

        if tok.type == TokenType.KEYWORD_SALAH:
            self._advance()
            return BooleanLiteralNode(value=False, line=tok.line)

        if tok.type == TokenType.KEYWORD_KOSONG:
            self._advance()
            return NoneLiteralNode(line=tok.line)

        # Built-in names as identifiers (spill, masukkin, bul, des, panjang)
        if tok.type in self.BUILTIN_NAME_MAP:
            name = self.BUILTIN_NAME_MAP[tok.type]
            self._advance()
            return IdentifierNode(name=name, line=tok.line)

        if tok.type == TokenType.IDENTIFIER:
            self._advance()
            return IdentifierNode(name=tok.value, line=tok.line)

        # Parenthesized expression
        if self._match(TokenType.LPAREN):
            expr = self._parse_expression()
            self._consume(TokenType.RPAREN, "Expected ')' after expression")
            return expr

        # List literal
        if self._match(TokenType.LBRACKET):
            lbracket_tok = self._peek(-1)
            elements: List[ASTNode] = []
            if not self._check(TokenType.RBRACKET):
                elements.append(self._parse_expression())
                while self._match(TokenType.COMMA):
                    if self._check(TokenType.RBRACKET):
                        break
                    elements.append(self._parse_expression())
            self._consume(TokenType.RBRACKET, "Expected ']' after list elements")
            return ListNode(elements=elements, line=lbracket_tok.line)

        raise ParserError(f"Unexpected token in expression: {tok.type.name} ({tok.value!r})", tok.line, tok.column)

    def _check_method_call(self) -> bool:
        # Same-line dot followed by identifier and '('
        if self._check(TokenType.DOT):
            next1 = self._peek(1)
            next2 = self._peek(2)
            if self._is_identifier_or_keyword(next1) and next2.type == TokenType.LPAREN:
                return True
            return False

        # Multiline dot continuation across NEWLINE and optional INDENT
        offset = 0
        if self._peek(offset).type == TokenType.NEWLINE:
            offset += 1
            while self._peek(offset).type == TokenType.NEWLINE:
                offset += 1
            if self._peek(offset).type == TokenType.INDENT:
                offset += 1
            if self._peek(offset).type == TokenType.DOT:
                next1 = self._peek(offset + 1)
                next2 = self._peek(offset + 2)
                if self._is_identifier_or_keyword(next1) and next2.type == TokenType.LPAREN:
                    return True
        return False

    def _parse_dot_method_call(self, expr: ASTNode) -> ASTNode:
        # Skip leading newlines and indents
        while self._check(TokenType.NEWLINE):
            self._advance()
        if self._check(TokenType.INDENT):
            self._advance()
            self.chain_indent_count += 1

        dot_tok = self._consume(TokenType.DOT, "Expected '.' before method name")
        method_tok = self._peek()
        if not self._is_identifier_or_keyword(method_tok):
            raise ParserError("Expected method name after '.'", dot_tok.line, dot_tok.column)
        self._advance()
        method_name = method_tok.value

        self._consume(TokenType.LPAREN, f"Expected '(' after method name '{method_name}'")
        args: List[ASTNode] = []
        if not self._check(TokenType.RPAREN):
            args.append(self._parse_expression())
            while self._match(TokenType.COMMA):
                args.append(self._parse_expression())
        self._consume(TokenType.RPAREN, f"Expected ')' after arguments in method '{method_name}'")

        return MethodCallNode(target=expr, method=method_name, args=args, line=dot_tok.line)

    def _parse_style_rule(self) -> StyleRuleNode:
        dot_tok = self._consume(TokenType.DOT, "Expected '.' before style rule name")
        name_tok = self._peek()
        if not self._is_identifier_or_keyword(name_tok):
            raise ParserError("Expected class name after '.' in style rule", dot_tok.line, dot_tok.column)
        self._advance()
        class_name = name_tok.value

        self._consume(TokenType.LBRACE, f"Expected '{{' after style class '.{class_name}'")
        self._skip_newlines()

        properties: Dict[str, Any] = {}
        property_locations: Dict[str, Tuple[int, int]] = {}
        while not self._check(TokenType.RBRACE) and not self._check(TokenType.EOF):
            self._skip_newlines()
            if self._check(TokenType.RBRACE) or self._check(TokenType.EOF):
                break

            prop_tok = self._peek()
            if not self._is_identifier_or_keyword(prop_tok):
                raise ParserError(f"Expected property name in style rule (got {prop_tok.value!r})", prop_tok.line, prop_tok.column)
            self._advance()
            prop_name = prop_tok.value

            self._consume(TokenType.LPAREN, f"Expected '(' after property '{prop_name}'")
            val_tok = self._peek()
            is_negative = False
            if val_tok.type == TokenType.MINUS:
                is_negative = True
                self._advance()
                val_tok = self._peek()

            if val_tok.type in (
                TokenType.IDENTIFIER,
                TokenType.STRING_LITERAL,
                TokenType.INTEGER_LITERAL,
                TokenType.FLOAT_LITERAL,
                TokenType.GHOST_VALUE,
                TokenType.KEYWORD_TENGAH,
                TokenType.KEYWORD_POSISI,
                TokenType.KEYWORD_WARNA,
                TokenType.KEYWORD_UKURAN,
            ):
                self._advance()
                prop_val = -val_tok.value if is_negative and isinstance(val_tok.value, (int, float)) else val_tok.value
            else:
                raise ParserError(f"Expected property value inside '{prop_name}(...)'", val_tok.line, val_tok.column)

            self._consume(TokenType.RPAREN, f"Expected ')' after value in '{prop_name}(...)'")
            properties[prop_name] = prop_val
            property_locations[prop_name] = (prop_tok.line, prop_tok.column)
            self._skip_newlines()

        self._consume(TokenType.RBRACE, f"Expected '}}' closing style rule '.{class_name}'")
        self._match(TokenType.NEWLINE)
        return StyleRuleNode(
            name=class_name,
            properties=properties,
            line=dot_tok.line,
            column=dot_tok.column,
            property_locations=property_locations,
        )

    def _try_normalize_ui_element(self, expr: ASTNode) -> Optional[UIElementNode]:
        methods: List[Tuple[str, List[ASTNode]]] = []
        curr = expr
        while isinstance(curr, MethodCallNode):
            methods.append((curr.method, curr.args))
            curr = curr.target

        if isinstance(curr, CallNode) and isinstance(curr.callee, IdentifierNode):
            tag = curr.callee.name
            if tag in ("blok", "tombol-s", "tombol-d"):
                container_class = None
                text_class = None
                name_var = None
                alignment = None

                for method_name, args in reversed(methods):
                    if method_name == "kelas":
                        if args:
                            container_class = getattr(args[0], "value", getattr(args[0], "name", str(args[0])))
                    elif method_name in ("kelas-teks", "kelas_teks"):
                        if args:
                            text_class = getattr(args[0], "value", getattr(args[0], "name", str(args[0])))
                    elif method_name == "nama":
                        if args:
                            name_var = getattr(args[0], "name", getattr(args[0], "value", str(args[0])))
                    elif method_name == "tengah":
                        alignment = "tengah"

                content_node = curr.args[0] if curr.args else StringLiteralNode("", line=curr.line)

                # Inspect content for nested method calls (e.g. "Menu Utama".nama(menu) or "Daftar".tengah(n))
                c_methods: List[Tuple[str, List[ASTNode]]] = []
                c_curr = content_node
                while isinstance(c_curr, MethodCallNode):
                    c_methods.append((c_curr.method, c_curr.args))
                    c_curr = c_curr.target

                for method_name, args in reversed(c_methods):
                    if method_name == "nama":
                        if args:
                            name_var = getattr(args[0], "name", getattr(args[0], "value", str(args[0])))
                    elif method_name == "tengah":
                        alignment = "tengah"

                base_content = c_curr.value if isinstance(c_curr, StringLiteralNode) else c_curr

                return UIElementNode(
                    tag=tag,
                    content=base_content,
                    container_class=container_class,
                    text_class=text_class,
                    name_var=name_var,
                    alignment=alignment,
                    line=curr.line,
                )

        return None
