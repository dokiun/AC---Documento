"""Draw P1 and P2 HVAC plans from the shared CAD-axis register."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
ROUTES = json.loads((ROOT / "datos" / "recorridos_ductos.json").read_text(encoding="utf-8"))
BLUE = "#1666c1"
GREEN = "#168a68"
MAGENTA = "#ad3d90"
ORANGE = "#d46a17"
INK = "#192e42"


def base(level):
    fig, ax = plt.subplots(figsize=(16, 9.4), facecolor="white")
    fig.subplots_adjust(left=0.025, right=0.985, top=0.805, bottom=0.045)
    if level == "p2":
        image = Image.open(ROOT / "img" / "planta_2_modulos.png").convert("RGB")
        ax.imshow(image, extent=(-3.14, 77.96, 37.36, -3.21), origin="upper", alpha=0.52)
        ax.set_xlim(-4, 79)
        ax.set_ylim(38, -7)
        subtitle = "PISO 2  ·  LABORATORIOS Y SALAS DE CÓMPUTO"
        legend = "AZUL  SUMINISTRO UTA-01     MAGENTA  RETORNO     VERDE  SUMINISTRO UTA-02     NARANJA  EXTRACCIÓN"
    else:
        image = Image.open(ROOT / "img" / "planta_1_areas.png").convert("RGB")
        ax.imshow(image, extent=(6.0, 69.51, 30.49, 1.59), origin="upper", alpha=0.53)
        ax.set_xlim(4, 71)
        ax.set_ylim(31, -3)
        subtitle = "PISO 1  ·  SALAS DE CÓMPUTO Y EXTRACCIÓN SANITARIA"
        legend = "VERDE  SUMINISTRO UTA-02     MAGENTA  RETORNO UTA-02     NARANJA  EXTRACCIÓN SANITARIA"
    ax.set_aspect("equal")
    ax.axis("off")
    fig.text(0.03, 0.955, "PLANTA DE CONDUCTOS Y RAMALES DE AIRE",
             color=INK, fontsize=27, fontweight="bold")
    fig.text(0.03, 0.90, subtitle, color=INK, fontsize=19, fontweight="bold")
    fig.text(0.03, 0.855, legend, color=INK, fontsize=12)
    return fig, ax


def plot_route(ax, route):
    points = route["puntos_m"]
    if len(points) < 2:
        return
    xs, ys = zip(*points)
    name = route["tramo"]
    color = route["color"]
    ax.plot(xs, ys, color=color, lw=2.6 if name.startswith(("S1", "R1", "S2", "R2")) else 1.7,
            ls="--" if name.startswith(("R1", "R2")) else "-",
            solid_capstyle="round", dash_capstyle="round", zorder=5)
    if name.startswith("S-P2-L"):
        ax.plot(xs[-1], ys[-1], "o", ms=5, mfc="white", mec=color, mew=1.4, zorder=7)


def shaft(ax, x, y, name):
    ax.add_patch(Rectangle((x - .65, y - .42), 1.3, .84,
                           facecolor="white", edgecolor=INK, lw=1.2, zorder=9))
    ax.text(x, y + .95, name, ha="center", va="top", color=INK,
            fontsize=9, fontweight="bold", zorder=10)


def render_p2():
    fig, ax = base("p2")
    # Both S1 and R1 cross the middle of the open gallery on a proposed support.
    ax.add_patch(Rectangle((36.7, 10), 4.1, 14, facecolor="#dce5ed",
                           edgecolor="#8294a5", lw=.9, hatch="///",
                           alpha=.18, zorder=2))
    for route in ROUTES:
        if route["plano"] == "ductos_p2":
            plot_route(ax, route)
    # The central crossing joins the full north and south distribution trunks.
    for x, y, color in ((27, 2, BLUE), (37.8, 31.6, BLUE),
                        (39.8, 7.7, MAGENTA), (39.8, 25.4, MAGENTA)):
        ax.plot(x, y, "o", ms=6.5, mfc="white", mec=color, mew=2.0, zorder=8)
    for x in (34.06, 41.62):
        ax.plot(x, 3.7, "o", ms=6, mfc="white", mec=GREEN, mew=1.6, zorder=8)
        ax.plot(x, 5.1, "o", ms=6, mfc="white", mec=MAGENTA, mew=1.6, zorder=8)
    for x, title, flow, color in ((27, "UTA-01", "9564 L/s", BLUE),
                                  (36, "UTA-02", "2898 L/s", GREEN)):
        ax.add_patch(Rectangle((x - 3, -6), 6, 2.6,
                               facecolor="white", edgecolor=color, lw=1.8, zorder=8))
        ax.text(x, -4.7, f"{title}\n{flow}", color=color, fontsize=9,
                fontweight="bold", ha="center", va="center", zorder=9)
    ax.plot((27, 27), (-3.4, -2.2), color=BLUE, lw=2.6, zorder=7)
    ax.plot((36, 32.5, 32.5), (-3.4, -3.4, -2.2), color=GREEN, lw=2.6, zorder=7)
    shaft(ax, 28.8, 10, "B1")
    shaft(ax, 47, 10, "B2")
    out = ROOT / "img" / "ductos_p2.png"
    fig.savefig(out, dpi=180, facecolor="white")
    plt.close(fig)
    print(out)


def render_p1():
    fig, ax = base("p1")
    for route in ROUTES:
        if route["plano"] == "ductos_p1":
            plot_route(ax, route)
    # Supply/return connections stay separate at both vertical shafts.
    for x, y, color in ((19.84, 6.2, GREEN), (19.84, 7.6, MAGENTA),
                        (55.84, 6.2, GREEN), (55.84, 7.6, MAGENTA),
                        (10.84, 5, ORANGE), (64.84, 5, ORANGE)):
        ax.plot(x, y, "o", ms=6.5, mfc="white", mec=color, mew=1.8, zorder=8)
    shaft(ax, 29.1, 10, "B1")
    shaft(ax, 47.3, 10, "B2")
    out = ROOT / "img" / "ductos_p1.png"
    fig.savefig(out, dpi=180, facecolor="white")
    plt.close(fig)
    print(out)


if __name__ == "__main__":
    render_p2()
    render_p1()
