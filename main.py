import os
import struct
import zlib


WIDTH = 1024
HEIGHT = 1024


class Canvas:
    def __init__(self, width=WIDTH, height=HEIGHT, color=(255, 255, 255)):
        self.width = width
        self.height = height
        self.pixels = bytearray(color * (width * height))

    def set_pixel(self, x, y, color):
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            self.pixels[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for py in range(max(0, y), min(self.height, y + h)):
            start = (py * self.width + max(0, x)) * 3
            end = (py * self.width + min(self.width, x + w)) * 3
            if end > start:
                self.pixels[start:end] = bytes(color) * ((end - start) // 3)

    def circle(self, cx, cy, radius, color):
        r2 = radius * radius
        for y in range(max(0, cy - radius), min(self.height, cy + radius + 1)):
            for x in range(max(0, cx - radius), min(self.width, cx + radius + 1)):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    self.set_pixel(x, y, color)

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(max(0, cy - ry), min(self.height, cy + ry + 1)):
            for x in range(max(0, cx - rx), min(self.width, cx + rx + 1)):
                if ((x - cx) / max(1, rx)) ** 2 + ((y - cy) / max(1, ry)) ** 2 <= 1:
                    self.set_pixel(x, y, color)

    def line(self, x1, y1, x2, y2, color, width=1):
        dx, dy = abs(x2 - x1), abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx - dy
        while True:
            self.circle(x1, y1, max(0, width // 2), color)
            if x1 == x2 and y1 == y2:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x1 += sx
            if e2 < dx:
                err += dx
                y1 += sy

    def rounded_rect(self, x, y, w, h, radius, color):
        self.rect(x + radius, y, w - 2 * radius, h, color)
        self.rect(x, y + radius, w, h - 2 * radius, color)
        for cx, cy in ((x + radius, y + radius), (x + w - radius - 1, y + radius),
                       (x + radius, y + h - radius - 1), (x + w - radius - 1, y + h - radius - 1)):
            self.circle(cx, cy, radius, color)

    def save_png(self, path):
        raw = bytearray()
        for y in range(self.height):
            raw.append(0)
            start = y * self.width * 3
            raw.extend(self.pixels[start:start + self.width * 3])

        def chunk(kind, data):
            payload = kind + data
            return struct.pack(">I", len(data)) + payload + struct.pack(">I", zlib.crc32(payload) & 0xffffffff)

        png = b"\x89PNG\r\n\x1a\n"
        png += chunk(b"IHDR", struct.pack(">IIBBBBB", self.width, self.height, 8, 2, 0, 0, 0))
        png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        png += chunk(b"IEND", b"")
        with open(path, "wb") as output:
            output.write(png)


FONT_5X7 = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01111", "10000", "10000", "10000", "10000", "10000", "01111"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01111", "10000", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    "J": ("00111", "00010", "00010", "00010", "10010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "10000", "11110", "00001", "00001", "11110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    ".": ("00000", "00000", "00000", "00000", "00000", "00110", "00110"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
}


def draw_text(canvas, x, y, text, scale, color):
    cursor = x
    for char in text.upper():
        glyph = FONT_5X7.get(char, FONT_5X7["?"])
        for row, bits in enumerate(glyph):
            for col, bit in enumerate(bits):
                if bit == "1":
                    canvas.rect(cursor + col * scale, y + row * scale, scale, scale, color)
        cursor += 6 * scale


def draw_scene(c):
    # Warm wall and floor
    c.rect(0, 0, 1024, 700, (247, 218, 178))
    c.rect(0, 700, 1024, 324, (183, 124, 78))
    c.rect(0, 690, 1024, 16, (222, 168, 111))
    # Soft sunlight and framed wall art kept purely abstract
    c.ellipse(820, 130, 190, 125, (250, 229, 194))
    c.rounded_rect(70, 95, 145, 185, 12, (128, 83, 55))
    c.rounded_rect(80, 105, 125, 165, 8, (251, 237, 207))
    c.ellipse(143, 186, 40, 40, (223, 157, 82))
    c.ellipse(153, 177, 28, 28, (251, 212, 132))
    # Lamp on the right
    c.rounded_rect(905, 245, 85, 22, 8, (113, 72, 49))
    c.line(947, 264, 947, 555, (107, 68, 47), 12)
    c.ellipse(947, 558, 64, 14, (107, 68, 47))
    c.line(947, 266, 885, 405, (255, 231, 184), 2)
    c.line(947, 266, 1007, 405, (255, 231, 184), 2)
    c.ellipse(947, 339, 85, 78, (246, 194, 111))
    c.rounded_rect(871, 398, 152, 20, 9, (161, 102, 59))
    # Rug anchors the composition
    c.ellipse(515, 839, 455, 113, (133, 74, 54))
    c.ellipse(515, 831, 435, 98, (224, 166, 112))
    c.ellipse(515, 831, 402, 77, (236, 190, 139))
    for x in range(180, 860, 56):
        c.line(x, 796, x + 28, 866, (198, 135, 91), 3)

    # Sofa silhouette, oversized for thumbnail readability
    sofa = (390, 355, 565, 415)
    c.rounded_rect(sofa[0], sofa[1], sofa[2], sofa[3], 48, (102, 61, 53))
    c.rounded_rect(410, 365, 525, 305, 36, (167, 91, 68))
    c.rounded_rect(430, 400, 485, 235, 32, (208, 131, 95))
    # Left cushion relatively tidy, right cushion visibly wrecked
    c.rounded_rect(451, 420, 206, 192, 28, (226, 161, 118))
    c.rounded_rect(670, 420, 222, 192, 28, (226, 161, 118))
    c.line(659, 431, 659, 602, (172, 96, 73), 7)
    c.rounded_rect(396, 380, 48, 250, 20, (185, 105, 79))
    c.rounded_rect(901, 380, 48, 250, 20, (185, 105, 79))
    # Legs and lower front rail
    c.rounded_rect(425, 718, 32, 72, 8, (91, 54, 43))
    c.rounded_rect(878, 718, 32, 72, 8, (91, 54, 43))
    c.rounded_rect(438, 660, 472, 70, 18, (151, 79, 61))
    c.line(465, 682, 880, 682, (188, 111, 79), 4)
    # Deep cat-shaped cushion dent on the damaged side
    c.ellipse(777, 525, 93, 54, (170, 103, 81))
    c.ellipse(777, 522, 77, 39, (184, 112, 87))
    c.ellipse(739, 482, 27, 26, (184, 112, 87))
    c.ellipse(813, 480, 26, 26, (184, 112, 87))
    for x, y in ((714, 466), (755, 455), (800, 456), (841, 466)):
        c.ellipse(x, y, 13, 12, (184, 112, 87))
    # Four unmistakable claw gouges
    for start_x, start_y, end_x, end_y in ((690, 447, 748, 493), (724, 436, 778, 486),
                                           (763, 434, 810, 482), (802, 441, 842, 484)):
        c.line(start_x, start_y, end_x, end_y, (112, 55, 48), 9)
        c.line(start_x + 4, start_y - 4, end_x + 4, end_y - 4, (247, 195, 144), 3)
    # Tufts of fur scattered over the seat, back and floor
    fur_colors = ((245, 218, 182), (252, 235, 204), (190, 132, 92))
    tufts = ((684, 551), (705, 574), (742, 555), (807, 558), (850, 534), (866, 583),
             (699, 615), (767, 603), (832, 615), (718, 395), (852, 392), (620, 642),
             (758, 690), (806, 705), (688, 737), (838, 748), (920, 660), (365, 749))
    for i, (x, y) in enumerate(tufts):
        col = fur_colors[i % len(fur_colors)]
        c.line(x - 10, y + 4, x, y - 8, col, 5)
        c.line(x, y - 8, x + 9, y + 3, col, 5)
        c.line(x - 5, y + 7, x + 7, y + 8, col, 4)
    # One cushion knocked askew on the right floor
    c.line(784, 762, 938, 806, (88, 50, 42), 10)
    c.ellipse(851, 785, 97, 38, (166, 91, 68))
    c.ellipse(850, 778, 83, 28, (226, 161, 118))
    c.line(788, 756, 918, 799, (242, 186, 139), 4)

    # Innocent cat sits clearly to the left of the damage
    # Tail curls behind the body
    c.line(272, 650, 237, 622, (185, 119, 72), 27)
    c.line(237, 622, 228, 573, (185, 119, 72), 27)
    c.line(228, 573, 249, 546, (185, 119, 72), 27)
    c.line(272, 650, 237, 622, (239, 184, 115), 13)
    c.line(237, 622, 228, 573, (239, 184, 115), 13)
    c.line(228, 573, 249, 546, (239, 184, 115), 13)
    # Sitting body and chest
    c.ellipse(286, 633, 93, 126, (219, 157, 94))
    c.ellipse(292, 678, 51, 75, (250, 224, 185))
    c.ellipse(247, 750, 48, 24, (219, 157, 94))
    c.ellipse(326, 750, 48, 24, (219, 157, 94))
    # Stripes on body
    for x in (226, 245, 264):
        c.line(x, 593, x + 27, 618, (157, 96, 61), 8)
    c.line(335, 566, 356, 590, (157, 96, 61), 8)
    c.line(344, 608, 366, 628, (157, 96, 61), 8)
    # Head and pointed ears
    c.ellipse(288, 475, 92, 83, (225, 164, 101))
    c.line(221, 432, 223, 360, (174, 108, 67), 24)
    c.line(223, 360, 272, 408, (174, 108, 67), 24)
    c.line(315, 408, 362, 360, (174, 108, 67), 24)
    c.line(362, 360, 355, 437, (174, 108, 67), 24)
    c.line(232, 418, 232, 380, (245, 190, 135), 9)
    c.line(350, 419, 353, 382, (245, 190, 135), 9)
    # Cream muzzle and neat paws
    c.ellipse(289, 512, 56, 33, (250, 229, 194))
    c.ellipse(274, 516, 22, 16, (255, 241, 215))
    c.ellipse(305, 516, 22, 16, (255, 241, 215))
    c.ellipse(291, 502, 10, 7, (141, 78, 70))
    c.line(292, 510, 292, 518, (141, 78, 70), 3)
    c.line(292, 518, 282, 523, (141, 78, 70), 3)
    c.line(292, 518, 302, 523, (141, 78, 70), 3)
    # Eyes: wide, glossy, and glancing away from the wreck
    c.ellipse(256, 474, 27, 33, (255, 250, 231))
    c.ellipse(320, 474, 27, 33, (255, 250, 231))
    c.ellipse(247, 477, 11, 17, (69, 53, 42))
    c.ellipse(311, 477, 11, 17, (69, 53, 42))
    c.circle(244, 470, 4, (255, 255, 255))
    c.circle(308, 470, 4, (255, 255, 255))
    c.line(234, 447, 269, 443, (146, 89, 57), 6)
    c.line(309, 443, 344, 447, (146, 89, 57), 6)
    # Head stripes
    c.line(278, 407, 283, 429, (157, 96, 61), 8)
    c.line(300, 398, 301, 423, (157, 96, 61), 8)
    c.line(322, 407, 317, 429, (157, 96, 61), 8)
    # Paws held together in a composed, innocent pose
    c.ellipse(267, 686, 34, 25, (247, 215, 174))
    c.ellipse(311, 686, 34, 25, (247, 215, 174))
    c.line(287, 676, 287, 697, (194, 133, 84), 3)
    c.line(297, 676, 297, 697, (194, 133, 84), 3)
    # A single loose thread caught on one paw, trailing toward the sofa
    c.line(328, 690, 352, 699, (244, 226, 195), 3)
    c.line(352, 699, 370, 686, (244, 226, 195), 3)
    c.line(370, 686, 385, 698, (244, 226, 195), 3)
    # Subtle floor shadows tie the subjects to the room
    c.ellipse(283, 785, 104, 21, (119, 77, 54))
    c.ellipse(661, 782, 310, 28, (127, 80, 57))


def main():
    canvas = Canvas(1024, 1024, (247, 218, 178))
    draw_scene(canvas)
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", ".")
    os.makedirs(output_dir, exist_ok=True)
    canvas.save_png(os.path.join(output_dir, "entry.png"))


if __name__ == "__main__":
    main()
