"""Where services stand. A person or an agent writes it as a text grid, one service per cell:

  # layout/map.txt
  web-shop  gateway  orders    orders-db
  phone-app .        payments  .

This file reads and writes that grid, finds a free cell for a service that is not in it yet, and says
what makes the drawing hard to follow. Standard library only.
"""
import difflib
import math

HEAD = "# One service per cell, one line per row, \".\" is an empty cell. Move them by hand, then build again.\n"
DRAFT = "# This is only a list so far. Delete this line when you have arranged it.\n"


class Places:
    """Cells of services, and the rectangles (col, row, width, height) of groups and areas around them."""

    def __init__(self, cell=None):
        self.cell, self.group, self.area = dict(cell or {}), {}, {}
        self.size()

    def size(self):
        self.cols = max([c + 1 for c, _ in self.cell.values()], default=0)
        self.rows = max([r + 1 for _, r in self.cell.values()], default=0)

    def outline(self, group_of, area_of):
        """Draws the boxes: each is the smallest one around its services."""
        self.size()
        for name, home in (("group", group_of), ("area", area_of)):
            boxes = {}
            for s, (c, r) in self.cell.items():
                if home.get(s):
                    boxes.setdefault(home[s], []).append((c, r))
            setattr(self, name, {k: around(cells) for k, cells in boxes.items()})
        return self


def around(cells):
    left, top = min(c for c, _ in cells), min(r for _, r in cells)
    return left, top, max(c for c, _ in cells) - left + 1, max(r for _, r in cells) - top + 1


def inside(rect):
    c, r, w, h = rect
    return [(x, y) for y in range(r, r + h) for x in range(c, c + w)]


# ---------------------------------------------------------------- the text

def read(text, known, where):
    """The cells of a text grid, and what is wrong with it."""
    cell, notes, row = {}, [], 0
    for line in text.splitlines():
        if line.strip().startswith("#"):
            continue
        for c, s in enumerate(line.split()):
            if s == ".":
                continue
            if s not in known:
                close = difflib.get_close_matches(s, known, 1, 0.75)
                notes.append('%s: no "%s". %s' % (where, s, 'Did you mean "%s"?' % close[0] if close else "Its cell is empty now"))
            elif s in cell:
                notes.append('%s: "%s" is there twice, the first one counts' % (where, s))
            else:
                cell[s] = (c, row)
        row += 1
    if cell:                                         # empty lines at the top are not part of the map
        top = min(r for _, r in cell.values())
        cell = {s: (c, r - top) for s, (c, r) in cell.items()}
    return cell, notes


def write(places, old=""):
    notes = [x for x in old.splitlines() if x.strip().startswith("#")]
    at = {spot: s for s, spot in places.cell.items()}
    rows = [[at.get((c, r), ".") for c in range(places.cols)] for r in range(places.rows)]
    wide = [max(len(row[c]) for row in rows) for c in range(places.cols)] if rows else []
    return ("\n".join(notes) + "\n" if notes else HEAD) + "".join(
        "  ".join(x.ljust(w) for x, w in zip(row, wide)).rstrip() + "\n" for row in rows)


# ---------------------------------------------------------------- without a grid, or with a hole in it

def draft(blocks, wide=1.6):
    """A plain start: the areas side by side, the groups of an area under each other. blocks: [[[id, ...], ...], ...]"""
    count = sum(len(g) for area in blocks for g in area)
    height = max(2, math.ceil(math.sqrt(count / wide))) if count > 3 else count
    cell, left = {}, 0
    for area in blocks:
        x, y, w = left, 0, 0
        for ids in area:
            gw = max(1, math.ceil(len(ids) / height))
            gh = math.ceil(len(ids) / gw)
            if y and y + gh > height:
                x, y, w = x + w, 0, 0
            for i, s in enumerate(ids):
                cell[s] = (x + i % gw, y + i // gw)
            y, w = y + gh, max(w, gw)
        left = x + w
    return cell


def squeeze(cell):
    """The same places without the rows and columns that are empty now."""
    cols, rows = sorted({c for c, _ in cell.values()}), sorted({r for _, r in cell.values()})
    return {s: (cols.index(c), rows.index(r)) for s, (c, r) in cell.items()}


def between(places, path):
    """The empty cells that a straight main path runs through."""
    out = set()
    for a, b in zip(path, path[1:]):
        if a in places.cell and b in places.cell:
            (c, r), (x, y) = places.cell[a], places.cell[b]
            if r == y:
                out |= {(i, r) for i in range(min(c, x) + 1, max(c, x))}
    return out


def add(places, s, group, area, links, group_of, area_of, path=()):
    """Finds a cell for a service that has none. What is there stays, at most the rows below move down."""
    taken = set(places.cell.values()) | between(places, path)
    near = [places.cell[b if a == s else a] for a, b in links if s in (a, b) and (b if a == s else a) in places.cell]

    def far(spot):
        return sum(abs(spot[0] - c) + abs(spot[1] - r) for c, r in near), spot

    def clean(rect):
        """Would this box of the group stay clear of the other groups, and of services outside the area?"""
        cells = set(inside(rect))
        return not any(cells & set(inside(r)) for g, r in places.group.items() if g != group) \
            and all(area_of.get(o) == area for o, spot in places.cell.items() if spot in cells)
    box = places.group.get(group)
    spots = [x for x in inside(box) if x not in taken] if box else []
    if not spots and box:                            # next to the group, when nobody else stands there
        c, r, w, h = box
        for spot in [(c + w, y) for y in range(r, r + h)] + [(x, r + h) for x in range(c, c + w)]:
            if spot not in taken and spot[0] < places.cols and spot[1] < places.rows \
                    and clean(around([(c, r), (c + w - 1, r + h - 1), spot])):
                spots.append(spot)
    if not spots and not box and area in places.area:
        grouped = {x for rect in places.group.values() for x in inside(rect)}
        spots = [x for x in inside(places.area[area]) if x not in taken and x not in grouped]
    if spots:
        spot = min(spots, key=far)
    else:                                            # a new row under the group, or under the area
        c, r, w, h = box or places.area.get(area) or (0, 0, 1, places.rows)
        places.cell = {o: (x, y + (y >= r + h)) for o, (x, y) in places.cell.items()}
        near = [places.cell[b if a == s else a] for a, b in links if s in (a, b) and (b if a == s else a) in places.cell]
        spot = min([(x, r + h) for x in range(c, c + w)], key=far)
    places.cell[s] = spot
    group_of[s], area_of[s] = group, area
    places.outline(group_of, area_of)


def steps(pairs):
    """Places the services of one flow: the longest chain on one row, the others above and below it."""
    depth, parent = {}, {}
    for a, b in pairs:
        depth.setdefault(a, 0)
        if b not in depth:
            depth[b], parent[b] = depth[a] + 1, a
    chain = [max(depth, key=lambda s: depth[s])]
    while chain[-1] in parent:
        chain.append(parent[chain[-1]])
    cell = {s: (depth[s], 0) for s in chain}
    for s in depth:
        if s in cell:
            continue
        near = [cell[b if a == s else a] for a, b in pairs if s in (a, b) and (b if a == s else a) in cell]
        far = max(3, len(depth) // 3 + 1)
        spots = [(c, r) for r in range(-far, far + 1) for c in range(max(0, depth[s] - 1), depth[s] + 2) if (c, r) not in cell.values()]
        cell[s] = min(spots, key=lambda p: (sum(abs(p[0] - c) + 1.2 * abs(p[1] - r) + 0.7 * (p[0] != c and p[1] != r) for c, r in near)
                                            + 0.3 * abs(p[0] - depth[s]) + 0.1 * (p[1] < 0), p))
    rows, cols = sorted({r for _, r in cell.values()}), sorted({c for c, _ in cell.values()})
    return {s: (cols.index(c), rows.index(r)) for s, (c, r) in cell.items()}


# ---------------------------------------------------------------- what to move

def split(places, group_of, area_of, names, word="services"):
    """Boxes with someone else inside. The drawing would say something untrue, so these come first."""
    out = []
    for kind, boxes, home in (("group", places.group, group_of), ("area", places.area, area_of)):
        for g, rect in boxes.items():
            cells = set(inside(rect))
            strange = [s for s, spot in places.cell.items() if spot in cells and home.get(s) != g]
            if strange and not g.startswith("~"):    # the box of the area says it for a group without a title
                out.append('%s "%s" has %s inside its box: move %s out, or the %s of "%s" closer together' % (
                    kind, names.get(g, g), ", ".join(s.lstrip("~") for s in strange[:4]) + (" and %d more" % (len(strange) - 4) if len(strange) > 4 else ""),
                    "it" if len(strange) == 1 else "them", word, names.get(g, g)))
    return out


def hints(places, links, path, size):
    """What makes this map hard to follow. links: (from, to, both ways). size: pixels of the drawing."""
    cell, out = places.cell, []
    for a, b in zip(path, path[1:]):
        (c, r), (x, y) = cell[a], cell[b]
        if x <= c or y != r:
            out.append("main path: %s > %s goes %s. Best is one row, left to right" % (
                a, b, " and ".join(filter(None, ("back" if x < c else "straight up or down" if x == c else "", "%d rows %s" % (abs(y - r), "down" if y > r else "up") if y != r else "")))))
    back = [(cell[a][0] - cell[b][0], a, b) for a, b, both in links if not both and cell[b][0] < cell[a][0]]
    long = sorted(((abs(cell[a][0] - cell[b][0]) + abs(cell[a][1] - cell[b][1]), a, b) for a, b, _ in links), reverse=True)
    total = sum(x[0] for x in long)
    out.append("%d lines, %.1f cells long on average, %d go right to left" % (len(long), total / max(1, len(long)), len(back)))
    for n, a, b in long[:8]:
        if n > 5:
            out.append("long: %s > %s, %d columns and %d rows" % (a, b, abs(cell[a][0] - cell[b][0]), abs(cell[a][1] - cell[b][1])))
    for n, a, b in sorted(back, reverse=True)[:8]:
        out.append("back: %s > %s, %d columns" % (a, b, n))
    if len(back) > 8:
        out.append("back: … and %d more" % (len(back) - 8))
    for s in cell:                                   # would another empty cell or a swap be much better?
        mine = [(b if a == s else a) for a, b, _ in links if s in (a, b)]
        if len(mine) >= 3:
            xs, ys = sorted(cell[o][0] for o in mine), sorted(cell[o][1] for o in mine)
            want, (c, r) = (xs[len(xs) // 2], ys[len(ys) // 2]), cell[s]
            off = abs(want[0] - c) + abs(want[1] - r)
            if off >= 5:
                out.append("far:  %s is at column %d, row %d, most of its partners are around column %d, row %d" % (s, c + 1, r + 1, want[0] + 1, want[1] + 1))
    free = places.cols * places.rows - len(cell)
    shape = size[0] / size[1]
    out.append("%d columns by %d rows, %d of %d cells are empty. The drawing is %.1f times as wide as high%s" % (
        places.cols, places.rows, free, places.cols * places.rows, shape,
        ", a screen about 1.9: use more columns and fewer rows" if shape < 1.6 else ", a screen about 1.9: use fewer columns and more rows" if shape > 2.4 else ""))
    return out
