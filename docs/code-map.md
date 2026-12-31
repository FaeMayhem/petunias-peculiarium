# Code map

What each script does, what it saves in the visitor's browser, and what depends on what. Written 24 December 2026 from the code itself. When you add a file or a saved name, add a line here.

The site is plain HTML, CSS and JavaScript with no build step. Each script is one self-contained function that puts what others may use on `window`. Scripts are loaded with `defer`, in order, with a version tag (`?v=57`): **change the file, raise its tag on every page that loads it**, or returning visitors may keep the old copy.

## How a page loads

| Where | Scripts, in order |
|---|---|
| `<head>` of nearly every page | `keep.js`, then `access.js` (so larger text and calm motion apply before the page draws). A 3D page (`lab/`) loads the two itself if visitors use it |
| Most pages | `cabinet.js`, `curios.js`, `wonders.js` |
| Front page | `board`, `cabinet`, `curios`, `sky-stars`, `sky`, `wonders`, `scene`, `weekly`, `house`, `society`, `rooms`, `atmos`, `potions`, `traces` |
| Ledger | `cabinet`, `curios`, `weekly`, `carry`, `wonders` |
| Backstage | also `backstage`, `bookcase`, `curator`, `houselog`, `parcels`, `promos`, `tv`, `reanimate` |

`curios.js` loads five more by itself: `games.js`, `subject.js`, `notebook.js`, `shelves.js`, `motion.js`. Their version tags are in `curios.js`, not in the pages.

## The house

| File | What it does | Offers | Leans on |
|---|---|---|---|
| `scene.js` | The study on the front page: the desk, the window, things that change with the day | `PeculiariumScene` | `PecSky` |
| `house.js` | Walking into that study: the six-sided room, turning, zooming, the door, the key, the Settings panel | `PeculiariumHouse` (`enter`, `leave`, and `ui` once built) | Games, Rooms, Society, Shelves, Subject, Atmos, Traces |
| `rooms.js` | All 25 other rooms, their sounds, lamps, seasons and taps, and Marie's key ring | `PeculiariumRooms` (`go`, `out`, `current`, `keys`) | `PeculiariumHouse.ui`, PecSky, Society, Games, Shelves, Atmos |
| `society.js` | The desk drawer, envelopes, teacups, members, guest rooms | `PeculiariumSociety`, `PeculiariumSay` | `PeculiariumHouse.ui`, Rooms, Curios, the worker |
| `sky.js`, `sky-stars.js` | Boston's real sky for every window and outdoor room | `PecSky` | Open-Meteo |
| `atmos.js` | Dust, mist, snow and rain in the air (PixiJS, loaded only inside the house) | `PeculiariumAtmos` | |
| `shelves.js` | What is on each bookcase; potions and sips | `PeculiariumShelves`, `PeculiariumPotion` | Games |
| `potions.js` | The pipe, the tins and the haze | `PeculiariumHaze` | Scene |
| `traces.js` | The anonymous visit log | `PeculiariumTraces` | the worker |
| `stepback.js` | The Closer/Farther slider and the Reset button in every 3D room (Marie's room, sandbox, archive, board, Copp's Hill, night shift, bells). A new 3D room should load it too: how is at the top of the file | `StepBack` | |
| `house3d/house.js`, `house3d/house.json` | **The house in real 3D, one page** (`lab/house.html?room=...`): fetches one room at a time from `assets/<room>-baked/`, doors, lamps, taps and lines, pictures for devices without 3D. house.json says which rooms exist, which are `open` to visitors and where each door leads | `__pb` (tests) | `hours.js`, `sky.js`, three.js |
| `house-plan/plan.js`, `house-plan/plan.json` | **The house to scale, floor by floor, in 3D** (`lab/house-plan.html`, backstage only). plan.json is written by `tools/house_plan.py`; add or move a room there, on the backstage plan and in `KEYS` together (`tests/house-plan.test.js` checks) | `__plan` (tests) | three.js |
| `hours.js` | Petunia's hours: which rooms she keeps lit at any Boston time | `PecHours` | |
| `turntable.js` | Turning a 3D thing in your hand (the icebox) | `spin`, `stop` | three.js |

A room is drawn inside the study's own box: `rooms.js` puts a layer over each face and turns it on with `ui.guest(true)`. Where things sit in a room comes from `assets/rooms/<room>-hot.json`, written by Blender.

### One way to do each thing (31 December 2026)

| To | By touch or mouse | By keyboard | Where it lives |
|---|---|---|---|
| Look round | Drag; or the two turning buttons on the bar, a quarter turn each | Left and right arrows | `house.js`, `bar.js`, each 3D page |
| Look up and down, or walk | Drag; in 3D, tap the floor | Up and down arrows: look in a picture room, walk in a 3D one | the same |
| Look closer, stand back, straighten up | Pinch or scroll; Closer, Farther, Straight on the bar | `+`, `-`, `0` | `house.js`, `bar.js` |
| Touch a thing | Tap it. A finger that lands within 22 pixels of it on bare wall counts (`thumbs()`) | Tab: the room turns to face it (`keyboardLook()`), then Enter | `house.js`; `listed()` in `house3d/house.js`; `.th-things` in the Theatre |
| Shut a card | Its × at the top right, or a tap outside it | Escape. The focus goes into a card and back to the thing it came from (`minder()`) | `house.js`; `HOUSEHOLD.card` in `house3d/house.js` |
| Leave | Out on the bar, or the door | Escape, with nothing open | `bar.js` |

What can be touched isn't labelled. If you stand still, one thing in view catches the light, once (`gleams()`, three at most a visit; it sends `pec-gleam`), and never while anything else is asking (`.h-glint`). A new 3D page that answers the arrow keys puts `data-turns` on its `<html>`.

## Finds, games and the ledger

| File | What it does | Offers |
|---|---|---|
| `curios.js` | The ten specimens and their keyholes, whispers, the ledger's jars, ghosts, messages, the theme | `PeculiariumCurios` (`specimens`, `found`, `count`, `complete`) |
| `weekly.js` | One find with each episode, from Episode 9 | |
| `subject.js` | The Works: the skull marks, the Subject's chart, and the schedule of organs (`WORKS`: one with each episode that gives one, from its Sunday, with the ledger's hint). Where each jar stands in the house is `ORGANS` in `rooms.js` (`organHere()` places it; tap it and it goes down to the laboratory). `tests/organs.test.js` | `PeculiariumSubject` (`collectOrgan`, `waiting`) |
| `games.js` | The tenancy agreement, the gaming table, and "View as visitor" | `PeculiariumGames` |
| `wonders.js` | Seasonal outfits, the visiting specimen, the locked drawer, weather on the jar | `PeculiariumWonders` |
| `carry.js` | The ledger's rank, with a line for each game, and "Bring your collection" | |
| `notebook.js` | The lodger's notebook, on every page and in every room: found, still to find, the rules. Reads the keep, `games.js` (the rule books), `weekly.js`, `subject.js`, `wonders.js`. Saves nothing | `PeculiariumNotebook` (`open`, `close`) |
| `bar.js` | The one bar at the foot of every room and 3D page: Out, Notebook, Keys, Closer, Straighten, Farther, Full screen, More, with Turn left and Turn right at the two ends of the room's name. It presses the old controls, which are hidden (`JOBS`, `HIDE`); More lists what belongs to one room. A new 3D page needs its tag last, and a way out marked `data-out` | |
| `fullscreen.js` | The full screen button in the house and on the 3D pages. `data-at` places it; a new 3D page needs the tag. Not shown on iPhones, which have no full screen for a page | |
| `keeping.js` | Keeping House: where Petunia and Atticus are and what they are doing, worked out from the date and Boston's clock. Once a fortnight a question takes hold of her for six days (`QUESTIONS`, `LOOKS`, `CAT`, `NOTES`; the days are `STAGES`): she gets worse by the calendar, the same for everyone, and on the sixth evening Atticus sees to her. Step 2 (27 Dec): bringing her back (`COAX`, `SIGNS`, `PAGES` on the questions; `coax`, `dish`, `tube`, `here` for rooms.js; the study's bottle and lamp here). Opened to visitors 27 Dec: `games.js` loads it for anyone with Keeping House ticked, and always on Marie's devices; the backstage panel stays hers. `tests/keys.test.js` has the night padlock and the Season One case | `PeculiariumKeeping` (`at(date)`, `coax`, `dish`, `tube`, `here`, `state`) |
| **`keep.js`** | **The shared keep: finds, rank and settings in one place ** | `PeculiariumKeep` |
| `reanimate.js` | The reanimation scene | `PeculiariumReanimate` |

## Other pages

`access.js` reading options and the Aa button · `cabinet.js` the jar's blink, lamplight, large pictures, cabinet sounds · `board.js` the notice board · `tv.js`, `promos.js` the Televisor · `motion.js` cards that open with weight (GSAP) · `backstage.js`, `bookcase.js`, `curator.js`, `houselog.js`, `parcels.js` Marie's backstage · `room3d-test.js`, `copps/`, `sandbox/`, `nightshift/`, `board/`, `experiment/` the separate 3D pages under `lab/` and `experiment.html`.

`worker/board-worker.js` is the only server code (Cloudflare). The site finds it through `api_url` in `data/notes.json`: notes, `/society/*`, `/visit`, `/letter`, `/tidy`.

## Messages between scripts

| Event | Sent by | Heard by |
|---|---|---|
| `pec-house-built` | house | society |
| `pec-house-leave` | house | rooms, society |
| `pec-facing` (which wall) | house | house, society, traces |
| `pec-games` (choices changed) | games | games, subject, house |
| `pec-find` | scene, house, society | traces |
| `pec-trunk-open`, `pec-trunk-tap` | scene | wonders |

## What is saved in the visitor's browser

All in `localStorage`. **Renaming or reshaping any of these would lose people's progress.** "View as visitor" sets aside everything that starts with `pec-` except `pec-access`, so a new saved name must start with `pec-`.

### Finds and progress
| Name | Holds | Written by | Also read by |
|---|---|---|---|
| `pec-specimens` | `{ id: when }`, the ten keyholes | curios, carry, society, backstage | access, subject, rooms, room3d-test, keep |
| `pec-weekly` | `{ id: when }`, episode finds | weekly | curios, keep |
| `pec-organs` | `{ id: when }`, The Works | subject | games, rooms, keep |
| `pec-visitors` | `{ "2026-12": name }`, visiting specimens | wonders | keep |
| `pec-collector`, `pec-earned` | `1` once all ten are found | curios, carry, society, keep | board, backstage, society |
| `pec-messages`, `pec-waiting` | messages from beyond: read, and still waiting | curios | |
| `pec-keeping` | how bad you have seen Petunia in this spell, and which of Atticus's notes you have had | keeping | notebook |
| `pec-ghosts-seen`, `pec-companions` | the parade; the ghosts keeping you company | curios | curator |
| `pec-extras-open`, `pec-been-board`, `pec-been-seance`, `pec-been-ep3`, `pec-seen-planchette` | which Extras drawers have opened, and why | curios, scene | curios |

### Choices and settings
| Name | Holds | Written by |
|---|---|---|
| `pec-games` | `{ signed, house, works, later }` | games |
| `pec-access` | `{ big, contrast, easyfont, plain, calm }` | access **and** house |
| `pec-clock-off` | `1` hushes the clock | house |
| `pec-air` | dust, 0 to 1 | atmos, house |
| `pec-theme-bg`, `pec-theme-heard` | the theme in the background | curios |
| `pec-subject-told`, `pec-works-moved-told` | notes about The Works already shown | subject, games |
| `pec-peeled` | the notice board's stickers | board |
| `pec-mirror-cam` | the guest-room mirror may use the camera | society |

### The house remembers
| Name | Holds | Written by |
|---|---|---|
| `pec-housekey` | the iron key has been taken | house |
| `pec-house-seen`, `pec-house-turned`, `pec-table-seen` | first-visit hints already given | house |
| `pec-rm-seen-<room>`, `pec-beta-told-<room>`, `pec-lights-<room>`, `pec-lights-told` | first line heard; the testers' note shown; which lamps are out | rooms |
| `pec-kitchen`, `pec-bath`, `pec-plumbing`, `pec-glass`, `pec-washing`, `pec-moths` | the state of the range, tub, pipes, plants, washing; no spiders | rooms |
| `pec-crow`, `pec-lodger`, `pec-lodger-took` | the crow's gifts; the Lodger Below | rooms |
| `pec-sexton-open`, `pec-rm-bonesnote` | the padlock; a note already read | rooms |
| `pec-lantern` | having a lantern for the tunnel walk. Read by rooms, but nothing gives a visitor this lantern yet, so nobody can reach the culvert at the end. (The night shift's lantern is a separate one, `ns-lantern`) | |
| `pec-room-*` | the guest room's picture, stove and tea | society |
| `pec-boosts`, `pec-sips`, `pec-snatch-<id>`, `pec-sims-note` | potions drunk or taken away | shelves |
| `pec-peeper`, `pec-jar-warm`, `pec-last` | the window; the jar's scarf; last visit | scene, wonders |
| `pec-sandbox-steps`, `pec-board-*`, `pec-exp-*` | the 3D pages | their own scripts |

### Who this is
`pec-member`, `pec-member-info`, `pec-member-card`, `pec-member-parcel`, `pec-member-backstage` (a Society member) · `pec-curator`, `pec-curator-key`, `pec-cur-fire`, `pec-desk` (Marie's devices) · `pec-vid` (the random id for the visit log) · `pecpreview-on`, `pecpreview-snapshot` ("View as visitor").

`sessionStorage`, forgotten when the tab closes: `pec-weather` (shared by scene, sky, wonders and society), `pec-who`, `pec-reenter`, `pec-theme-at`, `pec-paraded`, `pec-pipe-hint`, `pec-jar-brolly`, `pec-jar-fan`, `pec-copps-lantern`, and counters that make sure lines don't repeat (`h-…`, `rm-…`, `r3-…`).

## The shared keep

`assets/keep.js` moves nothing: it reads and writes the names above. A find is only ever added; it looks again before each write, so two tabs can't undo each other; and a damaged save is set aside as `pec-rescue-<name>` before anything replaces it.

Everything that saves finds or settings now goes through it: `weekly`, `subject`, `wonders` (the visiting specimens), `carry`, `society` (jars from a calling card), `curios`, `access`, `house`, `atmos`, `games`. `rooms.js` and `room3d-test.js` still read `pec-specimens` directly, and `backstage.js` sets and clears it for testing.

Two things look alike and are separate:

- **Rank** (`rank()`): the one ladder, shown in the ledger and beside the name on a pinned note (as its place in the list, so don't insert a rank in the middle). `LADDER` (names and marks) and `FEEDS` (what counts, and how many marks a week each may add) are at the top of that part of `keep.js`. Marie confirmed the names, order and numbers on 27 December. Rank is worked out from the finds each time and never saved. Marks over a week's limit wait and go in by themselves. The top rank opens with the finale, 11 April 2027.
- **A teacup's gilding** (`collector()`): 0 to 3, for the ten specimens only. The worker keeps it as `rank`. It has no names any more; Apprentice, Anatomist and Curator are gone.

The episode finds (`weekly`) are their own kind. They are not pieces of the Subject (`organs`).

## The lodger's keys

`KEYS` in `keep.js`: one with each rank, shown in the hollow at the back of the notebook. `mayEnter()` in `rooms.js` asks `PeculiariumKeep.holds(room)`, so a key opens an unreleased room to whoever has earned it. A key only adds a way in. Two have nothing to turn yet: Copp's Hill stands open to everyone while `COPPS_ALWAYS_OPEN` is true in `rooms.js`, and the attic's Season One case has nothing in it until the season ends.

## The notebook on a 3D page

`<script src="assets/keep.js"></script>` then `<script src="assets/curios.js" data-notebook-only="right:12px;top:64px"></script>` (with version tags), before the page's own scripts. The value says where the book sits. curios.js then brings the notebook and the list of specimens, and nothing else.
