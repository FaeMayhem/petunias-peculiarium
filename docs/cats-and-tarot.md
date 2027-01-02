# The cats, their tree and beds, and the tarot table

Asked for by Marie on 2 January 2027. She wants all three cats, the cat tree, the beds and the tarot deck in Petunia's house. **It has to be done in real 3D**, to the same standard as the other rebuilt rooms: modelled, with real materials, and the light baked.

They were first made as flat cartoons for her Roku Link app, which is a separate thing. Use those drawings for markings, colours and how the animals behave. Don't put the cartoons in the house. The one exception is the tarot deck, whose cards are drawn pictures and should look like printed cards.

**Before you start:** claim this in the progress doc, one part at a time. The three parts below don't depend on each other. By the rebuild's own rule, Fable does the look and the layout with small test bakes, Marie sees the pictures, and Opus does the full bakes, taps and tests after her yes. Nothing goes live without it.

**Never run `build` on a finished room.** The front parlor and the astrology room are both baked. Add to the saved scene and bake only the new things and the patch round them, as `tools/celkitchen_icebox.py` and `tools/bath_gown.py` do. The scenes are on the branches `scenes-parlor` (parlor) and `scenes` (`astro-scene-baked.blend`). Save the new scene back when you finish.

| Part | Where | Needs |
|---|---|---|
| 1. Tommy, Yin and Vesalius | Front parlor first, then other rooms | New sculpts, a fur method, baked as `loose` things |
| 2. Cat tree, three beds, hearth rug | Front parlor | New furniture, added to the saved scene |
| 3. Tarot table and a working deck | Celandine's astrology room | A table, a deck, a page for readings, added to the saved scene |

What's ready to use:

- `assets/tarot/0.jpg` to `77.jpg`, `back.jpg`, `suits.jpg`, `title.jpg`: the cards, trimmed, 550 x 950. Marie has them at 600 dpi if a close-up needs more.
- `assets/tarot/tarot.json`: every card's name and both meanings, eleven spreads with where each card lies, and what every card says in each place of the two house spreads.
- `docs/cats-and-tarot/cats-drawn.jpg`: the three cats' markings. `beds-and-tree.jpg`: the furniture. `whole-deck.jpg`: all 78 cards.
- Marie's own photos of Tommy and Yin are at the end of the Claude doc "Peculiarium house: fix list". **Work from the photos.** They're her real cats. Keep the photos out of this repo, which is public.

## 1. The cats

**Tommy**, also Tommy 2 Bites, because he eats about two bites and walks away. Marie's real tabby.

- Grey-brown ticked coat. Stripes down from a dark line along the spine, breaking into spots toward the hips. Bands on the legs. Dark M on the forehead. Ringed tail with a black tip.
- White muzzle, bib and mitts. Pink nose. Green eyes. A ginger patch behind his right ear.
- Lean and short-haired. He's the wild man: huge pupils, runs everywhere, baps the others and leaves. Friends with Vesalius.

**Yin**, also Kitten and Princess Pretty Paws. Marie's real ragdoll.

- Dark brown mask with a black smudge down the nose. Blue eyes. Cream body with a brown back. Brown sleeves above long white gloves.
- Long-haired: a deep white ruff, feathering under the belly, and a big dark plume of a tail. That outline is most of what makes her look like herself.
- Timid. She slinks, flattens, hisses now and then, tries to bap back and misses.

**Vesalius**, Petunia's own cat. Already in the kitchen: `cat_asleep` and `cat_sitting` in `tools/props_kitchen.py`. All black, yellow eyes, sleek and bold. Chasing Tommy is his favourite game. Bring him up to the same standard so the three look like they live together.

### Size

These are ordinary figures for such cats, not measurements of hers. Ask Marie if it matters.

| | Nose to rump | Shoulder height | Tail |
|---|---|---|---|
| Tommy | 18 in (0.46 m) | 9.5 in (0.24 m) | 11 in (0.28 m) |
| Yin | 20 in (0.51 m), broader with the coat | 10 in (0.25 m) | 12 in (0.30 m), plumed |
| Vesalius | 19 in (0.48 m) | 10 in (0.25 m) | 12 in (0.30 m) |

### How to build them

1. **Sculpt with anatomy.** The present cats are a few rounded shapes run together (`sdf3d.py`). That was fine across a kitchen and won't do for a cat you can walk up to. Keep the SDF route if it suits you, but give them shoulder blades, elbows and hocks, a ribcage, loose belly skin, separate toes, a brow, whisker pads and ears with a fold and an inside. Aim for 12,000 to 20,000 triangles each.
2. **Paint the coat by position.** Write one function per cat that takes a point on the body and gives the colour, built from the photos: stripes as bands that follow the spine and bend with the limbs. That way every pose carries the same markings. Bake it into the albedo map.
3. **Fur.** For Tommy and Vesalius, a fine normal map and sheen, plus a fringe of short hair cards at the ears, chest, belly and tail. Yin needs more: three to five thin shells, or cards, over the ruff, belly and tail. Try the cards on her tail first and look at it on a phone before doing the rest.
4. **Eyes.** A clear cornea over a coloured iris, a slit pupil by lamplight and a wide one in the dark.
5. **Poses, not animation.** Make each pose its own `loose('tommy-asleep', ..., alt='tommy')`, so one place swaps for another and each gets its own light. Start with: asleep curled, lying with the head up, sitting, loaf, flat on the back. Yin also needs crouched and flat-eared.

### How they behave

Marie asked that nothing run in the background when nobody's there. So no walk cycles on a timer.

- Choose each cat's place when the visitor comes in, by the hour and a throw of the dice. Change it only while the visitor is looking the other way or out of the room. One moment he's on the rug; you turn round and he's on the top shelf.
- A slow breath and an ear flick, only while a cat is in view. Honour calm motion.
- No two cats in one place. Yin takes the middle shelf or her own bed. Tommy and Vesalius both want the top one.
- Tapping: Tommy sits up, or is gone when you next look. Yin flattens, and if tapped twice she's gone for the visit. Vesalius looks at you and stays.
- Yin and Tommy can turn up in other rooms later, one at a time. Vesalius keeps the kitchen range.

Real cat sounds only, recorded ones with a licence, and quiet. Marie wants realistic sound in the 3D house. She's happy to download sounds if you give her direct links.

## 2. The tree, the beds and the rug

See `docs/cats-and-tarot/beds-and-tree.jpg` for the arrangement. Build them as a good Boston cabinetmaker would have in about 1880, if Petunia had insisted.

**Where:** the front parlor, in one of the two alcoves beside the chimney breast. The room is turned over left for right (`FLIP`), so use the numbers in `assets/parlor-baked/room.json`, not the ones at the top of `tools/parlor_bake.py`. Facing the fire:

- **Right alcove, suggested:** about x 1.4 to 2.5, y 1.7 to 2.4. It looks free, and it's beside the window and about three feet from Caruso's cage. Tommy watching the canary is a gift. The tree would stand in front of The Nightmare, so the top shelf will cover part of it.
- **Left alcove, as on the Roku:** the oil lamp and its table stand there (-2.2, 1.88). That lamp is one of the parlor's baked lights, so moving it means baking the lamp's light again for the whole room.

Ask Marie which before building. Keep the way to the fire clear, and add the tree to `solid` in room.json.

**The cat tree**, 5 ft 6 in (1.68 m) tall:

| Piece | Size | Made of |
|---|---|---|
| Base | 30 x 20 in, 2 in thick, moulded edge | Mahogany, to match the parlor |
| Back post | 4 in across, the full height | A real bough, bark on, with one short side branch |
| Scratching post | 3.5 in across | Wound sisal rope, frayed at claw height |
| Cubby | 15 in wide, 14 deep, 17 high, arched door | Mahogany, a brass moth over the arch, a plum cushion inside |
| Step | 12 x 10 in, at 9 in | Plum velvet pad |
| Middle shelf | 24 x 16 in, at 28 in | Teal velvet pad, gold tasselled edge |
| Top shelf | 26 x 17 in, at 52 in | Burgundy velvet pad, gold tasselled edge |
| Toy | Ball of red yarn with two feathers, on a cord under the top shelf | Swings once when tapped, then hangs still |

Put cat hair on the velvet, pulls in the rope, and a flattened place on the top pad.

**The beds**, on the hearth rug and beside it. Each is low in front and rolled at the back, with a dent where somebody sleeps:

- **Yin:** plum velvet, buttoned, 22 in across.
- **Tommy:** red wool tartan, 24 x 17 in. It's usually empty, because he's on the rug.
- **Vesalius:** a willow basket, 24 x 17 in, with a green baize cushion.

**The hearth rug:** oval, about 6 ft 6 in by 3 ft 6 in, wool, knotted fringe. Burgundy ground, a teal border of moths and keys, a small medallion. The whole-house review said the present hearth rug is too bold and plain and wanted something finer and older-looking, so this can replace it. The old rug is part of the baked room, so lay the new one over it or take the old one out and bake that patch. Weave it with real pile and wear it thin in front of the fire.

**Tommy's dish:** blue enamel with his name on it. Always two bites gone.

## 3. The tarot table

**Where:** Celandine's astrology room, 14 ft 5 in square. The middle of the floor is taken: the brass sun there is something people tap. The south-west corner, behind you to the left as you come in, looks free in `SOLID` in `tools/astro_bake.py`. About x -1.4, y -1.5. The brass sphere at (-1.5, -0.6) leaves about 6 inches between it and the table, and the shelf of meteorites is on the wall above. Add a stand for it, looking down at the table:

`'tarot': ((-.75, -.95, 1.5), (-1.4, -1.5, .74), 50)`

**What to build**

- **Table:** round, 30 in across, 29 in high, on a turned stem. `PM.tripod_table((x, y, 0), .38, .74, wood)` is nearly it. The legs are made for a smaller top, so spread them or it will look as if it's about to fall over.
- **Cloth:** midnight-blue velvet with a worn gold fringe, hanging 9 in.
- **Deck:** 78 cards, 2.75 x 4.75 in, rounded corners. The stack is about 1 in high and not quite square, face down.
- **Beside it:** the deck's box with `title.jpg` on the lid, `suits.jpg` leaning against the candle, and a candle in brass. One chair, pulled out.
- **On the cloth when nobody's playing:** three cards, face up, different each day.

Thirty inches is enough for the widest spread. The Celtic Cross needs about 15 x 21 in and the Horseshoe about 18 x 17.

**How a reading works**

1. Tap the deck. The view moves to the `tarot` stand and a list of spreads opens: big buttons, single taps, no dragging or holding, and no time limits.
2. Draw without repeats. One card in three comes up upside down. Offer a setting to keep them all upright.
3. Lay the cards face down, one at a time. Use real thin boxes with rounded corners, `back.jpg` on one side and the card on the other. Load only the pictures that were drawn, never all 78.
4. The visitor taps a card, or a **Next card** button. It lifts, turns and settles. Under calm motion it just changes.
5. Show the card large, with its place and its words as text, so it can be read with sound off and by a screen reader.
6. Nothing moves on by itself.
7. At the end, show the whole table and one closing line.

**Using `tarot.json`**

- `cards[i]`: `name`, `picture`, `upright`, `upsideDown`. `old` is the traditional name, for people who know tarot. Jars are Cups, Lanterns are Wands, Lancets are Swords and Dimes are Pentacles.
- `spreads[k].at`: where each card lies, counted in cards. Multiply x by about 3.1 in and y by about 5.1 in, then centre the lot on the table. `turned` means laid across the card before it.
- `spreads[k].places`: what each card is for. The week and the year take their names from today's date.
- The Anatomy Lesson and The House also have `places[n].cardSays[card id]`, a second sentence written for that card in that place. Say it after the card's own meaning.
- `closing`: if half or more are named cards, use that line. If not, and half or more share a suit, use the suit's. If not, and three in five are upside down, use that one. Otherwise pick from `otherwise`.
- `own spread`: let people name a spread and up to 12 places. Keep it in their browser only, and add the saved name to `docs/code-map.md`.

Keep what people ask the cards private. Don't log it or send it anywhere.

A flat version of all this is already working in the `roku-link` repo: `channel/components/arcade/oracle.brs`, from `layOut` to `turn`. The spreads' shapes and the order of events can be copied from there.

## For Marie to decide

1. **Whose deck is it?** Celandine died in 1871, and the cards show an 1883 dime, a gramophone and Petunia's hat. So it can't simply be hers. One idea: it turned up on her table long after, and nobody in the house admits to buying it.
2. **Who reads the cards?** The meanings were written for Madame Verdigris, the clockwork fortune teller on the Roku. Marie said on 31 December that Petunia needs a Victorian automaton somewhere, and it has no place yet. This could be her: a porcelain face, glass eyes, real hair, a jaw on a hinge, and breath. Or there's no reader, and the words are on a card.
3. **What Petunia says about it.** She doesn't believe in any of this. Drafts to change or throw out:
   - The deck: "Seventy-eight pictures and a great deal of nerve. I counted them twice. The second time there were seventy-nine."
   - The empty chair: "Sit, if you must. It will tell you something you already knew, and you'll thank it."
   - The Death card: "People always gasp at that one. I've never seen why."
   - The cat tree: "It was meant to be one shelf."
   - Tommy's dish: "He's eaten two bites. That's supper. Don't argue with him, I've tried."
   - Yin: "You may look. That's the arrangement."

## When a part is done

- Run the tests, and add one that opens the tarot table, deals a Celtic Cross and turns all ten cards.
- Look at it on a phone. Most visitors are on one.
- Check what it adds to the download. The cards are 6 MB altogether, and a reading should fetch well under 1 MB of them.
- Add the new files and saved names to `docs/code-map.md`, and the new things to the catalogue and the credits.
- Add a dated entry to the narrative design log and the design record.
