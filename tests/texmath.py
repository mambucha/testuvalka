"""Перетворювач надрукованого LaTeX умов у вирази sympy – для НЕЗАЛЕЖНОЇ
перевірки еталонів: тест бере те, що бачить студент, а не параметри, з яких
шаблон рахував відповідь. Підтримує рівно те, що трапляється в умовах
explog_thematic: \\frac, \\sqrt[n], \\log_{b}, \\lg, степені, {,}, \\left( \\right).
"""

import re

import sympy as sp
from sympy.parsing.sympy_parser import (
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

X, A, C = sp.symbols("x a c")
_LOCAL = {"x": X, "a": A, "c": C, "log": sp.log, "sqrt": sp.sqrt, "pi": sp.pi,
          "Abs": sp.Abs, "Rational": sp.Rational}
_TRANSFORMS = standard_transformations + (implicit_multiplication_application,)


def _group(s: str, i: int) -> tuple[str, int]:
    """s[i] == "{" -> (вміст, позиція після закривної)."""
    assert s[i] == "{", (s, i)
    depth = 0
    for j in range(i, len(s)):
        if s[j] == "{":
            depth += 1
        elif s[j] == "}":
            depth -= 1
            if depth == 0:
                return s[i + 1:j], j + 1
    raise ValueError(s)


def _log_arg(s: str, j: int) -> tuple[str, int]:
    """Аргумент логарифма: дріб, корінь, число (можливо з коренем) чи буква."""
    while j < len(s) and s[j] == " ":
        j += 1
    for cmd in (r"\frac", r"\sqrt"):
        if s.startswith(cmd, j):
            k = j + len(cmd)
            if s.startswith("[", k):
                k = s.index("]", k) + 1
            _, k = _group(s, k)
            if cmd == r"\frac":
                _, k = _group(s, k)
            return s[j:k], k
    m = re.compile(r"[0-9]+(?:\{,\}[0-9]+)?").match(s, j)
    if m:
        k = m.end()
        if s.startswith(r"\sqrt", k):                 # 3\sqrt{3}
            _, k2 = _group(s, k + 5)
            return s[j:k2], k2
        return s[j:k], k
    return s[j], j + 1                                # буква


def to_py(s: str) -> str:
    out = []
    i = 0
    while i < len(s):
        if s.startswith(r"\left(", i):
            out.append("(")
            i += 6
        elif s.startswith(r"\right)", i):
            out.append(")")
            i += 7
        elif s.startswith((r"\frac", r"\dfrac", r"\tfrac"), i):
            j = s.index("{", i)
            a, j = _group(s, j)
            b, j = _group(s, j)
            out.append(f"(({to_py(a)})/({to_py(b)}))")
            i = j
        elif s.startswith(r"\sqrt[", i):
            close = s.index("]", i)
            n = s[i + 6:close]
            a, j = _group(s, close + 1)
            out.append(f"(({to_py(a)})**(Rational(1,{n})))")
            i = j
        elif s.startswith(r"\sqrt", i):
            a, j = _group(s, i + 5)
            out.append(f"sqrt({to_py(a)})")
            i = j
        elif s.startswith(r"\log_", i):
            base, j = _group(s, i + 5)
            arg, j = _log_arg(s, j)
            out.append(f"log({to_py(arg)}, {to_py(base)})")
            i = j
        elif s.startswith(r"\lg", i):
            arg, j = _log_arg(s, i + 3)
            out.append(f"log({to_py(arg)}, 10)")
            i = j
        elif s.startswith(r"\cdot", i):
            out.append("*")
            i += 5
        elif s.startswith(r"\pi", i):
            out.append("pi")
            i += 3
        elif s.startswith("{,}", i):
            out.append(".")
            i += 3
        elif s[i] == "^":
            if s[i + 1] == "{":
                a, j = _group(s, i + 1)
                out.append(f"**({to_py(a)})")
                i = j
            else:
                out.append(f"**{s[i + 1]}")
                i += 2
        elif s[i] == "{":
            a, j = _group(s, i)
            out.append(f"({to_py(a)})")
            i = j
        elif s.startswith(r"\,", i):
            i += 2
        else:
            out.append(s[i])
            i += 1
    return "".join(out)


def tex(s: str):
    """LaTeX -> вираз sympy; десяткові дроби робимо точними."""
    s = re.sub(r"\|([^|]+)\|", r"Abs(\1)", s)
    # мішане число 1\frac{4}{7} – це сума, а не добуток
    s = re.sub(r"(?<![\d.])(\d+)\\frac\{(\d+)\}\{(\d+)\}", r"{\1+\\frac{\2}{\3}}", s)
    py = to_py(s)
    py = re.sub(r"(\d+\.\d+)", lambda m: f"Rational('{m.group(1)}')", py)
    return parse_expr(py, local_dict=_LOCAL, transformations=_TRANSFORMS)


_REL = re.compile(r"\\leqslant|\\geqslant|<|>|=")
_REL_MAP = {r"\leqslant": "<=", r"\geqslant": ">=", "<": "<", ">": ">", "=": "="}


def relation(s: str):
    """«L op R» -> (L, op, R)."""
    m = _REL.search(s)
    return tex(s[:m.start()]), _REL_MAP[m.group()], tex(s[m.end():])


def holds(lhs, op, rhs, xv) -> bool:
    lv = float(lhs.subs(X, xv))
    rv = float(rhs.subs(X, xv))
    return {"<": lv < rv, "<=": lv <= rv, ">": lv > rv, ">=": lv >= rv}[op]
