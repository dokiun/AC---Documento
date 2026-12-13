"""Keep the P2 air-route figure, coordinate register and CAD axes aligned."""

import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
ROUTES = ROOT / "datos" / "recorridos_ductos.json"
data = json.loads(ROUTES.read_text(encoding="utf-8"))
by_name = {r["tramo"]: r for r in data}

# The long west-side detour is replaced by a proposed service crossing at
# the central opening.  Axes are local metres and remain conceptual.
updates = {
    "S1-S-perimetral": ("S1-S-central", [(27, -2.2), (37.8, -2.2), (37.8, 31.6)]),
    "R1-S-perimetral": ("R1-S-central", [(24.5, -3.7), (39.8, -3.7), (39.8, 25.4)]),
    "R1-N-conexion": ("R1-N-conexion", [(3.7, 7.7), (39.8, 7.7), (39.8, -3.7), (24.5, -3.7)]),
    "S2-P2": ("S2-P2", [(32.5, -2.2), (32.5, 3.7), (42, 3.7)]),
    "R2-P2": ("R2-P2", [(34.5, -2.2), (34.5, 5.1), (43, 5.1)]),
    "S2-B1": ("S2-B1", [(32.5, 3.7), (28.8, 3.7), (28.8, 10)]),
    "R2-B1": ("R2-B1", [(43, 5.1), (29.4, 5.1), (29.4, 10)]),
    "S2-B2": ("S2-B2", [(32.5, 3.7), (47, 3.7), (47, 10)]),
    "R2-B2": ("R2-B2", [(43, 5.1), (47.6, 5.1), (47.6, 10)]),
}

for old, (new, points) in updates.items():
    route = by_name[old if old in by_name else new]
    route["tramo"] = new
    route["puntos_m"] = points

if "S1-S-troncal" not in by_name:
    data.append({"plano": "ductos_p2", "tramo": "S1-S-troncal",
                 "color": "#1666c1", "puntos_m": [(3.7, 31.6), (72, 31.6)]})

# Shared P2 drawing and coordinate CSV use the same routes.
for route in data:
    points = route["puntos_m"]
    route["longitud_horizontal_m"] = round(sum(abs(x2 - x1) + abs(y2 - y1)
        for (x1, y1), (x2, y2) in zip(points, points[1:])), 2)
ROUTES.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

with (ROOT / "datos" / "recorridos_ductos.csv").open("w", newline="", encoding="utf-8-sig") as file:
    writer = csv.writer(file)
    writer.writerow(("plano", "tramo", "longitud_horizontal_m", "coordenadas_locales_m"))
    for route in data:
        writer.writerow((route["plano"], route["tramo"], route["longitud_horizontal_m"], repr(route["puntos_m"])))

lines = ["0", "SECTION", "2", "ENTITIES"]
for route in data:
    layer = route["plano"] + "_" + route["tramo"].split("-")[0]
    for (x1, y1), (x2, y2) in zip(route["puntos_m"], route["puntos_m"][1:]):
        lines += ["0", "LINE", "8", layer, "10", str(x1), "20", str(-y1),
                  "30", "0", "11", str(x2), "21", str(-y2), "31", "0"]
lines += ["0", "ENDSEC", "0", "EOF"]
(ROOT / "datos" / "recorrido_ductos.dxf").write_text("\n".join(lines) + "\n", encoding="ascii")

# Plot over the same architectural source, faded for line-work clarity.
plan = Image.open(ROOT / "img" / "planta_2_modulos.png").convert("RGB")
fig, ax = plt.subplots(figsize=(16, 9.4), facecolor="white")
fig.subplots_adjust(left=0.025, right=0.985, top=0.87, bottom=0.12)
ax.imshow(plan, extent=(-3.14, 77.96, 37.36, -3.21), origin="upper", alpha=0.55)
ax.add_patch(Rectangle((35.2, 10.0), 5.2, 14.0, facecolor="#d8e4ee",
                       edgecolor="#687988", lw=1.0, hatch="///", alpha=0.26, zorder=2))
ax.text(49, 18, "CRUCE TÉCNICO CENTRAL\nSOPORTES PROPUESTOS", ha="center",
        va="center", fontsize=9, color="#21394f", fontweight="bold", zorder=4,
        bbox=dict(facecolor="white", edgecolor="none", alpha=0.82, pad=3))

for route in data:
    if route["plano"] != "ductos_p2":
        continue
    name = route["tramo"]
    color = route["color"]
    points = route["puntos_m"]
    if len(points) < 2:
        continue
    xs, ys = zip(*points)
    dash = "--" if name.startswith(("R1", "R2", "R-P2")) else "-"
    lw = 2.8 if name.startswith(("S1", "R1", "S2", "R2")) else 1.6
    ax.plot(xs, ys, ls=dash, lw=lw, color=color, zorder=5,
            solid_capstyle="round", dash_capstyle="round")
    if name.startswith(("S-P2", "R-P2", "E-P2")):
        ax.plot(xs[-1], ys[-1], marker="o", ms=5, mfc="white", mec=color,
                mew=1.4, zorder=6)

for x, name, flow, color in ((27, "UTA-01", "9564 L/s", "#1666c1"),
                             (36, "UTA-02", "2898 L/s", "#168a68")):
    ax.add_patch(Rectangle((x-3.0, -6.0), 6.0, 2.6, facecolor="white",
                           edgecolor=color, lw=2, zorder=8))
    ax.text(x, -4.7, f"{name}\n{flow}", ha="center", va="center", fontsize=8,
            color=color, fontweight="bold", zorder=9)
ax.plot((27, 27), (-3.4, -2.2), color="#1666c1", lw=2.8, zorder=7)
ax.plot((36, 32.5, 32.5), (-3.4, -3.4, -2.2), color="#168a68", lw=2.8, zorder=7)
for x, label in ((28.8, "B1 a P1"), (47, "B2 a P1")):
    ax.add_patch(Rectangle((x - 0.7, 9.55), 1.4, 0.9, facecolor="white",
                           edgecolor="#21394f", lw=1.3, zorder=8))
    ax.text(x, 11.1, label, ha="center", va="top", fontsize=7,
            fontweight="bold", color="#21394f", zorder=8)

ax.set_xlim(-4.0, 79.0)
ax.set_ylim(38.0, -7.0)
ax.axis("off")
fig.text(0.03, 0.955, "P2 | Recorrido de distribución de aire corregido",
         fontsize=20, fontweight="bold", color="#1b354d")
fig.text(0.03, 0.92, "Troncales de laboratorios por cruce central; cómputo sobre el eje de las salas.",
         fontsize=10, color="#425a6d")
fig.text(0.04, 0.075,
         "Azul: suministro UTA-01    Magenta: retorno por ducto    Verde: suministro UTA-02    Naranja: extracción independiente",
         fontsize=10, color="#1b354d")
fig.text(0.04, 0.045,
         "El cruce central es una estructura de soporte propuesta, no un paso existente en el DWG. Ejes conceptuales; cotas y apoyos sujetos a coordinación.",
         fontsize=8, color="#526578")
out = ROOT / "img" / "ductos_p2.png"
fig.savefig(out, dpi=190, facecolor="white")
plt.close(fig)
print(out)

# Final sheets use the same visual language in both floors.
from dibujar_plantas_ductos import render_p2, render_p1
render_p2()
render_p1()
