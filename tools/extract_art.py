"""Extract some of the site's art from the game's own asset library only.

Sources (default: sibling folders next to this project):
  ../plant-shaman-online/content/art/   HD characters, items, effects (fx-hd)
  ../HD Graphic PSO/                    painted sprite sheets, item plates, poster, maps

Run: python tools/extract_art.py --game /path/to/plant-shaman-online --hd /path/to/HD-Graphic-PSO
Set PSO_GAME and PSO_HD instead of the options when you prefer.

This script does not create every image on the site. It rebuilds monster and
NPC portraits, painted item plates, region survey maps, a few scene and screen
images, and the logo and poster. Item icons, region scene screenshots, UI and
guide screenshots, the world map, social card, favicons and key-art crops are
maintained in assets/originals/img. Run tools/optimize_images.py afterwards to
build the WebP files in assets/img.
"""

import argparse
import glob
import os
import re

import numpy as np
from scipy import ndimage
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def resolve_paths():
    parser = argparse.ArgumentParser(description="Extract raw art from the Plant Shaman Online game library.")
    parser.add_argument("--game", default=os.environ.get("PSO_GAME"),
                        help="Path to the plant-shaman-online folder (or set PSO_GAME).")
    parser.add_argument("--hd", default=os.environ.get("PSO_HD"),
                        help="Path to the HD Graphic PSO folder (or set PSO_HD).")
    args = parser.parse_args()
    game = args.game or os.path.join(os.path.dirname(ROOT), "plant-shaman-online")
    game = os.path.abspath(game)
    if not os.path.isdir(game):
        raise SystemExit(
            "Game folder not found: " + game + "\n"
            "Pass --game /path/to/plant-shaman-online or set PSO_GAME."
        )
    hd = args.hd or os.environ.get("PSO_HD") or os.path.join(os.path.dirname(game), "HD Graphic PSO")
    hd = os.path.abspath(hd)
    if not os.path.isdir(hd):
        raise SystemExit(
            "HD art folder not found: " + hd + "\n"
            "Pass --hd /path/to/HD_Graphic_PSO or set PSO_HD."
        )
    return game, hd


GAME, HD = resolve_paths()
DOWNLOADS = os.path.dirname(GAME)
CA = os.path.join(GAME, "content", "art")
FX = os.path.join(CA, "fx-hd")
if not os.path.isdir(CA):
    raise SystemExit("Game art folder not found: " + CA)
# Raw extracted art goes to assets/originals/img. Run tools/optimize_images.py
# after this script to build the web WebP set in assets/img.
OUT = os.path.join(ROOT, "assets", "originals", "img")


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def ensure(path):
    os.makedirs(path, exist_ok=True)


# ---------------------------------------------------------------- cut-outs

def knock_out_white(im, white_thresh=246):
    """Make a white (or chroma-magenta/green) background transparent."""
    if im.mode != "RGBA":
        im = im.convert("RGBA")
    arr = np.array(im).astype(np.int16)
    alpha = arr[:, :, 3]
    rgbmax = arr[:, :, :3].max(axis=2)
    rgbmin = arr[:, :, :3].min(axis=2)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

    magenta = ((r - g) > 55) & ((b - g) > 55)
    chroma_green = (g > 200) & (r < 90) & (b < 90)
    whiteish = (rgbmin > white_thresh) | magenta | chroma_green

    labels, n = ndimage.label(whiteish)
    if n:
        border = np.zeros(labels.shape, bool)
        border[0, :] = border[-1, :] = border[:, 0] = border[:, -1] = True
        edge_labels = set(np.unique(labels[border])) - {0}
        if edge_labels:
            alpha[np.isin(labels, list(edge_labels))] = 0
        # White the sheet leaves sealed between a creature's arms or legs is
        # background too, but it never reaches the border. On the untouched
        # sheet it is flat pure white, unlike painted whites, which are shaded.
        sizes = ndimage.sum(whiteish, labels, range(1, n + 1))
        for i in range(1, n + 1):
            if i in edge_labels or sizes[i - 1] < 24:
                continue
            m = labels == i
            if ((arr[m][:, :3] >= 250).all(axis=1)).mean() >= 0.6:
                alpha[m] = 0

    light = rgbmax > 225
    for _ in range(2):
        empty = alpha == 0
        near_empty = ndimage.binary_dilation(empty, iterations=1)
        alpha[light & near_empty & ~empty] = 0

    arr[:, :, 3] = alpha
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def plug_white_holes(im, min_px=40, wedges=False):
    """Clear flat white pockets the sheet leaves enclosed between limbs.

    These sheets carry a soft white glow around each figure, so a pocket
    sealed between limbs is near-white rather than flat white. Anything large,
    near-white and ringed by artwork goes; open silhouettes and effects drawn
    on transparency (the web, the spikes) are left alone.
    """
    arr = np.array(im).astype(np.int16)
    alpha = arr[:, :, 3]
    rgb = arr[:, :, :3]
    mn = rgb.min(axis=2)
    near_white = (mn >= 240) & (alpha > 0)
    # The glow also leaves smaller, slightly warmer pockets wedged between a
    # forearm and a claw, or a wing and a horn. Those are small and sit right
    # against the silhouette; the pale fur, ice and spirit-glow of the paler
    # creatures is either much bigger or deep inside the figure.
    glow = (mn >= 180) & ((rgb.max(axis=2) - mn) <= 60) & (alpha > 0)
    # A last family: the glow sealed right inside the silhouette, where a
    # forearm meets a claw or a wing meets a shoulder. Only switched on for
    # figures whose art has no pale hide or fur for it to eat into.
    chroma = rgb.max(axis=2) - mn
    wedge = (mn >= 190) & (mn <= 242) & (chroma >= 18) & (chroma <= 48) & (alpha > 0)
    depth = ndimage.distance_transform_edt(alpha > 0)
    clear = np.zeros(alpha.shape, bool)
    passes = [(near_white, min_px, 0, 0.0, 0.35, 0.0),
              (glow, 8, 140, 7.0, 0.35, 0.0)]
    if wedges:
        passes.append((wedge, 6, 80, 0.0, 0.06, 20.0))
    for mask, lo, hi, max_depth, max_open, max_std in passes:
        labels, n = ndimage.label(mask)
        if not n:
            continue
        sizes = ndimage.sum(mask, labels, range(1, n + 1))
        for i in range(1, n + 1):
            size = sizes[i - 1]
            if size < lo or (hi and size > hi):
                continue
            m = labels == i
            # a pocket is background when its rim is the artwork, not open air
            ring = ndimage.binary_dilation(m) & ~m
            if alpha[ring].size and (alpha[ring] == 0).mean() > max_open:
                continue
            if max_depth and depth[m].min() > max_depth:
                continue
            if max_std and mn[m].std() > max_std:
                continue
            clear |= m
    if wedges:
        # A pocket of glow can also sit sealed right in the notch where a
        # forearm meets a wing, ringed on every side by the figure. It is
        # pale but far duller than the open white pockets, so the tell is the
        # dark paint all around it.
        pocket = (mn >= 185) & (chroma <= 50) & (alpha > 0)
        labels, n = ndimage.label(pocket)
        if n:
            sizes = ndimage.sum(pocket, labels, range(1, n + 1))
            for i in range(1, n + 1):
                size = sizes[i - 1]
                if size < 6 or size > 24:
                    continue
                m = labels == i
                ring = ndimage.binary_dilation(m) & ~m
                if not ring.any() or (alpha[ring] == 0).mean() > 0.02:
                    continue
                if mn[ring].mean() > 160:
                    continue
                clear |= m
    if not clear.any():
        return im
    alpha[clear] = 0
    light = rgb.max(axis=2) > 228
    for _ in range(2):
        empty = alpha == 0
        near = ndimage.binary_dilation(empty, iterations=1)
        alpha[light & near & ~empty] = 0
    arr[:, :, 3] = alpha
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def fade_glow(im, radius=4, rounds=2):
    """Drop the soft white glow the sheets paint around each figure.

    The glow is bright and almost colourless, so brightness alone cannot tell
    it from white fur, ice or bone. What sets it apart is that it is a thin
    film: open the bright candidate mask with a disc and anything that vanishes
    is glow. Only films that touch open air are cleared, so white eyes, teeth
    and markings sealed inside the artwork stay put.
    """
    arr = np.array(im).astype(np.int16)
    alpha = arr[:, :, 3]
    rgb = arr[:, :, :3]
    mn = rgb.min(axis=2)
    mx = rgb.max(axis=2)
    cand = (mn >= 150) & ((mx - mn) <= 70) & (alpha > 0)
    if not cand.any():
        return im
    disc = np.ones((3, 3), bool)
    solid = ndimage.binary_opening(cand, structure=disc, iterations=radius)
    for _ in range(rounds):
        thin = cand & ~solid
        if not thin.any():
            break
        labels, n = ndimage.label(thin)
        if not n:
            break
        air = ndimage.binary_dilation(alpha == 0, iterations=1)
        touching = np.unique(labels[air & thin])
        touching = touching[touching > 0]
        if not touching.size:
            break
        alpha[np.isin(labels, touching)] = 0
        solid = ndimage.binary_opening(cand & (alpha > 0), structure=disc, iterations=radius)
        cand &= alpha > 0
    arr[:, :, 3] = alpha
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def keep_largest(im, keep_touching_parts=True):
    a = np.array(im.getchannel("A"))
    labels, n = ndimage.label(a > 24)
    if n <= 1:
        return im
    sizes = ndimage.sum(a > 24, labels, range(1, n + 1))
    biggest = int(np.argmax(sizes)) + 1
    ys, xs = np.where(labels == biggest)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    pad_x, pad_y = max(8, (x1 - x0) // 5), max(8, (y1 - y0) // 5)
    keep = np.zeros(n + 1, bool)
    keep[biggest] = True
    if keep_touching_parts:
        for i, sl in enumerate(ndimage.find_objects(labels), start=1):
            if sl is None or keep[i]:
                continue
            sy, sx = sl
            touches = (sx.start <= 1 or sy.start <= 1 or
                       sx.stop >= im.width - 1 or sy.stop >= im.height - 1)
            near = (sx.start <= x1 + pad_x and sx.stop >= x0 - pad_x and
                    sy.start <= y1 + pad_y and sy.stop >= y0 - pad_y)
            if near and not touches and sizes[i - 1] > sizes[biggest - 1] * 0.02:
                keep[i] = True
    arr = np.array(im)
    arr[:, :, 3] = np.where(keep[labels], arr[:, :, 3], 0).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


def trim(im, pad=0.04):
    bbox = im.getchannel("A").getbbox()
    if not bbox:
        return im
    x0, y0, x1, y1 = bbox
    px, py = int((x1 - x0) * pad), int((y1 - y0) * pad)
    return im.crop((max(0, x0 - px), max(0, y0 - py),
                    min(im.width, x1 + px), min(im.height, y1 + py)))


def fit_height(im, height):
    ratio = height / im.height
    return im.resize((max(1, int(im.width * ratio)), height), Image.LANCZOS)


def best_cell(im, cols=3, rows=4, prefer=None):
    """Pick the frame of a sprite sheet that holds the biggest complete figure."""
    w, h = im.size
    cw, ch = w // cols, h // rows
    cells = []
    for r in range(rows):
        for c in range(cols):
            box = (int(c * cw), int(r * ch), int((c + 1) * cw), int((r + 1) * ch))
            cell = im.crop(box)
            bbox = cell.getchannel("A").getbbox()
            if not bbox:
                continue
            bw, bh = bbox[2] - bbox[0], bbox[3] - bbox[1]
            score = bw * bh
            if bbox[0] < 2 or bbox[1] < 2 or bbox[2] > cell.width - 2 or bbox[3] > cell.height - 2:
                score *= 0.9
            cells.append((score, r, c, cell))
    if not cells:
        return im
    if prefer:
        for score, r, c, cell in cells:
            if (r, c) == prefer:
                return cell
    cells.sort(key=lambda t: -t[0])
    return cells[0][3]


def portrait_from_sheet(path, height=420, grid=(3, 4), cell=None, wedges=False):
    im = Image.open(path)
    im = knock_out_white(im.convert("RGBA"))
    im = best_cell(im, grid[0], grid[1], prefer=cell)
    im = fade_glow(plug_white_holes(keep_largest(im), wedges=wedges))
    return fit_height(trim(im), height)


def portrait_from_box(path, box, height=420, thresh=246):
    im = Image.open(path).convert("RGBA")
    im = im.crop(box)
    im = knock_out_white(im, thresh)
    im = fade_glow(plug_white_holes(keep_largest(im, keep_touching_parts=False)))
    return fit_height(trim(im), height)


def portrait_from_file(path, height=420, thresh=246):
    im = Image.open(path).convert("RGBA")
    im = knock_out_white(im, thresh)
    im = fade_glow(plug_white_holes(keep_largest(im, keep_touching_parts=False)))
    return fit_height(trim(im), height)


def figure_band(im, gap=10):
    """Keep the tallest run of rows that holds art, dropping a caption under it.

    The newer facing sheets print a small label ("South", "North") beneath
    each figure, and neighbouring rows can bleed a few pixels into the cell.
    The figure is the tallest band separated from the rest by empty rows.
    """
    a = np.array(im.getchannel("A"))
    filled = (a > 8).any(axis=1)
    bands, start, empty = [], None, 0
    for y, f in enumerate(filled):
        if f:
            if start is None:
                start = y
            empty = 0
        elif start is not None:
            empty += 1
            if empty >= gap:
                bands.append((start, y - empty + 1))
                start = None
    if start is not None:
        bands.append((start, len(filled)))
    if not bands:
        return im
    y0, y1 = max(bands, key=lambda b: b[1] - b[0])
    return im.crop((0, y0, im.width, y1))


def trim_art(im, thresh=24, pad=0.03):
    """Trim to the painted figure, ignoring the faint rim pixels some files keep."""
    a = np.array(im.getchannel("A"))
    ys, xs = np.where(a > thresh)
    if not xs.size:
        return im
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    px, py = int((x1 - x0) * pad), int((y1 - y0) * pad)
    return im.crop((max(0, x0 - px), max(0, y0 - py),
                    min(im.width, x1 + px), min(im.height, y1 + py)))


def portrait_from_alpha(path, height=420, grid=(2, 2), cell=(0, 0)):
    """Pick a frame from a sheet that is already cut out on transparency."""
    im = Image.open(path).convert("RGBA")
    im = best_cell(im, grid[0], grid[1], prefer=cell)
    im = figure_band(im)
    im = keep_largest(im)
    return fit_height(trim_art(im), height)


def portrait_from_fx(folder, height=420):
    """Biggest frame of an HD effect animation."""
    best, area = None, -1
    for f in sorted(glob.glob(os.path.join(FX, folder, "*.png"))):
        im = Image.open(f).convert("RGBA")
        bbox = im.getchannel("A").getbbox()
        if not bbox:
            continue
        a = (bbox[2] - bbox[0]) * (bbox[3] - bbox[1])
        if a > area:
            area, best = a, im
    if best is None:
        return None
    return fit_height(trim(keep_largest(best, keep_touching_parts=False)), height)


# ---------------------------------------------------------------- sources

SHEETS = {
    "Adventurer Faction Member": "Adventurer_Faction_Member_Sheet.png",
    "Angela": "Angela_Sheet.png",
    "Assassin": "Assasin_Sheet.png",
    "Centaur": "Centaur_Sheet.png",
    "Corin": "Corin_Sheet.png",
    "Cow": "Cow_Sheet.png",
    "Cyclops": "Cyclopse_Sheet.png",
    "Dark Fairy": "Dark_Fairy_Sheet.png",
    "Death": "Death_Sheet.png",
    "Demon": "Demon_Sheet.png",
    "Dragon": "Dragon_Sheet.png",
    "Dragon Hatchling": "Dragon_Hatchling_Sheet.png",
    "Dragon Snake": "Dragon_Snake_Sheet.jpg",
    "Dwarf": "Dwarf_Sheet.png",
    "Elf": "Elf_Sheet.png",
    "Emberfall Dragon": "Emberfall_Dragon_Sheet.png",
    "Fire Demon": "Fire_Demon_Sheet.png",
    "Gazer": "Gazer_Sheet.png",
    "Ghost": "Ghost_Sheet.png",
    "Ghoul": "Ghoul_Sheet.png",
    "Giant Rat": "Giant_Rat_Sheet.png",
    "Gryphon": "Gryphon_Sheet.png",
    "Imp": "Imp_Sheet.png",
    "Lizard Warrior": "Lizard_Warrior_Sheet.png",
    "Mega Slime": "Mega_Slime_Sheet.png",
    "Mutant Fly": "Giant_Fly_Sheet.png",
    "Mutant Worm": "Giant_Worm_Sheet.jfif",
    "Officer": "Officer_Sheet.png",
    "Orc": "Orc_Sheet.jpg",
    "Overlord": "Overlord_Sheet.png",
    "Pig": "Pig_Sheet.png",
    "Poison Frog": "Poison_Frog_Sheet.png",
    "Shark": "Shark_Sheet.png",
    "Skeleton": "Skeleton_Sheet.png",
    "Slime": "Slime_Sheet.png",
    "Snared Loah": "Snared_Loah_Sheet.png",
    "Snow Serpent": "Snow_Serpent_Sheet.jpg",
    "Squid": "Squid_Sheet.png",
    "Trianus": "Trianus_Sheet.png",
    "Warrior Faction Member": "Warrior_Faction_Member_Sheet.png",
    "Yeti": "Yeti_Sheet.png",
    "Zombie": "Zombie_Sheet.png",
    "Shaman Faction Member": "Shaman_Faction_Member_Sheet.png",
}

# extra frames / alternative sources for the same sheet
SHEET_OVERRIDES = {
    "Emberfall Dragon": {"free": True},
    "Mutant Worm": {"free": True},
    "Orc Lord": {"file": "Orc_Sheet.jpg", "cell": (2, 0)},
    # the Imp's sheet seals a pale glow wedge between forearms and claws
    "Imp": {"wedges": True},
}

# Single facing sheets the artist delivered already cut out, in Downloads/.
SINGLE_ALPHA = {
    "Wolf": ("Wolf.png", (4, 4), (0, 0)),
    "Stone Skull": ("Stone_Skull.png", (2, 2), (0, 0)),
    "Snow Demon": ("Snow_Demon.png", (2, 2), (0, 0)),
}

SINGLE_FILES = {
    "Hellhound": ("file", os.path.join(CA, "Hellhound_N.jpg")),
    # Web and Illusionary Spikes are spell effects (fx-hd), not creatures.
}

NPCS = [
    "Acrostia", "Agavar", "Akadius", "Akiro", "Amber", "Andero", "Angela", "Barnum",
    "Beldros", "Benolio", "Christa", "Corin", "Cril", "Crushto", "Divela", "Galor",
    "Helum", "Jenny", "Jim", "Kanta", "Lir", "Mellanie", "Mira", "Oraku", "Prestin",
    "Qeiros", "Ratmas", "Roulan", "Smithy", "Tela", "Teli", "Teral", "Trianus",
    "Trimble", "Trixin", "Vin", "Wenslas", "Wrel", "Katks", "Assasin",
]

PLATES = {
    "weapons": "Weapons.png",
    "armour": "Armor.png",
    "helms": "Helms.png",
    "shields": "Shields.png",
    "potions": "Potions.png",
    "food": "Food.png",
    "seeds": "Seeds.png",
    "tools": "Tools.png",
    "rings": "Rings.png",
    "orbs": "Orbs.png",
    "keys": "Keys.png",
    "books": "Books.png",
    "arrows": "Arrows.png",
    "wings": "Wings.png",
    "crystals": "Crystals.png",
}

# survey maps (white background removed -> floating landmass plates)
MAPS = {
    "star": "star.jpg",
    "palm": "palm.jpg",
    "plantsville": "plastsville.jpg",
    "guarania": "guarania.jpg",
    "castle": "castle.jpg",
}

SCENES = {
    "shipwreck": "mainland_arrival.jpg",
    "boat": "mainland_boat.jpg",
    "snowfield": "snow_and_ice.jpg",
    "houses": "abandoned-houses-before-after.png",
    "wilderness": "new-regions-in-game.png",
}

SCREENS = {
    "shop": "10-shop.png",
    "equipped": "11-equipped.png",
    "panels": "panels-tablet.png",
    "world": "TileSet1.png",
}


def find_in_art(name):
    stem = re.sub(r"[^a-z0-9]", "", name.lower())
    for folder in (CA, HD):
        for f in os.listdir(folder):
            base = re.sub(r"[_ ]?sheet$", "", os.path.splitext(f)[0], flags=re.I)
            if re.sub(r"[^a-z0-9]", "", base.lower()) == stem:
                return os.path.join(folder, f)
    return None


def save_png(im, path):
    ensure(os.path.dirname(path))
    im.save(path, "PNG", optimize=True)


def save_jpg(im, path, quality=84):
    ensure(os.path.dirname(path))
    if im.mode == "RGBA":
        bg = Image.new("RGB", im.size, (14, 20, 16))
        bg.paste(im, mask=im.getchannel("A"))
        im = bg
    im.convert("RGB").save(path, "JPEG", quality=quality, optimize=True, progressive=True)


def main():
    for d in ("monsters", "npc", "items", "regions", "screens", "brand"):
        ensure(os.path.join(OUT, d))

    made, missing = 0, []

    for name, fname in SHEETS.items():
        src = find_in_art(name) or os.path.join(CA, fname)
        if not os.path.exists(src):
            src = os.path.join(HD, fname)
        if not os.path.exists(src):
            missing.append(name)
            continue
        if (SHEET_OVERRIDES.get(name) or {}).get("free"):
            im = portrait_from_sheet_free(src, 420)
        else:
            im = portrait_from_sheet(src, 420, wedges=(SHEET_OVERRIDES.get(name) or {}).get("wedges", False))
        save_png(im, os.path.join(OUT, "monsters", slug(name) + ".png"))
        made += 1

    for name, spec in SHEET_OVERRIDES.items():
        if name in SHEETS:
            continue
        src = os.path.join(CA, spec["file"]) if os.path.exists(os.path.join(CA, spec["file"])) else os.path.join(HD, spec["file"])
        if not os.path.exists(src):
            missing.append(name)
            continue
        save_png(portrait_from_sheet(src, 420, cell=spec.get("cell")),
                 os.path.join(OUT, "monsters", slug(name) + ".png"))
        made += 1

    for name, (fname, grid, cell) in SINGLE_ALPHA.items():
        src = os.path.join(DOWNLOADS, fname)
        if not os.path.exists(src):
            missing.append(name)
            continue
        save_png(portrait_from_alpha(src, 420, grid=grid, cell=cell),
                 os.path.join(OUT, "monsters", slug(name) + ".png"))
        made += 1

    for name, (kind, ref) in SINGLE_FILES.items():
        if kind == "fx":
            im = portrait_from_fx(ref, 420)
        else:
            im = portrait_from_file(ref, 420) if os.path.exists(ref) else None
        if im is None:
            missing.append(name)
            continue
        save_png(im, os.path.join(OUT, "monsters", slug(name) + ".png"))
        made += 1

    for name in NPCS:
        src = find_in_art(name)
        if not src:
            continue
        save_png(portrait_from_sheet(src, 360), os.path.join(OUT, "npc", slug(name) + ".png"))

    for key, fname in PLATES.items():
        src = os.path.join(HD, fname)
        if not os.path.exists(src):
            continue
        im = knock_out_white(Image.open(src).convert("RGBA"))
        im = trim(im, pad=0.01)
        if im.width > 560:
            r = 560 / im.width
            im = im.resize((560, int(im.height * r)), Image.LANCZOS)
        save_png(im, os.path.join(OUT, "items", key + ".png"))

    for key, fname in MAPS.items():
        src = os.path.join(HD, fname)
        if not os.path.exists(src):
            continue
        im = knock_out_white(Image.open(src).convert("RGBA"), white_thresh=238)
        im = trim(im, pad=0.02)
        if im.width > 900:
            r = 900 / im.width
            im = im.resize((900, int(im.height * r)), Image.LANCZOS)
        save_png(im, os.path.join(OUT, "regions", key + ".png"))

    for key, fname in SCENES.items():
        src = os.path.join(HD, fname)
        if not os.path.exists(src):
            continue
        im = Image.open(src).convert("RGB")
        if im.width > 1280:
            im = im.resize((1280, int(im.height * 1280 / im.width)), Image.LANCZOS)
        save_jpg(im, os.path.join(OUT, "screens", key + ".jpg"), 85)

    for key, fname in SCREENS.items():
        src = os.path.join(HD, fname)
        if not os.path.exists(src):
            continue
        im = Image.open(src).convert("RGB")
        if im.width > 1280:
            im = im.resize((1280, int(im.height * 1280 / im.width)), Image.LANCZOS)
        save_jpg(im, os.path.join(OUT, "screens", key + ".jpg"), 86)

    logo = Image.open(os.path.join(HD, "Plant-Shaman-Online-Logo.png")).convert("RGBA")
    logo = trim(logo, pad=0.01)
    r = 860 / logo.width
    save_png(logo.resize((860, int(logo.height * r)), Image.LANCZOS),
             os.path.join(OUT, "brand", "logo.png"))

    poster = Image.open(os.path.join(HD, "Plant-Shaman-Online-Poster.png")).convert("RGB")
    save_jpg(poster.resize((900, int(poster.height * 900 / poster.width)), Image.LANCZOS),
             os.path.join(OUT, "brand", "poster.jpg"), 88)

    print(f"monster portraits: {made}")
    if missing:
        print("no source art:", ", ".join(missing))


def portrait_from_sheet_free(path, height=420):
    im = Image.open(path).convert("RGBA")
    im = knock_out_white(im)
    im = fade_glow(plug_white_holes(keep_largest(im, keep_touching_parts=False)))
    return fit_height(trim(im), height)


if __name__ == "__main__":
    main()
