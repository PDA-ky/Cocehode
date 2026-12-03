"""
Runtime helper for the Cocehode programming language.
Provides GhostValue representation and built-in functions.
"""

from typing import Any, Union


class GhostValue:
    """
    GhostValue is a special research data type for bare numbers (numbers without
    a leading dot and without a decimal point).
    It retains internal ghost representation until explicitly cast via bul() or des().
    """

    def __init__(self, raw_value: Union[int, float, str, "GhostValue"]):
        if isinstance(raw_value, GhostValue):
            self.value = raw_value.value
        elif isinstance(raw_value, str):
            try:
                self.value = int(raw_value)
            except ValueError:
                self.value = float(raw_value)
        else:
            self.value = raw_value

    @property
    def is_ghost(self) -> bool:
        return True

    def __repr__(self) -> str:
        return f"GhostValue({self.value})"

    def __str__(self) -> str:
        return f"GhostValue({self.value})"

    def __int__(self) -> int:
        return int(self.value)

    def __float__(self) -> float:
        return float(self.value)

    def __bool__(self) -> bool:
        return bool(self.value)

    def __hash__(self) -> int:
        return hash(("GhostValue", self.value))

    # Comparisons
    def __eq__(self, other: Any) -> bool:
        if isinstance(other, GhostValue):
            return self.value == other.value
        return self.value == other

    def __ne__(self, other: Any) -> bool:
        return not (self == other)

    def __lt__(self, other: Any) -> bool:
        val = other.value if isinstance(other, GhostValue) else other
        return self.value < val

    def __le__(self, other: Any) -> bool:
        val = other.value if isinstance(other, GhostValue) else other
        return self.value <= val

    def __gt__(self, other: Any) -> bool:
        val = other.value if isinstance(other, GhostValue) else other
        return self.value > val

    def __ge__(self, other: Any) -> bool:
        val = other.value if isinstance(other, GhostValue) else other
        return self.value >= val

    # Arithmetic (returns new GhostValue)
    def __add__(self, other: Any) -> "GhostValue":
        val = other.value if isinstance(other, GhostValue) else other
        return GhostValue(self.value + val)

    def __radd__(self, other: Any) -> "GhostValue":
        val = other.value if isinstance(other, GhostValue) else other
        return GhostValue(val + self.value)

    def __sub__(self, other: Any) -> "GhostValue":
        val = other.value if isinstance(other, GhostValue) else other
        return GhostValue(self.value - val)

    def __rsub__(self, other: Any) -> "GhostValue":
        val = other.value if isinstance(other, GhostValue) else other
        return GhostValue(val - self.value)

    def __mul__(self, other: Any) -> "GhostValue":
        val = other.value if isinstance(other, GhostValue) else other
        return GhostValue(self.value * val)

    def __rmul__(self, other: Any) -> "GhostValue":
        val = other.value if isinstance(other, GhostValue) else other
        return GhostValue(val * self.value)

    def __truediv__(self, other: Any) -> "GhostValue":
        val = other.value if isinstance(other, GhostValue) else other
        return GhostValue(self.value / val)

    def __rtruediv__(self, other: Any) -> "GhostValue":
        val = other.value if isinstance(other, GhostValue) else other
        return GhostValue(val / self.value)

    def __floordiv__(self, other: Any) -> "GhostValue":
        val = other.value if isinstance(other, GhostValue) else other
        return GhostValue(self.value // val)

    def __rfloordiv__(self, other: Any) -> "GhostValue":
        val = other.value if isinstance(other, GhostValue) else other
        return GhostValue(val // self.value)

    def __mod__(self, other: Any) -> "GhostValue":
        val = other.value if isinstance(other, GhostValue) else other
        return GhostValue(self.value % val)

    def __rmod__(self, other: Any) -> "GhostValue":
        val = other.value if isinstance(other, GhostValue) else other
        return GhostValue(val % self.value)


# Built-in functions
def spill(*args, **kwargs) -> None:
    """Print output to stdout (spill in Cocehode)."""
    print(*args, **kwargs)


def masukkin(prompt: str = "") -> str:
    """Read input string from user (masukkin in Cocehode)."""
    return input(prompt)


def bul(val: Any) -> int:
    """Cast to integer (bul in Cocehode)."""
    if isinstance(val, GhostValue):
        return int(val.value)
    if isinstance(val, str):
        try:
            return int(val)
        except ValueError:
            try:
                return int(float(val))
            except ValueError:
                raise ValueError(f"could not convert string to int: {val!r}") from None
    try:
        return int(val)
    except Exception:
        raise ValueError(f"could not convert string to int: {val!r}") from None


def des(val: Any) -> float:
    """Cast to float / decimal (des in Cocehode)."""
    if isinstance(val, GhostValue):
        return float(val.value)
    try:
        return float(val)
    except Exception:
        raise ValueError(f"could not convert string to float: {val!r}") from None


def panjang(val: Any) -> int:
    """Return length of string, list, or collection (panjang in Cocehode)."""
    return len(val)


# ============================================================================
# Visual Syntax UI Runtime Components
# ============================================================================

class UIElement:
    """Base runtime class for Cocohode visual UI elements."""

    def __init__(self, tag: str, content: Any = ""):
        self.tag = tag
        self.content = content
        self._container_class: Optional[str] = None
        self._text_class: Optional[str] = None
        self._name_var: Optional[str] = None
        self._alignment: Optional[str] = None

    def kelas(self, class_name: Any):
        self._container_class = str(class_name)
        return self

    def kelas_teks(self, class_name: Any):
        self._text_class = str(class_name)
        return self

    def nama(self, name_var: Any):
        self._name_var = str(name_var)
        return self

    def tengah(self, param: Any = None):
        self._alignment = "tengah"
        return self

    def __repr__(self) -> str:
        attrs = [f"tag={self.tag!r}", f"content={self.content!r}"]
        if self._name_var:
            attrs.append(f"nama={self._name_var!r}")
        if self._container_class:
            attrs.append(f"kelas={self._container_class!r}")
        if self._text_class:
            attrs.append(f"kelas_teks={self._text_class!r}")
        if self._alignment:
            attrs.append(f"posisi={self._alignment!r}")
        return f"UIElement({', '.join(attrs)})"


class UIBlock(UIElement):
    def __init__(self, content: Any = ""):
        super().__init__("blok", content)


class UIButton(UIElement):
    def __init__(self, content: Any = "", btn_type: str = "submit"):
        tag = "tombol-s" if btn_type == "submit" else "tombol-d"
        super().__init__(tag, content)
        self.btn_type = btn_type


def blok(content: Any = "") -> UIBlock:
    """Create a UI container/panel element."""
    return UIBlock(content)


def tombol_s(content: Any = "") -> UIButton:
    """Create a UI submit button (default green)."""
    return UIButton(content, btn_type="submit")


def tombol_d(content: Any = "") -> UIButton:
    """Create a UI cancel/exit button (default red)."""
    return UIButton(content, btn_type="button")


def get_runtime_globals() -> dict:
    """Return dict of built-ins for execution environment."""
    return {
        "GhostValue": GhostValue,
        "spill": spill,
        "masukkin": masukkin,
        "bul": bul,
        "des": des,
        "panjang": panjang,
        "blok": blok,
        "tombol_s": tombol_s,
        "tombol_d": tombol_d,
        "UIElement": UIElement,
        "UIBlock": UIBlock,
        "UIButton": UIButton,
    }
