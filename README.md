# Plant Shaman Online: official world guide

An illustrated, static reference site for Plant Shaman Online: a play guide, a
48-entry bestiary, item tables (425 items and 33 world objects), and a world
atlas with 42 placed NPCs.

Everything is plain HTML, CSS and ES modules: no build step and no runtime
dependencies.

## Preview

```bash
node server.mjs          # http://127.0.0.1:4173
```

Any static file server works. The pages fetch `data/*.json` at load, so opening
`index.html` directly from disk (`file://`) leaves the bestiary, item tables,
world atlas and item icons empty.

## Build the deploy folder

`sites-manifest.json` serves the site from `dist/`. Build it with:

```bash
node tools/build_dist.mjs
```

The script deletes and recreates `dist/` with only public files: the HTML pages,
`data/*.json`, `assets/css`, `assets/js`, and `assets/img` (WebP images plus the
browser icons and social card). It leaves out `assets/originals`, `tools`,
`README.md`, and the build-only `image-sizes.json`. `dist/` is ignored by git.
The worker stays in `sites/worker.mjs`, as `sites-manifest.json` expects.
Canonical links, social tags and `sitemap.xml` use `https://plantshaman.net`.
`dist/` also gets `robots.txt` and the `404.html` page.

## Pages

| Page | Contents |
|---|---|
| `index.html` | Overview, the three classes, region and bestiary teasers |
| `guide.html` | Character creation, controls, combat maths, classes, life skills, crafting, banking, travel, quests, factions, commands |
| `bestiary.html` | All 48 creatures with filters; click one for damage by armour, drops and spawn regions |
| `items.html` | Weapons, armour, food, materials, keys, ammunition and tools |
| `world.html` | 11 regions, the NPC directory, factions, chests and treasure |
| `downloads.html` | Windows and Android app downloads, install steps and browser play |

## Tools

The Python tools need Python 3.10 or newer and the packages in
`requirements.txt`:

```bash
pip install -r requirements.txt
```

The tools look for the game in the sibling folder `../plant-shaman-online` by
default. On another PC, pass `--game /path/to/plant-shaman-online` or set the
`PSO_GAME` environment variable. `extract_art.py` also needs the HD art folder:
pass `--hd /path/to/HD Graphic PSO` or set `PSO_HD`. Both tools stop with a
clear message when a folder is missing.

## Where the data comes from

`tools/build_data.py` reads the game's reference documents and content files and
writes `data/bestiary.json`, `data/items.json` and `data/world.json`:

- `plant-shaman-online/docs/reference/`: MONSTERS.md, ITEMS.md, NPCS.md, WORLD-ATLAS.md
- `plant-shaman-online/content/`: monsters.json, items.json, monster-regions.json

Regenerate the game's reference docs first, then rebuild the site data:

```bash
cd ../plant-shaman-online && npm run docs
cd ../PlantShaman.net && python tools/build_data.py
```

On another PC:

```bash
python tools/build_data.py --game "D:/Games/plant-shaman-online"
# or: PSO_GAME="D:/Games/plant-shaman-online" python tools/build_data.py
```

Wild spawns and regions come from `content/monster-regions.json`, which can be
newer than the generated `MONSTERS.md`. `build_data.py` also reads
`assets/img/image-sizes.json` so the JSON carries the WebP art paths and pixel
sizes. Entries in `monsters.json` that are not creatures stay out of the
bestiary: Ratite (removed from the game), Holy Shield (a spell, sold as the Holy
Shield Book), and Web and Illusionary Spikes (spell effects). Unplaced NPCs and
internal map-object names stay out of the world and item tables.

## Where the art comes from

All of it is the game's own art. Nothing is generated. The original files live
in `assets/originals/img/`. That folder is not deployed. The public WebP files
live in `assets/img/` and are built with:

```bash
python tools/optimize_images.py
```

The script resizes each image to about twice its displayed size, keeps
transparency, writes `assets/img/image-sizes.json`, and updates the item icon
paths in `assets/img/items/icons.json`. Browser icons and the social card stay
in their original formats.

`tools/extract_art.py` cuts some of the source art from the game library:

- **monsters**: one frame from each sprite sheet, plus the artist's facing sheets
- **npc**: the same treatment for named character sheets
- **items**: the painted category plates
- **regions**: the game's survey maps with the white background cut away
- **screens**: a few scene and UI images
- **brand**: logo and poster

It writes the raw PNG/JPG files to `assets/originals/img/`. Run
`tools/optimize_images.py` after it.

`extract_art.py` does **not** create every image used on the site. It does not
create the item icons or `assets/img/items/icons.json`, the region scene
screenshots in `screens/world/regions/`, the UI and guide screenshots, the full
world map, the social card or favicons/app icons, or the key-art crops. Those
files are kept in `assets/originals/img/` and converted by
`tools/optimize_images.py`.

Example on another PC:

```bash
python tools/extract_art.py --game "D:/Games/plant-shaman-online" --hd "D:/Games/HD Graphic PSO"
python tools/optimize_images.py
```
