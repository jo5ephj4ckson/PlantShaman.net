# Plant Shaman Online: image and screenshot list

This is the full list of images the world guide needs to show Plant Shaman Online
as it is now (17 Dec 2026): the HD paper-doll client, the side-rail HUD, the new
character creation and loading screens, and the systems added since the first
captures.

Every image must come from the current build. No generated or AI art.

## Where the site stands

| Area | Already in the repo | Gap |
|---|---|---|
| Brand | `brand/logo.png`, `brand/mark.png`, `brand/poster.jpg` | All three come from the old poster. The game's current identity is the HD landscape title/loading art and the app icon. |
| In-game screens | 9 files in `assets/img/screens/` | Old captures and HD reference stills. None show the current HUD, HD paper doll, panel layout or loading flow. Replace all of them. |
| Bestiary | 49 creature cut-outs, all 49 matched | Art complete. Add in-world action shots if the bestiary gets feature banners. |
| NPCs | 40 cut-out files, 36 matched in `data/world.json` | 4 placed NPCs have no art: **Dantan, Earth Elemental, Kin, Missie**. 3 have art under another name: Krista → `christa.png`, Mirra → `mira.png`, Qieros → `qeiros.png` (fix the mapping first). |
| Items | 15 category plates, 12 shown on the Items page | No individual item icons or item tooltips. The game already holds painted HD icons for most items. |
| World | 4 region maps (Star, Plantsville, Guarania, Palm) + unused `castle.png` | 7 of the 11 atlas regions show the generic leaf placeholder. The current world also has Berkana, Brinkston, the Royal Castle and the New Player Spawn Area. |

The current game files also hold new material the site is not using yet:
`login-hd.jpg` and `loading-hd.jpg` (1536×1024 each), the app icon set, the full
world map and the painted HD item atlas (`content/art/items-hd`, 396 PNGs).

## Capture rules

- **Build:** current client, HD paper doll on (`window.PSO_CONFIG.paperdoll = "hd"`),
  enhanced graphics on (`/graphics on`, `/art on`), `/view seamless` unless the
  shot is the classic comparison. For rare setups (masterwork gear, all
  seasons, boss fights, a full quest chest, housing), use a local or admin
  test character, not the live economy.
- **Desktop size:** capture at 1600×900 (16:9) or larger (save 1920×1080 or
  2560×1440 for hero art). Browser at 100% zoom. Keep full-screen shots at
  one size so the site stays consistent.
- **UI shots:** open only the panels the shot is about. Let the world finish
  rendering (HD tiles, shadows and effects) before capturing. Keep chat clean
  and empty, or use neutral text.
- **Character:** one consistent guide character across gameplay shots (a
  high-level Shaman works well), with a clean name. Use one character per
  class for the three class cards.
- **Privacy and polish:** no e-mail addresses, passwords, real names, private
  whispers, staff tags, Admin Control Panel, debug overlays, FPS counters,
  browser tabs or bookmarks, desktop notifications, or cursor unless it
  points at something the caption explains. Do not use the old 28 Oct
  `public/screenshots/game-*.png` or the old header HUD.
- **Deliverables:** PNG masters plus web versions (JPG quality 82–85 or WebP,
  under about 350 KB for content images, under 600 KB for heroes). 16:9 scenes
  and UI; phones at 390×844 CSS pixels or larger. Keep originals in a folder
  outside the repo, or in `assets-src/`.
- **Captions:** for each shot, send one line: what is visible, who/where it
  is, and the build date. Alt text is written from that line.

Priority: **P0** = needed for accuracy, **P1** = needed for a complete guide,
**P2** = depth and polish.

Paths starting with `screens/` in the tables live under `assets/img/` (so
`screens/ui/title-login.jpg` means `assets/img/screens/ui/title-login.jpg`).

---

## 1. Brand and other non-screenshot images

These come from the current game's own files. No screenshot session is needed.

| Done | ID | Pri | Save as | Image needed | Notes |
|---|---|---|---|---|---|
| [ ] | BR-01 | P0 | `assets/img/brand/logo-current.png` | Current Plant Shaman Online wordmark, transparent background, 1600 px+ wide | Do not reuse the old `logo.png`. Ask the owner for the clean lockup and the leaf emblem. |
| [ ] | BR-02 | P0 | `assets/img/brand/mark-current.png` | Square leaf / plant emblem, transparent, 512×512 | Header, footer, loading fallback. |
| [ ] | BR-03 | P0 | `assets/img/brand/favicon.ico`, `favicon-32.png`, `apple-touch-icon.png` | Favicon and touch icons | Derive from the game's current `icons/icon-192.png` and `icon-512.png`. |
| [ ] | BR-04 | P0 | `assets/img/brand/key-art-login.jpg` | Current login/title key art without any UI | Source: `packages/client/public/assets/ui/login-hd.jpg` (1536×1024); ask for 2560 px+ version if it exists. |
| [ ] | BR-05 | P1 | `assets/img/brand/key-art-loading.jpg` | Current loading artwork without the progress bar | Source: `assets/ui/loading-hd.jpg` (1536×1024). |
| [ ] | BR-06 | P1 | `assets/img/brand/hero-16x9.jpg` | 16:9 crop/recomposition of the current key art with room for the hero headline | Needed if the home hero uses key art instead of a gameplay shot. |
| [ ] | BR-07 | P1 | `assets/img/brand/og-default.jpg` | 1200×630 social share card using the current key art and wordmark | Must read at thumbnail size. |
| [ ] | BR-08 | P1 | `assets/img/world/world-map.png` | Current full world map, optimised to about 1600 px wide | Source: current `docs/world_map.png` or regenerate from the current world data. Used on the home page and atlas header. |
| [ ] | BR-09 | P2 | `assets/img/brand/key-art-clean.jpg` | Text-free version of the current key art or a landscape banner from the artist | For responsive crops and article headers. |
| [ ] | BR-10 | P2 | `assets/img/brand/poster-current.jpg` | A current poster, only if one exists | Retire `brand/poster.jpg`; it is the old portrait poster. |

## 2. Start, onboarding and interface

| Done | ID | Pri | Save as | Shot to capture | Where it goes |
|---|---|---|---|---|---|
| [ ] | UI-01 | P0 | `screens/ui/title-login.jpg` | Live title/login screen with the current key art and login form. Empty fields; wait until the art and form are fully loaded. | Home "How to play", Play Guide opening. |
| [ ] | UI-02 | P0 | `screens/ui/loading.jpg` | Current loading screen at about 60–70% with its progress bar and label, over the loading artwork. | Home, Play Guide. |
| [ ] | UI-03 | P1 | `screens/ui/character-select.jpg` | Character list with 3–4 clean characters of different classes and the Select / Restore / Delete actions. | Play Guide "Before you begin". |
| [ ] | UI-04 | P0 | `screens/ui/character-create.jpg` | Current character creation: name, class choice, head/gender preview and the 50-point stat spread, filled in sensibly. | Home, Play Guide "Before you begin". |
| [ ] | UI-05 | P0 | `screens/ui/hud-overview.jpg` | In-game HUD with vitals top-left, left rail, chat box open and panels closed, over a scenic world view. | Home "The game", Play Guide "Controls". |
| [ ] | UI-06 | P0 | `screens/ui/panels-overview.jpg` | Play view with Inventory, Status (paper doll, equipment, stats) and Quests open, readable and uncluttered. | Home "The game". |
| [ ] | UI-07 | P1 | `screens/ui/panels-shamanism-map.jpg` | Play view with the Shamanism spell library, Hotkeys and Map/minimap panels open. | Play Guide "Fighting" and "Travel". |
| [ ] | UI-08 | P1 | `screens/ui/mobile-touch.jpg` | Phone-width capture showing the touch d-pad, action buttons and open panel. Raw capture or clean device frame. | Play Guide "Controls". |
| [ ] | UI-09 | P2 | `screens/ui/account-create.jpg` | "Create your account" state of the title screen, empty fields. | Only if the site shows the sign-up flow. |
| [ ] | UI-10 | P2 | `screens/ui/install-app.jpg` | Title screen showing the Install app line, or the desktop app window. | Only if the site promotes the PWA/desktop client. |

## 3. Home page, classes and headline actions

| Done | ID | Pri | Save as | Shot to capture | Where it goes |
|---|---|---|---|---|---|
| [ ] | HOME-01 | P0 | `screens/home/hero-world.jpg` | Scenic 16:9 gameplay: current HD graphics, seamless view, guide character at a recognisable landmark (Star square, Guarania bridge, Palm docks). Keep a quiet area for the headline. | Home hero. |
| [ ] | HOME-02 | P0 | `screens/home/hero-combat.jpg` | Hero combat: Shaman casting Wind Wave or Fireball at a Dragon or Emberfall Dragon, with HD spell effect, health bars and damage numbers. | Home hero alternate, Play Guide combat. |
| [ ] | HOME-03 | P0 | `screens/home/class-warrior.jpg` | Warrior in plate, helm, sword and shield, in-world. | Home class card, Play Guide classes. |
| [ ] | HOME-04 | P0 | `screens/home/class-shaman.jpg` | Shaman in robe with staff or orb, in-world. | Home class card, Play Guide classes. |
| [ ] | HOME-05 | P0 | `screens/home/class-adventurer.jpg` | Adventurer in leather with bow or sword, in-world. | Home class card, Play Guide classes. |
| [ ] | HOME-06 | P1 | `screens/home/action-fishing.jpg` | Fishing action at a lake or shore: pole, line and bobber clearly visible, with a splash or catch. | Home "Work", Play Guide life skills. |
| [ ] | HOME-07 | P1 | `screens/home/action-foraging.jpg` | Character gathering a wild plant (Spirit Herb, Mushrooms or similar) in the wilderness. | Home "Work", Play Guide Foraging. |
| [ ] | HOME-08 | P1 | `screens/home/paperdoll-gear.jpg` | Close character shot showing the current HD paper doll with wings, enchanted armour and a distinctive weapon, on a clean background. | Home "The kit", Items page. |

Class shots, HOME-03–05: use the same place, camera distance, time of day and
framing for all three, in a 4:5 or 1:1 crop. The current cards use faction
monster portraits; replace them with real player characters.

## 4. Play Guide

| Done | ID | Pri | Save as | Shot to capture | Where it goes |
|---|---|---|---|---|---|
| [ ] | GUIDE-01 | P0 | `screens/guide/start-signs.jpg` | New character on the starting screen with the tutorial signs, starter kit and a Slime nearby. | "Before you begin", "Your first hour". |
| [ ] | GUIDE-02 | P0 | `screens/guide/status-panel.jpg` | Status panel with equipped gear, paper doll, HP/SP/XP, core stats, faction and gold. | "Before you begin", "Classes & levels". |
| [ ] | GUIDE-03 | P1 | `screens/guide/skills-panel.jpg` | Skills panel showing weapon and life skills, masteries, and Abilities with Wing Flight Fly/Land. | "Life skills". |
| [ ] | GUIDE-04 | P1 | `screens/guide/combat-melee.jpg` | Melee hit on a monster with hit sparks, damage number and both health bars visible. | "Fighting". |
| [ ] | GUIDE-05 | P1 | `screens/guide/combat-ranged.jpg` | Character firing a bow/crossbow with arrows equipped at a monster in the wild. | "Fighting", "Healers and ammunition". |
| [ ] | GUIDE-06 | P1 | `screens/guide/spell-fireball.jpg` | Fireball in flight or hitting a monster. | "Spells". |
| [ ] | GUIDE-07 | P1 | `screens/guide/spell-wind-wave.jpg` | Wind Wave effect on a monster or group. | "Spells". |
| [ ] | GUIDE-08 | P1 | `screens/guide/spell-minor-heal.jpg` | Minor Heal cast on an injured character, with the heal effect visible. | "Spells". |
| [ ] | GUIDE-09 | P1 | `screens/guide/equipment-breakage.jpg` | Damaged or broken gear in combat or inventory, with its tooltip showing the condition. | "Fighting", "Crafting". |
| [ ] | GUIDE-10 | P1 | `screens/guide/quests-panel.jpg` | Quests panel plus an NPC dialogue asking for an errand (type `quest`). | "Quests". |
| [ ] | GUIDE-11 | P1 | `screens/guide/shop.jpg` | Current shop window with Buy / Sell / Repair and several item icons visible; shopkeeper behind it. | "Controls", "Money & storage". |
| [ ] | GUIDE-12 | P1 | `screens/guide/bank.jpg` | Bank window next to a banker, showing balance, deposit and withdraw. | "Money & storage". |
| [ ] | GUIDE-13 | P1 | `screens/guide/vault.jpg` | Vault or chest grid open with the player inventory beside it. | "Money & storage". |
| [ ] | GUIDE-14 | P1 | `screens/guide/mail.jpg` | Universal Mail compose or read window with neutral test text. | "Money & storage". |
| [ ] | GUIDE-15 | P1 | `screens/guide/crafting-cooking.jpg` | Cooking raw food at a stove or campfire, with progress and finished dish. | "Crafting". |
| [ ] | GUIDE-16 | P1 | `screens/guide/crafting-blacksmithing.jpg` | Repairing damaged gear at an anvil with the Blacksmith Hammer and a chunk; ideally a +N masterwork result. | "Crafting". |
| [ ] | GUIDE-17 | P1 | `screens/guide/crafting-alchemy.jpg` | Alchemy Lab with coloured sand/crystal and the potion result. | "Crafting", "Potions". |
| [ ] | GUIDE-18 | P1 | `screens/guide/crafting-carpentry.jpg` | Carpentry with saw and logs producing a chair, stool or table, with the finished piece placed nearby. | "Crafting". |
| [ ] | GUIDE-19 | P1 | `screens/guide/farming.jpg` | Tilled soil with crops at different growth stages and the character watering or harvesting. | "Crafting", "Life skills". |
| [ ] | GUIDE-20 | P1 | `screens/guide/fishing.jpg` | Current fishing pose at the water with angler, line and bobber clearly visible (can share with HOME-06). | "Life skills". |
| [ ] | GUIDE-21 | P1 | `screens/guide/fishing-winter-auger.jpg` | Frozen pond or lake, character fishing through a bored hole with the Ice Auger. | "Life skills", "Travel". |
| [ ] | GUIDE-22 | P1 | `screens/guide/foraging.jpg` | Foraging plants in the wild with the character picking one. | "Life skills". |
| [ ] | GUIDE-23 | P1 | `screens/guide/herbalism.jpg` | Dragging a foraged plant onto a weapon or armour, with the confirmation box (stat and chance) and an enchanted item marked ✿. | "Life skills", "Crafting". |
| [ ] | GUIDE-24 | P1 | `screens/guide/travel-boat.jpg` | Boat or battleship at a dock or sailing open water with the character aboard. | "Travel". |
| [ ] | GUIDE-25 | P1 | `screens/guide/travel-airship.jpg` | Airship on a landing pad or flying over the world. | "Travel". |
| [ ] | GUIDE-26 | P1 | `screens/guide/travel-portal.jpg` | Current fast-travel portal, recall point or Fast Travel window. | "Travel". |
| [ ] | GUIDE-27 | P1 | `screens/guide/quest-chest.jpg` | A named quest chest open with loot, or standing at its landmark. | "Quests". |
| [ ] | GUIDE-28 | P1 | `screens/guide/treasure-dig.jpg` | Character digging with a shovel on a hole, or the found treasure. | "Quests". |
| [ ] | GUIDE-29 | P1 | `screens/guide/factions.jpg` | A faction leader window with the "Give …'s Head" action, or the `/faction` status with the leader visible. | "Factions". |
| [ ] | GUIDE-30 | P1 | `screens/guide/wings-flight.jpg` | Winged character in bird form flying over a recognisable landscape. | "Life skills" / travel. |
| [ ] | GUIDE-31 | P1 | `screens/guide/graphics-compare.jpg` | Same spot, character and frame twice: enhanced graphics (✦) and classic (✧), side by side or as two labelled files. | "Controls". |
| [ ] | GUIDE-32 | P1 | `screens/guide/season-spring.jpg`, `season-summer.jpg`, `season-autumn.jpg`, `season-winter.jpg` | One fixed scenic location in each season; winter must show snow and frozen water. Deliver four 16:9 files. | Home / guide seasons strip. |
| [ ] | GUIDE-33 | P2 | `screens/guide/day-night-storm.jpg` | Two or three frames of the same spot at night, in rain and in a thunderstorm (lightning if possible). | Home / guide sky section. |
| [ ] | GUIDE-34 | P2 | `screens/guide/pvp.jpg` | PvP scene showing criminal/outlaw name colours or a faction fight. | "Factions". |
| [ ] | GUIDE-35 | P2 | `screens/guide/assassin-game.jpg` | Assassin Statue standings window during or after a round. | "Factions". |
| [ ] | GUIDE-36 | P2 | `screens/guide/casino-slots.jpg`, `casino-blackjack.jpg`, `casino-checkers.jpg` | The three casino games: slot machine window, blackjack table, checkers table. | "Factions" / small systems. |
| [ ] | GUIDE-37 | P2 | `screens/guide/guild-center.jpg` | Guild Center create or roster window with a clean test guild. | New section or "Money & storage". |
| [ ] | GUIDE-38 | P2 | `screens/guide/housing.jpg` | Deed placement preview on valid grass, and a finished small house exterior/interior. | New housing section. |
| [ ] | GUIDE-39 | P2 | `screens/guide/player-shop.jpg` | Player shop employee management panel with stock and register. | "Money & storage". |
| [ ] | GUIDE-40 | P2 | `screens/guide/auction-board.jpg` | Auction Board directory and a shop's live listings. | "Money & storage". |
| [ ] | GUIDE-41 | P2 | `screens/guide/vip-store.jpg` | VIP Store window showing the wing products and USD prices; no checkout page or account details. | Optional store section. |
| [ ] | GUIDE-42 | P2 | `screens/guide/pets.jpg` | Tamed pet following the character, or the pet/tame command UI. | "Life skills". |
| [ ] | GUIDE-43 | P2 | `screens/guide/commands-help.jpg` | `/help` output in the chat box with a clean message history. | "Commands". |
| [ ] | GUIDE-44 | P2 | `screens/guide/spell-gallery.jpg` | Composite of spell-book spells not shown above (Firebolt, Major Heal, Holy Shield, Meteor, Recall, etc.). | Only if a spell gallery is added. |

The old `screens/equipped.jpg`, `screens/shop.jpg`, `screens/shipwreck.jpg` and
`screens/panels.jpg` are replaced by UI-05, UI-06, GUIDE-11 and GUIDE-24/25.

## 5. World atlas

### Regions, maps and establishing shots

For each region, deliver:

- **Map:** `assets/img/regions/<slug>-map.png`: survey map of the current
  region, transparent or on one consistent dark background, 1200 px wide max.
  Source: current atlas or world data. Regenerate the four existing maps if
  their shape changed.
- **Scene:** `assets/img/screens/world/regions/<slug>.jpg`: 1600×900 in-game
  establishing shot with HUD hidden (`H`), current HD graphics, and the
  region's most recognisable landmark, NPC or creature visible.

| Done | Region (slug) | Map | Scene pri | What the scene must show |
|---|---|---|---|---|
| [ ] | Star (`star`) | Exists - refresh | P0 | Star town square or chapel, with dock or forest edge visible. Current HD look. |
| [ ] | Plantsville (`plantsville`) | Exists - refresh | P0 | Farm plots or orchard, windmill/thatch buildings, crops or livestock. |
| [ ] | Guarania (`guarania`) | Exists - refresh | P0 | Guarania's Mall or bridge and busy stone street. |
| [ ] | Palm City (`palm`) | Exists - refresh | P0 | Palms, docks and sea, with tavern, chapel or market. |
| [ ] | Emberfall (`emberfall`) | **Missing** | P0 | Ash fields / obsidian ground, ideally with the Emberfall Dragon or its lair. |
| [ ] | Royal Castle (`royal-castle`) | `castle.png` exists - review | P1 | Castle grounds, gate or throne room on the road from King's Highroad. |
| [ ] | Berkana (`berkana`) | **Missing** | P1 | Berkana town centre or distinctive building. |
| [ ] | Brinkston (`brinkston`) | **Missing** | P1 | Brinkston streets or harbour side. |
| [ ] | New Player Spawn Area (`new-player-spawn`) | **Missing** | P1 | Spawn plaza or portal where new characters arrive. |
| [ ] | Paradise (`paradise`) | **Missing** | P1 | Island beach, palms and warm-water cove. |
| [ ] | Sewers (`sewers`) | **Missing** | P1 | Brick tunnel, water channel and a rat or slime. |
| [ ] | River Strait (`river`) | **Missing** | P2 | River, reeds, ferry crossing or boats. |
| [ ] | Trade Road (`trade`) | **Missing** | P2 | Roadside stop, caravan camp or Restful Point. |
| [ ] | City (`city`) | **Missing** | P2 | Cobbled city street with lamps, bank or statue. |
| [ ] | Armory (`armory`) | **Missing** | P2 | Anvils, weapon racks and forge quarter. |

Current generated roads are optional scene cards (P2), 16:9 each:
`assets/img/screens/world/roads/{greenway,northwood-trail,westmarch-road,kings-highroad,berkana-road,sunward-road,coastline-path,saltmarsh-way}.jpg`.
Most valuable: King's Highroad (road to the Royal Castle and Emberfall),
Greenway (Spawn to Plantsville), Northwood Trail (Spawn to Star) and Sunward
Road (Plantsville to Palm City).

Optional landmark cards (P2, 800×500): Star Town Square and Chapel, Plantsville
Farm and Arena, Guarania Mall and Bridge, Palm Docks and Palm Chapel, the
Emberfall Dragon's lair, and Royal Castle gate. Add more only if the atlas gets
a landmark gallery.

### People, factions and NPC art

Refresh the atlas NPC list from the current build before shooting; names and
placements may have changed since the site's 78-NPC snapshot.

| Done | ID | Pri | Save as | Image needed | Notes |
|---|---|---|---|---|---|
| [ ] | WORLD-01 | P1 | `assets/img/npc/dantan.png`, `earth-elemental.png`, `kin.png`, `missie.png` | Current portraits for the four placed NPCs with no cut-out | 512 px tall, transparent PNG, cut from current sprites/sheets. If Earth Elemental uses a monster body, cut it from the current atlas. |
| [ ] | WORLD-02 | P1 | no new files | Fix the three alternate-name mappings: Krista → `christa.png`, Mirra → `mira.png`, Qieros → `qeiros.png` | Data fix, not an art request. |
| [ ] | WORLD-03 | P1 | `screens/world/factions/angela.jpg`, `trianus.jpg`, `corin.jpg` | In-game portraits of the three faction leaders in their current sprites, same framing (4:5 or 1:1) | Replaces relying only on Angela's cut-out on the Factions section. |
| [ ] | WORLD-04 | P2 | `screens/world/factions/faction-window.jpg` | Faction leader window open with a head turn-in option, or the faction standings reply | Factions section. |
| [ ] | WORLD-05 | P2 | `assets/img/items/icons/{adventurers-head,shamans-head,warriors-head}.png` | The three faction head items | Use the current item icons if not already covered by the item icon set. |

Unplaced names from the old NPC list (gods, unused townsfolk, developer/test
characters) need no images unless they are placed in the current build.

## 6. Bestiary

All 49 creature cut-outs exist in `assets/img/monsters/`. Keep them; refresh
only if the current game art changed.

| Done | ID | Pri | Save as | Shot to capture | Where it goes |
|---|---|---|---|---|---|
| [ ] | BEST-01..06 | P1 | `screens/bestiary/feature-{slug}.jpg` for `slime`, `imp`, `gryphon`, `yeti`, `dragon`, `emberfall-dragon` | One in-world action shot per featured creature, 3:2 or 16:9, clearly showing nameplate, HP bar and attack/spell effect | Home bestiary gallery, bestiary modal. |
| [ ] | BEST-07 | P1 | `screens/bestiary/boss-emberfall-dragon.jpg` | Full Emberfall Dragon fight with a caster or group, health bar and spell effects (can share with HOME-02) | Bestiary header, Play Guide "Your first hour". |
| [ ] | BEST-08 | P1 | `screens/bestiary/tier-1.jpg` … `tier-4.jpg` | One representative encounter per tier: T1 Slime/Sewers, T2 Orc/Imp/Giant Rat, T3 Yeti/Snow Serpent/Dragon, T4 Emberfall Dragon/Overlord/Death. Wide 1600×600 or 16:9. | Tier filter banners / guide. |
| [ ] | BEST-09 | P2 | `screens/bestiary/boss-{dragon,overlord,death,worldboss}.jpg` | Extra boss fight shots | Boss cards or modal. |
| [ ] | BEST-10 | P2 | `screens/bestiary/creature-{slug}.jpg` (49 files) | An in-world habitat/action shot for every creature | Only if the bestiary modal adds a second "in the wild" image. Not needed for launch. |

Drop-item icons come from the item icon set below; no separate art is needed.

## 7. Items and equipment

### Item icons from the current build

The game already has painted HD icons in `packages/client/public/assets/items-hd-*`
and `content/art/items-hd/` (396 PNGs, 466 mapped names). Extract them; do not
redraw them.

| Done | ID | Pri | Deliverable | Covers | Source sheets in `incoming/Item_Images/` |
|---|---|---|---|---|---|
| [ ] | ICON-01 | P1 | `assets/img/items/icons/{slug}.png` at 128×128 (2× for hover) | Every wearable and wielding item, potions, tools, seeds and common materials, about 100 icons | Weapons, Weapons2, Armor, Helms, Shields, Boots, Rings, Wings, Potions, Food, Tools, Seeds, Books, Orbs, Arrows, Crystals, Chunks, Sand, Keys |
| [ ] | ICON-02 | P2 | Same pattern | Full set: every item definition, plus dungeon/quest objects, deeds, furniture, damaged gear, costumes, miscellaneous and oddities | The remaining HD pages and `items-hd` manifest |
| [ ] | ICON-03 | P1 | `assets/img/items/icons.png` + `icons.json` | Single sprite sheet fallback if hundreds of files are too heavy | Use the game's atlas coordinates; include slug + display name per icon |

Icon needs: real transparent background (no white boxes), consistent trim and
padding, readable at 40–64 px in tables, and the name from the current item
data in the manifest. Do not use the old low-resolution letters/shapes from
dropped items.

### Item and equipment screenshots

| Done | ID | Pri | Save as | Shot to capture | Where it goes |
|---|---|---|---|---|---|
| [ ] | ITEM-01 | P1 | `screens/items/paperdoll-showcase.jpg` | Current HD paper doll in a full outfit with wings, helm, armour, weapon and shield, on a dark/clean backdrop or in-world (can share with HOME-08) | Items header, Home "The kit". |
| [ ] | ITEM-02 | P1 | `screens/items/tooltip-upgrades.jpg` | Inventory tooltip for an upgraded or enchanted item showing damage/defence, requirements and the +N and ✿ bonuses | Items page, Play Guide "Crafting". |
| [ ] | ITEM-03 | P1 | `screens/items/damaged-broken.jpg` | Inventory/Status showing pristine vs damaged and broken gear, or the repaired result | Items page, Play Guide "Crafting". |
| [ ] | ITEM-04 | P2 | `assets/img/items/categories/{weapons,armour,helms,shields,potions,food,tools,seeds,books,orbs,keys,arrows,wings,crystals}.png` | Refresh the 15 category plates from current HD art; show the three unused plates (keys, arrows, wings) | Items gallery. |
| [ ] | ITEM-05 | P2 | `screens/items/materials-lineup.jpg` | Chunks, crystals, sands, seeds and logs laid out in a grid for the crafting-materials section | Items page. |

## 8. Stretch and social (P2)

- Square (1080×1080) and vertical (1080×1920) social crops from the current
  key art and the home hero.
- A clean press/trailer still set: the top 10 screenshots without browser
  chrome or UI, full resolution, for media use.
- Seasonal home hero alternates: spring/summer/autumn/winter versions of
  HOME-01 at the same landmark.
- One "then and now" image only if the site gets a history page: classic
  original screen vs current remaster of the same spot (use GUIDE-32's classic
  frame).

## What not to send

- The old `packages/client/public/screenshots/game-1.png` / `game-2.png` (old
  header HUD) or crops from `Downloads/HD Graphic PSO` used by the existing
  site screens.
- Shots with the old 1024×768 tablet panel layout, old flat yellow paper doll,
  or non-HD sprites, unless the image is explicitly the classic comparison.
- Screenshots with browser chrome, other apps, watermarks, cursors left on
  empty space, loading half-rendered tiles, staff/admin UI, or private data.
- Any image the game does not render, including AI-generated "concept" art.

## Minimum set to launch accurately (P0 only)

1. BR-01 to BR-04, BR-06: current logo/mark, icons, login key art and 16:9
   hero art.
2. UI-01, UI-02, UI-04, UI-05, UI-06: title, loading, character creation, HUD
   and panel overview.
3. HOME-01 to HOME-05: scenic hero and the three class cards.
4. GUIDE-01, GUIDE-02: starting screen and Status panel.
5. Region scenes for Star, Plantsville, Guarania, Palm City and Emberfall;
   maps for Emberfall at minimum.
6. Item icon set ICON-01 (or ICON-03).
