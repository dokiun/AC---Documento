"""Rotula el render conceptual de equipos sobre la fotografía de la sede."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


BASE = Path(__file__).resolve().parent.parent / "img"
foto = Image.open(BASE / "render_ubicacion_equipos_sede.png").convert("RGBA")
capa = Image.new("RGBA", foto.size, (0, 0, 0, 0))
dibujo = ImageDraw.Draw(capa)
fuente = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 26)


def rotulo(texto, centro, destino):
    caja = dibujo.textbbox((0, 0), texto, font=fuente)
    ancho = caja[2] - caja[0]
    alto = caja[3] - caja[1]
    x, y = centro
    izquierda, arriba = x - ancho / 2 - 16, y - alto / 2 - 12
    derecha, abajo = x + ancho / 2 + 16, y + alto / 2 + 13
    dibujo.line([(x, abajo), destino], fill=(23, 49, 69, 255), width=3)
    dibujo.ellipse((destino[0] - 5, destino[1] - 5,
                    destino[0] + 5, destino[1] + 5),
                   fill=(23, 49, 69, 255), outline="white", width=2)
    dibujo.rounded_rectangle((izquierda, arriba, derecha, abajo), radius=7,
                             fill=(255, 255, 255, 235),
                             outline=(23, 49, 69, 255), width=2)
    dibujo.text((x - ancho / 2, y - alto / 2 - caja[1]), texto,
                fill=(23, 49, 69, 255), font=fuente)


rotulo("UTA-01", (554, 147), (554, 292))
rotulo("UTA-02", (847, 185), (861, 303))
rotulo("30RB-110", (1075, 143), (1080, 302))
rotulo("EX-LN / EX-LS / EX-S1 / EX-S2", (1375, 194), (1400, 302))

Image.alpha_composite(foto, capa).convert("RGB").save(
    BASE / "render_ubicacion_equipos_sede_rotulado.jpg", quality=94,
)
