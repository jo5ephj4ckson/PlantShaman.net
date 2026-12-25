# Plant Shaman Online: world guide

An illustrated, static reference site for Plant Shaman Online: a play guide, a
48-entry bestiary, item tables (425 items and 42 world objects), and a world
atlas with all 78 NPCs.

Everything is plain HTML, CSS and ES modules: no build step and no runtime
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
| `bestiary.html` | All 48 creatures with filters; click one for damage by armour, drops and spawn regions |
| `items.html` | Weapons, armour, food, materials, keys, ammunition and tools |
| `world.html` | 11 regions, the NPC directory, factions, chests and treasure |
| `downloads.html` | Windows and Android app downloads, install steps and browser play |

## Where the data comes from

`tools/build_data.py` reads the game's own reference documents and content files
and writes `data/bestiary.json`, `data/items.json` and `data/world.json`:

- `Downloads/plant-shaman-online/docs/reference/`: MONSTERS.md, ITEMS.md, NPCS.md, WORLD-ATLAS.md
- `Downloads/plant-shaman-online/content/`: monsters.json, items.json, world.json

Regenerate the game's reference docs first, then rebuild the site data:

```bash
cd ../plant-shaman-online && npm run docs
python tools/build_data.py
```

## Where the art comes from

All of it is the game's own art. Nothing is generated. `tools/extract_art.py`
cuts portraits from the painted sprite sheets and cut-outs from the HD asset
folders in `Downloads/HD Graphic PSO` and
`Downloads/plant-shaman-online/content/art`, and writes them to `assets/img/`:

- **monsters**: one frame from each `*_Sheet.png`; Wolf, Snow Demon and Stone
  Skull from the artist's facing sheets in `Downloads/`; Hellhound from its
  single HD file
- **npc**: the same treatment for the named character sheets
- **items**: the painted category plates and the 128 px HD item icons
- **regions**: the game's survey maps with the white background cut away
- **screens**: in-game UI, region scenes and guide screenshots
- **brand**: favicon, app icons, key art, poster and social card

`tools/build_data.py` keeps entries from `content/monsters.json` out of the
bestiary: Ratite (removed from the game), Holy Shield (a spell, sold as the
Holy Shield Book; it now appears in the item tables' **Books** tab), and Web
and Illusionary Spikes (spell effects, not creatures).

Re-run after adding art:

```bash
python tools/extract_art.py
```

Requires Python with Pillow, numpy and scipy.
