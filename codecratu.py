"""Ten flowers open behind one full moon. by codecratu"""
# © 2026 codecratu. Free to run and learn from. Please do not repost.
import os
import sys
import time
import numpy as np

COLS, ROWS, FPS, SECONDS = 180, 98, 30, 26 / 3
SOLID = 0.30            # how much colour sits behind the letters
RAMP = np.array(list(" .:-~+=<>itcoxnevaurjzfYXUO08&%B$#@"))
rng = np.random.default_rng(7)
DICE = rng.random((ROWS, COLS))
MOONLIT = 0.262         # first the moon is alone for a moment
BEAT = 0.4295           # then one flower on every beat
LAP = MOONLIT + 10 * BEAT

# every letter is painted from four smaller dots
X, Y = np.meshgrid(np.arange(COLS * 2) * 3 + 1.5 - 540,
                   np.arange(ROWS * 2) * 5 + 2.5 - 490)
NOISE = rng.random(X.shape)
MOON = 128

GREEN, DARK = (74, 142, 62), (14, 52, 34)


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def mix(a, b, k):
    return np.array(a) + (np.array(b) - np.array(a)) * k[..., None]


class Picture:
    def __init__(self, grow=1.0, spin=0.0, flip=1):
        self.ink = np.zeros(X.shape + (3,))
        self.grow, self.spin, self.flip = grow, spin, flip

    def petal(self, x, y, angle, long, wide, heart, tip,
              rim=None, bend=0.0, ruffle=0.0, spots=None,
              point=1.0, vein=0.12, arch=0.0):
        # the whole flower turns a little and grows while it opens
        g, a = self.grow, np.radians(angle) + self.spin
        dx, dy = X * self.flip - x, Y - y
        u = (dx * np.cos(a) + dy * np.sin(a)) / (long * g)
        v = (dy * np.cos(a) - dx * np.sin(a)) / (wide * g)
        v = v - bend * u ** 2
        if arch:
            # a wide round petal with a wavy end
            wave = np.sin(v * 9 + angle) + 0.6 * np.sin(v * 21)
            u = u * (1 + arch * v ** 2 + 0.028 * wave)
        s = np.clip(u, 0, 1)
        shape = np.sin(np.pi * s ** 0.8) ** 0.9
        shape *= (1 - s ** 4) ** point
        if arch:
            shape = smooth(s * 1.5) * (1 - s ** 9) ** 0.5
        shape *= 1 + ruffle * np.sin(s * 34 + angle + 3 * np.sign(v))
        shape = np.maximum(shape, 1e-3)
        side = v / shape
        on = (np.abs(side) < 1) & (u > 0) & (u < 1)
        # a soft shadow on whatever lies behind this petal
        near = np.clip(1.45 - np.abs(v) / (shape + 0.12), 0, 1)
        near = near * (u > 0) * (u < 1.04)
        self.ink *= (1 - 0.6 * smooth(near * 2.2))[..., None]
        colour = mix(heart, tip, smooth(s * 1.35))
        if rim is not None:
            edge = smooth(np.abs(side) * 3.2 - 2)
            if arch:
                edge = np.maximum(edge, smooth(s * 7 - 5.8)) * 0.6
            colour = mix(colour, rim, edge)
        if spots is not None:
            cell = np.sin(s * 47 + 3 * angle)
            cell *= np.sin(side * 9 + s * 21)
            dot = smooth((cell - 0.42) * 5) * smooth((0.86 - s) * 5)
            colour = mix(colour, spots, dot * (np.abs(side) < 0.8))
        # light: a round fold, a bright middle line, thin veins
        fold = 0.62 + 0.5 * np.sqrt(np.clip(1 - side ** 2, 0, 1))
        fold = fold * (0.9 - 0.24 * side * np.sign(np.cos(a) + 0.01))
        fold += 0.22 * np.exp(-(side / 0.09) ** 2) * (1 - s)
        fold += vein * np.sin(side * 15 + s * 2) * (1 - 0.5 * s)
        fold *= 0.55 + 0.5 * smooth(s * 2.4)
        light = colour * np.clip(fold, 0.12, 1.5)[..., None]
        self.ink[on] = light[on]

    def line(self, x0, y0, x1, y1, thick, colour, sag=0.0):
        # stems, threads and stamens
        dx, dy = X * self.flip - x0, Y - y0
        ax, ay = (x1 - x0), (y1 - y0)
        size = np.hypot(ax, ay)
        s = np.clip((dx * ax + dy * ay) / size ** 2, 0, 1)
        d = (dy * ax - dx * ay) / size - sag * s * (1 - s) * 4
        off = np.hypot(d, np.hypot(dx - ax * s, dy - ay * s)
                       * ((s <= 0) | (s >= 1)))
        on = off < thick
        k = np.sqrt(np.clip(1 - (off / thick) ** 2, 0, 1))
        k = 0.65 + 0.55 * k
        self.ink[on] = (np.array(colour) * k[..., None])[on]

    def stamens(self, x, y, angles, long, stalk, head):
        for a in angles:
            r = np.radians(a)
            ex, ey = x + long * np.cos(r), y + long * np.sin(r)
            self.line(x, y, ex, ey, 3.5, stalk, 10)
            i, j = 13 * np.sin(r), 13 * np.cos(r)
            self.line(ex - i, ey + j, ex + i, ey - j, 7, head)

    def leaf(self, x, y, angle, long, wide, bend=0.2):
        self.petal(x, y, angle, long, wide, DARK, (58, 150, 88),
                   bend=bend, vein=0.3)


# the ten flowers, each one a small recipe
def lilies(p):
    a, b = (120, 0, 62), (236, 38, 150)
    for x, y, s, turn in ((-250, -20, 0.92, -18), (205, 10, 1.1, 14)):
        p.line(x, y, x * 0.5, 480, 8, GREEN, 40)
        for t, k in ((-152, 1), (-92, 1.05), (-32, 1), (176, .9), (8, 1.1),
                     (62, .85), (118, .8)):
            p.petal(x, y, t + turn, 250 * s * k, 62 * s, a, b,
                    (255, 120, 200), bend=0.25)
        p.stamens(x, y, (-120, -88, -60), 120 * s, (240, 150, 190),
                  (120, 40, 30))


def nigella(p):
    for k in range(18):
        a = np.radians(k * 20 + 7 * np.sin(k * 5))
        q = 400 + 90 * np.sin(k * 3.1)
        x, y = q * np.cos(a), q * np.sin(a)
        p.line(x * 0.3, y * 0.3, x, y, 3, (52, 96, 60), 26)
        p.line(x * 0.7, y * 0.7, x * 1.05 + 60 * np.sin(k), y * 0.8, 2.5,
               (44, 84, 54), 8)
    rings = ((11, 350, 66), (9, 266, 60), (7, 180, 50))
    for ring, (n, r, w) in enumerate(rings):
        for k in range(n):
            a = 360 / n * (k * 4 % n) + ring * 17
            p.petal(0, 20, a, r * (1 + 0.17 * np.sin(k * 7)), w,
                    (168, 236, 255), (10, 118 + 26 * ring, 232),
                    (92, 214, 255), bend=0.18, point=1.7, vein=0.2)


def orange(p):
    p.leaf(-60, 60, 128, 520, 60)
    p.leaf(60, 60, 48, 480, 56, -0.2)
    a, b = (150, 22, 0), (255, 98, 16)
    for t, r, w in ((-150, 440, 112), (-32, 440, 104), (92, 380, 106),
                    (-92, 400, 122), (28, 430, 122), (152, 430, 124)):
        p.petal(-20, 20, t, r, w, a, b, (255, 160, 60), bend=0.16,
                spots=(110, 14, 6))
    p.stamens(-20, 20, (-66, -20, 12, 60, 120, -120), 235, (255, 170, 80),
              (70, 16, 12))


def trumpet(p):
    p.line(330, -150, 420, 490, 14, GREEN, -50)
    back, front = (112, 128, 84), (226, 232, 206)
    p.petal(390, -160, 158, 500, 150, (120, 150, 88), (206, 214, 180),
            bend=-0.1, vein=0.2)
    for t, r, w, h in ((-112, 330, 92, -.2), (-160, 400, 90, .25),
                       (172, 430, 96, .1), (128, 440, 98, -.2),
                       (74, 400, 90, -.35)):
        p.petal(60, -70, t, r, w, back, front, (255, 255, 244), bend=h,
                vein=0.16)
    p.stamens(60, -70, (150, 166, 184), 215, (190, 210, 130),
              (214, 160, 40))


def stargazer(p):
    p.line(120, 60, 420, -330, 9, GREEN, 30)
    for x, y, s in ((330, -230, 0.52), (-60, 30, 1)):
        for t, r, w in ((-142, 390, 78), (-28, 380, 76), (92, 390, 80),
                        (-88, 360, 104), (30, 390, 108), (150, 400, 108)):
            p.petal(x, y, t - 8, r * s, w * s, (214, 40, 150),
                    (250, 160, 226), (255, 226, 248), bend=0.2,
                    ruffle=0.04, spots=(150, 0, 80))
        p.stamens(x, y, (-120, -70, -30, 20, 200), 210 * s,
                  (190, 230, 150), (130, 40, 20))


def orchid(p):
    p.line(-540, -300, -60, 0, 11, GREEN, -46)
    p.line(540, 380, 60, 60, 9, GREEN, -40)
    white, spot = (232, 222, 250), (96, 20, 130)
    for t, r, w in ((-90, 330, 104), (38, 380, 96), (142, 380, 96)):
        p.petal(0, 0, t, r, w, (196, 176, 236), white, (150, 170, 250),
                spots=spot)
    for t, h in ((-14, -.25), (194, .25)):
        p.petal(0, -10, t, 350, 142, (206, 180, 240), white,
                (170, 150, 250), bend=h, spots=spot)
    for t, h in ((62, -.3), (118, .3)):
        p.petal(0, 60, t, 220, 70, (150, 60, 20), (240, 170, 50), bend=h)
    p.petal(0, 90, 90, 260, 92, (236, 150, 40), (255, 240, 226),
            (220, 90, 170), ruffle=0.08, spots=(170, 60, 20))


def hibiscus(p):
    for x, y, t in ((-170, 180, 160), (-200, 200, 118), (230, 220, 30),
                    (180, 230, 74), (-230, 120, 200)):
        p.leaf(x, y, t, 330, 96)
    for t, r in ((-162, 410), (-18, 420), (126, 390), (-90, 390),
                 (54, 400)):
        p.petal(0, 0, t, r, 205, (70, 0, 10), (226, 8, 22),
                (255, 74, 66), ruffle=0.03, bend=0.1, vein=0.2,
                arch=0.24)
    p.line(20, 10, 236, -196, 8, (255, 190, 90), 26)
    for k in range(12):
        x, y = 170 + k * 7, -132 - k * 7
        q = 20 * (-1) ** k
        p.line(x, y, x + q, y + q * 0.8, 5, (255, 214, 70))


def blue_lily(p):
    p.line(0, 250, -30, 490, 13, GREEN, 12)
    a, b = (60, 104, 170), (190, 222, 255)
    for t, r, w, h in ((-158, 440, 82, .5), (-22, 440, 82, -.5),
                       (-122, 520, 92, .2), (-58, 520, 92, -.2)):
        p.petal(0, 230, t, r, w, a, b, (240, 250, 255), bend=h)
    p.stamens(0, 200, (-112, -98, -84, -70), 420, (170, 214, 160),
              (140, 24, 40))
    p.petal(0, 270, -140, 440, 92, a, b, (240, 250, 255), bend=.32)
    p.petal(0, 270, -40, 440, 92, a, b, (240, 250, 255), bend=-.32)
    p.petal(0, 285, -90, 330, 104, a, b, (240, 250, 255))


def queen(p):
    for t, r, w, h in ((-170, 470, 94, .3), (-50, 440, 104, .3),
                       (70, 420, 96, .4), (-112, 420, 132, .1),
                       (8, 460, 138, .25), (128, 450, 136, .2)):
        p.petal(0, 10, t, r, w, (120, 0, 60), (240, 14, 132),
                (255, 236, 250), bend=h, ruffle=0.10, spots=(110, 0, 50))
    p.stamens(0, 10, (100, 124, 148, 172, -60), 230, (170, 220, 110),
              (150, 60, 20))


def gladiolus(p):
    for x, t in ((-60, -104), (50, -78), (-20, -116), (20, -66)):
        p.leaf(x, 480, t, 800, 34, 0.5 * np.sign(t + 90))
    p.line(0, 490, 20, -490, 11, GREEN, 16)
    for k in range(6):
        way, y, s = (-1) ** k, 330 - k * 128, 1.08 - k * 0.12
        for t, r in ((-70, 1), (70, .9), (-28, 1.1), (30, 1.1), (0, .95)):
            t = t if way > 0 else 180 - t
            p.petal(way * 26, y, t - 18 * way, 235 * r * s, 66 * s,
                    (180, 214, 130), (255, 236, 244), (255, 176, 214),
                    ruffle=0.07)


FLOWERS = [lilies, nigella, orange, trumpet, stargazer,
           orchid, hibiscus, blue_lily, queen, gladiolus]


# the moon: grey seas and craters on a warm ball
def cloud(size):
    small = rng.random((int(980 / size) + 3, int(1080 / size) + 3))
    gx, gy = (X + 540) / size, (Y + 490) / size
    i, j = gx.astype(int), gy.astype(int)
    a, b = smooth(gx - i), smooth(gy - j)
    top = small[j, i] * (1 - a) + small[j, i + 1] * a
    low = small[j + 1, i] * (1 - a) + small[j + 1, i + 1] * a
    return top * (1 - b) + low * b


FAR = np.hypot(X, Y)
SEAS = 0.42 * cloud(44) + 0.34 * cloud(21) + 0.24 * cloud(10)
SEAS = smooth((SEAS - 0.42) * 5.5)
LUNA = mix((255, 224, 154), (168, 92, 44), SEAS * 0.9)
for _ in range(34):
    a, r = rng.random() * 6.3, MOON * rng.random() ** 0.5 * 0.92
    q = rng.uniform(4, 13)
    hole = np.hypot(X - r * np.cos(a), Y - r * np.sin(a)) / q
    LUNA *= (1 + 0.26 * np.exp(-((hole - 1) / 0.3) ** 2)
             - 0.24 * (hole < 0.8))[..., None]
BALL = np.sqrt(np.clip(1 - (FAR / MOON) ** 2, 0, 1))
LUNA *= (0.70 + 0.36 * BALL)[..., None]
DISC = np.clip((MOON - FAR) / 4 + 0.5, 0, 1)[..., None]
HALO = np.exp(-np.clip(FAR - MOON, 0, None) / 46)[..., None]


def flower(t):
    # the moon alone, then ten flowers, and once more from the top
    lap, s = divmod(t, LAP)
    turn, s = divmod(s - MOONLIT, BEAT)
    if turn < 0 or turn > 9:
        return np.zeros(X.shape + (3,))
    p = Picture(grow=1.06 - 0.42 * np.exp(-s * 15) + 0.05 * s,
                spin=-0.55 * np.exp(-s * 17), flip=1 - 2 * (lap % 2))
    FLOWERS[int(turn)](p)
    return p.ink


def draw(t):
    # a slow shutter makes every new flower rush in as a blur
    fresh = (t % LAP - MOONLIT) % BEAT < 0.12
    shots = [t + k * 0.009 for k in range(4)] if fresh else [t]
    ink = sum(flower(s) for s in shots) / len(shots)

    # moonlight falls on the petals, corners stay dark
    ink = ink * (0.72 + 0.62 * np.exp(-FAR / 300))[..., None]
    ink += HALO * (58, 38, 18) * (1 + 0.12 * np.sin(t * 2.4))
    ink += (NOISE[..., None] * 0.7 + 0.3) * (9, 9, 20)

    # the petals shine through the moon a little
    glow = LUNA * 0.93 + ink * 0.26
    ink = ink * (1 - DISC) + glow * DISC

    # four small dots become one letter
    ink = ink.reshape(ROWS, 2, COLS, 2, 3).mean((1, 3)).clip(0, 255)
    light = ink.max(2) / 255
    level = light ** 0.8 * (len(RAMP) - 1) + (DICE - 0.5) * 4 * light
    level = np.clip(level, 0, len(RAMP) - 1)
    return RAMP[level.astype(int)], ink


def play(speed=15):
    # run me: zoom your terminal out until 180 x 99 fits
    os.system("")
    shots, count = [], round(SECONDS * speed)
    for k in range(count):
        # drawing takes a while, so every picture is made first
        print(f"\rDrawing picture {k + 1} of {count}", end="", flush=True)
        scr, ink = draw(k / speed)
        out, last = "\033[H", None
        for row, cols in zip(scr, ink.astype(int) // 24 * 24):
            for ch, (r, g, b) in zip(row, cols.tolist()):
                if (r, g, b) != last:
                    last = r, g, b
                    out += f"\033[38;2;{r};{g};{b}m"
                    out += f"\033[48;2;{r // 2};{g // 2};{b // 2}m"
                out += ch
            out += "\n"
        shots.append(out)
    start = time.time()
    while True:
        sys.stdout.write(shots[int((time.time() - start) * speed) % count])
        sys.stdout.flush()
        time.sleep(0.5 / speed)


if __name__ == "__main__":
    play()
