"""Показникова функція, рівняння й нерівності – §1 «Математики 11» Мерзляка.

Обсяг – пункти 1–3 підручника:
  * п.1 «Показникова функція та її властивості»: графіки (зростання й
    спадання, знак значень – «Перевірте себе», №2), монотонність однієї
    функції: порівняння її значень (1.6–1.7), найбільше й найменше значення
    на відрізку (1.14–1.15);
  * п.2 «Показникові рівняння»: зведення до спільної основи (2.1–2.2),
    винесення спільного множника (2.3–2.4, 2.9–2.10), заміна t = a^x
    (2.5–2.6, 2.11–2.12), однорідні (2.19–2.20);
  * п.3 «Показникові нерівності»: найпростіша по кроках – зведення до
    спільної основи (3.2–3.4), тричлен у показнику й цілі розв'язки
    (3.5–3.7), область визначення (3.8–3.9), заміна (3.12–3.13).

ПРО ВИГЛЯД ВІДПОВІДЕЙ. Розв'язок нерівності – МНОЖИНА, і вводиться вона так,
як у зошиті: проміжком (-oo; 2], [1; 3) чи об'єднанням (Part.kind
"interval", розбір у engine.parse_set). Головна пастка теми – основа,
менша за одиницю, перевертає знак нерівності; вона тут у кожному завданні
на нерівності, і здогадатися про неї з вигляду відповіді не можна.

ЗВ'ЯЗНІСТЬ. Кожне питання – про ОДИН об'єкт: одне рівняння чи одну функцію,
поля – кроки розв'язання або властивості цього об'єкта (за побажанням
викладача: набір не пов'язаних між собою прикладів в одному питанні
перевантажує його).

ПЕРЕНЕСЕННЯ ПОМИЛКИ (carry): у задачах «по кроках» наступний крок звіряється
з власною попередньою відповіддю студента, якщо та хибна. Перераховане
значення не має підтверджувати само себе: однакові корені, нульові дужки
й ступені, що не є точними степенями основи, відкидаємо – тоді звіряння
йде з чесним еталоном.
"""

import math
import random

import sympy as sp

from app.bank.plotting import coordinate_plane
from engine import Part, Question, as_set, same_set, set_text, template

_HINT_NUM = "(Дроби вводьте як 3/2 чи -1/4.)"
_HINT_SET = ("(Розв'язок записуйте проміжком: (-∞; 2], [1; 3) або "
             "(-∞; -1) ∪ (1; +∞). Дроби – як 3/2.)\n"
             "(Як ввести: нескінченність – ∞ або дві літери oo (+∞ – це +oo), "
             "об'єднання – ∪ або велика U. На «⌨ Клавіатурі» під полями є "
             "кнопки [ ] ; ∞ ∪.)")

R = sp.Rational
I = sp.Integer


# --------------------------------------------------------------------------
# Запис чисел і степенів у LaTeX
# --------------------------------------------------------------------------

def _frac(r) -> str:
    """Раціональне число: ціле як є, дріб – \\frac, мінус перед дробом."""
    r = sp.nsimplify(r)
    if r.q == 1:
        return str(r.p)
    sign = "-" if r < 0 else ""
    return rf"{sign}\frac{{{abs(r.p)}}}{{{r.q}}}"


def _dec_ok(r) -> bool:
    """Чи записується дріб скінченним десятковим (знаменник 2^a·5^b)."""
    q = sp.nsimplify(r).q
    for p in (2, 5):
        while q % p == 0:
            q //= p
    return q == 1


def _dec(r) -> str:
    """Скінченний десятковий дріб з комою: 1/4 -> 0{,}25."""
    r = sp.nsimplify(r)
    k = 0
    while (r * 10**k).q != 1:
        k += 1
    digits = str(abs(int(r * 10**k))).rjust(k + 1, "0")
    whole, frac = digits[:-k] if k else digits, digits[-k:] if k else ""
    sign = "-" if r < 0 else ""
    return sign + whole + (r"{,}" + frac if frac else "")


def _num(r, dec: bool = False) -> str:
    """Число в умові: ціле, дріб або (dec) десятковий дріб."""
    r = sp.nsimplify(r)
    if r.q != 1 and dec and _dec_ok(r):
        return _dec(r)
    return _frac(r)


def _base(b, dec: bool = False) -> str:
    """Основа степеня: ціла – як є, дріб – у дужках, (dec) – десятковим."""
    b = sp.nsimplify(b)
    if b.q == 1:
        return str(b.p)
    if dec and _dec_ok(b):
        return _dec(b)
    return rf"\left(\frac{{{b.p}}}{{{b.q}}}\right)"


def _lin(k, m, var: str = "x") -> str:
    """kx + m у LaTeX; при k < 0 < m пишемо по-шкільному: 1 - 3x."""
    if k == 0:
        return str(m)
    head = var if k == 1 else ("-" + var if k == -1 else f"{k}{var}")
    if m == 0:
        return head
    if k < 0 < m:
        mag = var if k == -1 else f"{-k}{var}"
        return f"{m} - {mag}"
    return f"{head} {'+' if m > 0 else '-'} {abs(m)}"


def _quad(b, c, var: str = "x") -> str:
    """x^2 + bx + c у LaTeX."""
    out = f"{var}^2"
    if b:
        out += (" + " if b > 0 else " - ") + (var if abs(b) == 1 else f"{abs(b)}{var}")
    if c:
        out += (" + " if c > 0 else " - ") + str(abs(c))
    return out


def _join(terms) -> str:
    """[(коефіцієнт, тіло)] -> «3\\cdot 2^{x} - 2^{x+1} + 5»; тіло "" – стала."""
    out = ""
    for coef, body in terms:
        if coef == 0:
            continue
        mag = abs(coef)
        if body:
            piece = body if mag == 1 else rf"{_frac(mag)}\cdot {body}"
        else:
            piece = _frac(mag)
        if not out:
            out = ("-" if coef < 0 else "") + piece
        else:
            out += (" - " if coef < 0 else " + ") + piece
    return out


def _int_poly(r1, r2):
    """Цілі коефіцієнти (A, B, C) рівняння A t^2 + B t + C = 0 з коренями r1, r2."""
    t = sp.Symbol("t")
    coeffs = sp.Poly(sp.expand((t - r1) * (t - r2)), t).all_coeffs()
    mult = sp.ilcm(*[sp.fraction(sp.nsimplify(c))[1] for c in coeffs])
    a, b, c = (int(sp.nsimplify(cf) * mult) for cf in coeffs)
    g = math.gcd(math.gcd(abs(a), abs(b)), abs(c)) or 1
    return a // g, b // g, c // g


def _log_exact(t, base):
    """Раціональне k з base^k = t, якщо таке є; інакше None."""
    try:
        t = sp.nsimplify(t)
        if not t.is_positive:
            return None
        f = math.log(float(t)) / math.log(float(base))
    except (TypeError, ValueError, ZeroDivisionError, OverflowError):
        return None
    k = R(f).limit_denominator(12)
    try:
        if sp.simplify(sp.nsimplify(base) ** k - t) == 0:
            return k
    except (TypeError, ValueError):
        return None
    return None


def _as_num(value):
    """Відповідь студента -> точне число або None."""
    if value is None:
        return None
    try:
        v = sp.nsimplify(value)
        float(v)
        return v
    except (TypeError, ValueError):
        return None


def _interval(lo, hi, lo_open, hi_open) -> str:
    return set_text(sp.Interval(lo, hi, lo_open, hi_open))


def _ray(op: str, end) -> str:
    """x op end -> рядок проміжку."""
    if op in ("<", "<="):
        return _interval(-sp.oo, end, True, op == "<")
    return _interval(end, sp.oo, op == ">", True)


_FLIP = {"<": ">", "<=": ">=", ">": "<", ">=": "<="}
_OP_TEX = {"<": "<", "<=": r"\leqslant", ">": ">", ">=": r"\geqslant"}


# ==========================================================================
# п.1. Показникова функція
# ==========================================================================

# Чотири графіки, що різняться ЛИШЕ монотонністю і знаком значень:
# y = a^x (зростає, додатна), y = a^{-x} (спадає, додатна), y = -a^x
# (спадає, від'ємна), y = -a^{-x} (зростає, від'ємна) – як у завданні 2
# «Перевірте себе». Основу з рисунка читати не треба: розрізняє лише те,
# чи основа більша за одиницю, і знак перед степенем.
_KINDS = {
    "inc_pos": (1, 1), "dec_pos": (1, -1), "dec_neg": (-1, 1), "inc_neg": (-1, -1),
}
_KIND_WORDS = {
    "inc_pos": ("зростає", "додатних"), "dec_pos": ("спадає", "додатних"),
    "dec_neg": ("спадає", "від'ємних"), "inc_neg": ("зростає", "від'ємних"),
}
_COLORS = {1: "#2f6df6", 2: "#d23f3f", 3: "#1f9d55", 4: "#8e44ad"}


def _kind_forms(kind: str, a: int) -> list[str]:
    """Записи функції sign·a^{dir·x}: через основу a чи 1/a (і 0,5 для a = 2).

    Голе a^x не даємо – його впізнати можна, нічого не знаючи.
    """
    sign, direction = _KINDS[kind]
    s = "-" if sign < 0 else ""
    inv = rf"\left(\frac{{1}}{{{a}}}\right)"
    forms = [rf"{s}{inv}^{{{'-x' if direction > 0 else 'x'}}}"]
    if direction < 0 or sign < 0:
        forms.append(rf"{s}{a}^{{{'x' if direction > 0 else '-x'}}}")
    if a == 2:
        forms.append(rf"{s}0{{,}}5^{{{'-x' if direction > 0 else 'x'}}}")
    return forms


@template("ex_graphs")
def _graphs(rng: random.Random) -> Question:
    """ІНТЕРАКТИВ: чотири графіки, номерки клікабельні (п.1; «Перевірте себе», №2).

    1–2) номер графіка за формулою: формула записана через основу a або 1/a,
         тож треба згадати, що (1/a)^{-x} = a^x зростає, а знак «мінус»
         перед степенем перекидає графік під вісь абсцис;
    3) номер графіка за властивостями: зростає чи спадає, додатні чи
       від'ємні значення.
    """
    a = rng.choice([2, 3])
    kinds = list(_KINDS)
    numbers = [1, 2, 3, 4]
    rng.shuffle(numbers)
    label = dict(zip(kinds, numbers))
    k1, k2, k3 = rng.sample(kinds, 3)
    f1, f2 = rng.choice(_kind_forms(k1, a)), rng.choice(_kind_forms(k2, a))
    trend, values = _KIND_WORDS[k3]

    curves, badges = [], []
    reach = math.log(4) / math.log(a)            # де |y| = 4
    for kind in kinds:
        sign, direction = _KINDS[kind]
        num = label[kind]
        curves.append((lambda x, s=sign, d=direction: s * a ** (d * x), -6, 6, _COLORS[num]))
        # номерок – з зовнішнього боку кривої, у своїй чверті
        badges.append((round(direction * (reach + 0.65), 3), 4.0 * sign, str(num), _COLORS[num]))

    return Question(
        key="ex_graphs",
        statement=(
            "На рисунку – графіки чотирьох функцій. Номерки біля графіків "
            "можна клацати: номер впишеться в поле, де стоїть курсор."
            + "\n" + rf"1) Укажіть номер графіка функції $y = {f1}$."
            + "\n" + rf"2) Укажіть номер графіка функції $y = {f2}$."
            + "\n" + f"3) Укажіть номер графіка функції, яка {trend} і набуває "
            f"лише {values} значень."
        ),
        parts=[
            Part("g1", "1) номер графіка:", I(label[k1]), points=1),
            Part("g2", "2) номер графіка:", I(label[k2]), points=1),
            Part("g3", "3) номер графіка:", I(label[k3]), points=1),
        ],
        seconds=160,
        svg=coordinate_plane(curves=curves, badges=badges),
        params={"a": a, "labels": label, "asked": [k1, k2, k3], "formulas": [f1, f2]},
    )


# Основи функції f(x) = b^x: більші й менші за одиницю, цілі, дробові й
# десяткові – значення на відрізку виходять «гарними».
_MONO_BASES = [
    (I(2), "2"), (I(3), "3"), (I(5), "5"), (R(3, 2), r"\left(\frac{3}{2}\right)"),
    (R(1, 2), r"\left(\frac{1}{2}\right)"), (R(1, 2), r"0{,}5"),
    (R(1, 3), r"\left(\frac{1}{3}\right)"), (R(1, 5), r"0{,}2"),
    (R(2, 3), r"\left(\frac{2}{3}\right)"),
]
_ORDER_EXPS = [
    (R(-27, 10), "-2{,}7"), (R(-3, 2), "-1{,}5"), (-sp.sqrt(5), r"-\sqrt{5}"),
    (R(-2, 5), "-0{,}4"), (R(3, 10), "0{,}3"), (sp.sqrt(2), r"\sqrt{2}"),
    (sp.sqrt(3), r"\sqrt{3}"), (R(29, 10), "2{,}9"), (R(16, 5), "3{,}2"),
    (I(0), None),
]


def _chips(items) -> str:
    """Картки з формулами (HTML): клац ДОПИСУЄ номер картки в поле."""
    cells = "".join(
        f'<span class="uc-dot pick chip" data-ins="{n}" data-mode="append" '
        f'role="button"><span class="chip-n">{n}</span><span>${tex}$</span></span>'
        for n, tex in items)
    return f'<div class="chips">{cells}</div>'


@template("ex_properties")
def _properties(rng: random.Random) -> Question:
    """Монотонність однієї функції f(x) = b^x (п.1; 1.6–1.7, 1.14–1.15, задача 2).

    Усе питання – про ту саму функцію:
    1) ІНТЕРАКТИВ: три її значення на картках – клацнути в порядку
       зростання. При основі, меншій за одиницю, порядок показників
       перевертається;
    2–3) найбільше й найменше значення на відрізку – теж із монотонності:
       на кінцях, і котрий кінець котрий, залежить від основи.
    """
    b, b_tex = rng.choice(_MONO_BASES)
    while True:
        exps = rng.sample(_ORDER_EXPS, 3)
        vals = sorted(float(e) for e, _ in exps)
        if min(y - x for x, y in zip(vals, vals[1:])) >= 0.25:
            break
    chips = [(n, "1" if tex is None else f"{b_tex}^{{{tex}}}")
             for n, (_, tex) in enumerate(exps, 1)]
    ranked = sorted(range(3), key=lambda i: float(b ** exps[i][0]))
    code = I(int("".join(str(i + 1) for i in ranked)))

    while True:
        m = rng.randint(-3, 2)
        n = rng.randint(m + 1, 3)
        top, bottom = max(b**m, b**n), min(b**m, b**n)
        if max(top.p, top.q, bottom.p, bottom.q) <= 27 and 1 not in (top, bottom):
            break

    return Question(
        key="ex_properties",
        statement=(
            rf"Дано функцію $f(x) = {b_tex}^{{x}}$."
            + "\n" + "1) На картках – три її значення. Розташуйте їх у порядку "
            "зростання: клацайте картки від найменшого числа до найбільшого "
            "(номери допишуться в поле; щоб почати знову, зітріть поле)."
            + "\n" + rf"2) Знайдіть найбільше значення функції на відрізку "
            rf"$[{m};\ {n}]$."
            + "\n" + "3) Знайдіть найменше значення функції на цьому відрізку."
            + "\n" + "(Порядок – три цифри підряд, напр. 231. Дроби – як 3/2.)"
        ),
        parts=[
            Part("order", "1) номери в порядку зростання:", code, points=1),
            Part("max", "2) найбільше значення:", top, points=1),
            Part("min", "3) найменше значення:", bottom, points=1),
        ],
        seconds=190,
        svg=_chips(chips),
        params={"b": str(b), "exps": [str(e) for e, _ in exps], "m": m, "n": n},
    )


# ==========================================================================
# п.2. Показникові рівняння
# ==========================================================================

def _power_tex(p: int, u: int, dec: bool) -> str:
    """Основа p^u як число (u < 0 – дріб або десятковий)."""
    return _base(R(p) ** u, dec=dec)


def _simple_base_tex(p: int, u, dec: bool) -> str:
    """Основа p^u, u – ціле чи 1/2 (корінь)."""
    if u == R(1, 2):
        return rf"\left(\sqrt{{{p}}}\right)"
    return _power_tex(p, int(u), dec)


_X = sp.Symbol("x")


def _exponent_carry(prev, true_left, true_right):
    """Корінь із ВЛАСНИХ показників студента: розв'язок e1(x) = e2(x).

    Лише коли один із двох показників правильний (помилка в одному кроці) і
    рівняння лінійне з одним коренем – інакше пара «x» і «0» давала б бал
    за корінь 0, нічого не зводячи.
    """
    e1, e2 = prev.get("left"), prev.get("right")
    if e1 is None or e2 is None:
        return None
    try:
        e1, e2 = sp.sympify(e1), sp.sympify(e2)
        if not (sp.expand(e1 - true_left) == 0 or sp.expand(e2 - true_right) == 0):
            return None
        diff = sp.expand(e1 - e2)
        if diff.free_symbols != {_X} or sp.degree(diff, _X) != 1:
            return None
        root = sp.solve(diff, _X)
        return root[0] if len(root) == 1 and root[0].is_rational else None
    except (TypeError, ValueError, sp.PolynomialError):
        return None


@template("ee_simple")
def _ee_simple(rng: random.Random) -> Question:
    """Найпростіше показникове рівняння по кроках (п.2, вправи 2.1–2.2).

    Одне рівняння (b1)^{k1 x + m1} = (b2)^{k2 x + m2} (або = число), обидві
    основи – степені одного числа p (часто дробові, десяткові, корінь).
    Поля – хід розв'язання: показник лівої частини після зведення до основи
    p, показник правої, корінь. Корінь звіряється з власними показниками
    студента, якщо ті хибні (carry).
    """
    while True:
        p = rng.choice([2, 3, 5, 6])
        # основа p сама (u = 1) не годиться: її показник – безплатний бал
        u1, u2 = rng.sample([2, 3, -1, -2, -3, R(1, 2)], 2)
        if any(u != R(1, 2) and p ** abs(int(u)) > 216 for u in (u1, u2)):
            continue
        k1, m1 = rng.choice([1, 1, 2, 3, -1]), rng.choice([-4, -3, -2, -1, 0, 1, 2, 3])
        constant_right = rng.random() < 0.3
        if constant_right:
            v = rng.choice([-3, -2, -1, 1, 2, 3, 4])
            if p ** abs(v) > 216 or v == u1:     # (1/27)^{x+1} = 1/27 – надто прямо
                continue
            e2 = I(v)
        else:
            k2, m2 = rng.choice([1, 2, -1, -2]), rng.choice([-3, -2, -1, 1, 2, 3, 4])
            e2 = sp.expand(u2 * (k2 * _X + m2))
        e1 = sp.expand(u1 * (k1 * _X + m1))
        diff = sp.expand(e1 - e2)
        if sp.degree(diff, _X) != 1:
            continue
        x = sp.solve(diff, _X)[0]
        if x.q > 4 or abs(x) > 12:
            continue
        break

    dec = rng.random() < 0.5
    left = rf"{_simple_base_tex(p, u1, dec)}^{{{_lin(k1, m1)}}}"
    if constant_right:
        right = _num(R(p) ** v, dec=dec)
    else:
        right = rf"{_simple_base_tex(p, u2, dec)}^{{{_lin(k2, m2)}}}"
    tex = f"{left} = {right}"

    return Question(
        key="ee_simple",
        statement=(
            rf"Розв'яжіть рівняння ${tex}$, звівши обидві частини до степенів "
            rf"з основою ${p}$."
            + "\n" + rf"1) Ліва частина дорівнює ${p}^{{\square}}$. Який показник?"
            + "\n" + rf"2) Права частина дорівнює ${p}^{{\square}}$. Який показник?"
            + "\n" + "3) Знайдіть корінь рівняння."
            + "\n" + "(Показники – вирази з x: 2x-4, -3(2-x). Дроби – як 3/2.)"
        ),
        parts=[
            Part("left", "1) показник лівої частини:", e1, kind="expr", points=1),
            Part("right", "2) показник правої частини:", e2, kind="expr", points=1),
            Part("x", "3) $x$ =", x, points=1,
                 carry=lambda prev: _exponent_carry(prev, e1, e2),
                 carry_from=("left", "right")),
        ],
        seconds=200,
        params={"p": p, "u": [str(u1), str(u2)], "tex": tex},
    )


@template("ee_factor")
def _ee_factor(rng: random.Random) -> Question:
    """Винесення спільного множника (задача 2 п.2; 2.3–2.4, 2.9–2.10).

    Хід перевіряється полями: число в дужках після винесення найменшого
    степеня, значення цього степеня, корінь. Наступний крок звіряється з
    власним попереднім (carry), якщо той хибний.
    """
    while True:
        a = rng.choice([2, 3, 5, 7, 4, 6])
        nterms = rng.choice([2, 3]) if a in (2, 3) else 2
        spread = 2 if a >= 5 else 3
        shifts = sorted(rng.sample(range(-2, 4), nterms), reverse=True)
        if shifts[0] - shifts[-1] > spread:
            continue
        coefs = [rng.choice([1, 1, 2, 3, 4, 5])]
        coefs += [rng.choice([1, 2, 3, 4, 5, -1, -2, -3, -4, -5]) for _ in shifts[1:]]
        low = shifts[-1]
        bracket = sum(c * a ** (s - low) for c, s in zip(coefs, shifts))
        if bracket <= 1:
            continue
        k = rng.choice([0, 1, 2, 3])
        rhs = bracket * a**k
        if not (3 <= rhs <= 1500):
            continue
        x = k - low
        break

    lhs = _join([(c, rf"{a}^{{{_lin(1, s)}}}") for c, s in zip(coefs, shifts)])
    low_tex = rf"{a}^{{{_lin(1, low)}}}"

    def carry_power(prev):
        own = _as_num(prev.get("bracket"))
        if own is None or own == 0 or own == bracket:
            return None
        return sp.nsimplify(rhs) / own

    def carry_root(prev):
        own = _as_num(prev.get("power"))
        if own is None or own == a**k or own in (0, 1):
            return None
        j = _log_exact(own, a)
        return None if j is None else j - low

    return Question(
        key="ee_factor",
        statement=(
            rf"Розв'яжіть рівняння ${lhs} = {rhs}$, винісши за дужки "
            rf"${low_tex}$."
            + "\n" + "1) Яке число залишиться в дужках?"
            + "\n" + rf"2) Чому дорівнює ${low_tex}$?"
            + "\n" + r"3) Знайдіть корінь рівняння."
            + "\n" + _HINT_NUM
        ),
        parts=[
            Part("bracket", "1) у дужках:", I(bracket), points=1),
            Part("power", rf"2) ${low_tex}$ =", I(a**k), points=1,
                 carry=carry_power, carry_from=("bracket",)),
            Part("x", "3) $x$ =", I(x), points=1,
                 carry=carry_root, carry_from=("power",)),
        ],
        seconds=220,
        params={"a": a, "shifts": shifts, "coefs": coefs, "k": k, "rhs": rhs,
                "lhs": lhs},
    )


def _roots_carry(prev, lo, hi):
    """Власні корені квадратного рівняння (менший < більший) або None."""
    own_lo, own_hi = _as_num(prev.get("t_lo")), _as_num(prev.get("t_hi"))
    if own_lo is None or own_hi is None or not own_lo < own_hi:
        return None
    if (own_lo, own_hi) == (lo, hi):
        return None
    return own_lo, own_hi


@template("ee_quadratic")
def _ee_quadratic(rng: random.Random) -> Question:
    """Заміна t = a^x (задача 3 п.2; 2.5–2.6, 2.11–2.12).

    Квадратне рівняння відносно t; від'ємний корінь відпадає, бо a^x > 0 –
    головна пастка пункту. Поля: корені квадратного, скільки коренів має
    саме рівняння, сума його коренів.
    """
    while True:
        a = rng.choice([2, 3, 5, 7])
        k1 = rng.choice([-1, 0, 1, 2])
        t1 = R(a) ** k1
        if rng.random() < 0.5:
            k2 = rng.choice([k for k in (-1, 0, 1, 2) if k != k1])
            t2 = R(a) ** k2
            if a ** 2 > 49 and 2 in (k1, k2):
                continue
            ks = [k1, k2]
        else:
            t2 = I(-rng.choice([1, 2, 3, 4, 5, 6, 8, 9]))
            ks = [k1]
        if a ** abs(k1) > 49:
            continue
        A, B, C = _int_poly(t1, t2)
        if A < 0:
            A, B, C = -A, -B, -C
        if max(abs(A), abs(B), abs(C)) > 150:
            continue
        break
    lo, hi = min(t1, t2), max(t1, t2)

    sq = a * a <= 49 and rng.random() < 0.5
    sq_body = rf"{a * a}^{{x}}" if sq else rf"{a}^{{2x}}"
    lhs = _join([(A, sq_body), (B, rf"{a}^{{x}}"), (C, "")])

    def carry_count(prev):
        own = _roots_carry(prev, lo, hi)
        return None if own is None else I(sum(1 for t in own if t > 0))

    def carry_sum(prev):
        own = _roots_carry(prev, lo, hi)
        if own is None:
            return None
        logs = [_log_exact(t, a) for t in own if t > 0]
        if not logs or any(j is None for j in logs):
            return None
        return sum(logs)

    return Question(
        key="ee_quadratic",
        statement=(
            rf"Розв'яжіть рівняння ${lhs} = 0$ заміною $t = {a}^{{x}}$."
            + "\n" + r"1) Укажіть менший корінь квадратного рівняння відносно $t$."
            + "\n" + r"2) Укажіть більший корінь квадратного рівняння."
            + "\n" + r"3) Скільки коренів має дане рівняння?"
            + "\n" + r"4) Знайдіть суму всіх коренів даного рівняння (якщо "
            "корінь один – його самого)."
            + "\n" + _HINT_NUM
        ),
        parts=[
            Part("t_lo", "1) менший $t$:", lo, points=1),
            Part("t_hi", "2) більший $t$:", hi, points=1),
            Part("count", "3) коренів:", I(len(ks)), points=1,
                 carry=carry_count, carry_from=("t_lo", "t_hi")),
            Part("sum", "4) сума коренів:", I(sum(ks)), points=1,
                 carry=carry_sum, carry_from=("t_lo", "t_hi")),
        ],
        seconds=250,
        params={"a": a, "t1": str(t1), "t2": str(t2), "coeffs": [A, B, C],
                "squared_base": sq, "lhs": lhs},
    )


# Пари (p, q): після ділення на q^{2x} основа t = (p/q)^x менша за одиницю.
_HOMOG_PAIRS = [(2, 3), (3, 4), (2, 5), (3, 5), (4, 5)]


@template("ee_homogeneous")
def _ee_homogeneous(rng: random.Random) -> Question:
    """Однорідне рівняння A p^{2x} + B (pq)^x + C q^{2x} = 0 (2.19–2.20).

    Ділення на q^{2x} і заміна t = (p/q)^x дають квадратне рівняння. Основа
    p/q менша за одиницю, тож БІЛЬШОМУ t відповідає МЕНШИЙ x – друга пастка,
    яку ловлять поля «менший/більший корінь рівняння».
    """
    while True:
        p, q = rng.choice(_HOMOG_PAIRS)
        r = R(p, q)
        k1, k2 = rng.sample([-1, 0, 1, 2], 2)
        t1, t2 = r**k1, r**k2
        A, B, C = _int_poly(t1, t2)
        if A < 0:
            A, B, C = -A, -B, -C
        if max(abs(A), abs(B), abs(C)) > 120:
            continue
        break
    t_lo, t_hi = min(t1, t2), max(t1, t2)
    x_lo, x_hi = min(k1, k2), max(k1, k2)
    terms = [(A, rf"{p * p}^{{x}}"), (B, rf"{p * q}^{{x}}"), (C, rf"{q * q}^{{x}}")]
    if rng.random() < 0.5:
        terms.reverse()
        # після перевороту старший коефіцієнт може стати від'ємним – це нормально
    lhs = _join(terms)
    r_tex = rf"\left(\frac{{{p}}}{{{q}}}\right)^{{x}}"

    def carry_x(prev, pick):
        own = _roots_carry(prev, t_lo, t_hi)
        if own is None or any(t <= 0 for t in own):
            return None
        xs = [_log_exact(t, r) for t in own]
        if any(j is None for j in xs):
            return None
        return pick(xs)

    return Question(
        key="ee_homogeneous",
        statement=(
            rf"Розв'яжіть рівняння ${lhs} = 0$. Поділіть обидві частини на "
            rf"${q * q}^{{x}}$ і позначте $t = {r_tex}$."
            + "\n" + r"1) Укажіть менший корінь отриманого квадратного рівняння."
            + "\n" + r"2) Укажіть більший корінь квадратного рівняння."
            + "\n" + r"3) Укажіть менший корінь даного рівняння."
            + "\n" + r"4) Укажіть більший корінь даного рівняння."
            + "\n" + _HINT_NUM
        ),
        parts=[
            Part("t_lo", "1) менший $t$:", t_lo, points=1),
            Part("t_hi", "2) більший $t$:", t_hi, points=1),
            Part("x_lo", "3) менший $x$:", I(x_lo), points=1,
                 carry=lambda prev: carry_x(prev, min), carry_from=("t_lo", "t_hi")),
            Part("x_hi", "4) більший $x$:", I(x_hi), points=1,
                 carry=lambda prev: carry_x(prev, max), carry_from=("t_lo", "t_hi")),
        ],
        seconds=270,
        params={"p": p, "q": q, "k": [k1, k2], "coeffs": [A, B, C], "lhs": lhs},
    )


# ==========================================================================
# п.3. Показникові нерівності
# ==========================================================================

def _linear_solution(e1, e2, op: str):
    """Розв'язок e1(x) op e2(x) для лінійних e1, e2 -> рядок-проміжок або None.

    Ділимо на коефіцієнт при x – і перевертаємо знак, коли він від'ємний.
    """
    diff = sp.expand(e1 - e2)
    if diff.free_symbols != {_X} or sp.degree(diff, _X) != 1:
        return None
    c = diff.coeff(_X, 1)
    end = sp.solve(diff, _X)[0]
    return _ray(op if c > 0 else _FLIP[op], end)


def _count_on_segment(answer) -> int:
    """Скільки цілих чисел відрізка [-5; 5] належить множині."""
    s = as_set(answer)
    return sum(1 for n in range(-5, 6) if s.contains(n) == sp.true)


def _ends(answer) -> set:
    """Скінченні кінці множини-відповіді."""
    s = as_set(answer)
    if isinstance(s, sp.Interval):
        pieces = [s]
    elif isinstance(s, sp.Union):
        pieces = [a for a in s.args if isinstance(a, sp.Interval)]
    else:
        return set()
    return {e for iv in pieces for e in (iv.start, iv.end) if e.is_finite}


def _is_ray(answer) -> bool:
    s = as_set(answer)
    return isinstance(s, sp.Interval) and (s.start.is_infinite != s.end.is_infinite)


@template("ei_simple")
def _ei_simple(rng: random.Random) -> Question:
    """Найпростіша показникова нерівність по кроках (теорема 3.1; 3.2–3.4).

    Одна нерівність (b1)^{k1 x + m1} op (b2)^{k2 x + m2} (або op число),
    основи – степені одного числа p > 1, часто дробові чи десяткові. Поля –
    хід розв'язання: показники обох частин при основі p; множина розв'язків;
    скільки цілих чисел відрізка [-5; 5] її утворюють. Основа, менша за
    одиницю, після зведення до p стає від'ємним множником у показнику – і
    знак перевертається вже при діленні на нього: та сама пастка п.3.
    """
    while True:
        p = rng.choice([2, 3, 5, 6])
        u1, u2 = rng.sample([2, 3, -1, -2, -3, R(1, 2)], 2)
        if any(u != R(1, 2) and p ** abs(int(u)) > 216 for u in (u1, u2)):
            continue
        k1, m1 = rng.choice([1, 1, 2, 3, -1]), rng.choice([-4, -3, -2, -1, 0, 1, 2, 3])
        constant_right = rng.random() < 0.35
        if constant_right:
            v = rng.choice([-3, -2, -1, 1, 2, 3, 4])
            if p ** abs(v) > 216 or v == u1:
                continue
            e2 = I(v)
        else:
            k2, m2 = rng.choice([1, 2, -1, -2]), rng.choice([-3, -2, -1, 1, 2, 3, 4])
            e2 = sp.expand(u2 * (k2 * _X + m2))
        e1 = sp.expand(u1 * (k1 * _X + m1))
        diff = sp.expand(e1 - e2)
        if sp.degree(diff, _X) != 1:
            continue
        end = sp.solve(diff, _X)[0]
        if end.q > 3 or abs(end) > 4:
            continue
        op = rng.choice(["<", "<=", ">", ">="])
        sol = _linear_solution(e1, e2, op)
        break
    count = _count_on_segment(sol)

    dec = rng.random() < 0.5
    left = rf"{_simple_base_tex(p, u1, dec)}^{{{_lin(k1, m1)}}}"
    if constant_right:
        right = _num(R(p) ** v, dec=dec)
    else:
        right = rf"{_simple_base_tex(p, u2, dec)}^{{{_lin(k2, m2)}}}"
    tex = f"{left} {_OP_TEX[op]} {right}"

    def carry_sol(prev):
        own1, own2 = prev.get("left"), prev.get("right")
        if own1 is None or own2 is None:
            return None
        try:
            own1, own2 = sp.sympify(own1), sp.sympify(own2)
            if not (sp.expand(own1 - e1) == 0 or sp.expand(own2 - e2) == 0):
                return None              # обидва показники вигадані – не переносимо
            return _linear_solution(own1, own2, op)
        except (TypeError, ValueError, sp.PolynomialError):
            return None

    def carry_count(prev):
        # лише з променя, як і правильна відповідь: інакше будь-який сталий
        # проміжок разом зі «своєю» кількістю цілих давав би бал
        own = prev.get("sol")
        if own is None or same_set(own, sol) or not _is_ray(own):
            return None
        try:
            return I(_count_on_segment(own))
        except (TypeError, ValueError):
            return None

    return Question(
        key="ei_simple",
        statement=(
            rf"Розв'яжіть нерівність ${tex}$, звівши обидві частини до степенів "
            rf"з основою ${p}$."
            + "\n" + rf"1) Ліва частина дорівнює ${p}^{{\square}}$. Який показник?"
            + "\n" + rf"2) Права частина дорівнює ${p}^{{\square}}$. Який показник?"
            + "\n" + "3) Запишіть множину розв'язків нерівності."
            + "\n" + r"4) Скільки цілих чисел із відрізка $[-5;\ 5]$ є її розв'язками?"
            + "\n" + "(Показники – вирази з x: 2x-4, -3(2-x). Розв'язок – "
            "проміжком: (-∞; 2] чи [1/2; +∞).)"
            + "\n" + "(Як ввести нескінченність: ∞ або дві літери oo (+∞ – це +oo). "
            "На «⌨ Клавіатурі» під полями є кнопки [ ] ; ∞.)"
        ),
        parts=[
            Part("left", "1) показник лівої частини:", e1, kind="expr", points=1),
            Part("right", "2) показник правої частини:", e2, kind="expr", points=1),
            Part("sol", "3) розв'язок:", sol, kind="interval", points=1,
                 carry=carry_sol, carry_from=("left", "right")),
            Part("count", "4) цілих розв'язків на $[-5;\\ 5]$:", I(count), points=1,
                 carry=carry_count, carry_from=("sol",)),
        ],
        seconds=240,
        params={"p": p, "u": [str(u1), str(u2)], "op": op, "tex": tex},
    )


_QE_BASES = [(I(2), "2", False), (I(3), "3", False), (I(5), "5", False),
             (R(3, 5), r"0{,}6", True), (R(1, 2), r"0{,}5", True),
             (R(3, 7), r"\left(\frac{3}{7}\right)", False),
             (R(1, 3), r"\left(\frac{1}{3}\right)", False),
             (R(2, 3), r"\left(\frac{2}{3}\right)", False)]


@template("ei_quadratic_exp")
def _ei_quadratic_exp(rng: random.Random) -> Question:
    """Тричлен у показнику: b^{x^2 + Bx + C} op b^D (3.4–3.5; Перевірте себе, №4).

    Розв'язок – проміжок між коренями або об'єднання двох променів, залежно
    від знака і від того, більша основа за одиницю чи менша. Другий пункт –
    скільки цілих чисел відрізка [-5; 5] є розв'язками: перевіряє, що
    студент розуміє власну відповідь (і переноситься з неї, carry).
    """
    while True:
        b, b_tex, dec = rng.choice(_QE_BASES)
        r1, r2 = sorted(rng.sample(range(-4, 5), 2))
        c_shown = rng.choice([0, 0, -1, 1, -2, 2])
        # x^2 + Bx + c_shown op D  <=>  (x - r1)(x - r2) op 0
        bb = -(r1 + r2)
        d = c_shown - r1 * r2
        if abs(d) > 3:
            continue
        rhs = b**d
        if max(rhs.p, rhs.q) > 125:
            continue
        op = rng.choice(["<", "<=", ">", ">="])
        quad_op = op if b > 1 else _FLIP[op]
        break
    closed = quad_op in ("<=", ">=")
    if quad_op in ("<", "<="):
        sol = sp.Interval(r1, r2, not closed, not closed)
    else:
        sol = sp.Union(sp.Interval(-sp.oo, r1, True, not closed),
                       sp.Interval(r2, sp.oo, not closed, True))
    sol_text = set_text(sol)
    count = sum(1 for n in range(-5, 6) if sol.contains(n) == sp.true)

    if d == 0:
        rhs_tex = "1"
    elif d == 1:
        rhs_tex = b_tex if not b_tex.startswith(r"\left") else _num(b)
    else:
        rhs_tex = _num(rhs, dec=dec)
    tex = rf"{b_tex}^{{{_quad(bb, c_shown)}}} {_OP_TEX[op]} {rhs_tex}"

    def carry_count(prev):
        own = prev.get("sol")
        if own is None or same_set(own, sol_text):
            return None
        try:
            # лише з «близької» відповіді – зі спільним кінцем (типова помилка:
            # не перевернув знак, і проміжок став об'єднанням з тими ж коренями);
            # сталий проміжок зі «своєю» кількістю цілих бала не дає
            if not (_ends(own) & {I(r1), I(r2)}):
                return None
            return I(_count_on_segment(own))
        except (TypeError, ValueError):
            return None

    return Question(
        key="ei_quadratic_exp",
        statement=(
            rf"Розв'яжіть нерівність ${tex}$."
            + "\n" + "1) Запишіть множину розв'язків."
            + "\n" + r"2) Скільки цілих чисел із відрізка $[-5;\ 5]$ є "
            "розв'язками цієї нерівності?"
            + "\n" + _HINT_SET
        ),
        parts=[
            Part("sol", "1) розв'язок:", sol_text, kind="interval", points=1),
            Part("count", "2) цілих розв'язків на $[-5;\\ 5]$:", I(count), points=1,
                 carry=carry_count, carry_from=("sol",)),
        ],
        seconds=220,
        params={"b": str(b), "roots": [r1, r2], "c": c_shown, "d": d, "op": op,
                "tex": tex},
    )


@template("ei_domain")
def _ei_domain(rng: random.Random) -> Question:
    """Область визначення через показникову нерівність (3.8–3.9; Перевірте себе, №1).

    1) корінь із (b^{x+m} - c) або (c - b^{x+m}) – нестрога нерівність;
    2) те саме з основою іншого типу (більшою / меншою за одиницю) і коренем
       у знаменнику – нерівність строга;
    3) дріб k / (b^{x+m} - c): виключається одна точка, відповідь –
       об'єднання двох променів.
    """
    def one(base_below_one: bool, strict: bool):
        while True:
            if base_below_one:
                b, b_tex, dec = rng.choice([(R(1, 2), r"\left(\frac{1}{2}\right)", False),
                                            (R(1, 4), r"0{,}25", True),
                                            (R(1, 3), r"\left(\frac{1}{3}\right)", False),
                                            (R(1, 5), r"0{,}2", True)])
            else:
                b, b_tex, dec = rng.choice([(I(2), "2", False), (I(3), "3", False),
                                            (I(5), "5", False), (I(6), "6", False)])
            m = rng.choice([-4, -3, -2, -1, 0, 1, 2, 3])
            e = rng.choice([-2, -1, 0, 1, 2, 3])
            c = b**e
            if c.p > 250 or c.q > 250:
                continue
            flip_sides = rng.random() < 0.5        # c - b^{...} замість b^{...} - c
            # b^{x+m} >= c (або <= при flip_sides) -> x + m >= e чи <= e
            want = "<=" if flip_sides else ">="
            if base_below_one:
                want = _FLIP[want]
            if strict:
                want = want[0]
            power = rf"{b_tex}^{{{_lin(1, m)}}}"
            radicand = (rf"{_num(c, dec=dec)} - {power}" if flip_sides
                        else rf"{power} - {_num(c, dec=dec)}")
            return radicand, _ray(want, I(e - m))

    first_low = rng.random() < 0.5
    rad1, sol1 = one(first_low, strict=False)
    rad2, sol2 = one(not first_low, strict=True)
    k2 = rng.choice([1, 2, 3, 5, 7])
    f1 = rf"\sqrt{{{rad1}}}"
    f2 = rf"\frac{{{k2}}}{{\sqrt{{{rad2}}}}}"

    a3 = rng.choice([2, 3, 5, 7])
    m3 = rng.choice([-3, -2, -1, 1, 2, 3])
    e3 = rng.choice([0, 1, 2]) if a3 < 7 else rng.choice([0, 1])
    point = e3 - m3
    sol3 = set_text(sp.Union(sp.Interval(-sp.oo, point, True, True),
                             sp.Interval(point, sp.oo, True, True)))
    k3 = rng.choice([1, 2, 3, 4, 7])
    f3 = rf"\frac{{{k3}}}{{{a3}^{{{_lin(1, m3)}}} - {a3 ** e3}}}"

    return Question(
        key="ei_domain",
        statement=(
            "Знайдіть область визначення функції."
            + "\n" + rf"1) $f(x) = {f1}$"
            + "\n" + rf"2) $g(x) = {f2}$"
            + "\n" + rf"3) $h(x) = {f3}$"
            + "\n" + _HINT_SET
        ),
        parts=[
            Part("d1", "1) $D(f)$:", sol1, kind="interval", points=1),
            Part("d2", "2) $D(g)$:", sol2, kind="interval", points=1),
            Part("d3", "3) $D(h)$:", sol3, kind="interval", points=1),
        ],
        seconds=220,
        params={"f1": f1, "f2": f2, "f3": f3},
    )


def _sub_solution(t_lo, t_hi, op: str, b):
    """Розв'язок a t^2 + ... op 0 (a > 0, корені t_lo < t_hi) за t = b^x > 0."""
    if op in ("<", "<="):
        lo_t, hi_t = max(t_lo, 0), t_hi              # t між коренями
        if hi_t <= 0:
            return sp.S.EmptySet
        closed = op == "<="
        lo_x = None if lo_t == 0 else sp.log(lo_t, b)
        hi_x = sp.log(hi_t, b)
        # t у (lo_t; hi_t); при 0 < b < 1 межі x міняються місцями
        if b > 1:
            left = -sp.oo if lo_x is None else lo_x
            return sp.Interval(left, hi_x, lo_x is None or not closed, not closed)
        right = sp.oo if lo_x is None else lo_x
        return sp.Interval(hi_x, right, not closed, lo_x is None or not closed)
    closed = op == ">="
    pieces = []
    for t, side in ((t_lo, "below"), (t_hi, "above")):
        if t <= 0:
            if side == "below":
                continue                             # t < t_lo <= 0 – неможливо
            return sp.Interval(-sp.oo, sp.oo) if b > 0 else sp.S.EmptySet
        x = sp.log(t, b)
        if (side == "above") == (b > 1):
            pieces.append(sp.Interval(x, sp.oo, not closed, True))
        else:
            pieces.append(sp.Interval(-sp.oo, x, True, not closed))
    return sp.Union(*pieces)


@template("ei_substitution")
def _ei_substitution(rng: random.Random) -> Question:
    """Нерівність, що зводиться до квадратної заміною t = b^x (задача 3 п.3; 3.12–3.13).

    Корені тричлена – поля 1–2; розв'язок – поле 3. Якщо менший корінь
    від'ємний, умова t > 0 «з'їдає» його (як у задачі 3 п.3); при основі,
    меншій за одиницю, проміжок для x перевертається.
    """
    while True:
        b, b_tex, sq_tex, dec = rng.choice([
            (I(2), "2", "4", False), (I(3), "3", "9", False), (I(5), "5", "25", False),
            (I(7), "7", "49", False), (R(1, 2), r"0{,}5", r"0{,}25", True),
            (R(1, 3), r"\left(\frac{1}{3}\right)", r"\left(\frac{1}{9}\right)", False)])
        k_hi = rng.choice([0, 1, 2, -1])
        t_hi = b**k_hi
        if max(t_hi.p, t_hi.q) > 49:
            continue
        smaller = [k for k in (-1, 0, 1, 2) if b**k < t_hi]
        if smaller and rng.random() < 0.5:
            t_lo = b**rng.choice(smaller)
            if max(t_lo.p, t_lo.q) > 49:
                continue
        else:
            t_lo = I(-rng.choice([1, 2, 3, 4, 5, 6, 8]))
        if not t_lo < t_hi:
            continue
        A, B, C = _int_poly(t_lo, t_hi)
        if max(abs(A), abs(B), abs(C)) > 150:
            continue
        op = rng.choice(["<", "<=", ">", ">="])
        sol = _sub_solution(t_lo, t_hi, op, b)
        if sol == sp.S.EmptySet or sol == sp.Interval(-sp.oo, sp.oo):
            continue
        break
    sol_text = set_text(sol)
    sq_body = rf"{sq_tex}^{{x}}" if rng.random() < 0.6 else rf"{b_tex}^{{2x}}"
    lhs = _join([(A, sq_body), (B, rf"{b_tex}^{{x}}"), (C, "")])

    def carry_sol(prev):
        own = _roots_carry(prev, t_lo, t_hi)
        if own is None or own[1] <= 0:
            return None
        try:
            alt = _sub_solution(own[0], own[1], op, b)
        except (TypeError, ValueError):
            return None
        if alt == sp.S.EmptySet:
            return None
        return alt

    return Question(
        key="ei_substitution",
        statement=(
            rf"Розв'яжіть нерівність ${lhs} {_OP_TEX[op]} 0$ заміною "
            rf"$t = {b_tex}^{{x}}$."
            + "\n" + r"1) Укажіть менший корінь квадратного тричлена відносно $t$."
            + "\n" + r"2) Укажіть більший корінь тричлена."
            + "\n" + r"3) Запишіть множину розв'язків даної нерівності."
            + "\n" + _HINT_SET
        ),
        parts=[
            Part("t_lo", "1) менший корінь:", t_lo, points=1),
            Part("t_hi", "2) більший корінь:", t_hi, points=1),
            Part("sol", "3) розв'язок:", sol_text, kind="interval", points=1,
                 carry=carry_sol, carry_from=("t_lo", "t_hi")),
        ],
        seconds=250,
        params={"b": str(b), "t": [str(t_lo), str(t_hi)], "op": op,
                "coeffs": [A, B, C], "lhs": lhs},
    )
