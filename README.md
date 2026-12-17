# Plant Shaman Online — world guide

An illustrated, static reference site for Plant Shaman Online: a play guide, a
49-entry bestiary, item tables, and a world atlas with all 78 NPCs.

Everything is plain HTML, CSS and ES modules — no build step and no runtime
dependencies.

## Preview

```bash
node server.mjs          # http://127.0.0.1:4173
```

Any static file server works; the pages fetch `data/*.json` at load, so opening
`index.html` directly from disk (`file://`) will leave the bestiary, item tables
and atlas empty.

## Pages

| Page | Contents |
|---|---|
| `index.html` | Overview, the three classes, region and bestiary teasers |
| `guide.html` | Character creation, controls, combat maths, classes, life skills, crafting, banking, travel, quests, factions, commands |
| `bestiary.html` | All 49 creatures with filters; click one for damage by armour, drops and spawn regions |
| `items.html` | Weapons, armour, food, materials, keys, ammunition and tools |
| `world.html` | 11 regions, the NPC directory, factions, chests and treasure |

## Where the data comes from

`tools/build_data.py` reads the game's own reference documents and content files
and writes `data/bestiary.json`, `data/items.json` and `data/world.json`:

- `Downloads/pso-reference-backup/` — MONSTERS.md, ITEMS.md, NPCS.md, WORLD-ATLAS.md
- `Downloads/plant-shaman-online/content/` — monsters.json, items.json, world.json

Re-run it after the game data changes:

```bash
python tools/build_data.py
```

## Where the art comes from

All of it is the game's own art — nothing is generated. `tools/extract_art.py`
cuts portraits from the painted sprite sheets and cut-outs from the HD asset
folders in `Downloads/HD Graphic PSO` and
`Downloads/plant-shaman-online/content/art`, and writes them to `assets/img/`:

- **monsters** — one frame from each `*_Sheet.png`; Wolf, Snow Demon and Stone
  Skull from the artist's facing sheets in `Downloads/`; Hellhound from its
  single HD file; Web and Illusionary Spikes from `content/art/fx-hd`
- **npc** — the same treatment for the named character sheets
- **items** — the painted inventory plates (weapons, armour, helms, shields, …)
- **regions** — the game's survey maps with the white background cut away
- **screens** — in-game UI and terrain screenshots
- **brand** — logo and poster

`tools/build_data.py` keeps two entries from `content/monsters.json` out of the
bestiary: Ratite (removed from the game) and Holy Shield (a spell, sold as the
Holy Shield Book — it now appears in the item tables' **Spell books** tab).

Re-run after adding art:

```bash
python tools/extract_art.py
```

Requires Python with Pillow, numpy and scipy.
