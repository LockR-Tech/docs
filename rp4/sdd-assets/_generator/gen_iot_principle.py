"""Operating-principle figures of the SDD, section 1.2.9-1.2.16 (cabinet and drone), same style as gen_iot_svg.py.

    py gen_iot_principle.py      -> sdd-assets/svg/iot_p_*.svg and sdd-assets/png/iot_p_*.png (Chrome headless, 2x), grey
    py gen_iot_principle.py --color   same figures in colour (slides)

Sources (checked 2026-12-13): iot hardware/gpio_locker.py (pulse 1000 ms, poll 100 ms, debounce 200 ms),
hardware/lid_controller.py (profile "chaydan"), services/ble_open_token.py, docs/01-overview/mqtt-contract.md,
ble-open-contract.md, drone-telemetry-contract.md, iot/drone-iot (README, config.py), order-service
DroneLockerCommunicationService / DroneMissionProgressService. Cabinet controller = Raspberry Pi 4, drone computer = Pi 5."""
from gen_iot_svg import Svg, C

BLUE, RED, GREEN, PURPLE, ORANGE, GREY = C["motor"], C["v12"], C["feedback"], C["relay"], C["v5"], C["muted"]
DARK = C["gnd"]


def box(s, x, y, w, h, title, rows=(), fill="#fff", stroke=C["border"], tsize=16, rsize=14, tcolor=None):
    s.rect(x, y, w, h, fill=fill, stroke=stroke, rx=8, sw=1.8)
    s.text(x + 14, y + 26, title, tsize, weight="700", fill=tcolor)
    for i, r in enumerate(rows):
        s.text(x + 14, y + 50 + i * (rsize + 6), r, rsize, fill=C["muted"] if r.startswith("(") else None)


# ─────────────────────────── 1.2.9 one compartment ───────────────────────────
def channel():
    s = Svg(1240, 800)
    # power supply
    box(s, 30, 150, 200, 150, "12 V supply", ["10 A switching PSU"], fill="#ffebee", stroke=RED, tcolor=RED)
    s.label(180, 318, "+V", RED, 13)
    s.label(250, 198, "−V", DARK, 13)
    # relay channel
    box(s, 300, 90, 250, 200, "Relay channel N", [], fill="#f3e5f5", stroke=PURPLE, tcolor=PURPLE)
    s.text(316, 140, "coil 5 V ← IN N", 14)
    s.path("M330,160 q8,-14 16,0 q8,14 16,0 q8,-14 16,0 q8,14 16,0", stroke=PURPLE, width=2)
    s.text(316, 205, "NO", 14, weight="600")
    s.text(520, 160, "COM", 14, "end", "600")
    s.path("M320,215 L372,215 L460,182", stroke=DARK, width=2.5)
    s.circle(372, 215, 4, fill=DARK, stroke=DARK)
    s.path("M470,215 L540,215", stroke=DARK, width=2.5)
    s.circle(470, 215, 4, fill=DARK, stroke=DARK)
    s.text(316, 262, "closes only while IN N is high", 13, fill=GREY)
    # lock
    box(s, 640, 80, 270, 220, "Solenoid lock N", ["12 V coil pulls the latch", "spring pushes the door open"])
    s.rect(690, 160, 120, 40, fill="#eceff1", stroke=DARK, rx=4)
    s.text(750, 186, "coil", 14, "middle")
    s.text(700, 250, "door contact:", 14, weight="600", fill=GREEN)
    s.text(700, 270, "closed = latched", 13, fill=GREEN)
    # Pi
    box(s, 1000, 60, 215, 240, "Raspberry Pi 4", [], fill="#e8f5e9", stroke=GREEN, tcolor=GREEN)
    s.text(1014, 120, "GPIO output", 14, weight="600")
    s.text(1014, 140, "(relay pin of box N)", 13)
    s.text(1014, 190, "GPIO input, pull-up", 14, weight="600")
    s.text(1014, 252, "GND · pin 30", 14, weight="600")
    # wires
    s.wire([(1000, 112), (960, 112), (960, 40), (420, 40), (420, 90)], PURPLE, 3, arrow=True)
    s.text(560, 32, "3.3 V high for 1 000 ms", 14, fill=PURPLE, weight="600")
    s.wire([(540, 215), (600, 215), (600, 150), (640, 150)], DARK, 3)
    s.text(560, 140, "lock −", 13, fill=DARK)
    s.wire([(320, 215), (280, 215), (280, 198), (232, 198)], DARK, 3)
    s.wire([(180, 300), (180, 350), (700, 350), (700, 300)], RED, 3)
    s.text(420, 372, "+12 V bus to the (+) wire of every lock", 13, fill=RED)
    s.wire([(910, 186), (1000, 186)], GREEN, 3, arrow=True)
    s.text(915, 178, "wire 1", 12, fill=GREEN)
    s.wire([(910, 248), (1000, 248)], DARK, 3)
    s.text(915, 240, "wire 2", 12, fill=DARK)

    # timing chart
    s.rect(30, 410, 1180, 370, fill=C["panel"], stroke=C["border"])
    s.text(50, 440, "What the Pi sees and does during one opening", 15, weight="700")
    x0, xa, xb, xbr, xc, x1 = 330, 400, 620, 760, 1010, 1180
    rows = [("GPIO output → relay IN N", PURPLE, [(x0, 0), (xa, 1), (xb, 0), (x1, 0)], ("low", "high")),
            ("Lock coil (12 V)", RED, [(x0, 0), (xa, 1), (xb, 0), (x1, 0)], ("off", "on")),
            ("Door contact → GPIO input", GREEN, [(x0, 0), (xa + 30, 1), (xc, 0), (x1, 0)], ("LOW", "HIGH"))]
    for i, (name, col, pts, (lo, hi)) in enumerate(rows):
        yb = 530 + i * 80
        s.text(50, yb - 8, name, 14, weight="600")
        s.text(x0 - 10, yb, lo, 12, "end", fill=GREY)
        s.text(x0 - 10, yb - 34, hi, 12, "end", fill=GREY)
        poly, level = [], 0
        for k, (x, v) in enumerate(pts):
            if k:
                poly.append((x, yb - 34 * level))
            poly.append((x, yb - 34 * v))
            level = v
        s.wire(poly, col, 3)
    for x in (xbr - 12, xbr + 4):
        s.line(x, 450, x + 8, 760, "#ffffff", 8)
        s.line(x, 450, x + 8, 760, GREY, 1.5)
    s.line(xa, 740, xb, 740, PURPLE, 1.5)
    s.line(xa, 732, xa, 748, PURPLE, 1.5)
    s.line(xb, 732, xb, 748, PURPLE, 1.5)
    s.text((xa + xb) / 2, 765, "1 000 ms pulse, then the coil is always switched off", 13, "middle", fill=PURPLE)
    s.text(xa + 40, 700, "latch released, door springs open", 13, fill=GREEN)
    s.text(xc - 8, 700, "customer closes the door", 13, "end", fill=GREEN)
    s.text(xc + 10, 640, "read every 100 ms,", 12, fill=GREY)
    s.text(xc + 10, 656, "change kept after 200 ms", 12, fill=GREY)
    s.save("iot_p_channel")


# ─────────────────────────── 1.2.10 lid stepper motion ───────────────────────────
def lid():
    s = Svg(1240, 700)
    s.text(40, 36, "Pulses on PUL (one pulse = one step = 1/200 revolution)", 15, weight="700")
    y = 110
    s.text(40, y - 6, "PUL", 14, weight="600", fill=BLUE)
    x = 110
    segs = [(6, 54, "100 steps × 10.8 ms", "0.46 rev/s"), (8, 28, "100 steps × 4.8 ms", "1.04 rev/s"),
            (22, 16, "7 000 steps × 2.8 ms", "1.79 rev/s (cruise)")]
    for n, per, lab, spd in segs:
        xs = x
        for _ in range(n):
            s.wire([(x, y), (x, y - 34), (x + per / 2, y - 34), (x + per / 2, y), (x + per, y)], BLUE, 2.2)
            x += per
        s.line(xs, y + 22, x - 4, y + 22, GREY, 1.5)
        s.text((xs + x) / 2, y + 44, lab, 14, "middle", "600")
        s.text((xs + x) / 2, y + 63, spd, 13, "middle", fill=GREY)
        x += 18
    s.text(x + 6, y - 10, "…", 22, fill=BLUE)
    s.text(40, 228, "DIR", 14, weight="600", fill=BLUE)
    s.wire([(110, 232), (110, 200), (1150, 200)], BLUE, 2.2)
    s.text(130, 252, "held for the whole move: high opens lid 1, low opens lid 2 (each axis is wired the other way round)", 13,
           fill=GREY)

    # speed chart
    cx, cy, cw, ch = 110, 362, 1050, 262
    s.rect(30, 290, 1180, 390, fill=C["panel"], stroke=C["border"])
    s.text(50, 318, "Speed of the lid motor during one full move", 15, weight="700")
    tmax, vmax = 22.0, 2.0
    X = lambda t: cx + cw * t / tmax
    Y = lambda v: cy + ch - ch * v / vmax
    for v in (0, 0.5, 1.0, 1.5, 2.0):
        s.line(cx, Y(v), cx + cw, Y(v), "#e2e8f0", 1)
        s.text(cx - 10, Y(v) + 5, f"{v:.1f}", 12, "end", fill=GREY)
    for t in range(0, 23, 2):
        s.text(X(t), cy + ch + 22, str(t), 12, "middle", fill=GREY)
    s.text(cx + cw / 2, cy + ch + 46, "time (s)", 13, "middle", fill=GREY)
    s.text(cx - 50, cy - 8, "rev/s", 12, fill=GREY)
    t1, t2, t3 = 1.08, 1.56, 21.1
    pts = [(X(0), Y(0)), (X(0), Y(0.463)), (X(t1), Y(0.463)), (X(t1), Y(1.042)), (X(t2), Y(1.042)),
           (X(t2), Y(1.79)), (X(t3), Y(1.79)), (X(t3), Y(0))]
    s.wire(pts, BLUE, 3)
    s.text(X(2.2), Y(0.75), "start slowly: a stepper motor cannot jump", 13, fill=C["text"])
    s.text(X(2.2), Y(0.75) + 18, "to full speed with a load on the shaft", 13, fill=C["text"])
    s.text(X(11), Y(1.79) - 12, "36 revolutions = 7 200 steps", 14, "middle", "600")
    s.text(X(t3) - 6, Y(0.3), "≈ 21 s", 14, "end", "700", fill=BLUE)
    s.text(X(11), Y(1.2), "position = steps counted by the Pi, saved after every move (no limit switch yet)", 13,
           "middle", fill=GREY)
    s.save("iot_p_lid")


# ─────────────────────────── sequence helper ───────────────────────────
def halo(s, x, y, txt, size, fill, weight="400", anchor="start"):
    """Text with a white outline so lifelines behind it do not cut through the letters."""
    from html import escape
    s.add(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{fill}" '
          f'stroke="#ffffff" stroke-width="6" stroke-linejoin="round" paint-order="stroke">{escape(txt)}</text>')


class Seq:
    def __init__(self, name, w, lanes, height):
        self.s = Svg(w, height)
        self.name, self.w, self.h = name, w, height
        n = len(lanes)
        self.x = [70 + (w - 140) * (i + 0.5) / n for i in range(n)]
        self.y = 110
        for (title, sub, col), x in zip(lanes, self.x):
            bw = min(200, (w - 140) / n - 16)
            self.s.rect(x - bw / 2, 20, bw, 62, fill="#f1f5f9", stroke=col, rx=8, sw=2)
            self.s.text(x, 46, title, 15, "middle", "700")
            if sub:
                self.s.text(x, 68, sub, 12, "middle", fill=GREY)
        self.top = 82

    def msg(self, a, b, label, sub=None, color=BLUE, dashed=False, gap=56):
        y = self.y + 26
        xa, xb = self.x[a], self.x[b]
        self.s.line(xa, y, xb + (-6 if xb > xa else 6), y, color, 2.4, "7 5" if dashed else None, arrow=True)
        left = min(xa, xb)
        halo(self.s, left + 12, y - 9, label, 14, color, "600")
        if sub:
            halo(self.s, left + 12, y + 18, sub, 12.5, GREY)
        self.y += gap if sub is None else gap + 14

    def note(self, lane, rows, color=GREY, fill="#fffde7", width=None):
        w = width or max(len(r) for r in rows) * 7.6 + 24
        x = self.x[lane] - w / 2
        h = 14 + 19 * len(rows)
        self.s.rect(x, self.y + 6, w, h, fill=fill, stroke=color, rx=6, sw=1.4)
        for i, r in enumerate(rows):
            self.s.text(x + 12, self.y + 24 + 19 * i, r, 13)
        self.y += h + 18

    def frame(self, label, text, rows, x0=None, x1=None):
        x0 = x0 or 30
        x1 = x1 or self.w - 30
        h = 40 + 19 * len(rows)
        self.s.rect(x0, self.y + 4, x1 - x0, h, fill="#ffffff", stroke=GREY, rx=4, sw=1.4, dash="6 4")
        self.s.rect(x0, self.y + 4, len(label) * 9 + 20, 24, fill=GREY, stroke=GREY, rx=4)
        self.s.text(x0 + 10, self.y + 21, label, 13, weight="700", fill="#fff")
        self.s.text(x0 + len(label) * 9 + 32, self.y + 21, text, 13, weight="600")
        for i, r in enumerate(rows):
            self.s.text(x0 + 16, self.y + 48 + 19 * i, r, 13)
        self.y += h + 16

    def save(self, life_end=None):
        for x in self.x:
            self.s.add(f'<line x1="{x}" y1="{self.top}" x2="{x}" y2="{life_end or self.y + 10}" stroke="{GREY}" '
                       f'stroke-width="1.4" stroke-dasharray="6 5"/>')
        # lifelines must sit under the arrows: move them right after the background
        lines = [p for p in self.s.p if p.startswith('<line') and 'stroke-dasharray="6 5"' in p]
        for ln in lines:
            self.s.p.remove(ln)
        for ln in reversed(lines):
            self.s.p.insert(3, ln)
        self.s.h = self.y + 30
        self.s.p[0] = self.s.p[0].replace(f'height="{self.h}"', f'height="{self.s.h}"').replace(
            f'viewBox="0 0 {self.w} {self.h}"', f'viewBox="0 0 {self.w} {self.s.h}"')
        self.s.p[2] = self.s.p[2].replace(f'height="{self.h}"', f'height="{self.s.h}"')
        self.s.save(self.name)


# ─────────────────────────── 1.2.11 open a compartment ───────────────────────────
def seq_open():
    q = Seq("iot_p_seq_open", 1240, [("Customer", "kiosk · app · web", DARK), ("Backend", "order · iot-service", BLUE),
                                     ("MQTT broker", "TLS", GREY), ("Cabinet Pi 4", "lockr-controller", GREEN),
                                     ("Relay + lock", "box N", RED), ("Door contact", "box N", GREEN)], 1400)
    q.msg(0, 1, "1. PIN, QR or \"Open\" button (HTTPS)")
    q.note(1, ["2. Checks: right code, right order and cabinet,", "still valid, not locked after wrong tries, paid"])
    q.msg(1, 2, "3. publish cabinet/{id}/command/open", "commandId, boxId, slotIndex = box − 1 · QoS 1")
    q.msg(2, 3, "4. deliver to the controller assigned to the cabinet")
    q.note(3, ["5. Queue: one lock powered at a time (≈ 3 s each)", "commandId already run? → reply, do not pulse again"])
    q.msg(3, 4, "6. GPIO high 1 000 ms → relay closes → 12 V on the lock", color=RED)
    q.msg(4, 5, "7. latch released, door springs open", color=GREEN, dashed=True)
    q.msg(5, 3, "8. contact opens → input reads HIGH", color=GREEN)
    q.msg(3, 2, "9. publish …/command/open/result", "SUCCESS or FAILED + door reading + MAC of the Pi")
    q.msg(2, 1, "10. result matched by commandId (MAC must match the assigned controller)")
    q.msg(1, 0, "11. \"Box N is open\" on the screen (realtime)", dashed=True)
    q.frame("alt", "no result within 20 s (app.iot.unlock-wait-seconds)",
            ["Backend answers \"IoT device timeout\"; the command can be sent again with the same commandId,",
             "and the Pi does not pulse twice for one commandId."], 30, 1210)
    q.msg(5, 3, "12. later: customer closes the door → input LOW (stable ≥ 200 ms)", color=GREEN)
    q.msg(3, 2, "13. publish cabinet/{id}/locker/{N}/status", "door CLOSED · order and box states move on")
    q.msg(2, 1, "14. box state, order state, door-left-open timer stopped")
    q.save()


# ─────────────────────────── 1.2.12 BLE offline open ───────────────────────────
def seq_ble():
    q = Seq("iot_p_seq_ble", 1240, [("Customer app", "phone", DARK), ("Backend", "iot-service", BLUE),
                                    ("Cabinet Pi 4", "BLE  LOCKR_<code>", GREEN), ("Relay + lock", "box N", RED)], 1200)
    q.frame("before", "while the Pi is online (at start and every 6 h)",
            ["Pi downloads the Ed25519 public key: GET /api/iot/ble/public-key. The private key never leaves the backend."],
            30, 1210)
    q.msg(0, 1, "1. POST /api/iot/ble/orders/{orderId}/token (JWT)")
    q.note(1, ["2. Right user, paid order, right box →", "sign a 91-byte token, valid 120 s"])
    q.msg(1, 0, "3. token + device name + service UUIDs", dashed=True)
    q.msg(0, 2, "4. Bluetooth LE: connect, write the token to OPEN", color=PURPLE)
    q.note(2, ["5. Offline checks on the Pi: signature, this cabinet,", "not expired, nonce never used before"])
    q.msg(2, 3, "6. GPIO high 1 000 ms (same pulse as Figure 1.2.9)", color=RED)
    q.msg(2, 0, "7. notify RESULT {nonce, OK, box}", color=PURPLE, dashed=True)
    q.msg(2, 1, "8. event BOX_OPEN_BLE with the nonce (outbox: sent later if offline)", dashed=True)
    q.note(1, ["9. nonce matches the issued token → order state moves on as with PIN or QR", "(the backend trusts the Pi's report, not the app)"])
    # token layout
    end = q.y + 4
    y = q.y + 20
    q.s.text(40, y, "Token layout (91 bytes, signed with Ed25519)", 15, weight="700")
    parts = [("0", "ver", 1), ("1–4", "lockerId", 4), ("5–6", "box", 2), ("7–14", "userId", 8), ("15–18", "expires", 4),
             ("19–26", "nonce", 8), ("27–90", "Ed25519 signature over bytes 0–26", 64)]
    W, x = 1160, 40
    widths = [70, 110, 80, 130, 110, 120]
    widths.append(W - sum(widths))
    for (rng, name, n), w in zip(parts, widths):
        last = n == 64
        q.s.rect(x, y + 14, w, 46, fill="#ede7f6" if last else "#e3f2fd", stroke=PURPLE if last else BLUE)
        q.s.text(x + w / 2, y + 36, name, 13, "middle", "600")
        q.s.text(x + w / 2, y + 53, rng, 11, "middle", fill=GREY)
        x += w
    q.y = y + 80
    q.save(end)


# ─────────────────────────── 1.2.13 drone hardware ───────────────────────────
def drone_block():
    s = Svg(1240, 700)
    box(s, 30, 60, 230, 110, "4S LiPo battery", ["16.8 V full · 14.0 V empty"], fill="#ffebee", stroke=RED, tcolor=RED)
    box(s, 330, 60, 230, 110, "Power module", ["measures voltage and", "current for the Pixhawk"], fill="#fff3e0",
        stroke=ORANGE)
    box(s, 330, 230, 230, 130, "Pixhawk 6C", ["flight controller", "ArduPilot firmware", "flies the drone"],
        fill="#e3f2fd", stroke=BLUE, tcolor=BLUE)
    box(s, 30, 230, 230, 130, "ESCs and motors", ["S550 frame", "speed set by the Pixhawk"], stroke=DARK)
    box(s, 330, 420, 230, 90, "GPS module", ["position, fix type, satellites"], stroke=DARK)
    box(s, 680, 230, 250, 170, "Raspberry Pi 5", ["companion computer", "reads, never flies:", "no arm, no mode change",
                                                  "lockr-drone service"], fill="#e8f5e9", stroke=GREEN, tcolor=GREEN)
    box(s, 680, 470, 250, 90, "Camera", ["640 × 480 · 30 fps", "looks down for ArUco"], stroke=DARK)
    box(s, 1010, 470, 200, 120, "MG996R servo", ["holds the parcel latch", "0° locked · 180° open"], stroke=PURPLE,
        tcolor=PURPLE)
    box(s, 1010, 230, 200, 130, "Buck converter", ["5 V 3 A", "servo power only"], fill="#fff3e0", stroke=ORANGE)
    box(s, 680, 40, 250, 110, "Backend", ["order-service via MQTT broker", "(TLS, every message signed)"],
        fill="#f1f5f9", stroke=BLUE)
    # power
    s.wire([(260, 115), (330, 115)], RED, 3.5, arrow=True)
    s.wire([(445, 170), (445, 230)], RED, 3, arrow=True)
    s.text(455, 205, "power + sense", 12, fill=RED)
    s.wire([(300, 115), (300, 200), (145, 200), (145, 230)], RED, 3.5, arrow=True)
    s.wire([(560, 100), (620, 100), (620, 20), (1110, 20), (1110, 230)], RED, 3, arrow=True)
    s.text(960, 14, "battery → buck", 12, fill=RED)
    # signals
    s.wire([(330, 300), (260, 300)], BLUE, 2.5, arrow=True)
    s.text(270, 292, "PWM", 12, fill=BLUE)
    s.wire([(445, 420), (445, 360)], BLUE, 2.5, arrow=True)
    s.wire([(560, 300), (680, 300)], C["usb"], 3, arrow=True)
    s.label(620, 288, "USB · MAVLink 2", C["usb"], 12)
    s.text(568, 330, "telemetry only", 12, fill=GREY)
    s.wire([(805, 470), (805, 400)], DARK, 2.5, arrow=True)
    s.text(815, 445, "frames", 12, fill=GREY)
    s.wire([(915, 400), (915, 440), (975, 440), (975, 520), (1010, 520)], PURPLE, 2.5, arrow=True)
    s.text(984, 436, "GPIO18 · PWM 50 Hz", 12, fill=PURPLE)
    s.wire([(1110, 360), (1110, 470)], ORANGE, 3, arrow=True)
    s.text(1120, 420, "5 V", 12, fill=ORANGE)
    s.wire([(1060, 360), (1060, 380), (930, 380)], DARK, 2.5)
    s.text(940, 372, "common GND", 12, fill=DARK)
    s.wire([(780, 230), (780, 150)], BLUE, 2.5, arrow=True)
    s.wire([(840, 150), (840, 230)], BLUE, 2.5, arrow=True)
    s.text(770, 196, "1 Hz telemetry,", 12, fill=BLUE, anchor="end")
    s.text(770, 212, "delivery events", 12, fill=BLUE, anchor="end")
    s.text(850, 196, "delivery", 12, fill=BLUE)
    s.text(850, 212, "commands", 12, fill=BLUE)
    s.legend(30, 560, [(RED, "battery power", 3.5), (ORANGE, "5 V servo supply", 3), (BLUE, "signals and data", 2.5),
                       (C["usb"], "USB (MAVLink)", 3)], title="Legend", w=280)
    s.save("iot_p_drone_block")


# ─────────────────────────── 1.2.14 flight stages from telemetry ───────────────────────────
def drone_stages():
    s = Svg(1240, 560)
    # pipeline
    blocks = [("Pixhawk 6C", "MAVLink messages", "#e3f2fd", BLUE), ("Pi 5", "1 message / s, HMAC-signed", "#e8f5e9", GREEN),
              ("order-service filter", "bad signature · clock skew > 120 s ·\ngroup older than 5 s → ignored", "#fff8e1", ORANGE),
              ("Stage rules", "move the mission forward only", "#f1f5f9", DARK)]
    x = 30
    for i, (t, sub, fill, col) in enumerate(blocks):
        w = 270
        s.rect(x, 30, w, 100, fill=fill, stroke=col, rx=8, sw=1.8)
        s.text(x + 14, 58, t, 15, weight="700")
        for k, ln in enumerate(sub.split("\n")):
            s.text(x + 14, 84 + k * 18, ln, 13)
        if i:
            s.wire([(x - 36, 80), (x - 2, 80)], col, 2.5, arrow=True)
        x += w + 38
    # stage chain
    stages = ["LAUNCHING", "DEPARTED", "EN_ROUTE", "APPROACHING", "ARRIVED", "READY_FOR_PICKUP"]
    conds = [["landedState IN_AIR,", "TAKEOFF or LANDING"], ["≥ 30 m from the", "sending cabinet"], ["≤ 150 m from the", "target cabinet"],
             ["ON_GROUND and ≤ 3 m,", "or camera sees the", "target ArUco marker"], ["parcel dropped and", "lid closed again",
                                                                                     "(Figure 1.2.17)"]]
    y, w, gap = 250, 152, 48
    xs = [30 + i * (w + gap) for i in range(len(stages))]
    for i, (st, x) in enumerate(zip(stages, xs)):
        last = i == len(stages) - 1
        s.rect(x, y, w + (14 if last else 0), 60, fill="#e8f5e9" if last else "#e3f2fd",
               stroke=GREEN if last else BLUE, rx=30, sw=2)
        s.text(x + (w + (14 if last else 0)) / 2, y + 36, st, 14 if not last else 13, "middle", "700")
        if i < len(conds):
            s.wire([(x + w, y + 30), (xs[i + 1], y + 30)], BLUE, 2.5, arrow=True)
            for k, ln in enumerate(conds[i]):
                s.text(x + w / 2 + (w + gap) / 2, y + 90 + k * 18, ln, 12.5, "middle")
    s.text(30, 210, "Flight stages of a drone mission (each rule needs a fresh message; a stage never moves back)", 15,
           weight="700")
    s.rect(30, 450, 1180, 90, fill=C["panel"], stroke=C["border"])
    s.lines(50, 478, ["The Pi only reads the autopilot. It never arms the motors or changes the flight mode; the only thing it sends",
                      "to the Pixhawk is a request for message rates. The operator can always confirm a stage by hand when the",
                      "signal is lost. Distances are business settings (defaults shown) and shrink on short routes."], 13.5)
    s.save("iot_p_drone_stages")


# ─────────────────────────── 1.2.15 drone delivery states ───────────────────────────
def drone_states():
    s = Svg(1240, 540)
    main = [("NO_TARGET", "no mission: send nothing"), ("SCANNING", "look for the marker ID\nof the target box"),
            ("STABILIZING", "same ID in ≥ 5 frames\nand ≥ 0.6 s"), ("REQUEST_SENT", "MARKER_DETECTED sent\n(max 3 tries, 15 s apart)"),
            ("VALIDATED", "backend checked drone,\nmission, stage, box"), ("LID_OPENING", "cabinet accepted\nthe lid command"),
            ("RELEASING", "LID_OPENED received:\nservo 180°, hold 5 s, 0°"), ("DROP_REPORTED", "DROP_PHASE_COMPLETED\nsent"),
            ("LID_CLOSING", "cabinet is closing\nthe lid"), ("COMPLETED", "DELIVERY_READY:\nparcel can be picked up")]
    w, h, gx = 205, 62, 33
    pos = []
    for i, (name, sub) in enumerate(main):
        row, col = divmod(i, 5)
        x = 30 + col * (w + gx) if row == 0 else 30 + (4 - col) * (w + gx)
        y = 40 + row * 190
        pos.append((x, y))
        last = name == "COMPLETED"
        s.rect(x, y, w, h, fill="#e8f5e9" if last else "#e3f2fd", stroke=GREEN if last else BLUE, rx=31, sw=2)
        s.text(x + w / 2, y + 38, name, 14, "middle", "700")
        for k, ln in enumerate(sub.split("\n")):
            s.text(x + w / 2, y + h + 22 + k * 17, ln, 12.5, "middle")
    for i in range(len(pos) - 1):
        (x1, y1), (x2, y2) = pos[i], pos[i + 1]
        if y1 == y2:
            if x2 > x1:
                s.wire([(x1 + w, y1 + h / 2), (x2, y2 + h / 2)], BLUE, 2.5, arrow=True)
            else:
                s.wire([(x1, y1 + h / 2), (x2 + w, y2 + h / 2)], BLUE, 2.5, arrow=True)
        else:
            s.wire([(x1 + w, y1 + h / 2), (x1 + w + 16, y1 + h / 2), (x1 + w + 16, y2 + h / 2), (x2 + w, y2 + h / 2)],
                   BLUE, 2.5, arrow=True)
    # failures
    fy = 420
    s.rect(30, fy, 560, 100, fill="#ffebee", stroke=RED, rx=8, sw=1.8)
    s.text(46, fy + 26, "FAILED → scan again after 5 s", 14, weight="700", fill=RED)
    s.lines(46, fy + 50, ["marker rejected, lid could not open, safety abort,", "or no answer within 120 s"], 13)
    s.rect(620, fy, 590, 100, fill="#ffebee", stroke=RED, rx=8, sw=1.8)
    s.text(636, fy + 26, "RELEASE_FAILED → stop, no automatic retry", 14, weight="700", fill=RED)
    s.lines(636, fy + 50, ["servo failed twice: PARCEL_RELEASE_FAILED; backend still closes the", "lid; parcel is on the drone, a drone technician takes over"], 13)
    s.save("iot_p_drone_states")


# ─────────────────────────── 1.2.16 drop sequence ───────────────────────────
def seq_drop():
    q = Seq("iot_p_seq_drop", 1240, [("Drone Pi 5", "camera + servo", GREEN), ("order-service", "delivery session", BLUE),
                                     ("Cabinet Pi 4", "lockr-controller", GREEN), ("Lid motor", "TB6600 + NEMA 17", PURPLE)],
                1500)
    q.msg(0, 1, "1. TARGET_REQUEST (start, reconnect, every 10 s)", "lockr/drone/delivery/events · signed")
    q.msg(1, 0, "2. DELIVERY_TARGET: mission, box, ArUco ID, dictionary", dashed=True)
    q.note(0, ["3. Camera sees the target ID", "≥ 5 frames and ≥ 0.6 s"])
    q.msg(0, 1, "4. MARKER_DETECTED (sessionId, distance)")
    q.note(1, ["5. Check: signature, clock skew ≤ 120 s, messageId not seen,", "right drone and mission, stage EN_ROUTE / APPROACHING /",
               "ARRIVED, marker = target box → stage ARRIVED"], width=520)
    q.msg(1, 2, "6. cabinet/{id}/command/open  lid: true, source DRONE_DELIVERY", "new commandId, expiresAt · QoS 1, not retained")
    q.msg(2, 1, "7. result ACCEPTED (MOVING)", dashed=True)
    q.msg(2, 3, "8. DIR + 7 200 PUL pulses ≈ 21 s (Figure 1.2.10)", color=PURPLE)
    q.msg(2, 1, "9. result SUCCESS, lidConfirmation = STEP_COUNT", dashed=True)
    q.msg(1, 0, "10. LID_OPENED + parcelRelease", dashed=True)
    q.note(0, ["11. Servo 180°, hold 5 s, back to 0°", "parcel falls into the box"])
    q.msg(0, 1, "12. DROP_PHASE_COMPLETED (releaseMethod SERVO)")
    q.msg(1, 2, "13. command close lid")
    q.msg(2, 3, "14. DIR reversed, same pulse profile", color=PURPLE)
    q.msg(2, 1, "15. result SUCCESS: lid closed", dashed=True)
    q.note(1, ["16. Stage READY_FOR_PICKUP, pickup code to the receiver"])
    q.msg(1, 0, "17. DELIVERY_READY → drone flies back to its station", dashed=True)
    q.frame("alt", "servo did not release (PARCEL_RELEASE_FAILED)",
            ["Backend still closes the lid for safety; the order does not become \"ready\"; a drone technician handles it."],
            30, 1210)
    q.save()


# Report figures are printed in grey (no colour); slides use their own colour copies.
MONO = {
    "#1565c0": "#374151", "#d32f2f": "#111111", "#2e7d32": "#4b5563", "#6a1b9a": "#3f3f46", "#ef6c00": "#8a8a8a",
    "#546e7a": "#6b7280", "#e3f2fd": "#f3f4f6", "#fffde7": "#fafafa", "#e8f5e9": "#f3f4f6", "#ffebee": "#f3f4f6",
    "#fff3e0": "#f5f5f5", "#fff8e1": "#fafafa", "#f3e5f5": "#f3f4f6", "#ede7f6": "#e5e7eb", "#eceff1": "#eeeeee",
    "#f1f5f9": "#f4f4f5", "#e2e8f0": "#e5e7eb", "#cbd5e1": "#d1d5db", "#f8fafc": "#fafafa",
}


def use_mono():
    import re
    hexes = re.compile(r"#[0-9a-fA-F]{6}\b")
    save = Svg.save

    def mono_save(self, name):
        self.p = [hexes.sub(lambda m: MONO.get(m.group(0).lower(), m.group(0)), part) for part in self.p]
        return save(self, name)

    Svg.save = mono_save


if __name__ == "__main__":
    import sys
    if "--color" not in sys.argv:
        use_mono()
    channel()
    lid()
    seq_open()
    seq_ble()
    drone_block()
    drone_stages()
    drone_states()
    seq_drop()
