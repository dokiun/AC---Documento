"""Rotula los tramos de la memoria de cálculo sobre las plantas de ductos."""

import ast
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from PIL import Image

from dibujar_plantas_ductos import ROOT, ROUTES, plot_route, shaft, BLUE, GREEN, MAGENTA, ORANGE


with (ROOT / "datos" / "ductos_tramos.csv").open(encoding="utf-8-sig", newline="") as archivo:
    TRAMOS = list(csv.DictReader(archivo))


def punto_medio(puntos):
    distancias = [abs(b[0] - a[0]) + abs(b[1] - a[1]) for a, b in zip(puntos, puntos[1:])]
    mitad = sum(distancias) / 2
    for (x1, y1), (x2, y2), longitud in zip(puntos, puntos[1:], distancias):
        if mitad <= longitud and longitud:
            t = mitad / longitud
            return x1 + t * (x2 - x1), y1 + t * (y2 - y1)
        mitad -= longitud
    return puntos[0]


def etiqueta(ax, x, y, texto, color, tam=8):
    ax.text(x, y, texto, ha="center", va="center", fontsize=tam,
            color=color, weight="bold", zorder=22,
            bbox=dict(boxstyle="round,pad=0.18", facecolor="white",
                      edgecolor=color, linewidth=0.7, alpha=0.96))


def planta_p2(grupo, limites, tamano, archivo):
    fig, ax = plt.subplots(figsize=tamano, facecolor="white")
    fig.subplots_adjust(left=0.015, right=0.985, top=0.985, bottom=0.015)
    imagen = Image.open(ROOT / "img" / "planta_2_modulos.png").convert("RGB")
    ax.imshow(imagen, extent=(-3.14, 77.96, 37.36, -3.21), origin="upper", alpha=0.48)
    ax.set_xlim(limites[0], limites[1])
    ax.set_ylim(limites[2], limites[3])
    ax.set_aspect("equal")
    ax.axis("off")
    for ruta in ROUTES:
        if ruta["plano"] == "ductos_p2":
            plot_route(ax, ruta)
    colores = {"S1": BLUE, "R1": MAGENTA, "S2": GREEN, "R2": MAGENTA,
               "EX-LN": ORANGE, "EX-LS": ORANGE}
    for tramo in TRAMOS:
        red = tramo["red"]
        if red not in colores:
            continue
        puntos = ast.literal_eval(tramo["puntos_planta_m"])
        if len(puntos) < 2 or tramo["terminal"] == "True":
            continue  # Las conexiones finales se identifican con el nombre del recinto.
        if float(tramo["L_horizontal_m"]) < 0.05:
            continue  # La cabecera sin desarrollo horizontal consta en la tabla.
        x, y = punto_medio(puntos)
        if grupo == "norte" and (red in ("S2", "R2") or not -7 < y < 13):
            continue
        if grupo == "sur" and (red in ("S2", "R2") or not 20 < y < 38):
            continue
        if grupo == "computo" and red not in ("S2", "R2"):
            continue
        color = colores[red]
        for x, y in (puntos[0], puntos[-1]):
            ax.add_patch(Circle((x, y), 0.20, facecolor="white", edgecolor=color,
                                linewidth=1.2, zorder=15))
        x, y = punto_medio(puntos)
        if red == "S1":
            dy = -1.14 if y < 15 else 1.18
        elif red == "R1":
            dy = 1.02 if y < 15 else -1.02
        elif red.startswith("EX"):
            dy = 1.35 if y < 15 else -1.35
        elif red == "S2":
            dy = -0.85
        else:
            dy = 0.88
        if tramo["tramo"] in ("S1-00", "R1-00", "S2-00", "R2-00"):
            dy = -1.2
        if grupo == "sur" and tramo["tramo"] == "S1-S0":
            x, y, dy = 36.4, 21.5, 0
        if grupo == "sur" and tramo["tramo"] == "R1-S0":
            x, y, dy = 41.6, 21.5, 0
        if grupo == "computo" and tramo["tramo"] == "R2-00":
            x, y, dy = 43.0, -1.5, 0
        etiqueta(ax, x, y + dy, tramo["tramo"], color, tam=9)
    if grupo != "sur":
        for x, nombre, flujo, color in ((27, "UTA-01", "9564 L/s", BLUE),
                                        (36, "UTA-02", "2898 L/s", GREEN)):
            etiqueta(ax, x, -4.65, nombre + "\n" + flujo, color, tam=9)
        shaft(ax, 28.8, 10, "B1")
        shaft(ax, 47, 10, "B2")
    fig.savefig(ROOT / "img" / archivo, dpi=240, facecolor="white")
    plt.close(fig)


def planta_p1():
    fig, ax = plt.subplots(figsize=(16, 4.5), facecolor="white")
    fig.subplots_adjust(left=0.015, right=0.985, top=0.985, bottom=0.015)
    imagen = Image.open(ROOT / "img" / "planta_1_areas.png").convert("RGB")
    ax.imshow(imagen, extent=(6.0, 69.51, 30.49, 1.59), origin="upper", alpha=0.50)
    ax.set_xlim(4, 71)
    ax.set_ylim(14, -3)
    ax.set_aspect("equal")
    ax.axis("off")
    for ruta in ROUTES:
        if ruta["plano"] == "ductos_p1":
            plot_route(ax, ruta)
    for x, y, texto, color in (
        (23.8, 5.1, "S2 / P1-C1", GREEN),
        (24.0, 8.8, "R2 / P1-C1", MAGENTA),
        (52.0, 5.1, "S2 / P1-C2", GREEN),
        (52.0, 8.8, "R2 / P1-C2", MAGENTA),
        (10.84, -0.25, "EX-S1-01", ORANGE),
        (64.84, -0.25, "EX-S2-01", ORANGE),
    ):
        etiqueta(ax, x, y, texto, color, tam=8.5)
    for x, y, color in ((19.84, 6.2, GREEN), (19.84, 7.6, MAGENTA),
                        (55.84, 6.2, GREEN), (55.84, 7.6, MAGENTA),
                        (10.84, 5, ORANGE), (64.84, 5, ORANGE)):
        ax.add_patch(Circle((x, y), 0.22, facecolor="white", edgecolor=color,
                            linewidth=1.4, zorder=15))
    shaft(ax, 29.1, 10, "B1")
    shaft(ax, 47.3, 10, "B2")
    fig.savefig(ROOT / "img" / "ductos_p1_tramos.png", dpi=240, facecolor="white")
    plt.close(fig)


planta_p2("norte", (-4, 79, 13, -7), (16, 4.4), "ductos_p2_norte_tramos.png")
planta_p2("sur", (-4, 79, 38, 20), (16, 4.1), "ductos_p2_sur_tramos.png")
planta_p2("computo", (23, 52, 13, -7), (8, 5.7), "ductos_p2_computo_tramos.png")
planta_p1()
