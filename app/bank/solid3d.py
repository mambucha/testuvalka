"""Рисунки многогранників як inline-SVG – у шкільній косокутній проекції.

Як у підручнику: вісь глибини йде вгору-праворуч під 45° зі скороченням
удвічі, невидимі ребра й відрізки – штрихом. Видимість рахуємо самі, а не
вписуємо руками для кожного рисунка: многогранник опуклий, тож грань видима,
коли її зовнішня нормаль дивиться на глядача, ребро – коли видима хоч одна з
двох його граней. Відрізок, що лежить у грані (апофема, діагональ основи),
видимий разом із нею; відрізок усередині тіла (висота, діагональ призми) –
завжди штрихом.

Пропорції на рисунку НЕ обов'язково ті самі, що в умові (як і в підручнику):
шаблон дає «рисувальні» розміри, щоб тіло не виходило голкою чи млинцем.

SVG генерується на сервері з числових параметрів (жодного вводу ззовні), тож
його безпечно вставляти в сторінку напряму. Клікабельні номерки – той самий
механізм, що в app/bank/plotting.py: клас uc-dot і data-ins.
"""

from __future__ import annotations

import math

_SHIFT = 0.5 * math.cos(math.radians(45))   # зсув рисунка на одиницю глибини
_VIEW = (-_SHIFT, 1.0, -_SHIFT)             # напрям погляду – у глибину
INK = "#1c2430"
ACCENT = "#2f6df6"
FILL = "#cfe0ff"
# Кольори номерків: різні, щоб дуга й номерок читалися парою.
PALETTE = ["#2f6df6", "#d23f3f", "#1f9d55", "#8e44ad", "#d97706", "#0e7490"]

_W = 360
_H_MAX = 360
_MARGIN = 30


def _sub(p, q):
    return (p[0] - q[0], p[1] - q[1], p[2] - q[2])


def _cross(u, v):
    return (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])


def _dot(u, v):
    return u[0] * v[0] + u[1] * v[1] + u[2] * v[2]


def _unit2(dx, dy):
    n = math.hypot(dx, dy) or 1.0
    return dx / n, dy / n


def _label_svg(name: str, x: float, y: float) -> str:
    """A1 -> A з індексом 1 (як A₁ у підручнику)."""
    head, tail = name[0], name[1:]
    sub = (f'<tspan font-size="11" dy="4">{tail}</tspan>' if tail else "")
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="15" font-style="italic" '
            f'font-family="Times New Roman, serif" fill="{INK}" '
            f'text-anchor="middle">{head}{sub}</text>')


class Solid:
    """Опуклий многогранник: вершини (x, y, z), грані – списки імен вершин.

    x – праворуч, y – у глибину, z – угору.
    """

    def __init__(self, points: dict, faces: list[tuple[str, ...]]):
        self.p = {k: tuple(float(c) for c in v) for k, v in points.items()}
        self.vertices = list(points)
        self.faces = [tuple(f) for f in faces]
        n = len(self.vertices)
        centre = tuple(sum(self.p[v][i] for v in self.vertices) / n for i in range(3))
        self.normals = []
        self.front = []
        for f in self.faces:
            a, b, c = (self.p[v] for v in f[:3])
            nrm = _cross(_sub(b, a), _sub(c, a))
            if _dot(nrm, _sub(a, centre)) < 0:
                nrm = (-nrm[0], -nrm[1], -nrm[2])
            self.normals.append(nrm)
            self.front.append(_dot(nrm, _VIEW) < 0)
        self.edges: dict[frozenset, bool] = {}
        for f, fr in zip(self.faces, self.front):
            for i in range(len(f)):
                e = frozenset((f[i], f[(i + 1) % len(f)]))
                self.edges[e] = self.edges.get(e, False) or fr
        self.segs: list[tuple] = []      # (a, b, колір, товщина)
        self.arcs: list[tuple] = []      # (v, p1, p2, колір, номерок, радіус)
        self.rights: list[tuple] = []    # (v, p1, p2)
        self.fills: list[tuple] = []     # (імена вершин многокутника, колір)
        self.dots: list[str] = []
        self.label_at: dict[str, tuple[float, float]] = {}
        self.no_label: set[str] = set()

    # --- побудова ---------------------------------------------------------
    def point(self, name: str, xyz, label=(8.0, 15.0)) -> "Solid":
        """Додаткова точка (центр основи, середина ребра). label – зсув
        підпису в пікселях або None, щоб не підписувати."""
        self.p[name] = tuple(float(c) for c in xyz)
        if label is None:
            self.no_label.add(name)
        else:
            self.label_at[name] = label
        self.dots.append(name)
        return self

    def seg(self, a: str, b: str, color: str = INK, width: float = 1.6) -> "Solid":
        self.segs.append((a, b, color, width))
        return self

    def angle(self, v: str, p1: str, p2: str, color: str = INK, badge=None,
              radius: float = 20.0) -> "Solid":
        """Дуга кута p1-v-p2; badge – текст КЛІКАБЕЛЬНОГО номерка біля неї."""
        self.arcs.append((v, p1, p2, color, badge, radius))
        return self

    def right(self, v: str, p1: str, p2: str) -> "Solid":
        self.rights.append((v, p1, p2))
        return self

    def fill(self, names, color: str = FILL) -> "Solid":
        self.fills.append((tuple(names), color))
        return self

    # --- видимість -----------------------------------------------------------
    def _on_face(self, a, b) -> list[bool]:
        """Видимість граней, у площині яких лежить відрізок ab."""
        out = []
        pa, pb = self.p[a], self.p[b]
        for f, nrm, fr in zip(self.faces, self.normals, self.front):
            q = self.p[f[0]]
            ln = math.sqrt(_dot(nrm, nrm)) or 1.0
            if abs(_dot(nrm, _sub(pa, q))) / ln < 1e-7 and abs(_dot(nrm, _sub(pb, q))) / ln < 1e-7:
                out.append(fr)
        return out

    def visible(self, a: str, b: str) -> bool:
        e = frozenset((a, b))
        if e in self.edges:
            return self.edges[e]
        return any(self._on_face(a, b))   # усередині тіла -> невидимий

    # --- рисування ----------------------------------------------------------
    def svg(self) -> str:
        proj = {k: (x + _SHIFT * y, z + _SHIFT * y) for k, (x, y, z) in self.p.items()}
        xs = [proj[k][0] for k in proj]
        ys = [proj[k][1] for k in proj]
        w = (max(xs) - min(xs)) or 1.0
        h = (max(ys) - min(ys)) or 1.0
        s = min((_W - 2 * _MARGIN) / w, (_H_MAX - 2 * _MARGIN) / h)
        height = round(h * s + 2 * _MARGIN)
        ox = (_W - w * s) / 2 - min(xs) * s
        oy = height - _MARGIN + min(ys) * s

        def scr(k):
            X, Y = proj[k]
            return ox + X * s, oy - Y * s

        el: list[str] = []
        for names, color in self.fills:
            pts = " ".join(f"{scr(n)[0]:.1f},{scr(n)[1]:.1f}" for n in names)
            el.append(f'<polygon points="{pts}" fill="{color}" fill-opacity="0.55" stroke="none"/>')

        lines = [(tuple(e), INK, 1.6) for e in self.edges] + \
                [((a, b), c, wd) for a, b, c, wd in self.segs]
        hidden = [ln for ln in lines if not self.visible(*ln[0])]
        shown = [ln for ln in lines if self.visible(*ln[0])]
        for (a, b), color, wd in hidden:
            (x1, y1), (x2, y2) = scr(a), scr(b)
            el.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                      f'stroke="{color}" stroke-width="{wd}" stroke-dasharray="5 4"/>')
        for (a, b), color, wd in shown:
            (x1, y1), (x2, y2) = scr(a), scr(b)
            el.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                      f'stroke="{color}" stroke-width="{wd}" stroke-linecap="round"/>')

        for v, p1, p2 in self.rights:
            (vx, vy) = scr(v)
            u1 = _unit2(scr(p1)[0] - vx, scr(p1)[1] - vy)
            u2 = _unit2(scr(p2)[0] - vx, scr(p2)[1] - vy)
            k = 7.0
            el.append(f'<polyline points="{vx + k * u1[0]:.1f},{vy + k * u1[1]:.1f} '
                      f'{vx + k * (u1[0] + u2[0]):.1f},{vy + k * (u1[1] + u2[1]):.1f} '
                      f'{vx + k * u2[0]:.1f},{vy + k * u2[1]:.1f}" fill="none" '
                      f'stroke="{INK}" stroke-width="1"/>')

        badges: list[str] = []
        placed: list[tuple[float, float]] = []
        for v, p1, p2, color, badge, radius in self.arcs:
            vx, vy = scr(v)
            d1 = (scr(p1)[0] - vx, scr(p1)[1] - vy)
            d2 = (scr(p2)[0] - vx, scr(p2)[1] - vy)
            r = min(radius, 0.42 * math.hypot(*d1), 0.42 * math.hypot(*d2))
            u1, u2 = _unit2(*d1), _unit2(*d2)
            sweep = 1 if u1[0] * u2[1] - u1[1] * u2[0] > 0 else 0
            el.append(f'<path d="M {vx + r * u1[0]:.1f} {vy + r * u1[1]:.1f} '
                      f'A {r:.1f} {r:.1f} 0 0 {sweep} {vx + r * u2[0]:.1f} {vy + r * u2[1]:.1f}" '
                      f'fill="none" stroke="{color}" stroke-width="2"/>')
            if badge is not None:
                bx, by = _unit2(u1[0] + u2[0], u1[1] + u2[1])
                # Номерок – на бісектрисі за дугою; якщо там уже стоїть інший,
                # відсуваємо далі й тягнемо тонку виноску до дуги.
                dist = r + 13
                while dist < r + 90 and any(
                        math.hypot(vx + dist * bx - px, vy + dist * by - py) < 24
                        for px, py in placed):
                    dist += 5
                cx, cy = vx + dist * bx, vy + dist * by
                placed.append((cx, cy))
                if dist > r + 16:
                    el.append(f'<line x1="{vx + r * bx:.1f}" y1="{vy + r * by:.1f}" '
                              f'x2="{vx + (dist - 10) * bx:.1f}" y2="{vy + (dist - 10) * by:.1f}" '
                              f'stroke="{color}" stroke-width="1.2"/>')
                badges.append(
                    f'<g class="uc-dot pick" data-ins="{badge}">'
                    f'<circle class="pick-bg" cx="{cx:.1f}" cy="{cy:.1f}" r="10" fill="#fff" '
                    f'stroke="{color}" stroke-width="2"/>'
                    f'<text x="{cx:.1f}" y="{cy + 4.5:.1f}" font-size="12.5" font-weight="700" '
                    f'fill="{color}" text-anchor="middle">{badge}</text></g>')

        for name in self.dots:
            x, y = scr(name)
            el.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.2" fill="{INK}"/>')

        # Підписи вершин – від центру рисунка назовні.
        cx = sum(scr(v)[0] for v in self.vertices) / len(self.vertices)
        cy = sum(scr(v)[1] for v in self.vertices) / len(self.vertices)
        for name in self.p:
            if name in self.no_label:
                continue
            x, y = scr(name)
            if name in self.label_at:
                dx, dy = self.label_at[name]
            else:
                ux, uy = _unit2(x - cx, y - cy)
                dx, dy = 13 * ux, 13 * uy + 5
            el.append(_label_svg(name, x + dx, y + dy))

        return (f'<svg viewBox="0 0 {_W} {height}" width="{_W}" '
                'style="max-width:100%;height:auto;background:#fff;border-radius:8px" '
                'xmlns="http://www.w3.org/2000/svg" role="img">'
                + "".join(el) + "".join(badges) + "</svg>")


# --------------------------------------------------------------------------
# Типові тіла
# --------------------------------------------------------------------------

def prism(base: list[tuple[str, float, float]], height: float, shift=(0.0, 0.0)) -> Solid:
    """Призма: base – [(ім'я, x, y)] нижньої основи (по колу), верхні
    вершини дістають індекс 1 (A -> A1). shift – зсув верхньої основи
    (dx, dy) для похилої призми; без нього призма пряма."""
    sx, sy = shift
    pts = {}
    for n, x, y in base:
        pts[n] = (x, y, 0.0)
        pts[n + "1"] = (x + sx, y + sy, height)
    names = [n for n, _, _ in base]
    faces = [tuple(names), tuple(n + "1" for n in names)]
    for i in range(len(names)):
        a, b = names[i], names[(i + 1) % len(names)]
        faces.append((a, b, b + "1", a + "1"))
    return Solid(pts, faces)


def pyramid(base: list[tuple[str, float, float]], apex: tuple[str, float, float, float]) -> Solid:
    """Піраміда: base – [(ім'я, x, y)] основи (по колу), apex – (ім'я, x, y, z)."""
    pts = {n: (x, y, 0.0) for n, x, y in base}
    s, ax, ay, az = apex
    pts[s] = (ax, ay, az)
    names = [n for n, _, _ in base]
    faces = [tuple(names)]
    for i in range(len(names)):
        faces.append((names[i], names[(i + 1) % len(names)], s))
    return Solid(pts, faces)


def square_base(a: float = 1.0, names="ABCD"):
    """Квадрат: A спереду ліворуч, B спереду праворуч, C і D – позаду."""
    return [(names[0], 0.0, 0.0), (names[1], a, 0.0), (names[2], a, a), (names[3], 0.0, a)]


def rect_base(a: float, b: float, names="ABCD"):
    return [(names[0], 0.0, 0.0), (names[1], a, 0.0), (names[2], a, b), (names[3], 0.0, b)]


def triangle_base(a: float = 1.0, names="ABC"):
    """Правильний трикутник: A і B спереду, C – позаду (як рис. 16.11)."""
    return [(names[0], 0.0, 0.0), (names[1], a, 0.0), (names[2], a / 2, a * math.sqrt(3) / 2)]


def regular_base(n: int, r: float = 1.0, names="ABCDEF"):
    """Правильний n-кутник з центром у (r, r): вершини по колу, перша спереду."""
    out = []
    for i in range(n):
        t = -math.pi / 2 - math.pi / n + 2 * math.pi * i / n
        out.append((names[i], r + r * math.cos(t), r + r * math.sin(t)))
    return out
