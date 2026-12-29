# Sakura Blush Lily - ASCII art berwarna (Hanya Animasi Buket)
# Instal : pip install numpy pygame-ce
# Tombol : SPASI jeda, R ulang, ESC keluar
import math

import numpy as np
import pygame

WIDTH, HEIGHT, CW, CH = 720, 880, 5, 8
COLS, ROWS = WIDTH // CW, HEIGHT // CH
FPS = 60
RAMP = " .':-=+*oxs#%&@"
TEXTSET = "SAKURILYBHQOET@0123456789^*+=<>%&$#_."
WORDS = (
    "SAKURA",
    "LILY",
    "BLUSH",
    "S8@URA",
    "SAKURA^",
    "LILY@",
    "0123456789",
    "BOUQUET",
    "SAK<URA>",
    "L1LY^",
    "BLUSH_LILY",
    "S@KURA",
)
TAU = math.tau
rng = np.random.default_rng(3)
# Semua bentuk memakai koordinat piksel gambar referensi (896 x 1200).
LIGHT = np.array((-0.45, -0.6, 0.66)) / np.linalg.norm((-0.45, -0.6, 0.66))
static = []  # (x, y, z, warna, waktu muncul, bobot goyang, jenis)
KIND = [0]  # 0 biasa, 1 lembar belakang (teks), 2 kertas krem


def smooth(a, b, x):
    x = np.clip((x - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def mix(a, b, t):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return a + (b - a) * np.clip(t, 0, 1)[..., None]


def shade(color, nx, ny):
    nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0.05, 1))
    light = 0.5 + 0.6 * np.clip(nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2], 0, 1)
    return color * light[..., None]


def add(x, y, z, color, when, sway=0.0):
    n = len(x)
    static.append(
        (
            x,
            y,
            np.broadcast_to(z, n),
            np.broadcast_to(color, (n, 3)),
            np.broadcast_to(when, n),
            np.broadcast_to(sway, n),
            np.full(n, KIND[0]),
        )
    )


def wind_time(x, y, start, span):
    """Waktu muncul mengikuti sapuan angin miring dari kiri atas."""
    return (
        start
        + span * np.clip((x + y - 300) / 1400, 0, 1)
        + rng.uniform(0, 0.25, len(x))
    )


def polygon(
    points, z, dark, light, start, span, curve=1.0, rim=(255, 240, 205), step=2.6
):
    p = np.array(points, float)
    lo, hi = p.min(0), p.max(0)
    x, y = (
        g.ravel()
        for g in np.meshgrid(
            np.arange(lo[0], hi[0], step), np.arange(lo[1], hi[1], step)
        )
    )
    inside, edge = np.zeros(len(x), bool), np.full(len(x), 1e9)
    for a, b in zip(p, np.roll(p, -1, 0)):
        d = b - a
        cross = (a[1] > y) != (b[1] > y)
        inside ^= cross & (x < a[0] + (y - a[1]) / (d[1] if d[1] else 1e-9) * d[0])
        t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / (d @ d), 0, 1)
        edge = np.minimum(edge, np.hypot(x - a[0] - t * d[0], y - a[1] - t * d[1]))
    x, y, edge = x[inside], y[inside], edge[inside]
    u = (x - lo[0]) / (hi[0] - lo[0])
    fold = (
        0.5
        + 0.3 * np.sin(u * 11 + y * 0.012)
        + 0.2 * (1 - (y - lo[1]) / (hi[1] - lo[1]))
    )
    color = shade(mix(dark, light, fold), curve * 0.75 * np.sin((u - 0.5) * 2.6), 0 * u)
    color = mix(color, rim, 1 - edge / 7)
    add(x, y, z, color, wind_time(x, y, start, span))


def blade(base, tip, width, z, dark, light, when, bend=0.12, sway=0.0):
    """Daun atau kuncup: bentuk lancip dengan tulang tengah."""
    base, tip = np.array(base, float), np.array(tip, float)
    axis = tip - base
    length = np.linalg.norm(axis)
    side = np.array((-axis[1], axis[0])) / length
    s, v = (
        g.ravel()
        for g in np.meshgrid(
            np.linspace(0, 1, int(length / 1.8)), np.linspace(-1, 1, int(width / 1.1))
        )
    )
    off = (
        side[None]
        * (
            width * np.sin(math.pi * s**0.8) ** 0.8 * v
            + bend * length * np.sin(math.pi * s)
        )[:, None]
    )
    p = base + axis * s[:, None] + off
    color = shade(
        mix(dark, light, 0.25 + 0.6 * s + 0.25 * np.abs(v)),
        0.7 * v * side[0],
        0.7 * v * side[1],
    )
    color = mix(
        color,
        (205, 240, 170) if light[1] > light[0] else (255, 245, 230),
        0.8 * (np.abs(v) < 0.09),
    )
    add(p[:, 0], p[:, 1], z + 8 * (1 - v * v), color, when + 0.5 * s, sway * s)


def line(points, width, z, color, when, sway=(0.0, 0.0)):
    p = np.array(points, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    t = np.linspace(0, d[-1], int(d[-1] / 1.5) + 2)
    for off in np.arange(-width / 2, width / 2 + 0.1, 1.8):
        x, y = np.interp(t, d, p[:, 0]) + off, np.interp(t, d, p[:, 1])
        add(
            x,
            y,
            z,
            np.array(color) * (1.15 - 0.4 * (off / width + 0.5)),
            when + 0.7 * t / d[-1],
            np.interp(t, [0, d[-1]], sway),
        )


def disc(cx, cy, rx, ry, z, color, when, sway=0.0):
    x, y = (
        g.ravel()
        for g in np.meshgrid(np.arange(-rx, rx + 1, 1.6), np.arange(-ry, ry + 1, 1.6))
    )
    nx, ny = x / rx, y / ry
    ok = nx * nx + ny * ny <= 1
    add(
        cx + x[ok],
        cy + y[ok],
        z,
        shade(np.array(color, float), 0.8 * nx[ok], 0.8 * ny[ok]),
        when,
        sway,
    )


def blossom(cx, cy, r, when, sway):
    turn = rng.uniform(0, TAU)
    x, y = (
        g.ravel()
        for g in np.meshgrid(np.arange(-r, r + 1, 1.5), np.arange(-r, r + 1, 1.5))
    )
    d, a = np.hypot(x, y) / r, np.arctan2(y, x) + turn
    lobe = np.abs(np.cos(2.5 * a))
    limit = (
        0.55
        + 0.45 * (1 - lobe) ** 0.0 * np.abs(np.sin(2.5 * a)) ** 0.35
        - 0.14 * (np.abs(np.sin(2.5 * a)) > 0.97)
    )
    ok = d < limit
    x, y, d = x[ok], y[ok], d[ok]
    color = shade(
        mix((244, 128, 180), (255, 226, 240), d * 1.3 - 0.2), x / r * 0.5, y / r * 0.5
    )
    color = mix(color, (196, 40, 96), 1 - d / 0.24)
    add(cx + x, cy + y, 75 + rng.uniform(0, 6), color, when + 0.35 * d, sway)


def build_static():
    cream_d, cream_l = (168, 128, 108), (255, 234, 198)
    KIND[0] = 1
    polygon(
        [
            (150, 330),
            (330, 215),
            (560, 250),
            (790, 330),
            (805, 450),
            (680, 700),
            (450, 860),
            (260, 700),
        ],
        -60,
        (110, 64, 88),
        (214, 140, 166),
        0.7,
        1.4,
        0.6,
        (230, 170, 190),
    )
    KIND[0] = 2
    polygon(
        [(118, 292), (172, 268), (262, 500), (360, 735), (235, 690), (150, 480)],
        -30,
        cream_d,
        cream_l,
        0.8,
        1.2,
    )
    polygon(
        [(812, 445), (752, 415), (640, 620), (540, 760), (690, 715), (740, 620)],
        -30,
        cream_d,
        cream_l,
        1.0,
        1.3,
    )
    polygon(
        [
            (380, 900),
            (482, 900),
            (562, 1062),
            (505, 1090),
            (450, 1035),
            (425, 1095),
            (340, 1058),
        ],
        20,
        cream_d,
        cream_l,
        1.4,
        1.2,
    )
    polygon(
        [(202, 698), (345, 735), (452, 832), (432, 905), (300, 825)],
        60,
        cream_d,
        cream_l,
        1.2,
        1.3,
    )
    polygon(
        [(700, 640), (575, 690), (420, 892), (500, 902), (640, 790)],
        62,
        cream_d,
        cream_l,
        1.4,
        1.3,
    )
    polygon(
        [(385, 752), (505, 708), (482, 800), (436, 892)],
        66,
        (190, 146, 120),
        (255, 238, 206),
        1.8,
        0.8,
    )

    KIND[0] = 0
    pink_d, pink_l = (166, 58, 100), (255, 178, 200)
    for sign in (-1, 1):
        cx = 446 + sign * 70
        polygon(
            [
                (446 + sign * 10, 905),
                (cx, 872),
                (cx + sign * 62, 884),
                (cx + sign * 52, 940),
                (cx, 950),
                (446 + sign * 10, 930),
            ],
            90,
            pink_d,
            pink_l,
            1.9,
            0.6,
            1.0,
            (255, 214, 226),
        )
        disc(cx + sign * 16, 912, 30, 15, 91, (70, 20, 46), 2.5)
        polygon(
            [
                (446, 925),
                (446 + sign * 40, 935),
                (446 + sign * 82, 1112),
                (446 + sign * 56, 1095),
                (446 + sign * 42, 1118),
            ],
            88,
            pink_d,
            pink_l,
            2.2,
            0.7,
            1.0,
            (255, 214, 226),
        )
    disc(446, 912, 20, 18, 95, (255, 160, 188), 2.6)

    green_d, green_l = (24, 74, 52), (150, 208, 122)
    for x, y in ((390, 420), (470, 400), (520, 380), (330, 440), (450, 560)):
        line([(446, 890), ((x + 446) / 2, 650), (x, y)], 6, -5, (96, 150, 84), 2.2)
    for base, tip, w in (
        ((330, 480), (190, 322), 34),
        ((420, 440), (388, 275), 26),
        ((440, 420), (488, 172), 30),
        ((470, 450), (500, 270), 24),
        ((560, 560), (722, 492), 36),
        ((540, 610), (672, 668), 30),
        ((380, 600), (232, 555), 34),
        ((400, 650), (322, 752), 34),
        ((500, 660), (562, 738), 30),
        ((420, 560), (345, 345), 30),
        ((500, 500), (640, 350), 26),
    ):
        blade(base, tip, w, 5, green_d, green_l, 2.4 + rng.uniform(0, 0.6), sway=0.25)

    for base, tip, w, when, top in (
        ((350, 390), (282, 236), 30, 4.2, (255, 170, 195)),
        ((420, 340), (368, 195), 27, 4.6, (222, 232, 160)),
        ((512, 300), (578, 156), 30, 5.0, (255, 188, 208)),
    ):
        line([(446, 620), base], 6, 0, (104, 156, 88), when - 1.2)
        for bend in (-0.06, 0.07):
            blade(
                base,
                tip,
                w * 0.75,
                22 + bend * 50,
                (176, 96, 120),
                top,
                when,
                bend,
                0.3,
            )

    wood = (150, 90, 80)
    branches = [
        ([(355, 640), (250, 575), (160, 570), (62, 548)], 6.0),
        ([(280, 590), (225, 660), (170, 735), (118, 768)], 6.3),
        ([(200, 700), (175, 760), (172, 815)], 6.6),
        ([(560, 390), (640, 300), (660, 190)], 5.6),
        ([(615, 330), (700, 265), (792, 165)], 5.9),
        ([(610, 575), (700, 545), (760, 520), (840, 540)], 6.2),
        ([(690, 550), (740, 590), (800, 565)], 6.6),
    ]
    for points, when in branches:
        line(points, 6, 48, wood, when, (0.0, 1.0))
    for x, y, r, k in (
        (162, 556, 19, 0.5),
        (116, 602, 22, 0.7),
        (210, 578, 23, 0.3),
        (214, 610, 22, 0.35),
        (170, 672, 22, 0.7),
        (226, 667, 24, 0.5),
        (291, 672, 24, 0.2),
        (150, 728, 25, 0.8),
        (622, 208, 14, 0.7),
        (607, 270, 23, 0.3),
        (662, 298, 23, 0.2),
        (718, 202, 19, 0.7),
        (712, 245, 23, 0.6),
        (738, 282, 21, 0.5),
        (780, 266, 17, 0.8),
        (684, 543, 23, 0.5),
        (742, 537, 22, 0.7),
        (632, 580, 24, 0.3),
        (690, 596, 13, 0.6),
    ):
        blossom(x, y, r, 6.4 + 1.6 * k + rng.uniform(0, 0.3), k)
    for x, y in (
        (70, 548),
        (72, 580),
        (96, 545),
        (118, 770),
        (130, 790),
        (105, 758),
        (172, 815),
        (192, 775),
        (650, 172),
        (660, 190),
        (640, 215),
        (752, 176),
        (788, 160),
        (768, 222),
        (806, 522),
        (835, 541),
        (806, 565),
        (762, 580),
    ):
        disc(x, y, 8, 9, 70, (248, 128, 174), 7.4 + rng.uniform(0, 0.8), 0.9)


class Lilies:
    """Kelopak dihitung ulang tiap frame (vektor numpy) agar bisa mekar."""

    FLOWERS = (
        (330, 450, 142, -0.25, 3.8, 110),
        (582, 420, 140, 0.45, 4.6, 112),
        (452, 578, 166, 0.0, 5.4, 140),
    )

    def __init__(self):
        cols = []
        s, v = (
            g.ravel()
            for g in np.meshgrid(np.linspace(0, 1, 76), np.linspace(-1, 1, 44))
        )
        spots = rng.uniform((0.15, -0.6), (0.6, 0.6), (38, 2))
        dot = (
            ((s[:, None] - spots[:, 0]) / 0.018) ** 2
            + ((v[:, None] - spots[:, 1]) / 0.05) ** 2
        ).min(1) < 1
        for i, (cx, cy, r, turn, start, z) in enumerate(self.FLOWERS):
            for k in range(6):
                angle = (
                    -math.pi / 2 + turn + TAU * k / 6 + (0 if i < 2 else math.pi / 3)
                )
                heart = np.exp(-((v / 0.55) ** 2)) * smooth(1.0, 0.3, s)
                color = mix(
                    (255, 228, 236), (236, 92, 150), heart * 1.1 + 0.28 * (1 - s)
                )
                color = mix(color, (184, 34, 100), dot * 0.9)
                color = mix(
                    color,
                    (255, 214, 130),
                    np.exp(-((v / 0.07) ** 2)) * smooth(0.55, 0.1, s),
                )
                color = mix(color, (206, 226, 140), smooth(0.2, 0.02, s))
                color = mix(color, (255, 250, 250), smooth(0.82, 0.98, np.abs(v)))
                n = len(s)
                cols.append(
                    (
                        s,
                        v,
                        np.full(n, angle),
                        np.full(n, cx),
                        np.full(n, cy),
                        np.full(n, r * (0.94 if k % 2 else 1.04)),
                        np.full(n, start),
                        np.full(n, z + (k % 2) * 7 + k * 0.3),
                        np.full(n, turn),
                        color,
                    )
                )
        (
            self.s,
            self.v,
            self.angle,
            self.cx,
            self.cy,
            self.r,
            self.start,
            self.z,
            self.turn,
            self.color,
        ) = (np.concatenate(c) for c in zip(*cols))

    cache = None

    def points(self, t):
        if t >= 7.6 and self.cache is not None:
            return self.cache
        live = t >= self.start
        s, v, turn = self.s[live], self.v[live], self.turn[live]
        b = smooth(0.0, 2.2, t - self.start[live])
        up = -math.pi / 2 + turn
        delta = np.angle(np.exp(1j * (self.angle[live] - up)))
        angle = up + delta * (0.12 + 0.88 * b)
        r = self.r[live] * (0.55 + 0.45 * b)
        width = (
            r * 0.31 * np.sin(math.pi * (0.08 + 0.92 * s)) ** 0.75 * (0.45 + 0.55 * b)
        )
        along, across = r * s, width * v
        c, n = np.cos(angle), np.sin(angle)
        x = self.cx[live] + along * c - across * n
        y = self.cy[live] + (along * n + across * c) * 0.93 + 18 * b * s**3
        nx = 0.65 * v * -n - 0.5 * (s - 0.45) * c
        ny = 0.65 * v * c - 0.5 * (s - 0.45) * n
        color = shade(self.color[live], nx, ny)
        color *= (1 - 0.2 * np.exp(-(((np.abs(v) - 0.13) / 0.07) ** 2)) * (1 - s))[
            :, None
        ]
        z = self.z[live] + 26 * s**2 - 8 * (1 - v * v)
        out = [(x, y, z, color)]
        for cx, cy, size, turn_, start, zz in self.FLOWERS:  # benang sari
            g = float(smooth(0.7, 2.4, t - start))
            if g <= 0:
                continue
            u = np.linspace(0, 1, 90)
            for k in range(7):
                a = -math.pi / 2 + turn_ + (k - 3) * 0.33
                reach = size * (0.68 if k == 3 else 0.52) * g
                px = (
                    cx
                    + reach * u * math.cos(a)
                    + 10 * np.sin(math.pi * u) * (k - 3) / 3
                )
                py = cy + reach * u * math.sin(a)
                out.append(
                    (px, py, np.full(90, zz + 45.0), np.tile((226.0, 184, 96), (90, 1)))
                )
                ex, ey = (
                    q.ravel()
                    for q in np.meshgrid(np.linspace(-6, 6, 9), np.linspace(-9, 9, 13))
                )
                ok = (ex / 6) ** 2 + (ey / 9) ** 2 <= 1
                head = (255.0, 120, 150) if k == 3 else (190.0, 62, 44)
                out.append(
                    (
                        px[-1] + ex[ok],
                        py[-1] + ey[ok],
                        np.full(ok.sum(), zz + 47.0),
                        np.tile(head, (ok.sum(), 1)),
                    )
                )
        result = [np.concatenate(c).astype(np.float32) for c in zip(*out)]
        if t >= 7.6:
            self.cache = result
        return result


class Scene:
    def __init__(self):
        build_static()
        self.x, self.y, self.z, self.color, self.when, self.sway, self.kind = (
            np.concatenate(c).astype(np.float32) for c in zip(*static)
        )
        self.lilies = Lilies()
        name = pygame.font.match_font(
            "consolas,dejavusansmono,couriernew,menlo", bold=True
        )
        font = pygame.font.Font(name, 9)
        chars = RAMP + TEXTSET
        masks = np.zeros((len(chars), CH, CW), np.float32)
        for i, ch in enumerate(chars):
            cell = pygame.Surface((CW, CH))
            glyph = font.render(ch, True, (255, 255, 255))
            cell.blit(
                glyph, ((CW - glyph.get_width()) // 2, (CH - glyph.get_height()) // 2)
            )
            masks[i] = 0.3 + 1.0 * pygame.surfarray.array3d(cell)[:, :, 0].T / 255.0
        masks[0] = 0
        # cache: setiap karakter x 4096 warna dirender sekali menjadi ubin uint32
        steps = (np.arange(16) * 17 * 1.12).astype(np.float32)
        r, g, b = (c.ravel() for c in np.meshgrid(steps, steps, steps, indexing="ij"))
        shift = pygame.Surface((1, 1), 0, 32).get_shifts()
        self.tiles = np.zeros((len(chars), 4096, CH, CW), np.uint32)
        for i, mask in enumerate(masks):
            for channel, k in zip((r, g, b), shift[:3]):
                self.tiles[i] |= (
                    np.minimum(channel[:, None, None] * mask, 255).astype(np.uint32)
                    << k
                )
        self.tiles = self.tiles.reshape(-1, CH, CW)
        lookup = {ch: i for i, ch in enumerate(chars)}
        self.text = np.zeros((ROWS, COLS), np.int32)  # teks tetap untuk lembar belakang
        for row in range(ROWS):
            line = ""
            while len(line) < COLS + 12:
                line += WORDS[rng.integers(len(WORDS))] + " " * int(rng.integers(1, 4))
            shifted = line[int(rng.integers(0, 12)) :]
            self.text[row] = [lookup.get(c, 1) for c in shifted[:COLS]]
        self.chroma = (1 + rng.normal(0, 0.07, (ROWS * COLS, 3))).astype(np.float32)
        self.petals = rng.uniform(0, 1, (110, 5))
        px, py = (
            g.ravel()
            for g in np.meshgrid(np.linspace(-1, 1, 17), np.linspace(-1, 1, 11))
        )
        ok = px**2 + py**2 * (1.4 + 0.8 * px) < 1
        ok &= ~((px > 0.7) & (np.abs(py) < 0.2))  # takik kelopak sakura
        self.shape = np.stack([px[ok], py[ok]], 1)
        self.canvas = pygame.Surface((WIDTH, HEIGHT), 0, 32)

    def camera(self, t):
        k = float(smooth(9.0, 13.5, t))
        zoom = 0.74 * (1 + 0.62 * k)  # piksel layar per piksel gambar
        return zoom, 448 + 4 * k, 625 - 100 * k

    def wind_petals(self, t):
        """Kelopak angin (intro) dan kelopak jatuh di latar depan."""
        a, b, c, d, e = self.petals.T
        gust = a[:70] * 1.6 + b[:70] * 0.3
        xs, ys, ss, al = [], [], [], []
        for wave, start in enumerate((0.0, 3.6, 5.6)):
            u = (t - start - gust) / 1.7
            m = (u > 0) & (u < 1)
            n = 70 if wave == 0 else 34
            m[n:] = False
            xs.append(-80 + 1100 * u[m] + 260 * (c[:70][m] - 0.5))
            ys.append(
                40
                + 900 * u[m]
                + 420 * (d[:70][m] - 0.5)
                + 45 * np.sin(7 * u[m] + 9 * e[:70][m])
            )
            ss.append(8 + 11 * e[:70][m])
            al.append(6 * t + 9 * a[:70][m])
        fall = smooth(2.5, 4.0, t)
        a2, b2, c2 = a[70:], b[70:], c[70:]
        if fall > 0:
            prog = (b2 + (t - 2.5) * (0.045 + 0.04 * c2)) % 1
            xs.append(20 + 860 * a2 + 45 * np.sin(1.3 * t + 9 * c2))
            ys.append(-40 + 1380 * prog)
            ss.append((6 + 9 * d[70:]) * fall)
            al.append(1.4 * t * (c2 - 0.5) * 3 + 9 * b2)
        x, y, s, ang = (np.concatenate(v) for v in (xs, ys, ss, al))
        sx, sy = (
            self.shape[:, 0][None],
            self.shape[:, 1][None] * (0.35 + 0.65 * np.abs(np.cos(ang * 0.7)))[:, None],
        )
        c_, s_ = np.cos(ang)[:, None], np.sin(ang)[:, None]
        px = x[:, None] + s[:, None] * (sx * c_ - sy * s_)
        py = y[:, None] + s[:, None] * (sx * s_ + sy * c_)
        color = mix(
            (255, 138, 184),
            (255, 230, 240),
            np.broadcast_to(self.shape[:, 0] * 0.5 + 0.5, px.shape),
        )
        return px.ravel(), py.ravel(), color.reshape(-1, 3)

    def frame(self, t):
        live = self.when <= t
        sway = self.sway[live]
        x = self.x[live] + sway * 7 * np.sin(1.8 * t + self.y[live] * 0.012)
        y = self.y[live] + sway * 4 * np.sin(1.4 * t + self.x[live] * 0.015)
        color = self.color[live]  # salinan
        age = t - self.when[live]
        new = age < 1.0
        if new.any():
            color[new] = mix(
                color[new], (255, 236, 244), 0.8 * np.exp(-age[new] / 0.25)
            )
        lx, ly, lz, lc = self.lilies.points(t)
        kind = np.r_[self.kind[live], np.zeros(len(lx), np.float32)]
        x, y = np.r_[x, lx], np.r_[y, ly]
        z, color = (
            np.r_[self.z[live], lz],
            np.concatenate([color.astype(np.float32), lc]),
        )

        zoom, fx, fy = self.camera(t)
        grid = np.zeros((ROWS * COLS, 3))
        depth = np.full(ROWS * COLS, -100.0)
        order = np.argsort(z)
        col = ((WIDTH / 2 + (x[order] - fx) * zoom) // CW).astype(np.int32)
        row = ((HEIGHT / 2 + (y[order] - fy) * zoom) // CH).astype(np.int32)
        ok = (col >= 0) & (col < COLS) & (row >= 0) & (row < ROWS)
        cells = row[ok] * COLS + col[ok]
        grid[cells] = color[order][ok]
        depth[cells] = z[order][ok]
        kinds = np.zeros(ROWS * COLS, np.int8)
        kinds[cells] = kind[order][ok]
        # garis tepi lembut di sisi bentuk yang berada di belakang
        d = depth.reshape(ROWS, COLS)
        near = np.maximum.reduce([np.roll(d, k, a) for k in (-1, 1) for a in (0, 1)])
        grid *= (1 - 0.42 * ((near - d > 4.5) & (d > -90)))[..., None].reshape(-1, 1)
        grid[kinds == 2] *= self.chroma[kinds == 2]  # kilau warna di kertas
        px, py, pc = self.wind_petals(t)  # ruang layar, selalu di depan
        col, row = (
            (px * WIDTH / 896 // CW).astype(np.int32),
            (py * HEIGHT / 1200 // CH).astype(np.int32),
        )
        ok = (col >= 0) & (col < COLS) & (row >= 0) & (row < ROWS)
        grid[row[ok] * COLS + col[ok]] = pc[ok]

        grid = np.clip(grid, 0, 255).reshape(ROWS, COLS, 3).astype(np.float32)
        lum = grid @ np.array((0.3, 0.55, 0.15), np.float32)
        level = np.clip(
            (1 - (1 - lum / 255) ** 1.7) ** 0.62 * (len(RAMP) - 1) + 0.5,
            0,
            len(RAMP) - 1,
        ).astype(np.int32)
        level[(lum > 4) & (level == 0)] = 1
        q = (grid / 17 + 0.5).astype(np.int32)
        level = np.where(
            (kinds.reshape(ROWS, COLS) == 1) & (lum > 4), self.text, level
        )  # lembar belakang: teks
        index = level * 4096 + q[..., 0] * 256 + q[..., 1] * 16 + q[..., 2]
        image = self.tiles[index].transpose(0, 2, 1, 3).reshape(ROWS * CH, COLS * CW)
        pixels = pygame.surfarray.pixels2d(self.canvas)
        pixels[: COLS * CW, : ROWS * CH] = image.T
        del pixels
        small = pygame.surfarray.make_surface(grid.astype(np.uint8).swapaxes(0, 1))
        glow = pygame.transform.smoothscale(small, (COLS // 3, ROWS // 3))
        glow = pygame.transform.smoothscale(glow, (COLS * CW, ROWS * CH)).convert(
            self.canvas
        )
        glow.fill((70, 62, 72), special_flags=pygame.BLEND_RGB_MULT)
        self.canvas.blit(glow, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
        return self.canvas


def main():
    pygame.init()
    fit = min(1.0, pygame.display.get_desktop_sizes()[0][1] * 0.9 / HEIGHT)
    size = (round(WIDTH * fit), round(HEIGHT * fit))
    window = pygame.display.set_mode(size)
    scene, clock = Scene(), pygame.time.Clock()
    t, paused = 0.0, False
    running = True
    while running:
        dt = min(clock.tick(FPS) / 1000, 0.1)
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (
                event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
            ):
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    paused = not paused
                elif event.key == pygame.K_r:
                    t = 0.0
        if not paused:
            t += dt
        canvas = scene.frame(t)
        pygame.display.set_caption(f"Sakura Blush Lily - {clock.get_fps():.0f} FPS")
        window.blit(
            canvas
            if size == (WIDTH, HEIGHT)
            else pygame.transform.smoothscale(canvas, size),
            (0, 0),
        )
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()
