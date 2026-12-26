#!/usr/bin/env python3
"""Writes the campsite structures and their worldgen files. Run from the repository root."""
import gzip, json, pathlib, struct

DATA = pathlib.Path("src/main/resources/data/stillground")
DATA_VERSION = 5023  # Minecraft 26.3

# name: (biomes, ground mix, seat log)
CAMPS = {
    "forest": (["forest", "birch_forest", "flower_forest", "dark_forest", "old_growth_birch_forest"],
               ["coarse_dirt", "dirt", "podzol"], "oak_log"),
    "taiga": (["taiga", "old_growth_pine_taiga", "old_growth_spruce_taiga"],
              ["podzol", "coarse_dirt", "podzol"], "spruce_log"),
    "plains": (["plains", "sunflower_plains"], ["coarse_dirt", "dirt", "dirt_path"], "oak_log"),
    "snowy": (["snowy_plains", "snowy_taiga"], ["coarse_dirt", "snow_block", "coarse_dirt"], "spruce_log"),
}

def text(s):
    b = s.encode()
    return struct.pack(">H", len(b)) + b

def tag(value):
    """Returns (tag type, payload) for the few NBT types a structure file needs."""
    if isinstance(value, int):
        return 3, struct.pack(">i", value)
    if isinstance(value, str):
        return 8, text(value)
    if isinstance(value, list):
        items = [tag(v) for v in value]
        kind = items[0][0] if items else 0
        return 9, struct.pack(">bi", kind, len(items)) + b"".join(p for _, p in items)
    out = b""
    for key, v in value.items():
        kind, payload = tag(v)
        out += struct.pack(">b", kind) + text(key) + payload
    return 10, out + b"\0"

def layout(ground, log):
    blocks = {}
    for x in range(7):
        for z in range(7):
            if (x - 3) ** 2 + (z - 3) ** 2 <= 10:  # round clearing
                blocks[x, 0, z] = (ground[(x * 5 + z * 3) % len(ground)], None, None)
                blocks[x, 1, z] = blocks[x, 2, z] = ("air", None, None)
    blocks[3, 0, 3] = ("coarse_dirt", None, None)
    blocks[3, 1, 3] = ("campfire", {"lit": "false", "facing": "north", "signal_fire": "false", "waterlogged": "false"}, None)
    blocks[1, 1, 3] = ("stillground:bedroll", None, None)
    blocks[5, 1, 2] = ("barrel", {"facing": "up", "open": "false"},
                       {"id": "minecraft:barrel", "LootTable": "stillground:chests/campsite"})
    for x in (2, 3):
        blocks[x, 1, 5] = (log, {"axis": "x"}, None)
    return blocks

def write_structure(path, blocks):
    palette, out = [], []
    for pos, (name, props, nbt) in sorted(blocks.items()):
        state = {"id": name if ":" in name else "minecraft:" + name}
        if props:
            state["properties"] = props
        if state not in palette:
            palette.append(state)
        block = {"pos": list(pos), "state": palette.index(state)}
        if nbt:
            block["nbt"] = nbt
        out.append(block)
    root = {"DataVersion": DATA_VERSION, "size": [7, 3, 7], "palette": palette, "blocks": out, "entities": []}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(gzip.compress(b"\x0a\0\0" + tag(root)[1], mtime=0))

def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n")

for camp, (biomes, ground, log) in CAMPS.items():
    name = "campsite_" + camp
    write_structure(DATA / f"structure/{name}.nbt", layout(ground, log))
    write_json(DATA / f"tags/worldgen/biome/has_structure/{name}.json",
               {"values": ["minecraft:" + b for b in biomes]})
    write_json(DATA / f"worldgen/template_pool/{name}.json", {
        "fallback": "minecraft:empty",
        "elements": [{"weight": 1, "element": {
            "element_type": "minecraft:single_pool_element", "location": "stillground:" + name,
            "processors": {"processors": []}, "projection": "rigid"}}]})
    write_json(DATA / f"worldgen/structure/{name}.json", {
        "type": "minecraft:jigsaw", "biomes": f"#stillground:has_structure/{name}",
        "start_pool": "stillground:" + name, "size": 1, "max_distance_from_center": 16,
        "project_start_to_heightmap": "WORLD_SURFACE_WG", "start_height": {"absolute": 0},
        "step": "surface_structures", "terrain_adaptation": "beard_thin",
        "spawn_overrides": {}, "use_expansion_hack": False})

write_json(DATA / "worldgen/structure_set/campsites.json", {
    "placement": {"type": "minecraft:random_spread", "spacing": 40, "separation": 16, "salt": 731904215},
    "structures": [{"structure": "stillground:campsite_" + c, "weight": 1} for c in CAMPS]})

def item(name, weight, low=1, high=1):
    entry = {"type": "minecraft:item", "name": "minecraft:" + name, "weight": weight}
    if high > 1:
        entry["modifier"] = {"type": "minecraft:set_count",
                             "count": {"type": "minecraft:uniform", "min": low, "max": high}}
    return entry

write_json(DATA / "loot_table/chests/campsite.json", {
    "type": "minecraft:chest",
    "pools": [{"rolls": {"type": "minecraft:uniform", "min": 2, "max": 4}, "entries": [
        item("bread", 10, 1, 3), item("stick", 10, 2, 6), item("coal", 8, 1, 3),
        item("torch", 8, 1, 4), item("string", 5, 1, 2), item("leather", 4),
        item("iron_nugget", 4, 1, 4), item("compass", 1)]}]})
