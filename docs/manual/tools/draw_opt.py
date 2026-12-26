"""Flat drawings for the optional wiring: the ESP32's pins, the buzzer's transistor stage, the battery divider. Parts look
like the real ones (colour bands, stripes), so that somebody can build from them without reading a circuit symbol.
Alone: python3 draw_opt.py <folder> (needs Pillow)."""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SS = 3
INK, GREY, RED, BLACK = "#1e2830", "#6b747c", "#d7263d", "#26292d"
BATTERY, EYE, MOTION, BUZZER = "#c01f2e", "#1f5fbf", "#24703f", "#c2410c"
BANDS = {"100k": "brown black yellow gold", "22k": "red red orange gold", "33": "orange orange black gold",
         "1k": "brown black red gold", "10k": "brown black orange gold"}
COLOUR = {"brown": "#7b4a2b", "black": "#1a1a1a", "yellow": "#e6c229", "gold": "#c99d3a", "red": "#c9302c", "orange": "#e8862e"}
PINS = {"top": "EN VP VN D34 D35 D32 D33 D25 D26 D27 D14 D12 D13 GND VIN".split(),            # antenna end first, pins up
        "bottom": "D23 D22 TX0 RX0 D21 D19 D18 D5 TX2 RX2 D4 D2 D15 GND 3V3".split()}
USE = {"D34": ("battery", BATTERY), "D32": ("eye SDA", EYE), "D33": ("eye SCL", EYE), "D26": ("motion SCL", MOTION),
       "D21": ("motion SDA", MOTION), "D4": ("buzzer", BUZZER), "3V3": ("eye, motion", INK)}
NORMAL = {"GND": "all GND", "D22": "ENA", "D23": "ENB", "RX2": "IN1", "TX2": "IN2", "D18": "IN3", "D19": "IN4", "VIN": "5 V"}


class Page:
    def __init__(self, w, h):
        self.im = Image.new("RGB", (w * SS, h * SS), "white")
        self.d = ImageDraw.Draw(self.im)

    def save(self, path):
        self.im.resize((self.im.width // SS, self.im.height // SS), Image.LANCZOS).save(path, optimize=True)

    def line(self, pts, col=INK, w=5):
        p = [(x * SS, y * SS) for x, y in pts]
        self.d.line(p, fill=col, width=w * SS, joint="curve")
        for x, y in p:
            r = w * SS / 2
            self.d.ellipse((x - r, y - r, x + r, y + r), fill=col)

    def dot(self, x, y, r=9, col=INK):
        self.d.ellipse([v * SS for v in (x - r, y - r, x + r, y + r)], fill=col)

    def rect(self, x0, y0, x1, y1, fill, line=INK, w=3, r=8):
        self.d.rounded_rectangle([v * SS for v in (x0, y0, x1, y1)], radius=r * SS, fill=fill, outline=line, width=w * SS)

    def oval(self, x0, y0, x1, y1, fill, line=INK, w=3):
        self.d.ellipse([v * SS for v in (x0, y0, x1, y1)], fill=fill, outline=line, width=w * SS)

    def text(self, x, y, s, size=26, col=INK, at="lm", font="Bold"):
        f = ImageFont.truetype(os.path.join(HERE, "..", "latex", "fonts", "SourceSansPro-%s.otf" % font), size * SS)
        for i, row in enumerate(s.split("\n")):
            self.d.text((x * SS, (y + i * size * 1.15) * SS), row, font=f, fill=col, anchor=at)

    def up(self, x, y, s, size=24, col=INK, above=True):
        """Text that runs upwards from (x, y), or ends there when it hangs below."""
        f = ImageFont.truetype(os.path.join(HERE, "..", "latex", "fonts", "SourceSansPro-Bold.otf"), size * SS)
        w, h = int(f.getlength(s)) + 4, int(size * SS * 1.3)
        t = Image.new("RGBA", (w, h), (255, 255, 255, 0))
        ImageDraw.Draw(t).text((0, h / 2), s, font=f, fill=col, anchor="lm")
        t = t.rotate(90, expand=True)
        self.im.paste(t, (int(x * SS - t.width / 2), int(y * SS - (t.height if above else 0))), t)

    def resistor(self, x, y, value, flat=True, name=None, at=None):
        """A resistor centred on (x, y) with its colour bands, 110 long, leads not drawn."""
        a, b = 55, 19
        box = (x - a, y - b, x + a, y + b) if flat else (x - b, y - a, x + b, y + a)
        self.rect(*box, fill="#e2cfa0", r=14)
        for i, c in enumerate(BANDS[value].split()):
            o = -34 + 18 * i + (10 if i == 3 else 0)
            q = (x + o, y - b + 3, x + o + 10, y + b - 3) if flat else (x - b + 3, y + o, x + b - 3, y + o + 10)
            self.d.rectangle([v * SS for v in q], fill=COLOUR[c])
        if name:
            self.text(*at, name, 25)


def pins(path):
    p = Page(1500, 720)
    x0, step, y0, y1 = 190, 78, 205, 435
    p.rect(x0 - 80, y0 - 22, x0 + 14 * step + 90, y1 + 22, "#2b2f34", r=16)
    p.rect(x0 + 14 * step + 62, 275, x0 + 14 * step + 112, 365, "#c3c9cf", r=6)
    p.text(x0 + 7 * step, 300, "ESP32 DevKit V1 as it lies on the deck: pins up,", 27, "white", "mm")
    p.text(x0 + 7 * step, 336, "its printed side down, so its names cannot be read any more", 27, "white", "mm")
    p.text(x0 - 60, 320, "antenna\nend", 22, "white", "lm")
    p.text(x0 + 14 * step + 52, 305, "USB\nend", 22, "white", "rm")
    for row, y in (("top", y0), ("bottom", y1)):
        for i, n in enumerate(PINS[row]):
            x = x0 + i * step
            what, col = USE.get(n, (NORMAL.get(n, ""), GREY))
            opt = n in USE
            p.rect(x - 11, y - 11, x + 11, y + 11, "#d9b445" if not opt else "#fdc507", INK if not opt else "white", 2 if not opt else 4, 3)
            top = row == "top"
            p.text(x, y + (34 if top else -34), n, 21, "white", "mm")
            if what:
                p.up(x, y + (-32 if top else 32), what, 30 if opt else 24, col, above=top)
    p.text(750, 690, "Large letters: the options. Small grey letters: the normal wiring. GPIO 16 is marked RX2, GPIO 17 is marked TX2.", 25, INK, "mm")
    p.save(path)


def npn(p, x, y):
    """A TO-92 transistor drawn as a block with its three legs where the circuit needs them."""
    p.rect(x - 52, y - 45, x + 52, y + 45, "#2e3237", r=12)
    p.text(x + 8, y, "NPN", 26, "white", "mm")
    p.text(x - 44, y, "B", 24, "#fdc507", "lm")
    p.text(x - 24, y - 28, "C", 24, "#fdc507", "mm")
    p.text(x - 24, y + 28, "E", 24, "#fdc507", "mm")


def stage(path):
    p = Page(1560, 1010)
    top, low = 80, 900
    p.line([(560, top), (1165, top)], RED, 8)
    p.text(545, top, "5 V: OUT+ of the buck", 28, RED, "rm")
    p.line([(230, low), (1165, low)], BLACK, 8)
    # ESP32
    p.rect(40, 470, 230, 940, "#2b2f34", r=14)
    p.text(135, 700, "ESP32", 32, "white", "mm")
    for y, n in ((560, "D4"), (low, "GND")):
        p.rect(214, y - 13, 240, y + 13, "#d9b445", r=3)
        p.text(200, y, n, 27, "white", "rm")
    # base side
    p.line([(240, 560), (708, 560)])
    p.resistor(370, 560, "1k", name="1 kOhm", at=(326, 515))
    p.line([(520, 560), (520, low)])
    p.dot(520, 560); p.dot(520, low)
    p.resistor(520, 735, "10k", flat=False, name="10 kOhm", at=(552, 735))
    # the column: 33 Ohm, buzzer, transistor
    x = 760
    p.line([(x, top), (x, 516)]); p.line([(x, 600), (x, low)])
    p.dot(x, top); p.dot(x, low)
    p.resistor(x, 160, "33", flat=False, name="33 Ohm", at=(640, 160))
    p.oval(x - 68, 285, x + 68, 421, "#2b2f34"); p.oval(x - 13, 340, x + 13, 366, "#8d959c")
    p.text(x, 312, "+", 34, "white", "mm"); p.text(x, 392, "-", 40, "white", "mm")
    p.text(x - 84, 335, "buzzer", 28, INK, "rm")
    p.text(x - 84, 368, "KY-006: S is +", 23, GREY, "rm")
    npn(p, x, 560)
    # diode across the buzzer
    dx = 920
    p.line([(x, 250), (dx, 250), (dx, 462), (x, 462)])
    p.dot(x, 250); p.dot(x, 462)
    p.rect(dx - 17, 306, dx + 17, 406, "#d8854f", r=10)
    p.d.rectangle([v * SS for v in (dx - 16, 320, dx + 16, 336)], fill=COLOUR["black"])
    p.text(dx + 34, 330, "1N4148, stripe\nup, to the 5 V", 25)
    # capacitor across the supply
    cx = 1165
    p.line([(cx, top), (cx, low)])
    p.rect(cx - 36, 560, cx + 36, 680, "#2c5d9e", r=8)
    p.d.rectangle([v * SS for v in (cx - 34, 648, cx + 34, 672)], fill="#e9e9e4")
    p.text(cx, 660, "-", 30, INK, "mm")
    p.text(cx - 52, 620, "10 uF, minus\nstripe to GND", 25, INK, "rm")
    # how the legs lie
    p.rect(1215, 330, 1530, 800, "#fff6da", r=12)
    p.text(1372, 362, "Its legs, flat side", 26, INK, "mm"); p.text(1372, 392, "towards you", 26, INK, "mm")
    p.rect(1312, 420, 1432, 510, "#2e3237", r=16)
    for i, lx in enumerate((1337, 1372, 1407)):
        p.line([(lx, 510), (lx, 580)], "#9ea7b0", 7)
        p.text(lx, 603, str(i + 1), 24, INK, "mm")
    p.text(1235, 640, "PN2222, S8050:", 23, INK); p.text(1512, 640, "E B C", 26, INK, "rm")
    p.text(1235, 676, "BC337, P2N2222A:", 22, INK); p.text(1512, 676, "C B E", 26, INK, "rm")
    p.text(1235, 722, "Makers differ: find B\nwith the meter first", 23, RED)
    p.text(700, 965, "A dot is a solder joint. Lines that cross without a dot do not touch.", 25, GREY, "mm")
    p.save(path)


def divider(path):
    p = Page(1400, 520)
    y, low = 120, 420
    p.rect(40, 70, 260, 170, "#2f6fb5", r=8); p.text(150, 104, "L298N", 27, "white", "mm"); p.text(150, 138, "12V", 27, "white", "mm")
    p.line([(260, y), (620, y)], RED); p.line([(620, y), (1110, y)])
    p.resistor(450, y, "100k", name="100 kOhm", at=(392, 72))
    p.dot(620, y); p.text(620, 78, "the middle", 26, INK, "mm")
    p.line([(620, y), (620, low)]); p.resistor(620, 270, "22k", flat=False, name="22 kOhm", at=(486, 270))
    p.line([(820, y), (820, low)]); p.dot(820, y)
    p.oval(786, 238, 854, 302, "#e0a13c"); p.text(820, 270, "104", 24, INK, "mm"); p.text(870, 270, "100 nF, either\nway round", 25)
    p.line([(260, low), (1110, low)], BLACK, 8); p.dot(620, low); p.dot(820, low)
    p.rect(40, 370, 260, 470, "#2f6fb5", r=8); p.text(150, 404, "L298N", 27, "white", "mm"); p.text(150, 438, "GND", 27, "white", "mm")
    p.rect(1110, 70, 1350, 470, "#2b2f34", r=14); p.text(1245, 270, "ESP32", 32, "white", "mm")
    for yy, n in ((y, "D34"), (low, "GND")):
        p.rect(1098, yy - 13, 1124, yy + 13, "#d9b445", r=3); p.text(1140, yy, n, 27, "white", "lm")
    p.save(path)


def display(path):
    """The display's four wires. Seen from behind, as it goes into the head."""
    p = Page(1400, 560)
    p.rect(60, 60, 480, 500, "#1f5aa6", r=8)
    p.text(180, 280, "display,\nseen from\nbehind", 28, "white", "mm")
    p.rect(1080, 60, 1340, 500, "#2b2f34", r=14); p.text(1235, 280, "ESP32", 32, "white", "mm")
    for i, (a, b, col) in enumerate((("GND", "GND", BLACK), ("VCC", "3V3", RED), ("SCL", "D33", "#e8862e"), ("SDA", "D32", "#d9b000"))):
        y = 120 + 100 * i
        p.line([(400, y), (1075, y)], col, 8)
        p.oval(382, y - 16, 414, y + 16, "#d9b445"); p.text(368, y, a, 27, "white", "rm")
        p.rect(1067, y - 13, 1093, y + 13, "#d9b445", r=3); p.text(1108, y, b, 27, "white", "lm")
    p.text(740, 88, "20 cm at most", 25, GREY, "mm")
    p.text(740, 530, "Go by the names printed on your display: some have GND and VCC the other way round.", 25, INK, "mm")
    p.save(path)


def icons(out):
    """Thumbnails of the small parts, for the parts page and the 'you need' boxes."""
    for v in BANDS:
        p = Page(200, 120); p.line([(10, 60), (190, 60)], "#9ea7b0", 5); p.resistor(100, 60, v); p.save(os.path.join(out, "part-opt-r%s.png" % v))
    p = Page(200, 120); p.line([(10, 60), (190, 60)], "#9ea7b0", 5); p.rect(50, 43, 150, 77, "#d8854f", r=10)
    p.d.rectangle([v * SS for v in (120, 44, 136, 76)], fill=COLOUR["black"]); p.save(os.path.join(out, "part-opt-diode.png"))
    p = Page(200, 160); p.rect(50, 12, 150, 88, "#2e3237", r=14)
    for x in (75, 100, 125):
        p.line([(x, 88), (x, 150)], "#9ea7b0", 6)
    p.text(100, 50, "NPN", 24, "white", "mm"); p.save(os.path.join(out, "part-opt-npn.png"))
    p = Page(200, 160); p.line([(82, 80), (82, 150)], "#9ea7b0", 5); p.line([(118, 80), (118, 150)], "#9ea7b0", 5)
    p.oval(60, 10, 140, 92, "#e0a13c"); p.text(100, 51, "104", 26, INK, "mm"); p.save(os.path.join(out, "part-opt-100nF.png"))
    p = Page(200, 160); p.line([(82, 90), (82, 152)], "#9ea7b0", 5); p.line([(118, 90), (118, 140)], "#9ea7b0", 5)
    p.rect(62, 10, 138, 104, "#2c5d9e", r=8); p.d.rectangle([v * SS for v in (112, 13, 130, 101)], fill="#e9e9e4"); p.text(121, 57, "-", 30, INK, "mm")
    p.save(os.path.join(out, "part-opt-10uF.png"))


def render(out):
    display(os.path.join(out, "opt-eye-wires.png"))
    icons(out)
    pins(os.path.join(out, "opt-pins.png"))
    stage(os.path.join(out, "opt-stage.png"))
    divider(os.path.join(out, "opt-divider.png"))


if __name__ == "__main__":
    render(sys.argv[1])
