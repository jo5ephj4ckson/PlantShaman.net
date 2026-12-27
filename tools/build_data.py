"""Build the site's JSON from the PSO reference docs + game content files."""

import argparse
import json
import os
import re
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def resolve_paths():
    """Find the game folder from --game, PSO_GAME, or the sibling folder."""
    parser = argparse.ArgumentParser(description="Build data/*.json from the Plant Shaman Online game files.")
    parser.add_argument("--game", default=os.environ.get("PSO_GAME"),
                        help="Path to the plant-shaman-online folder (or set PSO_GAME).")
    parser.add_argument("--reference", default=os.environ.get("PSO_REFERENCE"),
                        help="Path to the reference docs (default: GAME/docs/reference).")
    args = parser.parse_args()
    game = args.game or os.path.join(os.path.dirname(ROOT), "plant-shaman-online")
    game = os.path.abspath(game)
    if not os.path.isdir(game):
        raise SystemExit(
            "Game folder not found: " + game + "\n"
            "Pass --game /path/to/plant-shaman-online or set PSO_GAME."
        )
    ref = args.reference or os.environ.get("PSO_REFERENCE") or os.path.join(game, "docs", "reference")
    ref = os.path.abspath(ref)
    if not os.path.isdir(ref):
        raise SystemExit(
            "Reference docs not found: " + ref + "\n"
            "Run 'npm run docs' in the game folder, or pass --reference /path/to/reference."
        )
    return game, ref


GAME, REF = resolve_paths()
DATA = os.path.join(ROOT, "data")

IMG_ROOT = os.path.join(ROOT, "assets", "img")
SIZES_PATH = os.path.join(IMG_ROOT, "image-sizes.json")
SIZES = json.load(open(SIZES_PATH, encoding="utf-8")) if os.path.exists(SIZES_PATH) else {}


def has_img(rel):
    return bool(rel) and os.path.exists(os.path.join(IMG_ROOT, rel))


def img_size(rel):
    info = SIZES.get(rel, {})
    return info.get("w"), info.get("h")


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def strip_md(s):
    """[Axe](#axe) -> Axe, **bold** -> bold, `code` -> code."""
    s = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", s)
    s = s.replace("**", "").replace("__", "")
    s = re.sub(r"`([^`]*)`", r"\1", s)
    return s.replace("\\", "").strip()


def table_rows(block):
    rows = []
    for line in block.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [strip_md(c.strip()) for c in line.strip("|").split("|")]
        if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
            continue
        rows.append(cells)
    return rows


def split_sections(text, level="## "):
    out = {}
    for chunk in re.split(r"\n" + re.escape(level), text):
        head, _, body = chunk.partition("\n")
        out[head.strip().rstrip("\r")] = body
    return out


def clean(text):
    return re.sub(r"\s+", " ", text.replace("\r", "")).strip()


# Entries in monsters.json that the site should not present as creatures:
# Ratite was cut from the game; Holy Shield, Web and Illusionary Spikes are
# spells or spell effects, not monsters.
NOT_MONSTERS = {
    "Ratite": "removed from the game",
    "Holy Shield": "a spell book item and spell, not a creature",
    "Web": "a spell effect, not a creature",
    "Illusionary Spikes": "a spell effect, not a creature",
}

# Correct spellings for names the reference docs misspell.
DISPLAY_NAMES = {
    "Assasin": "Assassin",
}


# Friendly names for the regions in the game's current monster-regions.json.
REGION_LABELS = {
    "spawn": "New Player Spawn Area",
    "plantsville": "Plantsville",
    "palm": "Palm City",
    "brinkston": "Brinkston",
    "guarania": "Guarania",
    "star": "Star",
    "castle": "Royal Castle",
    "berkana": "Berkana",
    "paradise": "Paradise",
    "graveyard": "The Graveyard",
    "spawn-plantsville": "Greenway",
    "spawn-star": "Northwood Trail",
    "spawn-guarania": "Westmarch Road",
    "spawn-brinkston": "Saltmarsh Way",
    "plantsville-berkana": "Berkana Road",
    "plantsville-palm": "Sunward Road",
    "berkana-paradise": "Coastline Path",
    "star-castle": "King's Highroad",
    "lane-palm-brinkston": "Southern Reach",
    "lane-palm-paradise": "Eastern Sound",
}


def wild_spawns_by_monster():
    """Count the current overworld spawn points and regions per monster."""
    path = os.path.join(GAME, "content", "monster-regions.json")
    if not os.path.exists(path):
        return {}, {}
    maps = json.load(open(path, encoding="utf-8")).get("maps", {})
    points = Counter()
    regions = {}
    for screen in maps.values():
        base = screen.get("monster")
        label = REGION_LABELS.get(screen.get("region"), screen.get("region"))
        for place in screen.get("from", []):
            monster = place[3] if len(place) > 3 else base
            if not monster:
                continue
            points[monster] += 1
            regions.setdefault(monster, Counter())[label] += 1
    return points, regions


def parse_monsters():
    text = open(os.path.join(REF, "MONSTERS.md"), encoding="utf-8").read()
    monster_json = json.load(open(os.path.join(GAME, "content", "monsters.json"), encoding="utf-8"))
    regional_points, regional_regions = wild_spawns_by_monster()
    summary = table_rows(text.split("## Summary")[1].split("## Monsters")[0])
    cols = [c.lower() for c in summary[0]]
    summary_map = {}
    for row in summary[1:]:
        name = re.sub(r"^\[|\]\(.*$", "", row[0])
        summary_map[name] = dict(zip(cols, row))

    sections = split_sections(text.split("## Monsters", 1)[1], "### ")
    monsters = []
    for name, body in sections.items():
        name = clean(name)
        if not name or name in NOT_MONSTERS:
            continue
        source_name = name
        name = DISPLAY_NAMES.get(name, name)
        stats = table_rows(body)
        row = summary_map.get(source_name, {})
        entry = {
            "name": name,
            "slug": slug(name),
            "hp": int(row.get("hp", 0)) if str(row.get("hp", "")).isdigit() else 0,
            "attack": int(row.get("attack", 0)) if str(row.get("attack", "")).isdigit() else 0,
            "defense": int(row.get("defense", 0)) if str(row.get("defense", "")).isdigit() else 0,
            "exp": int(row.get("xp", 0)) if str(row.get("xp", "")).isdigit() else 0,
            "aggressive": "yes" in row.get("aggressive", "").lower(),
            "notices": clean(row.get("notices at", "")),
            "spawns": int(re.sub(r"[^0-9]", "", row.get("spawns", "0")) or 0),
        }
        # size + description from the stats table
        if len(stats) > 1 and len(stats[1]) >= 7:
            entry["size"] = clean(stats[1][5])
            entry["behaviour"] = clean(stats[1][6])
        drops = re.search(r"- \*\*Drops:\*\* (.+)", body)
        drop_list = []
        if drops:
            raw_drops = clean(drops.group(1)).rstrip(".")
            if raw_drops and raw_drops.lower() != "nothing":
                # Split between entries (a closing bracket then a comma), not inside
                # names such as "Damaged Sword, Broad".
                for part in re.split(r"(?<=\)),\s*", raw_drops):
                    part = clean(part).lstrip(", ")
                    m = re.match(r"(.+?) \(1 in (\d+)\)$", part)
                    if m:
                        drop_list.append({"item": m.group(1), "chance": int(m.group(2))})
                    elif part:
                        drop_list.append({"item": part, "chance": None})
        entry["drops"] = drop_list

        damage = {}
        dmg = re.search(r"- \*\*Damage per hit to you:\*\* (.+)", body)
        if dmg:
            for piece in dmg.group(1).split("·"):
                m = re.match(r"\s*armour (\d+): ([\d–-]+)", piece.strip())
                if m:
                    damage[m.group(1)] = m.group(2)
        entry["damage"] = damage

        spawn_line = re.search(r"- \*\*Spawns:\*\* (.+)", body)
        regions = Counter()
        if spawn_line:
            for place in re.findall(r"\(([^)]{3,60})\)", spawn_line.group(1)):
                place = clean(place)
                if "[" in place or place.startswith("x") or place.startswith("("):
                    continue
                if re.search(r"blank|admin", place, re.I):
                    continue
                regions[place.rstrip(".")] += 1
        # The game's regional placement (Dec 2026) is newer than MONSTERS.md.
        if name in regional_points:
            entry["spawns"] = regional_points[name]
            entry["regions"] = [r for r, _ in regional_regions[name].most_common()]
        else:
            entry["regions"] = [r for r, _ in regions.most_common(4)]

        content = monster_json.get(source_name, {})
        entry["level"] = content.get("level")
        entry["tier"] = content.get("tier")
        entry["dynamic"] = bool(content.get("dynamic"))
        entry["chat"] = content.get("chat", [])
        art_rel = f"monsters/{slug(name)}.webp"
        if has_img(art_rel):
            entry["art"] = art_rel
            entry["artW"], entry["artH"] = img_size(art_rel)
        else:
            entry["art"] = None
        monsters.append(entry)

    monsters.sort(key=lambda m: (m["level"] or 0, m["name"]))
    return {"monsters": monsters}


def parse_items():
    text = open(os.path.join(REF, "ITEMS.md"), encoding="utf-8").read()
    items = json.load(open(os.path.join(GAME, "content", "items.json"), encoding="utf-8"))
    levels = {name.lower(): v.get("reqLevel") for name, v in items.items()}

    sections = split_sections(text, "## ")
    out = []
    # Technical map markers and internal object names, not player-facing items.
    INTERNAL_OBJECTS = {
        "AirshipPic", "BoatPic", "Exit", "Exit2", "cloud",
        "LEFT RAY", "RIGHT RAY", "ON Switch", "Open Switch Door",
    }

    def value_of(name):
        v = items.get(name)
        val = v.get("value") if v else None
        return str(val) if val is not None else "-"

    for title, body in sections.items():
        title = clean(title)
        if title == "Contents":
            continue
        names = [clean(h) for h in re.findall(r"^### (.+)$", body, re.M)]
        rows = table_rows(body)
        header = rows[0] if rows else []
        data = [r for r in rows[1:] if len(r) == len(header)] if rows else []

        # Top-level summary tables win over the per-item sections beside them.
        if data and "Object" in header[0]:
            data = [r for r in data if r[0] not in INTERNAL_OBJECTS]
            out.append({
                "id": slug(title),
                "title": title,
                "columns": header,
                "rows": data,
            })
            continue
        if data and "Item" in header[0]:
            if title in ("Weapons and tools", "Armour and accessories"):
                idx = header.index("Value") if "Value" in header else len(header) - 1
                header = header[:idx] + ["Level"] + header[idx:]
                upgraded = []
                for r in data:
                    raw_name = re.sub(r"^\[|\]\(.*$", "", r[0]).lower()
                    lvl = levels.get(raw_name)
                    raw = r[:idx] + ([str(lvl)] if lvl else ["-"]) + r[idx:]
                    upgraded.append(raw)
                data = upgraded
            out.append({
                "id": slug(title),
                "title": title,
                "columns": header,
                "rows": data,
            })
            continue

        if not names:
            continue
        # Per-item sections: rows come from the game's item data.
        if title == "Food and potions":
            cols = ["Item", "Effect", "Value"]
            data = []
            for n in names:
                v = items.get(n) or {}
                hp = (v.get("heal") or {}).get("hp")
                sp = (v.get("heal") or {}).get("sp")
                parts = []
                if hp:
                    parts.append(f"+{hp[0]}-{hp[0] + hp[1] - 1} HP")
                if sp:
                    parts.append(f"+{sp[0]}-{sp[0] + sp[1] - 1} SP")
                data.append([n, ", ".join(parts) or "-", value_of(n)])
        elif title == "Books":
            cols = ["Item", "Teaches", "Value"]
            data = []
            for n in names:
                spell = re.sub(r"\s*(Spell\s+)?[Bb]ook$", "", n).strip()
                data.append([n, spell, value_of(n)])
        else:
            cols = ["Item", "Kind", "Value"]
            data = [[n, (items.get(n) or {}).get("kind") or "-", value_of(n)] for n in names]
        out.append({"id": slug(title), "title": title, "columns": cols, "rows": data})
    return {"sections": out}


REGION_ART = {
    "star": "regions/star.webp",
    "palm": "regions/palm.webp",
    "plantsville": "regions/plantsville.webp",
    "guarania": "regions/guarania.webp",
    "emberfall": "regions/emberfall-map.webp",
}

REGION_SCENE = {
    slug: f"screens/world/regions/{slug}.webp"
    for slug in ("armory", "city", "emberfall", "guarania", "palm", "paradise",
                 "plantsville", "river", "sewers", "star", "trade")
}

# NPCs whose art files use a different spelling from the display name.
NPC_ART_ALIASES = {
    "Krista": "christa",
    "Mirra": "mira",
    "Qieros": "qeiros",
}

REGION_COPY = {
    "star": ("The High Town", "A northern town far from Spawn Point, with a chapel, bank, farm, fishing docks and shops around the Star Forest. Its wilds are high-level hunting grounds."),
    "plantsville": ("Farming Country", "Thatch, orchards and lumber yards. Plantsville is the farming and carpentry heart of the world, with soil to till, trees to fell and a prison nobody talks about."),
    "guarania": ("The Old Kingdom", "Guarania's mall, bridge and outskirts are the busiest crossroads in the game: a walled town of merchants, an alchemist, a blacksmith and the road to the Royal Castle."),
    "palm": ("Palm City", "White sand, docks and a merchant quarter. Palm is where the boats come in, the trading is sharpest and the monsters are a step above the mainland."),
    "trade": ("Trade Road", "The long haul between towns: caravans, bandits and the roadside camps that grew up around them."),
    "river": ("The River Strait", "Water, reeds and the ferry crossings. Boats and battleships launch here, and fishing is the local trade."),
    "city": ("The City", "Cobbled streets, lamps and five kinds of trouble after dark. The city's alleys hide more than the guards admit."),
    "emberfall": ("Emberfall", "Ash, obsidian and things that were dragons. Emberfall is the endgame region: the Emberfall Dragon and its brood guard the best gear in the game."),
    "sewers": ("The Sewers", "Brick tunnels under the towns, thick with rats, slimes and worse. Benolio the healer keeps a post down here for a reason."),
    "paradise": ("Paradise", "An island of palms and warm water reached by boat. Quiet, pretty, and full of creatures that would like to keep it that way."),
    "armory": ("The Armory", "Racks, anvils and the smell of oil. The armory quarter is where smiths repair damaged gear and fighters compare blades."),
}


def parse_world():
    text = open(os.path.join(REF, "WORLD-ATLAS.md"), encoding="utf-8").read()
    regions_block = text.split("## Regions")[1].split("### ")[0]
    rows = table_rows(regions_block)
    header = [c.lower() for c in rows[0]]
    regions = []
    generated = {}
    for row in rows[1:]:
        d = dict(zip(header, row))
        name = re.sub(r"^\[|\]\(.*$", "", d["region"])
        name = clean(name)
        key = slug(name.split(" (")[0])
        if "generated" in name.lower():
            g = generated.setdefault(key, {"screens": 0, "monsters": 0, "npcs": 0})
            g["screens"] += int(d.get("screens", 0) or 0)
            g["monsters"] += int(d.get("monsters", 0) or 0)
            g["npcs"] += int(d.get("npcs", 0) or 0)
            continue
        if key not in REGION_COPY:
            continue
        art = REGION_ART.get(key)
        scene = REGION_SCENE.get(key)
        title, copy = REGION_COPY.get(key, (name, ""))
        art_ok = art if has_img(art) else None
        scene_ok = scene if has_img(scene) else None
        regions.append({
            "name": name,
            "slug": key,
            "title": title,
            "copy": copy,
            "screens": int(d.get("screens", 0)),
            "onFoot": int(d.get("on foot", 0)),
            "monsters": int(d.get("monsters", 0)),
            "npcs": int(d.get("npcs", 0)),
            "art": art_ok,
            "artW": img_size(art_ok)[0] if art_ok else None,
            "artH": img_size(art_ok)[1] if art_ok else None,
            "scene": scene_ok,
            "sceneW": img_size(scene_ok)[0] if scene_ok else None,
            "sceneH": img_size(scene_ok)[1] if scene_ok else None,
        })

    for region in regions:
        extra = generated.get(region["slug"])
        if extra:
            region["screens"] += extra["screens"]
            region["monsters"] += extra["monsters"]
            region["npcs"] += extra["npcs"]

    # landmarks per region from the per-screen atlas
    sections = split_sections(text, "### ")
    for region in regions:
        block = ""
        for head, body in sections.items():
            if clean(head).lower() == region["name"].lower():
                block = body
                break
        names, npcs = [], []
        for row in table_rows(block)[1:]:
            if len(row) < 6:
                continue
            screen, label = row[1], row[5]
            if label and label not in ("–", "-"):
                npcs.extend([n.strip() for n in label.split(",")])
            if screen and screen not in ("–", "-") and screen not in names:
                names.append(screen)
        seen, landmarks = set(), []
        for n in names:
            n = re.sub(r"^\(\s*blank\s*\)\s*", "", n, flags=re.I).strip()
            if not n or len(n) > 34 or re.match(r"^x[0-9a-z]+$", n.lower()):
                continue
            if n.lower() in seen:
                continue
            seen.add(n.lower())
            landmarks.append(n)
        region["landmarks"] = landmarks[:6]
        services = set()
        for n in npcs:
            n = re.split(r" – | - ", n)[0].strip()
            n = re.sub(r"^\(\s*blank\s*\)\s*", "", n, flags=re.I).strip()
            if n and not re.match(r"^x[0-9a-z]+$", n.lower()):
                services.add(n)
        region["services"] = sorted(services)[:8]

    # NPC directory
    npc_text = open(os.path.join(REF, "NPCS.md"), encoding="utf-8").read()
    npc_sections = split_sections(npc_text.split("## NPCs", 1)[1], "### ")
    npc_block = npc_text.split("## Summary")[1].split("## NPCs")[0]
    rows = table_rows(npc_block)
    header = [c.lower() for c in rows[0]]
    npcs = []
    for row in rows[1:]:
        d = dict(zip(header, row))
        name = re.sub(r"^\[|\]\(.*$", "", d["npc"])
        name = clean(name)
        where = clean(d.get("where", ""))
        places = []
        for place in re.findall(r"\(([^)]{2,50})\)", where):
            place = clean(place)
            # skip screen codes and stray dialogue lines caught in parentheses
            if place.startswith("x") or re.search(r"[!?]", place):
                continue
            if not re.search(r"[A-Za-z]", place) or place.lower().startswith("not placed"):
                continue
            if place not in places:
                places.append(place)
        # Skip NPCs the game has not placed anywhere yet.
        if not places:
            continue
        art_slug = NPC_ART_ALIASES.get(name, slug(name))
        art_rel = f"npc/{art_slug}.webp"

        # per-NPC section: current quest, spoken line, shop stock
        body = npc_sections.get(name, "")
        quest = None
        m = re.search(r"\*\*Current quest:\*\*\s*(.+)", body)
        if m:
            quest = clean(strip_md(m.group(1)))
        talk = None
        for line in body.splitlines():
            line = line.strip()
            if line.startswith("- _") and line.endswith("_") and len(line) > 44:
                text = strip_md(line[3:-1]).strip()
                if text.lower().startswith(("name:", "name :")):
                    continue
                if talk is None or len(text) > len(talk):
                    talk = text
        sells, buys = [], []
        for tbl in re.findall(r"(?:^\|.*\n)+", body, re.M):
            rows_t = table_rows(tbl)
            if len(rows_t) < 2:
                continue
            head = [c.lower() for c in rows_t[0]]
            if head[0].startswith("sells") and len(head) > 1:
                sells = [[r[0], r[1]] for r in rows_t[1:] if len(r) > 1][:14]
            elif head[0].startswith("buys") and len(head) > 1:
                buys = [[r[0], r[1]] for r in rows_t[1:] if len(r) > 1][:14]

        has_art = has_img(art_rel)
        npcs.append({
            "name": name,
            "slug": slug(name),
            "role": clean(d.get("role", "")),
            "places": places[:3],
            "where": where,
            "quest": quest,
            "talk": talk,
            "sells": sells,
            "buys": buys,
            "art": art_rel if has_art else None,
            "artW": img_size(art_rel)[0] if has_art else None,
            "artH": img_size(art_rel)[1] if has_art else None,
        })
    return {"regions": regions, "npcs": npcs}


def main():
    os.makedirs(DATA, exist_ok=True)
    bestiary = parse_monsters()
    items = parse_items()
    world = parse_world()
    json.dump(bestiary, open(os.path.join(DATA, "bestiary.json"), "w", encoding="utf-8"), indent=1)
    json.dump(items, open(os.path.join(DATA, "items.json"), "w", encoding="utf-8"), indent=1)
    json.dump(world, open(os.path.join(DATA, "world.json"), "w", encoding="utf-8"), indent=1)
    print("monsters:", len(bestiary["monsters"]), "with art:", sum(1 for m in bestiary["monsters"] if m["art"]))
    print("item sections:", [(s["title"], len(s["rows"])) for s in items["sections"]])
    print("left out of bestiary:", ", ".join(NOT_MONSTERS))
    print("regions:", len(world["regions"]), "npcs:", len(world["npcs"]),
          "with art:", sum(1 for n in world["npcs"] if n["art"]))


if __name__ == "__main__":
    main()
