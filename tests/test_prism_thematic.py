"""Тематичне оцінювання за §4 п.16 «Математики 11» Мерзляка: лише призма.

Тут:
  * НЕЗАЛЕЖНА математика нових шаблонів (app/bank/prism.py): тест будує
    призму В КООРДИНАТАХ за даними умови й еталонами та звіряє відстані,
    площі граней і перерізів (векторним добутком), кути між прямою й
    площиною, двогранні кути. Дані умови звіряються з НАДРУКОВАНИМ текстом.
    Шаблони, позичені з polyhedra.py, перевіряє test_polyhedra_thematic;
  * номери кутів на клікабельних рисунках: дуга з номером-відповіддю дає
    потрібний кут, жодна інша – ні (на «неправильних» розмірах моделі);
  * банк, перевидання, норма часу (8 хвилин на задачу; таймер вимкнено);
  * перенесення помилки й аудит «безплатних» балів.
"""

import math
import pathlib
import re

import pytest
import sympy as sp
import yaml

import engine
from app.config import SECRET
from test_polyhedra_thematic import (P2, _a, _f, _printed, add, angle_at, area, dihedral, dist,
                                     dist_line, dot, eq, lateral, line_plane, prism_pts, regular,
                                     sub, up)

TEST_KEY = "prism_thematic"

BANK = ["prism_quad", "prism_tri", "prism_hex", "prism_reverse", "prism_right",
        "prism_triangle", "prism_rhombus", "prism_diag_section", "prism_angles",
        "prism_section", "prism_tri_angles", "prism_inclined"]
NEW = ["prism_inclined", "prism_diag_section", "prism_reverse", "prism_triangle",
       "prism_rhombus", "prism_angles", "prism_tri_angles"]
INTERACTIVE = ("prism_angles", "prism_tri_angles")
N = 60   # зразків на шаблон у математичних тестах

R3 = math.sqrt(3)


def _build(key, i, attempt=1, reissue=0):
    return engine.build(key, SECRET, f"учень|{i}", TEST_KEY, attempt, reissue)


def _fa(q):
    return {k: _f(v) for k, v in _a(q).items()}


def mid(p, q):
    return tuple((x + y) / 2 for x, y in zip(p, q))


def _deg_printed(q, phi):
    assert f"${phi}^{{\\circ}}$" in q.statement, (q.key, phi)


# =======================================================================
#  НОВІ ШАБЛОНИ: МАТЕМАТИКА В КООРДИНАТАХ
# =======================================================================

def test_prism_inclined_math():
    seen = set()
    for i in range(N):
        q = _build("prism_inclined", i)
        a, pr = _fa(q), q.params
        seen.add(pr["branch"])
        s, phi = _f(pr["a"]), pr["phi"]
        _printed(q, pr["a"]); _deg_printed(q, phi)
        if pr["branch"] == "quad":
            base = [P2(0, 0), P2(s, 0), P2(s, s), P2(0, s)]
        else:
            base = [P2(0, 0), P2(s, 0), P2(s / 2, s * R3 / 2)]
        O = tuple(sum(c) / len(base) for c in zip(*base))       # центр основи
        A1 = up(O, a["h"])                                       # A1 проектується в O
        top = [add(p, sub(A1, base[0])) for p in base]
        A, B = base[0], base[1]
        assert eq(line_plane(A, A1, *base[:3]), phi)             # кут ребра з основою
        assert eq(a["l"], dist(A, A1))
        assert eq(a["ak"], dist_line(A1, A, B))                  # висота грані до AB
        assert eq(a["ak"], dist(A1, mid(A, B)))                  # і її основа – середина AB
        assert eq(a["S"], area(A, B, top[1], top[0]))
        assert dist(A, A1) > a["h"]                              # призма справді похила
    assert seen == {"quad", "tri"}


def test_prism_diag_section_math():
    seen = set()
    for i in range(N):
        q = _build("prism_diag_section", i)
        a, pr = _fa(q), q.params
        br = pr["branch"]
        seen.add(br)
        if br == "rhombus":
            h = _f(pr["h"])
            for k in ("h", "S1", "S2"):
                _printed(q, pr[k])
            A, B, C, D = P2(-a["ac"] / 2, 0), P2(0, -a["bd"] / 2), P2(a["ac"] / 2, 0), P2(0, a["bd"] / 2)
            base, top = prism_pts([A, B, C, D], h)
            assert eq(area(A, C, top[2], top[0]), _f(pr["S1"]))
            assert eq(area(B, D, top[3], top[1]), _f(pr["S2"]))
            assert eq(a["s"], dist(A, B)) and eq(dist(A, B), dist(B, C))
            assert eq(a["Sb"], lateral(base, top))
        elif br == "hex":
            _printed(q, pr["a"]); _printed(q, pr["Sd"])
            base, top = prism_pts(regular(6, _f(pr["a"])), a["h"])
            A, C, D = base[0], base[2], base[3]
            assert eq(area(A, D, top[3], top[0]), _f(pr["Sd"]))
            assert eq(a["ad"], dist(A, D))
            assert eq(a["Sc"], area(A, C, top[2], top[0]))
            assert eq(a["Sb"], lateral(base, top))
        else:
            _printed(q, pr["h"]); _printed(q, pr["Sd"])
            s = a["a"]
            base, top = prism_pts([P2(0, 0), P2(s, 0), P2(s, s), P2(0, s)], _f(pr["h"]))
            B, D = base[1], base[3]
            assert eq(area(B, D, top[3], top[1]), _f(pr["Sd"]))
            assert eq(a["d"], dist(B, D))
            assert eq(a["Sb"], lateral(base, top))
            assert eq(a["Sp"], lateral(base, top) + 2 * area(*base))
    assert seen == {"rhombus", "hex", "quad"}


def test_prism_reverse_math():
    seen = set()
    for i in range(N):
        q = _build("prism_reverse", i)
        a, pr = _fa(q), q.params
        br = pr["branch"]
        seen.add(br)
        if br in ("SbSp", "DL"):
            s, h = a["a"], a["h"]
            base, top = prism_pts([P2(0, 0), P2(s, 0), P2(s, s), P2(0, s)], h)
            A, B = base[0], base[1]
            if br == "SbSp":
                _printed(q, pr["Sb"]); _printed(q, pr["Sp"])
                assert eq(lateral(base, top), _f(pr["Sb"]))
                assert eq(lateral(base, top) + 2 * area(*base), _f(pr["Sp"]))
                assert eq(a["So"], area(*base))
                assert eq(a["D"], dist(A, top[2]))
            else:
                _printed(q, pr["D"]); _printed(q, pr["L"])
                assert eq(dist(A, top[2]), _f(pr["D"]))            # AC1
                assert eq(dist(B, top[2]), _f(pr["L"]))            # BC1 – діагональ грані
                assert eq(a["Sb"], lateral(base, top))
                assert eq(a["Sp"], lateral(base, top) + 2 * area(*base))
        else:
            n, h = pr["n"], _f(pr["h"])
            _printed(q, pr["h"]); _printed(q, pr["Sb"])
            word = {5: "п'ятикутної", 7: "семикутної", 8: "восьмикутної", 9: "дев'ятикутної",
                    10: "десятикутної", 12: "дванадцятикутної"}[n]
            assert word in q.statement
            base, top = prism_pts(regular(n, a["a"]), h)
            assert eq(lateral(base, top), _f(pr["Sb"]))
            assert eq(a["P"], sum(dist(base[k], base[(k + 1) % n]) for k in range(n)))
            assert eq(a["Sf"], area(base[0], base[1], top[1], top[0]))
            assert eq(a["L"], dist(base[0], top[1]))
    assert seen == {"SbSp", "DL", "ngon"}


def test_prism_triangle_math():
    seen = set()
    for i in range(N):
        q = _build("prism_triangle", i)
        a, pr = _fa(q), q.params
        br = pr["branch"]
        seen.add(br)
        if br == "iso120":
            b = _f(pr["b"])
            _printed(q, pr["b"]); _deg_printed(q, pr["phi"])
            t = math.radians(120)
            B, A, C = P2(0, 0), P2(b, 0), P2(b * math.cos(t), b * math.sin(t))
            assert eq(dist(A, B), b) and eq(dist(C, B), b) and eq(angle_at(B, A, C), 120)
            base, top = prism_pts([A, C, B], a["h"])
            assert eq(a["ac"], dist(A, C))
            assert eq(line_plane(A, top[1], A, B, C), pr["phi"])   # AC1 з основою
            assert eq(a["Sb"], lateral(base, top))
            assert eq(a["Sp"], lateral(base, top) + 2 * area(*base))
        elif br == "perp":
            for k in ("AD", "BD", "h"):
                _printed(q, pr[k])
            h = _f(pr["h"])
            C, A, B = P2(0, 0), P2(a["ac"], 0), P2(0, a["bc"])
            t = dot(sub(C, A), sub(B, A)) / dot(sub(B, A), sub(B, A))
            D = add(A, tuple(t * x for x in sub(B, A)))           # CD ⊥ AB
            assert eq(dist(A, D), _f(pr["AD"])) and eq(dist(B, D), _f(pr["BD"]))
            assert eq(a["cd"], dist(C, D))
            assert eq(a["S"], area(C, D, up(D, h), up(C, h)))
        elif br == "median":
            _printed(q, pr["ac"]); _printed(q, pr["bc"])
            C, A, B = P2(0, 0), P2(_f(pr["ac"]), 0), P2(0, _f(pr["bc"]))
            h = dist(A, B)                                         # висота = гіпотенузі
            M = mid(A, B)
            base, top = prism_pts([A, B, C], h)
            assert eq(a["ab"], h) and eq(a["cm"], dist(C, M))
            assert eq(a["S"], area(C, M, up(M, h), up(C, h)))
            assert eq(a["Sb"], lateral(base, top))
        else:
            p, qq, beta = _f(pr["p"]), _f(pr["q"]), pr["beta"]
            _printed(q, pr["p"]); _printed(q, pr["q"]); _deg_printed(q, beta)
            C, A, B = P2(0, 0), P2(p, 0), P2(0, qq)
            D = up(B, a["bd"])                                     # D на ребрі BB1
            assert eq(dihedral(A, C, D, B), beta)                  # переріз під кутом β
            assert eq(a["cd"], dist(C, D))
            assert eq(a["S"], area(A, C, D))
            assert eq(a["So"], area(A, B, C))
    assert seen == {"iso120", "perp", "median", "angle"}


def test_prism_rhombus_math():
    seen = set()
    for i in range(N):
        q = _build("prism_rhombus", i)
        a, pr = _fa(q), q.params
        br = pr["branch"]
        seen.add(br)
        if br == "section":
            _printed(q, pr["c"]); _printed(q, pr["bd"]); _deg_printed(q, pr["beta"])
            ac, bd = a["ac"], _f(pr["bd"])
            A, B, C, D = P2(-ac / 2, 0), P2(0, -bd / 2), P2(ac / 2, 0), P2(0, bd / 2)
            O = P2(0, 0)
            assert eq(dist(A, B), _f(pr["c"])) and ac > bd       # BD – менша діагональ
            C1 = up(C, a["h"])
            assert eq(dihedral(B, D, C1, C), pr["beta"])
            assert eq(a["co"], dist(C1, O)) and eq(a["co"], dist_line(C1, B, D))
            assert eq(a["S"], area(B, C1, D))
        elif br == "angle60":
            s = _f(pr["a"])
            _printed(q, pr["a"]); _deg_printed(q, pr["beta"])
            A, B, D = P2(0, 0), P2(s, 0), P2(s / 2, s * R3 / 2)
            C = add(B, D)
            assert eq(angle_at(A, B, D), 60)
            base, top = prism_pts([A, B, C, D], a["h"])
            assert eq(a["ac"], dist(A, C))
            assert eq(line_plane(A, top[2], A, B, C), pr["beta"])
            assert dist(A, top[2]) > dist(B, top[3])               # AC1 – більша діагональ
            assert eq(a["bd1"], dist(B, top[3]))
            assert eq(a["Sb"], lateral(base, top))
        else:
            h = _f(pr["h"])
            for k in ("h", "D1", "D2"):
                _printed(q, pr[k])
            A, B, C, D = P2(-a["ac"] / 2, 0), P2(0, -a["bd"] / 2), P2(a["ac"] / 2, 0), P2(0, a["bd"] / 2)
            base, top = prism_pts([A, B, C, D], h)
            assert eq(dist(B, top[3]), _f(pr["D1"])) and eq(dist(A, top[2]), _f(pr["D2"]))
            assert eq(a["s"], dist(A, B))
            assert eq(a["Sb"], lateral(base, top))
    assert seen == {"section", "angle60", "diags"}


# =======================================================================
#  ІНТЕРАКТИВИ: НОМЕРИ КУТІВ
# =======================================================================

def _check_badges(q, names, truth, vertex_rules=None):
    """Дуга з номером-відповіддю дає потрібний кут; жодна інша дуга – ні."""
    pr = q.params
    by_num = {pr["labels"][k]: tuple(pr["angles"][k]) for k in pr["labels"]}

    def value(num):
        v, p1, p2 = by_num[num]
        return angle_at(names[v], names[p1], names[p2])

    answers = {int(p.answer) for p in q.parts[:3]}
    assert len(answers) == 3 and len(by_num) == 5
    for part, kind in zip(q.parts, pr["asked"]):
        ans = int(part.answer)
        assert eq(value(ans), truth[kind]), (q.key, kind, value(ans), truth[kind])
        others = [n for n in by_num if n != ans and eq(value(n), truth[kind])]
        assert not others, (q.key, kind, others)
        if vertex_rules and kind in vertex_rules:
            assert vertex_rules[kind](names[by_num[ans][0]]), (q.key, kind)


def _square_prism(s, h):
    base, top = prism_pts([P2(0, 0), P2(s, 0), P2(s, s), P2(0, s)], h)
    names = dict(zip("ABCD", base))
    names.update({n + "1": p for n, p in zip("ABCD", top)})
    names["O"] = P2(s / 2, s / 2)
    return names


def test_prism_angles_badges():
    """Модель із «неправильними» розмірами (2 і 3): усі п'ять кутів різні."""
    for i in range(N):
        q = _build("prism_angles", i)
        V = _square_prism(2.0, 3.0)
        base = (V["A"], V["B"], V["C"])
        truth = {
            "diag": line_plane(V["B"], V["D1"], *base),
            "section": dihedral(V["B"], V["D"], V["A1"], V["A"]),
            "face": line_plane(V["A1"], V["D"], *base),
        }
        _check_badges(q, V, truth, {
            # вершина кута прямої з основою – в основі, лінійного кута – на ребрі BD
            "diag": lambda p: p[2] == 0.0,
            "face": lambda p: p[2] == 0.0,
            "section": lambda p: eq(dist_line(p, V["B"], V["D"]), 0),
        })
        assert "$A_1BD$" in q.statement and "$BD_1$" in q.statement and "$A_1D$" in q.statement
        # обчислення – на справжніх розмірах
        s, h = _f(q.params["a"]), _f(q.params["h"])
        _printed(q, q.params["a"]); _printed(q, q.params["h"])
        R = _square_prism(s, h)
        true_tg = math.tan(math.radians(dihedral(R["B"], R["D"], R["A1"], R["A"])))
        assert eq(_f(_a(q)["tg"]), true_tg)


def test_prism_tri_angles_badges():
    for i in range(N):
        q = _build("prism_tri_angles", i)

        def model(s, h):
            base, top = prism_pts([P2(0, 0), P2(s, 0), P2(s / 2, s * R3 / 2)], h)
            names = dict(zip("ABC", base))
            names.update({n + "1": p for n, p in zip("ABC", top)})
            names["M"] = mid(names["A"], names["B"])
            return names

        V = model(2.0, 2.5)                    # жоден кут не дорівнює 60° випадково
        truth = {
            "section": dihedral(V["A"], V["B"], V["C1"], V["C"]),
            "line": line_plane(V["A"], V["C1"], V["A"], V["B"], V["C"]),
            "edge": dihedral(V["C"], V["C1"], V["A"], V["B"]),
        }
        assert eq(truth["edge"], 60)
        _check_badges(q, V, truth, {
            "section": lambda p: eq(dist_line(p, V["A"], V["B"]), 0),
            "edge": lambda p: eq(dist_line(p, V["C"], V["C1"]), 0),
        })
        s, h = _f(q.params["a"]), _f(q.params["h"])
        _printed(q, q.params["a"]); _printed(q, q.params["h"])
        R = model(s, h)
        assert eq(_f(_a(q)["S"]), area(R["A"], R["B"], R["C1"]))


# =======================================================================
#  БАНК, ПЕРЕВИДАННЯ
# =======================================================================

def test_bank_matches_yaml():
    data = yaml.safe_load(pathlib.Path("tests.yaml").read_text(encoding="utf-8"))
    entry = next(t for t in data if t["key"] == TEST_KEY)
    assert entry["bank"] == BANK
    assert entry["question_count"] == len(BANK) == len(set(BANK)) == 12
    assert entry["points_per_question"] == 1
    assert entry["max_attempts"] == 2 and entry["max_reissues"] == 2
    assert entry["timed"] is False                       # таймер вимкнено, як у многогранниках
    for key in BANK:
        assert key in engine.TEMPLATES
        assert key.startswith("prism_")                  # лише призма


def test_every_paper_has_two_interactive_figures():
    for i in range(30):
        pickable = [key for key in BANK
                    if (q := _build(key, i)).svg and "uc-dot" in q.svg and "data-ins" in q.svg]
        assert sorted(pickable) == sorted(INTERACTIVE), (i, pickable)


def test_every_task_has_a_figure():
    for key in BANK:
        for i in range(10):
            assert _build(key, i).svg, key


def test_reissue_changes_the_numbers():
    same = 0
    for key in BANK:
        for i in range(15):
            q0 = _build(key, i)
            q1 = _build(key, i, reissue=1)
            assert q0.key == q1.key == key
            same += q0.statement == q1.statement
    assert same <= 12, same


def test_figures_are_safe_svg():
    for key in NEW:
        for i in range(10):
            svg = _build(key, i).svg
            assert svg.startswith("<svg") and svg.endswith("</svg>")
            assert "<script" not in svg and "javascript:" not in svg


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
    hits = 0
    for key in NEW:
        for i in range(15):
            q = _build(key, i)
            sub_ = {}
            for p in q.parts:
                text = str(p.answer)
                m = re.fullmatch(r"(\d+)\*sqrt\((\d+)\)", text)
                if m:
                    text = f"{m[1]}√{m[2]}"
                    hits += 1
                sub_[p.key] = text
            assert engine.grade(q, sub_)["score"] == q.max_score, (key, i, sub_)
    assert hits > 30


def test_garbage_gets_zero():
    for key in BANK:
        for i in range(12):
            q = _build(key, i)
            assert engine.grade(q, {p.key: "123456" for p in q.parts})["score"] == 0.0, key


def test_every_task_shows_the_solution_path():
    for key in BANK:
        for i in range(20):
            assert len(_build(key, i).parts) >= 4, key


def test_carry_inclined_area_follows_own_face_height():
    for i in range(20):
        q = _build("prism_inclined", i)
        a, s = _a(q), q.params["a"]
        own = a["ak"] + 1
        sub_ = {p.key: str(p.answer) for p in q.parts}
        sub_.update(ak=str(own), S=str(sp.expand(s * own)))
        d = {x["part"]: x for x in engine.grade(q, sub_)["parts"]}
        assert d["ak"]["score"] == 0 and d["S"]["score"] == 1 and d["S"]["carried"], (i, d)


def test_carry_rhombus_section_follows_own_diagonal():
    hits = 0
    for i in range(80):
        q = _build("prism_rhombus", i)
        if q.params["branch"] != "section":
            continue
        a, beta, bd = _a(q), q.params["beta"], q.params["bd"]
        tg, cos = sp.tan(sp.rad(beta)), sp.cos(sp.rad(beta))
        own = a["ac"] + 2                      # студент помилився з більшою діагоналлю
        co = sp.simplify(own / 2 / cos)
        sub_ = {"ac": str(own), "h": str(sp.simplify(own / 2 * tg)), "co": str(co),
                "S": str(sp.simplify(bd * co / 2))}
        d = {x["part"]: x for x in engine.grade(q, sub_)["parts"]}
        assert d["ac"]["score"] == 0, d
        assert all(d[k]["score"] == 1 and d[k]["carried"] for k in ("h", "co", "S")), (i, d)
        hits += 1
    assert hits >= 5


def test_carry_reverse_needs_one_true_input():
    """Діагональ призми з двох власних хибних значень – не рахується."""
    for i in range(60):
        q = _build("prism_reverse", i)
        if q.params["branch"] != "SbSp":
            continue
        a = _a(q)
        x, y = a["a"] + 1, a["h"] + 1
        sub_ = {"So": "1", "a": str(x), "h": str(y), "D": str(sp.sqrt(2 * x ** 2 + y ** 2))}
        d = {r["part"]: r for r in engine.grade(q, sub_)["parts"]}
        assert d["D"]["score"] == 0, (i, d)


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
                assert "—" not in p.label
                for chunk in re.findall(r"\$([^$]+)\$", p.label):
                    assert not re.search(r"[а-яіїєґА-ЯІЇЄҐ]", chunk), (key, chunk)


def test_eight_minutes_per_task_norm():
    """Норма часу шаблонів. Таймер у тесті вимкнено, але норма лишається."""
    for key in BANK:
        for i in range(10):
            assert _build(key, i).seconds == 480, key
    assert sum(_build(key, 0).seconds for key in BANK) == 96 * 60


def test_many_variants_per_position():
    for key in BANK:
        answers = {tuple(str(p.answer) for p in _build(key, i).parts) for i in range(60)}
        # prism_section – спільний з polyhedra_thematic шаблон (~36 варіантів);
        # міняти його не можна: оцінювання перебудовує питання з seed, і
        # незавершені спроби многогранників отримали б інші числа.
        floor = 24 if key == "prism_section" else 30
        assert len(answers) >= floor, (key, len(answers))


def test_single_number_guess_is_weak():
    for guess in ("0", "1", "2", "3", "4", "5", "6", "8", "12", "sqrt(2)", "sqrt(3)",
                  "2sqrt(3)", "60", "30", "45"):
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
    for pick in (0, 1, -1):
        total = 0.0
        for key in BANK:
            for i in range(15):
                q = _build(key, i)
                nums = _numbers(q.statement)
                guess = str(nums[pick]) if len(nums) > max(pick, -pick - 1) else "1"
                total += engine.grade(q, {p.key: guess for p in q.parts})["score"] / q.max_score
        assert total / 15 < 1.0, (pick, round(total / 15, 2))


@pytest.mark.parametrize("key", BANK)
def test_answers_are_enterable(key):
    for i in range(10):
        q = _build(key, i)
        for part in q.parts:
            engine.parse_answer(str(part.answer), part.kind)
