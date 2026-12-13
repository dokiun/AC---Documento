"""Planta esquematica de terminales y ramales para el informe HVAC."""

from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Circle, Rectangle


OUT = Path(__file__).resolve().parents[1] / "img" / "terminales_rejillas_tipicos.png"
W, H = 10.70, 7.44
INK = "#19232c"
FURN = "#a0a9b1"
SUP = "#006eb6"
RET = "#a23890"
EXH = "#c86b1b"


def seg(ax, a, b, color, width=3.0, dash=None):
    line, = ax.plot((a[0], b[0]), (a[1], b[1]), color=color,
                    lw=width, solid_capstyle="butt", zorder=5)
    if dash:
        line.set_dashes(dash)


def duct(ax, a, b, color, size=0.22):
    """Draw a rectangular duct in plan, with two visible edges and centerline."""
    x1, y1 = a
    x2, y2 = b
    if y1 == y2:
        seg(ax, (x1, y1-size/2), (x2, y2-size/2), color, 2.0)
        seg(ax, (x1, y1+size/2), (x2, y2+size/2), color, 2.0)
    else:
        seg(ax, (x1-size/2, y1), (x2-size/2, y2), color, 2.0)
        seg(ax, (x1+size/2, y1), (x2+size/2, y2), color, 2.0)
    seg(ax, a, b, color, 0.8, [5, 4])


def label(ax, x, y, value, color=INK, size=8, **kw):
    ax.text(x, y, value, color=color, fontsize=size, family="DejaVu Sans",
            ha="center", va="center", zorder=10, **kw)


def room(ax, title):
    ax.set_aspect("equal")
    ax.set_xlim(-0.8, 11.1)
    ax.set_ylim(-1.1, 8.55)
    ax.axis("off")
    ax.set_title(title, loc="left", fontsize=13, fontweight="bold", color=INK, pad=6)

    # Walls: two parallel outlines, facade glazing, and gallery door swing.
    for inset, lw in ((0, 2.5), (0.13, 0.8)):
        seg(ax, (inset, inset), (4.77, inset), INK, lw)
        seg(ax, (5.73, inset), (W-inset, inset), INK, lw)
        seg(ax, (inset, inset), (inset, H-inset), INK, lw)
        seg(ax, (W-inset, inset), (W-inset, H-inset), INK, lw)
        seg(ax, (inset, H-inset), (W-inset, H-inset), INK, lw)
    seg(ax, (4.77, 0), (4.77, 0.96), INK, 1.1)
    ax.add_patch(Arc((4.77, 0), 1.92, 1.92, theta1=0, theta2=90,
                     ec=FURN, lw=0.8, zorder=2))
    seg(ax, (0.8, 7.18), (9.9, 7.18), "#3989b6", 1.0)
    seg(ax, (0.8, 7.32), (9.9, 7.32), "#3989b6", 1.0)
    for xx in (0.8, 3.7, 7.0, 9.9):
        seg(ax, (xx, 7.16), (xx, 7.35), INK, 0.8)
    label(ax, 5.35, 7.75, "FACHADA EXTERIOR / VENTANAS", size=12)
    label(ax, 5.25, -0.63, "ACCESO DESDE GALERÍA", size=12)
    # Compact overall dimensions, intended as reference rather than shop drawing.
    seg(ax, (0, -0.33), (W, -0.33), FURN, 0.7)
    label(ax, 8.7, -0.32, "10.70 m", size=12, bbox={"facecolor": "white", "edgecolor": "none", "pad": 1})
    seg(ax, (-0.35, 0), (-0.35, H), FURN, 0.7)
    label(ax, -0.34, 3.72, "7.44 m", size=12, rotation=90,
          bbox={"facecolor": "white", "edgecolor": "none", "pad": 1})


def bench(ax, x, y):
    ax.add_patch(Rectangle((x, y), 2.1, 0.63, fill=False, ec=FURN, lw=0.8, zorder=1))
    seg(ax, (x+0.12, y+0.31), (x+1.98, y+0.31), FURN, 0.5)
    for cx in (x+0.45, x+1.65):
        ax.add_patch(Circle((cx, y-0.32), 0.15, fill=False, ec=FURN, lw=0.75, zorder=1))


def workstation(ax, x, y):
    # Monitor faces the teaching board on the west wall.
    ax.add_patch(Rectangle((x, y), 0.96, 0.60, fill=False, ec=FURN, lw=0.75, zorder=1))
    ax.add_patch(Rectangle((x+0.13, y+0.13), 0.17, 0.34, fill=False,
                           ec=FURN, lw=0.7, zorder=1))
    seg(ax, (x+0.31, y+0.30), (x+0.45, y+0.30), FURN, 0.65)
    ax.add_patch(Circle((x+1.12, y+0.30), 0.13, fill=False,
                        ec=FURN, lw=0.7, zorder=1))


def computer_furniture(ax):
    # Twenty-four student stations plus the instructor station (25 occupants).
    for y in (1.15, 2.55, 3.95, 5.35):
        for x in (2.00, 3.37, 4.74, 6.11, 7.48, 8.85):
            workstation(ax, x, y)
    ax.add_patch(Rectangle((0.19, 2.72), 0.18, 2.65,
                           fill=False, ec=INK, lw=1.3, zorder=1))
    label(ax, 1.05, 6.91, "TABLERO", INK, 11)
    ax.add_patch(Rectangle((0.79, 5.78), 1.08, 0.62,
                           fill=False, ec=FURN, lw=0.85, zorder=1))
    ax.add_patch(Rectangle((0.97, 5.94), 0.22, 0.28,
                           fill=False, ec=FURN, lw=0.7, zorder=1))
    ax.add_patch(Circle((1.45, 6.59), 0.16, fill=False,
                        ec=FURN, lw=0.7, zorder=1))


def supply(ax, x, y, n):
    ax.add_patch(Rectangle((x-0.27, y-0.27), 0.54, 0.54, ec=SUP,
                           fc="white", lw=1.7, zorder=8))
    for off in (-0.15, 0, 0.15):
        seg(ax, (x-0.18, y+off), (x+0.18, y+off), SUP, 0.65)
    label(ax, x, y, "D", SUP, 12, fontweight="bold")


def grille(ax, x, y, n, color, prefix):
    ax.add_patch(Rectangle((x-0.30, y-0.24), 0.60, 0.48, ec=color,
                           fc="white", lw=1.6, zorder=8))
    for k in (-0.12, 0, 0.12):
        seg(ax, (x-0.23, y+k), (x+0.23, y+k), color, 0.65)
    label(ax, x, y, "E" if prefix == "E" else "R", color, 12, fontweight="bold")


def network(ax, lab):
    # Supply trunk S and takeoffs to the four ceiling diffusers.
    duct(ax, (-0.05, 3.72), (9.80, 3.72), SUP, 0.26)
    for x in (2.65, 8.05):
        duct(ax, (x, 2.05), (x, 5.50), SUP, 0.18)
    for i, (x, y) in enumerate(((2.65, 5.50), (8.05, 5.50),
                                (2.65, 2.05), (8.05, 2.05)), 1):
        supply(ax, x, y, i)
    # Separate return duct: grilles feed a common return branch near the gallery.
    duct(ax, (-0.05, 0.92), (7.55, 0.92), RET, 0.23)
    for x in (3.15, 7.55):
        duct(ax, (x, 0.92), (x, 1.40), RET, 0.16)
    for i, x in enumerate((3.15, 7.55), 1):
        grille(ax, x, 1.40, i, RET, "RG")
    if lab:
        # Extraction goes to an independent collector, never to the return.
        duct(ax, (5.35, 6.68), (5.35, 7.48), EXH, 0.18)
        grille(ax, 5.35, 6.68, 1, EXH, "E")


fig, axs = plt.subplots(1, 2, figsize=(16, 8.5), facecolor="white")
fig.subplots_adjust(left=0.045, right=0.98, top=0.88, bottom=0.15, wspace=0.075)
for ax, title, lab in ((axs[0], "LABORATORIO DOCENTE · P2", True),
                       (axs[1], "SALA DE CÓMPUTO · P1/P2", False)):
    room(ax, title)
    if lab:
        for x, y in ((1.45, 2.68), (6.30, 2.68),
                     (1.45, 4.50), (6.30, 4.50)):
            bench(ax, x, y)
        ax.add_patch(Rectangle((9.45, 4.50), 0.58, 0.72, fill=False,
                               ec=FURN, lw=0.75, zorder=1))
        label(ax, 9.72, 5.45, "EQ", FURN, 6)
    else:
        computer_furniture(ax)
    network(ax, lab)

fig.suptitle("PLANTA DE TERMINALES Y RAMALES DE AIRE", x=0.045, y=0.96,
             ha="left", fontsize=19, fontweight="bold", color=INK)
fig.text(0.045, 0.82, "AZUL  SUMINISTRO   |   MAGENTA  RETORNO   |   NARANJA  EXTRACCIÓN",
         fontsize=10, color=INK, family="DejaVu Sans")
fig.savefig(OUT, dpi=220, facecolor="white")
plt.close(fig)
print(OUT)

# Full-width sheets keep symbols and duct lines readable in the report.
for name, title, lab in (("laboratorio", "LABORATORIO DOCENTE · P2", True),
                         ("computo", "SALA DE CÓMPUTO · P1/P2", False)):
    sheet, ax = plt.subplots(figsize=(11, 8.7), facecolor="white")
    sheet.subplots_adjust(left=0.06, right=0.96, top=0.77, bottom=0.08)
    room(ax, "")
    if lab:
        for x, y in ((1.45, 2.68), (6.30, 2.68),
                     (1.45, 4.50), (6.30, 4.50)):
            bench(ax, x, y)
        ax.add_patch(Rectangle((9.45, 4.50), 0.58, 0.72, fill=False,
                               ec=FURN, lw=0.75, zorder=1))
        label(ax, 9.72, 5.45, "EQ", FURN, 6)
    else:
        computer_furniture(ax)
    network(ax, lab)
    sheet.suptitle("PLANTA DE TERMINALES Y RAMALES DE AIRE", x=0.06, y=0.95,
                   ha="left", fontsize=22, fontweight="bold", color=INK)
    sheet.text(0.06, 0.89, title, fontsize=18, fontweight="bold", color=INK)
    system = "1" if lab else "2"
    sheet.text(0.06, 0.845,
               f"S{system}  SUMINISTRO  ·  4 DIFUSORES     R{system}  RETORNO  ·  2 REJILLAS",
               fontsize=14, color=INK)
    if lab:
        sheet.text(0.06, 0.813, "EX  EXTRACCIÓN INDEPENDIENTE  ·  1 TOMA",
                   fontsize=14, color=INK)
    target = OUT.parent / f"terminales_rejillas_{name}.png"
    sheet.savefig(target, dpi=220, facecolor="white")
    plt.close(sheet)
    print(target)
