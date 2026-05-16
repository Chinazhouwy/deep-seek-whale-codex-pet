from __future__ import annotations

import json
import shutil
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parent
REFERENCE = ROOT / "references" / "DeepSeek_logo.png"
OUT = ROOT / "final"
QA = ROOT / "qa"
PREVIEWS = QA / "previews"
PACKAGE_ROOT = ROOT / "package"

PROJECT_NAME = "deep-seek-whale-codex-pet"
PET_ID = PROJECT_NAME
DISPLAY_NAME = "DeepSeek Whale"
DESCRIPTION = "A tiny soft DeepSeek-style whale companion with a cute logo-like silhouette."
ZIP_NAME = f"{PROJECT_NAME}.zip"

CELL_W = 192
CELL_H = 208
COLS = 8
ROWS = 9

DEEPSEEK_BLUE = (86, 126, 255, 255)
BLUE_DARK = (65, 91, 218, 255)
BLUE_LIGHT = (151, 187, 255, 255)
BLUSH = (255, 156, 190, 255)
WHITE = (255, 255, 255, 255)
TRANSPARENT = (0, 0, 0, 0)

STATES = [
    ("idle", 6, [280, 110, 110, 140, 140, 320]),
    ("running-right", 8, [120, 120, 120, 120, 120, 120, 120, 220]),
    ("running-left", 8, [120, 120, 120, 120, 120, 120, 120, 220]),
    ("waving", 4, [140, 140, 140, 280]),
    ("jumping", 5, [140, 140, 140, 140, 280]),
    ("failed", 8, [140, 140, 140, 140, 140, 140, 140, 240]),
    ("waiting", 6, [150, 150, 150, 150, 150, 260]),
    ("running", 6, [120, 120, 120, 120, 120, 220]),
    ("review", 6, [150, 150, 150, 150, 150, 280]),
]


def load_reference_icon() -> Image.Image:
    if not REFERENCE.exists():
        raise FileNotFoundError(f"Missing rendered reference image: {REFERENCE}")
    logo = Image.open(REFERENCE).convert("RGBA")

    # The rendered logo has the whale icon in the first alpha component, followed by text.
    # Split on the transparent gap before the wordmark and keep the icon only.
    runs: list[tuple[int, int]] = []
    start: int | None = None
    last = 0
    for x in range(logo.width):
        has_alpha = any(logo.getpixel((x, y))[3] > 0 for y in range(logo.height))
        if has_alpha and start is None:
            start = last = x
        elif has_alpha:
            last = x
        elif start is not None:
            runs.append((start, last))
            start = None
    if start is not None:
        runs.append((start, last))

    icon_run = runs[0] if runs else (0, min(logo.width, 296))
    crop = logo.crop((icon_run[0], 0, icon_run[1] + 1, logo.height))
    bbox = crop.getbbox()
    if bbox is None:
        raise ValueError("Reference icon crop was empty")
    icon = crop.crop(bbox)

    # Preserve the DeepSeek whale silhouette, then soften it later into a pet.
    alpha = icon.getchannel("A")
    solid = Image.new("RGBA", icon.size, DEEPSEEK_BLUE)
    solid.putalpha(alpha)
    return solid


BASE_ICON = load_reference_icon()


def recolor(img: Image.Image, color: tuple[int, int, int, int]) -> Image.Image:
    alpha = img.getchannel("A")
    out = Image.new("RGBA", img.size, color)
    out.putalpha(alpha)
    return out


def add_pixel_shadow(img: Image.Image) -> Image.Image:
    shadow_alpha = img.getchannel("A").filter(ImageFilter.MaxFilter(3))
    shadow_alpha = shadow_alpha.point(lambda a: min(a, 135))
    shadow = Image.new("RGBA", img.size, BLUE_DARK)
    shadow.putalpha(shadow_alpha)
    canvas = Image.new("RGBA", img.size, TRANSPARENT)
    canvas.alpha_composite(shadow)
    canvas.alpha_composite(img)
    return canvas


def fit_icon(icon: Image.Image, width: int, height: int) -> Image.Image:
    fitted = icon.copy()
    fitted.thumbnail((width, height), Image.Resampling.LANCZOS)
    return fitted


def compose_cell(
    *,
    state: str,
    frame: int,
    dx: int = 0,
    dy: int = 0,
    angle: float = 0.0,
    scale: float = 1.0,
    mood: str = "normal",
    shine: bool = False,
    splash: bool = False,
    keep_right_facing: bool = True,
) -> Image.Image:
    icon = BASE_ICON
    if mood == "failed":
        icon = recolor(icon, (86, 111, 190, 255))
    elif mood == "focused":
        icon = recolor(icon, (76, 112, 238, 255))
    elif mood == "waiting":
        icon = recolor(icon, (108, 145, 255, 255))
    else:
        icon = recolor(icon, DEEPSEEK_BLUE)

    width = int(134 * scale)
    height = int(100 * scale)
    icon = fit_icon(icon, width, height)
    icon = add_pixel_shadow(icon)

    # Keep the DeepSeek-like logo orientation in every app state. The first version
    # over-animated directionality; here the recognizable head stays on the right.
    if not keep_right_facing:
        icon = ImageOps.mirror(icon)

    if angle:
        icon = icon.rotate(angle, expand=True, resample=Image.Resampling.BICUBIC)

    cell = Image.new("RGBA", (CELL_W, CELL_H), TRANSPARENT)
    x = (CELL_W - icon.width) // 2 + dx
    y = (CELL_H - icon.height) // 2 + dy
    cell.alpha_composite(icon, (x, y))

    draw = ImageDraw.Draw(cell)
    bbox = cell.getbbox()
    if splash:
        # Small attached water droplets make the jumping row feel like a happy
        # orca-style breach, but stay sparse so the pet remains clean.
        water = (142, 215, 255, 210)
        base_y = min(CELL_H - 32, (bbox[3] if bbox else 130) + 4)
        for ox, oy, r in [(-35, 1, 3), (-22, 8, 2), (34, 0, 3), (45, 9, 2)]:
            cx = CELL_W // 2 + ox + dx // 2
            cy = base_y + oy
            draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=water)
        draw.arc((CELL_W // 2 - 54, base_y - 5, CELL_W // 2 + 54, base_y + 18), 8, 172, fill=(170, 227, 255, 180), width=2)

    if bbox and shine:
        sx = bbox[0] + 53 + (frame % 2) * 2
        sy = bbox[1] + 18
        draw.rounded_rectangle((sx, sy, sx + 7, sy + 4), radius=2, fill=WHITE)
        draw.point((sx + 9, sy + 1), fill=BLUE_LIGHT)

    if bbox and state != "failed":
        # A tiny cheek mark gives the logo silhouette enough pet personality without
        # changing the recognizable DeepSeek whale shape.
        cheek_x = bbox[0] + 86
        cheek_y = bbox[1] + 61 + (frame % 2)
        draw.ellipse((cheek_x, cheek_y, cheek_x + 5, cheek_y + 3), fill=BLUSH)

    if bbox and state == "failed":
        # Keep failure gentle: sleepy/sad rather than angry.
        draw.line((bbox[0] + 91, bbox[1] + 58, bbox[0] + 101, bbox[1] + 62), fill=(44, 72, 151, 255), width=2)
        draw.ellipse((bbox[0] + 86, bbox[1] + 63, bbox[0] + 91, bbox[1] + 67), fill=(160, 207, 255, 255))
    elif bbox and state == "waiting":
        # A small attached fin/attention tick, kept on the body edge so it remains one sprite.
        px = bbox[2] - 42
        py = bbox[1] + 46 + (frame % 2)
        draw.arc((px - 5, py - 8, px + 12, py + 9), 285, 65, fill=WHITE, width=2)
    elif bbox and state == "running":
        px = bbox[2] - 62 + (frame % 3) * 3
        py = bbox[1] + 38
        draw.rectangle((px, py, px + 7, py + 3), fill=WHITE)
    elif bbox and state == "review":
        px = bbox[2] - 65 + (frame % 2) * 2
        py = bbox[1] + 47
        draw.line((px, py, px + 11, py), fill=WHITE, width=2)

    return cell


def params_for(state: str, frame: int) -> dict:
    if state == "idle":
        return {
            "dy": [0, -1, -2, -1, 0, 1][frame],
            "angle": [0.0, 0.2, 0.0, -0.2, 0.0, 0.1][frame],
            "scale": [1.0, 1.0, 1.01, 1.0, 0.99, 1.0][frame],
            "shine": frame in {1, 4},
        }
    if state == "running-right":
        return {
            "dx": [-3, -1, 0, 2, 3, 2, 0, -1][frame],
            "dy": [0, -1, -2, -1, 0, 1, 0, -1][frame],
            "angle": [-0.8, -0.4, 0.0, 0.4, 0.8, 0.4, 0.0, -0.4][frame],
            "scale": 1.0,
            "shine": frame in {2, 6},
        }
    if state == "running-left":
        return {
            "dx": [3, 1, 0, -2, -3, -2, 0, 1][frame],
            "dy": [0, -1, -2, -1, 0, 1, 0, -1][frame],
            "angle": [0.8, 0.4, 0.0, -0.4, -0.8, -0.4, 0.0, 0.4][frame],
            "scale": 1.0,
            "shine": frame in {2, 6},
        }
    if state == "waving":
        return {
            "dy": [0, -2, -1, 0][frame],
            "angle": [0.0, -2.2, 2.6, 0.0][frame],
            "scale": [1.0, 1.01, 1.01, 1.0][frame],
            "shine": True,
        }
    if state == "jumping":
        return {
            "dx": [-3, 0, 3, 2, 0][frame],
            "dy": [8, -2, -23, -19, 3][frame],
            "angle": [-5.0, -22.0, -72.0, -128.0, -8.0][frame],
            "scale": [0.96, 1.0, 1.04, 1.02, 0.99][frame],
            "shine": frame in {1, 2, 3},
            "splash": frame in {0, 1, 4},
        }
    if state == "failed":
        return {
            "mood": "failed",
            "dy": [0, 1, 3, 4, 4, 3, 2, 1][frame],
            "angle": [0.0, -0.5, -1.0, -1.2, -1.0, -0.5, 0.0, 0.0][frame],
            "scale": [1.0, 0.995, 0.99, 0.99, 0.99, 0.995, 1.0, 1.0][frame],
        }
    if state == "waiting":
        return {
            "mood": "waiting",
            "dy": [0, -1, -2, -2, -1, 0][frame],
            "angle": [0.0, 0.5, 0.9, 0.5, 0.0, -0.3][frame],
            "scale": 1.0,
            "shine": frame in {2, 3},
        }
    if state == "running":
        return {
            "mood": "focused",
            "dx": [-1, 0, 1, 0, -1, 0][frame],
            "dy": [0, -1, 0, 1, 0, -1][frame],
            "angle": [-0.35, 0.0, 0.35, 0.0, -0.35, 0.0][frame],
            "scale": 1.0,
            "shine": True,
        }
    if state == "review":
        return {
            "mood": "focused",
            "dy": [0, 0, 1, 1, 0, -1][frame],
            "angle": [0.0, 0.4, 0.7, 0.7, 0.4, 0.0][frame],
            "scale": [1.0, 1.0, 1.01, 1.01, 1.0, 1.0][frame],
            "shine": frame in {1, 4},
        }
    raise ValueError(f"Unknown state: {state}")


def build_atlas() -> Image.Image:
    atlas = Image.new("RGBA", (CELL_W * COLS, CELL_H * ROWS), TRANSPARENT)
    for row, (state, count, _durations) in enumerate(STATES):
        for col in range(count):
            frame = compose_cell(state=state, frame=col, **params_for(state, col))
            atlas.alpha_composite(frame, (col * CELL_W, row * CELL_H))
    return atlas


def make_checker(size: tuple[int, int], tile: int = 16) -> Image.Image:
    img = Image.new("RGBA", size, (248, 251, 253, 255))
    draw = ImageDraw.Draw(img)
    for y in range(0, size[1], tile):
        for x in range(0, size[0], tile):
            if (x // tile + y // tile) % 2:
                draw.rectangle((x, y, x + tile - 1, y + tile - 1), fill=(228, 238, 244, 255))
    return img


def make_contact_sheet(atlas: Image.Image) -> None:
    sheet = make_checker(atlas.size)
    sheet.alpha_composite(atlas)
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("arial.ttf", 18)
    except OSError:
        font = ImageFont.load_default()
    for col in range(COLS + 1):
        x = col * CELL_W
        draw.line((x, 0, x, atlas.height), fill=(41, 72, 94, 120), width=1)
    for row, (state, _count, _durations) in enumerate(STATES):
        y = row * CELL_H
        draw.line((0, y, atlas.width, y), fill=(41, 72, 94, 120), width=1)
        draw.rectangle((4, y + 4, 145, y + 28), fill=(255, 255, 255, 210))
        draw.text((10, y + 8), f"{row}: {state}", fill=(14, 58, 88, 255), font=font)
    sheet.convert("RGB").save(QA / "contact-sheet.png")


def make_previews(atlas: Image.Image) -> None:
    PREVIEWS.mkdir(parents=True, exist_ok=True)
    for row, (state, count, durations) in enumerate(STATES):
        frames: list[Image.Image] = []
        for col in range(count):
            cell = atlas.crop((col * CELL_W, row * CELL_H, (col + 1) * CELL_W, (row + 1) * CELL_H))
            bg = make_checker((CELL_W, CELL_H), tile=12).convert("RGBA")
            bg.alpha_composite(cell)
            frames.append(bg.convert("P", palette=Image.Palette.ADAPTIVE))
        frames[0].save(
            PREVIEWS / f"{state}.gif",
            save_all=True,
            append_images=frames[1:],
            duration=durations,
            loop=0,
            disposal=2,
        )


def validate(atlas_path: Path) -> dict:
    img = Image.open(atlas_path).convert("RGBA")
    errors: list[str] = []
    if img.size != (CELL_W * COLS, CELL_H * ROWS):
        errors.append(f"bad_size:{img.size}")
    for row, (_state, count, _durations) in enumerate(STATES):
        for col in range(COLS):
            cell = img.crop((col * CELL_W, row * CELL_H, (col + 1) * CELL_W, (row + 1) * CELL_H))
            bbox = cell.getchannel("A").getbbox()
            if col < count and bbox is None:
                errors.append(f"empty_used_cell:row{row}_col{col}")
            if col >= count and bbox is not None:
                errors.append(f"nontransparent_unused_cell:row{row}_col{col}")
    corner_alpha = [
        img.getpixel((0, 0))[3],
        img.getpixel((img.width - 1, 0))[3],
        img.getpixel((0, img.height - 1))[3],
        img.getpixel((img.width - 1, img.height - 1))[3],
    ]
    if any(corner_alpha):
        errors.append("nontransparent_corner")
    return {
        "ok": not errors,
        "size": list(img.size),
        "mode": img.mode,
        "grid": {"columns": COLS, "rows": ROWS, "cell": [CELL_W, CELL_H]},
        "states": [
            {"row": i, "state": state, "usedColumns": count, "durationsMs": durations}
            for i, (state, count, durations) in enumerate(STATES)
        ],
        "source": str(REFERENCE),
        "errors": errors,
    }


def write_package(atlas_webp: Path) -> Path:
    pet_dir = PACKAGE_ROOT / PET_ID
    pet_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(atlas_webp, pet_dir / "spritesheet.webp")
    manifest = {
        "id": PET_ID,
        "displayName": DISPLAY_NAME,
        "description": DESCRIPTION,
        "spritesheetPath": "spritesheet.webp",
    }
    (pet_dir / "pet.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    zip_path = ROOT / ZIP_NAME
    if zip_path.exists():
        zip_path.unlink()
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.write(pet_dir / "pet.json", f"{PET_ID}/pet.json")
        zf.write(pet_dir / "spritesheet.webp", f"{PET_ID}/spritesheet.webp")
    return pet_dir


def install_to_codex(pet_dir: Path) -> Path:
    install_dir = Path.home() / ".codex" / "pets" / PET_ID
    install_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(pet_dir / "pet.json", install_dir / "pet.json")
    shutil.copy2(pet_dir / "spritesheet.webp", install_dir / "spritesheet.webp")
    return install_dir


def write_install_summary(install_dir: Path) -> None:
    summary = f"""# Local Install Summary

Generated package: `{ZIP_NAME}`

Installed pet id: `{PET_ID}`

Installed display name: `{DISPLAY_NAME}`

Copied into:

```text
{install_dir}
```

In Codex Desktop, open Settings -> Appearance -> Pets and choose "{DISPLAY_NAME}".
If it does not refresh immediately, restart Codex Desktop once.
"""
    (ROOT / "INSTALL.md").write_text(summary, encoding="utf-8")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    QA.mkdir(parents=True, exist_ok=True)
    atlas = build_atlas()
    png_path = OUT / "spritesheet.png"
    webp_path = OUT / "spritesheet.webp"
    atlas.save(png_path)
    atlas.save(webp_path, format="WEBP", lossless=True, method=6)
    make_contact_sheet(atlas)
    make_previews(atlas)
    validation = validate(webp_path)
    (OUT / "validation.json").write_text(json.dumps(validation, indent=2) + "\n", encoding="utf-8")
    pet_dir = write_package(webp_path)
    install_dir = install_to_codex(pet_dir)
    write_install_summary(install_dir)
    summary = {
        "ok": validation["ok"],
        "projectName": PROJECT_NAME,
        "petId": PET_ID,
        "displayName": DISPLAY_NAME,
        "packageDir": str(pet_dir),
        "installDir": str(install_dir),
        "zip": str(ROOT / ZIP_NAME),
        "spritesheet": str(webp_path),
        "contactSheet": str(QA / "contact-sheet.png"),
        "validation": str(OUT / "validation.json"),
        "reference": str(REFERENCE),
    }
    (QA / "run-summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
