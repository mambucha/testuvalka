"""Показникова функція, рівняння й нерівності – §1 «Математики 11» Мерзляка.

Обсяг – пункти 1–3 підручника:
  * п.1 «Показникова функція та її властивості»: графіки y = a^x при a > 1
    і 0 < a < 1, монотонність (порівняння степенів, вправи 1.6–1.9), область
    значень (1.18), найбільше й найменше значення на відрізку (1.14–1.17);
  * п.2 «Показникові рівняння»: зведення до спільної основи (2.1–2.2),
    винесення спільного множника (2.3–2.4, 2.9–2.10), заміна t = a^x
    (2.5–2.6, 2.11–2.12), однорідні (2.19–2.20);
  * п.3 «Показникові нерівності»: найпростіші з основою більшою й меншою
    за одиницю (3.2–3.5), цілі розв'язки (3.6–3.7), область визначення
    (3.8–3.9), заміна (3.12–3.13).

ПРО ВИГЛЯД ВІДПОВІДЕЙ. Розв'язок нерівності – МНОЖИНА, і вводиться вона так,
як у зошиті: проміжком (-oo; 2], [1; 3) чи об'єднанням (Part.kind
"interval", розбір у engine.parse_set). Головна пастка теми – основа,
менша за одиницю, перевертає знак нерівності; вона тут у кожному завданні
на нерівності, і здогадатися про неї з вигляду відповіді не можна.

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
_HINT_SET = ("(Розв'язок записуйте проміжком: (-oo; 2], [1; 3) або "
             "(-oo; -1) U (1; +oo). Нескінченність – oo або ∞. "
             "Дроби – як 3/2.)")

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

# Чотири графіки на одному рисунку. Набори підібрано так, щоб усі криві
# читалися на сітці: при x = 1 (або x = -1) вони проходять через 2, 3 чи 4.
_GRAPH_SETS = [
    (I(2), I(3), R(1, 2), R(1, 3)),
    (I(2), I(4), R(1, 2), R(1, 4)),
]

# Формули, що задають ту саму функцію b^x, але не показують b напряму:
# щоб упізнати графік, треба перетворити степінь (a^{kx} = (a^k)^x).
_DISGUISE = {
    (2, 1): [r"\left(\frac{1}{2}\right)^{-x}", r"0{,}5^{-x}", r"4^{\frac{x}{2}}",
             r"8^{\frac{x}{3}}", r"\left(\sqrt{2}\right)^{2x}"],
    (3, 1): [r"\left(\frac{1}{3}\right)^{-x}", r"9^{\frac{x}{2}}",
             r"27^{\frac{x}{3}}", r"\left(\sqrt{3}\right)^{2x}"],
    (4, 1): [r"2^{2x}", r"\left(\frac{1}{2}\right)^{-2x}", r"0{,}25^{-x}",
             r"16^{\frac{x}{2}}"],
    (1, 2): [r"2^{-x}", r"4^{-\frac{x}{2}}", r"\left(\frac{1}{4}\right)^{\frac{x}{2}}",
             r"8^{-\frac{x}{3}}", r"\left(\sqrt{2}\right)^{-2x}"],
    (1, 3): [r"3^{-x}", r"9^{-\frac{x}{2}}", r"\left(\frac{1}{9}\right)^{\frac{x}{2}}",
             r"27^{-\frac{x}{3}}"],
    (1, 4): [r"4^{-x}", r"2^{-2x}", r"0{,}5^{2x}",
             r"\left(\frac{1}{16}\right)^{\frac{x}{2}}"],
}

_COLORS = {1: "#2f6df6", 2: "#d23f3f", 3: "#1f9d55", 4: "#8e44ad"}


def _key(b) -> tuple[int, int]:
    b = sp.nsimplify(b)
    return int(b.p), int(b.q)


def _badge_spot(b, steeper: bool) -> tuple[float, float]:
    """Місце номерка: на рівні y біля своєї кривої, з ЗОВНІШНЬОГО боку пари.

    Дві зростаючі криві розходяться догори; номерок крутішої ставимо ліворуч
    від неї, положистішої – праворуч, тож між кривими номерків немає і
    плутати їх нема з чим. Спадні – дзеркально.
    """
    f = float(b)
    y = 5.0 if steeper else 3.6
    x = math.log(y) / math.log(f)
    shift = 0.55 if (f > 1) != steeper else -0.55
    return round(x + shift, 3), y


@template("ex_graphs")
def _graphs(rng: random.Random) -> Question:
    """ІНТЕРАКТИВ: чотири графіки y = b^x, номерки клікабельні (п.1).

    1–2) упізнати графік за формулою, записаною «перевдягненою» основою
         (2^{-x}, 9^{x/2}, 0,5^{-x}): треба звести до вигляду b^x і згадати,
         що при b > 1 функція зростає, а при 0 < b < 1 – спадає;
    3) найбільше чи найменше значення ще однієї з цих функцій на відрізку –
       з монотонності, як у задачі 2 п.1 і вправах 1.14–1.15.
    """
    bases = list(rng.choice(_GRAPH_SETS))
    numbers = [1, 2, 3, 4]
    rng.shuffle(numbers)
    label = dict(zip([_key(b) for b in bases], numbers))
    asked = rng.sample(bases, 3)
    b1, b2, b3 = asked
    f1, f2, f3 = (rng.choice(_DISGUISE[_key(b)]) for b in asked)

    # 3) відрізок [m; n], найбільше чи найменше значення
    while True:
        m = rng.randint(-3, 2)
        n = rng.randint(m + 1, min(3, m + 4))
        want_max = rng.random() < 0.5
        lo_val, hi_val = sorted([b3**m, b3**n])
        value = hi_val if want_max else lo_val
        if value == 1 or value in (m, n):
            continue
        if not (R(1, 27) <= value <= 27):
            continue
        break

    curves, badges = [], []
    inc = sorted([b for b in bases if b > 1])
    dec = sorted([b for b in bases if b < 1], reverse=True)
    for group in (inc, dec):
        flat, steep = group
        for b, steeper in ((flat, False), (steep, True)):
            num = label[_key(b)]
            fb = float(b)
            curves.append((lambda x, fb=fb: fb**x, -6, 6, _COLORS[num]))
            x, y = _badge_spot(b, steeper)
            badges.append((x, y, str(num), _COLORS[num]))

    word = "найбільше" if want_max else "найменше"
    return Question(
        key="ex_graphs",
        statement=(
            "На рисунку – графіки чотирьох показникових функцій. Номерки біля "
            "графіків можна клацати: номер впишеться в поле, де стоїть курсор."
            + "\n" + rf"1) Укажіть номер графіка функції $y = {f1}$."
            + "\n" + rf"2) Укажіть номер графіка функції $y = {f2}$."
            + "\n" + rf"3) Знайдіть {word} значення функції $y = {f3}$ "
            rf"на відрізку $[{m};\ {n}]$."
            + "\n" + _HINT_NUM
        ),
        parts=[
            Part("g1", "1) номер графіка:", I(label[_key(b1)]), points=1),
            Part("g2", "2) номер графіка:", I(label[_key(b2)]), points=1),
            Part("extremum", f"3) {word} значення:", value, points=1),
        ],
        seconds=200,
        svg=coordinate_plane(curves=curves, badges=badges),
        params={"bases": [str(b) for b in bases], "labels": numbers,
                "asked": [str(b) for b in asked], "m": m, "n": n,
                "want_max": want_max, "formulas": [f1, f2, f3]},
    )


# Порівняння степенів (1.6–1.9): основа більша чи менша за одиницю – і в
# дробовому вигляді, і десятковому, і через pi чи корінь.
_ORDER_BASES = [
    (R(7, 9), r"\left(\frac{7}{9}\right)"),
    (R(3, 10), r"0{,}3"),
    (R(4, 5), r"0{,}8"),
    (R(2, 3), r"\left(\frac{2}{3}\right)"),
    (sp.pi / 4, r"\left(\frac{\pi}{4}\right)"),
    (R(4, 3), r"\left(\frac{4}{3}\right)"),
    (R(6, 5), r"1{,}2"),
    (sp.sqrt(2), r"\left(\sqrt{2}\right)"),
    (R(11, 7), r"\left(1\frac{4}{7}\right)"),
    (sp.pi, r"\pi"),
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


def _range_of(power_lo, power_hi, lo_open, hi_open, c, minus):
    """Область значень c ± P, де P пробігає проміжок (power_lo; power_hi)."""
    if minus:
        return _interval(c - power_hi, c - power_lo, hi_open, lo_open)
    return _interval(power_lo + c, power_hi + c, lo_open, hi_open)


@template("ex_properties")
def _properties(rng: random.Random) -> Question:
    """Властивості показникової функції (п.1).

    1) ІНТЕРАКТИВ: три степені однієї основи – клацнути картки в порядку
       зростання. При основі, меншій за одиницю, порядок показників
       перевертається – саме це й перевіряється (1.6–1.7);
    2) область значень y = ±b^x + c чи y = ±b^{|x|} + c (1.18) – проміжком;
       з модулем при 0 < b < 1 виходить (c; c + 1], а не [c + 1; +∞);
    3–4) на якому відрізку функція досягає даних найбільшого й найменшого
       значень (1.16–1.17) – обернена до задачі 2 п.1.
    """
    # 1) порядок зростання
    base, base_tex = rng.choice(_ORDER_BASES)
    while True:
        exps = rng.sample(_ORDER_EXPS, 3)
        vals = sorted(float(e) for e, _ in exps)
        if min(b - a for a, b in zip(vals, vals[1:])) >= 0.25:
            break
    chips = []
    for n, (e, tex) in enumerate(exps, 1):
        chips.append((n, "1" if tex is None else f"{base_tex}^{{{tex}}}"))
    ranked = sorted(range(3), key=lambda i: float(base ** exps[i][0]))
    code = I(int("".join(str(i + 1) for i in ranked)))

    # 2) область значень
    b2, b2_tex = rng.choice([(I(2), "2"), (I(3), "3"), (I(5), "5"),
                             (R(1, 2), r"\left(\frac{1}{2}\right)"),
                             (R(1, 5), r"0{,}2"), (R(1, 3), r"\left(\frac{1}{3}\right)")])
    shape = rng.choice(["plus", "minus", "abs_plus", "abs_minus"])
    c = rng.choice([-6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6])
    use_abs = shape.startswith("abs")
    minus = shape.endswith("minus")
    power = rf"{b2_tex}^{{|x|}}" if use_abs else rf"{b2_tex}^{{x}}"
    if use_abs and b2 > 1:
        rng_set = _range_of(I(1), sp.oo, False, True, c, minus)
    elif use_abs:
        rng_set = _range_of(I(0), I(1), True, False, c, minus)
    else:
        rng_set = _range_of(I(0), sp.oo, True, True, c, minus)
    if minus:
        f_tex = f"{c} - {power}"
    else:
        f_tex = f"{power} {'+' if c > 0 else '-'} {abs(c)}"

    # 3–4) відрізок за найбільшим і найменшим значеннями
    while True:
        b3, b3_tex = rng.choice([(I(2), "2"), (I(3), "3"), (I(5), "5"),
                                 (R(1, 2), r"\left(\frac{1}{2}\right)"),
                                 (R(1, 3), r"\left(\frac{1}{3}\right)")])
        m = rng.randint(-3, 2)
        n = rng.randint(m + 1, 3)
        top, bottom = max(b3**m, b3**n), min(b3**m, b3**n)
        if top <= 27 and bottom >= R(1, 27):
            break

    return Question(
        key="ex_properties",
        statement=(
            "Властивості показникової функції."
            + "\n" + "1) Розташуйте числа на картках у порядку зростання: "
            "клацайте картки від найменшого числа до найбільшого (номери "
            "допишуться в перше поле; щоб почати знову, зітріть поле)."
            + "\n" + rf"2) Знайдіть область значень функції $y = {f_tex}$."
            + "\n" + rf"3) На якому відрізку $[m;\ n]$ найбільше значення "
            rf"функції $y = {b3_tex}^{{x}}$ дорівнює ${_frac(top)}$, а найменше "
            rf"дорівнює ${_frac(bottom)}$? Укажіть $m$ і $n$."
            + "\n" + "(Порядок – три цифри підряд, напр. 231. Область значень "
            "– проміжком: (-oo; 2] чи (1; +oo); нескінченність – oo або ∞.)"
        ),
        parts=[
            Part("order", "1) номери в порядку зростання:", code, points=1),
            Part("range", "2) область значень:", rng_set, kind="interval", points=1),
            Part("m", "3) $m$ =", I(m), points=1),
            Part("n", "3) $n$ =", I(n), points=1),
        ],
        seconds=230,
        svg=_chips(chips),
        params={"base": str(base), "exps": [str(e) for e, _ in exps],
                # не "shape": цей ключ – механіки слотів (яку задачу дістав студент)
                "range_shape": shape, "b2": str(b2), "c": c, "f_tex": f_tex,
                "b3": str(b3), "m": m, "n": n},
    )


# ==========================================================================
# п.2. Показникові рівняння
# ==========================================================================

def _power_tex(p: int, u: int, dec: bool) -> str:
    """Основа p^u як число (u < 0 – дріб або десятковий)."""
    return _base(R(p) ** u, dec=dec)


def _eq_common_base(rng: random.Random):
    """(p^u)^{kx+m} = p^v: обидві частини – степені однієї основи (2.1–2.2)."""
    while True:
        p = rng.choice([2, 3, 5])
        u = rng.choice([1, 2, 3, -1, -2])
        v = rng.choice([-4, -3, -2, -1, 1, 2, 3, 4, 5])
        k = rng.choice([1, 1, 2, 3])
        m = rng.choice([-3, -2, -1, 0, 0, 1, 2, 3])
        if p ** abs(u) > 27 or p ** abs(v) > 250:
            continue
        if u == 1 and v > 0:        # 2^{x+1} = 8 – надто прямо
            continue
        x = (R(v, u) - m) / k
        if x.q > 3:
            continue
        dec = rng.random() < 0.5
        left = _power_tex(p, u, dec)
        right = _num(R(p) ** v, dec=dec)
        return rf"{left}^{{{_lin(k, m)}}} = {right}", x


def _eq_square_exp(rng: random.Random):
    """Квадратний тричлен у показнику (2.1(8), 2.1(12), 2.2(1), 2.2(9))."""
    while True:
        r1, r2 = sorted(rng.sample(range(-5, 7), 2))
        b, c = -(r1 + r2), r1 * r2
        shape = rng.choice(["one", "same_base", "two_bases"])
        if shape == "one":
            base = rng.choice([r"0{,}4", r"\left(\frac{2}{7}\right)", "3", "5", r"0{,}6"])
            tex = rf"{base}^{{{_quad(b, c)}}} = 1"
        elif shape == "same_base":
            a = rng.choice([2, 3, 5])
            if c == 0 or abs(c) > 4 or a ** abs(c) > 125:
                continue
            tex = rf"{a}^{{{_quad(b, 0)}}} = {_num(R(a) ** (-c))}"
        else:
            a1, a2 = rng.sample([2, 3, 5, 6, 7], 2)
            tex = rf"{a1}^{{{_quad(b, c)}}} = {a2}^{{{_quad(b, c)}}}"
        return tex, I(r1), I(r2)


_PRODUCT_TARGETS = [R(3, 2), R(2, 3), R(5, 2), R(2, 5), R(4, 3), R(3, 4),
                    R(5, 3), R(3, 5)]


def _eq_product(rng: random.Random):
    """(p/q)^x · (r/s)^x = c: добуток степенів з однаковим показником (Перевірте себе, №3)."""
    while True:
        target = rng.choice(_PRODUCT_TARGETS)
        s, t = rng.sample(range(2, 10), 2)
        if math.gcd(s, t) != 1:
            continue
        f2 = R(t, s)
        f1 = target / f2
        if f1.q == 1 or f2.q == 1 or f1 == f2 or target in (f1, f2):
            continue
        if max(f1.p, f1.q, f2.p, f2.q) > 30:
            continue
        k = rng.choice([-3, -2, -1, 2, 3, 4])
        rhs = target**k
        if max(rhs.p, rhs.q) > 125:
            continue
        tex = (rf"\left(\frac{{{f1.p}}}{{{f1.q}}}\right)^{{x}} \cdot "
               rf"\left(\frac{{{f2.p}}}{{{f2.q}}}\right)^{{x}} = {_frac(rhs)}")
        return tex, I(k)


@template("ee_simple")
def _ee_simple(rng: random.Random) -> Question:
    """Найпростіші показникові рівняння (п.2, вправи 2.1–2.2).

    1) звести обидві частини до спільної основи (часто дробової чи
       десяткової) – відповідь буває дробом;
    2) тричлен у показнику: два корені, менший і більший;
    3) добуток степенів з однаковим показником – (ab)^x.
    """
    tex1, x1 = _eq_common_base(rng)
    tex2, lo, hi = _eq_square_exp(rng)
    tex3, x3 = _eq_product(rng)
    return Question(
        key="ee_simple",
        statement=(
            "Розв'яжіть рівняння."
            + "\n" + rf"1) ${tex1}$"
            + "\n" + rf"2) ${tex2}$ – укажіть менший і більший корені."
            + "\n" + rf"3) ${tex3}$"
            + "\n" + _HINT_NUM
        ),
        parts=[
            Part("x1", "1) $x$ =", x1, points=1),
            Part("lo", "2) менший корінь:", lo, points=1),
            Part("hi", "2) більший корінь:", hi, points=1),
            Part("x3", "3) $x$ =", x3, points=1),
        ],
        seconds=240,
        params={"tex1": tex1, "tex2": tex2, "tex3": tex3},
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

def _linear_ineq(rng: random.Random, base_below_one: bool):
    """(p^u)^{kx+m} op p^v -> рядок-проміжок. u < 0, якщо основа менша за 1.

    Розв'язуємо чесно: u(kx + m) op v, ділимо на u·k – і перевертаємо знак,
    коли u·k < 0. Основа < 1 – це саме u < 0.
    """
    while True:
        p = rng.choice([2, 3, 5])
        u = rng.choice([1, 2, 3]) * (-1 if base_below_one else 1)
        v = rng.choice([-4, -3, -2, -1, 1, 2, 3, 4, 5])
        k = rng.choice([1, 2, 3]) if base_below_one else rng.choice([-3, -2, -1, 1, 2, 3])
        m = rng.choice([-4, -3, -2, -1, 0, 1, 2, 3, 4])
        op = rng.choice(["<", "<=", ">", ">="])
        if p ** abs(u) > 27 or p ** abs(v) > 250:
            continue
        if u == 1 and v > 0 and k > 0:
            continue
        end = (R(v, u) - m) / k
        if end.q > 3:
            continue
        dec = rng.random() < 0.5
        left = _power_tex(p, u, dec)
        right = _num(R(p) ** v, dec=dec)
        sol_op = op if u * k > 0 else _FLIP[op]
        tex = rf"{left}^{{{_lin(k, m)}}} {_OP_TEX[op]} {right}"
        return tex, _ray(sol_op, end), {"p": p, "u": u, "v": v, "k": k, "m": m, "op": op}


def _same_base_ineq(rng: random.Random):
    """b^{k1 x + m1} op b^{k2 x + m2}, 0 < b < 1 (3.2(4)): знак перевертається."""
    while True:
        b, b_tex = rng.choice([(R(2, 5), r"0{,}4"), (R(1, 3), r"\left(\frac{1}{3}\right)"),
                               (R(3, 10), r"0{,}3"), (R(5, 7), r"\left(\frac{5}{7}\right)")])
        k1, k2 = rng.sample([-3, -2, -1, 1, 2, 3, 4, 5, 6], 2)
        m1, m2 = rng.choice(range(-5, 6)), rng.choice(range(-5, 6))
        op = rng.choice(["<", "<=", ">", ">="])
        if k1 == k2:
            continue
        end = R(m2 - m1, k1 - k2)
        if end.q > 3:
            continue
        # 0 < b < 1: показник op' протилежний; далі ділимо на (k1 - k2)
        exp_op = _FLIP[op]
        sol_op = exp_op if k1 - k2 > 0 else _FLIP[exp_op]
        tex = rf"{b_tex}^{{{_lin(k1, m1)}}} {_OP_TEX[op]} {b_tex}^{{{_lin(k2, m2)}}}"
        return tex, _ray(sol_op, end), {"b": str(b), "k": [k1, k2], "m": [m1, m2], "op": op}


_COUNT_BASES = [(I(2), "2", False), (I(3), "3", False), (I(5), "5", False),
                (R(1, 2), r"0{,}5", True), (R(1, 3), r"\left(\frac{1}{3}\right)", False),
                (R(1, 5), r"0{,}2", True)]


def _count_between(rng: random.Random):
    """c1 op1 b^{x+m} op2 c2 – скільки цілих розв'язків (3.6)."""
    while True:
        b, b_tex, dec = rng.choice(_COUNT_BASES)
        m = rng.choice([-4, -3, -2, -1, 1, 2, 3, 4])
        e_a, e_b = sorted(rng.sample(range(-3, 4), 2))
        if not 3 <= e_b - e_a <= 5:
            continue
        if max(float(b) ** e_a, float(b) ** e_b) > 250 or min(float(b) ** e_a, float(b) ** e_b) < 1 / 250:
            continue
        op1, op2 = rng.choice(["<", "<="]), rng.choice(["<", "<="])
        # Ліве число в записі менше за праве. При b > 1 це b^{e_a} < b^{e_b},
        # і x + m лежить між e_a та e_b у тому ж порядку; при b < 1 – навпаки.
        if b > 1:
            left, right = b**e_a, b**e_b
            lo, hi, lo_open, hi_open = e_a - m, e_b - m, op1 == "<", op2 == "<"
        else:
            left, right = b**e_b, b**e_a
            lo, hi, lo_open, hi_open = e_a - m, e_b - m, op2 == "<", op1 == "<"
        count = sum(1 for n in range(lo, hi + 1)
                    if (n > lo or not lo_open) and (n < hi or not hi_open))
        if count < 3:
            continue
        tex = (rf"{_num(left, dec=dec)} {_OP_TEX[op1]} {b_tex}^{{{_lin(1, m)}}} "
               rf"{_OP_TEX[op2]} {_num(right, dec=dec)}")
        return tex, I(count), {"b": str(b), "m": m, "left": str(left),
                               "right": str(right), "ops": [op1, op2]}


@template("ei_simple")
def _ei_simple(rng: random.Random) -> Question:
    """Найпростіші показникові нерівності (теорема 3.1; 3.2–3.4, 3.6).

    1) основа більша за одиницю (зате коефіцієнт при x буває від'ємним);
    2) основа менша за одиницю – знак перевертається (пастка п.3);
    3) подвійна нерівність: скільки цілих розв'язків.
    """
    tex1, sol1, p1 = _linear_ineq(rng, base_below_one=False)
    if rng.random() < 0.5:
        tex2, sol2, p2 = _linear_ineq(rng, base_below_one=True)
    else:
        tex2, sol2, p2 = _same_base_ineq(rng)
    tex3, count, p3 = _count_between(rng)
    return Question(
        key="ei_simple",
        statement=(
            "Розв'яжіть нерівності."
            + "\n" + rf"1) ${tex1}$"
            + "\n" + rf"2) ${tex2}$"
            + "\n" + rf"3) Скільки цілих розв'язків має нерівність ${tex3}$?"
            + "\n" + _HINT_SET
        ),
        parts=[
            Part("s1", "1) розв'язок:", sol1, kind="interval", points=1),
            Part("s2", "2) розв'язок:", sol2, kind="interval", points=1),
            Part("count", "3) цілих розв'язків:", count, points=1),
        ],
        seconds=240,
        params={"first": p1, "second": p2, "third": p3, "tex1": tex1,
                "tex2": tex2, "tex3": tex3},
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
            return I(sum(1 for n in range(-5, 6) if as_set(own).contains(n) == sp.true))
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
