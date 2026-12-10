"""IoT hardware wiring figures of the SDD (section 1.2), drawn in the style of docs/03-hardware/tu01-so-do-tong-quan
(docs/scripts/ve-so-do-tu01.py) with English labels and without the in-figure titles (the report has captions).

    py gen_iot_svg.py            -> sdd-assets/svg/iot_*.svg and sdd-assets/png/iot_*.png (Chrome headless, 2x)

Pin data: the wiring in force since 2026-11-03 (tu01-so-do-tong-quan.md, tu01-cau-hinh-o-va-nap-truot.md);
drone: iot/drone-iot/README.md and servo.py. The cabinet controller is a Raspberry Pi 4, the drone computer a Pi 5."""
import os
import subprocess
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
SVG_DIR = os.path.join(HERE, "..", "svg")
PNG_DIR = os.path.join(HERE, "..", "png")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

LOCKS = [  # lock N: relay IN pin, GPIO, feedback pin, GPIO
    (1, 29, 5, 7, 4), (2, 31, 6, 12, 18), (3, 33, 13, 18, 24), (4, 35, 19, 22, 25),
    (5, 37, 26, 32, 12), (6, 36, 16, 40, 21), (7, 38, 20, 24, 8),
]
TRANSISTORS = [  # name, signal, Pi pin, GPIO, driver, emitter GND pin
    ("T1", "PUL−", 11, 17, 1, 9), ("T2", "DIR−", 13, 27, 1, 9),
    ("T3", "PUL−", 15, 22, 2, 14), ("T4", "DIR−", 16, 23, 2, 14),
]
MOTOR_WIRES = {
    1: [("A+", "red", "#d32f2f"), ("A−", "black", "#212121"), ("B+", "blue", "#1565c0"), ("B−", "yellow", "#f9a825")],
    2: [("A+", "green", "#2e7d32"), ("A−", "black", "#212121"), ("B+", "blue", "#1565c0"), ("B−", "red", "#d32f2f")],
}
DIP = [("S1", True), ("S2", True), ("S3", False), ("S4", True), ("S5", False), ("S6", True)]

PIN_NAME = {
    1: "3V3", 2: "5V", 3: "GPIO2", 4: "5V", 5: "GPIO3", 6: "GND", 7: "GPIO4", 8: "GPIO14", 9: "GND", 10: "GPIO15",
    11: "GPIO17", 12: "GPIO18", 13: "GPIO27", 14: "GND", 15: "GPIO22", 16: "GPIO23", 17: "3V3", 18: "GPIO24",
    19: "GPIO10", 20: "GND", 21: "GPIO9", 22: "GPIO25", 23: "GPIO11", 24: "GPIO8", 25: "GND", 26: "GPIO7",
    27: "ID_SD", 28: "ID_SC", 29: "GPIO5", 30: "GND", 31: "GPIO6", 32: "GPIO12", 33: "GPIO13", 34: "GND",
    35: "GPIO19", 36: "GPIO16", 37: "GPIO26", 38: "GPIO20", 39: "GND", 40: "GPIO21",
}
PIN_USE = {
    2: ("PUL+ and DIR+ of both drivers", "v5"), 4: ("DC+ of the relay module", "v5"), 6: ("5 V distribution ground", "gnd"),
    9: ("Emitters of T1, T2", "gnd"), 14: ("Emitters of T3, T4", "gnd"),
    30: ("Common return of the door feedback", "gnd"), 39: ("DC− of the relay module", "gnd"),
    3: ("Reserved · home switch, axis 1", "spare"), 5: ("Reserved · end switch, axis 1", "spare"),
    21: ("Reserved · home switch, axis 2", "spare"), 23: ("Reserved · end switch, axis 2", "spare"),
}
for _n, _sig, _pin, _g, _drv, _ in TRANSISTORS:
    PIN_USE[_pin] = (f"{_sig[:3]} axis {_drv} ({_n})", "motor")
for _n, _rp, _rg, _fp, _fg in LOCKS:
    PIN_USE[_rp] = (f"Relay IN{_n} · lock {_n}", "relay")
    PIN_USE[_fp] = (f"Door feedback · lock {_n}", "feedback")

C = {
    "v12": "#d32f2f", "gnd": "#212121", "v5": "#ef6c00", "v33": "#c62828", "motor": "#1565c0", "relay": "#6a1b9a",
    "feedback": "#2e7d32", "spare": "#9e9e9e", "none": "#bdbdbd", "text": "#1f2937", "muted": "#6b7280",
    "panel": "#f8fafc", "border": "#cbd5e1", "brown": "#6d4c41", "usb": "#546e7a", "coll": "#00838f",
}
FONT = "Segoe UI, Roboto, Helvetica, Arial, sans-serif"


class Svg:
    """Same drawing primitives as ve-so-do-tu01.py; `top` crops the space that held the title there."""

    def __init__(self, w, h, top=0):
        self.w, self.h, self.top = w, h, top
        self.p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h - top}" '
                  f'viewBox="0 {top} {w} {h - top}" font-family="{FONT}">',
                  '<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
                  'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="context-stroke"/></marker></defs>',
                  f'<rect x="0" y="{top}" width="{w}" height="{h - top}" fill="#ffffff"/>']

    def add(self, s):
        self.p.append(s)

    def rect(self, x, y, w, h, fill="#fff", stroke=C["border"], rx=8, sw=1.5, dash=None, opacity=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        o = f' fill-opacity="{opacity}"' if opacity is not None else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"{o} stroke="{stroke}" '
                 f'stroke-width="{sw}"{d}/>')

    def text(self, x, y, s, size=13, anchor="start", weight="400", fill=None, italic=False):
        st = ' font-style="italic"' if italic else ""
        self.add(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" '
                 f'fill="{fill or C["text"]}"{st}>{escape(str(s))}</text>')

    def lines(self, x, y, rows, size=13, gap=None, **kw):
        gap = gap or size + 5
        for i, r in enumerate(rows):
            self.text(x, y + i * gap, r, size, **kw)

    def line(self, x1, y1, x2, y2, color, width=2, dash=None, arrow=False):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        a = ' marker-end="url(#arr)"' if arrow else ""
        self.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}" '
                 f'stroke-linecap="round"{d}{a}/>')

    def wire(self, pts, color, width=2.5, dash=None, arrow=False, outline=False):
        d = " ".join(f"{x},{y}" for x, y in pts)
        if outline:
            self.add(f'<polyline points="{d}" fill="none" stroke="#555" stroke-width="{width + 2}" '
                     f'stroke-linejoin="round" stroke-linecap="round"/>')
        da = f' stroke-dasharray="{dash}"' if dash else ""
        a = ' marker-end="url(#arr)"' if arrow else ""
        self.add(f'<polyline points="{d}" fill="none" stroke="{color}" stroke-width="{width}" '
                 f'stroke-linejoin="round" stroke-linecap="round"{da}{a}/>')

    def dot(self, x, y, color, r=4):
        self.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>')

    def circle(self, x, y, r, fill="#fff", stroke=C["text"], sw=1.5):
        self.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def path(self, d, stroke=C["text"], width=1.8, fill="none"):
        self.add(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round" '
                 f'stroke-linecap="round"/>')

    def label(self, x, y, s, color, size=12, anchor="middle", pad=5):
        w = len(s) * size * 0.58 + pad * 2
        x0 = x - w / 2 if anchor == "middle" else (x if anchor == "start" else x - w)
        self.rect(x0, y - size, w, size + 8, fill=color, stroke=color, rx=4, sw=1)
        self.text(x0 + w / 2, y + 1, s, size, anchor="middle", weight="600", fill="#fff")

    def legend(self, x, y, items, title="Legend", w=260):
        self.rect(x, y, w, 30 + 24 * len(items), fill=C["panel"])
        if title:
            self.text(x + 14, y + 22, title, 13, weight="700")
        for i, (color, name, width) in enumerate(items):
            yy = y + 44 + 24 * i
            self.line(x + 14, yy - 4, x + 58, yy - 4, color, width)
            self.text(x + 68, yy, name, 12)

    def save(self, name):
        self.p.append("</svg>")
        os.makedirs(SVG_DIR, exist_ok=True)
        path = os.path.join(SVG_DIR, name + ".svg")
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(self.p) + "\n")
        png = os.path.abspath(os.path.join(PNG_DIR, name + ".png"))
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                        f"--window-size={self.w},{self.h - self.top}", f"--screenshot={png}",
                        "file:///" + os.path.abspath(path).replace("\\", "/")],
                       check=True, capture_output=True)
        print("wrote", name)


def kiosk_screen(s, x, y, w, h, caption=True):
    """7-inch HDMI touch screen: dark bezel, light display."""
    s.rect(x, y, w, h, fill="#263238", stroke="#000", rx=8, sw=2)
    s.rect(x + 10, y + 10, w - 20, h - 20 - (18 if caption else 0), fill="#bbdefb", stroke="#90caf9", rx=3)
    cy = y + 10 + (h - 20 - (18 if caption else 0)) / 2
    s.text(x + w / 2, cy - 2, "Kiosk UI", 15, "middle", "700", fill="#0d47a1")
    s.text(x + w / 2, cy + 16, "1024 × 600 · touch", 11, "middle", fill="#1565c0")
    if caption:
        s.text(x + w / 2, y + h - 9, "7-inch HDMI touch screen", 11, "middle", "600", fill="#eceff1")


def pi_board(s, x, y, w, h, title, sub):
    s.rect(x, y, w, h, fill="#2e7d32", stroke="#1b5e20", rx=14, sw=3)
    s.text(x + w / 2, y + 35, title, 18, "middle", "700", fill="#fff")
    s.text(x + w / 2, y + 58, sub, 12, "middle", fill="#c8e6c9")


# ───────────────────────── 1. block diagram ─────────────────────────
def block_diagram():
    s = Svg(1680, 980, top=66)
    s.rect(20, 76, 900, 884, fill="#fff5f5", stroke="#ef9a9a", rx=14, dash="8 6")
    s.text(40, 945, "12 V POWER SIDE", 15, weight="700", fill=C["v12"])
    s.rect(950, 76, 710, 884, fill="#f3f8ff", stroke="#90caf9", rx=14, dash="8 6")
    s.text(970, 945, "SIGNAL SIDE (Raspberry Pi 4)", 15, weight="700", fill=C["motor"])
    s.rect(50, 380, 220, 200, fill="#eceff1", stroke="#546e7a", rx=10, sw=2)
    s.text(160, 412, "Switching PSU", 16, "middle", "700")
    s.text(160, 434, "12 V 10 A", 16, "middle", "700")
    s.text(160, 458, "L · N · ⏚ ← 220 V AC", 12, "middle", fill=C["muted"])
    for i, (lab, col) in enumerate((("+V", C["v12"]), ("+V", C["v12"]), ("+V", C["v12"]),
                                    ("−V", C["gnd"]), ("−V", C["gnd"]), ("−V", C["gnd"]))):
        yy = 480 + i * 16
        s.text(250, yy + 4, lab, 11, "end", "700", fill=col)
        s.dot(262, yy, col, 4)
    for k, (axis, yy) in enumerate(((1, 150), (2, 330))):
        s.rect(430, yy, 220, 130, fill="#263238", stroke="#000", rx=8, sw=2)
        s.text(540, yy + 32, f"TB6600 driver #{axis}", 15, "middle", "700", fill="#fff")
        s.text(540, yy + 54, "200 steps/rev · 1.0 A", 12, "middle", fill="#cfd8dc")
        s.text(540, yy + 80, "VCC/GND ← 12 V", 12, "middle", fill="#ffcdd2")
        s.text(540, yy + 100, "PUL+/DIR+ ← 5 V", 12, "middle", fill="#ffcc80")
        s.text(540, yy + 118, "PUL−/DIR− ← C1815", 12, "middle", fill="#bbdefb")
        s.rect(720, yy + 15, 150, 100, fill="#90a4ae", stroke="#37474f", rx=6, sw=2)
        s.circle(795, yy + 65, 26, fill="#cfd8dc", stroke="#37474f", sw=2)
        s.text(795, yy + 132, f"NEMA 17 motor · axis {axis}", 13, "middle", "600")
        for w, (_, _, col) in enumerate(MOTOR_WIRES[axis]):
            s.wire([(650, yy + 30 + w * 22), (720, yy + 30 + w * 22)], col, 3, outline=col == "#f9a825")
        s.wire([(262, 480 + k * 16), (330 + k * 20, 480 + k * 16), (330 + k * 20, yy + 70), (430, yy + 70)], C["v12"], 4)
        s.wire([(262, 528 + k * 16), (370 + k * 20, 528 + k * 16), (370 + k * 20, yy + 95), (430, yy + 95)], C["gnd"], 4)
    s.rect(380, 600, 520, 150, fill="#ede7f6", stroke="#5e35b1", rx=10, sw=2)
    s.text(640, 630, "8-channel 5 V relay module (jumper H)", 15, "middle", "700", fill="#4527a0")
    s.text(640, 652, "Contacts K1–K7: COM = lock N (−), NO = −V", 12, "middle")
    for i in range(8):
        s.rect(400 + i * 62, 668, 50, 60, fill="#1e88e5" if i < 7 else "#90caf9", stroke="#0d47a1", rx=4)
        s.text(425 + i * 62, 703, f"K{i + 1}", 13, "middle", "700", fill="#fff")
    s.rect(380, 800, 520, 120, fill="#fff", stroke="#757575", rx=10, sw=2)
    s.text(640, 830, "7 × 12 V solenoid lock (2 feedback wires each)", 15, "middle", "700")
    for i in range(7):
        s.rect(400 + i * 70, 850, 54, 50, fill="#eeeeee", stroke="#616161", rx=6)
        s.text(427 + i * 70, 881, str(i + 1), 15, "middle", "700")
    s.wire([(262, 512), (300, 512), (300, 875), (380, 875)], C["v12"], 4)
    s.text(282, 700, "+12 V → lock (+)", 11, "end", fill=C["v12"])
    s.wire([(262, 576), (290, 576), (290, 760), (640, 760), (640, 750)], C["gnd"], 4)
    s.text(470, 778, "−V → NO of K1–K7", 11, fill=C["gnd"])
    s.wire([(640, 800), (640, 750)], C["brown"], 3)
    s.text(650, 790, "lock N (−) → COM N", 11, fill=C["brown"])
    pi_board(s, 1180, 330, 300, 330, "Raspberry Pi 4", "cabinet controller · 40-pin header")
    s.rect(1450, 400, 22, 240, fill="#111", stroke="#000", rx=3)
    rows = ["pin 2 · 5 V", "GPIO17/27/22/23", "pin 4 · 5 V / 39 · GND", "7 GPIO → IN1–IN7", "7 GPIO ← feedback",
            "pin 30 · common GND"]
    for i, lab in enumerate(rows):
        s.text(1440, 432 + i * 38, lab, 12, "end", "600", fill="#fff")
    s.rect(1000, 150, 290, 120, fill="#fffde7", stroke="#f9a825", rx=10, sw=2)
    s.text(1145, 178, "Signal stage: 4 × C1815 + 4 × 1 kΩ", 14, "middle", "700")
    s.text(1145, 200, "T1 PUL / T2 DIR → driver 1", 12, "middle")
    s.text(1145, 220, "T3 PUL / T4 DIR → driver 2", 12, "middle")
    s.text(1145, 244, "GPIO high ⇒ transistor on ⇒ driver step", 12, "middle", fill=C["muted"])
    s.wire([(1180, 470), (1145, 470), (1145, 270)], C["motor"], 3, arrow=True)
    s.text(1152, 300, "GPIO17/27/22/23", 11, fill=C["motor"])
    s.wire([(1000, 190), (945, 190), (945, 125), (560, 125), (560, 150)], C["motor"], 3, arrow=True)
    s.wire([(1000, 230), (960, 230), (960, 305), (560, 305), (560, 330)], C["motor"], 3, arrow=True)
    s.text(780, 119, "C of T1/T2 → PUL−/DIR− driver 1", 11, "middle", "600", fill=C["motor"])
    s.text(780, 299, "C of T3/T4 → PUL−/DIR− driver 2", 11, "middle", "600", fill=C["motor"])
    s.wire([(1180, 432), (978, 432), (978, 100), (620, 100), (620, 150)], C["v5"], 3, arrow=True)
    s.wire([(978, 318), (620, 318), (620, 330)], C["v5"], 3, arrow=True)
    s.dot(978, 318, C["v5"])
    s.text(800, 94, "5 V (pin 2) → PUL+ and DIR+ of both drivers", 11, "middle", "600", fill=C["v5"])
    s.wire([(1180, 508), (1010, 508), (1010, 640), (900, 640)], C["v5"], 3, arrow=True)
    s.text(1016, 524, "pin 4 (5 V) + pin 39 (GND)", 11, fill=C["v5"])
    s.text(1016, 538, "relay module supply", 11, fill=C["v5"])
    s.wire([(1180, 546), (1040, 546), (1040, 700), (900, 700)], C["relay"], 3, arrow=True)
    s.text(958, 718, "7 GPIO → IN1–IN7", 11, fill=C["relay"])
    s.wire([(900, 860), (1080, 860), (1080, 584), (1180, 584)], C["feedback"], 3, arrow=True)
    s.text(910, 852, "feedback wire 1 → 7 GPIO", 11, fill=C["feedback"])
    s.wire([(900, 890), (1120, 890), (1120, 622), (1180, 622)], C["gnd"], 3, arrow=True)
    s.text(1126, 908, "feedback wire 2 → terminal block → pin 30 (GND)", 11, fill=C["gnd"])
    kiosk_screen(s, 1160, 720, 210, 150)
    s.wire([(1265, 660), (1265, 720)], C["usb"], 5)
    s.text(1255, 696, "HDMI + USB (touch, power)", 11, "end", "600", fill=C["usb"])
    s.legend(1390, 700, [(C["v12"], "+12 V", 4), (C["gnd"], "−V / GND", 4), (C["v5"], "5 V from the Pi", 3),
                         (C["motor"], "Motor signal", 3), (C["relay"], "Relay trigger", 3),
                         (C["feedback"], "Door feedback", 3), (C["usb"], "HDMI / USB cable", 5)])
    s.save("iot_block")


# ───────────────────────── 2. cabinet front ─────────────────────────
def cabinet_front():
    s = Svg(1240, 760, top=90)
    x0, y0, cw, rh = 120, 200, 260, 170
    s.rect(x0 - 30, y0 - 30, cw * 3 + 60, rh * 3 + 60, fill="#eceff1", stroke="#78909c", rx=14, sw=3)
    cells = {(1, 0): (None, "No lock (blank panel)"), (1, 1): (2, "DRONE · under lid axis 2"),
             (1, 2): (3, "DRONE · under lid axis 1"), (2, 1): (4, ""), (2, 2): (7, ""), (3, 1): (6, ""), (3, 2): (5, "")}
    for (r, c), (box, note) in cells.items():
        x, y = x0 + c * cw, y0 + (r - 1) * rh
        fill = "#fff8e1" if note.startswith("DRONE") else ("#f5f5f5" if box is None else "#ffffff")
        s.rect(x + 8, y + 8, cw - 16, rh - 16, fill=fill, stroke="#607d8b", rx=10, sw=2)
        if box is None:
            kiosk_screen(s, x + 26, y + 22, cw - 52, rh - 62, caption=False)
            s.text(x + cw / 2, y + rh - 20, "Kiosk screen · no lock", 13, "middle", "600", fill=C["muted"])
            continue
        s.text(x + cw / 2, y + 62, f"Box {box}", 30, "middle", "700")
        s.text(x + cw / 2, y + 92, f"relay IN{box} · lock {box}", 14, "middle", fill=C["relay"])
        if note:
            s.text(x + cw / 2, y + 118, note, 13, "middle", "600", fill="#b26a00")
    x, y = x0, y0 + rh
    s.rect(x + 8, y + 8, cw - 16, rh * 2 - 16, fill="#e3f2fd", stroke="#607d8b", rx=10, sw=2)
    s.text(x + cw / 2, y + rh - 10, "Box 1", 30, "middle", "700")
    s.text(x + cw / 2, y + rh + 20, "relay IN1 · lock 1", 14, "middle", fill=C["relay"])
    s.text(x + cw / 2, y + rh + 46, "XL · two-row door", 13, "middle", "600", fill="#1565c0")
    for axis, col, mark in ((2, 1, 0), (1, 2, 1)):
        xx = x0 + col * cw + cw / 2
        s.rect(xx - 100, y0 - 102, 200, 44, fill="#e8eaf6", stroke="#3949ab", rx=6)
        s.text(xx, y0 - 84, f"Lid axis {axis} (sliding roof lid)", 13, "middle", "600", fill="#283593")
        s.text(xx, y0 - 66, f"ArUco marker #{mark}", 12, "middle", fill="#283593")
        s.line(xx, y0 - 58, xx, y0 - 34, "#3949ab", 2, arrow=True)
    s.lines(x0 + cw * 3 + 50, y0 + 10, [
        "Boxes 2 and 3 are DRONE boxes:",
        "the drone drops the parcel through",
        "a sliding lid on the roof.",
        "  • lid axis 1 is over box 3",
        "  • lid axis 2 is over box 2",
        "",
        "The top-left cell has no lock: it holds",
        "the 7-inch kiosk touch screen.",
        "",
        "Box N on the admin web = relay IN N",
        "= lock N (slot N − 1 in the code).",
    ], 13)
    s.save("iot_layout")


# ───────────────────────── 3. 40-pin header ─────────────────────────
def pi_header():
    s = Svg(1500, 1240, top=58)
    hx, hy, step = 700, 120, 46
    s.rect(hx - 40, hy - 30, 140, step * 20 + 30, fill="#1b5e20", stroke="#0b3d10", rx=10, sw=3)
    s.text(hx + 30, hy - 40, "SD-card side · far from the USB ports ↑", 12, "middle", fill=C["muted"])
    s.text(hx + 30, hy + step * 20 + 20, "USB / Ethernet side ↓", 12, "middle", fill=C["muted"])
    s.rect(hx - 20, hy - 18, 100, step * 20 - 6, fill="#111", stroke="#000", rx=6)
    for pin in range(1, 41):
        row, col = (pin - 1) // 2, (pin - 1) % 2
        cx, cy = hx + 8 + col * 44, hy + row * step
        use = PIN_USE.get(pin)
        name = PIN_NAME[pin]
        kind = use[1] if use else ("v5" if name == "5V" else "v33" if name == "3V3" else "gnd" if name == "GND" else "none")
        color = C[kind]
        if pin == 1:
            s.add(f'<rect x="{cx - 13}" y="{cy - 13}" width="26" height="26" fill="#d4af37" stroke="#8d6e00" '
                  f'stroke-width="2"/>')
        else:
            s.circle(cx, cy, 13, fill="#d4af37", stroke="#8d6e00", sw=2)
        s.text(cx, cy + 5, pin, 12, "middle", "700", fill="#111")
        if use:
            title = f"{name} · {use[0]}"
        else:
            title = name if name in ("5V", "3V3", "GND") else f"{name} · not used"
        tw = 520
        if col == 0:
            x1 = cx - 30
            s.line(cx - 14, cy, x1, cy, color, 2)
            s.rect(x1 - tw, cy - 15, tw, 30, fill=color if use else "#f5f5f5", stroke=color, rx=6,
                   opacity=0.92 if use else None)
            s.text(x1 - 12, cy + 5, title, 13, "end", "600" if use else "400", fill="#fff" if use else C["text"])
        else:
            x1 = cx + 30
            s.line(cx + 14, cy, x1, cy, color, 2)
            s.rect(x1, cy - 15, tw, 30, fill=color if use else "#f5f5f5", stroke=color, rx=6,
                   opacity=0.92 if use else None)
            s.text(x1 + 12, cy + 5, title, 13, "start", "600" if use else "400", fill="#fff" if use else C["text"])
    s.legend(160, 1085, [(C["v5"], "5 V", 8), (C["gnd"], "GND", 8), (C["motor"], "Motor signal (via transistor)", 8)],
             "Colour by function", w=280)
    s.legend(460, 1085, [(C["relay"], "Relay trigger IN1–IN7", 8), (C["feedback"], "Door feedback 1–7", 8),
                         (C["spare"], "Reserved, not wired yet", 8)], "", w=280)
    s.save("iot_header")


# ───────────────────────── 4. motor signal stage ─────────────────────────
def npn(s, x, y, label):
    s.circle(x + 6, y, 34, fill="#fff", stroke=C["text"], sw=2)
    s.line(x - 40, y, x - 8, y, C["text"], 2.5)
    s.line(x - 8, y - 22, x - 8, y + 22, C["text"], 4)
    s.line(x - 8, y - 10, x + 22, y - 32, C["text"], 2.5)
    s.line(x + 22, y - 32, x + 22, y - 50, C["text"], 2.5)
    s.line(x - 8, y + 10, x + 22, y + 32, C["text"], 2.5)
    s.line(x + 22, y + 32, x + 22, y + 50, C["text"], 2.5)
    s.path(f"M{x + 22},{y + 32} l-13,-2 l6,-9 z", fill=C["text"], width=1)
    s.text(x + 50, y + 5, label, 15, weight="700")
    s.text(x - 26, y - 8, "B", 12, "middle", "700", fill=C["muted"])
    s.text(x + 34, y - 40, "C", 12, "middle", "700", fill=C["muted"])
    s.text(x + 34, y + 48, "E", 12, "middle", "700", fill=C["muted"])


def resistor(s, x1, y, x2, label):
    s.line(x1, y, x1 + 20, y, C["text"], 2.5)
    zig = " ".join(f"l8,{-10 if i % 2 == 0 else 20}" if i < 5 else "l8,-10" for i in range(6))
    s.path(f"M{x1 + 20},{y} {zig}", width=2.5)
    s.line(x1 + 68, y, x2, y, C["text"], 2.5)
    s.text((x1 + x2) / 2 + 8, y - 18, label, 13, "middle", "600")


def motor_signal():
    s = Svg(1340, 560, top=130)
    s.rect(40, 150, 230, 380, fill="#2e7d32", stroke="#1b5e20", rx=12, sw=3)
    s.text(155, 182, "Raspberry Pi 4", 16, "middle", "700", fill="#fff")
    for lab, yy, col in (("pin 2 · 5 V", 230, C["v5"]), ("pin 11 · GPIO17", 330, C["motor"]),
                         ("pin 9 · GND", 470, C["gnd"])):
        s.rect(150, yy - 16, 120, 32, fill="#fff", stroke=col, rx=6, sw=2)
        s.text(210, yy + 5, lab, 12, "middle", "700", fill=col)
    s.rect(1000, 150, 300, 380, fill="#263238", stroke="#000", rx=12, sw=3)
    s.text(1150, 182, "TB6600 driver #1", 16, "middle", "700", fill="#fff")
    for lab, yy, col in (("PUL+", 230, C["v5"]), ("PUL−", 330, C["motor"])):
        s.rect(1000, yy - 16, 70, 32, fill="#fff", stroke=col, rx=6, sw=2)
        s.text(1035, yy + 5, lab, 13, "middle", "700", fill=col)
    s.rect(1100, 210, 170, 160, fill="#37474f", stroke="#90a4ae", rx=8, dash="5 4")
    s.text(1185, 232, "internal optocoupler", 12, "middle", fill="#cfd8dc")
    s.path("M1130,250 l0,20", stroke="#fff", width=2)
    s.path("M1120,270 l20,0 l-10,18 z", stroke="#fff", width=2, fill="#ffeb3b")
    s.path("M1120,288 l20,0", stroke="#fff", width=2)
    s.path("M1130,288 l0,22", stroke="#fff", width=2)
    s.path("M1150,272 l14,-10 M1150,284 l14,-10", stroke="#ffeb3b", width=2)
    s.text(1196, 300, "current-limiting", 11, fill="#cfd8dc")
    s.text(1196, 314, "resistor", 11, fill="#cfd8dc")
    s.wire([(1070, 230), (1130, 230), (1130, 250)], "#fff", 2)
    s.wire([(1070, 330), (1130, 330), (1130, 310)], "#fff", 2)
    s.text(1150, 400, "Current: 5 V → PUL+ → opto LED", 12, "middle", fill="#ffcc80")
    s.text(1150, 418, "→ PUL− → C → E → Pi GND", 12, "middle", fill="#ffcc80")
    s.text(1150, 450, "DIR uses the same circuit:", 12, "middle", fill="#cfd8dc")
    s.text(1150, 468, "DIR+ = 5 V, DIR− ← C of T2", 12, "middle", fill="#cfd8dc")
    s.wire([(270, 230), (1000, 230)], C["v5"], 3.5)
    s.text(560, 222, "5 V (pin 2) → PUL+ and DIR+ of BOTH drivers", 13, "middle", "600", fill=C["v5"])
    resistor(s, 270, 330, 520, "R1 = 1 kΩ")
    npn(s, 560, 330, "T1  C1815 (NPN)")
    s.wire([(582, 280), (582, 260), (900, 260), (900, 330), (1000, 330)], C["motor"], 3.5)
    s.text(760, 252, "C → PUL− terminal of driver 1", 13, "middle", "600", fill=C["motor"])
    s.wire([(582, 380), (582, 470), (270, 470)], C["gnd"], 3.5)
    s.text(430, 462, "E → pin 9 (GND)", 13, "middle", "600", fill=C["gnd"])
    s.rect(620, 380, 330, 110, fill="#fffde7", stroke="#f9a825", rx=8)
    s.text(636, 404, "DC check against Pi GND, GPIO17 high:", 13, weight="700")
    s.text(636, 428, "• base B ≈ 0.7 V", 13)
    s.text(636, 450, "• PUL− terminal ≈ 0.1–0.2 V (transistor on)", 13)
    s.text(636, 472, "GPIO17 low: PUL− ≈ 5 V (optocoupler off)", 13, fill=C["muted"])
    s.save("iot_signal")


# ───────────────────────── 4b. signal board on the breadboard ─────────────────────────
def breadboard():
    """Landscape view: rows 1-30 from left to right, half a-e on top, half f-j below, power rails at both edges."""
    rows, p = 30, 42
    ox, oy = 360, 230
    s = Svg(1760, 1050)
    cols = "abcde fghij"
    coly = {ch: oy + 70 + i * p for i, ch in enumerate(cols) if ch != " "}
    top_minus, top_plus = oy + 6, oy + 34
    bot_plus, bot_minus = coly["j"] + 66, coly["j"] + 94
    xend = ox + rows * p
    s.rect(ox - 40, oy - 20, rows * p + 50, (bot_minus - oy) + 50, fill="#fafafa", stroke="#bdbdbd", rx=14, sw=2)
    s.rect(ox - 25, coly["e"] + 12, rows * p + 30, p - 24, fill="#eeeeee", stroke="none", rx=4)
    for y, sign, col in ((top_minus, "−", "#1565c0"), (top_plus, "+", "#c62828"),
                         (bot_plus, "+", "#c62828"), (bot_minus, "−", "#1565c0")):
        s.line(ox - 18, y, xend - 10, y, col, 2, dash="4 4")
        s.text(ox - 26, y + 5, sign, 16, "middle", "700", fill=col)
    for ch, y in coly.items():
        s.text(ox - 22, y + 5, ch, 14, "middle", "700", fill=C["muted"])
    for r in range(1, rows + 1):
        x = ox + (r - 1) * p + 10
        s.text(x, coly["a"] - 18, r, 11, "middle", fill=C["muted"])
        s.text(x, coly["j"] + 30, r, 11, "middle", fill=C["muted"])
        for y in coly.values():
            s.add(f'<rect x="{x - 5}" y="{y - 5}" width="10" height="10" rx="2" fill="#cfd8dc"/>')
        for y in (top_minus, top_plus, bot_plus, bot_minus):
            if r % 5:
                s.add(f'<rect x="{x - 4}" y="{y - 4}" width="8" height="8" rx="2" fill="#e0e0e0"/>')

    def hole(col, row):
        return ox + (row - 1) * p + 10, coly[col]

    def transistor(name, col, r_e):
        x1, y = hole(col, r_e)
        x3 = hole(col, r_e + 2)[0]
        s.rect(x1 - 14, y - 16, x3 - x1 + 28, 32, fill="#263238", stroke="#000", rx=10)
        top = col in "abcde"
        for k, pn in enumerate("ECB"):
            s.dot(x1 + k * p, y, "#ffca28", 5)
            s.text(x1 + k * p, y + 32 if top else y - 22, pn, 12, "middle", "700", fill="#795548")
        bx = x1 - 64
        s.rect(bx, y - 12, 40, 24, fill="#fff", stroke="#000", rx=5, sw=1.5)
        s.text(bx + 20, y + 6, name, 15, "middle", "700", fill="#000")

    def res(c1, r1, c2, r2, label):
        x1, y1 = hole(c1, r1)
        x2, y2 = hole(c2, r2)
        s.line(x1, y1, x2, y2, "#8d6e63", 3)
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        horiz = abs(x2 - x1) > abs(y2 - y1)
        w, h = (46, 16) if horiz else (16, 46)
        s.rect(mx - w / 2, my - h / 2, w, h, fill="#ffe0b2", stroke="#8d6e63", rx=6, sw=2)
        for k, color in enumerate(("#795548", "#000", "#c62828")):        # brown-black-red = 1 kΩ
            if horiz:
                s.line(mx - 12 + k * 9, my - 8, mx - 12 + k * 9, my + 8, color, 3)
            else:
                s.line(mx - 8, my - 12 + k * 9, mx + 8, my - 12 + k * 9, color, 3)
        s.dot(x1, y1, "#8d6e63", 5)
        s.dot(x2, y2, "#8d6e63", 5)
        s.text(mx + (0 if horiz else 14), my + (-14 if horiz else 4), label, 12, "middle" if horiz else "start",
               "600", fill="#5d4037")

    transistor("T1", "c", 10)
    res("e", 12, "e", 21, "1 kΩ (12↔21)")
    transistor("T2", "c", 24)
    res("e", 26, "f", 26, "1 kΩ")
    transistor("T3", "h", 3)
    res("j", 5, "j", 9, "1 kΩ (j5↔j9)")
    transistor("T4", "h", 13)
    res("j", 15, "j", 19, "1 kΩ (j15↔j19)")
    for c, r, rail in (("a", 10, top_minus), ("a", 24, top_minus), ("j", 3, bot_minus), ("j", 13, bot_minus)):
        x, y = hole(c, r)
        s.wire([(x, y), (x, rail)], C["gnd"], 3)
        s.dot(x, y, C["gnd"], 5)
        s.dot(x, rail, C["gnd"], 5)
    s.wire([(ox - 18, top_minus), (ox - 60, top_minus), (ox - 60, oy - 60), (ox - 110, oy - 60)], C["gnd"], 3,
           arrow=True)
    s.label(ox - 195, oy - 55, "top − rail → pin 9 (GND)", C["gnd"])
    s.wire([(ox - 18, bot_minus), (ox - 60, bot_minus), (ox - 60, bot_minus + 70), (ox - 110, bot_minus + 70)],
           C["gnd"], 3, arrow=True)
    s.label(ox - 205, bot_minus + 75, "bottom − rail → pin 14 (GND)", C["gnd"])
    ytop, ybot = oy - 90, bot_minus + 110

    def gpio_in(c, r, text_):
        x, y = hole(c, r)
        ty = ytop if c in "abcde" else ybot
        s.wire([(x, ty), (x, y)], C["motor"], 3)
        s.dot(x, y, C["motor"], 5)
        s.label(x, ty - 8 if ty == ytop else ty + 22, text_, C["motor"])

    def collector(c, r, text_):
        x, y = hole(c, r)
        ty = ytop if c in "abcde" else ybot
        s.wire([(x, y), (x, ty)], C["coll"], 3, arrow=True)
        s.dot(x, y, C["coll"], 5)
        s.label(x, ty - 8 if ty == ytop else ty + 22, text_, C["coll"])

    gpio_in("a", 21, "pin 11 · GPIO17")
    gpio_in("j", 26, "pin 13 · GPIO27")
    gpio_in("f", 9, "pin 15 · GPIO22")
    gpio_in("f", 19, "pin 16 · GPIO23")
    collector("b", 11, "→ PUL− driver 1")
    collector("b", 25, "→ DIR− driver 1")
    collector("i", 4, "→ PUL− driver 2")
    collector("i", 14, "→ DIR− driver 2")
    s.lines(40, 1010, [
        "Rows 1–30 from left to right; columns a–e on the upper half, f–j on the lower half. The five holes of a half "
        "row are connected, so only the row and the half matter.",
        "The + rails are not used: PUL+ and DIR+ take 5 V directly from pin 2 of the Pi.",
    ], 14, gap=24)
    s.legend(40, 20, [(C["motor"], "From a GPIO of the Pi", 3), (C["coll"], "To PUL− / DIR− of a driver", 3),
                        (C["gnd"], "Emitter → − rail → Pi GND", 3), ("#8d6e63", "1 kΩ resistor", 3)], w=280)
    s.save("iot_breadboard")


# ───────────────────────── 5. drivers and motors ─────────────────────────
def driver_motor():
    s = Svg(1600, 1150, top=100)
    sig_terms = ["ENA−", "ENA+", "DIR−", "DIR+", "PUL−", "PUL+"]
    pwr_terms = ["B−", "B+", "A−", "A+", "GND", "VCC"]
    for k, axis in enumerate((1, 2)):
        y0 = 110 + k * 520
        s.rect(30, y0, 1540, 490, fill=C["panel"], stroke=C["border"], rx=14)
        box = 3 if axis == 1 else 2
        s.text(50, y0 + 30, f"AXIS {axis} · sliding lid over box {box}", 18, weight="700", fill="#283593")
        dx, dy = 520, y0 + 60
        s.rect(dx, dy, 360, 380, fill="#263238", stroke="#000", rx=10, sw=3)
        for f in range(9):
            s.rect(dx + 30 + f * 34, dy + 70, 20, 150, fill="#37474f", stroke="#455a64", rx=3)
        s.text(dx + 180, dy + 40, f"TB6600 #{axis}", 20, "middle", "700", fill="#fff")
        tpos = {}
        for i, t in enumerate(sig_terms):
            ty = dy + 250 + i * 20
            s.rect(dx - 70, ty - 9, 70, 18, fill="#2e7d32", stroke="#1b5e20", rx=2)
            s.text(dx - 35, ty + 5, t, 11, "middle", "700", fill="#fff")
            tpos[t] = (dx - 70, ty)
        for i, t in enumerate(pwr_terms):
            ty = dy + 250 + i * 20
            s.rect(dx + 360, ty - 9, 70, 18, fill="#2e7d32", stroke="#1b5e20", rx=2)
            s.text(dx + 395, ty + 5, t, 11, "middle", "700", fill="#fff")
            tpos[t] = (dx + 430, ty)
        s.rect(dx + 70, dy + 228, 220, 60, fill="#c62828", stroke="#7f0000", rx=4)
        for i, (name, on) in enumerate(DIP):
            sx = dx + 86 + i * 33
            s.rect(sx, dy + 236, 22, 44, fill="#fff", stroke="#7f0000", rx=2)
            s.rect(sx + 3, dy + 260 if on else dy + 240, 16, 16, fill="#212121", stroke="none", rx=2)
            s.text(sx + 11, dy + 300, name, 10, "middle", "700", fill="#fff")
        s.text(dx + 180, dy + 330, "DIP: switch DOWN = ON", 12, "middle", "600", fill="#ffcdd2")
        s.text(dx + 180, dy + 350, "S1 ON · S2 ON · S3 OFF ⇒ 200 steps/rev", 12, "middle", fill="#fff")
        s.text(dx + 180, dy + 368, "S4 ON · S5 OFF · S6 ON ⇒ 1.0 A", 12, "middle", fill="#fff")
        trans = [t for t in TRANSISTORS if t[4] == axis]
        for term, (tname, sig, pin, gpio, _, gnd), yoff in (("PUL−", trans[0], 0), ("DIR−", trans[1], 1)):
            x, y = tpos[term]
            vx = 300 + yoff * 30
            s.wire([(x, y), (vx, y), (vx, y0 + 90 + yoff * 60), (vx - 10, y0 + 90 + yoff * 60)], C["coll"], 3)
            s.label(vx - 110, y0 + 96 + yoff * 60, f"C of {tname} (GPIO{gpio}, pin {pin})", C["coll"], 12)
        for term in ("PUL+", "DIR+"):
            x, y = tpos[term]
            s.wire([(x, y), (380, y), (380, y0 + 230)], C["v5"], 3)
        s.dot(380, tpos["DIR+"][1], C["v5"])
        s.label(380, y0 + 226, "5 V · pin 2 of the Pi", C["v5"], 12)
        for term in ("ENA−", "ENA+"):
            x, y = tpos[term]
            s.text(x - 6, y + 4, "n/c", 11, "end", fill=C["muted"], italic=True)
        for term, col, lab in (("VCC", C["v12"], "+V of 12 V PSU"), ("GND", C["gnd"], "−V of 12 V PSU")):
            x, y = tpos[term]
            vx, ly = (990, y0 + 70) if term == "VCC" else (1015, y0 + 110)
            s.wire([(x, y), (vx, y), (vx, ly), (1050, ly)], col, 5)
            s.label(1110, ly + 6, lab, col, 12)
        mx, my = 1270, y0 + 140
        s.rect(mx, my, 200, 200, fill="#90a4ae", stroke="#37474f", rx=14, sw=3)
        s.circle(mx + 100, my + 100, 60, fill="#cfd8dc", stroke="#37474f", sw=3)
        s.circle(mx + 100, my + 100, 12, fill="#eceff1", stroke="#37474f", sw=2)
        for cx, cy in ((22, 22), (178, 22), (22, 178), (178, 178)):
            s.circle(mx + cx, my + cy, 7, fill="#eceff1", stroke="#37474f")
        s.text(mx + 100, my + 230, f"NEMA 17 · axis {axis}", 14, "middle", "700")
        s.text(mx + 100, my + 250, "coil ≈ 11.6 Ω · lead screw", 12, "middle", fill=C["muted"])
        for i, (term, name, col) in enumerate(MOTOR_WIRES[axis]):
            x, y = tpos[term]
            yy = my + 40 + i * 40
            s.wire([(x, y), (1140 + i * 18, y), (1140 + i * 18, yy), (mx, yy)], col, 4, outline=col == "#f9a825")
            s.text(mx - 8, yy - 8, f"{term} · {name}", 12, "end", "700", fill="#000")
        s.text(1150, y0 + 460, "Coil A: A+ / A−   ·   Coil B: B+ / B−", 12, "middle", fill=C["muted"])
    s.save("iot_drivers")


# ───────────────────────── 6. locks and relays ─────────────────────────
def locks_relay():
    s = Svg(1780, 1140, top=120)
    rx, ry, rw = 300, 150, 1300
    s.rect(rx, ry, rw, 260, fill="#1565c0", stroke="#0d47a1", rx=10, sw=3)
    s.text(rx + rw / 2, ry + 30, "8-channel 5 V relay module — trigger jumper on H (GPIO high ⇒ relay closes)", 15,
           "middle", "700", fill="#fff")
    chw = rw / 8
    term_x = {}
    for i in range(8):
        cx = rx + chw * i + chw / 2
        s.rect(cx - 50, ry + 90, 100, 90, fill="#2196f3" if i < 7 else "#64b5f6", stroke="#0d47a1", rx=6)
        s.text(cx, ry + 130, f"K{i + 1}", 18, "middle", "700", fill="#fff")
        s.text(cx, ry + 152, "SRD-05VDC", 10, "middle", fill="#e3f2fd")
        for j, t in enumerate(("NO", "COM", "NC")):
            tx = cx - 40 + j * 40
            s.rect(tx - 15, ry + 200, 30, 44, fill="#0d47a1", stroke="#000", rx=3)
            s.circle(tx, ry + 222, 9, fill="#b0bec5", stroke="#37474f")
            s.text(tx, ry + 194, t, 11, "middle", "700", fill="#fff")
            term_x[(i + 1, t)] = tx
        if i == 7:
            s.text(cx, ry + 70, "K8 not used", 12, "middle", "600", fill="#bbdefb")
    ix, iy = 40, ry + 20
    s.rect(ix, iy, 150, 300, fill="#e3f2fd", stroke="#0d47a1", rx=8, sw=2)
    s.text(ix + 75, iy + 24, "Module inputs", 13, "middle", "700")
    inputs = ["DC+", "DC−"] + [f"IN{n}" for n in range(1, 9)]
    in_y = {}
    for k, name in enumerate(inputs):
        yy = iy + 46 + k * 25
        s.circle(ix + 132, yy - 4, 7, fill="#b0bec5", stroke="#37474f")
        s.text(ix + 116, yy, name, 12, "end", "700")
        in_y[name] = yy - 4
    pin_of = {"DC+": ("pin 4 · 5 V", C["v5"]), "DC−": ("pin 39 · GND", C["gnd"])}
    for n, rpin, rg, _, _ in LOCKS:
        pin_of[f"IN{n}"] = (f"pin {rpin} · GPIO{rg}", C["relay"])
    for name, (lab, col) in pin_of.items():
        yy = in_y[name]
        s.wire([(ix, yy), (ix - 10, yy)], col, 3)
    s.text(ix + 75, iy + 300 + 22, "IN8 not connected", 12, "middle", fill=C["muted"], italic=True)
    s.rect(30, 640, 230, 290, fill="#fff", stroke=C["border"], rx=8)
    s.text(42, 664, "Input ← Pi pin", 13, weight="700")
    for k, name in enumerate(inputs[:9]):
        lab, col = pin_of[name]
        s.text(42, 690 + k * 26, f"{name}", 13, weight="700", fill=col)
        s.text(100, 690 + k * 26, lab, 13, fill=col)
    bus_plus_y, bus_minus_y = 560, 600
    s.wire([(200, bus_plus_y), (1700, bus_plus_y)], C["v12"], 6)
    s.label(1650, bus_plus_y - 12, "+V 12 V (PSU)", C["v12"], 13)
    s.wire([(200, bus_minus_y), (1700, bus_minus_y)], C["gnd"], 6)
    s.label(1650, bus_minus_y + 30, "−V 12 V (PSU)", C["gnd"], 13)
    dom_y = 1100
    s.rect(300, dom_y - 20, 1360, 40, fill="#fff3e0", stroke="#ef6c00", rx=6, sw=2)
    s.text(980, dom_y + 6, "Terminal block collecting the second feedback wire of the 7 locks → pin 30 (GND) of the Pi",
           13, "middle", "700", fill="#e65100")
    s.wire([(300, dom_y), (260, dom_y)], C["gnd"], 3, arrow=True)
    s.label(200, dom_y + 5, "pin 30 · GND", C["gnd"], 12)
    lw = 150
    for idx, (n, rpin, rg, fpin, fg) in enumerate(LOCKS):
        cx = rx + chw * idx + chw / 2
        ly = 700
        s.rect(cx - lw / 2, ly, lw, 200, fill="#eceff1", stroke="#455a64", rx=10, sw=2)
        s.rect(cx - 40, ly + 30, 80, 70, fill="#b0bec5", stroke="#455a64", rx=6)
        for t in range(6):
            s.line(cx - 32 + t * 13, ly + 36, cx - 32 + t * 13, ly + 94, "#78909c", 2)
        s.rect(cx + 40, ly + 55, 26, 20, fill="#78909c", stroke="#455a64", rx=3)
        s.text(cx, ly + 128, f"Lock {n}", 16, "middle", "700")
        s.text(cx, ly + 148, f"box {n}", 12, "middle", fill=C["muted"])
        s.wire([(cx - 50, ly), (cx - 50, bus_plus_y)], C["v12"], 4)
        s.dot(cx - 50, bus_plus_y, C["v12"], 5)
        s.wire([(cx - 20, ly), (cx - 20, 470), (term_x[(n, "COM")], 470), (term_x[(n, "COM")], ry + 244)], C["brown"], 4)
        s.wire([(term_x[(n, "NO")], ry + 244), (term_x[(n, "NO")], 500), (cx - 80, 500), (cx - 80, bus_minus_y)],
               C["gnd"], 3)
        s.dot(cx - 80, bus_minus_y, C["gnd"], 5)
        s.wire([(cx - 10, ly + 200), (cx - 10, 980)], C["feedback"], 2.5)
        s.label(cx - 10, 1000, f"pin {fpin} · GPIO{fg}", C["feedback"], 11)
        s.wire([(cx + 58, ly + 200), (cx + 58, dom_y - 20)], "#9e9e9e", 2.5)
    s.w += 40
    s.p[0] = s.p[0].replace('width="1780"', 'width="1820"').replace('viewBox="0 120 1780', 'viewBox="0 120 1820')
    s.p[2] = s.p[2].replace('width="1780"', 'width="1820"')
    s.lines(1625, 730, ["Wire colours:",
                        "red = lock (+)",
                        "brown = lock (−) → COM",
                        "black = NO → −V",
                        "green = feedback 1 → GPIO",
                        "grey = feedback 2 → block",
                        "",
                        "Feedback wires have",
                        "no polarity.",
                        "Door closed ⇒ GPIO LOW."], 12, gap=19)
    s.save("iot_locks")


# ───────────────────────── 7. drone companion computer ─────────────────────────
def drone():
    s = Svg(1500, 860)
    s.rect(20, 20, 1460, 820, fill="#f3f8ff", stroke="#90caf9", rx=14, dash="8 6")
    s.text(40, 825, "ON THE DRONE", 15, weight="700", fill=C["motor"])
    # cloud / broker
    s.rect(560, 50, 300, 70, fill="#eceff1", stroke="#546e7a", rx=10, sw=2)
    s.text(710, 80, "MQTT broker (backend)", 15, "middle", "700")
    s.text(710, 102, "order-service · TLS", 12, "middle", fill=C["muted"])
    # Pi 5
    pi_board(s, 560, 230, 300, 420, "Raspberry Pi 5", "drone companion computer")
    s.rect(830, 300, 22, 320, fill="#111", stroke="#000", rx=3)
    s.text(820, 395, "pin 12 · GPIO18 (PWM)", 12, "end", "600", fill="#fff")
    s.text(820, 575, "pin 6 · GND", 12, "end", "600", fill="#fff")
    for lab, yy in (("USB", 340), ("CSI / USB", 500)):
        s.rect(560, yy - 16, 92, 32, fill="#fff", stroke=C["usb"], rx=6, sw=2)
        s.text(606, yy + 5, lab, 12, "middle", "700", fill=C["usb"])
    s.add('<line x1="710" y1="124" x2="710" y2="226" stroke="#1565c0" stroke-width="3" stroke-dasharray="8 6" '
          'marker-start="url(#arr)" marker-end="url(#arr)"/>')
    s.text(726, 165, "Wi-Fi / Internet · MQTT over TLS", 12, weight="600", fill=C["motor"])
    s.text(726, 183, "signed telemetry, delivery events and commands", 12, fill=C["motor"])
    # Pixhawk
    s.rect(110, 280, 260, 120, fill="#263238", stroke="#000", rx=10, sw=3)
    s.text(240, 318, "Pixhawk 6C", 17, "middle", "700", fill="#fff")
    s.text(240, 342, "flight controller · ArduPilot", 12, "middle", fill="#cfd8dc")
    s.text(240, 366, "read-only: telemetry, message rates", 12, "middle", fill="#b0bec5")
    s.wire([(560, 340), (370, 340)], C["usb"], 5)
    s.label(465, 330, "USB · MAVLink 115200", C["usb"], 12)
    # camera
    s.rect(130, 450, 220, 110, fill="#eceff1", stroke="#546e7a", rx=10, sw=2)
    s.circle(190, 505, 30, fill="#37474f", stroke="#263238", sw=3)
    s.circle(190, 505, 12, fill="#90caf9", stroke="#263238", sw=2)
    s.text(285, 498, "Camera", 15, "middle", "700")
    s.text(285, 520, "ArUco marker", 12, "middle", fill=C["muted"])
    s.text(285, 536, "detection", 12, "middle", fill=C["muted"])
    s.wire([(560, 500), (350, 500)], C["usb"], 5)
    s.label(455, 490, "CSI ribbon (or USB)", C["usb"], 12)
    # servo: signal on the left side, power pins on the bottom edge
    sx, sy = 1130, 300
    s.rect(sx, sy, 230, 150, fill="#1565c0", stroke="#0d47a1", rx=10, sw=3)
    s.rect(sx + 30, sy - 26, 70, 26, fill="#0d47a1", stroke="#0d47a1", rx=4)
    s.circle(sx + 65, sy - 26, 20, fill="#eceff1", stroke="#37474f", sw=2)
    s.path(f"M{sx + 25},{sy - 26} L{sx + 105},{sy - 26}", stroke="#eceff1", width=8)
    s.text(sx + 115, sy + 40, "MG996R servo", 17, "middle", "700", fill="#fff")
    s.text(sx + 115, sy + 62, "parcel release latch", 12, "middle", fill="#e3f2fd")
    s.text(sx + 115, sy + 80, "0–180° · 50 Hz · 500–2500 µs", 12, "middle", fill="#e3f2fd")
    s.dot(sx, 395, C["v5"], 6)
    s.text(sx + 10, 399, "signal", 11, "start", "700", fill="#fff")
    for x, lab, col in ((1245, "+5 V", C["v12"]), (1320, "GND", C["brown"])):
        s.dot(x, sy + 150, col, 6)
        s.text(x, sy + 136, lab, 11, "middle", "700", fill="#fff")
    s.wire([(860, 395), (sx, 395)], C["v5"], 4)
    s.label(995, 385, "orange · PWM", C["v5"], 12)
    # buck converter: OUT+ / OUT- on the top edge, straight under the servo pins
    bx, by = 1100, 560
    s.rect(bx, by, 280, 140, fill="#1e3a5f", stroke="#0d2137", rx=10, sw=3)
    for x, lab in ((1245, "OUT+"), (1320, "OUT−")):
        s.rect(x - 22, by - 8, 44, 20, fill="#37474f", stroke="#90a4ae", rx=3)
        s.text(x, by + 30, lab, 12, "middle", "700", fill="#fff")
    s.text(bx + 85, by + 76, "Buck converter", 16, "middle", "700", fill="#fff")
    s.text(bx + 85, by + 98, "5 V 3 A", 14, "middle", "700", fill="#fff")
    s.text(bx + 140, by + 124, "separate servo supply", 12, "middle", fill="#cfd8dc")
    s.wire([(1245, by - 8), (1245, sy + 150)], C["v12"], 4)
    s.label(1245, 510, "red", C["v12"], 12)
    s.wire([(1320, by - 8), (1320, sy + 150)], C["brown"], 4)
    s.label(1320, 490, "brown", C["brown"], 12)
    s.dot(1320, 530, C["gnd"], 5)
    s.wire([(1320, 530), (1440, 530), (1440, 770), (900, 770), (900, 575), (860, 575)], C["gnd"], 4)
    s.label(1170, 770, "common ground: OUT− → pin 6 (GND) · required", C["gnd"], 12)
    s.text(bx + 140, by + 165, "VIN ← drone power rail", 12, "middle", fill=C["muted"])
    s.legend(80, 620, [(C["usb"], "USB / camera cable", 5), (C["motor"], "Network (MQTT)", 3),
                       (C["v5"], "Servo signal", 4), (C["v12"], "+5 V servo supply", 4),
                       (C["brown"], "Servo GND", 4), (C["gnd"], "Common ground", 4)], w=240)
    s.save("iot_drone")


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        for fn in sys.argv[1:]:
            globals()[fn]()
        raise SystemExit
    block_diagram()
    cabinet_front()
    pi_header()
    motor_signal()
    breadboard()
    driver_motor()
    locks_relay()
    drone()
