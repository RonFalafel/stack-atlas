# Arranging the map

You place every service. No script does it for you: which things belong side by side is a matter of meaning, and automatic placement gives a map that nobody can read. The script only draws the lines around what you placed.

## The file

`layout/map.txt` is a grid. One line is one row, one word is one service, `.` is an empty cell. Lines with `#` are notes.

```
# the main path is row 2
.         stripe    .          .
web-shop  gateway   checkout   orders
phone-app .         payments   warehouse
.         users-db  orders-db  .
```

The first build writes a plain list there. Replace it, with the line that says so. Groups and areas get their boxes from the cells: a box is the smallest rectangle around its services.

## How to do it

1. **Main path first**: one straight row, left to right, a little above the middle.
2. **Each group is a small block** (2x2, 2x3, 1x4) next to where it touches the main path. Nobody else may stand inside its rectangle.
3. **Areas around it**: clients on the left, third parties on top, stores below or on the right. An area is a rectangle too.
4. **Stores and third parties go next to their main user**: the database of orders under orders, the mail vendor above the mail sender. Not above the first column of a group or an area: its title is there, and the line would cross it.
5. **Inside a group**, the service with the most lines to the outside goes on that side.
6. **Leave some cells empty**, 10 to 25%. A line runs straight through an empty cell, and has to go around a full one. If A sends to B two cells away, keep the cell between them empty.
7. **Think of the screen**: about 1.9 times as wide as high. As a start: 12 services 5x3, 30 services 8x5, 60 services 11x7, 100 services 14x9.

## Then look

`build`, `shot DIR map`, open the picture. It has all lines except those of the `quiet` services; a reader starts with fewer (`--detail calm`). Ask:

- Do I see the main path at once?
- Which line is the longest, and would moving one service shorten it? (`hints` lists them)
- Which arrows go right to left? Some are true (a webhook, an event back). Others mean that two services should change places.
- Is there a big hole, or a corner where ten lines meet?
- Does one service send lines all over the map (a proxy for every admin page, a monitor)? Put it in `quiet`: its lines show when someone points at it.
- Are the names small? The map is too high: use fewer rows and more columns.
- Can I tell every logo at this size? A soft shape or a detailed drawing turns into a smudge: take an icon from `assets/icons/`.

Change whole blocks first, single services last. Two or three rounds are enough.

## The other views

- **Board** (`layout/board.txt`): the groups as cards with their services inside, in the same way, with group ids (or the id of an area without groups). You write this one too: the main path on one row, the other cards near the ones they talk to, 4 to 7 cards in a row. A card is wide, so use fewer rows than you would think. An area with more than one card gets a box, and no card of another area may stand inside it.
- **Metro** is drawn from the flows, with the stops where they stand on the map and the empty rows taken out. Only if that looks wrong, write `layout/metro.txt` (service ids, as on the map). Two flows that share a way run side by side, so more than about 8 flows get hard to follow.
- **A flow on its own** is placed by a simple rule: the longest chain on one row, side steps above and below. If one looks wrong, write `layout/flow-<id>.txt` (for a proposal on its own too).
- **A proposal** uses today's map and finds a cell for what is new. If the cell is a bad one, make room in the group in `map.txt`.
