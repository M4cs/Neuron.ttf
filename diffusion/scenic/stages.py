"""Sixteen procedural settings for training. Coordinates use the 192 × 108
categorical canvas from scenic.fields. Only trained coefficients and ink banks
are needed for inference. Every seed changes detail around a stable composition.
"""

from pathlib import Path
import json
import math
import random
import numpy as np

if __package__:
    from .fields import Field, H, W, INKS, sky_inks
else:
    from fields import Field, H, W, INKS, sky_inks

settings = json.loads(Path(__file__).with_name("stages.json").read_bytes())
extra = list(settings)


def landscape(scene, seed):
    if scene not in settings:
        raise ValueError(scene)
    page = Stage(seed)
    getattr(page, scene)()
    return np.asarray(page.image, dtype=np.uint8)


def sample(scene, seed, w=72, h=48, rng=None):
    """Apply the same nine-sample vote and highlight priority as the trainer."""
    if rng is None:
        rng = np.random.default_rng(seed)
    raw = landscape(scene, seed)
    sky = sky_inks(settings[scene]["sky"], rng)
    image = np.where(raw == 0, sky, INKS[raw]).astype(np.uint8)
    y = np.floor((np.arange(3 * h).reshape(h, 3) + 0.5) * H / (3 * h)).astype(int)
    x = np.floor((np.arange(3 * w).reshape(w, 3) + 0.5) * W / (3 * w)).astype(int)
    patches = image[y[:, :, None, None], x[None, None, :, :]]
    count = np.stack([(patches == j).sum((1, 3)) for j in range(8)])
    return np.where(count[7] >= 3, 7, count.argmax(0)).astype(np.uint8)


class Stage(Field):
    def stars(self, n, ymax, seed=9003):
        # Stable clusters survive voting. Individual glints vary in intensity.
        field = random.Random(seed)
        for i in range(n):
            x = field.randrange(W)
            y = field.randrange(ymax)
            z = field.choice((1, 2, 2, 2, 3))
            if self.r(0, 11):
                self.box(x, y, z, z, 8 if i % 4 else 7)
        for _ in range(n // 4):
            self.box(self.r(0, W), self.r(0, ymax), 2, 1, self.pick((7, 8)))

    def cable(self, x, y, u, v, slack, ink=5, width=2):
        last = x, y
        for k in range(1, 9):
            t = k / 8
            curr = round(x + (u - x) * t), round(y + (v - y) * t + 4 * t * (1 - t) * slack)
            self.line(*last, *curr, ink, width)
            last = curr

    def floorboards(self, y, light=7, main=3):
        self.ground(y, main)
        for end in range(-80, 290, 38):
            self.line(96 + (end - 96) // 2, y, end, H, 4, 2)
        for yy in [y + 7, y + 19, y + 34]:
            self.box(0, yy, W, 2, 4)
            self.box(0, yy + 2, W, 2, light)
        self.gleams(0, W, y + 3, H - 1, 32, (3, 4, light), 11, 2)

    def stadium(self):
        for x, y, w in [(6, 10, 18), (60, 19, 12), (113, 9, 20), (173, 18, 21)]:
            self.cloud(x, y, w)
        self.ledge(4, [(-4, 30), (28, 26), (75, 37), (102, 35), (155, 23), (198, 32)])
        self.ground(36, 5)
        for x in range(-2, W, 5):
            for j in range(3):
                color = (
                    self.pick((3, 4, 8)) if self.r(0, 6) == 0 else [3, 7, 4, 3, 8, 4][(x // 5 + j * 2) % 6]
                )
                self.box(x, 35 + j * 5, 4, 3, color)
        self.box(0, 50, W, 4, 8)
        for x in (18, 174):
            self.box(x - 2, 7, 5, 28, 5)
            self.box(x - 14, 4, 29, 14, 5)
            for k in range(4):
                self.box(x - 11 + k * 6, 6, 4, 4, 8)
                self.box(x - 11 + k * 6, 12, 4, 4, 8)
        for x in (48, 79, 115, 143):
            self.box(x, 16, 2, 19, 5)
            self.poly(7, (x + 2, 16), (x + 17, 20), (x + 2, 24))

    def starrysky(self):
        # An inclined river of stars and a pair of shooting stars. No disks,
        # planets or ground plane to compete with an orbiting subject.
        def ridge(u):
            return 91 - 0.401 * u + 8 * math.sin(u * 0.046)

        xx = range(-12, 215, 9)
        for z, offset, w, phase in ((4, 0, 21, 1.6), (3, 0, 11, 0.3), (7, -2, 4, 1.1), (4, 6, 2, 2.1)):

            def y(x, side):
                bank = w * (0.90 + 0.31 * math.cos(x * 0.13 + phase))
                return round(ridge(x) + offset + side * bank) + self.r(-1, 1)

            self.poly(z, *[(x, y(x, -1)) for x in xx], *[(x, y(x, 1)) for x in reversed(xx)])
        fixed = random.Random(91828)
        for i in range(125):
            x = fixed.randrange(W)
            y = round(ridge(x) + fixed.uniform(-14, 14))
            self.box(x, y, 2, 2, 8 if i % 3 else 3)
        self.stars(152, H)
        for x, y, n in [
            (15, 17, 5),
            (34, 59, 4),
            (69, 12, 3),
            (119, 88, 4),
            (147, 54, 5),
            (178, 91, 3),
            (169, 8, 3),
            (9, 83, 3),
        ]:
            self.spark(x, y, n + self.r(0, 1), 8)
            if n >= 4:
                for u in (-5, 5):
                    self.box(x + u, y - 4, 2, 2, 7)
        for x, y in [(38, 31), (154, 78)]:
            self.line(x, y, x + 25, y - 17, 7, 3)
            self.line(x, y, x + 14, y - 9, 8, 2)
            self.spark(x, y, 3, 8)

    def moonwood(self):
        # There is no sun or moon sprite. Cool rim lighting picks out the hills.
        self.stars(85, 50)
        for x, y in ((23, 18), (46, 8), (148, 22), (178, 6)):
            self.spark(x, y, 3)
        self.ledge(7, [(-4, 48), (34, 27), (56, 47), (75, 38), (122, 49), (146, 30), (196, 52)])
        for x, y in [(34, 27), (75, 38), (146, 30)]:
            self.poly(8, (x - 10, y + 6), (x, y), (x + 9, y + 8), (x, y + 4))
        self.ledge(3, [(-6, 33), (23, 38), (74, 64), (119, 54), (148, 48), (197, 26)])
        for x in range(-3, 205, 10):
            h = round(13 + 7 * math.cos(x / 16))
            y = round(49 + 18 * math.sin(x / 62))
            self.pine(x, y, h + self.r(-2, 2), 4)
        self.ledge(4, [(-3, 49), (32, 52), (75, 67), (121, 65), (154, 51), (195, 43)])
        self.poly(
            7, (93, 61), (126, 68), (82, 81), (119, 93), (114, 105), (47, 105), (73, 97), (62, 81), (113, 69)
        )
        self.gleams(79, 114, 74, 101, 22, (3, 8), 10)
        for x, y, h in [
            (33, 80, 44),
            (60, 80, 28),
            (124, 74, 24),
            (168, 88, 61),
            (191, 90, 87),
            (12, 87, 76),
        ]:
            self.pine(x, y, h + self.r(-2, 2), 5, 7)
        self.ledge(5, [(-6, 68), (26, 74), (58, 90), (81, 100), (126, 106), (155, 83), (197, 72)])
        self.gleams(0, 52, 85, 104, 13, (4, 7), 7, 2)
        self.gleams(154, 191, 84, 105, 13, (4, 7), 7, 2)

    def soccerpitch(self):
        self.stadium()
        self.ground(54, 3)
        for x in range(-4, 201, 37):
            self.poly(4, (x, 54), (x + 18, 54), (2 * x + 36 - 96, 110), (2 * x - 96, 110))
        self.box(0, 56, W, 2, 8)
        self.box(0, 101, W, 3, 8)
        self.draw.ellipse((55, 63, 137, 94), outline=8, width=3)
        self.box(94, 54, 4, 51, 8)
        self.oval(96, 78, 5, 3, 8)
        for x, s in [(0, 1), (191, -1)]:
            self.line(x, 63, x + 25 * s, 63, 8, 2)
            self.line(x + 25 * s, 63, x + 6 * s, 91, 8, 3)
            self.line(x, 91, x + 6 * s, 91, 8, 2)
        self.gleams(0, 191, 59, 105, 28, (3, 4), 6)

    def backstage(self):
        self.ground(0, 5)
        self.box(58, 0, 74, 74, 0)
        self.poly(3, (56, 0), (96, 0), (94, 12), (63, 69), (45, 69))
        self.poly(3, (132, 0), (101, 0), (109, 15), (131, 69), (142, 69))
        for x in (42, 136):
            for delta, c in ((0, 4), (6, 3), (12, 7), (16, 4)):
                self.box(x + delta, 0, 7, 81, c)
            self.box(x - 2, 35, 24, 6, 7)
        self.box(0, 0, W, 7, 5)
        for x in (70, 94, 119):
            self.box(x, 6, 12, 10, 5)
            self.box(x + 2, 14, 8, 4, 8)
        self.floorboards(78, 4, 5)
        # A lit dressing mirror on the left and stacked flight cases on the right.
        self.box(2, 11, 42, 53, 4)
        self.box(9, 17, 28, 40, 5)
        self.poly(3, (10, 31), (23, 18), (35, 18), (10, 45))
        self.poly(3, (15, 56), (35, 35), (35, 43), (22, 56))
        for y in range(16, 62, 9):
            for x in (5, 40):
                self.oval(x, y, 2, 3, 8)
        for x in range(14, 36, 9):
            self.circle(x, 13, 2, 8)
        self.box(0, 63, 46, 8, 7)
        self.box(6, 70, 5, 23, 4)
        for x, y in ((150, 55), (158, 24), (127, 68)):
            self.box(x, y, 42, 29, 3)
            self.box(x + 3, y + 3, 36, 23, 5)
            self.box(x, y + 8, 42, 3, 4)
            self.box(x + 14, y + 12, 14, 5, 3)
            for u in (x + 3, x + 33):
                self.box(u, y + 6, 4, 8, 8)
                self.box(u, y + 29, 5, 4, 5)
        self.gleams(2, W, 91, 106, 24, (4, 3), 10)

    def gym(self):
        self.ground(0, 4)
        for x in range(5, 190, 38):
            self.box(x, 3, 34, 37, 0)
            self.box(x + 15, 3, 3, 37, 5)
            self.box(x, 15, 34, 3, 5)
            self.line(x + 2, 32, x + 10, 23, 8, 2)
        self.box(0, 40, W, 4, 5)
        self.box(0, 48, W, 5, 7)
        self.tiles(80, 3, 4, 5)
        for x in (10, 37, 154, 182):
            self.box(x, 0, 5, 80, 5)
        # A wall clock, dumbbell rack, exercise mats and hanging bag.
        self.circle(92, 20, 13, 5)
        self.circle(92, 20, 11, 8)
        self.line(92, 20, 92, 12, 5, 3)
        self.line(92, 20, 100, 24, 5, 3)
        for x in (5, 45):
            self.box(x, 44, 5, 46, 5)
        for y in (48, 65, 79):
            self.box(2, y, 52, 5, 5)
            for x in (7, 24, 41):
                self.box(x - 1, y - 5, 14, 4, 8)
                self.box(x - 2, y - 9, 5, 11, 5)
                self.box(x - 2, y - 10, 5, 3, 3)
                self.box(x + 9, y - 9, 5, 11, 5)
                self.box(x + 9, y - 10, 5, 3, 3)
        self.line(169, 0, 155, 27, 5, 3)
        self.line(169, 0, 182, 27, 5, 3)
        self.draw.rounded_rectangle((153, 22, 184, 76), radius=9, fill=7)
        self.box(153, 30, 32, 5, 5)
        self.box(153, 58, 32, 6, 5)
        self.box(157, 39, 4, 14, 8)
        self.oval(168, 85, 19, 4, 4)
        self.poly(4, (26, 91), (97, 91), (122, 104), (10, 104))
        self.line(14, 102, 114, 102, 7, 3)
        self.gleams(0, W, 90, 107, 24, (4, 3), 8)

    def dancefloor(self):
        self.ground(0, 5)
        for x in (9, 42, 154, 186):
            u = 192 - x
            self.poly(4, (x - 5, 5), (x + 7, 5), (u + 23, 58), (u - 11, 58))
            self.line(x, 6, u, 58, 3 if x % 2 else 7, 3)
            self.box(x - 6, 0, 13, 9, 3)
            self.box(x - 5, 8, 11, 3, 8)
        for x in range(0, 196, 7):
            h = 10 + round(6 * math.sin(x * 0.21)) + self.r(-2, 2)
            self.box(x, 64 - h, 5, h, 3 if x % 2 else 7)
            self.box(x, 61 - h, 5, 2, 8)
        self.box(0, 65, W, 3, 8)
        self.line(96, 0, 96, 12, 8, 2)
        self.circle(96, 20, 15, 3)
        for y in range(9, 35, 6):
            for x in range(82, 113, 7):
                if (x - 96) ** 2 + (y - 20) ** 2 < 184:
                    self.box(x - 1, y - 2, 6, 4, [4, 7, 3, 8][(x + y // 4) % 4])
        for x, y in [(16, 37), (44, 17), (78, 24), (135, 12), (165, 31), (182, 22)]:
            self.spark(x, y, self.r(3, 5))
        rows = [68, 74, 83, 95, 112]
        for j, (a, b) in enumerate(zip(rows, rows[1:])):

            def point(k, y):
                return (96 + round(k * (13 + (y - 68) * 0.42)), y)

            for k in range(-8, 8):
                c = [3, 4, 7, 4][(j + k) % 4]
                xy = [point(k, a), point(k + 1, a), point(k + 1, b), point(k, b)]
                self.poly(c, *xy)
                self.draw.line(xy + [xy[0]], fill=5, width=2)

    def fishingpier(self):
        self.sun(150, 25, 13)
        for x, y, w in ((9, 12, 22), (69, 22, 17), (105, 9, 13), (184, 20, 14)):
            self.cloud(x, y, w)
        self.ledge(3, [(-8, 22), (22, 38), (48, 27), (99, 49), (135, 45), (160, 36), (196, 33)])
        self.ledge(4, [(-5, 44), (33, 42), (62, 55), (109, 58), (154, 52), (203, 36)])
        for x in (5, 16, 25, 34, 169, 183, 190):
            self.pine(x, 55, self.r(16, 27), 5)
        # A small late sail to the left of the vanishing point.
        self.line(48, 32, 48, 58, 5, 2)
        self.poly(8, (46, 33), (29, 52), (46, 52))
        self.poly(7, (51, 37), (61, 52), (51, 52))
        self.poly(5, (27, 54), (67, 54), (60, 60), (32, 60))
        self.water(60, 3, 4, 151)
        self.poly(5, (56, 64), (136, 64), (184, 109), (8, 109))
        for y in (65, 70, 77, 86, 98):
            h = 4 + (y - 64) // 5
            inset = 56 - (y - 64)
            self.poly(7, (inset, y), (W - inset, y), (W - inset + h, y + h), (inset - h, y + h))
            self.line(inset, y + h, W - inset, y + h, 4, 2)
            self.box(inset + 12, y + 1, 26, 2, 3)
            self.box(W - inset - 35, y + 2, 14, 2, 4)
        for x, sign in ((20, 1), (172, -1)):
            self.cable(x, 64, x + 32 * sign, 51, 11, 5, 3)
            for px, py, height in ((x, 58, 44), (x + 32 * sign, 46, 27)):
                self.box(px - 6, py, 13, height, 5)
                self.box(px - 4, py, 4, height - 3, 4)
                self.oval(px, py, 7, 3, 7)
                self.box(px - 6, py + 6, 13, 3, 8)

    def artstudio(self):
        self.ground(0, 3)
        for x in range(0, W, 19):
            self.box(x, 0, 2, 83, 4)
        self.window(126, 4, 60, 51)
        self.line(130, 20, 144, 7, 8, 3)
        self.line(167, 23, 182, 8, 8, 2)
        for x, y, w, h in ((4, 9, 44, 40), (56, 16, 40, 27), (14, 57, 31, 16)):
            self.box(x, y, w, h, 5)
            self.box(x + 3, y + 3, w - 6, h - 6, 8)
            self.box(x + 6, y + 5, w - 12, h - 11, 0)
            self.oval(x + w - 15, y + 11, 4, 4, 7)
            self.poly(4, (x + 5, y + h - 6), (x + 14, y + h // 2), (x + w - 6, y + h - 6))
            self.poly(7, (x + 10, y + h - 6), (x + w - 10, y + h // 2), (x + w - 5, y + h - 6))
        self.floorboards(77, 7, 4)
        self.box(0, 71, W, 6, 5)
        self.box(12, 77, 8, 24, 5)
        self.box(171, 77, 8, 24, 5)
        self.box(53, 84, 81, 17, 3)
        self.box(59, 88, 69, 9, 4)
        # Two jars of brushes sit just outside the central work area.
        for x, y in ((25, 93), (163, 74)):
            self.oval(x, y, 22, 5, 5)
            for k in range(-2, 3):
                u = x + k * 9
                v = y - 41 + self.r(-4, 4)
                self.line(x, y - 6, u, v, 5, 3)
                self.oval(u, v, 3, 7, 7 if k % 2 else 8)
                self.box(u - 2, v + 3, 5, 3, 5)
            self.box(x - 12, y - 24, 25, 25, 7)
            self.box(x - 14, y - 26, 29, 5, 5)
            self.box(x - 8, y - 18, 4, 15, 8)
            self.oval(x + 4, y - 12, 4, 3, 3)
            self.line(x + 4, y - 12, x + 7, y - 8, 3, 2)
        for x, y in ((47, 103), (155, 96), (183, 91), (71, 75)):
            self.oval(x, y, self.r(5, 9), 2, self.pick((8, 7)))
        self.gleams(142, 187, 99, 107, 8, (3, 8), 7)

    def playpark(self):
        for x, y, w in [(8, 11, 23), (74, 24, 23), (127, 8, 15), (179, 18, 24)]:
            self.cloud(x, y, w)
        self.ledge(4, [(-3, 38), (17, 31), (60, 45), (114, 42), (160, 29), (197, 35)])
        for x in (0, 69, 90, 156, 185):
            self.box(x, 35, 6, 40, 5)
            self.leafy(x, 35, 14, 13, 4, 3)
        self.ground(70, 3)
        self.oval(96, 91, 98, 13, 8)
        self.oval(96, 87, 88, 9, 7)
        # Tower, striped bunting and a double slide.
        for x in (7, 42):
            self.box(x, 32, 6, 53, 5)
        self.box(7, 48, 41, 8, 7)
        self.box(25, 2, 3, 26, 5)
        self.poly(7, (28, 3), (47, 8), (28, 13))
        self.poly(7, (-2, 32), (26, 14), (57, 32))
        self.line(28, 17, 48, 30, 8, 3)
        for y in range(56, 80, 7):
            self.box(13, y, 14, 3, 5)
        points = [(39, 53), (47, 59), (58, 79), (73, 81)]
        self.draw.line(points, fill=5, width=14, joint="curve")
        self.draw.line(points, fill=7, width=10, joint="curve")
        self.draw.line([(x, y - 3) for x, y in points], fill=8, width=3)
        # Climbing bars and a seesaw.
        for x in (141, 181):
            self.box(x, 40, 5, 39, 5)
        self.box(137, 39, 52, 7, 7)
        for x in range(145, 182, 11):
            self.box(x, 44, 2, 11, 5)
            self.box(x - 3, 54, 8, 3, 8)
        self.poly(5, (148, 92), (157, 76), (167, 92))
        self.line(126, 70, 188, 89, 7, 7)
        self.line(126, 67, 188, 86, 8, 2)
        self.circle(157, 80, 4, 5)
        self.line(140, 73, 140, 63, 5, 3)
        self.line(171, 83, 171, 73, 5, 3)
        self.gleams(0, 191, 96, 106, 37, (3, 4, 8), 6, 2)

    def bakerycounter(self):
        self.ground(0, 3)
        for x in range(0, 196, 32):
            self.box(x, 10, 30, 48, 0)
            self.box(x, 33, 30, 3, 8)
        for i, x in enumerate(range(-4, 204, 16)):
            shade = 7 if i % 2 == 0 else 8
            self.box(x, 0, 16, 15, shade)
            self.oval(x + 8, 14, 8, 7, shade)
        self.ground(59, 4)
        self.box(0, 55, W, 5, 5)
        self.box(0, 60, W, 7, 7)
        self.box(0, 69, W, 24, 5)
        self.box(0, 92, W, 5, 8)
        self.box(0, 97, W, 11, 7)
        # Macarons in a lit glass case and two cake stands above it.
        for j, x in enumerate(range(8, 192, 16)):
            y = self.r(82, 85)
            self.oval(x, y, 7, 7, 3 if j % 2 else 7)
            self.box(x - 7, y, 15, 3, 8)
            self.oval(x, y - 4, 4, 2, 8)
        for x in (0, 56, 131, 186):
            self.box(x, 68, 6, 25, 4)
            self.line(x + 8, 76, x + 14, 70, 8, 2)
        for x in (23, 166):
            self.oval(x, 55, 23, 4, 8)
            self.box(x - 4, 47, 9, 9, 5)
            self.box(x - 20, 32, 41, 18, 4)
            self.box(x - 20, 41, 41, 4, 8)
            self.oval(x, 32, 20, 5, 8)
            for j in (-1, 0, 1):
                self.oval(x + j * 12, 29 + self.r(-1, 1), 4, 4, 7)
        for x in range(0, W, 12):
            self.box(x, 99, 7, 9, 4)

    def labbench(self):
        self.ground(0, 4)
        for x in range(0, 193, 24):
            self.box(x, 8, 22, 51, 3)
        for x in (18, 74, 133):
            self.box(x, 3, 41, 9, 5)
            self.box(x + 3, 4, 35, 5, 8)
        # A low strip of high-contrast task lighting.
        self.box(0, 17, W, 5, 5)
        self.box(0, 22, W, 3, 8)
        self.box(50, 28, 83, 33, 0)
        for x in range(42, 140, 16):
            self.box(x, 28, 3, 33, 4)
        self.box(0, 60, W, 10, 5)
        self.box(0, 63, W, 4, 3)
        self.ground(70, 4)
        for x in range(0, 200, 32):
            self.box(x, 71, 30, 33, 3)
            self.box(x + 4, 77, 17, 3, 5)
        self.box(0, 93, W, 15, 5)
        self.box(0, 92, W, 3, 8)
        # A microscope silhouette, broad base and angled eyepiece.
        self.oval(22, 65, 21, 3, 5)
        self.oval(18, 48, 16, 15, 5)
        self.oval(20, 48, 9, 10, 3)
        self.line(17, 30, 31, 40, 5, 10)
        self.line(16, 34, 26, 40, 8, 3)
        self.box(26, 46, 9, 5, 5)
        self.box(7, 53, 34, 5, 5)
        self.circle(8, 43, 4, 7)
        self.box(137, 32, 53, 5, 5)
        self.box(137, 57, 53, 5, 5)
        for x in range(145, 185, 12):
            self.box(x - 4, 30, 9, 23, 8)
            self.oval(x, 53, 4, 4, 8)
            self.box(x - 6, 28, 13, 4, 5)
            y = self.r(38, 47)
            self.box(x - 2, y, 5, 54 - y, 7)
            self.circle(x, 53, 2, 7)
        self.gleams(0, W, 96, 107, 47, (4, 3), 9, 2)

    def zenpond(self):
        self.ledge(4, [(-5, 39), (22, 25), (45, 40), (76, 27), (123, 37), (164, 20), (197, 42)])
        for x in (20, 46, 114, 160, 185):
            self.pine(x, 53, self.r(24, 35), 5, 3)
        self.ground(55, 4)
        self.gleams(2, 191, 58, 107, 82, (3, 5, 8), 16, 2)
        self.oval(93, 67, 62, 29, 7)
        self.oval(93, 68, 59, 25, 4)
        self.ground(55, 4)
        self.box(0, 55, W, 23, 4)
        self.gleams(0, 191, 57, 78, 38, (3, 5), 10, 2)
        for x, y, n in [
            (0, 54, 59),
            (18, 63, 27),
            (46, 56, 52),
            (53, 67, 25),
            (122, 55, 23),
            (96, 74, 48),
            (140, 82, 35),
            (172, 60, 19),
            (62, 89, 33),
            (0, 98, 23),
            (160, 104, 24),
        ]:
            self.box(x, y, n, 3, 3)
            self.box(x + 5, y + 4, max(4, n // 2), 2, 5)
        for x in range(43, 151, 15):
            y = round(39 + 15 * ((x - 93) / 53) ** 2)
            self.line(x, y - 8, x, y + 2, 7, 3)
            self.circle(x, y - 8, 2, 8)
        self.draw.arc((31, 31, 155, 95), 190, 350, fill=7, width=3)
        # Blossom sprays and a stone lantern occupy opposite edges.
        self.line(0, 48, 20, 15, 5, 10)
        self.line(14, 27, 56, 11, 5, 5)
        for x, y in [(0, 7), (26, 5), (56, 9), (72, 4), (33, 19), (4, 29)]:
            self.leafy(x, y, 16, 9, 7, 8)
        self.box(157, 53, 10, 32, 5)
        self.oval(162, 80, 20, 6, 5)
        self.oval(162, 78, 13, 3, 3)
        self.box(150, 36, 24, 23, 5)
        self.box(154, 39, 16, 13, 8)
        self.box(161, 38, 3, 17, 5)
        self.poly(5, (141, 39), (162, 24), (184, 39))
        self.line(143, 35, 180, 35, 3, 3)
        self.circle(162, 23, 4, 5)
        for x, y, w in [(12, 68, 15), (42, 89, 20), (132, 96, 16), (182, 87, 11), (82, 103, 21)]:
            self.oval(x, y, w, 4, 5)
            self.oval(x, y - 2, w - 2, 3, 3)
            if w >= 15:
                self.oval(x, y - 5, 6, 4, 7)
                self.line(x, y - 4, x - 4, y - 8, 8, 3)
        for x, y in ((19, 46), (55, 30), (23, 87), (124, 65), (31, 101), (182, 94)):
            self.line(x, y, x + 5, y + self.r(1, 3), 7, 2)

    def barninterior(self):
        self.ground(0, 3)
        # High rafters and the open doors behind the stalls.
        for x in range(-2, 198, 13):
            self.box(x, 0, 3, 83, 4)
        self.box(61, 16, 70, 69, 5)
        self.box(66, 20, 60, 58, 0)
        self.poly(7, (66, 65), (89, 53), (110, 58), (126, 46), (126, 80), (66, 80))
        self.box(95, 19, 4, 62, 5)
        self.line(4, 55, 84, -3, 5, 8)
        self.line(188, 55, 108, -3, 5, 8)
        self.box(0, 11, W, 9, 5)
        self.box(0, 17, W, 3, 4)
        for x in (33, 153):
            self.box(x, 0, 8, 88, 5)
            self.box(x, 0, 2, 80, 7)
        self.floorboards(78, 7, 4)
        for x in (0, 140):
            self.box(x, 45, 52, 33, 4)
            self.box(x, 47, 52, 26, 3)
            self.line(x + 2, 48, x + 47, 74, 5, 5)
            self.line(x + 2, 74, x + 47, 48, 5, 5)
            self.box(x, 42, 52, 6, 5)
        for x, y in ((-3, 81), (22, 90), (146, 80), (164, 98)):
            self.box(x, y - 16, 34, 18, 7)
            self.box(x, y - 17, 34, 4, 8)
            for u in (x + 8, x + 25):
                self.box(u, y - 17, 3, 20, 4)
            self.gleams(x, x + 24, y - 12, y - 1, 9, (8, 3), 7)
        # Hay forks, loop of rope, and amber hanging lantern.
        self.line(19, 33, 8, 76, 5, 4)
        for x in (14, 20, 26):
            self.line(x, 35, x + 2, 24, 5, 3)
        self.box(13, 34, 13, 3, 5)
        self.draw.ellipse((163, 21, 186, 44), outline=7, width=4)
        self.line(171, 22, 177, 51, 7, 3)
        self.line(95, 0, 95, 14, 5, 2)
        self.box(85, 7, 23, 5, 5)
        self.box(89, 12, 15, 14, 7)
        self.box(93, 14, 7, 10, 8)
        self.gleams(0, 188, 92, 107, 30, (3, 7), 12, 2)

    def firelightcamp(self):
        self.stars(90, 39, 3301)
        for x, y in ((14, 12), (42, 17), (117, 4), (157, 18)):
            self.spark(x, y, 3)
        self.ledge(3, [(-3, 44), (24, 22), (48, 40), (86, 31), (138, 50), (162, 25), (199, 36)])
        self.ledge(4, [(-3, 37), (23, 41), (56, 51), (126, 49), (175, 39), (201, 32)])
        for x in range(-4, 201, 15):
            self.pine(x, 69, self.r(20, 32), 5)
        self.ground(66, 5)
        self.oval(66, 88, 105, 18, 4)
        self.oval(34, 83, 45, 11, 3)
        # Amber canvas tent with triangular entrance.
        self.poly(3, (102, 79), (137, 44), (168, 44), (196, 79))
        self.poly(7, (115, 78), (145, 40), (169, 78))
        self.poly(5, (131, 78), (145, 52), (155, 78))
        self.line(145, 39, 169, 77, 8, 2)
        self.line(146, 42, 109, 78, 7, 2)
        self.box(171, 65, 11, 6, 8)
        # Coals, crossing logs, gold flame tips and sparks.
        self.oval(29, 83, 22, 6, 5)
        self.line(14, 82, 44, 88, 4, 6)
        self.line(15, 89, 47, 82, 5, 6)
        self.oval(29, 73, 17, 10, 7)
        point = self.r(40, 48)
        self.poly(7, (13, 73), (12, 54), (23, 65), (30, point), (36, 62), (46, 53), (43, 76))
        self.poly(8, (20, 79), (20, 65), (26, 70), (30, 57), (35, 71), (40, 68), (35, 80))
        self.oval(28, 79, 9, 3, 8)
        for x, y in [(21, 39), (42, 42), (16, 46), (44, 28)]:
            self.box(x + self.r(-1, 1), y + self.r(-1, 1), 3, 3, 7)
        for x in (0, 66, 183):
            self.pine(x, 75, 63 if x != 66 else 44, 5, 3)
        self.cable(0, 6, 188, 11, 20)
        for x in range(7, 190, 18):
            t = x / 188
            y = round(6 + 5 * t + 80 * t * (1 - t))
            self.box(x - 1, y, 3, 5, 5)
            self.circle(x, y + 5, 2, 8)
        self.gleams(0, W, 92, 107, 32, (5, 4, 3), 10, 2)

    def runningtrack(self):
        self.stadium()
        self.ground(54, 4)
        # Curved six-lane track. Ellipses outside the image ensure the
        # crossover remains visible even behind a full-width subject.
        self.oval(216, 116, 253, 61, 3)
        for k in range(6):
            rx = 253 - 21 * k
            ry = 61 - 7 * k
            self.draw.ellipse((216 - rx, 116 - ry, 216 + rx, 116 + ry), outline=8, width=2)
        self.oval(216, 116, 126, 19, 4)
        # White finish stripe with a staggered line of starting blocks.
        self.line(84, 65, 139, 108, 8, 4)
        for x, y in ((22, 78), (34, 83), (48, 88), (63, 94), (80, 101)):
            self.line(x, y, x + 9, y + 3, 7, 3)
        # A track hurdle and meet pennants.
        for x in (134, 175):
            self.box(x, 76, 4, 25, 5)
            self.box(x - 8, 98, 13, 3, 5)
        self.box(129, 73, 55, 7, 8)
        for x in (136, 153, 170):
            self.box(x, 73, 8, 7, 7)
        self.gleams(154, 189, 56, 63, 13, (5, 4), 9)

    def backalley(self):
        # A bright opening between converging brick walls.
        self.skyline([21, 19, 32, 18, 16, 22, 12, 25, 17, 30, 26, 13, 24], 76, 4, 7)
        self.ground(72, 5)
        self.poly(4, (73, 69), (116, 69), (193, 108), (-2, 108))
        for x in (0, 118):
            left = x == 0
            s = 1 if left else -1
            edge = 0 if left else W - 1
            self.poly(5, (edge, 0), (edge + s * 45, 0), (edge + s * 71, 27), (edge + s * 71, 69), (edge, 99))
            for k in range(3):
                u = edge + s * (6 + 21 * k)
                dx = s * 13
                y = 8 + 9 * k
                self.poly(4, (u, y), (u + dx, y + 5), (u + dx, 78 - k * 7), (u, 84 - k * 8))
                for j in range(3):
                    v = y + j * (18 - 3 * k)
                    self.line(u, v, u + dx, v + 4, 3 if j % 2 else 7, 5)
                    self.line(u + dx // 2, v - 1, u + dx // 2, v + 6, 5, 2)
        self.cable(0, 6, 192, -4, 24)
        self.cable(0, -7, 180, 6, 20)
        for x, y in [(40, 16), (88, 21), (142, 17)]:
            self.box(x - 1, y, 3, 6, 5)
            self.oval(x, y + 6, 5, 3, 8)
        self.box(18, 19, 22, 42, 7)
        self.box(22, 22, 14, 36, 5)
        for y in (26, 37, 48):
            self.line(25, y, 34, y + 5, 8, 3)
            self.line(24, y + 5, 34, y, 7, 2)
        self.box(134, 34, 39, 17, 3)
        self.box(137, 37, 33, 11, 5)
        self.line(143, 42, 162, 42, 8, 3)
        self.line(157, 38, 163, 42, 8, 3)
        self.line(157, 46, 163, 42, 8, 3)
        for x, v in ((2, 0), (178, 9)):
            self.box(x, 9 + v, 11, 35, 7)
            self.box(x + 3, 12 + v, 5, 28, 8)
            self.box(x, 26 + v, 11, 4, 5)
        self.line(72, 72, 10, 107, 3, 3)
        self.line(119, 72, 187, 107, 3, 3)
        for x, y, w in (
            (39, 93, 19),
            (88, 81, 13),
            (133, 98, 33),
            (26, 101, 17),
            (145, 92, 19),
            (66, 88, 10),
        ):
            self.box(x, y, w, 2, 7)
            self.box(x + 4, y + 4, w // 2, 2, 8)
        for x in (21, 60, 138, 171):
            self.oval(x, 94 + (x % 4) * 3, 19, 3, 3 if x % 2 else 7)
        for x in (19, 152):
            self.box(x, 68, 22, 24, 4)
            self.box(x - 2, 67, 26, 5, 5)
            self.box(x, 68, 22, 2, 3)
            self.box(x + 4, 74, 3, 13, 5)
        self.gleams(0, W, 84, 106, 46, (5, 3, 7), 13, 2)
