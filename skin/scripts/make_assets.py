#!/usr/bin/env python3
"""Genera los assets binarios de la skin (barras del waveseek e iconos).

Los PNG se versionan en el repositorio; este script existe para poder
regenerarlos o ajustar la intensidad del cristal sin editar archivos a mano.

Uso:  python3 scripts/make_assets.py
"""

from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "app" / "src" / "main" / "res"

# Densidad -> factor respecto a xxxhdpi
DENSITIES = {
    "mdpi": 0.25,
    "hdpi": 0.375,
    "xhdpi": 0.5,
    "xxhdpi": 0.75,
    "xxxhdpi": 1.0,
}

BAR_SIZE = (32, 68)  # 8dp x 17dp a xxxhdpi
BAR_ALPHA = 84       # barras no reproducidas: cristal tenue
ELAPSED_ALPHA = 232  # barras reproducidas: luz clara


def make_bar(alpha: int) -> Image.Image:
    img = Image.new("RGBA", BAR_SIZE, (255, 255, 255, 0))
    ImageDraw.Draw(img).rectangle(
        [0, 0, BAR_SIZE[0] - 1, BAR_SIZE[1] - 1], fill=(255, 255, 255, alpha)
    )
    return img


def write_bars() -> None:
    for density, factor in DENSITIES.items():
        folder = RES / f"drawable-{density}"
        folder.mkdir(parents=True, exist_ok=True)
        size = (max(1, round(BAR_SIZE[0] * factor)), max(1, round(BAR_SIZE[1] * factor)))
        for name, alpha in (("lg_bar", BAR_ALPHA), ("lg_elapsedbar", ELAPSED_ALPHA)):
            make_bar(alpha).resize(size, Image.LANCZOS).save(folder / f"{name}.png")


def make_icon(size: int) -> Image.Image:
    scale = 4
    big = size * scale
    img = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Fondo: rectángulo redondeado con degradado vertical
    radius = int(big * 0.23)
    bg = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    bg_draw = ImageDraw.Draw(bg)
    for y in range(big):
        t = y / max(1, big - 1)
        color = (
            round(27 + (10 - 27) * t),
            round(35 + (12 - 35) * t),
            round(51 + (17 - 51) * t),
            255,
        )
        bg_draw.line([(0, y), (big, y)], fill=color)
    mask = Image.new("L", (big, big), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, big - 1, big - 1], radius=radius, fill=255)
    img.paste(bg, (0, 0), mask)

    border = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    ImageDraw.Draw(border).rounded_rectangle(
        [1 * scale, 1 * scale, big - 1 * scale, big - 1 * scale],
        radius=radius,
        outline=(255, 255, 255, 40),
        width=scale,
    )
    img = Image.alpha_composite(img, border)

    # Las capas semitransparentes se dibujan aparte y se componen, no se
    # escriben directamente sobre el RGBA (eso sustituiría el alfa).
    inset = int(big * 0.19)
    glass = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    glass_draw = ImageDraw.Draw(glass)
    glass_draw.ellipse(
        [inset, inset, big - inset, big - inset],
        fill=(255, 255, 255, 22),
        outline=(255, 255, 255, 92),
        width=max(2, round(big * 0.008)),
    )
    img = Image.alpha_composite(img, glass)

    # Brillo especular superior, recortado al disco
    glow = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse(
        [inset, inset, big - inset, big - inset], fill=(255, 255, 255, 26)
    )
    top_mask = Image.new("L", (big, big), 0)
    ImageDraw.Draw(top_mask).rectangle([0, 0, big, int(big * 0.52)], fill=255)
    circle_mask = Image.new("L", (big, big), 0)
    ImageDraw.Draw(circle_mask).ellipse([inset, inset, big - inset, big - inset], fill=255)
    glow.putalpha(
        ImageChops.multiply(glow.getchannel("A"), ImageChops.multiply(top_mask, circle_mask))
    )
    img = Image.alpha_composite(img, glow)

    # Onda: cinco barras redondeadas
    bar_w = int(big * 0.045)
    gap = int(big * 0.035)
    heights = [0.16, 0.30, 0.42, 0.26, 0.14]
    total = len(heights) * bar_w + (len(heights) - 1) * gap
    x = (big - total) // 2
    bars = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    bars_draw = ImageDraw.Draw(bars)
    for h in heights:
        half = int(big * h / 2)
        bars_draw.rounded_rectangle(
            [x, big // 2 - half, x + bar_w, big // 2 + half],
            radius=bar_w // 2,
            fill=(244, 246, 250, 235),
        )
        x += bar_w + gap
    img = Image.alpha_composite(img, bars)

    return img.resize((size, size), Image.LANCZOS)


def write_icons() -> None:
    for density, factor in DENSITIES.items():
        folder = RES / f"mipmap-{density}"
        folder.mkdir(parents=True, exist_ok=True)
        size = max(1, round(192 * factor))
        make_icon(size).save(folder / "ic_launcher.png")


if __name__ == "__main__":
    write_bars()
    write_icons()
    print("Assets generated in", RES)
