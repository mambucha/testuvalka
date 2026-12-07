"""Многогранники: призма, паралелепіпед, піраміда (§4 п.16–18 «Математики 11»
Мерзляка, 2019, рівень стандарту; геометрія). Об'єми (§6 п.22) – ще не
вивчали, тож їх тут немає.

ЗВ'ЯЗНІСТЬ (побажання викладача, як у explog_thematic): кожне питання – про
ОДИН многогранник, а поля – кроки розв'язання саме його задачі (діагональ
основи -> діагональ призми -> бічна поверхня -> повна). Не набір окремих
прикладів.

Числа: спершу відповідь, потім умова. Довжини підібрано так, щоб корені
виходили цілими там, де в підручнику цілі (піфагорові трійки й четвірки),
а там, де відповідь природно ірраціональна (6√3, 72√6), вона така й лишається:
студент вводить її точно – 6sqrt(3) або 6√3.

ДВА ІНТЕРАКТИВИ (номерки на рисунку клацаються, як в ex_graphs): кути в
піраміді (вправи 18.3, 18.4 і завдання 10 тесту «Перевірте себе») і кути
діагоналі прямокутного паралелепіпеда з площинами (17.9, 17.10). Номери
переставлено для кожного студента, тож списати «третій» марно.

ПЕРЕНЕСЕННЯ ПОМИЛКИ (_carry): наступний крок звіряється з власним попереднім
результатом студента. Запобіжники ті самі, що в explog: де крок залежить від
двох власних значень, хоч одне мусить бути правильним; і не переноситься
значення, що збігається з власним вхідним (h = r·tg45° = r) – інакше одне
число в усіх полях збирало б бали.
"""

from __future__ import annotations

import math
import random

import sympy as sp

from app.bank import solid3d as S
from engine import Part, Question, template

R = sp.Rational
I = sp.Integer
SQ = sp.sqrt

SECONDS = 480  # 8 хвилин на задачу (рішення викладача)

_HINT = ("(Відповіді – числа без одиниць вимірювання, точно, не округлюючи: "
         "корінь – 6sqrt(3) або 6√3 (кнопка √ є на «⌨ Клавіатурі»), дріб – 3/2.)")
_HINT_DEG = "(Кут – у градусах, лише число, напр. 60.)"
_HINT_PICK = ("Номерки біля кутів можна клацати: номер впишеться в поле, "
              "де стоїть курсор.")

# sin, cos, tg «табличних» кутів
_TRIG = {
    30: (R(1, 2), SQ(3) / 2, SQ(3) / 3),
    45: (SQ(2) / 2, SQ(2) / 2, I(1)),
    60: (SQ(3) / 2, R(1, 2), SQ(3)),
}


def _is_sq(n: int) -> bool:
    return n >= 0 and math.isqrt(n) ** 2 == n


def _triples(limit: int):
    """Піфагорові трійки (p, q, c), p < q, з катетами до limit."""
    out = []
    for p in range(1, limit + 1):
        for q in range(p + 1, limit + 1):
            if _is_sq(p * p + q * q):
                out.append((p, q, math.isqrt(p * p + q * q)))
    return out


_TRI = _triples(40)
_QUADS = [(a, b, c, math.isqrt(a * a + b * b + c * c))
          for a in range(1, 21) for b in range(a, 21) for c in range(b, 25)
          if _is_sq(a * a + b * b + c * c) and len({a, b, c}) >= 2]


def _t(v) -> str:
    """Точне число в LaTeX: 6\\sqrt{3}, \\frac{3}{2}."""
    return sp.latex(sp.nsimplify(v))


def _deg(phi: int) -> str:
    return rf"{phi}^{{\circ}}"


def _eq(u, v) -> bool:
    try:
        return abs(float(sp.N(u, 30)) - float(sp.N(v, 30))) < 1e-9
    except (TypeError, ValueError):
        return False


def _carry(fn, keys, need=()):
    """Еталон кроку з ВЛАСНИХ попередніх значень студента.

    need – пари (ключ, еталон): хоч одне з цих власних значень мусить бути
    правильним (крок із двох вигаданих чисел не рахуємо). Значення, що
    збігається з котримось власним вхідним, не переносимо (див. шапку)."""
    def carry(prev):
        try:
            vals = [sp.sympify(prev[k]) for k in keys]
            if need and not any(_eq(prev[k], true) for k, true in need):
                return None
            alt = sp.simplify(fn(*vals))
            if not alt.is_real or float(alt) <= 0:
                return None
            if any(_eq(alt, v) for v in vals):
                return None
            return alt
        except (TypeError, ValueError, ZeroDivisionError, KeyError, AttributeError):
            return None
    return carry


def _part(key, label, answer, carry=None, keys=()):
    if carry is None:
        return Part(key, label, answer, points=1)
    return Part(key, label, answer, points=1, carry=carry, carry_from=tuple(keys))


def _q(key, given, asks, parts, svg, params, hint=_HINT):
    lines = [given] + [f"{n}) {a}" for n, a in enumerate(asks, 1)] + ([hint] if hint else [])
    return Question(key=key, statement="\n".join(lines), parts=parts,
                    seconds=SECONDS, svg=svg, params=params)


# ==========================================================================
# п.16. Призма
# ==========================================================================

_AHD = [(a, h, math.isqrt(2 * a * a + h * h))
        for a in range(1, 13) for h in range(1, 25) if _is_sq(2 * a * a + h * h)]


@template("prism_quad")
def _prism_quad(rng: random.Random) -> Question:
    """Правильна чотирикутна призма по кроках (16.6, 16.10, 16.21; тест 2, 4)."""
    branch = rng.choice(["ah", "aD", "Dphi"])
    fig = S.prism(S.square_base(1.0), 1.5)
    fig.seg("A", "C", S.ACCENT, 2).seg("A", "C1", S.ACCENT, 2)
    name = "правильної чотирикутної призми $ABCDA_1B_1C_1D_1$"
    if branch == "ah":
        a = I(rng.randint(2, 12))
        h = I(rng.choice([k for k in range(2, 16) if k != a]))
        d, D, Sb = a * SQ(2), SQ(2 * a ** 2 + h ** 2), 4 * a * h
        given = f"Сторона основи {name} дорівнює ${_t(a)}$ см, а висота – ${_t(h)}$ см."
        asks = ["Знайдіть діагональ основи $AC$.", "Знайдіть діагональ призми $AC_1$.",
                "Знайдіть площу бічної поверхні призми.", "Знайдіть площу повної поверхні призми."]
        parts = [
            _part("d", "1) $AC$ (см):", d),
            _part("D", "2) $AC_1$ (см):", D, _carry(lambda x: SQ(x ** 2 + h ** 2), ("d",)), ("d",)),
            _part("Sb", "3) бічна поверхня (см²):", Sb),
            _part("Sp", "4) повна поверхня (см²):", Sb + 2 * a ** 2,
                  _carry(lambda s: s + 2 * a ** 2, ("Sb",)), ("Sb",)),
        ]
        params = {"branch": branch, "a": a, "h": h}
    elif branch == "aD":
        a0, h0, D0 = rng.choice([t for t in _AHD if t[0] != t[1]])
        k = rng.choice([1, 1, 2]) if D0 <= 12 else 1
        a, h, D = I(a0 * k), I(h0 * k), I(D0 * k)
        d = a * SQ(2)
        given = (f"Сторона основи {name} дорівнює ${_t(a)}$ см, а діагональ призми "
                 f"$AC_1$ – ${_t(D)}$ см.")
        asks = ["Знайдіть діагональ основи $AC$.", "Знайдіть висоту призми.",
                "Знайдіть площу бічної поверхні призми.", "Знайдіть площу повної поверхні призми."]
        parts = [
            _part("d", "1) $AC$ (см):", d),
            _part("h", "2) висота (см):", h, _carry(lambda x: SQ(D ** 2 - x ** 2), ("d",)), ("d",)),
            _part("Sb", "3) бічна поверхня (см²):", 4 * a * h,
                  _carry(lambda x: 4 * a * x, ("h",)), ("h",)),
            _part("Sp", "4) повна поверхня (см²):", 4 * a * h + 2 * a ** 2,
                  _carry(lambda s: s + 2 * a ** 2, ("Sb",)), ("Sb",)),
        ]
        params = {"branch": branch, "a": a, "D": D}
    else:
        phi = rng.choice([30, 45, 60])
        sin, cos, _tg = _TRIG[phi]
        D = I(rng.choice([4, 6, 8, 10, 12, 14, 16, 20]))
        d, h = D * cos, D * sin
        a = sp.simplify(d / SQ(2))
        fig.angle("A", "C", "C1", S.ACCENT, radius=24)
        given = (f"Діагональ {name} дорівнює ${_t(D)}$ см і утворює з площиною основи "
                 f"кут ${_deg(phi)}$.")
        asks = ["Знайдіть висоту призми.", "Знайдіть діагональ основи $AC$.",
                "Знайдіть сторону основи.", "Знайдіть площу бічної поверхні призми."]
        parts = [
            _part("h", "1) висота (см):", h),
            _part("d", "2) $AC$ (см):", d),
            _part("a", "3) сторона основи (см):", a, _carry(lambda x: x / SQ(2), ("d",)), ("d",)),
            _part("Sb", "4) бічна поверхня (см²):", sp.simplify(4 * a * h),
                  _carry(lambda x, y: 4 * x * y, ("a", "h"), need=(("a", a), ("h", h))), ("a", "h")),
        ]
        params = {"branch": branch, "D": D, "phi": phi}
    return _q("prism_quad", given, asks, parts, fig.svg(), params)


@template("prism_tri")
def _prism_tri(rng: random.Random) -> Question:
    """Правильна трикутна призма по кроках (16.7, 16.11; тест 5)."""
    branch = rng.choice(["aL", "square", "ah"])
    fig = S.prism(S.triangle_base(1.2), 1.4)
    fig.seg("A", "B1", S.ACCENT, 2)
    name = "правильної трикутної призми $ABCA_1B_1C_1$"
    so_k = SQ(3) / 4
    if branch == "aL":
        p, q, c = rng.choice([t for t in _TRI if t[2] <= 30])
        a, h, L = (I(p), I(q), I(c)) if rng.random() < 0.5 else (I(q), I(p), I(c))
        So = a ** 2 * so_k
        given = (f"Сторона основи {name} дорівнює ${_t(a)}$ см, а діагональ бічної грані "
                 f"$AB_1$ – ${_t(L)}$ см.")
        asks = ["Знайдіть висоту призми.", "Знайдіть площу основи.",
                "Знайдіть площу бічної поверхні.", "Знайдіть площу повної поверхні."]
        parts = [
            _part("h", "1) висота (см):", h),
            _part("So", "2) площа основи (см²):", So),
            _part("Sb", "3) бічна поверхня (см²):", 3 * a * h, _carry(lambda x: 3 * a * x, ("h",)), ("h",)),
            _part("Sp", "4) повна поверхня (см²):", 3 * a * h + 2 * So,
                  _carry(lambda s, o: s + 2 * o, ("Sb", "So"), need=(("Sb", 3 * a * h), ("So", So))),
                  ("Sb", "So")),
        ]
        params = {"branch": branch, "a": a, "L": L}
    elif branch == "square":
        L = I(rng.choice([2, 4, 6, 8, 10, 12, 14]))
        a = L * SQ(2) / 2
        So = sp.simplify(a ** 2 * so_k)
        Sb = sp.simplify(3 * a ** 2)
        given = (f"Бічні грані {name} – квадрати, діагональ кожного з них дорівнює "
                 f"${_t(L)}$ см.")
        asks = ["Знайдіть ребро призми.", "Знайдіть площу бічної поверхні.",
                "Знайдіть площу основи.", "Знайдіть площу повної поверхні."]
        parts = [
            _part("a", "1) ребро (см):", a),
            _part("Sb", "2) бічна поверхня (см²):", Sb, _carry(lambda x: 3 * x ** 2, ("a",)), ("a",)),
            _part("So", "3) площа основи (см²):", So, _carry(lambda x: x ** 2 * so_k, ("a",)), ("a",)),
            _part("Sp", "4) повна поверхня (см²):", Sb + 2 * So,
                  _carry(lambda s, o: s + 2 * o, ("Sb", "So"), need=(("Sb", Sb), ("So", So))),
                  ("Sb", "So")),
        ]
        params = {"branch": branch, "L": L}
    else:
        a = I(rng.randint(2, 12))
        h = I(rng.choice([k for k in range(2, 16) if k != a]))
        So = a ** 2 * so_k
        given = f"Сторона основи {name} дорівнює ${_t(a)}$ см, а висота – ${_t(h)}$ см."
        asks = ["Знайдіть площу основи.", "Знайдіть діагональ бічної грані $AB_1$.",
                "Знайдіть площу бічної поверхні.", "Знайдіть площу повної поверхні."]
        parts = [
            _part("So", "1) площа основи (см²):", So),
            _part("L", "2) $AB_1$ (см):", SQ(a ** 2 + h ** 2)),
            _part("Sb", "3) бічна поверхня (см²):", 3 * a * h),
            _part("Sp", "4) повна поверхня (см²):", 3 * a * h + 2 * So,
                  _carry(lambda s, o: s + 2 * o, ("Sb", "So"), need=(("Sb", 3 * a * h), ("So", So))),
                  ("Sb", "So")),
        ]
        params = {"branch": branch, "a": a, "h": h}
    return _q("prism_tri", given, asks, parts, fig.svg(), params)


def _rhombus_prism(rng):
    p, q, s = rng.choice([t for t in _TRI if t[1] <= 15])
    d1, d2 = 2 * p, 2 * q
    hs = [H for H in range(2, 41) if _is_sq(d1 * d1 + H * H)]
    if not hs:
        return None
    H = rng.choice(hs)
    D = math.isqrt(d1 * d1 + H * H)
    d1, d2, s, H, D = I(d1), I(d2), I(s), I(H), I(D)
    fig = S.prism([("A", 0.0, 0.45), ("B", 0.85, 0.0), ("C", 1.7, 0.45), ("D", 0.85, 0.9)], 1.3)
    fig.seg("B", "D").seg("B", "D1", S.ACCENT, 2)
    given = (f"Основою прямої призми $ABCDA_1B_1C_1D_1$ є ромб $ABCD$ з діагоналями "
             f"${_t(d1)}$ см і ${_t(d2)}$ см. Менша діагональ призми дорівнює ${_t(D)}$ см.")
    asks = ["Знайдіть сторону ромба.", "Знайдіть висоту призми.",
            "Знайдіть площу бічної поверхні.", "Знайдіть площу повної поверхні."]
    Sb = 4 * s * H
    parts = [
        _part("s", "1) сторона ромба (см):", s),
        _part("H", "2) висота (см):", H),
        _part("Sb", "3) бічна поверхня (см²):", Sb,
              _carry(lambda x, y: 4 * x * y, ("s", "H"), need=(("s", s), ("H", H))), ("s", "H")),
        _part("Sp", "4) повна поверхня (см²):", Sb + d1 * d2,
              _carry(lambda x: x + d1 * d2, ("Sb",)), ("Sb",)),
    ]
    return given, asks, parts, fig, {"branch": "rhombus", "d1": d1, "d2": d2, "D": D}


def _right_tri_prism(rng):
    p, q, c = rng.choice([t for t in _TRI if t[1] <= 24])
    H = rng.randint(2, 14)
    p, q, c, H = I(p), I(q), I(c), I(H)
    So, P = p * q / 2, p + q + c
    Sp = 2 * So + P * H
    t = 2 * math.pi / 3
    fig = S.prism([("A", 0.0, 0.0), ("B", 1.5, 0.0),
                   ("C", 0.75 + 0.75 * math.cos(t), 0.75 * math.sin(t))], 1.2)
    fig.right("C", "A", "B")
    given = (f"Основою прямої призми $ABCA_1B_1C_1$ є прямокутний трикутник $ABC$ "
             rf"($\angle C = 90^{{\circ}}$) з катетами ${_t(p)}$ см і ${_t(q)}$ см. "
             f"Площа повної поверхні призми дорівнює ${_t(Sp)}$ см².")
    asks = ["Знайдіть гіпотенузу основи.", "Знайдіть площу основи.",
            "Знайдіть висоту призми.", "Знайдіть площу бічної поверхні."]
    parts = [
        _part("c", "1) гіпотенуза (см):", c),
        _part("So", "2) площа основи (см²):", So),
        _part("H", "3) висота (см):", H,
              _carry(lambda x, y: (Sp - 2 * y) / (p + q + x), ("c", "So"),
                     need=(("c", c), ("So", So))), ("c", "So")),
        _part("Sb", "4) бічна поверхня (см²):", P * H,
              _carry(lambda x, y: (p + q + x) * y, ("c", "H"), need=(("c", c), ("H", H))),
              ("c", "H")),
    ]
    return given, asks, parts, fig, {"branch": "right_tri", "p": p, "q": q, "Sp": Sp}


_LEGS = [(t[0], t[1], t[2]) for t in _TRI] + [(t[1], t[0], t[2]) for t in _TRI]
# Рівнобічна трапеція: (x, h, c) – півріжниця основ, висота, бічна сторона;
# (y, h, d) – півсума основ, та сама висота, діагональ. Усе цілим.
_TRAPEZOIDS = [(x, ht, c, y, dg) for x, ht, c in _LEGS if c <= 30
               for y, ht2, dg in _LEGS if ht2 == ht and y > x and dg <= 40]


def _trapezoid_prism(rng):
    x, ht, c, y, dg = rng.choice(_TRAPEZOIDS)
    b1, b2 = y - x, y + x
    H = rng.randint(2, 12)
    b1, b2, c, ht, dg, H = I(b1), I(b2), I(c), I(ht), I(dg), I(H)
    Sd = dg * H
    fig = S.prism([("A", 0.0, 0.0), ("D", 1.8, 0.0), ("C", 1.3, 0.85), ("B", 0.5, 0.85)], 1.2)
    fig.fill(["A", "C", "C1", "A1"]).seg("A", "C").seg("A1", "C1")
    given = (f"Основою прямої призми $ABCDA_1B_1C_1D_1$ є рівнобічна трапеція $ABCD$ "
             f"з основами $BC = {_t(b1)}$ см і $AD = {_t(b2)}$ см та бічною стороною "
             f"${_t(c)}$ см. Площа діагонального перерізу $AA_1C_1C$ дорівнює ${_t(Sd)}$ см².")
    asks = ["Знайдіть висоту трапеції.", "Знайдіть діагональ трапеції $AC$.",
            "Знайдіть висоту призми.", "Знайдіть площу бічної поверхні призми."]
    P = b1 + b2 + 2 * c
    parts = [
        _part("ht", "1) висота трапеції (см):", ht),
        _part("dg", "2) $AC$ (см):", dg,
              _carry(lambda v: SQ(v ** 2 + ((b1 + b2) / 2) ** 2), ("ht",)), ("ht",)),
        _part("H", "3) висота призми (см):", H, _carry(lambda v: Sd / v, ("dg",)), ("dg",)),
        _part("Sb", "4) бічна поверхня (см²):", P * H, _carry(lambda v: P * v, ("H",)), ("H",)),
    ]
    return given, asks, parts, fig, {"branch": "trapezoid", "b1": b1, "b2": b2, "c": c, "Sd": Sd}


@template("prism_right")
def _prism_right(rng: random.Random) -> Question:
    """Пряма призма з неправильною основою (16.19, 16.28; тест 6)."""
    while True:
        maker = rng.choice([_rhombus_prism, _right_tri_prism, _trapezoid_prism])
        built = maker(rng)
        if built is not None:
            break
    given, asks, parts, fig, params = built
    return _q("prism_right", given, asks, parts, fig.svg(), params)


@template("prism_hex")
def _prism_hex(rng: random.Random) -> Question:
    """Правильна шестикутна призма (16.16; 16.29)."""
    branch = rng.choice(["ah", "equal"])
    fig = S.prism(S.regular_base(6, 0.75), 1.3)
    for n, off in (("F", (-12, 6)), ("F1", (-12, 2)), ("A", (-6, 16)), ("A1", (-4, 15))):
        fig.label_at[n] = off
    name = "правильної шестикутної призми $ABCDEFA_1B_1C_1D_1E_1F_1$"
    if branch == "ah":
        a = I(rng.randint(2, 10))
        h = I(rng.choice([k for k in range(2, 16) if k != a]))
        So = 3 * SQ(3) * a ** 2 / 2
        Sb = 6 * a * h
        fig.seg("A", "D").seg("A", "D1", S.ACCENT, 2)
        given = f"Сторона основи {name} дорівнює ${_t(a)}$ см, а висота – ${_t(h)}$ см."
        asks = ["Знайдіть площу основи.", "Знайдіть площу бічної поверхні.",
                "Знайдіть більшу діагональ призми $AD_1$.", "Знайдіть площу повної поверхні."]
        parts = [
            _part("So", "1) площа основи (см²):", So),
            _part("Sb", "2) бічна поверхня (см²):", Sb),
            _part("D", "3) $AD_1$ (см):", SQ(4 * a ** 2 + h ** 2)),
            _part("Sp", "4) повна поверхня (см²):", Sb + 2 * So,
                  _carry(lambda s, o: s + 2 * o, ("Sb", "So"), need=(("Sb", Sb), ("So", So))),
                  ("Sb", "So")),
        ]
        params = {"branch": branch, "a": a, "h": h}
    else:
        a = I(rng.randint(2, 12))
        fig.seg("A", "C").seg("A", "C1", S.ACCENT, 2).seg("A", "D").seg("A", "D1", S.ACCENT, 2)
        given = f"Кожне ребро {name} дорівнює ${_t(a)}$ см."
        asks = ["Знайдіть меншу діагональ основи $AC$.", "Знайдіть більшу діагональ основи $AD$.",
                "Знайдіть меншу діагональ призми $AC_1$.", "Знайдіть більшу діагональ призми $AD_1$."]
        parts = [
            _part("dc", "1) $AC$ (см):", a * SQ(3)),
            _part("dd", "2) $AD$ (см):", 2 * a),
            _part("Dc", "3) $AC_1$ (см):", 2 * a, _carry(lambda x: SQ(x ** 2 + a ** 2), ("dc",)), ("dc",)),
            _part("Dd", "4) $AD_1$ (см):", a * SQ(5), _carry(lambda x: SQ(x ** 2 + a ** 2), ("dd",)), ("dd",)),
        ]
        params = {"branch": branch, "a": a}
    return _q("prism_hex", given, asks, parts, fig.svg(), params)


@template("prism_section")
def _prism_section(rng: random.Random) -> Question:
    """Переріз правильної призми площиною під кутом до основи (16.13, 16.14)."""
    phi = rng.choice([30, 45, 60])
    sin, cos, tg = _TRIG[phi]
    if rng.random() < 0.5:
        a = I(rng.choice([4, 6, 8, 10, 12, 14, 16]))
        ob = a * SQ(2) / 2
        bm, om = sp.simplify(ob * tg), sp.simplify(ob / cos)
        area = sp.simplify(a * SQ(2) * om / 2)
        fig = S.prism(S.square_base(1.0), 1.5)
        fig.point("O", (0.5, 0.5, 0), label=(-4, 15)).point("M", (1.0, 0.0, 0.75), label=(12, 4))
        fig.fill(["A", "M", "C"]).seg("A", "M", S.ACCENT, 2).seg("M", "C", S.ACCENT, 2)
        fig.seg("A", "C").seg("O", "M").seg("O", "B")
        given = (f"Сторона основи правильної призми $ABCDA_1B_1C_1D_1$ дорівнює ${_t(a)}$ см. "
                 f"Через діагональ $AC$ основи проведено площину, яка утворює з площиною "
                 f"$ABC$ кут ${_deg(phi)}$ і перетинає ребро $BB_1$ у точці $M$; "
                 f"$O$ – точка перетину діагоналей основи.")
        asks = ["Знайдіть відстань $OB$ від точки $B$ до прямої $AC$.", "Знайдіть $BM$.",
                "Знайдіть $OM$ – висоту трикутника $AMC$.", "Знайдіть площу перерізу $AMC$."]
        parts = [
            _part("ob", "1) $OB$ (см):", ob),
            _part("bm", "2) $BM$ (см):", bm, _carry(lambda x: x * tg, ("ob",)), ("ob",)),
            _part("om", "3) $OM$ (см):", om, _carry(lambda x: x / cos, ("ob",)), ("ob",)),
            _part("S", "4) площа перерізу (см²):", area,
                  _carry(lambda x: a * SQ(2) * x / 2, ("om",)), ("om",)),
        ]
        params = {"branch": "quad", "a": a, "phi": phi}
    else:
        a = I(rng.choice([4, 8, 12, 16, 20]))
        ck = a * SQ(3) / 4
        cf, kf = sp.simplify(ck * tg), sp.simplify(ck / cos)
        area = sp.simplify(a / 2 * kf / 2)
        s3 = math.sqrt(3)
        fig = S.prism(S.triangle_base(1.2), 1.4)
        fig.point("D", (0.3, 0.3 * s3, 0), label=(-12, 6))
        fig.point("E", (0.9, 0.3 * s3, 0), label=(12, 8))
        fig.point("K", (0.6, 0.3 * s3, 0), label=(-2, 16))
        fig.point("F", (0.6, 0.6 * s3, 0.7), label=(12, 0))
        fig.fill(["D", "E", "F"]).seg("D", "E").seg("D", "F", S.ACCENT, 2).seg("E", "F", S.ACCENT, 2)
        fig.seg("K", "F").seg("C", "K")
        given = (f"Точки $D$ і $E$ – середини ребер $AC$ і $BC$ правильної призми "
                 f"$ABCA_1B_1C_1$, сторона основи якої дорівнює ${_t(a)}$ см. Площина, що "
                 f"проходить через пряму $DE$ і утворює з площиною $ABC$ кут ${_deg(phi)}$, "
                 f"перетинає ребро $CC_1$ у точці $F$; $K$ – середина відрізка $DE$.")
        asks = ["Знайдіть відстань $CK$ від точки $C$ до прямої $DE$.", "Знайдіть $CF$.",
                "Знайдіть $KF$ – висоту трикутника $DEF$.", "Знайдіть площу перерізу $DEF$."]
        parts = [
            _part("ck", "1) $CK$ (см):", ck),
            _part("cf", "2) $CF$ (см):", cf, _carry(lambda x: x * tg, ("ck",)), ("ck",)),
            _part("kf", "3) $KF$ (см):", kf, _carry(lambda x: x / cos, ("ck",)), ("ck",)),
            _part("S", "4) площа перерізу (см²):", area,
                  _carry(lambda x: a * x / 4, ("kf",)), ("kf",)),
        ]
        params = {"branch": "tri", "a": a, "phi": phi}
    return _q("prism_section", given, asks, parts, fig.svg(), params)


# ==========================================================================
# п.17. Паралелепіпед
# ==========================================================================

def _box_fig():
    return S.prism(S.rect_base(1.5, 1.0), 1.15)


@template("box_rect")
def _box_rect(rng: random.Random) -> Question:
    """Прямокутний паралелепіпед: діагональ, діагональний переріз, поверхня
    (теорема 17.1; 17.4–17.6; тест 7)."""
    branch = rng.choice(["abc", "ratio", "two_diag"])
    fig = _box_fig()
    fig.seg("A", "C").seg("A", "C1", S.ACCENT, 2).fill(["A", "C", "C1", "A1"])
    name = "прямокутного паралелепіпеда $ABCDA_1B_1C_1D_1$"
    if branch == "abc":
        a, b, c = (I(v) for v in rng.sample(range(2, 13), 3))
        ac = SQ(a ** 2 + b ** 2)
        given = f"Виміри {name}: $AB = {_t(a)}$ см, $AD = {_t(b)}$ см, $AA_1 = {_t(c)}$ см."
        asks = ["Знайдіть діагональ основи $AC$.", "Знайдіть діагональ паралелепіпеда $AC_1$.",
                "Знайдіть площу діагонального перерізу $AA_1C_1C$.",
                "Знайдіть площу повної поверхні паралелепіпеда."]
        parts = [
            _part("ac", "1) $AC$ (см):", ac),
            _part("ac1", "2) $AC_1$ (см):", SQ(a ** 2 + b ** 2 + c ** 2),
                  _carry(lambda x: SQ(x ** 2 + c ** 2), ("ac",)), ("ac",)),
            _part("Sd", "3) площа перерізу (см²):", ac * c, _carry(lambda x: x * c, ("ac",)), ("ac",)),
            _part("Sp", "4) повна поверхня (см²):", 2 * (a * b + b * c + a * c)),
        ]
        params = {"branch": branch, "a": a, "b": b, "c": c}
    elif branch == "ratio":
        k1, k2, k3, n = rng.choice([q for q in _QUADS if q[3] <= 21])
        ks = [k1, k2, k3]
        rng.shuffle(ks)
        t = rng.randint(1, max(1, 30 // n))
        a, b, c = (I(k * t) for k in ks)
        D = I(n * t)
        given = (f"Виміри {name} відносяться як $AB : AD : AA_1 = {ks[0]} : {ks[1]} : {ks[2]}$, "
                 f"а діагональ паралелепіпеда дорівнює ${_t(D)}$ см.")
        asks = ["Знайдіть ребро $AB$.", "Знайдіть ребро $AA_1$.",
                "Знайдіть площу діагонального перерізу $AA_1C_1C$.",
                "Знайдіть площу повної поверхні паралелепіпеда."]
        parts = [
            _part("a", "1) $AB$ (см):", a),
            _part("c", "2) $AA_1$ (см):", c),
            _part("Sd", "3) площа перерізу (см²):", SQ(a ** 2 + b ** 2) * c),
            _part("Sp", "4) повна поверхня (см²):", 2 * (a * b + b * c + a * c)),
        ]
        params = {"branch": branch, "ratio": ks, "D": D}
    else:
        p, q, r, n = rng.choice([qq for qq in _QUADS if qq[3] <= 25])
        sides = [p, q, r]
        rng.shuffle(sides)
        a, b, c = (I(v) for v in sides)
        D = I(n)
        ac = SQ(a ** 2 + b ** 2)
        given = (f"У {name} $AB = {_t(a)}$ см, $AD = {_t(b)}$ см, а діагональ $AC_1$ "
                 f"дорівнює ${_t(D)}$ см.")
        asks = ["Знайдіть діагональ основи $AC$.", "Знайдіть висоту $AA_1$.",
                "Знайдіть площу діагонального перерізу $AA_1C_1C$.",
                "Знайдіть площу повної поверхні паралелепіпеда."]
        parts = [
            _part("ac", "1) $AC$ (см):", ac),
            _part("c", "2) $AA_1$ (см):", c, _carry(lambda x: SQ(D ** 2 - x ** 2), ("ac",)), ("ac",)),
            _part("Sd", "3) площа перерізу (см²):", ac * c,
                  _carry(lambda x, y: x * y, ("ac", "c"), need=(("ac", ac), ("c", c))), ("ac", "c")),
            _part("Sp", "4) повна поверхня (см²):", 2 * (a * b + b * c + a * c),
                  _carry(lambda y: 2 * (a * b + (a + b) * y), ("c",)), ("c",)),
        ]
        params = {"branch": branch, "a": a, "b": b, "D": D}
    return _q("box_rect", given, asks, parts, fig.svg(), params)


# Діагональ «верхня вершина -> протилежна нижня» і дві бічні грані верхньої
# вершини. Вершину D (схована, позаду ліворуч) оминаємо: там тісно.
_BOX_XY = {"A": (0, 0), "B": (1, 0), "C": (1, 1), "D": (0, 1)}
_OPPOSITE = {"A": "C", "B": "D", "C": "A", "D": "B"}
def _side_faces(top: str):
    """Дві бічні грані, що містять верхню вершину top+'1'; для кожної –
    (назва площини, вершина основи Q', у яку проектується протилежна)."""
    x, y = _BOX_XY[top]
    q = _OPPOSITE[top]
    qx, qy = _BOX_XY[q]
    # грань x = const (ліва/права) і грань y = const (передня/задня)
    by_x = next(n for n, (vx, vy) in _BOX_XY.items() if vx == x and vy == qy)
    by_y = next(n for n, (vx, vy) in _BOX_XY.items() if vx == qx and vy == y)
    name_x = {0: "ADD_1", 1: "BCC_1"}[x]
    name_y = {0: "ABB_1", 1: "CDD_1"}[y]
    return [(name_x, by_x), (name_y, by_y)]


@template("box_angles")
def _box_angles(rng: random.Random) -> Question:
    """ІНТЕРАКТИВ. Кути діагоналі прямокутного паралелепіпеда з площинами
    (17.9, 17.10): номер кута на рисунку + обчислення.

    Чотири дуги: два правильні кути (з основою і з бічною гранню) і два
    «сусідні» – з ребром, перпендикулярним до тієї самої площини (доповнення
    правильних до 90°). Саме їх і плутають."""
    p, q, d = rng.choice([t for t in _TRI if t[2] <= 30])
    a, b = (I(p), I(q)) if rng.random() < 0.5 else (I(q), I(p))
    d = I(d)
    c = I(rng.choice([k for k in range(2, 16) if k not in (p, q)]))
    top = rng.choice(["A", "C", "D"])          # верхня вершина діагоналі: A1, C1, D1
    P, Q = top + "1", _OPPOSITE[top]           # діагональ P–Q
    Pb = top                                   # P' – проекція P на основу
    face, Qv = rng.choice(_side_faces(top))    # Q' – проекція Q на бічну грань
    fig = _box_fig()
    fig.seg(P, Q, S.ACCENT, 2.4).seg(Q, Pb).seg(P, Qv)
    nums = [1, 2, 3, 4]
    rng.shuffle(nums)
    # (вершина, промінь 1, промінь 2) – правильні: base, side; хибні: base_x, side_x
    angles = {
        "base": (Q, P, Pb), "side": (P, Q, Qv),
        "base_x": (P, Q, Pb), "side_x": (Q, P, Qv),
    }
    radii = {"base": 26, "side_x": 50, "side": 26, "base_x": 50}
    for (kind, (v, r1, r2)), n, col in zip(angles.items(), nums, S.PALETTE):
        fig.angle(v, r1, r2, col, badge=n, radius=radii[kind])
    label = dict(zip(angles, nums))
    pv, qv = P[0] + "_1", Q
    given = (f"На рисунку – прямокутний паралелепіпед $ABCDA_1B_1C_1D_1$, "
             f"$AB = {_t(a)}$ см, $AD = {_t(b)}$ см, $AA_1 = {_t(c)}$ см. {_HINT_PICK}")
    asks = [f"Укажіть номер кута між прямою ${pv}{qv}$ і площиною $ABC$.",
            f"Укажіть номер кута між прямою ${pv}{qv}$ і площиною ${face}$.",
            f"Знайдіть тангенс кута між прямою ${pv}{qv}$ і площиною $ABC$.",
            f"Знайдіть довжину діагоналі ${pv}{qv}$."]
    parts = [
        _part("n_base", "1) номер кута:", I(label["base"])),
        _part("n_side", "2) номер кута:", I(label["side"])),
        _part("tg", "3) тангенс:", c / d),
        _part("len", f"4) ${pv}{qv}$ (см):", SQ(d ** 2 + c ** 2)),
    ]
    params = {"a": a, "b": b, "c": c, "diag": P + Q, "face": face, "labels": label,
              "angles": {k: list(v) for k, v in angles.items()}}
    return _q("box_angles", given, asks, parts, fig.svg(), params)


_PAR60 = [(p, q, h, math.isqrt(p * p + q * q + p * q + h * h))
          for p in range(2, 11) for q in range(p + 1, 12) for h in range(2, 16)
          if _is_sq(p * p + q * q + p * q + h * h)]
_PAR45 = [(m, q, h, math.isqrt(2 * m * m + q * q + 2 * m * q + h * h))
          for m in range(1, 7) for q in range(2, 11) for h in range(2, 16)
          if _is_sq(2 * m * m + q * q + 2 * m * q + h * h)]


@template("box_right")
def _box_right(rng: random.Random) -> Question:
    """Прямий паралелепіпед з основою-паралелограмом чи ромбом (17.13, 17.14)."""
    branch = rng.choice(["par60", "par45", "rhomb"])
    ang = 60 if branch != "par45" else 45
    cx, cy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    fig = S.prism([("A", 0.0, 0.0), ("B", 1.4, 0.0), ("C", 1.4 + 0.9 * cx, 0.9 * cy),
                   ("D", 0.9 * cx, 0.9 * cy)], 1.2)
    name = "прямого паралелепіпеда $ABCDA_1B_1C_1D_1$"
    if branch == "par60":
        p, q, h, D = (I(v) for v in rng.choice(_PAR60))
        d = SQ(p ** 2 + q ** 2 + p * q)
        Sb = 2 * (p + q) * h
        fig.seg("A", "C").seg("A", "C1", S.ACCENT, 2).angle("A", "B", "D", S.INK, radius=16)
        given = (f"Сторони основи {name} дорівнюють $AB = {_t(p)}$ см і $AD = {_t(q)}$ см, "
                 rf"$\angle BAD = 60^{{\circ}}$. Більша діагональ паралелепіпеда дорівнює "
                 f"${_t(D)}$ см.")
        asks = ["Знайдіть більшу діагональ основи $AC$.", "Знайдіть висоту паралелепіпеда.",
                "Знайдіть площу бічної поверхні.", "Знайдіть площу повної поверхні."]
        parts = [
            _part("d", "1) $AC$ (см):", d),
            _part("h", "2) висота (см):", h, _carry(lambda x: SQ(D ** 2 - x ** 2), ("d",)), ("d",)),
            _part("Sb", "3) бічна поверхня (см²):", Sb, _carry(lambda x: 2 * (p + q) * x, ("h",)), ("h",)),
            _part("Sp", "4) повна поверхня (см²):", Sb + p * q * SQ(3),
                  _carry(lambda x: x + p * q * SQ(3), ("Sb",)), ("Sb",)),
        ]
        params = {"branch": branch, "p": p, "q": q, "D": D}
    elif branch == "par45":
        m, q, h, D = (I(v) for v in rng.choice(_PAR45))
        p = m * SQ(2)
        d = SQ(2 * m ** 2 + q ** 2 + 2 * m * q)
        Sb = sp.expand(2 * (p + q) * h)
        fig.seg("A", "C").seg("A", "C1", S.ACCENT, 2).angle("A", "B", "D", S.INK, radius=16)
        given = (f"Сторони основи {name} дорівнюють $AB = {_t(q)}$ см і $AD = {_t(p)}$ см, "
                 rf"$\angle BAD = 45^{{\circ}}$. Більша діагональ паралелепіпеда дорівнює "
                 f"${_t(D)}$ см.")
        asks = ["Знайдіть більшу діагональ основи $AC$.", "Знайдіть висоту паралелепіпеда.",
                "Знайдіть площу бічної поверхні.", "Знайдіть площу повної поверхні."]
        parts = [
            _part("d", "1) $AC$ (см):", d),
            _part("h", "2) висота (см):", h, _carry(lambda x: SQ(D ** 2 - x ** 2), ("d",)), ("d",)),
            _part("Sb", "3) бічна поверхня (см²):", Sb, _carry(lambda x: 2 * (p + q) * x, ("h",)), ("h",)),
            _part("Sp", "4) повна поверхня (см²):", Sb + 2 * m * q,
                  _carry(lambda x: x + 2 * m * q, ("Sb",)), ("Sb",)),
        ]
        params = {"branch": branch, "p": p, "q": q, "D": D}
    else:
        a = I(rng.randint(2, 12))
        fig = S.prism([("A", 0.0, 0.0), ("B", 1.2, 0.0), ("C", 1.2 + 1.2 * cx, 1.2 * cy),
                       ("D", 1.2 * cx, 1.2 * cy)], 1.2)
        fig.seg("B", "D").seg("A", "C").seg("B", "D1", S.ACCENT, 2).angle("A", "B", "D", S.INK, radius=16)
        h = a * SQ(2)
        given = (f"Основа {name} – ромб $ABCD$ зі стороною ${_t(a)}$ см і кутом "
                 rf"$\angle BAD = 60^{{\circ}}$. Менша діагональ паралелепіпеда дорівнює більшій "
                 f"діагоналі його основи.")
        asks = ["Знайдіть меншу діагональ основи $BD$.", "Знайдіть більшу діагональ основи $AC$.",
                "Знайдіть висоту паралелепіпеда.", "Знайдіть площу бічної поверхні."]
        parts = [
            _part("bd", "1) $BD$ (см):", a),
            _part("ac", "2) $AC$ (см):", a * SQ(3)),
            _part("h", "3) висота (см):", h,
                  _carry(lambda x, y: SQ(y ** 2 - x ** 2), ("bd", "ac"),
                         need=(("bd", a), ("ac", a * SQ(3)))), ("bd", "ac")),
            _part("Sb", "4) бічна поверхня (см²):", 4 * a * h, _carry(lambda x: 4 * a * x, ("h",)), ("h",)),
        ]
        params = {"branch": branch, "a": a}
    return _q("box_right", given, asks, parts, fig.svg(), params)


# ==========================================================================
# п.18. Піраміда
# ==========================================================================

def _regular_pyramid(shape: str):
    """Правильна піраміда з центром основи O і серединою переднього ребра AB
    (K – у чотирикутній, M – у трикутній)."""
    if shape == "quad":
        fig = S.pyramid(S.square_base(1.0), ("S", 0.5, 0.5, 1.35))
        o, mid, mname = (0.5, 0.5, 0), (0.5, 0.0, 0), "K"
    else:
        r3 = math.sqrt(3)
        fig = S.pyramid(S.triangle_base(1.2), ("S", 0.6, 0.2 * r3, 1.25))
        o, mid, mname = (0.6, 0.2 * r3, 0), (0.6, 0.0, 0), "M"
    fig.point("O", o, label=(10, 4)).point(mname, mid, label=(4, 17))
    return fig, mname


@template("pyr_elements")
def _pyr_elements(rng: random.Random) -> Question:
    """ІНТЕРАКТИВ. Кути піраміди на рисунку (18.3, 18.4; тест 10): номер
    кута нахилу бічного ребра до основи, лінійного кута двогранного кута при
    ребрі основи і т. ін. П'ять дуг: три правильні відповіді й два типові
    «майже» (плоский кут грані замість кута з площиною; кут між апофемою й
    ребром основи замість лінійного кута)."""
    shape = rng.choice(["quad", "tri", "perp"])
    nums = [1, 2, 3, 4, 5]
    rng.shuffle(nums)
    if shape in ("quad", "tri"):
        fig, mid = _regular_pyramid(shape)
        e = rng.choice(["A", "B"])                 # бічне ребро SE
        other = "B" if e == "A" else "A"
        angles = {
            "edge": ("E", "S", "O"), "dihedral": (mid, "S", "O"), "height": ("S", "E", "O"),
            "face": ("E", "S", other), "apo": (mid, "S", other),
        }
        angles = {k: tuple(e if x == "E" else x for x in v) for k, v in angles.items()}
        fig.seg("S", "O").seg("O", mid).seg("S", mid).seg(e, "O")
        radii = {"edge": 26, "face": 50, "dihedral": 24, "apo": 46, "height": 54}
        base = "чотирикутна піраміда $SABCD$" if shape == "quad" else "трикутна піраміда $SABC$"
        given = (f"На рисунку – правильна {base}; $O$ – центр основи, ${mid}$ – середина "
                 f"ребра $AB$. {_HINT_PICK}")
        asks = [f"Укажіть номер кута між бічним ребром $S{e}$ і площиною основи.",
                "Укажіть номер лінійного кута двогранного кута піраміди при ребрі $AB$.",
                f"Укажіть номер кута між бічним ребром $S{e}$ і висотою піраміди."]
        keys = ("edge", "dihedral", "height")
    else:
        x = rng.choice(["A", "B"])                 # MX перпендикулярне до основи
        xy = S.square_base(1.0)
        pos = {n: (px, py) for n, px, py in xy}
        fig = S.pyramid(xy, ("M", pos[x][0], pos[x][1], 1.35))
        # Ребра основи, що не проходять через X: CD і DA (для B) чи BC і CD (для A).
        if x == "B":
            e1, y1, e2, y2, far = "CD", "C", "AD", "A", "D"
        else:
            e1, y1, e2, y2, far = "CD", "D", "BC", "B", "C"
        fig.point("K", (0.5, 1.0, 0), label=(0, -8))
        fig.seg("M", "K").seg(x, "K").seg(x, far).right(x, "M", "A" if x == "B" else "B")
        angles = {
            "lin1": (y1, "M", x), "edge": (far, "M", x), "lin2": (y2, "M", x),
            "face": (far, "M", y1), "apo": ("K", "M", x),
        }
        radii = {"lin1": 26, "edge": 26, "lin2": 26, "face": 48, "apo": 26}
        given = (f"На рисунку – піраміда $MABCD$, основа якої – квадрат $ABCD$, бічне ребро "
                 f"$M{x}$ перпендикулярне до площини основи, $K$ – середина ребра $CD$. "
                 f"{_HINT_PICK}")
        asks = [f"Укажіть номер лінійного кута двогранного кута піраміди при ребрі ${e1}$.",
                f"Укажіть номер кута між бічним ребром $M{far}$ і площиною основи.",
                f"Укажіть номер лінійного кута двогранного кута піраміди при ребрі ${e2}$."]
        keys = ("lin1", "edge", "lin2")
    for (kind, (v, r1, r2)), n, col in zip(angles.items(), nums, S.PALETTE):
        fig.angle(v, r1, r2, col, badge=n, radius=radii[kind])
    label = dict(zip(angles, nums))
    parts = [_part(f"n{i}", f"{i}) номер кута:", I(label[k])) for i, k in enumerate(keys, 1)]
    params = {"figure": shape, "labels": label, "asked": list(keys),
              "angles": {k: list(v) for k, v in angles.items()}}
    if shape == "perp":
        params["foot"] = x
    return _q("pyr_elements", given, asks, parts, fig.svg(), params, hint="")


def _pyr_quad_fig():
    fig, _ = _regular_pyramid("quad")
    fig.seg("S", "O").seg("O", "K").seg("S", "K", S.ACCENT, 2).seg("A", "C").seg("B", "D")
    return fig


@template("pyr_quad")
def _pyr_quad(rng: random.Random) -> Question:
    """Правильна чотирикутна піраміда по кроках (18.6, 18.7, 18.12; тест 11, 16)."""
    branch = rng.choice(["ah", "edges", "hd", "bphi"])
    fig = _pyr_quad_fig()
    name = "правильної чотирикутної піраміди $SABCD$"
    pre = "$O$ – центр основи, $K$ – середина ребра $AB$."
    if branch in ("ah", "hd"):
        x, h, d = rng.choice([t for t in _TRI if t[2] <= 30] + [(t[1], t[0], t[2]) for t in _TRI if t[2] <= 30])
        x, h, d = I(x), I(h), I(d)
        a = 2 * x
        Sb = 2 * a * d
        edge = SQ(d ** 2 + x ** 2)
        if branch == "ah":
            given = f"Сторона основи {name} дорівнює ${_t(a)}$ см, а висота – ${_t(h)}$ см; {pre}"
            asks = ["Знайдіть апофему $SK$.", "Знайдіть бічне ребро $SA$.",
                    "Знайдіть площу бічної поверхні.", "Знайдіть площу повної поверхні."]
            parts = [
                _part("d", "1) $SK$ (см):", d),
                _part("e", "2) $SA$ (см):", edge, _carry(lambda v: SQ(v ** 2 + x ** 2), ("d",)), ("d",)),
                _part("Sb", "3) бічна поверхня (см²):", Sb, _carry(lambda v: 2 * a * v, ("d",)), ("d",)),
                _part("Sp", "4) повна поверхня (см²):", Sb + a ** 2,
                      _carry(lambda v: v + a ** 2, ("Sb",)), ("Sb",)),
            ]
            params = {"branch": branch, "a": a, "h": h}
        else:
            given = f"Висота {name} дорівнює ${_t(h)}$ см, а апофема $SK$ – ${_t(d)}$ см; {pre}"
            asks = ["Знайдіть сторону основи.", "Знайдіть бічне ребро $SA$.",
                    "Знайдіть площу бічної поверхні.", "Знайдіть площу повної поверхні."]
            parts = [
                _part("a", "1) сторона основи (см):", a),
                _part("e", "2) $SA$ (см):", edge, _carry(lambda v: SQ(d ** 2 + v ** 2 / 4), ("a",)), ("a",)),
                _part("Sb", "3) бічна поверхня (см²):", Sb, _carry(lambda v: 2 * v * d, ("a",)), ("a",)),
                _part("Sp", "4) повна поверхня (см²):", Sb + a ** 2,
                      _carry(lambda s, v: s + v ** 2, ("Sb", "a"), need=(("Sb", Sb), ("a", a))),
                      ("Sb", "a")),
            ]
            params = {"branch": branch, "h": h, "d": d}
    elif branch == "edges":
        a = I(rng.randint(2, 12))
        d, h = a * SQ(3) / 2, a * SQ(2) / 2
        Sb = SQ(3) * a ** 2
        given = f"Кожне ребро {name} дорівнює ${_t(a)}$ см; {pre}"
        asks = ["Знайдіть апофему $SK$.", "Знайдіть висоту $SO$.",
                "Знайдіть площу бічної поверхні.", "Знайдіть площу повної поверхні."]
        parts = [
            _part("d", "1) $SK$ (см):", d),
            _part("h", "2) $SO$ (см):", h, _carry(lambda v: SQ(v ** 2 - a ** 2 / 4), ("d",)), ("d",)),
            _part("Sb", "3) бічна поверхня (см²):", Sb, _carry(lambda v: 2 * a * v, ("d",)), ("d",)),
            _part("Sp", "4) повна поверхня (см²):", Sb + a ** 2,
                  _carry(lambda v: v + a ** 2, ("Sb",)), ("Sb",)),
        ]
        params = {"branch": branch, "a": a}
    else:
        phi = rng.choice([30, 45, 60])
        sin, cos, _tg = _TRIG[phi]
        b = I(rng.choice([4, 6, 8, 10, 12, 14, 16]))
        h, oa = b * sin, b * cos
        a = sp.simplify(oa * SQ(2))
        d = sp.simplify(SQ(b ** 2 - a ** 2 / 4))
        fig.seg("O", "A").angle("A", "S", "O", S.ACCENT, radius=22)
        given = (f"Бічне ребро {name} дорівнює ${_t(b)}$ см і утворює з площиною основи кут "
                 f"${_deg(phi)}$; {pre}")
        asks = ["Знайдіть висоту $SO$.", "Знайдіть сторону основи.",
                "Знайдіть апофему $SK$.", "Знайдіть площу бічної поверхні."]
        parts = [
            _part("h", "1) $SO$ (см):", h),
            _part("a", "2) сторона основи (см):", a),
            _part("d", "3) $SK$ (см):", d, _carry(lambda v: SQ(b ** 2 - v ** 2 / 4), ("a",)), ("a",)),
            _part("Sb", "4) бічна поверхня (см²):", sp.simplify(2 * a * d),
                  _carry(lambda u, v: 2 * u * v, ("a", "d"), need=(("a", a), ("d", d))), ("a", "d")),
        ]
        params = {"branch": branch, "b": b, "phi": phi}
    return _q("pyr_quad", given, asks, parts, fig.svg(), params)


def _pyr_tri_fig():
    fig, _ = _regular_pyramid("tri")
    fig.seg("S", "O").seg("C", "M").seg("S", "M", S.ACCENT, 2)
    return fig


@template("pyr_tri")
def _pyr_tri(rng: random.Random) -> Question:
    """Правильна трикутна піраміда по кроках (18.5, 18.8, 18.13, 18.19, 18.22;
    тест 12, 15). O – центр основи, M – середина AB: OM – радіус вписаного
    кола, OA – описаного."""
    branch = rng.choice(["aphi", "ad", "ephi", "tetra"])
    fig = _pyr_tri_fig()
    name = "правильної трикутної піраміди $SABC$"
    pre = "$O$ – центр основи, $M$ – середина ребра $AB$."
    if branch in ("aphi", "ad"):
        k = rng.randint(1, 5)
        a = I(6 * k)
        r = a * SQ(3) / 6
        phi = rng.choice([30, 45, 60])
        sin, cos, tg = _TRIG[phi]
        h, d = sp.simplify(r * tg), sp.simplify(r / cos)
        Sb = sp.simplify(3 * a * d / 2)
        if branch == "aphi":
            fig.angle("M", "S", "O", S.ACCENT, radius=22)
            given = (f"Сторона основи {name} дорівнює ${_t(a)}$ см, а двогранний кут піраміди "
                     f"при ребрі основи – ${_deg(phi)}$; {pre}")
            asks = ["Знайдіть радіус $OM$ кола, вписаного в основу.", "Знайдіть висоту $SO$.",
                    "Знайдіть апофему $SM$.", "Знайдіть площу бічної поверхні."]
            parts = [
                _part("r", "1) $OM$ (см):", r),
                _part("h", "2) $SO$ (см):", h, _carry(lambda v: v * tg, ("r",)), ("r",)),
                _part("d", "3) $SM$ (см):", d, _carry(lambda v: v / cos, ("r",)), ("r",)),
                _part("Sb", "4) бічна поверхня (см²):", Sb, _carry(lambda v: 3 * a * v / 2, ("d",)), ("d",)),
            ]
            params = {"branch": branch, "a": a, "phi": phi}
            hint = _HINT
        else:
            given = (f"Апофема $SM$ {name} дорівнює ${_t(d)}$ см, а сторона основи – "
                     f"${_t(a)}$ см; {pre}")
            asks = ["Знайдіть радіус $OM$ кола, вписаного в основу.", "Знайдіть висоту $SO$.",
                    "Знайдіть двогранний кут піраміди при ребрі основи.",
                    "Знайдіть площу бічної поверхні."]
            parts = [
                _part("r", "1) $OM$ (см):", r),
                _part("h", "2) $SO$ (см):", h, _carry(lambda v: SQ(d ** 2 - v ** 2), ("r",)), ("r",)),
                _part("phi", "3) кут (градуси):", I(phi)),
                _part("Sb", "4) бічна поверхня (см²):", Sb),
            ]
            params = {"branch": branch, "a": a, "d": d}
            hint = _HINT + "\n" + _HINT_DEG
        return _q("pyr_tri", given, asks, parts, fig.svg(), params, hint=hint)
    if branch == "ephi":
        k = rng.randint(1, 6)
        a = I(3 * k)
        big_r = a * SQ(3) / 3
        phi = rng.choice([30, 45, 60])
        sin, cos, tg = _TRIG[phi]
        h, e = sp.simplify(big_r * tg), sp.simplify(big_r / cos)
        d = sp.simplify(SQ(h ** 2 + big_r ** 2 / 4))
        fig.seg("O", "A").angle("A", "S", "O", S.ACCENT, radius=22)
        given = (f"Сторона основи {name} дорівнює ${_t(a)}$ см, а бічне ребро утворює з "
                 f"площиною основи кут ${_deg(phi)}$; {pre}")
        asks = ["Знайдіть радіус $OA$ кола, описаного навколо основи.", "Знайдіть висоту $SO$.",
                "Знайдіть бічне ребро $SA$.", "Знайдіть апофему $SM$."]
        parts = [
            _part("R", "1) $OA$ (см):", big_r),
            _part("h", "2) $SO$ (см):", h, _carry(lambda v: v * tg, ("R",)), ("R",)),
            _part("e", "3) $SA$ (см):", e, _carry(lambda v: v / cos, ("R",)), ("R",)),
            _part("d", "4) $SM$ (см):", d,
                  _carry(lambda u, v: SQ(u ** 2 + v ** 2 / 4), ("h", "R"),
                         need=(("h", h), ("R", big_r))), ("h", "R")),
        ]
        params = {"branch": branch, "a": a, "phi": phi}
        return _q("pyr_tri", given, asks, parts, fig.svg(), params)
    a = I(rng.randint(2, 12))
    d, r = a * SQ(3) / 2, a * SQ(3) / 6
    h = a * SQ(6) / 3
    given = f"Кожне ребро {name} дорівнює ${_t(a)}$ см (правильний тетраедр); {pre}"
    asks = ["Знайдіть апофему $SM$.", "Знайдіть радіус $OM$ кола, вписаного в основу.",
            "Знайдіть висоту $SO$.", "Знайдіть площу повної поверхні."]
    parts = [
        _part("d", "1) $SM$ (см):", d),
        _part("r", "2) $OM$ (см):", r),
        _part("h", "3) $SO$ (см):", h,
              _carry(lambda u, v: SQ(u ** 2 - v ** 2), ("d", "r"), need=(("d", d), ("r", r))), ("d", "r")),
        _part("Sp", "4) повна поверхня (см²):", SQ(3) * a ** 2,
              _carry(lambda u: 2 * a * u, ("d",)), ("d",)),
    ]
    params = {"branch": branch, "a": a}
    return _q("pyr_tri", given, asks, parts, fig.svg(), params)


@template("pyr_equal_edges")
def _pyr_equal_edges(rng: random.Random) -> Question:
    """Бічні ребра рівні (або рівно нахилені) -> основа висоти – центр
    описаного кола (18.25, 18.26, рис. 18.6)."""
    if rng.random() < 0.5:
        combos = [(p, q, c, h, math.isqrt(c * c // 4 + h * h)) for p, q, c in _TRI
                  if c % 2 == 0 and c <= 30 for h in range(2, 25) if _is_sq(c * c // 4 + h * h)]
        p, q, c, h, e = (I(v) for v in rng.choice(combos))
        if rng.random() < 0.5:
            p, q = q, p
        t = math.radians(75)                 # C спереду: прямий кут на півколі над AB
        cxy = (0.75 + 0.75 * math.cos(t), 1.0 - 0.75 * math.sin(t))
        fig = S.pyramid([("A", 0.0, 1.0), ("C", cxy[0], cxy[1]), ("B", 1.5, 1.0)],
                        ("S", 0.75, 1.0, 1.3))
        fig.point("O", (0.75, 1.0, 0), label=(4, -6)).seg("S", "O").seg("O", "C")
        fig.right("C", "A", "B")
        given = (f"Основою піраміди $SABC$ є прямокутний трикутник $ABC$ "
                 rf"($\angle C = 90^{{\circ}}$) з катетами $AC = {_t(p)}$ см і $BC = {_t(q)}$ см. "
                 f"Бічні ребра піраміди рівні, а її висота $SO$ дорівнює ${_t(h)}$ см.")
        asks = ["Знайдіть гіпотенузу $AB$.",
                "Знайдіть відстань від основи висоти $O$ до вершин основи (радіус описаного кола).",
                "Знайдіть бічне ребро піраміди.",
                "Знайдіть площу грані $SAB$."]
        parts = [
            _part("c", "1) $AB$ (см):", c),
            _part("R", "2) радіус (см):", c / 2, _carry(lambda v: v / 2, ("c",)), ("c",)),
            _part("e", "3) бічне ребро (см):", e, _carry(lambda v: SQ(v ** 2 + h ** 2), ("R",)), ("R",)),
            _part("Sf", "4) площа грані $SAB$ (см²):", c * h / 2,
                  _carry(lambda v: v * h / 2, ("c",)), ("c",)),
        ]
        params = {"branch": "tri", "p": p, "q": q, "h": h}
    else:
        p, q, dg = rng.choice([t for t in _TRI if t[2] <= 30])
        p, q, dg = I(p), I(q), I(dg)
        phi = rng.choice([30, 45, 60])
        sin, cos, tg = _TRIG[phi]
        big_r = dg / 2
        h, e = sp.simplify(big_r * tg), sp.simplify(big_r / cos)
        fig = S.pyramid(S.rect_base(1.5, 1.0), ("S", 0.75, 0.5, 1.3))
        fig.point("O", (0.75, 0.5, 0), label=(10, 6)).seg("S", "O").seg("A", "C").seg("B", "D")
        fig.angle("A", "S", "O", S.ACCENT, radius=22)
        given = (f"Основою піраміди $SABCD$ є прямокутник $ABCD$ зі сторонами ${_t(p)}$ см і "
                 f"${_t(q)}$ см, а кожне бічне ребро утворює з площиною основи кут ${_deg(phi)}$.")
        asks = ["Знайдіть діагональ основи.",
                "Знайдіть відстань від основи висоти до вершин основи (радіус описаного кола).",
                "Знайдіть висоту піраміди.", "Знайдіть бічне ребро піраміди."]
        parts = [
            _part("dg", "1) діагональ (см):", dg),
            _part("R", "2) радіус (см):", big_r, _carry(lambda v: v / 2, ("dg",)), ("dg",)),
            _part("h", "3) висота (см):", h, _carry(lambda v: v * tg, ("R",)), ("R",)),
            _part("e", "4) бічне ребро (см):", e, _carry(lambda v: v / cos, ("R",)), ("R",)),
        ]
        params = {"branch": "rect", "p": p, "q": q, "phi": phi}
    return _q("pyr_equal_edges", given, asks, parts, fig.svg(), params)


@template("pyr_equal_dihedral")
def _pyr_equal_dihedral(rng: random.Random) -> Question:
    """Двогранні кути при ребрах основи рівні -> основа висоти – центр
    вписаного кола, S_б = S_осн / cos φ (18.27–18.29; тест 17)."""
    phi = rng.choice([30, 45, 60])
    sin, cos, tg = _TRIG[phi]
    branch = rng.choice(["tri", "rhomb", "trap"])
    if branch == "tri":
        p, q, c = (I(v) for v in rng.choice([t for t in _TRI if t[2] <= 30]))
        So, r = p * q / 2, (p + q - c) / 2
        t = 2 * math.pi / 3
        pa, pb = (0.0, 0.0), (1.5, 0.0)
        pc = (0.75 + 0.75 * math.cos(t), 0.75 * math.sin(t))
        la, lb, lc = math.dist(pb, pc), math.dist(pa, pc), math.dist(pa, pb)
        o = ((la * pa[0] + lb * pb[0] + lc * pc[0]) / (la + lb + lc),
             (la * pa[1] + lb * pb[1] + lc * pc[1]) / (la + lb + lc))
        fig = S.pyramid([("A", *pa), ("B", *pb), ("C", *pc)], ("S", o[0], o[1], 1.3))
        fig.right("C", "A", "B")
        base = (f"прямокутний трикутник з катетами ${_t(p)}$ см і ${_t(q)}$ см")
        params = {"branch": branch, "p": p, "q": q, "phi": phi}
    elif branch == "rhomb":
        a = I(rng.choice([4, 6, 8, 10, 12]))
        alpha = rng.choice([30, 60])
        sa = _TRIG[alpha][0]
        So, r = a ** 2 * sa, a * sa / 2
        # На рисунку кут ширший за справжній: при 30° ромб у проекції сплющується.
        ca, sn = math.cos(math.radians(65)), math.sin(math.radians(65))
        o = (0.65 + 0.65 * ca, 0.65 * sn)
        fig = S.pyramid([("A", 0.0, 0.0), ("B", 1.3, 0.0), ("C", 1.3 + 1.3 * ca, 1.3 * sn),
                         ("D", 1.3 * ca, 1.3 * sn)], ("S", o[0], o[1], 1.3))
        base = f"ромб зі стороною ${_t(a)}$ см і кутом ${_deg(alpha)}$"
        params = {"branch": branch, "a": a, "alpha": alpha, "phi": phi}
    else:
        b1, b2 = rng.choice([(1, 9), (2, 8), (4, 9), (3, 12), (4, 16), (2, 18), (8, 18),
                             (9, 16), (6, 24), (3, 27), (1, 25), (5, 20)])
        b1, b2 = I(b1), I(b2)
        ht = SQ(b1 * b2)
        So, r = (b1 + b2) / 2 * ht, ht / 2
        o = (0.9, 0.42)
        fig = S.pyramid([("A", 0.0, 0.0), ("D", 1.8, 0.0), ("C", 1.3, 0.85), ("B", 0.5, 0.85)],
                        ("S", o[0], o[1], 1.3))
        base = f"рівнобічна трапеція з основами ${_t(b1)}$ см і ${_t(b2)}$ см"
        params = {"branch": branch, "b1": b1, "b2": b2, "phi": phi}
    h, Sb = sp.simplify(r * tg), sp.simplify(So / cos)
    # Основа висоти O – центр вписаного кола; OF – радіус до переднього ребра,
    # кут SFO – лінійний кут двогранного кута при цьому ребрі.
    fig.point("O", (o[0], o[1], 0), label=(10, 4)).point("F", (o[0], 0.0, 0), label=(0, 16))
    fig.seg("S", "O").seg("O", "F").seg("S", "F").right("F", "O", "A")
    fig.angle("F", "S", "O", S.ACCENT, radius=20)
    given = (f"Основою піраміди є {base}, а всі двогранні кути піраміди при ребрах основи "
             f"дорівнюють ${_deg(phi)}$.")
    if branch == "trap":
        given += " (У таку трапецію можна вписати коло.)"
    asks = ["Знайдіть площу основи.",
            "Знайдіть радіус кола, вписаного в основу (основа висоти – його центр).",
            "Знайдіть висоту піраміди.", "Знайдіть площу бічної поверхні піраміди."]
    parts = [
        _part("So", "1) площа основи (см²):", So),
        _part("r", "2) радіус (см):", r),
        _part("h", "3) висота (см):", h, _carry(lambda v: v * tg, ("r",)), ("r",)),
        _part("Sb", "4) бічна поверхня (см²):", Sb, _carry(lambda v: v / cos, ("So",)), ("So",)),
    ]
    return _q("pyr_equal_dihedral", given, asks, parts, fig.svg(), params)


@template("pyr_perp")
def _pyr_perp(rng: random.Random) -> Question:
    """Дві бічні грані перпендикулярні до основи: їхнє спільне ребро – висота
    (18.30, 18.31). За теоремою про три перпендикуляри дві інші грані –
    прямокутні трикутники."""
    if rng.random() < 0.5:
        a, h, l_ = rng.choice([t for t in _TRI if t[2] <= 30] + [(t[1], t[0], t[2]) for t in _TRI if t[2] <= 30])
        a, h, l_ = I(a), I(h), I(l_)
        fig = S.pyramid(S.square_base(1.0), ("M", 1.0, 0.0, 1.35))
        fig.right("B", "A", "M").right("A", "M", "D")
        s1, s2 = a * h / 2, a * l_ / 2
        given = (f"Основою піраміди $MABCD$ є квадрат $ABCD$ зі стороною ${_t(a)}$ см. Грані "
                 f"$MAB$ і $MBC$ перпендикулярні до площини основи, висота піраміди $MB$ "
                 f"дорівнює ${_t(h)}$ см.")
        asks = ["Знайдіть площу грані $MAB$.", "Знайдіть ребро $MA$.",
                "Знайдіть площу грані $MAD$.", "Знайдіть площу повної поверхні піраміди."]
        parts = [
            _part("s1", "1) площа $MAB$ (см²):", s1),
            _part("ma", "2) $MA$ (см):", l_),
            _part("s2", "3) площа $MAD$ (см²):", s2, _carry(lambda v: a * v / 2, ("ma",)), ("ma",)),
            _part("Sp", "4) повна поверхня (см²):", 2 * s1 + 2 * s2 + a ** 2,
                  _carry(lambda u, v: 2 * u + 2 * v + a ** 2, ("s1", "s2"),
                         need=(("s1", s1), ("s2", s2))), ("s1", "s2")),
        ]
        params = {"branch": "square", "a": a, "h": h}
    else:
        phi = rng.choice([30, 45, 60])
        sin, cos, tg = _TRIG[phi]
        a = I(rng.choice([2, 3, 4, 6]))
        b = I(rng.choice([k for k in (5, 8, 9, 10, 12) if k > a]))
        h = sp.simplify(a * tg)
        ma = sp.simplify(a / cos)
        mc = sp.simplify(SQ(b ** 2 + h ** 2))
        Sb = sp.simplify(a * h / 2 + b * h / 2 + b * ma / 2 + a * mc / 2)
        fig = S.pyramid(S.rect_base(1.0, 1.4), ("M", 1.0, 0.0, 1.25))
        fig.angle("A", "M", "B", S.ACCENT, radius=20)
        given = (f"Основою піраміди $MABCD$ є прямокутник $ABCD$, $AB = {_t(a)}$ см, "
                 f"$BC = {_t(b)}$ см. Грані $MAB$ і $MBC$ перпендикулярні до площини основи, "
                 f"а грань $MAD$ утворює з площиною основи кут ${_deg(phi)}$.")
        asks = ["Знайдіть висоту піраміди $MB$.", "Знайдіть $MA$.", "Знайдіть $MC$.",
                "Знайдіть площу бічної поверхні піраміди."]
        parts = [
            _part("h", "1) $MB$ (см):", h),
            _part("ma", "2) $MA$ (см):", ma),
            _part("mc", "3) $MC$ (см):", mc, _carry(lambda v: SQ(b ** 2 + v ** 2), ("h",)), ("h",)),
            _part("Sb", "4) бічна поверхня (см²):", Sb,
                  _carry(lambda u, v, w: a * u / 2 + b * u / 2 + b * v / 2 + a * w / 2,
                         ("h", "ma", "mc"), need=(("h", h), ("ma", ma))), ("h", "ma", "mc")),
        ]
        params = {"branch": "rect", "a": a, "b": b, "phi": phi}
    return _q("pyr_perp", given, asks, parts, fig.svg(), params)


_HEX_AD = [(k, h, math.isqrt(3 * k * k + h * h))
           for k in range(1, 9) for h in range(1, 31) if _is_sq(3 * k * k + h * h)]


@template("pyr_hex")
def _pyr_hex(rng: random.Random) -> Question:
    """Правильна шестикутна піраміда (18.16; тест 9)."""
    fig = S.pyramid(S.regular_base(6, 0.75), ("S", 0.75, 0.75, 1.35))
    fig.point("O", (0.75, 0.75, 0), label=(10, 4))
    for n, off in (("F", (-12, 6)), ("A", (-6, 16))):
        fig.label_at[n] = off
    name = "правильної шестикутної піраміди $SABCDEF$"
    if rng.random() < 0.5:
        k, h, d = rng.choice(_HEX_AD)
        a, h, d = I(2 * k), I(h), I(d)
        r = a * SQ(3) / 2
        Sb = 3 * a * d
        So = 3 * SQ(3) * a ** 2 / 2
        fig.point("K", (0.75, 0.75 - 0.75 * math.sqrt(3) / 2, 0), label=(2, 16))
        fig.seg("S", "O").seg("O", "K").seg("S", "K", S.ACCENT, 2)
        given = (f"Сторона основи {name} дорівнює ${_t(a)}$ см, а апофема $SK$ – ${_t(d)}$ см; "
                 f"$O$ – центр основи, $K$ – середина ребра $AB$.")
        asks = ["Знайдіть площу бічної поверхні.",
                "Знайдіть відстань $OK$ від центру основи до її сторони.",
                "Знайдіть висоту піраміди $SO$.", "Знайдіть площу повної поверхні."]
        parts = [
            _part("Sb", "1) бічна поверхня (см²):", Sb),
            _part("r", "2) $OK$ (см):", r),
            _part("h", "3) $SO$ (см):", h, _carry(lambda v: SQ(d ** 2 - v ** 2), ("r",)), ("r",)),
            _part("Sp", "4) повна поверхня (см²):", Sb + So, _carry(lambda v: v + So, ("Sb",)), ("Sb",)),
        ]
        params = {"branch": "ad", "a": a, "d": d}
    else:
        phi = rng.choice([30, 45, 60])
        sin, cos, _tg = _TRIG[phi]
        b = I(rng.choice([4, 6, 8, 10, 12, 14, 16]))
        h, a = b * sin, b * cos
        sd = sp.simplify(a * h)
        d = sp.simplify(SQ(h ** 2 + 3 * a ** 2 / 4))
        fig.seg("S", "O").seg("A", "D").fill(["A", "D", "S"]).angle("A", "S", "O", S.ACCENT, radius=22)
        given = (f"Бічне ребро {name} дорівнює ${_t(b)}$ см і утворює з площиною основи кут "
                 f"${_deg(phi)}$; $O$ – центр основи.")
        asks = ["Знайдіть висоту $SO$.", "Знайдіть сторону основи.",
                "Знайдіть площу діагонального перерізу $SAD$ (через більшу діагональ основи).",
                "Знайдіть апофему піраміди."]
        parts = [
            _part("h", "1) $SO$ (см):", h),
            _part("a", "2) сторона основи (см):", a),
            _part("sd", "3) площа перерізу (см²):", sd,
                  _carry(lambda u, v: u * v, ("h", "a"), need=(("h", h), ("a", a))), ("h", "a")),
            _part("d", "4) апофема (см):", d,
                  _carry(lambda u, v: SQ(u ** 2 + 3 * v ** 2 / 4), ("h", "a"),
                         need=(("h", h), ("a", a))), ("h", "a")),
        ]
        params = {"branch": "bphi", "b": b, "phi": phi}
    return _q("pyr_hex", given, asks, parts, fig.svg(), params)
