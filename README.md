# Baked scenes

`library-scene-baked.blend` is the exact Blender scene (textures packed in) that the library's maps in `assets/library-baked/` were baked from on 28 Dec 2026. Building the room again lays its map out differently, so an extra light (the sun) must be baked from this file, not from a new build. To use it:

    git fetch origin scenes && mkdir -p /home/claude/scratch/library-bake
    git show origin/scenes:library-scene-baked.blend > /home/claude/scratch/library-bake/scene.blend

Nothing on the site uses this branch.

29 Dec 2026: library-scene-baked.blend is now the library with the glass doors (its maps on rebuild/house were baked from this one). Added: land, bath and wing.

Later the same day: bath-scene-baked.blend now has the new dressing gown and the closed tile joint (tools/bath_gown.py).

29 Dec 2026, evening (segment 5, fourth chat): added society, attic and penelope, with every picture packed in. (The older files here do NOT carry their pictures, whatever the first line says: see the top of tools/library_typewriter.py.)
The library's scene now has the typewriter in it (the one before is in commit 75806ff). Every room above has its own full bakes from exactly these files: never run build on them.

30 Dec 2026 (segment 5, fifth chat): added seance (the séance parlor), astro (the astrology room) and occult (behind the chained case), with every picture packed in. Each has its own full bakes from exactly these files: never run build on them.
The astrology room's shawl was moved out 16 mm and its brass dulled AFTER its bakes, with the map layout untouched; the maps still fit.

30 Dec 2026, midday (segment 5, sixth chat): added refuge1871 and refuge (the office under Archway Street, 1871 and today), with every picture packed in. Each has its own full bakes from exactly these files: never run build on them.
After those bakes the table ends were moved a tenth of an inch and the brass made more metallic (tools/refuge_touch.py), with the maps still fitting; these files have that in them.

31 Dec 2026 (segment 7, first chat): added kitchen (Petunia's kitchen) and pantry, with every picture packed in, and celkitchen is now the one WITH the ice cupboard (tools/celkitchen_icebox.py; the one before it is in commit 2cb0213). Each fits its own full bakes: never run build on them.
After the kitchen's bakes the ends of the wainscot at the window went 3 mm back into the wall (tools/kitchen_touch.py), with the maps still fitting; this file has that in it.

- pantry, 31 Dec, afternoon: with the vegetable bin (tools/pantry_veg.py). To add to it again, start from the commit before this one.
