"""Draws fig1-architecture.png (fixed layout) and crops the white margin of the Mermaid figures.  Needs matplotlib, pillow.

    python draw_fig1.py [en|vi]        vi writes to figures/vi
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parent
LANG = sys.argv[1] if len(sys.argv) > 1 else "en"
OUT = HERE / "vi" if LANG == "vi" else HERE
LINE = "#374151"
VI = {
    "Smart locker (CAB-TU01)": "Tủ thông minh (CAB-TU01)", "Raspberry Pi 5\ndrone gateway": "Raspberry Pi 5\ncổng của drone",
    "MG996R servo\nparcel latch": "Servo MG996R\nchốt giữ kiện", "Pi camera\n(ArUco)": "Camera Pi\n(ArUco)",
    "Raspberry Pi 5\ncabinet controller": "Raspberry Pi 5\nđiều khiển tủ", "8-channel relay\n7 electric locks": "Relay 8 kênh\n7 khoá điện",
    "TB6600 + Nema 17\n2 sliding lids": "TB6600 + Nema 17\n2 nắp trượt", "step and direction pulses": "xung bước và chiều",
    "MQTT broker\nQoS 0 and 1": "Broker MQTT\nQoS 0 và 1", "commands,\nsigned (C2)": "lệnh,\ncó chữ ký (C2)",
    "telemetry QoS 0, events QoS 1,\nsigned (C3)": "telemetry QoS 0, sự kiện QoS 1,\ncó chữ ký (C3)",
    "results QoS 1": "kết quả QoS 1", "Cloud (Azure VM, Docker)": "Đám mây (Azure VM, Docker)",
    "Nginx + API gateway\n(JWT, roles)": "Nginx + API gateway\n(JWT, vai trò)",
    "10 Spring Boot services\norder, iot, payment, locker …": "10 dịch vụ Spring Boot\norder, iot, payment, locker …",
    "PostgreSQL\n1 DB / service": "PostgreSQL\n1 CSDL mỗi\ndịch vụ", "RabbitMQ\nevents": "RabbitMQ\nsự kiện", "Clients": "Phía dùng",
    "Mobile app\n(Flutter)": "App di động\n(Flutter)", "Admin web\n(React)": "Web quản trị\n(React)",
    "SePay\nbank webhook": "SePay\nwebhook\nngân hàng",
    "PIN over HTTPS (C5)": "PIN qua HTTPS (C5)",
    "Bluetooth LE, Ed25519 single-use token (C5)": "Bluetooth LE, token Ed25519 dùng một lần (C5)",
}


def tr(text):
    return VI.get(text, text) if LANG == "vi" else text


plt.rcParams["font.family"] = "Arial"
fig, ax = plt.subplots(figsize=(11.2, 6.5))
ax.set_xlim(0, 112)
ax.set_ylim(0, 65)
ax.axis("off")


def group(x, y, w, h, title):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1", fc="#f7f8fa", ec="#6b7280", lw=1.1))
    ax.text(x + w / 2, y + h - 1.9, tr(title), ha="center", va="center", fontsize=10, fontweight="bold", color="#191919")


def box(x, y, w, h, text, fc="white"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.6", fc=fc, ec=LINE, lw=1))
    ax.text(x + w / 2, y + h / 2, tr(text), ha="center", va="center", fontsize=8.0, color="#191919", linespacing=1.2)


def label(x, y, text, ha="center"):
    ax.text(x, y, tr(text), fontsize=8, color=LINE, ha=ha, va="center", linespacing=1.15, bbox=dict(fc="white", ec="none", pad=1.0))


def arrow(a, b, both=False, rad=0.0):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="<|-|>" if both else "-|>", mutation_scale=10, lw=1.1, color=LINE,
                                 connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0))


group(1, 37, 35, 27, "Drone (DRONE-S550-07)")
box(3, 51, 12, 7, "Pixhawk 6C\nArduPilot")
box(3, 39.5, 12, 7, "Pi camera\n(ArUco)")
box(22, 47, 12.5, 8, "Raspberry Pi 5\ndrone gateway")
box(22, 38.4, 12.5, 5.6, "MG996R servo\nparcel latch")
arrow((15, 54.5), (22, 52))
ax.text(18.7, 55.4, "MAVLink", fontsize=8, color=LINE, ha="center")
arrow((15, 43.5), (22, 48.8))
arrow((28.2, 47), (28.2, 44))

group(1, 4, 35, 27, "Smart locker (CAB-TU01)")
box(22, 17, 12.5, 8, "Raspberry Pi 5\ncabinet controller")
box(3, 20, 12, 6, "8-channel relay\n7 electric locks")
box(2.2, 10.6, 13.4, 6, "TB6600 + Nema 17\n2 sliding lids")
box(22, 6, 12.5, 6.6, "Kiosk 7 inch\n(React)")
arrow((22, 23), (15, 23))
ax.text(18.5, 24.0, "GPIO", fontsize=8, color=LINE, ha="center")
arrow((22, 18.2), (15.6, 14.4))
ax.text(9, 8.7, tr("step and direction pulses"), fontsize=7.4, color=LINE, ha="center")
arrow((28.2, 12.6), (28.2, 17), both=True)

box(45, 30, 12.4, 8.6, "MQTT broker\nQoS 0 and 1", fc="#eef2ff")
arrow((34.5, 52), (52, 38.6))
label(47.5, 54.6, "telemetry QoS 0, events QoS 1,\nsigned (C3)")
arrow((46, 38.6), (34.5, 48.2))
label(36.8, 41.2, "commands,\nsigned (C2)", ha="left")
arrow((45.5, 30), (34.5, 23.4))
label(36.7, 33.4, "commandId,\nexpiresAt\n(C1)", ha="left")
arrow((34.5, 18.8), (53, 30))
label(46.2, 21.8, "results QoS 1", ha="left")

group(63, 10, 27, 48, "Cloud (Azure VM, Docker)")
box(65, 46.4, 23, 7, "Nginx + API gateway\n(JWT, roles)")
box(65, 33.5, 23, 8, "10 Spring Boot services\norder, iot, payment, locker …")
box(65, 22.5, 10.5, 7, "PostgreSQL\n1 DB / service")
box(77.5, 22.5, 10.5, 7, "RabbitMQ\nevents")
box(65, 12.5, 23, 6, "notification-service (STOMP)")
arrow((76.5, 46.4), (76.5, 41.5))
arrow((70.2, 33.5), (70.2, 29.5))
arrow((82.7, 33.5), (82.7, 29.5), both=True)
arrow((82.7, 22.5), (82.7, 18.5))
arrow((57, 36), (65, 37.2), both=True)

group(97, 10, 14, 34, "Clients")
box(98.3, 29, 11.4, 8, "Mobile app\n(Flutter)")
box(98.3, 14, 11.4, 8, "Admin web\n(React)")
box(98.3, 47.6, 11.4, 8, "SePay\nbank webhook", fc="#fff7ed")
arrow((98.3, 51.6), (88, 50.8))
label(93.6, 54.4, "HTTPS,\nAPI key (C4)")
arrow((98.3, 35), (88, 47.8))
label(94.4, 43.0, "HTTPS")
arrow((88, 16.6), (98.3, 18))
arrow((88, 14.6), (98.3, 30.4), rad=0.12)
label(93.0, 18.9, "wss")

ax.plot([34.5, 60.5, 60.5, 64], [8, 8, 49, 49], color=LINE, lw=1.1)
arrow((63.4, 49), (65, 49))
label(47.5, 8, "PIN over HTTPS (C5)")

dash = dict(color=LINE, lw=1.1, ls=(0, (4, 3)))
ax.plot([109.7, 110.4, 110.4, 18.9, 18.9, 21], [31, 31, 1.8, 1.8, 20.4, 20.4], **dash)
arrow((20.6, 20.4), (22, 20.4))
label(66, 1.8, "Bluetooth LE, Ed25519 single-use token (C5)")
fig.savefig(OUT / "fig1-architecture.png", dpi=230, bbox_inches="tight", facecolor="white")


def crop(path, pad=14):
    im = Image.open(path).convert("RGB")
    area = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox()
    if area:
        l, t, r, b = area
        im.crop((max(0, l - pad), max(0, t - pad), min(im.width, r + pad), min(im.height, b + pad))).save(path)


for p in OUT.glob("fig[2-5]-*.png"):
    crop(p)
print("figures ready")
