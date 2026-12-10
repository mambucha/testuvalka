"""Призма (§4 п.16 «Математики 11» Мерзляка, 2019) – задачі для тематичного
оцінювання prism_thematic, яких немає в polyhedra.py.

Тест prism_thematic складено лише з п.16: п'ять шаблонів призми з
polyhedra.py (правильні чотири-, три- й шестикутна, пряма з неправильною
основою, переріз під кутом) і сім нових звідси – за вправами, яких там не
було:
  * prism_inclined     – похила призма (16.12): висота, бічне ребро, грань;
  * prism_diag_section – діагональні перерізи (означення п.16; 16.28);
  * prism_reverse      – обернені задачі: з площ – розміри (16.9, 16.20, 16.22);
  * prism_triangle     – пряма призма з трикутником в основі: кут 120° і
                         перерізи через бічне ребро чи катет (тест 3; 16.23,
                         16.24, 16.26);
  * prism_rhombus      – ромб в основі (16.17, 16.18, 16.27);
  * prism_angles       – ІНТЕРАКТИВ: кути правильної чотирикутної призми
                         (кут діагоналі з основою, лінійний кут перерізу);
  * prism_tri_angles   – ІНТЕРАКТИВ: двогранні кути правильної трикутної
                         призми (16.5, 16.25).

Принципи ті самі, що в polyhedra.py: одне тіло на питання, поля – кроки
розв'язання, числа «спершу відповідь», перенесення помилки з запобіжниками
(_carry), 8 хвилин норми на задачу.
"""

from __future__ import annotations

import math
import random

import sympy as sp

from app.bank import solid3d as S
from app.bank.polyhedra import (I, SQ, _HINT_PICK, _LEGS, _TRI, _TRIG, _carry, _deg,
                                _is_sq, _part, _q, _t)
from engine import Question, template

_R3 = math.sqrt(3)


# ==========================================================================
# Похила призма (16.12)
# ==========================================================================

@template("prism_inclined")
def _prism_inclined(rng: random.Random) -> Question:
    """Похила призма, вершина A1 якої проектується в центр O основи (16.12).

    Кроки: висота A1O = AO·tg φ, бічне ребро AA1 = AO / cos φ, висота грані
    A1K (K – середина AB; A1A = A1B, тож A1K ⊥ AB), площа грані AB·A1K."""
    branch = rng.choice(["quad", "tri"])
    if branch == "quad":
        a = I(rng.randint(2, 14))
        phi = rng.choice([30, 60])         # при 45° бічне ребро = a: число з умови
        ao, ok = a * SQ(2) / 2, a / 2
        fig = S.prism(S.square_base(1.0), 1.25, shift=(0.5, 0.5))
        fig.point("O", (0.5, 0.5, 0), label=(4, 17)).point("K", (0.5, 0, 0), label=(0, 17))
        fig.seg("A", "C")
        given = (f"Основою похилої призми $ABCDA_1B_1C_1D_1$ є квадрат $ABCD$ зі стороною "
                 f"${_t(a)}$ см. Вершина $A_1$ проектується в точку $O$ перетину діагоналей "
                 f"основи, а бічне ребро $AA_1$ утворює з площиною основи кут ${_deg(phi)}$; "
                 f"$K$ – середина ребра $AB$.")
    else:
        a = I(rng.choice([3, 4, 6, 8, 9, 12, 15, 18]))
        phi = rng.choice([30, 45])         # при 60° висота = a: число з умови
        ao, ok = a * SQ(3) / 3, a * SQ(3) / 6
        fig = S.prism(S.triangle_base(1.2), 1.25, shift=(0.6, 0.2 * _R3))
        fig.point("O", (0.6, 0.2 * _R3, 0), label=(6, 16)).point("K", (0.6, 0, 0), label=(0, 17))
        given = (f"Основою похилої призми $ABCA_1B_1C_1$ є правильний трикутник $ABC$ зі "
                 f"стороною ${_t(a)}$ см. Вершина $A_1$ проектується в центр $O$ трикутника "
                 f"$ABC$, а бічне ребро $AA_1$ утворює з площиною основи кут ${_deg(phi)}$; "
                 f"$K$ – середина ребра $AB$.")
    sin, cos, tg = _TRIG[phi]
    h = sp.simplify(ao * tg)
    l = sp.simplify(ao / cos)
    ak = sp.simplify(SQ(h ** 2 + ok ** 2))
    area = sp.simplify(a * ak)
    fig.seg("A", "O").seg("O", "K").seg("A1", "O", S.ACCENT, 2).seg("A1", "K", S.ACCENT, 2)
    fig.angle("A", "A1", "O", S.ACCENT, radius=22).right("O", "A1", "K").right("K", "A1", "B")
    asks = ["Знайдіть висоту призми $A_1O$.", "Знайдіть бічне ребро $AA_1$.",
            "Знайдіть $A_1K$ – висоту грані $AA_1B_1B$, проведену до ребра $AB$.",
            "Знайдіть площу грані $AA_1B_1B$."]
    parts = [
        _part("h", "1) $A_1O$ (см):", h),
        _part("l", "2) $AA_1$ (см):", l, _carry(lambda x: x / sin, ("h",)), ("h",)),
        _part("ak", "3) $A_1K$ (см):", ak, _carry(lambda x: SQ(x ** 2 + ok ** 2), ("h",)), ("h",)),
        _part("S", "4) площа грані (см²):", area, _carry(lambda x: a * x, ("ak",)), ("ak",)),
    ]
    params = {"branch": branch, "a": a, "phi": phi}
    return _q("prism_inclined", given, asks, parts, fig.svg(), params)


# ==========================================================================
# Діагональні перерізи
# ==========================================================================

# Ромб: менша діагональ BD – поперек, більша AC – у глибину (A спереду):
# так переріз через BD і C1 видно розгорнутим, а не тонкою смужкою.
_RHOMB_XY = [("A", 0.6, 0.0), ("B", 1.4, 1.0), ("C", 0.6, 2.0), ("D", -0.2, 1.0)]
_HEX_LABELS = (("F", (-12, 6)), ("F1", (-12, 2)), ("A", (-6, 16)), ("A1", (-4, 15)))


def _hex_fig():
    fig = S.prism(S.regular_base(6, 0.75), 1.3)
    for n, off in _HEX_LABELS:
        fig.label_at[n] = off
    return fig


@template("prism_diag_section")
def _prism_diag_section(rng: random.Random) -> Question:
    """Діагональні перерізи прямої призми: ромб (дві площі перерізів),
    правильна шестикутна (більший і менший перерізи), правильна
    чотирикутна."""
    branch = rng.choice(["rhombus", "hex", "quad"])
    if branch == "rhombus":
        p, q, c = rng.choice([t for t in _TRI if t[1] <= 15])
        h = I(rng.choice([k for k in range(2, 16) if k != c]))
        ac, bd, c = I(2 * q), I(2 * p), I(c)
        S1, S2 = ac * h, bd * h
        fig = S.prism(_RHOMB_XY, 1.3)
        fig.fill(["A", "C", "C1", "A1"]).fill(["B", "D", "D1", "B1"], "#ffe1c4")
        fig.seg("A", "C").seg("A1", "C1").seg("B", "D").seg("B1", "D1")
        given = (f"Основою прямої призми $ABCDA_1B_1C_1D_1$ є ромб $ABCD$, бічне ребро призми "
                 f"дорівнює ${_t(h)}$ см. Площі діагональних перерізів $AA_1C_1C$ і $BB_1D_1D$ "
                 f"дорівнюють ${_t(S1)}$ см² і ${_t(S2)}$ см².")
        asks = ["Знайдіть діагональ основи $AC$.", "Знайдіть діагональ основи $BD$.",
                "Знайдіть сторону ромба.", "Знайдіть площу бічної поверхні призми."]
        parts = [
            _part("ac", "1) $AC$ (см):", ac),
            _part("bd", "2) $BD$ (см):", bd),
            _part("s", "3) сторона ромба (см):", c,
                  _carry(lambda x, y: SQ(x ** 2 + y ** 2) / 2, ("ac", "bd"),
                         need=(("ac", ac), ("bd", bd))), ("ac", "bd")),
            _part("Sb", "4) бічна поверхня (см²):", 4 * c * h,
                  _carry(lambda x: 4 * x * h, ("s",)), ("s",)),
        ]
        params = {"branch": branch, "h": h, "S1": S1, "S2": S2}
    elif branch == "hex":
        a = I(rng.randint(2, 10))
        h = I(rng.choice([k for k in range(2, 16) if k != a]))
        Sd = 2 * a * h
        fig = _hex_fig()
        fig.fill(["A", "D", "D1", "A1"]).seg("A", "D").seg("A1", "D1").seg("A", "C").seg("A1", "C1")
        given = (f"Сторона основи правильної шестикутної призми $ABCDEFA_1B_1C_1D_1E_1F_1$ "
                 f"дорівнює ${_t(a)}$ см, а площа її більшого діагонального перерізу "
                 f"$AA_1D_1D$ – ${_t(Sd)}$ см².")
        asks = ["Знайдіть більшу діагональ основи $AD$.", "Знайдіть висоту призми.",
                "Знайдіть площу меншого діагонального перерізу $AA_1C_1C$.",
                "Знайдіть площу бічної поверхні призми."]
        parts = [
            _part("ad", "1) $AD$ (см):", 2 * a),
            _part("h", "2) висота (см):", h, _carry(lambda x: Sd / x, ("ad",)), ("ad",)),
            _part("Sc", "3) площа $AA_1C_1C$ (см²):", a * SQ(3) * h,
                  _carry(lambda x: a * SQ(3) * x, ("h",)), ("h",)),
            _part("Sb", "4) бічна поверхня (см²):", 6 * a * h,
                  _carry(lambda x: 6 * a * x, ("h",)), ("h",)),
        ]
        params = {"branch": branch, "a": a, "Sd": Sd}
    else:
        d = I(rng.randint(2, 16))
        h = I(rng.choice([k for k in range(2, 16) if k != d]))
        Sd = d * h
        a = d * SQ(2) / 2
        Sb = sp.simplify(4 * a * h)
        fig = S.prism(S.square_base(1.0), 1.5)
        fig.fill(["B", "D", "D1", "B1"]).seg("B", "D").seg("B1", "D1")
        given = (f"Площа діагонального перерізу $BB_1D_1D$ правильної чотирикутної призми "
                 f"$ABCDA_1B_1C_1D_1$ дорівнює ${_t(Sd)}$ см², а висота призми – ${_t(h)}$ см.")
        asks = ["Знайдіть діагональ основи $BD$.", "Знайдіть сторону основи.",
                "Знайдіть площу бічної поверхні призми.", "Знайдіть площу повної поверхні призми."]
        parts = [
            _part("d", "1) $BD$ (см):", d),
            _part("a", "2) сторона основи (см):", a, _carry(lambda x: x / SQ(2), ("d",)), ("d",)),
            _part("Sb", "3) бічна поверхня (см²):", Sb, _carry(lambda x: 4 * x * h, ("a",)), ("a",)),
            _part("Sp", "4) повна поверхня (см²):", Sb + d ** 2,
                  _carry(lambda s, y: s + 2 * y ** 2, ("Sb", "a"), need=(("Sb", Sb), ("a", a))),
                  ("Sb", "a")),
        ]
        params = {"branch": branch, "h": h, "Sd": Sd}
    return _q("prism_diag_section", given, asks, parts, fig.svg(), params)


# ==========================================================================
# Обернені задачі (16.9, 16.20, 16.22)
# ==========================================================================

_NGON = {5: "п'ятикутної", 7: "семикутної", 8: "восьмикутної", 9: "дев'ятикутної",
         10: "десятикутної", 12: "дванадцятикутної"}


@template("prism_reverse")
def _prism_reverse(rng: random.Random) -> Question:
    """Розміри призми з площ і діагоналей: S_б і S_п (16.20), діагональ
    призми й бічної грані (16.22), правильна n-кутна (16.9)."""
    branch = rng.choice(["SbSp", "DL", "ngon"])
    name = "правильної чотирикутної призми $ABCDA_1B_1C_1D_1$"
    if branch == "SbSp":
        a = I(rng.randint(2, 10))
        h = I(rng.choice([k for k in range(2, 16) if k != a]))
        Sb, So = 4 * a * h, a ** 2
        Sp = Sb + 2 * So
        fig = S.prism(S.square_base(1.0), 1.5)
        fig.seg("A", "C").seg("A", "C1", S.ACCENT, 2)
        given = (f"Площа бічної поверхні {name} дорівнює ${_t(Sb)}$ см², а площа повної "
                 f"поверхні – ${_t(Sp)}$ см².")
        asks = ["Знайдіть площу основи призми.", "Знайдіть сторону основи.",
                "Знайдіть висоту призми.", "Знайдіть діагональ призми $AC_1$."]
        parts = [
            _part("So", "1) площа основи (см²):", So),
            _part("a", "2) сторона основи (см):", a, _carry(lambda x: SQ(x), ("So",)), ("So",)),
            _part("h", "3) висота (см):", h, _carry(lambda x: Sb / (4 * x), ("a",)), ("a",)),
            _part("D", "4) $AC_1$ (см):", SQ(2 * a ** 2 + h ** 2),
                  _carry(lambda x, y: SQ(2 * x ** 2 + y ** 2), ("a", "h"),
                         need=(("a", a), ("h", h))), ("a", "h")),
        ]
        params = {"branch": branch, "Sb": Sb, "Sp": Sp}
    elif branch == "DL":
        p, q, c = rng.choice([t for t in _TRI if t[2] <= 30])
        a, L, D = I(p), I(q), I(c)
        h = SQ(L ** 2 - a ** 2)
        Sb = 4 * a * h
        fig = S.prism(S.square_base(1.0), 1.5)
        fig.seg("A", "C1", S.ACCENT, 2).seg("B", "C1", S.ACCENT, 2).right("B", "A", "C1")
        given = (f"Діагональ $AC_1$ {name} дорівнює ${_t(D)}$ см, а діагональ $BC_1$ бічної "
                 f"грані – ${_t(L)}$ см.")
        asks = ["Знайдіть сторону основи.", "Знайдіть висоту призми.",
                "Знайдіть площу бічної поверхні.", "Знайдіть площу повної поверхні."]
        parts = [
            _part("a", "1) сторона основи (см):", a),
            _part("h", "2) висота (см):", h, _carry(lambda x: SQ(L ** 2 - x ** 2), ("a",)), ("a",)),
            _part("Sb", "3) бічна поверхня (см²):", Sb,
                  _carry(lambda x, y: 4 * x * y, ("a", "h"), need=(("a", a), ("h", h))), ("a", "h")),
            _part("Sp", "4) повна поверхня (см²):", Sb + 2 * a ** 2,
                  _carry(lambda s, y: s + 2 * y ** 2, ("Sb", "a"), need=(("Sb", Sb), ("a", a))),
                  ("Sb", "a")),
        ]
        params = {"branch": branch, "D": D, "L": L}
    else:
        n = rng.choice(sorted(_NGON))
        a, h, c = (I(v) for v in rng.choice([t for t in _LEGS if t[2] <= 26]))
        Sb = n * a * h
        names = ["A", "B"] + [f"P{i}" for i in range(2, n)]
        fig = S.prism(S.regular_base(n, 0.8, names), 1.3)
        fig.no_label.update(nm + s for nm in names[2:] for s in ("", "1"))
        fig.seg("A", "B1", S.ACCENT, 2)
        given = (f"Висота правильної {_NGON[n]} призми дорівнює ${_t(h)}$ см, а площа її "
                 f"бічної поверхні – ${_t(Sb)}$ см². На рисунку – одна з бічних граней "
                 f"$ABB_1A_1$ і її діагональ $AB_1$.")
        asks = ["Знайдіть периметр основи.", "Знайдіть сторону основи.",
                "Знайдіть площу однієї бічної грані.", "Знайдіть діагональ бічної грані $AB_1$."]
        parts = [
            _part("P", "1) периметр основи (см):", n * a),
            _part("a", "2) сторона основи (см):", a, _carry(lambda x: x / n, ("P",)), ("P",)),
            _part("Sf", "3) площа грані (см²):", a * h, _carry(lambda x: x * h, ("a",)), ("a",)),
            _part("L", "4) $AB_1$ (см):", c, _carry(lambda x: SQ(x ** 2 + h ** 2), ("a",)), ("a",)),
        ]
        params = {"branch": branch, "n": n, "h": h, "Sb": Sb}
    return _q("prism_reverse", given, asks, parts, fig.svg(), params)


# ==========================================================================
# Пряма призма з трикутником в основі (тест 3; 16.23, 16.24, 16.26)
# ==========================================================================

# Кут C прямий (на рисунку глибину перебільшено, як у підручнику).
_RT_XY = [("A", 0.0, 0.0), ("B", 1.6, 0.0), ("C", 0.5, 1.2)]
# Для перерізу через катет AC: прямий кут C спереду, щоб кут β був на
# передній грані, а не зливався з ребром.
_RT_LEG_XY = [("C", 0.0, 0.0), ("B", 1.5, 0.0), ("A", 0.0, 1.3)]


def _perp_pairs():
    """AD = k·p², BD = k·q² -> CD = k·p·q (висота з вершини прямого кута)."""
    out = []
    for p in range(1, 6):
        for q in range(1, 6):
            for k in (1, 2, 3):
                if p != q and math.gcd(p, q) == 1 and k * max(p, q) ** 2 <= 50:
                    out.append((p, q, k))
    return out


_PERP = _perp_pairs()


@template("prism_triangle")
def _prism_triangle(rng: random.Random) -> Question:
    """Пряма призма з трикутником в основі: рівнобедрений з кутом 120°
    (тест 3), переріз через CC1 перпендикулярно до AB (16.23), через CC1 і
    медіану (16.24), через катет AC під кутом до основи (16.26)."""
    branch = rng.choice(["iso120", "perp", "median", "angle"])
    name = "прямої призми $ABCA_1B_1C_1$"
    right = rf"($\angle ACB = 90^{{\circ}}$)"
    if branch == "iso120":
        b = I(rng.randint(2, 12))
        phi = rng.choice([45, 60])            # при 30° висота = b: число з умови
        tg = _TRIG[phi][2]
        ac = b * SQ(3)
        h = sp.simplify(ac * tg)
        So = b ** 2 * SQ(3) / 4
        Sb = sp.expand((2 * b + ac) * h)
        fig = S.prism([("A", 0.0, 0.0), ("C", 1.6, 0.0), ("B", 0.8, 0.9)], 1.3)
        fig.seg("A", "C1", S.ACCENT, 2).angle("A", "C1", "C", S.ACCENT, radius=24)
        given = (f"Основою {name} є рівнобедрений трикутник $ABC$, у якого "
                 f"$AB = BC = {_t(b)}$ см і $\\angle ABC = 120^{{\\circ}}$. Діагональ $AC_1$ "
                 f"бічної грані $AA_1C_1C$ утворює з площиною основи кут ${_deg(phi)}$.")
        asks = ["Знайдіть основу $AC$ трикутника.", "Знайдіть висоту призми.",
                "Знайдіть площу бічної поверхні призми.", "Знайдіть площу повної поверхні призми."]
        parts = [
            _part("ac", "1) $AC$ (см):", ac),
            _part("h", "2) висота (см):", h, _carry(lambda x: x * tg, ("ac",)), ("ac",)),
            _part("Sb", "3) бічна поверхня (см²):", Sb,
                  _carry(lambda x, y: (2 * b + x) * y, ("ac", "h"), need=(("ac", ac), ("h", h))),
                  ("ac", "h")),
            _part("Sp", "4) повна поверхня (см²):", sp.expand(Sb + 2 * So),
                  _carry(lambda s: s + 2 * So, ("Sb",)), ("Sb",)),
        ]
        params = {"branch": branch, "b": b, "phi": phi}
    elif branch == "perp":
        while True:
            p, q, k = rng.choice(_PERP)
            AD, BD, CD = I(k * p * p), I(k * q * q), I(k * p * q)
            h = I(rng.randint(2, 15))
            hyp = SQ(p * p + q * q)
            ac, bc = k * p * hyp, k * q * hyp
            if h not in (CD, AD, BD) and not any(_eq_int(v, h) for v in (ac, bc)):
                break
        AB = AD + BD
        fig = S.prism(_RT_XY, 1.25)
        fig.point("D", (0.5, 0.0, 0), label=(0, 17)).point("D1", (0.5, 0.0, 1.25), label=(2, -8))
        fig.fill(["C", "D", "D1", "C1"]).seg("C", "D").seg("D", "D1").seg("C1", "D1")
        fig.right("D", "C", "B").right("C", "A", "B")
        given = (f"Основою {name} є прямокутний трикутник $ABC$ {right}, висота призми "
                 f"дорівнює ${_t(h)}$ см. Через пряму $CC_1$ проведено площину, перпендикулярну "
                 f"до прямої $AB$; вона перетинає ребро $AB$ у точці $D$, $AD = {_t(AD)}$ см, "
                 f"$BD = {_t(BD)}$ см.")
        asks = ["Знайдіть $CD$.", "Знайдіть площу утвореного перерізу $CDD_1C_1$.",
                "Знайдіть катет $AC$.", "Знайдіть катет $BC$."]
        parts = [
            _part("cd", "1) $CD$ (см):", CD),
            _part("S", "2) площа перерізу (см²):", CD * h, _carry(lambda x: x * h, ("cd",)), ("cd",)),
            _part("ac", "3) $AC$ (см):", sp.simplify(ac)),
            _part("bc", "4) $BC$ (см):", sp.simplify(bc),
                  _carry(lambda x: SQ(AB ** 2 - x ** 2), ("ac",)), ("ac",)),
        ]
        params = {"branch": branch, "AD": AD, "BD": BD, "h": h}
    elif branch == "median":
        p, q, c = rng.choice([t for t in _LEGS if t[2] <= 26])
        k = rng.choice([1, 2]) if c <= 13 else 1
        ac, bc, ab = I(k * p), I(k * q), I(k * c)
        cm = ab / 2
        fig = S.prism(_RT_XY, 1.25)
        fig.point("M", (0.8, 0.0, 0), label=(0, 17)).point("M1", (0.8, 0.0, 1.25), label=(2, -8))
        fig.fill(["C", "M", "M1", "C1"]).seg("C", "M").seg("M", "M1").seg("C1", "M1")
        fig.right("C", "A", "B")
        given = (f"Основою {name} є прямокутний трикутник $ABC$ {right}, $AC = {_t(ac)}$ см, "
                 f"$BC = {_t(bc)}$ см; $CM$ – медіана трикутника $ABC$. Висота призми дорівнює "
                 f"гіпотенузі її основи.")
        asks = ["Знайдіть гіпотенузу $AB$.", "Знайдіть медіану $CM$.",
                "Знайдіть площу перерізу призми площиною, що проходить через прямі $CC_1$ "
                "і $CM$.", "Знайдіть площу бічної поверхні призми."]
        parts = [
            _part("ab", "1) $AB$ (см):", ab),
            _part("cm", "2) $CM$ (см):", cm, _carry(lambda x: x / 2, ("ab",)), ("ab",)),
            _part("S", "3) площа перерізу (см²):", cm * ab,
                  _carry(lambda x, y: x * y, ("cm", "ab"), need=(("cm", cm), ("ab", ab))),
                  ("cm", "ab")),
            _part("Sb", "4) бічна поверхня (см²):", (ac + bc + ab) * ab,
                  _carry(lambda x: (ac + bc + x) * x, ("ab",)), ("ab",)),
        ]
        params = {"branch": branch, "ac": ac, "bc": bc}
    else:
        beta = rng.choice([30, 60])           # при 45° BD = BC: число з умови
        sin, cos, tg = _TRIG[beta]
        while True:
            p = I(rng.randint(2, 14))
            q = I(rng.choice([k for k in range(2, 15) if k != p]))
            cd, bd = sp.simplify(q / cos), sp.simplify(q * tg)
            So = p * q / 2
            # жодна відповідь не збігається з катетом з умови (S = 8 при AC = 8)
            if not any(_eq_int(v, n) for v in (So, cd, bd, p * cd / 2) for n in (p, q)):
                break
        fig = S.prism(_RT_LEG_XY, 1.25)
        fig.point("D", (1.5, 0.0, 0.75), label=(12, 4))
        fig.fill(["A", "C", "D"]).seg("A", "D", S.ACCENT, 2).seg("C", "D", S.ACCENT, 2)
        fig.angle("C", "D", "B", S.ACCENT, radius=22).right("C", "A", "B")
        given = (f"Основою {name} є прямокутний трикутник $ABC$ {right} з катетами "
                 f"$AC = {_t(p)}$ см і $BC = {_t(q)}$ см. Площина, що проходить через пряму "
                 f"$AC$ і утворює з площиною основи кут ${_deg(beta)}$, перетинає ребро $BB_1$ "
                 f"у точці $D$.")
        asks = ["Знайдіть площу основи призми.", "Знайдіть $CD$.", "Знайдіть $BD$.",
                "Знайдіть площу перерізу $ACD$."]
        parts = [
            _part("So", "1) площа основи (см²):", So),
            _part("cd", "2) $CD$ (см):", cd),
            _part("bd", "3) $BD$ (см):", bd, _carry(lambda x: x * sin, ("cd",)), ("cd",)),
            _part("S", "4) площа перерізу (см²):", sp.simplify(p * cd / 2),
                  _carry(lambda x: p * x / 2, ("cd",)), ("cd",)),
        ]
        params = {"branch": branch, "p": p, "q": q, "beta": beta}
    return _q("prism_triangle", given, asks, parts, fig.svg(), params)


def _eq_int(v, n) -> bool:
    return abs(float(v) - int(n)) < 1e-9


# ==========================================================================
# Ромб в основі (16.17, 16.18, 16.27)
# ==========================================================================

def _rhomb_diags():
    """(D1, D2, h): діагоналі прямої призми з ромбом в основі та висота, такі,
    що сторона ромба ціла: 4s² = D1² + D2² − 2h²."""
    out = []
    for h in range(2, 16):
        for D1 in range(h + 1, 31):
            for D2 in range(D1 + 1, 31):
                four = D1 * D1 + D2 * D2 - 2 * h * h
                if four % 4 or not _is_sq(four // 4):
                    continue
                s = math.isqrt(four // 4)
                d1, d2 = SQ(D1 * D1 - h * h), SQ(D2 * D2 - h * h)
                printed = (h, D1, D2)
                if s >= 2 and s not in printed and not any(_eq_int(d, v) for d in (d1, d2) for v in printed):
                    out.append((D1, D2, h, s))
    return out


_RHOMB_DIAGS = _rhomb_diags()


@template("prism_rhombus")
def _prism_rhombus(rng: random.Random) -> Question:
    """Пряма призма з ромбом в основі: переріз через меншу діагональ основи
    й вершину гострого кута (16.27), кут більшої діагоналі з основою (16.17),
    дві діагоналі призми (16.18)."""
    branch = rng.choice(["section", "angle60", "diags"])
    name = "прямої призми $ABCDA_1B_1C_1D_1$"
    if branch == "section":
        p, q, c = rng.choice([t for t in _TRI if t[2] <= 25])
        beta = rng.choice([30, 45])           # при 60° C1O = AC: крок «безплатний»
        sin, cos, tg = _TRIG[beta]
        bd, ac, c = I(2 * p), I(2 * q), I(c)
        h, co = sp.simplify(q * tg), sp.simplify(q / cos)
        fig = S.prism(_RHOMB_XY, 1.3)
        fig.point("O", (0.6, 1.0, 0), label=(-6, 17))
        fig.fill(["B", "C1", "D"]).seg("B", "D").seg("B", "C1", S.ACCENT, 2).seg("D", "C1", S.ACCENT, 2)
        fig.seg("O", "C1").seg("O", "C").angle("O", "C1", "C", S.ACCENT, radius=20)
        given = (f"Основою {name} є ромб $ABCD$ зі стороною ${_t(c)}$ см і меншою діагоналлю "
                 f"$BD = {_t(bd)}$ см; $O$ – точка перетину діагоналей ромба. Через пряму $BD$ "
                 f"і вершину $C_1$ проведено площину, яка утворює з площиною основи кут "
                 f"${_deg(beta)}$.")
        asks = ["Знайдіть більшу діагональ ромба $AC$.", "Знайдіть висоту призми.",
                "Знайдіть $C_1O$ – висоту трикутника $BC_1D$.", "Знайдіть площу перерізу $BC_1D$."]
        parts = [
            _part("ac", "1) $AC$ (см):", ac),
            _part("h", "2) висота (см):", h, _carry(lambda x: x / 2 * tg, ("ac",)), ("ac",)),
            _part("co", "3) $C_1O$ (см):", co, _carry(lambda x: x / 2 / cos, ("ac",)), ("ac",)),
            _part("S", "4) площа перерізу (см²):", sp.simplify(bd * co / 2),
                  _carry(lambda x: bd * x / 2, ("co",)), ("co",)),
        ]
        params = {"branch": branch, "c": c, "bd": bd, "beta": beta}
    elif branch == "angle60":
        a = I(rng.randint(2, 12))
        beta = rng.choice([45, 60])           # при 30° висота = a: число з умови
        tg = _TRIG[beta][2]
        ac = a * SQ(3)
        h = sp.simplify(ac * tg)
        cx, cy = 0.6, 0.6 * _R3
        fig = S.prism([("A", 0.0, 0.0), ("B", 1.2, 0.0), ("C", 1.2 + cx, cy), ("D", cx, cy)], 1.25)
        fig.seg("A", "C").seg("B", "D").seg("A", "C1", S.ACCENT, 2).seg("B", "D1", S.ACCENT, 2)
        fig.angle("A", "C1", "C", S.ACCENT, radius=26).angle("A", "B", "D", S.INK, radius=14)
        given = (f"Основою {name} є ромб $ABCD$ зі стороною ${_t(a)}$ см і гострим кутом "
                 f"$\\angle BAD = 60^{{\\circ}}$. Більша діагональ призми $AC_1$ утворює з "
                 f"площиною основи кут ${_deg(beta)}$.")
        asks = ["Знайдіть більшу діагональ основи $AC$.", "Знайдіть висоту призми.",
                "Знайдіть меншу діагональ призми $BD_1$.", "Знайдіть площу бічної поверхні призми."]
        parts = [
            _part("ac", "1) $AC$ (см):", ac),
            _part("h", "2) висота (см):", h, _carry(lambda x: x * tg, ("ac",)), ("ac",)),
            _part("bd1", "3) $BD_1$ (см):", sp.simplify(SQ(a ** 2 + h ** 2)),
                  _carry(lambda x: SQ(a ** 2 + x ** 2), ("h",)), ("h",)),
            _part("Sb", "4) бічна поверхня (см²):", sp.expand(4 * a * h),
                  _carry(lambda x: 4 * a * x, ("h",)), ("h",)),
        ]
        params = {"branch": branch, "a": a, "beta": beta}
    else:
        D1, D2, h, s = (I(v) for v in rng.choice(_RHOMB_DIAGS))
        bd, ac = SQ(D1 ** 2 - h ** 2), SQ(D2 ** 2 - h ** 2)
        fig = S.prism(_RHOMB_XY, 1.3)
        fig.seg("A", "C").seg("B", "D").seg("A", "C1", S.ACCENT, 2).seg("B", "D1", S.ACCENT, 2)
        given = (f"Основою {name} є ромб $ABCD$, висота призми дорівнює ${_t(h)}$ см, а її "
                 f"діагоналі – $BD_1 = {_t(D1)}$ см і $AC_1 = {_t(D2)}$ см.")
        asks = ["Знайдіть діагональ основи $BD$.", "Знайдіть діагональ основи $AC$.",
                "Знайдіть сторону ромба.", "Знайдіть площу бічної поверхні призми."]
        parts = [
            _part("bd", "1) $BD$ (см):", bd),
            _part("ac", "2) $AC$ (см):", ac),
            _part("s", "3) сторона ромба (см):", s,
                  _carry(lambda x, y: SQ(x ** 2 + y ** 2) / 2, ("bd", "ac"),
                         need=(("bd", bd), ("ac", ac))), ("bd", "ac")),
            _part("Sb", "4) бічна поверхня (см²):", 4 * s * h,
                  _carry(lambda x: 4 * x * h, ("s",)), ("s",)),
        ]
        params = {"branch": branch, "D1": D1, "D2": D2, "h": h}
    return _q("prism_rhombus", given, asks, parts, fig.svg(), params)


# ==========================================================================
# ІНТЕРАКТИВИ: кути на рисунку
# ==========================================================================

@template("prism_angles")
def _prism_angles(rng: random.Random) -> Question:
    """ІНТЕРАКТИВ. Правильна чотирикутна призма (16.14, 16.15, 16.21): номер
    кута між діагоналлю призми й основою, лінійного кута двогранного кута
    між перерізом A1BD і основою, кута між діагоналлю грані й основою.

    П'ять дуг: три правильні й два «майже» – кут діагоналі з бічним ребром
    і кут діагоналі грані з бічним ребром (доповнення до 90°). Найчастіша
    помилка – взяти кут A1DA (діагональ грані, що лежить у перерізі) за кут
    між площинами; він тут теж є, але як відповідь на інше питання."""
    a = I(rng.randint(2, 12))
    h = I(rng.choice([k for k in range(2, 16) if k != a]))
    fig = S.prism(S.square_base(1.0), 1.0)        # низька: номерки біля O й B не тиснуться
    fig.point("O", (0.5, 0.5, 0), label=(-13, 4))
    fig.fill(["A1", "B", "D"]).seg("B", "D").seg("A1", "B").seg("A1", "D").seg("A", "C")
    fig.seg("O", "A1").seg("B", "D1", S.ACCENT, 2.2)
    nums = [1, 2, 3, 4, 5]
    rng.shuffle(nums)
    angles = {
        "diag": ("B", "D1", "D"), "section": ("O", "A1", "A"), "face": ("D", "A1", "A"),
        "diag_x": ("D1", "B", "D"), "face_x": ("A1", "A", "D"),
    }
    radii = {"diag": 30, "section": 22, "face": 26, "diag_x": 30, "face_x": 30}
    for (kind, (v, r1, r2)), n, col in zip(angles.items(), nums, S.PALETTE):
        fig.angle(v, r1, r2, col, badge=n, radius=radii[kind])
    label = dict(zip(angles, nums))
    given = (f"На рисунку – правильна чотирикутна призма $ABCDA_1B_1C_1D_1$, $AB = {_t(a)}$ см, "
             f"$AA_1 = {_t(h)}$ см; $O$ – точка перетину діагоналей основи. {_HINT_PICK}")
    asks = ["Укажіть номер кута між прямою $BD_1$ і площиною $ABC$.",
            "Укажіть номер лінійного кута двогранного кута між площинами $A_1BD$ і $ABC$.",
            "Укажіть номер кута між прямою $A_1D$ і площиною $ABC$.",
            "Знайдіть тангенс кута між площинами $A_1BD$ і $ABC$."]
    keys = ("diag", "section", "face")
    parts = [_part(f"n{i}", f"{i}) номер кута:", I(label[k])) for i, k in enumerate(keys, 1)]
    parts.append(_part("tg", "4) тангенс:", sp.simplify(h / (a * SQ(2) / 2))))
    params = {"a": a, "h": h, "labels": label, "asked": list(keys),
              "angles": {k: list(v) for k, v in angles.items()}}
    return _q("prism_angles", given, asks, parts, fig.svg(), params)


@template("prism_tri_angles")
def _prism_tri_angles(rng: random.Random) -> Question:
    """ІНТЕРАКТИВ. Правильна трикутна призма (16.5, 16.25): номер лінійного
    кута двогранного кута між перерізом ABC1 і основою, кута між AC1 і
    основою, лінійного кута двогранного кута при бічному ребрі CC1; площа
    перерізу ABC1.

    «Майже»: кут MC1C (доповнення лінійного кута) і кут C1AB – плоский кут
    перерізу замість кута прямої AC1 з площиною."""
    a = I(rng.randint(2, 12))
    h = I(rng.choice([k for k in range(2, 16) if k != a]))
    fig = S.prism(S.triangle_base(1.2), 1.05)
    fig.point("M", (0.6, 0.0, 0), label=(2, 17))
    fig.fill(["A", "B", "C1"]).seg("A", "C1").seg("B", "C1").seg("C1", "M").seg("C", "M")
    nums = [1, 2, 3, 4, 5]
    rng.shuffle(nums)
    angles = {
        "section": ("M", "C1", "C"), "line": ("A", "C1", "C"), "edge": ("C", "A", "B"),
        "section_x": ("C1", "M", "C"), "line_x": ("A", "C1", "B"),
    }
    radii = {"section": 22, "line": 26, "edge": 22, "section_x": 32, "line_x": 46}
    for (kind, (v, r1, r2)), n, col in zip(angles.items(), nums, S.PALETTE):
        fig.angle(v, r1, r2, col, badge=n, radius=radii[kind])
    label = dict(zip(angles, nums))
    cm = a * SQ(3) / 2
    area = sp.simplify(a * SQ(h ** 2 + cm ** 2) / 2)
    given = (f"На рисунку – правильна трикутна призма $ABCA_1B_1C_1$, $AB = {_t(a)}$ см, "
             f"$AA_1 = {_t(h)}$ см; $M$ – середина ребра $AB$. {_HINT_PICK}")
    asks = ["Укажіть номер лінійного кута двогранного кута між площинами $ABC_1$ і $ABC$.",
            "Укажіть номер кута між прямою $AC_1$ і площиною $ABC$.",
            "Укажіть номер лінійного кута двогранного кута призми при бічному ребрі $CC_1$.",
            "Знайдіть площу перерізу $ABC_1$."]
    keys = ("section", "line", "edge")
    parts = [_part(f"n{i}", f"{i}) номер кута:", I(label[k])) for i, k in enumerate(keys, 1)]
    parts.append(_part("S", "4) площа перерізу (см²):", area))
    params = {"a": a, "h": h, "labels": label, "asked": list(keys),
              "angles": {k: list(v) for k, v in angles.items()}}
    return _q("prism_tri_angles", given, asks, parts, fig.svg(), params)
