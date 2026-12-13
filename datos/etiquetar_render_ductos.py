"""Add large, legible duct callouts to both conceptual room renderings."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
font = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 40)


def callout(draw, rect, title, color, target):
    x1, y1, x2, y2 = rect
    cx = (x1 + x2) // 2
    cy = y2
    draw.line([(cx, cy), target], fill=(*color, 255), width=6)
    tx, ty = target
    draw.ellipse((tx - 9, ty - 9, tx + 9, ty + 9),
                 fill=(255, 255, 255, 255), outline=(*color, 255), width=5)
    draw.rounded_rectangle(rect, radius=12, fill=(248, 250, 251, 248),
                           outline=(*color, 255), width=5)
    draw.rectangle((x1 + 6, y1 + 7, x1 + 18, y2 - 7), fill=(*color, 255))
    draw.text((x1 + 31, y1 + 22), title, font=font, fill=(25, 35, 44, 255))


for name, is_lab in (("laboratorio", True), ("computo", False)):
    source = ROOT / "img" / f"render_{name}_ductos_sin_etiquetas.png"
    target = ROOT / "img" / f"render_{name}_ductos.png"
    image = Image.open(source).convert("RGBA")
    overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    code = "1" if is_lab else "2"
    callout(draw, (245, 18, 600, 115), f"R{code}  RETORNO", (178, 33, 132), (150, 185))
    callout(draw, (655, 18, 1095, 115), f"S{code}  SUMINISTRO", (0, 93, 218), (875, 170))
    if is_lab:
        callout(draw, (1175, 18, 1650, 115), "EX-L  EXTRACCIÓN", (219, 130, 0), (1515, 260))
    Image.alpha_composite(image, overlay).convert("RGB").save(target)
    print(target)
