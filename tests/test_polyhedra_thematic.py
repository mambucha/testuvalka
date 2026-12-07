"""Тематичне оцінювання за §4 «Математики 11» Мерзляка: многогранники
(призма, паралелепіпед, піраміда).

Тут:
  * НЕЗАЛЕЖНА математика: шаблон рахує формулами (a√2, S_осн / cos φ…), а
    тест будує многогранник У КООРДИНАТАХ за даними умови й еталонами та
    перевіряє, що все сходиться: відстані, площі граней (векторним добутком),
    кути між прямою й площиною, двогранні кути (через нормалі). Дані умови
    звіряються з НАДРУКОВАНИМ текстом;
  * номери кутів на клікабельних рисунках: дуга з номером-відповіддю справді
    дає потрібний кут, а жодна інша дуга – ні (на «неправильних» розмірах);
  * банк, слоти, перевидання, час (8 хвилин на задачу);
  * перенесення помилки й аудит «безплатних» балів.
"""

import math
import pathlib
import re

import pytest
import sympy as sp
import yaml

import engine
from app.bank.polyhedra_thematic import SLOTS
from app.config import SECRET

TEST_KEY = "polyhedra_thematic"

DIRECT = ["prism_quad", "prism_tri", "prism_section", "box_rect", "box_angles",
          "box_right", "pyr_elements", "pyr_quad", "pyr_tri"]
BANK = ["prism_quad", "prism_tri", "ph_prism_base", "prism_section", "box_rect",
        "box_angles", "box_right", "pyr_elements", "pyr_quad", "pyr_tri",
        "ph_pyr_projection", "ph_pyr_more"]
EXPECTED_SLOTS = {
    "ph_prism_base": ("prism_right", "prism_hex"),
    "ph_pyr_projection": ("pyr_equal_edges", "pyr_equal_dihedral"),
    "ph_pyr_more": ("pyr_perp", "pyr_hex"),
}
ALL = DIRECT + [s for shapes in EXPECTED_SLOTS.values() for s in shapes]
N = 40   # зразків на шаблон у математичних тестах


def _build(key, i, attempt=1, reissue=0):
    return engine.build(key, SECRET, f"учень|{i}", TEST_KEY, attempt, reissue)


def _a(q):
    return {p.key: p.answer for p in q.parts}


def _f(v) -> float:
    return float(sp.N(v, 30))


def _close(u, v, tol=1e-9) -> bool:
    return abs(_f(u) - _f(v)) < tol


def _printed(q, value):
    """Число з умови справді надруковане (як його показує KaTeX-рядок)."""
    tex = sp.latex(sp.nsimplify(value))
    assert f"${tex}$" in q.statement or f"= {tex}$" in q.statement \
        or f" {tex} :" in q.statement or f": {tex}$" in q.statement, (q.key, tex, q.statement)


# --- векторна геометрія -------------------------------------------------------

def sub(p, q):
    return tuple(a - b for a, b in zip(p, q))


def add(p, q):
    return tuple(a + b for a, b in zip(p, q))


def dot(u, v):
    return sum(a * b for a, b in zip(u, v))


def cross(u, v):
    return (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])


def norm(u):
    return math.sqrt(dot(u, u))


def dist(p, q):
    return norm(sub(p, q))


def area(*pts):
    """Площа плоского многокутника в просторі (вершини по колу)."""
    s = (0.0, 0.0, 0.0)
    for i in range(len(pts)):
        s = add(s, cross(pts[i], pts[(i + 1) % len(pts)]))
    return norm(s) / 2


def angle_at(v, p1, p2):
    """Кут p1-v-p2 у градусах."""
    u, w = sub(p1, v), sub(p2, v)
    return math.degrees(math.acos(max(-1.0, min(1.0, dot(u, w) / (norm(u) * norm(w))))))


def line_plane(p, q, a, b, c):
    """Кут між прямою pq і площиною abc."""
    n, v = cross(sub(b, a), sub(c, a)), sub(q, p)
    return math.degrees(math.asin(abs(dot(n, v)) / (norm(n) * norm(v))))


def dihedral(e1, e2, f1, f2):
    """Двогранний кут при ребрі e1e2 між півплощинами, що містять f1 і f2."""
    e = sub(e2, e1)
    def perp(p):
        w = sub(p, e1)
        return sub(w, tuple(dot(w, e) / dot(e, e) * x for x in e))
    return angle_at((0, 0, 0), perp(f1), perp(f2))


def dist_line(p, a, b):
    return norm(cross(sub(p, a), sub(b, a))) / norm(sub(b, a))


def P2(x, y, z=0.0):
    return (float(x), float(y), float(z))


def up(p, h):
    return (p[0], p[1], p[2] + float(h))


def prism_pts(base, h):
    return base, [up(p, h) for p in base]


def lateral(base, top):
    n = len(base)
    return sum(area(base[i], base[(i + 1) % n], top[(i + 1) % n], top[i]) for i in range(n))


def pyr_lateral(base, s):
    n = len(base)
    return sum(area(base[i], base[(i + 1) % n], s) for i in range(n))


def regular(n, side):
    r = side / (2 * math.sin(math.pi / n))
    return [P2(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def eq(u, v, tol=1e-7):
    return abs(float(u) - float(v)) < tol


# =======================================================================
#  ПРИЗМА
# =======================================================================

def test_prism_quad_math():
    for i in range(N):
        q = _build("prism_quad", i)
        a, pr = {k: _f(v) for k, v in _a(q).items()}, q.params
        if pr["branch"] == "ah":
            s, h = _f(pr["a"]), _f(pr["h"])
            _printed(q, pr["a"]); _printed(q, pr["h"])
        elif pr["branch"] == "aD":
            s, h = _f(pr["a"]), a["h"]
            _printed(q, pr["a"]); _printed(q, pr["D"])
        else:
            s, h = a["a"], a["h"]
            _printed(q, pr["D"])
        A, B, C, D = P2(0, 0), P2(s, 0), P2(s, s), P2(0, s)
        base, top = prism_pts([A, B, C, D], h)
        if pr["branch"] == "aD":
            assert eq(dist(A, top[2]), _f(pr["D"]))
        if pr["branch"] == "Dphi":
            assert eq(dist(A, top[2]), _f(pr["D"]))
            assert eq(line_plane(A, top[2], A, B, C), pr["phi"])
        assert eq(a.get("d", dist(A, C)), dist(A, C))
        if "D" in a:
            assert eq(a["D"], dist(A, top[2]))
        assert eq(a["Sb"], lateral(base, top))
        if "Sp" in a:
            assert eq(a["Sp"], lateral(base, top) + 2 * area(*base))


def test_prism_tri_math():
    for i in range(N):
        q = _build("prism_tri", i)
        a, pr = {k: _f(v) for k, v in _a(q).items()}, q.params
        if pr["branch"] == "square":
            s = h = a["a"]
            _printed(q, pr["L"])
        else:
            s = _f(pr["a"])
            h = a["h"] if pr["branch"] == "aL" else _f(pr["h"])
            _printed(q, pr["a"])
        base, top = prism_pts([P2(0, 0), P2(s, 0), P2(s / 2, s * math.sqrt(3) / 2)], h)
        if pr["branch"] in ("aL", "square"):
            assert eq(dist(base[0], top[1]), _f(pr["L"]))
        if pr["branch"] == "square":
            assert eq(area(base[0], base[1], top[1], top[0]), s * s)   # грань – квадрат
        if "L" in a:
            assert eq(a["L"], dist(base[0], top[1]))
        assert eq(a["So"], area(*base))
        assert eq(a["Sb"], lateral(base, top))
        assert eq(a["Sp"], lateral(base, top) + 2 * area(*base))


def test_prism_right_math():
    for i in range(N):
        q = _build("prism_right", i)
        a, pr = {k: _f(v) for k, v in _a(q).items()}, q.params
        br = pr["branch"]
        if br == "rhombus":
            d1, d2 = _f(pr["d1"]), _f(pr["d2"])
            _printed(q, pr["d1"]); _printed(q, pr["d2"]); _printed(q, pr["D"])
            A, B, C, D = P2(-d2 / 2, 0), P2(0, -d1 / 2), P2(d2 / 2, 0), P2(0, d1 / 2)
            base, top = prism_pts([A, B, C, D], a["H"])
            assert d1 < d2
            # менша діагональ призми – через меншу діагональ основи BD
            assert eq(dist(B, top[3]), _f(pr["D"]))
            assert dist(B, top[3]) < dist(A, top[2])
            assert eq(a["s"], dist(A, B))
            assert eq(a["Sb"], lateral(base, top))
            assert eq(a["Sp"], lateral(base, top) + 2 * area(*base))
        elif br == "right_tri":
            p, qq = _f(pr["p"]), _f(pr["q"])
            _printed(q, pr["p"]); _printed(q, pr["q"]); _printed(q, pr["Sp"])
            C, A, B = P2(0, 0), P2(p, 0), P2(0, qq)
            base, top = prism_pts([A, B, C], a["H"])
            assert eq(lateral(base, top) + 2 * area(*base), _f(pr["Sp"]))
            assert eq(a["c"], dist(A, B))
            assert eq(a["So"], area(*base))
            assert eq(a["Sb"], lateral(base, top))
        else:
            b1, b2, c, sd = (_f(pr[k]) for k in ("b1", "b2", "c", "Sd"))
            for k in ("b1", "b2", "c", "Sd"):
                _printed(q, pr[k])
            x = (b2 - b1) / 2
            ht = math.sqrt(c * c - x * x)
            A, D, C, B = P2(0, 0), P2(b2, 0), P2(x + b1, ht), P2(x, ht)
            base, top = prism_pts([A, D, C, B], a["H"])
            assert eq(dist(A, B), c) and eq(dist(D, C), c)
            assert eq(a["ht"], ht)
            assert eq(a["dg"], dist(A, C))
            assert eq(area(A, C, top[2], top[0]), sd)
            assert eq(a["Sb"], lateral(base, top))


def test_prism_hex_math():
    for i in range(N):
        q = _build("prism_hex", i)
        a, pr = {k: _f(v) for k, v in _a(q).items()}, q.params
        s = _f(pr["a"])
        _printed(q, pr["a"])
        h = _f(pr["h"]) if pr["branch"] == "ah" else s
        base, top = prism_pts(regular(6, s), h)
        A, C, D = base[0], base[2], base[3]
        if pr["branch"] == "ah":
            _printed(q, pr["h"])
            assert eq(a["So"], area(*base))
            assert eq(a["Sb"], lateral(base, top))
            assert eq(a["D"], dist(A, top[3]))
            assert eq(a["Sp"], lateral(base, top) + 2 * area(*base))
        else:
            assert eq(a["dc"], dist(A, C)) and eq(a["dd"], dist(A, D))
            assert eq(a["Dc"], dist(A, top[2])) and eq(a["Dd"], dist(A, top[3]))


def test_prism_section_math():
    for i in range(N):
        q = _build("prism_section", i)
        a, pr = {k: _f(v) for k, v in _a(q).items()}, q.params
        s, phi = _f(pr["a"]), pr["phi"]
        _printed(q, pr["a"])
        assert f"${phi}^{{\\circ}}$" in q.statement
        if pr["branch"] == "quad":
            A, B, C = P2(0, 0), P2(s, 0), P2(s, s)
            O = P2(s / 2, s / 2)
            M = P2(s, 0, a["bm"])
            assert eq(dihedral(A, C, M, B), phi)          # переріз під кутом φ
            assert eq(a["ob"], dist_line(B, A, C))
            assert eq(a["om"], dist(O, M))
            assert eq(a["S"], area(A, M, C))
        else:
            A, B, C = P2(0, 0), P2(s, 0), P2(s / 2, s * math.sqrt(3) / 2)
            D, E = tuple((x + y) / 2 for x, y in zip(A, C)), tuple((x + y) / 2 for x, y in zip(B, C))
            K = tuple((x + y) / 2 for x, y in zip(D, E))
            F = up(C, a["cf"])
            assert eq(dihedral(D, E, F, C), phi)
            assert eq(a["ck"], dist_line(C, D, E))
            assert eq(a["kf"], dist(K, F))
            assert eq(a["S"], area(D, E, F))


# =======================================================================
#  ПАРАЛЕЛЕПІПЕД
# =======================================================================

def _box(a, b, c):
    A, B, C, D = P2(0, 0), P2(a, 0), P2(a, b), P2(0, b)
    base, top = prism_pts([A, B, C, D], c)
    names = dict(zip("ABCD", base))
    names.update({n + "1": p for n, p in zip("ABCD", top)})
    return names


def test_box_rect_math():
    for i in range(N):
        q = _build("box_rect", i)
        a, pr = {k: _f(v) for k, v in _a(q).items()}, q.params
        br = pr["branch"]
        if br == "abc":
            x, y, z = (_f(pr[k]) for k in "abc")
            for k in "abc":
                _printed(q, pr[k])
        elif br == "ratio":
            k1, k2, k3 = pr["ratio"]
            assert f"{k1} : {k2} : {k3}" in q.statement
            _printed(q, pr["D"])
            x, z = a["a"], a["c"]
            y = x * k2 / k1
            assert eq(z, x * k3 / k1)
        else:
            x, y, z = _f(pr["a"]), _f(pr["b"]), a["c"]
            _printed(q, pr["a"]); _printed(q, pr["b"]); _printed(q, pr["D"])
        V = _box(x, y, z)
        if br != "abc":
            assert eq(dist(V["A"], V["C1"]), _f(pr["D"]))
        if "ac" in a:
            assert eq(a["ac"], dist(V["A"], V["C"]))
        if "ac1" in a:
            assert eq(a["ac1"], dist(V["A"], V["C1"]))
        assert eq(a["Sd"], area(V["A"], V["C"], V["C1"], V["A1"]))
        total = 2 * (area(V["A"], V["B"], V["C"], V["D"]) + area(V["A"], V["B"], V["B1"], V["A1"])
                     + area(V["B"], V["C"], V["C1"], V["B1"]))
        assert eq(a["Sp"], total)


def _plane(names, V):
    """Площина за назвою на зразок ABC чи BCC_1 -> три точки."""
    pts = re.findall(r"[A-D](?:_1)?", names)
    return [V[p.replace("_", "")] for p in pts]


def test_box_angles_math_and_badges():
    for i in range(N):
        q = _build("box_angles", i)
        a, pr = _a(q), q.params
        V = _box(_f(pr["a"]), _f(pr["b"]), _f(pr["c"]))
        P, Q = pr["diag"][:2], pr["diag"][2:]
        true_base = line_plane(V[P], V[Q], *_plane("ABC", V))
        true_side = line_plane(V[P], V[Q], *_plane(pr["face"], V))
        assert pr["face"] in q.statement
        by_num = {pr["labels"][k]: tuple(pr["angles"][k]) for k in pr["labels"]}

        def value(n):
            v, p1, p2 = by_num[n]
            return angle_at(V[v], V[p1], V[p2])

        # дуга-відповідь дає справжній кут прямої з площиною, і вершина
        # кута лежить у цій площині (а не на іншому кінці діагоналі)
        nb, ns = int(a["n_base"]), int(a["n_side"])
        assert eq(value(nb), true_base) and eq(value(ns), true_side)
        assert V[by_num[nb][0]][2] == 0.0
        # інші дуги цих значень не дають (крім випадку 45°, коли доповнення
        # дорівнює самому куту, – тоді розрізняє лише вершина кута)
        for n in by_num:
            if n != nb and not eq(true_base, 45):
                assert not eq(value(n), true_base) or n == ns, (i, n)
        assert eq(_f(a["tg"]), math.tan(math.radians(true_base)))
        assert eq(_f(a["len"]), dist(V[P], V[Q]))
        assert len(set(pr["labels"].values())) == 4


def test_box_right_math():
    for i in range(N):
        q = _build("box_right", i)
        a, pr = {k: _f(v) for k, v in _a(q).items()}, q.params
        br = pr["branch"]
        if br == "rhomb":
            p = qq = _f(pr["a"])
            ang = 60
            _printed(q, pr["a"])
        else:
            p, qq = (_f(pr["q"]), _f(pr["p"])) if br == "par45" else (_f(pr["p"]), _f(pr["q"]))
            ang = 45 if br == "par45" else 60
            _printed(q, pr["p"]); _printed(q, pr["q"]); _printed(q, pr["D"])
        t = math.radians(ang)
        A, B = P2(0, 0), P2(p, 0)
        D = P2(qq * math.cos(t), qq * math.sin(t))
        C = add(B, D)
        base, top = prism_pts([A, B, C, D], a["h"])
        diags = [dist(base[k], top[(k + 2) % 4]) for k in range(4)]
        if br == "rhomb":
            assert eq(min(diags), dist(A, C))            # менша діагональ = більшій діагоналі основи
            assert eq(a["bd"], dist(B, D)) and eq(a["ac"], dist(A, C))
        else:
            assert eq(max(diags), _f(pr["D"]))
            assert eq(a["d"], dist(A, C)) and dist(A, C) > dist(B, D)
        assert eq(a["Sb"], lateral(base, top))
        if "Sp" in a:
            assert eq(a["Sp"], lateral(base, top) + 2 * area(*base))


# =======================================================================
#  ПІРАМІДА
# =======================================================================

def _regular_pyr(n, side, h):
    base = regular(n, side)
    return base, P2(0, 0, h)


def test_pyr_elements_badges():
    """Модель із «неправильними» розмірами (сторона 2, висота 3): дуга з
    номером-відповіддю дає саме потрібний кут, жодна інша – ні."""
    for i in range(60):
        q = _build("pyr_elements", i)
        pr, a = q.params, _a(q)
        shape = pr["figure"]
        if shape in ("quad", "tri"):
            n = 4 if shape == "quad" else 3
            base, S = _regular_pyr(n, 2.0, 3.0)
            names = dict(zip("ABCD", base))
            names["S"], names["O"] = S, P2(0, 0)
            mid = "K" if shape == "quad" else "M"
            names[mid] = tuple((x + y) / 2 for x, y in zip(names["A"], names["B"]))
            e = re.search(r"бічним ребром \$S([AB])\$", q.statement).group(1)
            truth = {
                "edge": line_plane(S, names[e], names["A"], names["B"], names["C"]),
                "dihedral": dihedral(names["A"], names["B"], S, names["O"]),
                "height": angle_at(S, names[e], names["O"]),
            }
        else:
            x = pr["foot"]
            A, B, C, D = P2(0, 0), P2(2, 0), P2(2, 2), P2(0, 2)
            names = {"A": A, "B": B, "C": C, "D": D}
            names["M"] = up(names[x], 3.0)
            names["K"] = P2(1, 2)
            far = "D" if x == "B" else "C"
            e2 = "AD" if x == "B" else "BC"
            M = names["M"]
            truth = {
                "lin1": dihedral(C, D, M, names["A"] if x == "B" else names["B"]),
                "edge": line_plane(M, names[far], A, B, C),
                "lin2": dihedral(names[e2[0]], names[e2[1]], M,
                                 names["C"] if x == "B" else names["D"]),
            }
            assert f"$M{x}$ перпендикулярне" in q.statement
        by_num = {pr["labels"][k]: tuple(pr["angles"][k]) for k in pr["labels"]}

        def value(num):
            v, p1, p2 = by_num[num]
            return angle_at(names[v], names[p1], names[p2])

        answers = {int(p.answer) for p in q.parts}
        edges = re.findall(r"при ребрі \$([A-D]{2})\$", q.statement)
        for part, kind in zip(q.parts, pr["asked"]):
            ans = int(part.answer)
            assert eq(value(ans), truth[kind]), (i, shape, kind)
            # Квадрат симетричний: лінійні кути при CD і BC рівні за величиною,
            # але це різні кути – відповідь однозначна, бо вершина лінійного
            # кута лежить на СВОЄМУ ребрі. Решта дуг цього значення не дає.
            others = [n for n in by_num
                      if n != ans and n not in answers and eq(value(n), truth[kind])]
            assert not others, (i, shape, kind, others)
            if kind.startswith("lin"):
                edge = edges[0] if kind == "lin1" else edges[1]
                assert by_num[ans][0] in edge, (i, kind, edge, by_num[ans])
        assert len(answers) == 3


def test_pyr_quad_math():
    for i in range(N):
        q = _build("pyr_quad", i)
        a, pr = {k: _f(v) for k, v in _a(q).items()}, q.params
        br = pr["branch"]
        if br == "ah":
            s, h = _f(pr["a"]), _f(pr["h"])
            _printed(q, pr["a"]); _printed(q, pr["h"])
        elif br == "hd":
            s, h = a["a"], _f(pr["h"])
            _printed(q, pr["h"]); _printed(q, pr["d"])
        elif br == "edges":
            s, h = _f(pr["a"]), a["h"]
            _printed(q, pr["a"])
        else:
            s, h = a["a"], a["h"]
            _printed(q, pr["b"])
        base, S = _regular_pyr(4, s, h)
        A, B, C = base[0], base[1], base[2]
        K = tuple((x + y) / 2 for x, y in zip(A, B))
        if br == "hd":
            assert eq(dist(S, K), _f(pr["d"]))
        if br == "edges":
            assert eq(dist(S, A), s)
        if br == "bphi":
            assert eq(dist(S, A), _f(pr["b"]))
            assert eq(line_plane(S, A, A, B, C), pr["phi"])
        if "d" in a:
            assert eq(a["d"], dist(S, K))
        if "e" in a:
            assert eq(a["e"], dist(S, A))
        assert eq(a["Sb"], pyr_lateral(base, S))
        if "Sp" in a:
            assert eq(a["Sp"], pyr_lateral(base, S) + area(*base))


def test_pyr_tri_math():
    for i in range(N):
        q = _build("pyr_tri", i)
        a, pr = {k: _f(v) for k, v in _a(q).items()}, q.params
        br = pr["branch"]
        s = _f(pr["a"])
        _printed(q, pr["a"])
        h = a["h"]
        base, S = _regular_pyr(3, s, h)
        A, B, C = base
        O = P2(0, 0)
        M = tuple((x + y) / 2 for x, y in zip(A, B))
        if br == "aphi":
            assert eq(dihedral(A, B, S, C), pr["phi"])
        if br == "ad":
            _printed(q, pr["d"])
            assert eq(dist(S, M), _f(pr["d"]))
            assert eq(a["phi"], dihedral(A, B, S, C))
        if br == "ephi":
            assert eq(line_plane(S, A, A, B, C), pr["phi"])
            assert eq(a["R"], dist(O, A)) and eq(a["e"], dist(S, A))
        if br == "tetra":
            assert eq(dist(S, A), s)
            assert eq(a["Sp"], pyr_lateral(base, S) + area(*base))
        if "r" in a:
            assert eq(a["r"], dist(O, M))
        if "d" in a:
            assert eq(a["d"], dist(S, M))
        if "Sb" in a:
            assert eq(a["Sb"], pyr_lateral(base, S))


def test_pyr_equal_edges_math():
    for i in range(N):
        q = _build("pyr_equal_edges", i)
        a, pr = {k: _f(v) for k, v in _a(q).items()}, q.params
        if pr["branch"] == "tri":
            p, qq, h = _f(pr["p"]), _f(pr["q"]), _f(pr["h"])
            for k in ("p", "q", "h"):
                _printed(q, pr[k])
            C, A, B = P2(0, 0), P2(p, 0), P2(0, qq)
            O = P2(p / 2, qq / 2)                       # рівновіддалена від A, B, C
            assert eq(dist(O, A), dist(O, C)) and eq(dist(O, B), dist(O, C))
            S = up(O, h)
            assert eq(dist(S, A), dist(S, C)) and eq(dist(S, B), dist(S, C))
            assert eq(a["c"], dist(A, B)) and eq(a["R"], dist(O, A))
            assert eq(a["e"], dist(S, A)) and eq(a["Sf"], area(S, A, B))
        else:
            p, qq = _f(pr["p"]), _f(pr["q"])
            _printed(q, pr["p"]); _printed(q, pr["q"])
            A, B, C, D = P2(0, 0), P2(p, 0), P2(p, qq), P2(0, qq)
            O = P2(p / 2, qq / 2)
            S = up(O, a["h"])
            for X in (A, B, C, D):
                assert eq(line_plane(S, X, A, B, C), pr["phi"])
            assert eq(a["dg"], dist(A, C)) and eq(a["R"], dist(O, A)) and eq(a["e"], dist(S, A))


def test_pyr_equal_dihedral_math():
    for i in range(N):
        q = _build("pyr_equal_dihedral", i)
        a, pr = {k: _f(v) for k, v in _a(q).items()}, q.params
        br, phi = pr["branch"], pr["phi"]
        if br == "tri":
            p, qq = _f(pr["p"]), _f(pr["q"])
            _printed(q, pr["p"]); _printed(q, pr["q"])
            base = [P2(0, 0), P2(p, 0), P2(0, qq)]
            c = math.hypot(p, qq)
            r = (p + qq - c) / 2
            O = P2(r, r)
        elif br == "rhomb":
            s, al = _f(pr["a"]), math.radians(pr["alpha"])
            _printed(q, pr["a"])
            A, B = P2(0, 0), P2(s, 0)
            D = P2(s * math.cos(al), s * math.sin(al))
            base = [A, B, add(B, D), D]
            O = tuple((x + y) / 2 for x, y in zip(A, add(B, D)))
        else:
            b1, b2 = _f(pr["b1"]), _f(pr["b2"])
            _printed(q, pr["b1"]); _printed(q, pr["b2"])
            c = (b1 + b2) / 2
            x = (b2 - b1) / 2
            ht = math.sqrt(c * c - x * x)
            base = [P2(0, 0), P2(b2, 0), P2(x + b1, ht), P2(x, ht)]
            O = P2(b2 / 2, ht / 2)
        n = len(base)
        # O рівновіддалена від усіх сторін – центр вписаного кола
        rs = [dist_line(O, base[k], base[(k + 1) % n]) for k in range(n)]
        assert max(rs) - min(rs) < 1e-9
        S = up(O, a["h"])
        for k in range(n):
            far = base[(k + 2) % n]
            assert eq(dihedral(base[k], base[(k + 1) % n], S, far), phi), (i, br, k)
        assert eq(a["So"], area(*base)) and eq(a["r"], rs[0])
        assert eq(a["Sb"], pyr_lateral(base, S))


def test_pyr_perp_math():
    for i in range(N):
        q = _build("pyr_perp", i)
        a, pr = {k: _f(v) for k, v in _a(q).items()}, q.params
        if pr["branch"] == "square":
            s, h = _f(pr["a"]), _f(pr["h"])
            _printed(q, pr["a"]); _printed(q, pr["h"])
            A, B, C, D = P2(0, 0), P2(s, 0), P2(s, s), P2(0, s)
            M = up(B, h)
            assert eq(a["s1"], area(M, A, B)) and eq(a["ma"], dist(M, A))
            assert eq(a["s2"], area(M, A, D))
            assert eq(a["Sp"], pyr_lateral([A, B, C, D], M) + area(A, B, C, D))
        else:
            s, b = _f(pr["a"]), _f(pr["b"])
            _printed(q, pr["a"]); _printed(q, pr["b"])
            A, B, C, D = P2(0, 0), P2(s, 0), P2(s, b), P2(0, b)
            M = up(B, a["h"])
            assert eq(dihedral(A, D, M, B), pr["phi"])
            assert eq(a["ma"], dist(M, A)) and eq(a["mc"], dist(M, C))
            assert eq(a["Sb"], pyr_lateral([A, B, C, D], M))


def test_pyr_hex_math():
    for i in range(N):
        q = _build("pyr_hex", i)
        a, pr = {k: _f(v) for k, v in _a(q).items()}, q.params
        if pr["branch"] == "ad":
            s = _f(pr["a"])
            _printed(q, pr["a"]); _printed(q, pr["d"])
            base, S = _regular_pyr(6, s, a["h"])
            K = tuple((x + y) / 2 for x, y in zip(base[0], base[1]))
            assert eq(dist(S, K), _f(pr["d"]))
            assert eq(a["Sb"], pyr_lateral(base, S)) and eq(a["r"], dist(P2(0, 0), K))
            assert eq(a["Sp"], pyr_lateral(base, S) + area(*base))
        else:
            _printed(q, pr["b"])
            base, S = _regular_pyr(6, a["a"], a["h"])
            A, D = base[0], base[3]
            K = tuple((x + y) / 2 for x, y in zip(base[0], base[1]))
            assert eq(dist(S, A), _f(pr["b"]))
            assert eq(line_plane(S, A, base[0], base[1], base[2]), pr["phi"])
            assert eq(a["sd"], area(S, A, D)) and eq(a["d"], dist(S, K))


# =======================================================================
#  БАНК, СЛОТИ, ПЕРЕВИДАННЯ
# =======================================================================

def test_bank_matches_yaml_and_slots():
    data = yaml.safe_load(pathlib.Path("tests.yaml").read_text(encoding="utf-8"))
    entry = next(t for t in data if t["key"] == TEST_KEY)
    assert entry["bank"] == BANK
    assert entry["question_count"] == len(BANK) == 12
    assert entry["points_per_question"] == 1
    assert entry["timed"] is False                       # таймер вимкнено (рішення викладача)
    assert SLOTS == EXPECTED_SLOTS


def test_slot_candidates_do_not_overlap_anything():
    assert len(ALL) == len(set(ALL))
    for key in ALL:
        assert key in engine.TEMPLATES
    for key in DIRECT:
        assert key not in SLOTS and key in BANK


def test_every_paper_has_two_interactive_figures():
    for i in range(30):
        pickable = sum(1 for key in BANK
                       if (q := _build(key, i)).svg and "uc-dot" in q.svg and "data-ins" in q.svg)
        assert pickable == 2, (i, pickable)


def test_every_task_has_a_figure():
    for key in BANK:
        for i in range(10):
            assert _build(key, i).svg, key


def test_choice_is_reproducible_for_the_same_attempt():
    for key in SLOTS:
        for i in range(12):
            q1, q2 = _build(key, i), _build(key, i)
            assert q1.params["shape"] == q2.params["shape"] and q1.statement == q2.statement


def test_reissue_keeps_the_task_and_changes_only_the_numbers():
    same = 0
    for key in BANK:
        for i in range(15):
            base = _build(key, i).params.get("shape", key)
            for re_no in (1, 2):
                assert _build(key, i, reissue=re_no).params.get("shape", key) == base
            if _build(key, i).statement == _build(key, i, reissue=1).statement:
                same += 1
    assert same <= 12, same


def test_second_attempt_rerolls_the_slotted_tasks():
    changed = sum(1 for key in SLOTS for i in range(20)
                  if _build(key, i).params["shape"] != _build(key, i, attempt=2).params["shape"])
    assert changed >= 18, changed


def test_every_candidate_really_shows_up():
    runs = 200
    for key, shapes in SLOTS.items():
        seen = [_build(key, i).params["shape"] for i in range(runs)]
        for shape in shapes:
            assert seen.count(shape) > runs / len(shapes) * 0.6, (key, shape)


# =======================================================================
#  ОЦІНЮВАННЯ, CARRY, БЕЗПЛАТНІ БАЛИ
# =======================================================================

def test_all_grade_full_on_correct_answers():
    for key in BANK:
        for i in range(40):
            q = _build(key, i)
            r = engine.grade(q, {p.key: str(p.answer) for p in q.parts})
            assert r["score"] == r["max"] == q.max_score, (key, i, r)


def test_roots_typed_with_the_root_sign_are_accepted():
    """6√3 – так пишуть з телефонної клавіатури."""
    hits = 0
    for key in ALL:
        for i in range(10):
            q = engine.build(key, SECRET, f"учень|{i}", TEST_KEY, 1, 0)
            sub = {}
            for p in q.parts:
                text = str(p.answer)
                m = re.fullmatch(r"(\d+)\*sqrt\((\d+)\)", text)
                if m:
                    text = f"{m[1]}√{m[2]}"
                    hits += 1
                sub[p.key] = text
            assert engine.grade(q, sub)["score"] == q.max_score, (key, i, sub)
    assert hits > 50


def test_garbage_gets_zero():
    for key in BANK:
        for i in range(12):
            q = _build(key, i)
            assert engine.grade(q, {p.key: "123456" for p in q.parts})["score"] == 0.0, key


def test_every_task_shows_the_solution_path():
    for key in BANK:
        for i in range(20):
            assert len(_build(key, i).parts) >= 3, key


def test_carry_prism_quad_total_follows_own_lateral():
    for i in range(30):
        q = _build("prism_quad", i)
        if q.params["branch"] == "Dphi":
            continue
        a = _a(q)
        sub = {p.key: str(p.answer) for p in q.parts}
        own = a["Sb"] + 7
        sub["Sb"], sub["Sp"] = str(own), str(own + (a["Sp"] - a["Sb"]))
        d = {x["part"]: x for x in engine.grade(q, sub)["parts"]}
        assert d["Sb"]["score"] == 0 and d["Sp"]["score"] == 1 and d["Sp"]["carried"], (i, d)


def test_carry_pyr_tri_height_follows_own_radius():
    hits = 0
    for i in range(60):
        q = _build("pyr_tri", i)
        if q.params["branch"] != "aphi" or q.params["phi"] == 45:
            continue
        a = _a(q)
        tg = sp.tan(sp.rad(q.params["phi"]))
        own_r = a["r"] * 2                      # студент узяв радіус описаного кола
        sub = {p.key: str(p.answer) for p in q.parts}
        sub["r"], sub["h"] = str(own_r), str(sp.simplify(own_r * tg))
        d = {x["part"]: x for x in engine.grade(q, sub)["parts"]}
        assert d["r"]["score"] == 0 and d["h"]["score"] == 1 and d["h"]["carried"], (i, d)
        hits += 1
    assert hits >= 5


def test_carry_box_rect_follows_own_base_diagonal():
    for i in range(30):
        q = _build("box_rect", i)
        if q.params["branch"] != "abc":
            continue
        a, c = _a(q), q.params["c"]
        own = a["ac"] + 1
        sub = {p.key: str(p.answer) for p in q.parts}
        sub.update(ac=str(own), ac1=str(sp.sqrt(own ** 2 + c ** 2)), Sd=str(own * c))
        d = {x["part"]: x for x in engine.grade(q, sub)["parts"]}
        assert d["ac"]["score"] == 0 and d["ac1"]["score"] == 1 and d["Sd"]["score"] == 1, d


def test_carry_does_not_reward_constant_input():
    for key in BANK:
        for i in range(12):
            q = _build(key, i)
            for guess in ("1", "2", "3", "6", "12"):
                r = engine.grade(q, {p.key: guess for p in q.parts})
                for d in r["parts"]:
                    if d.get("carried"):
                        assert d["score"] == 0.0, (key, i, guess, d)


# =======================================================================
#  УМОВИ, ЧАС, БЕЗПЛАТНІ БАЛИ
# =======================================================================

_BAD_NEWLINE = re.compile(r"\\n(?![a-zA-Z])")


def test_statements_katex_hygiene():
    for key in BANK:
        for i in range(15):
            q = _build(key, i)
            assert not _BAD_NEWLINE.search(q.statement), (key, i)
            assert "—" not in q.statement, (key, i)          # довгого тире немає
            assert "- -" not in q.statement and "+ -" not in q.statement
            for chunk in re.findall(r"\$([^$]+)\$", q.statement):
                assert not re.search(r"[а-яіїєґА-ЯІЇЄҐ]", chunk), (key, chunk)
            for p in q.parts:
                for chunk in re.findall(r"\$([^$]+)\$", p.label):
                    assert not re.search(r"[а-яіїєґА-ЯІЇЄҐ]", chunk), (key, chunk)


def test_eight_minutes_per_task():
    """Норма часу шаблонів. Таймер у тесті вимкнено, але норма лишається:
    її видно в журналі, і вона знадобиться, якщо таймер повернуть."""
    for key in BANK:
        for i in range(10):
            assert _build(key, i).seconds == 480, key
    assert sum(_build(key, 0).seconds for key in BANK) == 96 * 60


def test_many_variants_per_position():
    for key in BANK:
        answers = {tuple(str(p.answer) for p in _build(key, i).parts) for i in range(60)}
        floor = 25 if key in ("pyr_elements", "box_angles") else 30
        assert len(answers) >= floor, (key, len(answers))


def test_single_number_guess_is_weak():
    for guess in ("0", "1", "2", "3", "4", "5", "6", "12", "sqrt(3)", "2sqrt(3)", "60", "30"):
        total = 0.0
        for key in BANK:
            for i in range(10):
                q = _build(key, i)
                total += engine.grade(q, {p.key: guess for p in q.parts})["score"] / q.max_score
        assert total / 10 < 1.2, (guess, round(total / 10, 2))


def _numbers(statement):
    lines = [re.sub(r"^\d\)", "", ln) for ln in statement.split("\n") if not ln.startswith("(")]
    return [int(t) for t in re.findall(r"(?<![_\d])\d+", "\n".join(lines))]


def test_copying_a_printed_number_is_weak():
    for pick in (0, -1):
        total = 0.0
        for key in BANK:
            for i in range(15):
                q = _build(key, i)
                nums = _numbers(q.statement)
                guess = str(nums[pick]) if nums else "1"
                total += engine.grade(q, {p.key: guess for p in q.parts})["score"] / q.max_score
        assert total / 15 < 1.0, (pick, round(total / 15, 2))


@pytest.mark.parametrize("key", ALL)
def test_answers_are_enterable(key):
    for i in range(10):
        q = engine.build(key, SECRET, f"учень|{i}", TEST_KEY, 1, 0)
        for part in q.parts:
            engine.parse_answer(str(part.answer), part.kind)
