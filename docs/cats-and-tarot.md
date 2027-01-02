# The cats, their tree and beds, and the fortune-telling room

Asked for by Marie on 2 January 2027. She wants all three cats, the cat tree, the beds and the tarot deck in Petunia's house. **It has to be done in real 3D**, to the same standard as the other rebuilt rooms: modelled, with real materials, and the light baked.

They were first made as flat cartoons for her Roku Link app, which is a separate thing. Use those drawings for markings, colours and how the animals behave. Don't put the cartoons in the house. The one exception is the tarot deck, whose cards are drawn pictures and should look like printed cards.

**Before you start:** claim this in the progress doc, one part at a time. The three parts below don't depend on each other. By the rebuild's own rule, Fable does the look and the layout with small test bakes, Marie sees the pictures, and Opus does the full bakes, taps and tests after her yes. Nothing goes live without it.

**Never run `build` on a finished room.** The front parlor and the astrology room are both baked. Add to the saved scene and bake only the new things and the patch round them, as `tools/celkitchen_icebox.py` and `tools/bath_gown.py` do. The scenes are on the branches `scenes-parlor` (parlor) and `scenes` (`astro-scene-baked.blend`). Save the new scene back when you finish.

| Part | Where | Needs |
|---|---|---|
| 1. Tommy, Yin and Vesalius | The whole house, front parlor first | New sculpts, a fur method, and a way to light them anywhere |
| 2. Cat tree, three beds, hearth rug | Front parlor | New furniture, added to the saved scene |
| 3. Madame Verdigris, and a working tarot deck | Celandine's astrology room | The automaton in her cabinet, the deck, a page for readings, added to the saved scene |

What's ready to use:

- `assets/tarot/0.jpg` to `77.jpg`, `back.jpg`, `suits.jpg`, `title.jpg`: the cards, trimmed, 550 x 950. Marie has them at 600 dpi if a close-up needs more.
- `assets/tarot/tarot.json`: every card's name and both meanings, eleven spreads with where each card lies, and what every card says in each place of the two house spreads.
- `docs/cats-and-tarot/cats-drawn.jpg`: the three cats' markings. `beds-and-tree.jpg`: the furniture. `whole-deck.jpg`: all 78 cards. `madame-verdigris.jpg`: the automaton.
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
5. **Poses first.** Asleep curled, lying with the head up, sitting, loaf, flat on the back, crouched to spring, stretched up a wall or a cage, and hanging over an edge with one paw down. Yin also needs flat-eared. Two partial ones: a pair of paws coming out from under something, and a face with two eyes in a dark gap.
6. **One set of cats for the whole house.** They can be on top of almost anything, so baking each cat into each room would mean dozens of bakes and a heavy download. Suggested instead: one shared file of poses, fetched once. Bake only each pose's own soft shading. For each perch, save how much light reaches it from each of that room's lamps and the sky, a few numbers measured once in the saved scene, and light the cat with those. Draw a soft shadow under it, as `standing()` in house.js does for loose things. This is a new method, so it's Fable's to work out, in the parlor, before any other room.

### How they behave

Marie asked that nothing run in the background when nobody's there. So no walk cycles on a timer. Mostly they're already somewhere when you arrive. The set pieces below are short, run once, and only while someone is watching.

- Choose each cat's place when the visitor comes in, by the hour and a throw of the dice. Change it only while the visitor is looking the other way or out of the room. One moment he's on the rug; you turn round and he's on the top shelf.
- A slow breath and an ear flick, only while a cat is in view. Honour calm motion.
- No two cats in one place. Yin takes the middle shelf or her own bed. Tommy and Vesalius both want the top one.
- Tapping: Tommy sits up, or is gone when you next look. Yin flattens, and if tapped twice she's gone for the visit. Vesalius looks at you and stays.
- Each cat is in one place in the house at a time. Vesalius keeps the kitchen range as his own, but he goes visiting too.

### Everywhere they aren't supposed to be

Marie, 2 January: the cats "should be able to climb anywhere they're not supposed to be. Mantel places, tops of dressers, tops of bookshelves, tops of anything. In the closet, under the bed, Paws could come out."

Give each room a list of perches in its `spots`: where, which way the cat faces, which poses fit, and which cat likes it. Two or three for every room, and always one that takes some looking. Sizes below are from each room's `room.json`.

| Room | On top | In, under or behind |
|---|---|---|
| Front parlor | The mantel, squeezed between the clock and a vase; the china cabinet; the organ's keys | Under the divan, paws out; behind a curtain, tail showing |
| Kitchen | The icebox (5 ft 3); the Hoosier (6 ft 2); the green dresser (6 ft 11); the table, beside whatever is for supper | In the dumbwaiter, when you open the hatch; behind the gingham under the sink |
| Pantry | The top shelf, among the tins | In the potato basket |
| Dining room | The sideboard; the mantel; the middle of the table laid for ten | On a chair under the cloth, two eyes |
| Library | The card catalogue (4 ft); the chained case (9 ft). The tall bookcases have only about 4 in above them, so nobody fits there | In a gap on a low shelf, between the books |
| Music room | The piano's lid | Behind the harp, batting a string |
| Landing | The linen cupboard (8 ft) | In the linen cupboard, asleep on clean sheets |
| Penelope's room | Her bookcase (5 ft); her trunk | Under the daybed, paws out |
| Bathroom | The edge of the tub | In the basin, filling it exactly |
| Attic | The Season One case; the trunks | In an open trunk; under the dress form's skirt |
| Map room | The plan chest, asleep across a chart | In the chart barrel |
| Lodgers' rooms, when they're rebuilt | The wardrobe | Under the bed and in the wardrobe. Only if the lodger says yes to cats |

- Tommy goes for the highest place in the room. Yin goes for the darkest. Vesalius takes whichever you were about to use.
- **Paws from under a bed or the divan:** tap the gap and two paws come out, feel about, catch at whatever's nearest and go back in. Three taps and you get the whole cat.
- Things get knocked. If a cat was on the mantel, one vase is standing nearer the edge on your next visit. Nothing of Marie's or a visitor's ever breaks.
- Keep perches off anything a visitor must tap, or let the tap go through the cat.
- Keep them out of reach of real harm: not on the lit range plates, not in the fire, and nothing in the glasshouse chewed.

### Two set pieces for Tommy

**Tommy and the canary** (front parlor, Marie's idea). He's on the cat tree, staring at Caruso. He crouches, his back end wiggles, he launches himself at the cage, and he misses. He slides down the curtain or lands in the wing chair, then sits and washes one paw as if he'd meant it. The cage swings, and Caruso says something rude. Caruso is never touched and never frightened for long. Once a visit at most: either when a visitor taps Caruso while Tommy is on the tree, or now and then when they first look that way. After that he goes back to staring.

**Tommy plays catch with the tentacle** (kitchen, Marie's idea). When the tentacle is up through the floor drain and Tommy is about, it tosses him a scrap or the red yarn. He bats it back. Three or four throws, each one wilder, and he gets far too excited: he skids on the flags, overshoots, and ends up in the basket of logs with his tail like a brush. The tentacle waits, then rolls the yarn to him gently and goes down the drain. Yin watches all of it from the top of the Hoosier.

- It must not get in the way of feeding the tentacle or the spoon, the books and the other things it brings (`arm` and the drain's part of `kitchen()` in house.js). Feeding comes first. The game starts only if nobody has offered it anything.
- The kitchen's tentacle is a flat picture at present. To throw and catch it needs a real one, like the glasshouse's `loose_tentacle`.
- It never grabs him.

### The cats bring the tentacle toys

Marie, 2 January: the tentacle could have "some fun playing with catnip mice in the same way the cats do", and "the cats can bring toys to the tentacle to play with them."

- **The toys:** three catnip mice sewn from scraps (grey wool, brown tweed, plum velvet) with string tails, and the red yarn. They're real things that lie about the house. Each one is in one place at a time, and that place is remembered.
- **Bringing one:** the visitor finds a mouse lying beside the floor drain, with a cat sitting next to it, waiting. Tommy drops his and bats it about himself first. Yin leaves hers a foot away and watches from a distance. Vesalius sets his down exactly at the edge.
- **The tentacle with a mouse:** it does what a cat does with one. It pokes the mouse, pats it, and snatches its tip back. Then it grabs it, rubs it all along itself, rolls over on the flags with the mouse held tight, and lies there limp and happy for a moment. Then it tosses it to whichever cat is there, and they play as in the yarn game.
- **Afterwards:** sometimes it takes the mouse down the drain. That mouse comes back up on a later visit, damp, laid neatly by the drain. Toys are never lost for good.
- A visitor can tap a mouse to throw it to the drain or to a cat. One tap, no aiming.
- As with the yarn, food and the things it brings come first, and nothing runs unless someone is watching.
- The tentacle's rolling needs the real 3D arm. Don't try it with the flat picture.

Under calm motion, all of these become a before and an after: Tommy on the tree, then Tommy in the wing chair looking dignified.

Real cat sounds only, recorded ones with a licence, and quiet. Marie wants realistic sound in the 3D house. She's happy to download sounds if you give her direct links.

## 2. The tree, the beds and the rug

See `docs/cats-and-tarot/beds-and-tree.jpg` for the arrangement. Build them as a good Boston cabinetmaker would have in about 1880, if Petunia had insisted.

**Where:** the front parlor, in the alcove to the **right** of the fire as you face it, by the window and about three feet from Caruso's cage. Marie likes this, because Tommy can stare at the canary. About x 1.4 to 2.5, y 1.7 to 2.4. The room is turned over left for right (`FLIP`), so use the numbers in `assets/parlor-baked/room.json`, not the ones at the top of `tools/parlor_bake.py`.

The tree will stand in front of The Nightmare, and the top shelf will cover part of it. Leave a clear line from the top shelf to the cage for Tommy's leap. Keep the way to the fire clear, and add the tree to `solid` in room.json.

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

## 3. The fortune-telling room

**Decided by Marie, 2 January 2027:**

- It all goes in Celandine's astrology room (`astro`; Marie also calls it the astronomy room). The whole room should be about telling fortunes.
- Nobody knows where the deck came from. It appeared.
- Madame Verdigris reads the cards, as a 3D automaton.
- Petunia calls herself a woman of science and dismisses all of it. She enjoys the cards anyway, and likes looking at them, because they make her think of her aunt.

Most of the room already suits this: the twelve signs on the ceiling, the brass sun in the floor, the horoscope wheel, the ephemeris and the charts. Keep every one. Celandine's telescope and her real sky are what she told fortunes from. Spirits stay next door in the séance parlor.

### Where things go

The room is 14 ft 5 in square with its door in the south wall. The numbers are metres, as in `assets/astro-baked/room.json`. This layout is a suggestion, so try it in small test pictures first.

- **Madame Verdigris's cabinet: south-east corner,** her back to the east wall, about x 1.0 to 2.2, y -2.1 to -1.34. It's clear of the door and stops just short of the desk. It will cover `chart0`, so move that chart and its tap to clear wall.
- **A small round table and a chair: south-west corner,** about x -1.4, y -1.5. This is where Petunia looks at the cards by herself. `PM.tripod_table` will do at about 20 in across. Mind the brass sphere at (-1.5, -0.6) and the meteorite shelf on the wall above.
- The middle of the floor stays clear for the brass sun.
- Add stands facing each, `verdigris` and `cards`, and add both pieces to `solid`.

### Madame Verdigris

A clockwork fortune teller of about 1890, in a glazed cabinet. `docs/cats-and-tarot/madame-verdigris.jpg` shows the cartoon one. Take her colours, her cabinet and her character from it, not her drawing style.

- **She isn't Nancy.** Nancy is the other automaton, the receptionist with a pen in Petunia's doctor's waiting room, being built on `house/jan` (`tools/props_automaton.py`). Two different women, with their own faces, hair and dress. Borrow Nancy's method (the painted wax-look face, hinged eyelids, glass eyes and curls), not her looks. The story and the heart below are Madame Verdigris's.
- **How she came to the house (decided by Marie, 2 January):** somebody delivered her to the front door and rang the bell. When Petunia answered it, there she was, sitting on the front steps. Nobody saw who brought her. Never explain it.
- **So she's a whole figure,** with legs, skirts and buttoned boots, able to sit on a step. In the cabinet she's seated, and only the top half shows through the glass. Keep what's hidden simple.
- **She has a heart (Marie, 2 January):** a mechanical one in brass and copper, shaped like a real human heart, not a valentine. Her name is the green that grows on old copper, so the copper has gone green in the seams. Visitors don't see it. Marie may use it in an adventure later, so leave it possible: give her back a small hinged panel with a keyhole, kept shut, and a note in the code saying what's behind it. Don't build the heart yet. When it's wanted, it should be anatomically right, with its chambers, valves and great vessels worked in brass and copper.
- **You can hear it (Marie, 2 January).** Stand close to her when the room is quiet and there's a slow heartbeat, with the small tick of clockwork inside each beat. About 50 beats a minute, very low, and it fades as you step away. It keeps going while she's asleep. Make it from real recordings, a heartbeat and a clock movement, not a made-up tone. It plays only while a visitor is standing near her, and it obeys the house's sound setting. With captions on, show "A heartbeat. It ticks."
- **Her luggage tag (Marie, 2 January):** she came with one tied to her wrist, and still wears it. Worn buff card with a brass eyelet and string, her name and the house's in ink, no sender. Visible through the glass, and tapping it shows it close up.
- **Suggested, not agreed:** the cabinet was Petunia's doing, afterwards.
- **Cabinet:** walnut, 30 in wide, about 5 ft 8 in tall. An arched top with small bulbs round it, a brass moon, purple velvet behind her, her name in gilt on glass, a coin slot and a ticket slot. In front of the glass, a counter 30 in wide and 22 in deep, covered in midnight-blue velvet. The cards are dealt there, and it holds the widest spread.
- **Her head and hands:** glazed porcelain, faintly cracked, one chip at the jaw. Painted brows and cheeks. Blown-glass eyes. Real-looking hair in heavy blonde ringlets; see the project note "Petunia hair – Blender groom method".
- **Her dress:** teal silk with puffed sleeves, lace and ruffles in verdigris, mauve and gold. Look up dress of about 1890 before designing it. Build it in real layers that hang on a body, as Marie asked for Petunia's.
- **What moves:** make each of these a `loose()` piece with its own pivot. Head (turns and tips), eyelids, eyes, jaw on a hinge, right forearm, chest (a slow breath), and two gears.
- **How she moves:** small, slightly late, with a stop at the end of each movement, like clockwork. Her jaw moves when her words appear. Her hand lifts as each card is laid.
- **When nobody has woken her:** still, eyes shut, bulbs out, nothing running. Tap her and the bulbs come up one after another, she breathes in, and her eyes open. When the visitor leaves she's simply asleep again next time.
- Under calm motion she opens her eyes and stays still.
- Sounds, all recorded and quiet: a key winding, gears, a bellows, a card on velvet.

### Three ways to have your fortune told

1. **The cards,** with Madame Verdigris. How it works is below.
2. **The stars.** Choose a sign on the floor's brass sun or the wheel, and she reads today's real sky for it. Marie wants real astrology, so the planets must be where they truly are. The working is in the `roku-link` repo, in `channel/components/arcade/oracle.brs`.
3. **A ticket.** One tap, and a printed fortune comes out of the slot. The fortunes are in the same place, in `oracle.json`.

### The deck

- 78 cards, 2.75 x 4.75 in, rounded corners, in a stack about 1 in high and not quite square.
- Its box has `title.jpg` on the lid. `suits.jpg` leans against a brass candlestick.
- When nobody is having a reading, the deck is on the small table in the south-west corner with a few cards face up, as if someone has just got up. Change them every day. The Star is always one of them. It shows Celandine.
- The chair there is not Celandine's. Nobody sits in hers.
- The cards show things from long after Celandine died in 1871. Never explain it.

**How a reading works**

1. Tap Madame Verdigris or the deck. The view moves to her counter and a list of spreads opens: big buttons, single taps, no dragging or holding, and no time limits.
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

## Petunia's lines

All approved by Marie, 2 January 2027. Use them as written. Petunia never says outright that she misses her aunt.

- The deck: "Seventy-eight pictures and a great deal of nerve. I counted them twice. The second time there were seventy-nine."
- The empty chair: "Sit, if you must. It will tell you something you already knew, and you'll thank it."
- The Death card: "People always gasp at that one. I've never seen why."
- The cat tree: "It was meant to be one shelf."
- Tommy's dish: "He's eaten two bites. That's supper. Don't argue with him, I've tried."
- Yin: "You may look. That's the arrangement."
- Tommy, after the canary: "He's been planning that all week."
- Paws from under something: "Don't put your hand down there. I don't say that about most things in this house."
- A cat on the mantel: "He knows he's not allowed up there. That's why he's up there."
- Tommy and the tentacle: "They've never been introduced. I think it's going rather well."
- The cards on the small table: "I like the pictures. I don't ask them anything."
- The same, second tap: "My aunt would have had your fortune done before your coat was off. I'm only tidying."
- The Star: "That one's always on top. I've stopped putting it back."
- Where the deck came from: "It was on the table one morning. I've asked everyone in the house. I've asked some of them twice."
- The tentacle with a catnip mouse: "Catnip isn't supposed to work on those. I've made a note."
- A mouse left by the drain: "That's a present. Not for us."
- Madame Verdigris: "Springs, a bellows, and a very good wig. I've had the back off her. There's nothing in there that could know about Tuesday."

**New drafts, not approved yet:**

- Madame Verdigris, second tap: "The bell rang. I opened the door, and there she was on the steps with her hands in her lap. I looked up the street and down it. Then I asked her in. It seemed rude not to."
- Her cabinet: "The cabinet was my idea. She kept turning up in other chairs."
- The label on her wrist: "It has her name on it, and ours. Nothing about who sent her, or why they ran."

## When a part is done

- Run the tests, and add one that wakes Madame Verdigris, deals a Celtic Cross and turns all ten cards.
- Look at it on a phone. Most visitors are on one.
- Check what it adds to the download. The cards are 6 MB altogether, and a reading should fetch well under 1 MB of them.
- Add the new files and saved names to `docs/code-map.md`, and the new things to the catalogue and the credits.
- Add a dated entry to the narrative design log and the design record.
