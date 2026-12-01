"""Тематичне оцінювання за §1 п.1–4 «Математики 11» Мерзляка: показникова
функція, рівняння й нерівності, логарифм і його властивості.

Тут:
  * НЕЗАЛЕЖНА математика: еталони перевіряються з НАДРУКОВАНОЇ умови
    (texmath перекладає її LaTeX у sympy), а не з параметрів, з яких шаблон
    рахував відповідь. Розв'язки нерівностей звіряються з самою нерівністю
    на сітці точок і точно – на кінцях проміжків; номери графіків – з
    рисунком (через яку точку проходить крива свого кольору);
  * поведінка мішаного банку: дев'ять гарантованих позицій + три слоти,
    два клікабельні рисунки в кожній роботі;
  * захист вигляду відповіді: логарифм у полях «обчисліть» відхиляється, а
    наближене десяткове там, де корінь – логарифм, теж;
  * перенесення помилки й аудит «безплатних» балів.
"""

import math
import pathlib
import re
from fractions import Fraction

import pytest
import sympy as sp
import yaml

import engine
from app.bank.explog_thematic import SLOTS
from app.config import SECRET
from texmath import A, C, X, holds, relation, tex

TEST_KEY = "explog_thematic"

DIRECT = ["ex_graphs", "ex_properties", "ee_simple", "ee_factor", "ei_simple",
          "ei_substitution", "lg_definition", "lg_identity", "lg_properties"]
BANK = ["ex_graphs", "ex_properties", "ee_simple", "ee_factor", "el_eq_algebraic",
        "ei_simple", "el_ineq_more", "ei_substitution", "lg_definition",
        "lg_identity", "lg_properties", "el_log_applied"]
EXPECTED_SLOTS = {
    "el_eq_algebraic": ("ee_quadratic", "ee_homogeneous"),
    "el_ineq_more": ("ei_quadratic_exp", "ei_domain"),
    "el_log_applied": ("lg_exp_equation", "lg_find_x"),
}
ALL = DIRECT + [s for shapes in EXPECTED_SLOTS.values() for s in shapes]

_BAD_NEWLINE = re.compile(r"\\n(?![a-zA-Z])")


def _build(key, i, attempt=1, reissue=0):
    return engine.build(key, SECRET, f"учень|{i}", TEST_KEY, attempt, reissue)


def _a(q):
    return {p.key: p.answer for p in q.parts}


def _shape(key, i):
    return _build(key, i).params.get("shape", key)


def _line(q, n):
    """Математика рядка «n) …» умови."""
    for line in q.statement.split("\n"):
        if line.startswith(f"{n})"):
            return re.findall(r"\$([^$]+)\$", line)
    raise AssertionError((q.key, n, q.statement))


def _first_math(q):
    return re.findall(r"\$([^$]+)\$", q.statement.split("\n")[0])


def _same_value(u, v) -> bool:
    return abs(float(sp.N(u, 30)) - float(sp.N(v, 30))) < 1e-9


# Точки сітки (2k+1)/24: жоден кінець проміжку (знаменник ділить 12) на них
# не потрапляє, тож порівняння в них не впирається в рівність.
_GRID = [Fraction(2 * k + 1, 24) for k in range(-240, 240)]


def _check_set_against(answer, member):
    """Множина-еталон збігається з {x : member(x)} на сітці й на кінцях."""
    s = engine.as_set(answer)
    for xv in _GRID:
        inside = bool(s.contains(sp.Rational(xv.numerator, xv.denominator)))
        assert inside == member(sp.Rational(xv.numerator, xv.denominator)), (answer, xv)
    for lo, hi, _lo_open, _hi_open in engine._set_parts(s):
        for e in (lo, hi):
            if e.is_finite:
                assert bool(s.contains(e)) == member(e, exact=True), (answer, e)


def _ineq_member(lhs, op, rhs):
    def member(xv, exact=False):
        if exact:
            diff = sp.simplify((lhs - rhs).subs(X, xv))
            if diff == 0:
                return op in ("<=", ">=")
            return holds(lhs, op, rhs, xv)
        return holds(lhs, op, rhs, xv)
    return member


# =======================================================================
#  П.1. ПОКАЗНИКОВА ФУНКЦІЯ
# =======================================================================

def _curves_from_svg(svg):
    """{номер: значення кривої при x = 1 (зростаюча) чи x = -1 (спадна)}.

    Читаємо САМ РИСУНОК: номерок має колір, крива того ж кольору – ламана
    в пікселях (25 px на одиницю, початок у (160; 160)).
    """
    badges = dict(re.findall(r'data-ins="(\d)"><circle[^>]*stroke="(#[0-9a-f]+)"', svg))
    out = {}
    for num, color in badges.items():
        pts = []
        for run in re.findall(rf'<polyline points="([^"]+)" fill="none" stroke="{color}"', svg):
            pts += [tuple(map(float, p.split(","))) for p in run.split()]
        at = {}
        for xv in (1, -1):
            px = 160 + 25 * xv
            near = min(pts, key=lambda p: abs(p[0] - px))
            assert abs(near[0] - px) < 1.0
            at[xv] = (160 - near[1]) / 25
        out[int(num)] = at
    return out


def test_graphs_match_the_picture():
    for i in range(60):
        q = _build("ex_graphs", i)
        curves = _curves_from_svg(q.svg)
        assert sorted(curves) == [1, 2, 3, 4]
        a = _a(q)
        for n, key in ((1, "g1"), (2, "g2")):
            formula = _line(q, n)[0].split("=", 1)[1]
            f = tex(formula)
            hits = [num for num, at in curves.items()
                    if abs(at[1] - float(f.subs(X, 1))) < 0.06
                    and abs(at[-1] - float(f.subs(X, -1))) < 0.06]
            assert hits == [int(a[key])], (i, formula, hits, a[key])
        # 3) за властивостями: монотонність і знак значень – з рисунка
        line3 = next(l for l in q.statement.split("\n") if l.startswith("3)"))
        rising = "зростає" in line3
        positive = "додатних" in line3
        hits = [num for num, at in curves.items()
                if (at[1] > at[-1]) == rising and (at[1] > 0) == positive]
        assert hits == [int(a["g3"])], (i, line3, hits)


def test_graphs_need_only_monotonicity_and_sign():
    """Чотири криві мають ту саму основу: розрізняють їх лише зростання чи
    спадання й знак значень, а не крутизна. Голе a^x у формулах не дається."""
    for i in range(40):
        q = _build("ex_graphs", i)
        curves = _curves_from_svg(q.svg)
        kinds = {((at[1] > at[-1]), at[1] > 0) for at in curves.values()}
        assert len(kinds) == 4
        mags = {round(max(abs(at[1]), abs(at[-1])), 1) for at in curves.values()}
        assert len(mags) == 1, mags
        for n in (1, 2):
            formula = _line(q, n)[0].split("=", 1)[1].strip()
            assert formula not in ("2^{x}", "3^{x}"), formula


def test_properties_math():
    """Усе питання – про одну функцію: її значення на картках і відрізку."""
    for i in range(60):
        q = _build("ex_properties", i)
        a = _a(q)
        f = tex(_first_math(q)[0].split("=", 1)[1])
        # 1) картки за зростанням
        chips = re.findall(r'data-ins="(\d)"[^>]*><span class="chip-n">\d</span>'
                           r'<span>\$([^$]+)\$</span>', q.svg)
        assert len(chips) == 3
        order = sorted(chips, key=lambda c: float(tex(c[1])))
        assert int(a["order"]) == int("".join(n for n, _ in order)), (i, chips)
        # картки – справді значення цієї функції: основа та сама
        for _, chip in chips:
            if chip != "1":
                assert chip.startswith(_first_math(q)[0].split("=", 1)[1].strip()[:-4]), chip
        # 2–3) найбільше й найменше на відрізку: перебір по сітці відрізка
        m, n = map(int, re.findall(r"-?\d+", _line(q, 2)[0]))
        grid = [f.subs(X, sp.Rational(m) + sp.Rational(k, 8) * (n - m)) for k in range(9)]
        assert _same_value(a["max"], max(grid, key=float)), (i, m, n)
        assert _same_value(a["min"], min(grid, key=float)), (i, m, n)


# =======================================================================
#  П.2. ПОКАЗНИКОВІ РІВНЯННЯ
# =======================================================================

def _exp_roots(rel):
    """Корені рівняння L = R, де обидві частини – добутки степенів:
    логарифмуємо й розв'язуємо поліном від x."""
    lhs, op, rhs = rel
    assert op == "="
    eq = sp.expand_log(sp.log(lhs) - sp.log(rhs), force=True)
    return sorted(sp.solve(eq, X), key=float)


def _same_roots(got, want) -> bool:
    return len(got) == len(want) and all(_same_value(g, w) for g, w in zip(got, want))


def test_ee_simple_math():
    """Одне рівняння: показники після зведення до основи p і корінь."""
    for i in range(80):
        q = _build("ee_simple", i)
        a = _a(q)
        maths = _first_math(q)
        lhs, op, rhs = relation(maths[0])
        p = int(maths[1])
        for side, key in ((lhs, "left"), (rhs, "right")):
            gap = sp.expand_log(sp.log(side), force=True) - a[key] * sp.log(p)
            assert sp.simplify(gap) == 0, (i, maths[0], key, a[key])
        assert _same_roots(_exp_roots((lhs, op, rhs)), [a["x"]]), (i, maths[0])


def test_ee_simple_both_sides_need_converting():
    """Жодна частина не записана одразу з основою p: інакше її показник –
    переписування умови."""
    for i in range(60):
        q = _build("ee_simple", i)
        maths = _first_math(q)
        left = maths[0].split("=")[0].strip()
        assert not left.startswith(f"{maths[1]}^"), maths[0]


def test_carry_ee_simple_root_follows_own_exponents():
    for i in range(30):
        q = _build("ee_simple", i)
        a = _a(q)
        wrong_right = a["right"] + 1
        diff = sp.expand(a["left"] - wrong_right)
        if sp.degree(diff, X) != 1:
            continue
        own_root = sp.solve(diff, X)[0]
        if own_root == a["x"]:
            continue
        r = engine.grade(q, {"left": str(a["left"]), "right": str(wrong_right),
                             "x": str(own_root)})
        d = {x["part"]: x for x in r["parts"]}
        assert d["right"]["score"] == 0 and d["x"]["score"] == 1 and d["x"]["carried"], d
        # обидва показники вигадані – перенесення не рятує
        r = engine.grade(q, {"left": "x", "right": "0", "x": "0"})
        d = {x["part"]: x for x in r["parts"]}
        assert d["x"]["score"] == (1 if a["x"] == 0 else 0), d


def test_ee_factor_math():
    for i in range(60):
        q = _build("ee_factor", i)
        a = _a(q)
        maths = _first_math(q)
        lhs, _, rhs = relation(maths[0])
        factor = tex(maths[1])
        assert sp.simplify(lhs.subs(X, a["x"]) - rhs) == 0
        assert sp.simplify(lhs / factor - a["bracket"]) == 0, (i, maths)
        assert factor.subs(X, a["x"]) == a["power"]


def _quadratic_in_t(lhs, base):
    """A t^2 + B t + C, де t = base^x: відновлюємо з трьох значень лівої частини."""
    t = sp.Symbol("t")
    pts = [(tv, sp.nsimplify(lhs.subs(X, sp.log(tv, base)))) for tv in (1, 2, 3)]
    return sp.interpolate(pts, t), t


def _integer_zeros(expr):
    return [n for n in range(-8, 9) if sp.simplify(expr.subs(X, n)) == 0]


def test_ee_quadratic_math():
    for i in range(60):
        q = _build("ee_quadratic", i)
        a = _a(q)
        lhs, _, _ = relation(_first_math(q)[0])
        base = tex(_first_math(q)[1].split("=", 1)[1]).subs(X, 1)
        poly, t = _quadratic_in_t(lhs, base)
        assert sp.simplify(poly.subs(t, a["t_lo"])) == 0
        assert sp.simplify(poly.subs(t, a["t_hi"])) == 0 and a["t_lo"] < a["t_hi"]
        zeros = _integer_zeros(lhs)
        assert len(zeros) == a["count"] and sum(zeros) == a["sum"], (i, zeros)


def test_ee_homogeneous_math():
    for i in range(60):
        q = _build("ee_homogeneous", i)
        a = _a(q)
        maths = _first_math(q)
        lhs, _, _ = relation(maths[0])
        t_of_x = tex(maths[2].split("=", 1)[1])
        zeros = _integer_zeros(lhs)
        assert zeros == [a["x_lo"], a["x_hi"]], (i, zeros)
        assert {t_of_x.subs(X, z) for z in zeros} == {a["t_lo"], a["t_hi"]}
        # основа t менша за 1: більшому t відповідає менший x
        assert t_of_x.subs(X, a["x_lo"]) == a["t_hi"]


# =======================================================================
#  П.3. ПОКАЗНИКОВІ НЕРІВНОСТІ
# =======================================================================

def test_ei_simple_math():
    """Одна нерівність: показники при основі p, множина розв'язків – з самої
    нерівності на сітці й на кінцях, цілі на [-5; 5] – перебором."""
    for i in range(60):
        q = _build("ei_simple", i)
        a = _a(q)
        maths = _first_math(q)
        lhs, op, rhs = relation(maths[0])
        p = int(maths[1])
        for side, key in ((lhs, "left"), (rhs, "right")):
            gap = sp.expand_log(sp.log(side), force=True) - a[key] * sp.log(p)
            assert sp.simplify(gap) == 0, (i, maths[0], key, a[key])
        member = _ineq_member(lhs, op, rhs)
        _check_set_against(a["sol"], member)
        assert a["count"] == sum(1 for n in range(-5, 6) if member(n, exact=True)), i


def test_ei_simple_flips_sometimes_and_never_gives_p_for_free():
    """Пастка п.3 є: у частині робіт коефіцієнт при x після зведення від'ємний
    (основа була меншою за одиницю), і знак перевертається. Жодна частина не
    записана одразу з основою p."""
    flips = 0
    for i in range(60):
        q = _build("ei_simple", i)
        a = _a(q)
        maths = _first_math(q)
        assert not maths[0].startswith(f"{maths[1]}^"), maths[0]
        if sp.expand(a["left"] - a["right"]).coeff(X, 1) < 0:
            flips += 1
    assert 15 <= flips <= 45, flips


def test_carry_ei_simple_follows_own_exponents_and_set():
    for i in range(30):
        q = _build("ei_simple", i)
        a = _a(q)
        wrong_right = a["right"] - 2
        diff = sp.expand(a["left"] - wrong_right)
        if sp.degree(diff, X) != 1:
            continue
        op = q.params["op"]
        c = diff.coeff(X, 1)
        end = sp.solve(diff, X)[0]
        flip = {"<": ">", "<=": ">=", ">": "<", ">=": "<="}
        sol_op = op if c > 0 else flip[op]
        own = (f"x {sol_op} {end}")
        if engine.same_set(own, a["sol"]):
            continue
        own_count = sum(1 for n in range(-5, 6)
                        if engine.as_set(own).contains(n) == sp.true)
        r = engine.grade(q, {"left": str(a["left"]), "right": str(wrong_right),
                             "sol": own, "count": str(own_count)})
        d = {x["part"]: x for x in r["parts"]}
        assert d["right"]["score"] == 0, d
        assert d["sol"]["score"] == 1 and d["sol"]["carried"], (i, own, d)
        assert d["count"]["score"] == 1, (i, d)
        # обидва показники вигадані – розв'язок звіряється з чесним еталоном
        r = engine.grade(q, {"left": "x", "right": "0", "sol": "(0; +oo)", "count": "5"})
        d = {x["part"]: x for x in r["parts"]}
        assert not d["sol"].get("carried"), d


def test_ei_quadratic_exp_math():
    for i in range(40):
        q = _build("ei_quadratic_exp", i)
        a = _a(q)
        rel = relation(_first_math(q)[0])
        member = _ineq_member(*rel)
        _check_set_against(a["sol"], member)
        assert a["count"] == sum(1 for n in range(-5, 6) if member(n, exact=True))


def test_ei_domain_math():
    for i in range(30):
        q = _build("ei_domain", i)
        a = _a(q)
        for n, key in ((1, "d1"), (2, "d2"), (3, "d3")):
            f = tex(_line(q, n)[0].split("=", 1)[1])

            def member(xv, exact=False, f=f):
                v = f.subs(X, xv)
                if not exact:
                    v = sp.N(v)
                return bool(v.is_real and v.is_finite)
            _check_set_against(a[key], member)


def test_ei_substitution_math():
    for i in range(40):
        q = _build("ei_substitution", i)
        a = _a(q)
        maths = _first_math(q)
        rel = relation(maths[0])
        _check_set_against(a["sol"], _ineq_member(*rel))
        base = tex(maths[1].split("=", 1)[1]).subs(X, 1)
        poly, t = _quadratic_in_t(rel[0], base)
        assert sp.simplify(poly.subs(t, a["t_lo"])) == 0
        assert sp.simplify(poly.subs(t, a["t_hi"])) == 0


def test_inequalities_flip_for_small_base_somewhere():
    """Пастка п.3 трапляється: є роботи, де «наївна» відповідь (без
    перевертання знака) хибна."""
    flips = 0
    for i in range(40):
        q = _build("ei_substitution", i)
        if sp.nsimplify(q.params["b"]) < 1:
            flips += 1
    assert flips >= 5, flips


# =======================================================================
#  П.4. ЛОГАРИФМ
# =======================================================================

def test_lg_definition_math():
    for i in range(60):
        q = _build("lg_definition", i)
        a = _a(q)
        logs = [m for m in _line(q, 1) if m != r"\qquad"]     # усі три в рядку 1)
        values = [tex(m) for m in logs]
        assert len(values) == 3, logs
        for v, key in zip(values, ("v1", "v2", "v3")):
            assert _same_value(v, a[key]), (i, logs, a)
        lhs, _, rhs = relation(_line(q, 4)[1])
        unknown = C if C in lhs.free_symbols else A
        sols = [s for s in sp.solve(sp.Eq(lhs, rhs), unknown) if s.is_positive]
        assert len(sols) == 1 and _same_value(sols[0], a["v4"]), (i, sols, a["v4"])


def test_lg_identity_math():
    for i in range(60):
        q = _build("lg_identity", i)
        a = _a(q)
        exprs = [m for m in _line(q, 1) if m != r"\qquad"]
        assert len(exprs) == 3
        for e, key in zip(exprs, ("v1", "v2", "v3")):
            assert _same_value(tex(e), a[key]), (i, e, a[key])
            assert sp.nsimplify(a[key]).is_rational


def test_lg_properties_math():
    for i in range(60):
        q = _build("lg_properties", i)
        a = _a(q)
        for n, key in ((1, "v1"), (2, "v2"), (3, "v3")):
            e = _line(q, n)[0]
            assert _same_value(tex(e), a[key]), (i, e, a[key])


def test_lg_exp_equation_math():
    for i in range(60):
        q = _build("lg_exp_equation", i)
        a = _a(q)
        for n, key in ((1, "x1"), (2, "x2")):
            lhs, _, rhs = relation(_line(q, n)[0])
            assert _same_value(lhs.subs(X, a[key]), rhs), (i, n)
            assert not sp.nsimplify(a[key]).is_rational      # корінь – справді логарифм
        lhs, _, rhs = relation(_line(q, 3)[0])
        root = sp.solve(sp.expand_log(sp.log(lhs) - sp.log(rhs), force=True), X)[0]
        assert math.floor(float(root)) == a["floor"], (i, root)


def test_lg_find_x_math():
    for i in range(60):
        q = _build("lg_find_x", i)
        a = _a(q)
        for n, key in ((1, "x1"), (2, "x2"), (3, "x3")):
            # log_b x = права частина; буквена основа a – будь-яка, беремо 7
            lhs, _, rhs = relation(_line(q, n)[0])
            gap = sp.N((lhs - rhs).subs(A, 7).subs(X, a[key]), 30)
            assert abs(float(gap)) < 1e-9, (i, n, a[key])


# =======================================================================
#  БАНК, СЛОТИ, ПЕРЕВИДАННЯ
# =======================================================================

def test_bank_matches_yaml_and_slots():
    data = yaml.safe_load(pathlib.Path("tests.yaml").read_text(encoding="utf-8"))
    entry = next(t for t in data if t["key"] == TEST_KEY)
    assert entry["bank"] == BANK
    assert entry["question_count"] == len(BANK) == 12
    assert entry["points_per_question"] == 1
    assert entry["restart_after_violations"] is None
    assert entry["timed"] is False            # таймер вимкнено (рішення викладача)
    assert SLOTS == EXPECTED_SLOTS


def test_slot_candidates_do_not_overlap_anything():
    assert len(ALL) == len(set(ALL)), sorted(ALL)
    for shape in ALL:
        assert shape in engine.TEMPLATES, shape
    for key in DIRECT:
        assert key not in SLOTS and key in BANK


def test_every_paper_has_two_interactive_figures():
    for i in range(30):
        pickable = 0
        for key in BANK:
            q = _build(key, i)
            if q.svg and "uc-dot" in q.svg and "data-ins" in q.svg:
                pickable += 1
        assert pickable == 2, (i, pickable)


def test_choice_is_reproducible_for_the_same_attempt():
    for key in SLOTS:
        for i in range(12):
            q1, q2 = _build(key, i), _build(key, i)
            assert q1.params["shape"] == q2.params["shape"]
            assert q1.statement == q2.statement


def test_reissue_keeps_the_task_and_changes_only_the_numbers():
    same_numbers = 0
    for key in BANK:
        for i in range(15):
            for re_no in (1, 2):
                assert _build(key, i).params.get("shape", key) == \
                    _build(key, i, reissue=re_no).params.get("shape", key)
            if _build(key, i).statement == _build(key, i, reissue=1).statement:
                same_numbers += 1
    assert same_numbers <= 12, same_numbers


def test_second_attempt_rerolls_the_slotted_tasks():
    changed = sum(1 for key in SLOTS for i in range(20)
                  if _shape(key, i) != _build(key, i, attempt=2).params["shape"])
    assert changed >= 18, changed


def test_every_candidate_really_shows_up():
    runs = 200
    for key, shapes in SLOTS.items():
        seen = [_shape(key, i) for i in range(runs)]
        for shape in shapes:
            assert seen.count(shape) > runs / len(shapes) * 0.6, (key, shape)


# =======================================================================
#  ОЦІНЮВАННЯ, ВИГЛЯД ВІДПОВІДІ, CARRY
# =======================================================================

def test_all_grade_full_on_correct_answers():
    for key in BANK:
        for i in range(40):
            q = _build(key, i)
            r = engine.grade(q, {p.key: str(p.answer) for p in q.parts})
            assert r["score"] == r["max"] == q.max_score, (key, i, r)


def test_garbage_gets_zero():
    for key in BANK:
        for i in range(12):
            q = _build(key, i)
            r = engine.grade(q, {p.key: ("(123; 456)" if p.kind == "interval" else "123456")
                                 for p in q.parts})
            assert r["score"] == 0.0, (key, i, r)


def test_every_task_shows_the_solution_path():
    for key in BANK:
        for i in range(20):
            q = _build(key, i)
            floor = 2 if q.params.get("shape") == "ei_quadratic_exp" else 3
            assert len(q.parts) >= floor, (key, i)


_PLAIN_LOG = ["lg_definition", "lg_identity", "lg_properties", "lg_find_x"]


def test_log_in_input_is_refused_where_the_task_is_to_compute():
    """«log_6(108) - log_6(3)» дорівнює еталону, але обчислити – це і є
    задача: такий ввід відхиляється з поясненням."""
    for key in _PLAIN_LOG:
        for i in range(10):
            q = _build(key, i)
            sub = {p.key: f"lg(10)*({p.answer})" for p in q.parts}
            r = engine.grade(q, sub)
            assert r["score"] == 0.0, (key, i, r)
            assert all("логарифм" in d.get("error", "") for d in r["parts"]), r


def test_log_root_must_stay_exact():
    for i in range(10):
        q = _build("lg_exp_equation", i)
        sub = {p.key: str(p.answer) for p in q.parts}
        # 8 знаків: у межах допуску рушія, тож відмова – саме через вигляд
        approx = dict(sub, x1=f"{float(_a(q)['x1']):.8f}")
        r = engine.grade(q, approx)
        d = next(d for d in r["parts"] if d["part"] == "x1")
        assert d["score"] == 0.0 and "логарифм" in d["error"], d
        p1 = next(p for p in q.parts if p.key == "x1")
        a1, b1 = q.params["a1"], q.params["b1"]
        for spelling in (f"log_{a1}({b1})", f"lg({b1})/lg({a1})", f"ln({b1})/ln({a1})"):
            assert engine.grade(q, dict(sub, x1=spelling))["score"] == q.max_score, spelling
        assert p1.kind == "expr"


def test_carry_ee_factor_follows_own_bracket():
    for i in range(20):
        q = _build("ee_factor", i)
        a = _a(q)
        own = a["bracket"] + 1
        power = sp.Rational(q.params["rhs"]) / own
        r = engine.grade(q, {"bracket": str(own), "power": str(power), "x": "999"})
        d = {x["part"]: x for x in r["parts"]}
        assert d["bracket"]["score"] == 0 and d["power"]["score"] == 1, (i, d)
        assert d["power"]["carried"]


def test_carry_quadratic_count_and_sum_follow_own_roots():
    for i in range(30):
        q = _build("ee_quadratic", i)
        a, base = _a(q), q.params["a"]
        # студент «загубив» від'ємність: обидва корені – степені основи
        own_lo, own_hi = sp.Rational(1, base), sp.Integer(base ** 2)
        if (own_lo, own_hi) == (a["t_lo"], a["t_hi"]):
            continue
        r = engine.grade(q, {"t_lo": str(own_lo), "t_hi": str(own_hi),
                             "count": "2", "sum": "1"})
        d = {x["part"]: x for x in r["parts"]}
        assert d["count"]["score"] == 1 and d["sum"]["score"] == 1, (i, d)


def test_carry_homogeneous_roots_follow_own_t():
    for i in range(30):
        q = _build("ee_homogeneous", i)
        a = _a(q)
        r_base = sp.Rational(q.params["p"], q.params["q"])
        own = sorted([r_base ** 3, r_base ** -2])
        if own == [a["t_lo"], a["t_hi"]]:
            continue
        r = engine.grade(q, {"t_lo": str(own[0]), "t_hi": str(own[1]),
                             "x_lo": "-2", "x_hi": "3"})
        d = {x["part"]: x for x in r["parts"]}
        assert d["x_lo"]["score"] == 1 and d["x_hi"]["score"] == 1, (i, d)


def test_carry_quadratic_exp_count_follows_own_set():
    """Типова помилка – не перевернув знак: ті самі корені, протилежна форма.
    Кількість цілих з такої відповіді зараховується; сталий проміжок без
    спільного кінця – ні."""
    for i in range(30):
        q = _build("ei_quadratic_exp", i)
        a = _a(q)
        r1, r2 = q.params["roots"]
        bounded = isinstance(engine.as_set(a["sol"]), sp.Interval)
        own = f"(-oo; {r1}) U ({r2}; +oo)" if bounded else f"({r1}; {r2})"
        own_count = sum(1 for n in range(-5, 6) if engine.as_set(own).contains(n) == sp.true)
        if own_count == a["count"]:
            continue
        r = engine.grade(q, {"sol": own, "count": str(own_count)})
        d = {x["part"]: x for x in r["parts"]}
        assert d["count"]["score"] == 1 and d["count"]["carried"], (i, own, d)
        far = "(-5; -4]" if r1 > -4 else "(4; 5]"
        r = engine.grade(q, {"sol": far, "count": "1"})
        d = {x["part"]: x for x in r["parts"]}
        assert not d["count"].get("carried"), (i, far, d)


def test_carry_substitution_set_follows_own_roots():
    for i in range(30):
        q = _build("ei_substitution", i)
        a = _a(q)
        b = sp.nsimplify(q.params["b"])
        own = (sp.Integer(-1), b ** 3) if b > 1 else (sp.Integer(-1), b ** -3)
        if own == (a["t_lo"], a["t_hi"]):
            continue
        op = q.params["op"]
        # t > 0 «з'їдає» від'ємний корінь: t між коренями -> t < b^{±3}
        x0 = 3 if b > 1 else -3
        if op in ("<", "<="):
            want = f"(-oo; {x0}{')' if op == '<' else ']'}" if b > 1 else \
                   f"{'(' if op == '<' else '['}{x0}; +oo)"
        else:
            want = f"{'(' if op == '>' else '['}{x0}; +oo)" if b > 1 else \
                   f"(-oo; {x0}{')' if op == '>' else ']'}"
        r = engine.grade(q, {"t_lo": str(own[0]), "t_hi": str(own[1]), "sol": want})
        d = {x["part"]: x for x in r["parts"]}
        assert d["sol"]["score"] == 1, (i, op, b, want, d)


def test_carry_does_not_reward_constant_input():
    for key in BANK:
        for i in range(10):
            q = _build(key, i)
            for guess, sguess in (("2", "(0; +oo)"), ("1", "(-oo; 1)")):
                r = engine.grade(q, {p.key: (sguess if p.kind == "interval" else guess)
                                     for p in q.parts})
                for d in r["parts"]:
                    if d.get("carried"):
                        assert d["score"] == 0.0, (key, i, guess, d)


# =======================================================================
#  УМОВИ, ЧАС, БЕЗПЛАТНІ БАЛИ
# =======================================================================

def test_statements_katex_hygiene():
    for key in BANK:
        for i in range(15):
            q = _build(key, i)
            assert "$" in q.statement, key
            assert not _BAD_NEWLINE.search(q.statement), (key, i)
            assert "- -" not in q.statement and "+ -" not in q.statement, (key, i)
            assert "+ 0" not in q.statement and "^{1x" not in q.statement, (key, i)
            assert "—" not in q.statement, (key, i)       # довгого тире немає
            for chunk in re.findall(r"\$([^$]+)\$", q.statement):
                assert not re.search(r"[а-яіїєґА-ЯІЇЄҐ]", chunk), (key, chunk)


def test_timings_calibrated():
    totals = [sum(_build(key, i).seconds for key in BANK) for i in range(40)]
    assert 2550 <= min(totals) and max(totals) <= 2650, (min(totals), max(totals))
    assert max(totals) - min(totals) <= 60


def test_many_variants_per_position():
    """Варіант – це умова разом із відповідями. У графіків відповіді – лише
    перестановка номерів (їх 24), тож для них рахуємо й саму умову."""
    for key in BANK:
        variants = set()
        answers = set()
        for i in range(60):
            q = _build(key, i)
            ans = tuple(str(p.answer) for p in q.parts)
            variants.add((q.statement, ans))
            answers.add(ans)
        assert len(variants) >= 40, (key, len(variants))
        assert len(answers) >= (18 if key == "ex_graphs" else 30), (key, len(answers))


def test_single_number_guess_is_weak():
    for guess in ("0", "1", "2", "3", "-1", "1/2"):
        for sguess in ("(0; +oo)", "(-oo; 0)", "(-oo; 2]"):
            total = 0.0
            for key in BANK:
                for i in range(10):
                    q = _build(key, i)
                    sub = {p.key: (sguess if p.kind == "interval" else guess) for p in q.parts}
                    total += engine.grade(q, sub)["score"] / q.max_score
            assert total / 10 < 1.6, (guess, sguess, round(total / 10, 2))


def _printed(statement):
    lines = []
    for line in statement.split("\n"):
        if line.startswith("("):
            continue
        lines.append(re.sub(r"\d\)", "", line))
    return [int(t) for t in re.findall(r"-?\d+", "\n".join(lines))]


def test_copying_a_printed_number_is_weak():
    for pick in (0, -1):
        total = 0.0
        for key in BANK:
            for i in range(15):
                q = _build(key, i)
                nums = _printed(q.statement)
                guess = str(nums[pick]) if nums else "1"
                total += engine.grade(q, {p.key: guess for p in q.parts})["score"] / q.max_score
        assert total / 15 < 0.9, (pick, round(total / 15, 2))


@pytest.mark.parametrize("key", ALL)
def test_answers_are_enterable(key):
    for i in range(10):
        q = engine.build(key, SECRET, f"учень|{i}", TEST_KEY, 1, 0)
        for part in q.parts:
            engine.parse_answer(str(part.answer), part.kind)
