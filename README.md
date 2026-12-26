# Stillground

**The wilderness remembers.**

Stillground is a small Fabric mod for Minecraft Java Edition 26.3. It adds rare abandoned campsites to suitable wilderness biomes: places that feel briefly inhabited, then left behind.

The goal is not to add another dungeon or survival overhaul. Stillground is about the quiet discovery of a cold fire, a sleeping bag, a few belongings and the evidence that someone passed through before you.

## What is in the mod

- Rare campsites in forest, taiga, plains and snowy biomes.
- Three layout variations per biome, with the fire, sleeping bag, barrel and seating arranged differently.
- Small environmental details that make each stop feel less like a repeated prefab.
- Modest supplies in campsite barrels.
- A 3D sleeping-bag-shaped bedroll block that can be crafted and placed as campsite decor.

The sleeping bag is currently a placed decorative block, not a replacement for vanilla beds and not a sleep system. The model now has a raised hood and folded foot instead of looking like a flat carpet; interaction and packing mechanics are a later gameplay step.

## Design principles

- **Discovery over density:** campsites are meant to be occasional finds.
- **Story through objects:** the layout and condition of a place should suggest what happened without forcing a quest.
- **Biome identity:** a stop in a snowy field should not feel exactly like one in a forest.
- **Vanilla restraint:** useful supplies, familiar blocks and no oversized progression system.

## Development

- Minecraft Java Edition: **26.3**
- Java: **25**
- Mod loader: **Fabric**
- Fabric Loader: **0.20.1**
- Fabric API: **0.165.0+26.3**
- Fabric Loom: **1.19-SNAPSHOT**
- Gradle: **9.8.2**
- Mod ID: `stillground`
- Package: `com.shahisha.stillground`

Regenerate the structures and data files with:

```sh
python3 tools/make_campsites.py
```

Run the server smoke test with:

```sh
./tools/smoke-test.sh
```

The smoke test validates data loading and structure placement. It is not a substitute for checking the campsites in a normal survival world.

## License

MIT. See [LICENSE](LICENSE).
