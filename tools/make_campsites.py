#!/usr/bin/env python3
"""Generate Stillground's biome-specific campsite structures and data files."""
import gzip
import json
import pathlib
import struct

DATA = pathlib.Path("src/main/resources/data/stillground")
DATA_VERSION = 5023

CAMPS = {
    "forest": (["forest", "birch_forest", "flower_forest", "dark_forest", "old_growth_birch_forest"],
               ["coarse_dirt", "dirt", "podzol"], "oak_log"),
    "taiga": (["taiga", "old_growth_pine_taiga", "old_growth_spruce_taiga"],
              ["podzol", "coarse_dirt", "podzol"], "spruce_log"),
    "plains": (["plains", "sunflower_plains"], ["coarse_dirt", "dirt", "dirt_path"], "oak_log"),
    "snowy": (["snowy_plains", "snowy_taiga"], ["coarse_dirt", "snow_block", "coarse_dirt"], "spruce_log"),
}


def text(value):
    encoded = value.encode()
    return struct.pack(">H", len(encoded)) + encoded


def tag(value):
    if isinstance(value, int):
        return 3, struct.pack(">i", value)
    if isinstance(value, str):
        return 8, text(value)
    if isinstance(value, list):
        items = [tag(item) for item in value]
        kind = items[0][0] if items else 0
        return 9, struct.pack(">bi", kind, len(items)) + b"".join(payload for _, payload in items)

    payload = b""
    for key, child in value.items():
        kind, child_payload = tag(child)
        payload += struct.pack(">b", kind) + text(key) + child_payload
    return 10, payload + b"\0"


def layout(ground, log, variant):
    blocks = {}
    for x in range(7):
        for z in range(7):
            if (x - 3) ** 2 + (z - 3) ** 2 <= 10:
                blocks[x, 0, z] = (ground[(x * 5 + z * 3) % len(ground)], None, None)
                blocks[x, 1, z] = blocks[x, 2, z] = ("air", None, None)

    # Keep the original campsite as the familiar baseline; the other two
    # variants move the fire, bedroll, barrel and seating into new layouts.
    fires = [(3, 3), (4, 2), (2, 4)]
    bedrolls = [(1, 3), (2, 4), (4, 4)]
    barrels = [(5, 2), (5, 4), (1, 5)]
    seats = [[(2, 5), (3, 5)], [(1, 2), (2, 2)], [(5, 3), (4, 3)]]

    blocks[3, 0, 3] = ("coarse_dirt", None, None)
    fx, fz = fires[variant]
    blocks[fx, 0, fz] = ("coarse_dirt", None, None)
    blocks[fx, 1, fz] = ("campfire", {
        "lit": "false", "facing": "north", "signal_fire": "false", "waterlogged": "false"
    }, None)

    bx, bz = bedrolls[variant]
    blocks[bx, 0, bz] = ("coarse_dirt", None, None)
    blocks[bx, 1, bz] = ("stillground:bedroll", None, None)

    cx, cz = barrels[variant]
    blocks[cx, 0, cz] = ("coarse_dirt", None, None)
    blocks[cx, 1, cz] = ("barrel", {"facing": "up", "open": "false"}, {
        "id": "minecraft:barrel", "LootTable": "stillground:chests/campsite"
    })

    for sx, sz in seats[variant]:
        blocks[sx, 1, sz] = (log, {"axis": "z" if variant == 2 else "x"}, None)

    # Small signs of different travellers' habits, not piles of random clutter.
    if variant == 1:
        blocks[1, 0, 1] = ("mossy_cobblestone", None, None)
    elif variant == 2:
        blocks[5, 1, 1] = ("poppy", None, None)

    return blocks


def write_structure(path, blocks):
    palette, output = [], []
    for position, (name, properties, nbt) in sorted(blocks.items()):
        state = {"id": name if ":" in name else "minecraft:" + name}
        if properties:
            state["properties"] = properties
        if state not in palette:
            palette.append(state)
        block = {"pos": list(position), "state": palette.index(state)}
        if nbt:
            block["nbt"] = nbt
        output.append(block)

    root = {
        "DataVersion": DATA_VERSION, "size": [7, 3, 7],
        "palette": palette, "blocks": output, "entities": []
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(gzip.compress(b"\x0a\0\0" + tag(root)[1], mtime=0))


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n")


for camp, (biomes, ground, log) in CAMPS.items():
    base = "campsite_" + camp
    elements = []
    for variant in range(3):
        suffix = "" if variant == 0 else f"_variant_{variant + 1}"
        structure = base + suffix
        write_structure(DATA / f"structure/{structure}.nbt", layout(ground, log, variant))
        elements.append({
            "weight": 1,
            "element": {
                "element_type": "minecraft:single_pool_element",
                "location": "stillground:" + structure,
                "processors": {"processors": []},
                "projection": "rigid"
            }
        })

    write_json(DATA / f"tags/worldgen/biome/has_structure/{base}.json", {
        "values": ["minecraft:" + biome for biome in biomes]
    })
    write_json(DATA / f"worldgen/template_pool/{base}.json", {
        "fallback": "minecraft:empty", "elements": elements
    })
    write_json(DATA / f"worldgen/structure/{base}.json", {
        "type": "minecraft:jigsaw",
        "biomes": f"#stillground:has_structure/{base}",
        "start_pool": "stillground:" + base,
        "size": 1,
        "max_distance_from_center": 16,
        "project_start_to_heightmap": "WORLD_SURFACE_WG",
        "start_height": {"absolute": 0},
        "step": "surface_structures",
        "terrain_adaptation": "beard_thin",
        "spawn_overrides": {},
        "use_expansion_hack": False
    })


write_json(DATA / "worldgen/structure_set/campsites.json", {
    "placement": {
        "type": "minecraft:random_spread", "spacing": 40,
        "separation": 16, "salt": 731904215
    },
    "structures": [
        {"structure": "stillground:campsite_" + camp, "weight": 1}
        for camp in CAMPS
    ]
})


def item(name, weight, low=1, high=1):
    entry = {"type": "minecraft:item", "name": "minecraft:" + name, "weight": weight}
    if high > 1:
        entry["modifier"] = {
            "type": "minecraft:set_count",
            "count": {"type": "minecraft:uniform", "min": low, "max": high}
        }
    return entry


write_json(DATA / "loot_table/chests/campsite.json", {
    "type": "minecraft:chest",
    "pools": [{
        "rolls": {"type": "minecraft:uniform", "min": 2, "max": 4},
        "entries": [
            item("bread", 10, 1, 3), item("stick", 10, 2, 6),
            item("coal", 8, 1, 3), item("torch", 8, 1, 4),
            item("string", 5, 1, 2), item("leather", 4),
            item("iron_nugget", 4, 1, 4), item("compass", 1)
        ]
    }]
})
