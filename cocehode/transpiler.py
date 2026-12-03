"""
Transpiler engine for Cocehode: converts Cocehode AST into valid Python 3 code.
"""

from typing import List, Optional
from cocehode.parser import (
    ASTNode,
    ProgramNode,
    VarDeclNode,
    AssignNode,
    IfNode,
    IfBranch,
    WhileNode,
    ForNode,
    FunctionDefNode,
    ReturnNode,
    BreakNode,
    ContinueNode,
    ExprStmtNode,
    IntegerLiteralNode,
    FloatLiteralNode,
    GhostValueNode,
    StringLiteralNode,
    BooleanLiteralNode,
    NoneLiteralNode,
    IdentifierNode,
    BinaryOpNode,
    UnaryOpNode,
    CallNode,
    ListNode,
    IndexNode,
    StyleRuleNode,
    UIElementNode,
    MethodCallNode,
    StringModifierNode,
)

STANDALONE_RUNTIME_HEADER = '''# --- Cocehode Standalone Runtime Header ---
class GhostValue:
    def __init__(self, raw):
        self.value = raw.value if isinstance(raw, GhostValue) else raw
    @property
    def is_ghost(self): return True
    def __repr__(self): return f"GhostValue({self.value})"
    def __str__(self): return f"GhostValue({self.value})"
    def __int__(self): return int(self.value)
    def __float__(self): return float(self.value)
    def __bool__(self): return bool(self.value)
    def __hash__(self): return hash(("GhostValue", self.value))
    def __eq__(self, o): return self.value == (o.value if isinstance(o, GhostValue) else o)
    def __ne__(self, o): return not (self == o)
    def __lt__(self, o): return self.value < (o.value if isinstance(o, GhostValue) else o)
    def __le__(self, o): return self.value <= (o.value if isinstance(o, GhostValue) else o)
    def __gt__(self, o): return self.value > (o.value if isinstance(o, GhostValue) else o)
    def __ge__(self, o): return self.value >= (o.value if isinstance(o, GhostValue) else o)
    def __add__(self, o): return GhostValue(self.value + (o.value if isinstance(o, GhostValue) else o))
    def __radd__(self, o): return GhostValue((o.value if isinstance(o, GhostValue) else o) + self.value)
    def __sub__(self, o): return GhostValue(self.value - (o.value if isinstance(o, GhostValue) else o))
    def __rsub__(self, o): return GhostValue((o.value if isinstance(o, GhostValue) else o) - self.value)
    def __mul__(self, o): return GhostValue(self.value * (o.value if isinstance(o, GhostValue) else o))
    def __rmul__(self, o): return GhostValue((o.value if isinstance(o, GhostValue) else o) * self.value)
    def __truediv__(self, o): return GhostValue(self.value / (o.value if isinstance(o, GhostValue) else o))
    def __rtruediv__(self, o): return GhostValue((o.value if isinstance(o, GhostValue) else o) / self.value)
    def __mod__(self, o): return GhostValue(self.value % (o.value if isinstance(o, GhostValue) else o))

spill = print
masukkin = input
bul = lambda v: int(v.value if isinstance(v, GhostValue) else (int(float(v)) if isinstance(v, str) and '.' in v else int(v)))
des = lambda v: float(v.value if isinstance(v, GhostValue) else float(v))
panjang = len
# ------------------------------------------
'''


class Transpiler:
    IDENTIFIER_MAP = {
        "spill": "print",
        "masukkin": "input",
        "bul": "int",
        "des": "float",
        "panjang": "len",
        "tombol-s": "tombol_s",
        "tombol-d": "tombol_d",
        "kelas-teks": "kelas_teks",
    }

    BINARY_OP_MAP = {
        "dan": "and",
        "atau": "or",
    }

    def __init__(self, include_runtime: bool = True, standalone: bool = False):
        self.include_runtime = include_runtime
        self.standalone = standalone
        self.indent_level = 0
        self.indent_str = "    "

    def _indent(self) -> str:
        return self.indent_str * self.indent_level

    def transpile(self, node: ASTNode) -> str:
        body = self._visit(node)
        lines = []

        if self.standalone:
            lines.append(STANDALONE_RUNTIME_HEADER)
        elif self.include_runtime:
            lines.append(
                "try:\n"
                "    from cocehode.runtime import GhostValue, spill, masukkin, bul, des, panjang, blok, tombol_s, tombol_d, UIElement, UIBlock, UIButton\n"
                "except ModuleNotFoundError:\n"
                "    import sys, os\n"
                "    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))\n"
                "    from cocehode.runtime import GhostValue, spill, masukkin, bul, des, panjang, blok, tombol_s, tombol_d, UIElement, UIBlock, UIButton\n"
            )

        lines.append(body.strip() + "\n")
        return "\n".join(lines)

    def _visit(self, node: ASTNode) -> str:
        method_name = f"_visit_{type(node).__name__}"
        visitor = getattr(self, method_name, self._generic_visit)
        return visitor(node)

    def _generic_visit(self, node: ASTNode) -> str:
        raise NotImplementedError(f"No visitor defined for AST node: {type(node).__name__}")

    def _visit_ProgramNode(self, node: ProgramNode) -> str:
        out = []
        for stmt in node.statements:
            out.append(self._visit(stmt))
        return "\n".join(out)

    def _visit_VarDeclNode(self, node: VarDeclNode) -> str:
        val_code = self._visit(node.value)
        return f"{self._indent()}{node.name} = {val_code}"

    def _visit_AssignNode(self, node: AssignNode) -> str:
        target_code = self._visit(node.target)
        val_code = self._visit(node.value)
        return f"{self._indent()}{target_code} = {val_code}"

    def _visit_ExprStmtNode(self, node: ExprStmtNode) -> str:
        expr_code = self._visit(node.expr)
        return f"{self._indent()}{expr_code}"

    def _visit_block(self, statements: List[ASTNode]) -> str:
        if not statements:
            return f"{self.indent_str * (self.indent_level + 1)}pass"
        self.indent_level += 1
        lines = [self._visit(stmt) for stmt in statements]
        self.indent_level -= 1
        return "\n".join(lines)

    def _visit_IfNode(self, node: IfNode) -> str:
        cond_code = self._visit(node.condition)
        out = [f"{self._indent()}if {cond_code}:"]
        out.append(self._visit_block(node.then_branch))

        for elif_branch in node.elif_branches:
            elif_cond = self._visit(elif_branch.condition)
            out.append(f"{self._indent()}elif {elif_cond}:")
            out.append(self._visit_block(elif_branch.body))

        if node.else_branch is not None:
            out.append(f"{self._indent()}else:")
            out.append(self._visit_block(node.else_branch))

        return "\n".join(out)

    def _visit_WhileNode(self, node: WhileNode) -> str:
        cond_code = self._visit(node.condition)
        out = [f"{self._indent()}while {cond_code}:"]
        out.append(self._visit_block(node.body))
        return "\n".join(out)

    def _visit_ForNode(self, node: ForNode) -> str:
        iter_code = self._visit(node.iterable)
        out = [f"{self._indent()}for {node.var_name} in {iter_code}:"]
        out.append(self._visit_block(node.body))
        return "\n".join(out)

    def _visit_FunctionDefNode(self, node: FunctionDefNode) -> str:
        params_str = ", ".join(node.params)
        out = [f"{self._indent()}def {node.name}({params_str}):"]
        out.append(self._visit_block(node.body))
        return "\n".join(out)

    def _visit_ReturnNode(self, node: ReturnNode) -> str:
        if node.value is not None:
            val_code = self._visit(node.value)
            return f"{self._indent()}return {val_code}"
        return f"{self._indent()}return"

    def _visit_BreakNode(self, node: BreakNode) -> str:
        return f"{self._indent()}break"

    def _visit_ContinueNode(self, node: ContinueNode) -> str:
        return f"{self._indent()}continue"

    # Expressions
    def _visit_IntegerLiteralNode(self, node: IntegerLiteralNode) -> str:
        # Leading dot is stripped to pure integer
        return str(node.value)

    def _visit_FloatLiteralNode(self, node: FloatLiteralNode) -> str:
        return str(node.value)

    def _visit_GhostValueNode(self, node: GhostValueNode) -> str:
        # Bare number wrapped in GhostValue
        return f"GhostValue({node.value})"

    def _visit_StringLiteralNode(self, node: StringLiteralNode) -> str:
        return repr(node.value)

    def _visit_BooleanLiteralNode(self, node: BooleanLiteralNode) -> str:
        return "True" if node.value else "False"

    def _visit_NoneLiteralNode(self, node: NoneLiteralNode) -> str:
        return "None"

    def _visit_IdentifierNode(self, node: IdentifierNode) -> str:
        return self.IDENTIFIER_MAP.get(node.name, node.name)

    def _visit_BinaryOpNode(self, node: BinaryOpNode) -> str:
        left_code = self._visit(node.left)
        right_code = self._visit(node.right)
        op_code = self.BINARY_OP_MAP.get(node.op, node.op)
        return f"({left_code} {op_code} {right_code})"

    def _visit_UnaryOpNode(self, node: UnaryOpNode) -> str:
        operand_code = self._visit(node.operand)
        if node.op == "bukan":
            return f"(not {operand_code})"
        return f"({node.op}{operand_code})"

    def _visit_CallNode(self, node: CallNode) -> str:
        callee_code = self._visit(node.callee)
        args_code = ", ".join(self._visit(arg) for arg in node.args)
        return f"{callee_code}({args_code})"

    def _visit_ListNode(self, node: ListNode) -> str:
        elements_code = ", ".join(self._visit(elem) for elem in node.elements)
        return f"[{elements_code}]"

    def _visit_IndexNode(self, node: IndexNode) -> str:
        target_code = self._visit(node.target)
        idx_code = self._visit(node.index)
        return f"{target_code}[{idx_code}]"

    def _visit_StyleRuleNode(self, node: StyleRuleNode) -> str:
        props_str = ", ".join(f"{k}: {v}" for k, v in node.properties.items())
        return f"{self._indent()}# [Cocohode Style] .{node.name} {{ {props_str} }}"

    def _visit_UIElementNode(self, node: UIElementNode) -> str:
        func_name = "blok" if node.tag == "blok" else ("tombol_s" if node.tag == "tombol-s" else "tombol_d")
        content_code = self._visit(node.content) if isinstance(node.content, ASTNode) else repr(node.content)
        chain = f"{func_name}({content_code})"
        if node.container_class:
            chain += f".kelas({node.container_class!r})"
        if node.text_class:
            chain += f".kelas_teks({node.text_class!r})"
        if node.alignment:
            chain += ".tengah()"
        if node.name_var:
            return f"{self._indent()}{node.name_var} = {chain}"
        return f"{self._indent()}{chain}"

    def _visit_MethodCallNode(self, node: MethodCallNode) -> str:
        target_code = self._visit(node.target)
        py_method = "kelas_teks" if node.method in ("kelas-teks", "kelas_teks") else node.method
        args_code = ", ".join(self._visit(arg) for arg in node.args)
        return f"{target_code}.{py_method}({args_code})"

    def _visit_StringModifierNode(self, node: StringModifierNode) -> str:
        return repr(node.text)
