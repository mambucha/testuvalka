"""Логарифм і його властивості – п.4 §1 «Математики 11» Мерзляка.

Обсяг – рівно п.4 (логарифмічну функцію, логарифмічні рівняння й
нерівності – п.5–7 – ще не вивчали, тож їх тут немає):
  * означення логарифма й обчислення за ним (4.1–4.6), зокрема з дробовою
    чи десятковою основою, коренями й десятковим логарифмом; знаходження
    числа чи основи за значенням логарифма (4.7–4.8);
  * основна логарифмічна тотожність (4.11–4.12, 4.15–4.16, задача 2);
  * логарифм добутку, частки, степеня, перехід до іншої основи (4.13–4.14,
    4.17–4.27, задача 3);
  * показникові рівняння, корінь яких – логарифм (задача 1 п.4; 4.9–4.10),
    і знаходження x за рівністю з логарифмами (4.19–4.20).

ПРО ВИГЛЯД ВІДПОВІДІ. Парсер рушія знає логарифми (log_2(8), lg(100), ln),
а звіряє значення, тож переписана умова «log_6(108) - log_6(3)» дорівнювала
б еталону. Тому поля «обчисліть» ВІДМОВЛЯЮТЬ у прийомі вводу з логарифмом
(reject): обчислити – це і є задача. І навпаки, там, де корінь рівняння –
логарифм (6^x = 2), відповідь МУСИТЬ бути логарифмом, а не наближеним
десятковим: точний запис – частина вміння.
"""

import math
import random
import re

import sympy as sp

from engine import Part, Question, template

R = sp.Rational
I = sp.Integer

_LOG_RE = re.compile(r"log|lg|ln|exp", re.IGNORECASE)

_HINT_NUM = "(Відповіді – числа: дроби вводьте як 3/2 чи -1/4.)"
_HINT_LOG = ("(Логарифм вводьте так: log_6(2) – це $\\log_6 2$; основу-дріб "
             "беріть у дужки: log_(1/3)(5) – це $\\log_{1/3} 5$; десятковий – "
             "lg(5).)\n"
             "(На «⌨ Клавіатурі» під полями є кнопки $\\log_a$ і lg: $\\log_a$ "
             "вставить log_, далі допишіть основу й аргумент.)")


def _plain(_value, raw: str):
    """Відповідь – число: логарифмів у вводі бути не має."""
    if _LOG_RE.search(raw):
        return "обчисліть значення: логарифм у відповіді лишати не можна"
    return None


def _must_log(_value, raw: str):
    """Корінь – логарифм: наближене десяткове не приймаємо."""
    if not _LOG_RE.search(raw):
        return "запишіть точну відповідь через логарифм, напр. log_6(2)"
    return None


def _frac(r) -> str:
    r = sp.nsimplify(r)
    if r.q == 1:
        return str(r.p)
    sign = "-" if r < 0 else ""
    return rf"{sign}\frac{{{abs(r.p)}}}{{{r.q}}}"


def _dec(r) -> str:
    """Скінченний десятковий дріб з комою: 1/1000 -> 0{,}001."""
    r = sp.nsimplify(r)
    k = 0
    while (r * 10**k).q != 1:
        k += 1
    digits = str(abs(int(r * 10**k))).rjust(k + 1, "0")
    whole, frac = (digits[:-k], digits[-k:]) if k else (digits, "")
    return ("-" if r < 0 else "") + whole + (r"{,}" + frac if frac else "")


def _log(base: str, arg: str) -> str:
    """\\log_{base} arg; основа 10 – десятковий lg."""
    if base == "10":
        return rf"\lg {arg}"
    return rf"\log_{{{base}}} {arg}"


def _coef(c) -> str:
    """Коефіцієнт перед логарифмом: 1 не пишемо, дріб – \\frac."""
    c = sp.nsimplify(c)
    if c == 1:
        return ""
    if c == -1:
        return "-"
    return _frac(c)


# --------------------------------------------------------------------------
# Означення логарифма
# --------------------------------------------------------------------------

def _def_integer_base(rng: random.Random):
    """log_b (1/b^k) – ціла основа, дробовий аргумент, від'ємна відповідь."""
    while True:
        b = rng.choice([2, 3, 4, 5, 6, 7])
        k = rng.choice([-5, -4, -3, -2])
        if b ** -k > 625:
            continue
        return _log(str(b), rf"\frac{{1}}{{{b ** -k}}}"), I(k)


def _def_fraction_base(rng: random.Random):
    """Основа – дріб чи десятковий (1/3, 0,2): log_{1/3} 81, log_{0,2} 125."""
    while True:
        inv, base_tex = rng.choice([(2, r"\frac{1}{2}"), (3, r"\frac{1}{3}"),
                                    (5, r"0{,}2"), (2, r"0{,}5"), (4, r"\frac{1}{4}"),
                                    (5, r"\frac{1}{5}")])
        k = rng.choice([-5, -4, -3, -2, 2, 3, 4])
        if inv ** abs(k) > 625:
            continue
        # (1/inv)^k: при k < 0 це ціле inv^|k|, при k > 0 – дріб 1/inv^k
        arg = str(inv ** -k) if k < 0 else rf"\frac{{1}}{{{inv ** k}}}"
        return _log(base_tex, arg), I(k)


# Корені й десятковий логарифм: відповідь дробова чи «велика» за модулем.
_DEF_ROOTS = [
    ("2", r"\sqrt{2}", R(1, 2)), ("2", r"2\sqrt{2}", R(3, 2)),
    ("2", r"\frac{1}{\sqrt{2}}", R(-1, 2)), ("3", r"\sqrt{3}", R(1, 2)),
    ("3", r"3\sqrt{3}", R(3, 2)), ("4", "8", R(3, 2)), ("8", "2", R(1, 3)),
    ("8", "4", R(2, 3)), ("9", "27", R(3, 2)), ("27", "9", R(2, 3)),
    ("25", "125", R(3, 2)), ("16", "8", R(3, 4)), (r"\sqrt{3}", "9", I(4)),
    (r"\sqrt{2}", "8", I(6)), (r"\sqrt{5}", "25", I(4)), ("2", r"\sqrt[3]{4}", R(2, 3)),
    (r"\frac{1}{3}", r"\sqrt[3]{3}", R(-1, 3)), (r"\frac{1}{2}", r"4\sqrt{2}", R(-5, 2)),
]


def _def_root_or_lg(rng: random.Random):
    if rng.random() < 0.4:
        k = rng.choice([-5, -4, -3, -2, 3, 4, 5])
        arg = _dec(R(10) ** k) if k < 0 else str(10**k)
        return _log("10", arg), I(k)
    base, arg, k = rng.choice(_DEF_ROOTS)
    return _log(base, arg), k


# Знайти число чи основу за значенням логарифма (4.7–4.8).
_DEF_REVERSE = [
    ("number", "7", I(-1), R(1, 7)), ("number", "4", R(1, 2), I(2)),
    ("number", r"\sqrt{3}", I(6), I(27)), ("number", r"0{,}2", I(-3), I(125)),
    ("number", "6", I(2), I(36)), ("number", r"\sqrt[3]{5}", I(3), I(5)),
    ("number", "9", R(3, 2), I(27)), ("number", r"\frac{1}{2}", I(-4), I(16)),
    ("number", "2", I(-3), R(1, 8)), ("number", "16", R(-1, 4), R(1, 2)),
    ("base", "81", I(4), I(3)), ("base", "9", I(2), I(3)), ("base", "11", I(-1), R(1, 11)),
    ("base", "125", I(3), I(5)), ("base", "32", I(5), I(2)), ("base", "8", I(-3), R(1, 2)),
    ("base", "64", I(3), I(4)), ("base", r"\frac{1}{16}", I(2), R(1, 4)),
    ("base", "27", R(3, 2), I(9)), ("base", "4", R(2, 3), I(8)),
]


@template("lg_definition")
def _lg_definition(rng: random.Random) -> Question:
    """Означення логарифма (п.4; 4.1–4.8).

    1) ціла основа, аргумент-дріб – відповідь від'ємна;
    2) основа – дріб чи десятковий дріб;
    3) десятковий логарифм або корені (відповідь дробова);
    4) обернене: за значенням логарифма знайти число або основу.
    """
    t1, a1 = _def_integer_base(rng)
    while True:
        t2, a2 = _def_fraction_base(rng)
        if a2 != a1:
            break
    while True:
        t3, a3 = _def_root_or_lg(rng)
        if a3 not in (a1, a2):
            break
    kind, shown, value, answer = rng.choice(_DEF_REVERSE)
    if kind == "number":
        q4 = (rf"4) За означенням логарифма знайдіть число $c$, якщо "
              rf"${_log(shown, 'c')} = {_frac(value)}$.")
        lbl4 = "4) $c$ ="
    else:
        q4 = (rf"4) За означенням логарифма знайдіть основу $a$, якщо "
              rf"$\log_{{a}} {shown} = {_frac(value)}$.")
        lbl4 = "4) $a$ ="
    return Question(
        key="lg_definition",
        statement=(
            "Обчисліть за означенням логарифма."
            + "\n" + rf"1) ${t1}$" + r"$\qquad$" + rf"2) ${t2}$" + r"$\qquad$"
            + rf"3) ${t3}$"
            + "\n" + q4
            + "\n" + _HINT_NUM
        ),
        parts=[
            Part("v1", "1)", a1, points=1, reject=_plain),
            Part("v2", "2)", a2, points=1, reject=_plain),
            Part("v3", "3)", a3, points=1, reject=_plain),
            Part("v4", lbl4, answer, points=1, reject=_plain),
        ],
        seconds=210,
        params={"t1": t1, "t2": t2, "t3": t3, "reverse": [kind, shown, str(value)]},
    )


# --------------------------------------------------------------------------
# Основна логарифмічна тотожність
# --------------------------------------------------------------------------

def _id_multiple(rng):
    """a^{k log_a b} = b^k (7^{2 log_7 2} = 4)."""
    while True:
        a = rng.choice([2, 3, 5, 6, 7])
        b = rng.choice([x for x in (2, 3, 4, 5, 10) if x != a])
        k = rng.choice([2, 3, -1, -2])
        v = R(b) ** k
        if max(v.p, v.q) <= 125:
            return rf"{a}^{{{_coef(k)}{_log(str(a), str(b))}}}", v


def _id_shift(rng):
    """a^{m + log_a b} = a^m b (6^{1 + log_6 5} = 30)."""
    while True:
        a = rng.choice([2, 3, 5, 6, 10])
        b = rng.choice([x for x in (3, 5, 7, 11) if x != a])
        m = rng.choice([-2, -1, 1, 2, 3])
        v = R(a) ** m * b
        if max(v.p, v.q) > 1000:
            continue
        lg = _log(str(a), str(b))
        exp = rf"{m} + {lg}" if m > 0 else rf"{lg} - {-m}"
        return rf"{a}^{{{exp}}}", v


def _id_power_base(rng):
    """(a^j)^{log_a b} = b^j (25^{log_5 3} = 9, (1/3)^{log_3 6} = 1/6)."""
    while True:
        a = rng.choice([2, 3, 5])
        j = rng.choice([2, 3, -1, -2])
        b = rng.choice([x for x in (2, 3, 5, 6, 7) if x != a])
        base = R(a) ** j
        v = R(b) ** j
        if max(base.p, base.q) > 125 or max(v.p, v.q) > 343:
            continue
        base_tex = str(base) if base.q == 1 else rf"\left(\frac{{1}}{{{base.q}}}\right)"
        return rf"{base_tex}^{{{_log(str(a), str(b))}}}", v


def _id_root(rng):
    """a^{log_{a^2} b} = √b (3^{log_9 25} = 5) або a^{½ log_a b}."""
    a = rng.choice([2, 3, 5, 6])
    c = rng.choice([x for x in (3, 5, 7, 2, 10) if x != a])
    if rng.random() < 0.5:
        return rf"{a}^{{{_log(str(a * a), str(c * c))}}}", I(c)
    return rf"{a}^{{\frac{{1}}{{2}}{_log(str(a), str(c * c))}}}", I(c)


def _id_combo(rng):
    """a^{2 log_a b - log_a c} = b^2 / c."""
    a = rng.choice([2, 3, 5, 7])
    b, c = rng.sample([x for x in (2, 3, 4, 5, 6) if x != a], 2)
    return (rf"{a}^{{2{_log(str(a), str(b))} - {_log(str(a), str(c))}}}",
            R(b * b, c))


@template("lg_identity")
def _lg_identity(rng: random.Random) -> Question:
    """Основна логарифмічна тотожність a^{log_a b} = b (п.4; 4.11–4.16, задача 2).

    Три вирази з різних родин: множник перед логарифмом, доданок у
    показнику, основа-степінь, основа-квадрат під логарифмом, комбінація.
    Голе a^{log_a b} не дається – воно відповідає саме себе.
    """
    families = rng.sample([_id_multiple, _id_shift, _id_power_base, _id_root, _id_combo], 3)
    items = []
    for fam in families:
        while True:
            tex, v = fam(rng)
            if all(v != w for _, w in items):
                break
        items.append((tex, v))
    return Question(
        key="lg_identity",
        statement=(
            r"Обчисліть, використовуючи основну логарифмічну тотожність "
            r"$a^{\log_a b} = b$."
            + "\n" + "".join(
                (r"$\qquad$" if i else "") + rf"{i + 1}) ${tex}$"
                for i, (tex, _) in enumerate(items))
            + "\n" + _HINT_NUM
        ),
        parts=[Part(f"v{i + 1}", f"{i + 1})", v, points=1, reject=_plain)
               for i, (_, v) in enumerate(items)],
        seconds=200,
        params={"items": [tex for tex, _ in items]},
    )


# --------------------------------------------------------------------------
# Властивості логарифмів
# --------------------------------------------------------------------------

def _is_power_of(n, a) -> bool:
    n = sp.nsimplify(n)
    if n.q != 1 or n < 1:
        return False
    n = int(n)
    while n % a == 0:
        n //= a
    return n == 1


def _prop_sum(rng):
    """log_a M ± log_a N (± log_a P) = k: зібрати в один логарифм (4.13–4.14, задача 3).

    Відповідь 1 не даємо (log_15 5 + log_15 3 – надто прямо, і стала «1» в
    усіх полях набирала б бали); різниця буває й від'ємною.
    """
    while True:
        shape = rng.choice(["diff2", "sum2", "three"])
        if shape == "diff2":
            a = rng.choice([2, 3, 5, 6, 7])
            k = rng.choice([2, 3]) if a > 3 else rng.choice([3, 4, 5])
            p = rng.choice([2, 3, 4, 5, 6, 7, 10, 12])
            m = a**k * p
            if _is_power_of(p, a) or m > 2000:
                continue
            if rng.random() < 0.35:              # log_a p - log_a m = -k
                return rf"{_log(str(a), str(p))} - {_log(str(a), str(m))}", I(-k)
            return rf"{_log(str(a), str(m))} - {_log(str(a), str(p))}", I(k)
        if shape == "sum2":
            a = rng.choice([6, 10, 10, 12, 15])
            k = rng.choice([2, 3])
            total = a**k
            if a == 10 and rng.random() < 0.5:
                # десяткові: lg 8 + lg 12,5 = 2 (4.14(1)); lg 0,25 + lg 0,04 = -2
                if rng.random() < 0.4:
                    k = -k
                d = R(2) ** (rng.randint(2, 5) * (1 if k > 0 else -1))
                n = R(10) ** k / d
                if n.q == 1 and d.q == 1:
                    continue
                return rf"\lg {_dec(d)} + \lg {_dec(n)}", I(k)
            divs = [d for d in sp.divisors(total)
                    if 1 < d < total and not _is_power_of(d, a)
                    and not _is_power_of(total // d, a)
                    and max(d, total // d) <= 1000]
            if not divs:
                continue
            d = rng.choice(divs)
            return rf"{_log(str(a), str(d))} + {_log(str(a), str(total // d))}", I(k)
        a = rng.choice([2, 3, 5, 6])
        k = rng.choice([3, 4, 5]) if a == 2 else rng.choice([2, 3, 4])
        p = rng.choice([3, 5, 6, 7, 10, 15])
        if _is_power_of(p, a):
            continue
        prod = a**k * p
        divs = [d for d in sp.divisors(prod)
                if 2 <= d and prod // d >= 2 and d not in (p, prod // p)
                and prod // d != p and not _is_power_of(d, a)
                and not _is_power_of(prod // d, a)]
        if not divs or prod > 1200:
            continue
        m = rng.choice(divs)
        n = prod // m
        return (rf"{_log(str(a), str(m))} + {_log(str(a), str(n))} - "
                rf"{_log(str(a), str(p))}", I(k))


def _prop_coef(rng):
    """α log_a X + β log_a Y = ±k, де a = p·q (2 lg 5 + ½ lg 16 = 2; 4.17(6), 4.18(4)).

    Для десяткового логарифма аргументи бувають десятковими дробами
    (3 lg 0,5 + 3 lg 0,2 = -3) – тоді відповідь від'ємна.
    """
    while True:
        p, q = rng.choice([(2, 3), (2, 5), (2, 5), (3, 5), (2, 7)])
        a = p * q
        k = rng.choice([2, 3, 4])
        negative = a == 10 and rng.random() < 0.45
        terms = []
        for prime in (p, q):
            j = rng.choice([1, 2, 3, 4])
            if prime**j > 625 or (negative and prime**j > 125):
                j = 1
            x = R(1, prime**j) if negative else I(prime**j)
            terms.append((R(k, j), x))
        if terms[0][0] == terms[1][0]:       # різні коефіцієнти – не «k(log p + log q)»
            continue
        tex = " + ".join(rf"{_coef(c)}{_log(str(a), _dec(x))}" for c, x in terms)
        return tex, I(-k if negative else k)


def _prop_change(rng):
    """Перехід до іншої основи: відношення логарифмів чи ланцюжок (4.13(4), 4.27)."""
    if rng.random() < 0.5:
        b, j = rng.choice([(4, 3), (2, 5), (3, 4), (5, 3), (7, 2), (4, R(3, 2)),
                           (9, R(3, 2)), (8, R(2, 3)), (27, R(2, 3)), (4, R(5, 2))])
        top = sp.nsimplify(R(b) ** j)
        c = rng.choice([x for x in (2, 3, 5, 6, 7) if x != b and not _is_power_of(b, x)])
        tex = rf"\frac{{{_log(str(c), str(top))}}}{{{_log(str(c), str(b))}}}"
        return tex, sp.nsimplify(j)
    start, end, value = rng.choice([(4, 32, R(5, 2)), (2, 32, I(5)), (9, 27, R(3, 2)),
                                    (8, 16, R(4, 3)), (3, 81, I(4)), (5, 125, I(3)),
                                    (4, 8, R(3, 2)), (2, 64, I(6))])
    length = rng.choice([2, 3])
    chain = [start + i for i in range(length + 1)]
    if end in chain[1:]:
        chain = chain[:1] + [c for c in chain[1:] if c != end]
    pieces = [_log(str(x), str(y)) for x, y in zip(chain, chain[1:])]
    pieces.append(_log(str(chain[-1]), str(end)))
    return r" \cdot ".join(pieces), value


@template("lg_properties")
def _lg_properties(rng: random.Random) -> Question:
    """Властивості логарифмів (теореми 4.1–4.4 і наслідки).

    1) логарифм добутку / частки: зібрати суму чи різницю в один логарифм;
    2) логарифм степеня: внести коефіцієнти в аргумент (дробові – теж);
    3) перехід до іншої основи: відношення логарифмів або ланцюжок, що
       «телескопічно» згортається.
    """
    t1, a1 = _prop_sum(rng)
    t2, a2 = _prop_coef(rng)
    t3, a3 = _prop_change(rng)
    return Question(
        key="lg_properties",
        statement=(
            "Обчисліть, використовуючи властивості логарифмів."
            + "\n" + rf"1) ${t1}$"
            + "\n" + rf"2) ${t2}$"
            + "\n" + rf"3) ${t3}$"
            + "\n" + _HINT_NUM
        ),
        parts=[
            Part("v1", "1)", a1, points=1, reject=_plain),
            Part("v2", "2)", a2, points=1, reject=_plain),
            Part("v3", "3)", a3, points=1, reject=_plain),
        ],
        seconds=230,
        params={"t1": t1, "t2": t2, "t3": t3},
    )


# --------------------------------------------------------------------------
# Рівняння з відповіддю-логарифмом і «знайдіть x»
# --------------------------------------------------------------------------

def _not_power(n: int, a: int) -> bool:
    return not _is_power_of(n, a)


@template("lg_exp_equation")
def _lg_exp_equation(rng: random.Random) -> Question:
    """Показникові рівняння, корінь яких – логарифм (задача 1 п.4; 4.9–4.10).

    1) a^x = b, b не є степенем a: x = log_a b – лише через означення;
    2) a^{kx+m} = b: x = (log_a b - m)/k;
    3) між якими цілими лежить корінь c^x = d – менше з них (оцінка
       логарифма степенями, без калькулятора).
    """
    while True:
        a1 = rng.choice([2, 3, 5, 6, 7])
        b1 = rng.choice([x for x in range(2, 16) if _not_power(x, a1) and x != a1])
        a2 = rng.choice([x for x in (2, 3, 4, 5, 7) if x != a1])
        b2 = rng.choice([x for x in (3, 5, 6, 7, 9, 10, 11) if _not_power(x, a2)])
        k2 = rng.choice([1, 2, 3])
        m2 = rng.choice([-5, -3, -2, -1, 1, 2, 3, 4])
        if k2 == 1 and abs(m2) == 1:
            continue
        break
    x1 = sp.log(b1) / sp.log(a1)
    x2 = (sp.log(b2) / sp.log(a2) - m2) / k2
    while True:
        c3 = rng.choice([2, 3, 5, R(1, 2), R(1, 3)])
        d3 = rng.choice([x for x in range(3, 200) if _not_power(x, int(1 / c3) if c3 < 1 else c3)])
        value = math.log(d3) / math.log(float(c3))
        if abs(value) > 7:
            continue
        floor = math.floor(value)
        break
    c3_tex = str(c3) if c3 > 1 else rf"\left(\frac{{1}}{{{int(1 / c3)}}}\right)"
    return Question(
        key="lg_exp_equation",
        statement=(
            "Розв'яжіть рівняння; корінь запишіть точно, через логарифм."
            + "\n" + rf"1) ${a1}^{{x}} = {b1}$"
            + "\n" + rf"2) ${a2}^{{{_kx_m(k2, m2)}}} = {b2}$"
            + "\n" + rf"3) Між якими двома послідовними цілими числами лежить "
            rf"корінь рівняння ${c3_tex}^{{x}} = {d3}$? Укажіть менше з них."
            + "\n" + _HINT_LOG
        ),
        parts=[
            Part("x1", "1) $x$ =", x1, kind="expr", points=1, reject=_must_log),
            Part("x2", "2) $x$ =", x2, kind="expr", points=1, reject=_must_log),
            Part("floor", "3) менше з цілих:", I(floor), points=1, reject=_plain),
        ],
        seconds=220,
        params={"a1": a1, "b1": b1, "a2": a2, "b2": b2, "k2": k2, "m2": m2,
                "c3": str(c3), "d3": d3},
    )


def _kx_m(k: int, m: int) -> str:
    head = "x" if k == 1 else f"{k}x"
    return f"{head} {'+' if m > 0 else '-'} {abs(m)}"


# (X, α): X^α – ціле. Дробові показники – як у 4.19.
_POW_PAIRS = [(16, R(1, 4)), (16, R(1, 2)), (8, R(1, 3)), (27, R(1, 3)), (9, R(1, 2)),
              (25, R(1, 2)), (64, R(1, 3)), (81, R(1, 4)), (32, R(2, 5)), (125, R(2, 3)),
              (16, R(3, 4)), (4, R(3, 2)), (2, I(3)), (3, I(2)), (5, I(2)), (7, I(2))]


@template("lg_find_x")
def _lg_find_x(rng: random.Random) -> Question:
    """Знайти x за рівністю з логарифмами однієї основи (4.19–4.20).

    Права частина згортається властивостями в один логарифм; x – його
    аргумент. Три різновиди: дробові коефіцієнти, десятковий логарифм зі
    сталою (2 = lg 100), буквена основа.
    """
    while True:
        base1 = rng.choice([2, 3, 5, 7, 9])
        (X, al), (Y, be) = rng.sample(_POW_PAIRS, 2)
        x1 = R(X) ** al * R(Y) ** be
        sub = rng.random() < 0.4
        Z = rng.choice([2, 3, 5]) if sub else 1
        x1 = x1 / Z
        if x1.q != 1 or x1 > 1000 or x1 < 2 or X == Y or Z in (X, Y):
            continue
        break
    t1 = rf"{_coef(al)}\log_{{{base1}}} {X} + {_coef(be)}\log_{{{base1}}} {Y}"
    if sub:
        t1 += rf" - \log_{{{base1}}} {Z}"

    while True:
        n = rng.choice([1, 2])
        A, B = rng.sample([2, 3, 4, 5, 6, 7, 8, 9, 12, 15], 2)
        x2 = R(10) ** n * A / B
        # B не ділить A: без сталої 10^n дріб не скоротився б до цілого
        if x2.q != 1 or A % B == 0:
            continue
        break
    t2 = rf"{n} + \lg {A} - \lg {B}"

    while True:
        (m, j), (k, i) = rng.sample([(2, 3), (3, 2), (2, 2), (5, 2), (3, 3), (7, 2),
                                    (2, 4), (16, R(1, 2)), (9, R(1, 2))], 2)
        x3 = R(m) ** j * R(k) ** i
        if x3.q == 1 and x3 <= 1000 and m != k:
            break
    t3 = rf"{_coef(j)}\log_{{a}} {m} + {_coef(i)}\log_{{a}} {k}"

    return Question(
        key="lg_find_x",
        statement=(
            "Знайдіть $x$, згорнувши праву частину в один логарифм."
            + "\n" + rf"1) $\log_{{{base1}}} x = {t1}$"
            + "\n" + rf"2) $\lg x = {t2}$"
            + "\n" + rf"3) $\log_{{a}} x = {t3}$"
            + "\n" + _HINT_NUM
        ),
        parts=[
            Part("x1", "1) $x$ =", x1, points=1, reject=_plain),
            Part("x2", "2) $x$ =", x2, points=1, reject=_plain),
            Part("x3", "3) $x$ =", x3, points=1, reject=_plain),
        ],
        seconds=220,
        params={"t1": t1, "t2": t2, "t3": t3},
    )
