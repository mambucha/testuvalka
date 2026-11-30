"""Рушій: відповідь-множина (Part.kind == "interval") і запис логарифма з
основою (log_2(8), lg(100)).

Обидва потрібні темі «показникові нерівності й логарифм» (explog_thematic):
розв'язок нерівності – проміжок, а корінь рівняння 6^x = 2 – log_6 2.
"""

import pytest
import sympy as sp

import engine
from engine import BadInput, Part, Question, parse_answer, parse_set, same_set, set_text

oo = sp.oo


# --------------------------------------------------------------------------
# Множини
# --------------------------------------------------------------------------

@pytest.mark.parametrize("raw, expected", [
    ("(-oo; 2]", sp.Interval(-oo, 2)),
    ("[1;3)", sp.Interval.Ropen(1, 3)),
    ("(-∞; -1) ∪ (1; +∞)", sp.Union(sp.Interval.open(-oo, -1), sp.Interval.open(1, oo))),
    ("(-oo;-1) U (1;+oo)", sp.Union(sp.Interval.open(-oo, -1), sp.Interval.open(1, oo))),
    ("x<-1 або x>1", sp.Union(sp.Interval.open(-oo, -1), sp.Interval.open(1, oo))),
    ("x < 2", sp.Interval.open(-oo, 2)),
    ("x>=-1/3", sp.Interval(sp.Rational(-1, 3), oo)),
    ("x ≤ 4", sp.Interval(-oo, 4)),
    ("-1<x<=3", sp.Interval.Lopen(-1, 3)),
    ("3 > x > -1", sp.Interval.open(-1, 3)),
    ("2 > x", sp.Interval.open(-oo, 2)),
    ("R", sp.Interval(-oo, oo)),
    ("∅", sp.S.EmptySet),
    ("немає розв'язків", sp.S.EmptySet),
    ("(0,5; 2)", sp.Interval.open(sp.Rational(1, 2), 2)),      # десяткова кома
    ("(0; 5)", sp.Interval.open(0, 5)),
    ("(0,5)", sp.Interval.open(0, 5)),                          # кома-роздільник
    ("[-oo; 2]", sp.Interval(-oo, 2)),                          # дужку біля ∞ не прискіпуємо
    ("(-inf; 4,5)", sp.Interval.open(-oo, sp.Rational(9, 2))),
    ("(−∞; 2)", sp.Interval.open(-oo, 2)),                      # юнікодний мінус
    ("(-oo;1]U[1;+oo)", sp.Interval(-oo, oo)),
])
def test_parse_set_accepts_school_notation(raw, expected):
    assert parse_set(raw) == expected


@pytest.mark.parametrize("raw", [
    "", "abc", "(2; 1)", "(1; 2; 3)", "(-oo; 2", "x < y", "(+oo; 2)", "2",
    "(" + "1;2)U(" * 10 + "3;4)",
])
def test_parse_set_rejects_garbage(raw):
    with pytest.raises(BadInput):
        parse_set(raw)


def test_set_text_round_trips():
    for s in (sp.Interval(-oo, 2), sp.Interval.Ropen(sp.Rational(-1, 3), 4),
              sp.Union(sp.Interval.open(-oo, -1), sp.Interval.open(1, oo)),
              sp.Interval(-oo, oo), sp.S.EmptySet, sp.FiniteSet(2)):
        assert parse_set(set_text(s)) == s, s
    assert set_text(sp.Interval(-oo, 2)) == "(-∞; 2]"
    assert set_text(sp.Union(sp.Interval.open(-oo, 0), sp.Interval.open(0, oo))) \
        == "(-∞; 0) ∪ (0; +∞)"


def test_same_set_is_about_the_set_not_the_spelling():
    assert same_set("(-oo; 2]", "x<=2")
    assert same_set("(-oo; 1/2)", "(-oo; 0,5)")
    assert same_set("(-1; 1) U (1; 3)", "(-1;3) U (1;1)") is False   # (1;1) – сміття
    assert not same_set("(-1; 1)", "[-1; 1]")
    assert not same_set("(-oo; 2)", "(-oo; 3)")
    assert same_set("(log_2(5); +oo)", "(log(5)/log(2); +oo)")


def _set_question(answer="(-∞; 2]"):
    return Question(key="t", statement="", parts=[
        Part("s", "розв'язок", answer, kind="interval")])


@pytest.mark.parametrize("raw", ["(-oo; 2]", "x <= 2", "(-∞;2]", "[-oo; 2]", "2 >= x"])
def test_grade_accepts_any_spelling_of_the_right_set(raw):
    assert engine.grade(_set_question(), {"s": raw})["score"] == 1.0


@pytest.mark.parametrize("raw", ["(-oo; 2)", "[2; +oo)", "x >= 2", "(-oo; 3]"])
def test_grade_rejects_a_different_set(raw):
    r = engine.grade(_set_question(), {"s": raw})
    assert r["score"] == 0.0 and "error" not in r["parts"][0]


def test_grade_reports_unparsable_set():
    r = engine.grade(_set_question(), {"s": "біля двійки"})
    assert r["score"] == 0.0 and r["parts"][0]["error"]


def test_number_and_expr_kinds_are_untouched():
    """Старі тести не помічають нового: кома – десяткова, log – натуральний."""
    assert parse_answer("2,5") == sp.Rational(5, 2) or float(parse_answer("2,5")) == 2.5
    assert parse_answer("log(e^2)", "expr") == 2
    assert parse_answer("ln(e)", "expr") == 1


# --------------------------------------------------------------------------
# log_b(x) і lg(x)
# --------------------------------------------------------------------------

@pytest.mark.parametrize("raw, value", [
    ("log_2(8)", 3), ("log_2 8", 3), ("log_(1/3)(81)", -4), ("log_{0,2}(25)", -2),
    ("lg(1000)", 3), ("lg 0,01", -2), ("lg100", 2), ("2log_3(9)+1", 5),
    ("log_2(log_2(16))", 2), ("log_4(8)", sp.Rational(3, 2)),
    ("log_(sqrt(3))(9)", 4),
])
def test_log_with_base(raw, value):
    for kind in ("number", "expr"):
        got = parse_answer(raw, kind)
        assert abs(float(got) - float(value)) < 1e-9, (raw, kind, got)


def test_log_answer_compares_exactly():
    got = parse_answer("log_6(2)", "expr")
    assert engine.equal(got, sp.log(2) / sp.log(6))
    assert engine.equal(parse_answer("(log_4(9)+5)/2", "expr"),
                        (sp.log(9) / sp.log(4) + 5) / 2)


@pytest.mark.parametrize("raw", ["log_28", "log_(2)", "log_", "lg"])
def test_log_without_argument_is_explained(raw):
    with pytest.raises(BadInput):
        parse_answer(raw, "number")
