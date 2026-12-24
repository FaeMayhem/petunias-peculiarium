# Bugs the tests found (24 December 2026)

Worst first. "Fixed" means fixed on the branch `holiday/site-foundation`.

| # | What went wrong | For whom | Where | State |
|---|---|---|---|---|
| 1 | Pressing "View as visitor" a second time, before going back, replaced Marie's put-by things with the visitor's empty ones. Her curator key, finds and choices on that device were gone. | Marie | `games.js` | Fixed, tested |
| 2 | Finds could vanish: with two pages open in two tabs, finding something in the second wiped out the find from the first. | Visitors | `curios.js` | Fixed, tested |
| 3 | Rooms meant to be shut open to anyone holding the house key, through a link such as `?room=astro`: the astrology room, the clearing, the 1871 kitchen, the Society room, the laboratory, and Atticus's tunnels before 3 January. The library's card catalogue offers visitors "Go there" for the tunnels, the laboratory and the Society room. | Visitors | `rooms.js` | **Open** |
| 4 | The crystal ball in the séance parlor does nothing. The code looks for a separate picture of the ball that is no longer in the room, and stops. | Everyone | `rooms.js` | **Open** |
| 5 | The house's Settings and the Aa panel undid each other: "Calm motion" chosen in the house was lost at the next change in the Aa panel. | Visitors who need calm motion | `access.js` | Fixed, tested |
| 6 | On a device already set to reduce motion, the house's Settings showed "Calm motion" as off when it was on. | The same | `house.js` | Fixed, tested |
| 7 | Leaving the house in the half-second while a door is opening builds the room anyway, so the next visit starts there instead of in the study. | Rare | `rooms.js` | **Open** |
| 8 | The positions of things in the rooms are first fetched under an old version tag (`?v=1`), so raising `HOTV` has no effect. After a re-render, a returning visitor's browser may use old positions until its saved copy expires. | Returning visitors | `rooms.js` | **Open** |
| 9 | Signing the tenancy agreement saved a stray nameless tick. Harmless. | Nobody | `games.js` | Fixed, tested |
| 10 | Backstage was wider than a phone's screen (one long menu). | Marie | `backstage-7q2x.html` | Fixed |

Not a bug: the wireless in Penelope's room asks for recordings that don't exist yet, and shows the script instead, as intended. And the tunnel walk has a longer ending at the culvert for anyone carrying a lantern, but nothing hands out the lantern yet; the code says it comes later.

## Fixes for whoever has `rooms.js`

It was claimed by another chat, so it was left alone. Two of these already have a test marked `todo` in `tests/house.test.js`; take the mark off once it passes.

- **3.** In the `?room=` block near the end of the file, one list of who may enter should answer for the doors, the key ring and the address alike. Smallest version: before the last `fade(...)`, turn visitors away from `astro`, `beyond` and `celkitchen` unless `pec-curator` is set; from `tunnels` unless `tunnelsOpen()`; from `society` unless `So.hasRoom()`; and from `lab` using the same rule as the cellar door in `hall()`.
- **4.** In `parlor()`, the ball's tap: do the swirl only if `.rm-ball` exists (`if (bl) { … }`). The answer then shows as before. The swirl itself needs the ball's picture back.
- **7.** At the top of `build(name)`: do nothing if the visitor is no longer in the house (`if (!document.body.classList.contains('in-house')) return;`).
- **8.** Move `var HOTV` above the first fetch and use it in all three places.
