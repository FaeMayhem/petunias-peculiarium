# Bugs the tests found (24 December 2026)

Worst first. "Fixed" went live with the site foundation merge on 24 December 2026.

| # | What went wrong | For whom | Where | State |
|---|---|---|---|---|
| 1 | Pressing "View as visitor" a second time, before going back, replaced Marie's put-by things with the visitor's empty ones. Her curator key, finds and choices on that device were gone. | Marie | `games.js` | Fixed, tested |
| 2 | Finds could vanish: with two pages open in two tabs, finding something in the second wiped out the find from the first. | Visitors | `curios.js` | Fixed, tested |
| 3 | Rooms meant to be shut open to anyone holding the house key, through a link such as `?room=astro`: the astrology room, the clearing, the 1871 kitchen, the Society room, the laboratory, and Atticus's tunnels before 3 January. The library's card catalogue offers visitors "Go there" for the tunnels, the laboratory and the Society room. | Visitors | `rooms.js` | Fixed |
| 4 | The crystal ball in the séance parlor does nothing. The code looks for a separate picture of the ball that is no longer in the room, and stops. | Everyone | `rooms.js` | Fixed |
| 5 | The house's Settings and the Aa panel undid each other: "Calm motion" chosen in the house was lost at the next change in the Aa panel. | Visitors who need calm motion | `access.js` | Fixed, tested |
| 6 | On a device already set to reduce motion, the house's Settings showed "Calm motion" as off when it was on. | The same | `house.js` | Fixed, tested |
| 7 | Leaving the house in the half-second while a door is opening builds the room anyway, so the next visit starts there instead of in the study. | Rare | `rooms.js` | Fixed |
| 8 | The positions of things in the rooms are first fetched under an old version tag (`?v=1`), so raising `HOTV` has no effect. After a re-render, a returning visitor's browser may use old positions until its saved copy expires. | Returning visitors | `rooms.js` | Fixed |
| 9 | Signing the tenancy agreement saved a stray nameless tick. Harmless. | Nobody | `games.js` | Fixed, tested |
| 10 | Backstage was wider than a phone's screen (one long menu). | Marie | `backstage-7q2x.html` | Fixed |

Not a bug: the wireless in Penelope's room asks for recordings that don't exist yet, and shows the script instead, as intended.

## The rooms file, 24 December, evening

3, 4, 7 and 8 are fixed in `rooms.js` v107, each with a test except 8. Bug 3 also covered Penelope's room and the chained case, found while fixing it.

**To open a room to everyone:** change `UNRELEASED` in `rooms.js` (give the room a date, or take it out). The doors, the address, and the beta testers' note all follow it. `catalogue.html` has its own short list for the tunnels and Penelope's room (`shutYet`); change that too.
