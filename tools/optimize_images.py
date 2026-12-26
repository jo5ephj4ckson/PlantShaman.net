"""Build the web image set as WebP from the originals in assets/originals/img.

Targets are about twice the displayed size, so the pages stay sharp on high-DPI
screens without shipping the full-size source art. Transparency is kept.
The output folder assets/img is the only image folder that is deployed.

Run: python tools/optimize_images.py
"""

import json
import os
import shutil

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "assets", "originals", "img")
OUT = os.path.join(ROOT, "assets", "img")

# Browser and social files that must stay in their original format.
PUBLIC_AS_IS = {
    "brand/favicon.ico",
    "brand/favicon-32.png",
    "brand/apple-touch-icon.png",
    "brand/og-default.jpg",
}

IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp", ".ico")


def target_rule(rel):
    """Return (mode, value, quality) for one image, or None to keep its size."""
    q = 80
    if rel.startswith("monsters/"):
        return ("h", 600, 82)
    if rel.startswith("npc/"):
        return ("h", 420, 82)
    if rel.startswith("items/icons/"):
        return ("wh", (64, 64), 86)
    if rel == "items/icons.png":
        return ("w", 1280, 82)
    if rel.startswith("items/"):
        return ("max", 420, 82)
    if rel.startswith("regions/"):
        return ("h", 440, 82)
    if rel.startswith("screens/home/class-"):
        return ("w", 800, 78)
    if rel in ("screens/home/hero-world.jpg", "screens/home/hero-combat.jpg"):
        return ("w", 1280, 78)
    if rel == "screens/home/paperdoll-gear.jpg":
        return ("w", 1200, 78)
    if rel.startswith("screens/"):
        return ("w", 1280, 78)
    if rel == "world/world-map.png":
        return ("w", 1600, 80)
    if rel == "brand/hero-16x9.jpg":
        return ("w", 1536, 78)
    if rel == "brand/mark.png":
        return ("w", 96, 84)
    if rel in ("brand/key-art-login.jpg", "brand/key-art-loading.jpg"):
        return ("w", 1280, 78)
    if rel == "brand/poster.jpg":
        return ("w", 900, 82)
    return (None, None, q)


def apply_rule(im, rule):
    mode, value, _ = rule
    if mode == "h":
        if im.height > value:
            w = max(1, round(im.width * value / im.height))
            im = im.resize((w, value), Image.LANCZOS)
    elif mode == "w":
        if im.width > value:
            h = max(1, round(im.height * value / im.width))
            im = im.resize((value, h), Image.LANCZOS)
    elif mode == "wh":
        if im.size != value:
            im = im.resize(value, Image.LANCZOS)
    elif mode == "max":
        if max(im.size) > value:
            r = value / max(im.size)
            im = im.resize((max(1, round(im.width * r)), max(1, round(im.height * r))), Image.LANCZOS)
    return im


def update_icons_meta(sizes):
    path = os.path.join(OUT, "items", "icons.json")
    if not os.path.exists(path):
        return
    data = json.load(open(path, encoding="utf-8"))
    sheet = data.get("sheet")
    factor = 1.0
    if sheet:
        old_w = sheet.get("width") or 0
        sheet_info = sizes.get("items/icons.webp")
        if sheet_info:
            factor = sheet_info["w"] / old_w if old_w else 1.0
            sheet["file"] = "items/icons.webp"
            sheet["width"] = sheet_info["w"]
            sheet["height"] = sheet_info["h"]
            if sheet.get("tile"):
                sheet["tile"] = round(sheet["tile"] * factor)
    for icon in data.get("icons", []):
        old = icon.get("file", "")
        if old.lower().endswith(IMAGE_EXTS):
            new = os.path.splitext(old)[0] + ".webp"
            icon["file"] = new
            info = sizes.get(new)
            if info:
                icon["w"], icon["h"] = info["w"], info["h"]
        if factor != 1.0:
            for key in ("x", "y"):
                if key in icon:
                    icon[key] = round(icon[key] * factor)
    json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def main():
    if not os.path.isdir(SRC):
        raise SystemExit(f"Missing source image folder: {SRC}")
    os.makedirs(OUT, exist_ok=True)
    sizes = {}
    before = after = 0
    made = 0

    for root, _, files in os.walk(SRC):
        for name in sorted(files):
            src = os.path.join(root, name)
            rel = os.path.relpath(src, SRC).replace(os.sep, "/")
            if not name.lower().endswith(IMAGE_EXTS):
                continue
            before += os.path.getsize(src)
            dst_rel_dir = os.path.dirname(rel)

            if rel in PUBLIC_AS_IS:
                dst = os.path.join(OUT, rel)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copyfile(src, dst)
                after += os.path.getsize(dst)
                made += 1
                continue

            im = Image.open(src)
            if im.mode in ("P", "LA", "L"):
                im = im.convert("RGBA")
            elif im.mode not in ("RGB", "RGBA"):
                im = im.convert("RGBA")
            rule = target_rule(rel)
            im = apply_rule(im, rule)
            dst_rel = os.path.splitext(rel)[0] + ".webp"
            dst = os.path.join(OUT, dst_rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            im.save(dst, "WEBP", quality=rule[2], method=4)
            sizes[dst_rel] = {"w": im.width, "h": im.height}
            after += os.path.getsize(dst)
            made += 1

    json.dump(sizes, open(os.path.join(OUT, "image-sizes.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=0)
    update_icons_meta(sizes)
    print(f"images written: {made}")
    print(f"source: {before / 1024 / 1024:.1f} MB -> web: {after / 1024 / 1024:.1f} MB")


if __name__ == "__main__":
    main()
