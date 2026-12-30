"""Generate the PDF Unlocker application icon in PNG, ICO and ICNS formats.

The icon is a rounded rose-to-blue gradient tile holding a white document page
with a folded corner and text lines, plus an emerald badge with an open padlock
for the password-removal step.

Run from the repository root:

    python tools/generate_icon.py
"""

from __future__ import annotations

import io
import struct
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
PACKAGE = ROOT / "src" / "pdf_unlocker"
PACKAGING_ICON = ROOT / "packaging" / "linux" / "pdf-unlocker.png"

# Supersampled canvas; the final icon is downscaled to 1024.
S = 2048
FINAL_SIZE = 1024
PACKAGE_SIZE = 256
PROCESS_ICON_SIZE = 24
PROCESS_ICON_SUPERSAMPLE = 16

GRADIENT_START = (225, 29, 72)    # rose-600
GRADIENT_END = (37, 99, 235)      # blue-600
PAGE = (255, 255, 255, 255)
FOLD = (203, 213, 225, 255)       # slate-300
LINE = (148, 163, 184, 255)       # slate-400
BADGE = (16, 185, 129, 255)       # emerald-500
PROCESS_ICON_COLOR = (5, 150, 105, 255)  # emerald-600


def lerp(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    """Linearly interpolate between two RGB colors."""
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def diagonal_gradient(size: int) -> Image.Image:
    """Top-left to bottom-right color gradient."""
    small = 512
    gradient = Image.new("RGB", (small, small))
    pixels = gradient.load()
    for y in range(small):
        for x in range(small):
            pixels[x, y] = lerp(GRADIENT_START, GRADIENT_END, (x + y) / (2 * (small - 1)))
    return gradient.resize((size, size), Image.Resampling.BICUBIC)


def rounded_mask(width: int, height: int, radius: int) -> Image.Image:
    """Anti-aliased rounded-rectangle mask."""
    mask = Image.new("L", (width, height), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [0, 0, width - 1, height - 1], radius=radius, fill=255
    )
    return mask


def draw_icon(size: int = S) -> Image.Image:
    """Render the icon at the given (supersampled) size."""
    # Rounded gradient tile
    background = diagonal_gradient(size).convert("RGBA")
    tile_radius = int(size * 0.22)
    tile_mask = rounded_mask(size, size, tile_radius)
    background.putalpha(tile_mask)

    # Soft top-left highlight
    highlight = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(highlight).ellipse(
        [int(-0.35 * size), int(-0.55 * size), int(0.95 * size), int(0.45 * size)],
        fill=(255, 255, 255, 34),
    )
    highlight = highlight.filter(ImageFilter.GaussianBlur(int(0.04 * size)))
    highlight.putalpha(ImageChops.multiply(highlight.getchannel("A"), tile_mask))
    background = Image.alpha_composite(background, highlight)

    # Document page geometry
    page_w = int(0.56 * size)
    page_h = int(0.66 * size)
    page_x = int(0.17 * size)
    page_y = int(0.15 * size)
    page_radius = int(0.045 * size)
    fold = int(0.16 * size)

    # Page shadow
    shadow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(
        [
            page_x + int(0.01 * size),
            page_y + int(0.035 * size),
            page_x + page_w + int(0.01 * size),
            page_y + page_h + int(0.035 * size),
        ],
        radius=page_radius,
        fill=(15, 23, 42, 110),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(int(0.022 * size)))
    background = Image.alpha_composite(background, shadow)

    # White page with a folded top-right corner
    page = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    page_draw = ImageDraw.Draw(page)
    page_draw.rounded_rectangle(
        [page_x, page_y, page_x + page_w, page_y + page_h],
        radius=page_radius,
        fill=PAGE,
    )
    page_draw.polygon(
        [
            (page_x + page_w - fold, page_y),
            (page_x + page_w, page_y + fold),
            (page_x + page_w - fold, page_y + fold),
        ],
        fill=FOLD,
    )
    background = Image.alpha_composite(background, page)

    # Page text lines
    line_draw = ImageDraw.Draw(background)
    line_x = page_x + int(0.075 * size)
    line_w = page_w - int(0.15 * size)
    line_h = int(0.028 * size)
    line_gap = int(0.072 * size)
    top = page_y + int(0.22 * size)
    for index in range(4):
        width = line_w if index < 3 else int(line_w * 0.62)
        y = top + index * line_gap
        line_draw.rounded_rectangle(
            [line_x, y, line_x + width, y + line_h],
            radius=line_h // 2,
            fill=LINE,
        )

    # Emerald badge with an open padlock (bottom-right)
    badge_r = int(0.175 * size)
    badge_cx = page_x + page_w - int(0.01 * size)
    badge_cy = page_y + page_h - int(0.03 * size)
    badge_draw = ImageDraw.Draw(background)
    badge_draw.ellipse(
        [badge_cx - badge_r, badge_cy - badge_r, badge_cx + badge_r, badge_cy + badge_r],
        fill=BADGE,
        outline=(255, 255, 255, 255),
        width=max(2, int(0.014 * size)),
    )

    # Lock body
    body_w = int(0.16 * size)
    body_h = int(0.115 * size)
    body_x = badge_cx - body_w // 2
    body_y = badge_cy - int(0.015 * size)
    badge_draw.rounded_rectangle(
        [body_x, body_y, body_x + body_w, body_y + body_h],
        radius=int(0.022 * size),
        fill=(255, 255, 255, 255),
    )

    # Open shackle: an arch shifted to the right so the lock reads as unlocked
    shackle_w = int(0.115 * size)
    shackle_h = int(0.13 * size)
    shackle_x = badge_cx - shackle_w // 2 + int(0.012 * size)
    shackle_y = body_y - shackle_h + int(0.018 * size)
    arc_width = max(3, int(0.022 * size))
    badge_draw.arc(
        [shackle_x, shackle_y, shackle_x + shackle_w, shackle_y + shackle_h],
        start=180,
        end=360,
        fill=(255, 255, 255, 255),
        width=arc_width,
    )
    badge_draw.line(
        [
            (shackle_x + arc_width // 2, shackle_y + shackle_h // 2),
            (shackle_x + arc_width // 2, body_y),
        ],
        fill=(255, 255, 255, 255),
        width=arc_width,
    )
    badge_draw.line(
        [
            (shackle_x + shackle_w - arc_width // 2, shackle_y + shackle_h // 2),
            (shackle_x + shackle_w - arc_width // 2, shackle_y + shackle_h // 2 + int(0.02 * size)),
        ],
        fill=(255, 255, 255, 255),
        width=arc_width,
    )

    return background.resize((FINAL_SIZE, FINAL_SIZE), Image.Resampling.LANCZOS)


def draw_process_icon(size: int = PROCESS_ICON_SIZE) -> Image.Image:
    """Render the transparent open-padlock icon used on the process button."""
    canvas = size * PROCESS_ICON_SUPERSAMPLE
    # Geometry is designed on a 16-unit grid and scaled to the requested size.
    scale = canvas / 16.0
    image = Image.new("RGBA", (canvas, canvas), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    stroke = max(1, round(1.7 * scale))

    # Open shackle: attached on the left, arch raised and detached on the right.
    shackle_left = 5.0 * scale
    shackle_right = 11.0 * scale
    shackle_top = 2.4 * scale
    shackle_mid = 5.4 * scale
    draw.arc(
        [shackle_left, shackle_top, shackle_right, shackle_top + (shackle_right - shackle_left)],
        start=180,
        end=360,
        fill=PROCESS_ICON_COLOR,
        width=stroke,
    )
    draw.line(
        [(shackle_left + stroke / 2, shackle_mid), (shackle_left + stroke / 2, 7.8 * scale)],
        fill=PROCESS_ICON_COLOR,
        width=stroke,
    )

    # Lock body with a transparent keyhole; the right end of the shackle stays
    # detached from the body so the padlock reads as open.
    draw.rounded_rectangle(
        [2.5 * scale, 7.6 * scale, 13.5 * scale, 14.6 * scale],
        radius=1.7 * scale,
        fill=PROCESS_ICON_COLOR,
    )
    draw.ellipse(
        [6.9 * scale, 9.0 * scale, 9.1 * scale, 11.2 * scale],
        fill=(0, 0, 0, 0),
    )
    draw.rounded_rectangle(
        [7.6 * scale, 10.4 * scale, 8.4 * scale, 12.7 * scale],
        radius=0.4 * scale,
        fill=(0, 0, 0, 0),
    )
    return image.resize((size, size), Image.Resampling.LANCZOS)


def write_icns(image: Image.Image, path: Path) -> None:
    """Write an ICNS container with standard PNG-based chunk types."""
    chunks = []
    for size, chunk_type in (
        (16, b"icp4"),
        (32, b"icp5"),
        (64, b"icp6"),
        (128, b"ic07"),
        (256, b"ic08"),
        (512, b"ic09"),
        (1024, b"ic10"),
    ):
        buffer = io.BytesIO()
        image.resize((size, size), Image.Resampling.LANCZOS).save(
            buffer, format="PNG"
        )
        payload = buffer.getvalue()
        chunks.append(chunk_type + struct.pack(">I", len(payload) + 8) + payload)

    body = b"".join(chunks)
    path.write_bytes(b"icns" + struct.pack(">I", len(body) + 8) + body)


def main() -> None:
    """Generate every icon artifact."""
    ASSETS.mkdir(exist_ok=True)
    PACKAGE.mkdir(parents=True, exist_ok=True)
    PACKAGING_ICON.parent.mkdir(parents=True, exist_ok=True)

    icon = draw_icon()
    icon.save(ASSETS / "icon.png", optimize=True)
    icon.save(
        ASSETS / "icon.ico",
        format="ICO",
        sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
    )
    write_icns(icon, ASSETS / "icon.icns")
    small = icon.resize((PACKAGE_SIZE, PACKAGE_SIZE), Image.Resampling.LANCZOS)
    small.save(PACKAGE / "icon.png", optimize=True)
    small.save(PACKAGING_ICON, optimize=True)
    draw_process_icon().save(PACKAGE / "unlock.png", optimize=True)

    print(f"Wrote {ASSETS / 'icon.png'}")
    print(f"Wrote {ASSETS / 'icon.ico'}")
    print(f"Wrote {ASSETS / 'icon.icns'}")
    print(f"Wrote {PACKAGE / 'icon.png'}")
    print(f"Wrote {PACKAGE / 'unlock.png'}")
    print(f"Wrote {PACKAGING_ICON}")


if __name__ == "__main__":
    main()
