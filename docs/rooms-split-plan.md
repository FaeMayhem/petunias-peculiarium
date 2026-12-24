# Splitting assets/rooms.js: the plan

Not started. On 24 December 2026 the file was claimed (the 1871 rooms), so this is only the plan. Claim it in the progress doc first, and split it when nobody has unfinished work in it: moving code makes other people's edits impossible to merge.

## Why
One file, 1,900 lines and 239 KB, holds 25 rooms and everything they share. Two chats can't work on two rooms at once, and every visitor downloads all of it.

## The shape
```
assets/rooms/js/core.js        shared: helpers, sounds, lamps, seasons, build(), go(), out(), cards, key ring
assets/rooms/js/<group>.js     the rooms, a few to a file
assets/rooms.js                stays until the end, shrinking
```

| File | Rooms |
|---|---|
| `below` | hall, parlor, kitchen, glasshouse, library, Society room |
| `cellar` | laboratory, tunnels |
| `upstairs` | landing, bathroom, Petunia's rooms, Lodger Wing, Penelope, music, map |
| `top` | attic, roof |
| `outside` | front yard, street, both ends of it |
| `hidden` | occult room, astrology room, the clearing, the 1871 kitchen |

`kitchen()` and `bath()` are the largest single rooms (about 150 and 130 lines).

## How a room signs in
`core.js` offers one object, and each room registers itself. Nothing else changes inside a room.

```js
PeculiariumRoom.add('music', { name: 'The music room', first: 'The music room. Atticus plays…', open: always, build: function (L) { … } });
```

That one entry replaces the places a new room is listed today: `NAMES`, `R3D`, `FIRST`, and the table inside `build()`. `open` answers "may this visitor come in?" once, for doors, key ring and address alike, which also closes bug 3 in [bugs-found.md](bugs-found.md).

## What the rooms share, and must go in core
- **State:** `cur`, `bar`, `frame`, `HOTJ`, `LIGHTS`. Rooms read `cur` directly, so give them `current()`.
- **Helpers used by almost every room:** `at`, `tap`, `img`, `B`, `T3`, `hotTaps`, `say`, `pick`, `card`, `closeFrame`, `openFrame`, `fade`, `go`, `out`, `ls`, `skyAt`.
- **Sound:** `tone`, `noise`, `water`, `drip`, `creak`, `zap`, `voice`, `scape`, `outdoors`.
- **Sound that outlives a room:** Penelope's wireless (`wire`, `wireOn`, `wireOff`, `wireSet`) plays on through the house. `build()` and `out()` call it, so it belongs in core. The piano roll and the theme need a "leaving" hook instead of being named in `clear()`.
- **Used by rooms in different files:** `linen` (landing or bath, and the clearing), `lodgerLog` and its relatives (kitchen, yard, wharf, tunnels), `astroOpen`, `tunnelsOpen`, `figure`, `expNotice`, `bostonHour`, `bostonDay`.

## Two tools read or write this file
- `tools/build_catalogue.py` finds rooms by looking for `function name(L) {`, `NAMES` and the table in `build()`.
- `tools/seasons_manifest.py` rewrites the line `var SEASONS = …`.

Change both in the same commit as the code they read, then run them and check that `data/catalogue.json` comes out the same.

## Order of work
1. Fix the open bugs in `rooms.js` first, as small separate changes.
2. Move the shared part into `core.js`, leaving every room where it is. Run the tests.
3. Move one small room (`music`). Run the tests.
4. Move the rest, one group to a commit, tests after each.
5. Only then consider fetching a group when its first door opens, so a visitor who never goes upstairs doesn't download it.

The tests already open and leave every room at both sizes and tap everything in each one. That is the check that a move changed nothing.
