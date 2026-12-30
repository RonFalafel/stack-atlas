"""Draws the lines between services that stand on a grid. Standard library only.

The grid is seen as a lattice with twice as many steps: even numbers are the gaps between the cells, odd
numbers the middle of a column or a row. Cells with somebody else in them are closed, names included.

  1. route   a search over the lattice. A step costs its length; corners, crossings and crowded gaps cost
             extra (the constants below). What leaves one service in the same direction becomes a net,
             which is drawn as one trunk with branches.
  2. lanes   where several nets use the same gap, each gets a lane of its own. The order of the lanes is
             tried out, and the one with the fewest crossings stays.
  3. pixels  a gap gets as wide as its lanes and the titles in it need.
"""
import heapq
from collections import Counter, defaultdict

RIGHT, DOWN, LEFT, UP = 0, 1, 2, 3
STEP = ((1, 0), (0, 1), (-1, 0), (0, -1))
BEND, CROSS, TURN_CROSS, BUSY, BUSY_PORT, SHARED = 0.95, 0.75, 0.3, 0.07, 0.28, 0.12


class Link:
    """One line on the map: everything two services send each other."""

    def __init__(self, a, b, both=False, style="on", rank=1):
        self.a, self.b, self.both, self.style, self.rank = a, b, both, style, rank  # rank: 0 main path, 1 in a flow, 2 other, 3 hidden until asked for
        self.net = self.flow = None
        self.path = []
        self.points = []


def make_nets(links):
    """Gives every link a net. The main path is one net; then the service with most lines the same way first."""
    free = []
    for l in links:
        if l.rank == 0:
            l.net = ("main",)
        else:
            free.append(l)
    while free:
        size = defaultdict(list)
        for l in free:
            look = (l.style, l.rank == 3)
            size[(l.a, "both" if l.both else "out") + look].append(l)
            size[(l.b, "both" if l.both else "in") + look].append(l)
        key = max(size, key=lambda k: (len(size[k]), k[1] == "out", str(k)))
        for l in size[key]:
            l.net = key
        done = set(map(id, size[key]))
        free = [l for l in free if id(l) not in done]


class Router:
    def __init__(self, cols, rows, cell, avoid_top=(), avoid_cross=()):
        """avoid_top: cells with a title above them. avoid_cross: (gap, row) spots where a title is crossed."""
        self.w, self.h = 2 * cols + 1, 2 * rows + 1
        self.cell = cell
        self.taken = {(2 * c + 1, 2 * r + 1) for c, r in cell.values()}
        self.avoid_top = {(2 * c + 1, 2 * r + 1) for c, r in avoid_top}
        self.avoid_cross = {(2 * c, 2 * r) for c, r in avoid_cross}
        self.on = defaultdict(Counter)     # lattice step -> nets on it
        self.passing = (defaultdict(Counter), defaultdict(Counter))  # point -> nets going straight through: level, upright
        self.turning = defaultdict(Counter)

    def spot(self, s):
        c, r = self.cell[s]
        return 2 * c + 1, 2 * r + 1

    def walk(self, a, b, net):
        """The cheapest way from service a to service b, as lattice points."""
        start, goal = self.spot(a), self.spot(b)
        best, came = {}, {}
        heap = []
        w, h, taken = self.w, self.h, self.taken
        for d in range(4):
            state = (start[0], start[1], d)
            first = {RIGHT: 0.0, DOWN: 0.25, UP: 0.25, LEFT: 0.6}[d]
            best[state] = first
            heapq.heappush(heap, (first, state))
        while heap:
            value, state = heapq.heappop(heap)
            if value > best[state]:
                continue
            x, y, d = state
            if (x, y) == goal:
                path = [(x, y)]
                while state in came:
                    state = came[state]
                    path.append(state[:2])
                return path[::-1]
            for nd in range(4):
                if nd == (d + 2) % 4 or ((x, y) == start and nd != d):
                    continue
                nx, ny = x + STEP[nd][0], y + STEP[nd][1]
                if not (0 <= nx < w and 0 <= ny < h) or ((nx, ny) in taken and (nx, ny) != goal):
                    continue
                v = value + self.price((x, y), (nx, ny), d, nd, net, start, goal)
                nstate = (nx, ny, nd)
                if v < best.get(nstate, 1e18) - 1e-12:
                    best[nstate] = v
                    came[nstate] = state
                    heapq.heappush(heap, (v, nstate))
        return None

    def price(self, p, q, d, nd, net, start, goal):
        step = (p, q) if p < q else (q, p)
        nets = self.on.get(step, ())
        mine = net in nets
        v = 0.5 * (SHARED if mine else 1.0)
        others = len(nets) - mine
        if others:
            v += others * (BUSY_PORT if p in (start, goal) or q in (start, goal) else BUSY)
        if p != start:
            if d != nd:
                v += BEND
                if not mine:
                    v += 0.15 * len(self.turning.get(p, ()))
            elif not mine:
                level = d in (RIGHT, LEFT)
                across = self.passing[1 if level else 0].get(p, ())
                v += CROSS * (len(across) - (net in across)) + TURN_CROSS * len(self.turning.get(p, ()))
                if not level and p in self.avoid_cross:
                    v += 0.9
        x, y = q
        if nd == DOWN and q in self.avoid_top or nd == UP and p in self.avoid_top:
            v += 1.6
        if x in (0, self.w - 1) or y in (0, self.h - 1):
            v += 0.12
        if q == goal:
            v += {RIGHT: 0.0, DOWN: 0.2, UP: 0.35, LEFT: 0.6}[nd]
        return v

    def book(self, link, sign):
        path, net = link.path, link.net
        for i, p in enumerate(path[:-1]):
            q = path[i + 1]
            self.count(self.on, (p, q) if p < q else (q, p), net, sign)
            if i:
                o = path[i - 1]
                if (q[0] - p[0], q[1] - p[1]) == (p[0] - o[0], p[1] - o[1]):
                    self.count(self.passing[0 if p[1] == q[1] else 1], p, net, sign)
                else:
                    self.count(self.turning, p, net, sign)

    @staticmethod
    def count(table, key, net, sign):
        c = table[key]
        c[net] += sign
        if not c[net]:
            del c[net]
            if not c:
                del table[key]

    def route(self, links, passes=2):
        """Routes all links that have no path yet; links with one keep it."""
        todo = [l for l in links if not l.path]
        for l in links:
            if l.path:
                self.book(l, 1)

        def far(l):
            (x, y), (u, v) = self.spot(l.a), self.spot(l.b)
            return abs(x - u) + abs(y - v)
        todo.sort(key=lambda l: (l.rank, far(l), l.a, l.b))
        for n in range(passes):
            for l in todo:
                if n:
                    if l.rank == 0:
                        continue
                    self.book(l, -1)
                l.path = self.walk(l.a, l.b, l.net)
                if l.path is None:
                    raise RuntimeError("no way from %s to %s" % (l.a, l.b))
                self.book(l, 1)


# ---------------------------------------------------------------- lanes

class Run:
    """A straight stretch of one net. level: along a row or a horizontal gap; `at` is its lattice line."""
    __slots__ = ("level", "at", "lo", "hi", "net", "ends", "off")

    def __init__(self, level, at, lo, hi, net):
        self.level, self.at, self.lo, self.hi, self.net = level, at, lo, hi, net
        self.ends, self.off = Counter(), 0.0


def runs_of(path):
    """The straight stretches of a path as (level, at, from, to)."""
    out, i = [], 0
    while i < len(path) - 1:
        level = path[i][1] == path[i + 1][1]
        j = i + 1
        while j < len(path) - 1 and (path[j][1] == path[j + 1][1]) == level:
            j += 1
        k = 0 if level else 1
        out.append((level, path[i][1 - k], path[i][k], path[j][k]))
        i = j
    return out


def lanes(links, taken):
    """Merges the stretches of each net and gives those that share space a lane. Returns {(level, at): [Run]}."""
    parts = defaultdict(list)
    for l in links:
        for level, at, p, q in runs_of(l.path):
            parts[(level, at, l.net)].append((min(p, q), max(p, q)))
    lines, find = defaultdict(list), {}
    for (level, at, net), spans in parts.items():
        spans.sort()
        run = None
        for lo, hi in spans:
            if run and lo <= run.hi:
                run.hi = max(run.hi, hi)
            else:
                run = Run(level, at, lo, hi, net)
                lines[(level, at)].append(run)
                find.setdefault((level, at, net), []).append(run)

    def run_at(level, at, net, p):
        return next(r for r in find[(level, at, net)] if r.lo <= p <= r.hi)

    for l in links:                               # which way a stretch goes on where it ends
        rs = runs_of(l.path)
        for i, (level, at, p, q) in enumerate(rs):
            run = run_at(level, at, l.net, p)
            if i:
                before = rs[i - 1]
                run.ends[(p, 1 if before[2] > before[3] else -1)] += 1
            if i < len(rs) - 1:
                after = rs[i + 1]
                run.ends[(q, 1 if after[3] > after[2] else -1)] += 1

    for (level, at), runs in lines.items():
        for group in clusters(runs, level, at, taken):
            order_lanes(group, level, at, taken)
    return lines, run_at


def share(a, b, level, at, taken):
    """Do two stretches on the same lattice line need two lanes?"""
    if a.lo > b.hi or b.lo > a.hi:
        return False
    if a.hi == b.lo or b.hi == a.lo:              # they only touch: fine on two sides of one service
        p = a.hi if a.hi == b.lo else b.hi
        return ((p, at) if level else (at, p)) not in taken
    return True


def clusters(runs, level, at, taken):
    left, out = list(runs), []
    while left:
        group, todo = [], [left.pop()]
        while todo:
            r = todo.pop()
            group.append(r)
            near = [o for o in left if share(r, o, level, at, taken)]
            left = [o for o in left if o not in near]
            todo += near
        out.append(group)
    return out


def order_lanes(group, level, at, taken):
    n = len(group)
    if n == 1:
        return

    def crossings(a, b):
        """How often a and b cross when a has the lower lane."""
        t = 0.0
        for (p, side), _ in a.ends.items():
            if side > 0:
                t += 1.0 if b.lo < p < b.hi else 0.5 if b.lo <= p <= b.hi else 0
        for (p, side), _ in b.ends.items():
            if side < 0:
                t += 1.0 if a.lo < p < a.hi else 0.5 if a.lo <= p <= a.hi else 0
        return t
    c = [[crossings(a, b) if a is not b else 0 for b in group] for a in group]
    lean = [sum(s for (_, s), _ in r.ends.items()) for r in group]
    order = sorted(range(n), key=lambda i: (lean[i], group[i].lo, str(group[i].net)))
    better = True
    while better:                                 # move one stretch to its best place, until nothing helps
        better = False
        for i in list(order):
            rest = [j for j in order if j != i]
            values = [sum(c[j][i] for j in rest[:k]) + sum(c[i][j] for j in rest[k:]) for k in range(n)]
            k, now = min(range(n), key=lambda k: values[k]), order.index(i)
            if values[k] < values[now] - 1e-9:
                order = rest[:k] + [i] + rest[k:]
                better = True
    lane = {}
    for k, i in enumerate(order):
        lane[i] = max([lane[j] + 1 for j in order[:k] if share(group[i], group[j], level, at, taken)], default=0)
    main = next((lane[i] for i in lane if group[i].net == ("main",)), None)
    middle = main if main is not None and at % 2 else max(lane.values()) / 2
    for i, r in enumerate(group):
        r.off = lane[i] - middle


# ---------------------------------------------------------------- pixels

class Look:
    """Sizes in pixels."""
    lane = 8
    margin = 26
    group_pad = 7
    group_title = 22
    area_pad = 11
    area_title = 26
    between_areas = 14
    gap_x, gap_y = 14, 10        # the least room between two columns, two rows
    into = False                 # do lines run up to the tile, behind the name?


class Dense(Look):
    """For a map with many services: the lines stand closer, so that the names get larger."""
    lane = 6
    margin = 18
    gap_x, gap_y = 10, 6


class Roomy(Look):
    """For a flow on its own: every line is long enough for the number of its step."""
    gap_x, gap_y = 70, 64


class Cards(Look):
    """For the Board, where most arrows are short and go both ways."""
    gap_x, gap_y = 44, 34


class Metro(Look):
    """Thick lines that run side by side."""
    lane = 9
    gap_x, gap_y = 34, 40
    area_title = 44              # a name may stand over its stop
    into = True


def draw(places, links, box, titled_groups, titled_areas, look=Look, wide=None, above=None):
    """Turns cells and routed links into pixels.

    box(id) gives (cell width, tile width, tile height, name height). wide: how wide a group or an area must be for
    its title. above: more room over a row. Returns a dict with the size, the
    services (center x, tile top y), the rectangles of groups and areas, and sets link.points."""
    cell = places.cell
    taken = {(2 * c + 1, 2 * r + 1) for c, r in cell.values()}
    # Lines that are hidden until asked for get lanes of their own, so that they take no room from the others.
    shown, hidden = [l for l in links if l.rank < 3], [l for l in links if l.rank == 3]
    lines, run_at = lanes(shown, taken)
    under, run_under = lanes(hidden, taken)
    size = {s: box(s) for s in cell}
    col_w, row_tile, row_h = [0] * places.cols, [0] * places.rows, [0] * places.rows
    for s, (c, r) in cell.items():
        cw, _, th, nh = size[s]
        col_w[c] = max(col_w[c], cw)
        row_tile[r] = max(row_tile[r], th)
    for s, (c, r) in cell.items():
        _, _, th, nh = size[s]
        row_h[r] = max(row_h[r], row_tile[r] / 2 + th / 2 + nh)
    usual_w = max(col_w, default=60)
    usual_h = max(row_h, default=60)
    col_w = [w or usual_w * 0.6 for w in col_w]
    for rects, pad in ((places.group, look.group_pad), (places.area, look.group_pad + look.area_pad)):
        for k, (c, _, w, _) in rects.items():     # a narrow box gets wide enough for its title
            less = (wide or {}).get(k, 0) - sum(col_w[c:c + w]) - (w - 1) * look.gap_x - 2 * pad
            for i in range(c, c + w):
                col_w[i] += max(0, less) / w
    row_tile = [t or max(row_tile) for t in row_tile]
    row_h = [h or usual_h for h in row_h]

    def edges(rects, along):
        """Which gaps have a rectangle ending before them, and one starting after them."""
        k = 0 if along == "x" else 1
        return {r[k] + r[k + 2] for r in rects}, {r[k] for r in rects}
    groups = {g: r for g, r in places.group.items()}
    gx_end, gx_start = edges(groups.values(), "x")
    gy_end, _ = edges(groups.values(), "y")
    gy_start = {r[1] for g, r in groups.items() if g in titled_groups}
    ax_end, ax_start = edges(places.area.values(), "x")
    ay_end, _ = edges(places.area.values(), "y")
    ay_start = {r[1] for a, r in places.area.items() if a in titled_areas}

    def lane_room(level, k):
        offs = [r.off for r in lines.get((level, 2 * k), ())]
        return (min(offs), max(offs)) if offs else (0, 0)

    def spread(gaps, cells, level, before, after, least):
        """Positions of the cells and of the middle lane of every gap."""
        at, cell_at, gap_at, wide = look.margin, [], [], []
        for k in range(gaps):
            lo, hi = lane_room(level, k)
            left, right = max(least / 2, -lo * look.lane + 6), max(least / 2, hi * look.lane + 6)
            at += before(k) + left
            gap_at.append(at)
            wide.append((left, right))
            at += right + after(k)
            if k < len(cells):
                cell_at.append(at)
                at += cells[k]
        for (upright, at2), runs in under.items():
            if upright == level and at2 % 2 == 0:
                left, right = wide[at2 // 2]
                for r in runs:
                    r.off = max(4 - left, min(right - 4, r.off * look.lane)) / look.lane
        return cell_at, gap_at, at + look.margin

    cols, rows = places.cols, places.rows
    xs, gap_x, width = spread(
        cols + 1, col_w, False,
        lambda k: 0 if k == 0 else 3 + look.group_pad * (k in gx_end) + (look.area_pad + look.between_areas / 2) * (k in ax_end),
        lambda k: 0 if k == cols else 3 + look.group_pad * (k in gx_start) + (look.area_pad + look.between_areas / 2) * (k in ax_start), look.gap_x)
    ys, gap_y, height = spread(
        rows + 1, row_h, True,
        lambda k: 0 if k == 0 else 3 + look.group_pad * (k in gy_end) + (look.area_pad + look.between_areas / 2) * (k in ay_end),
        lambda k: 0 if k == rows else 4 + look.group_title * (k in gy_start) + (look.area_title + look.between_areas / 2) * (k in ay_start) + (above or {}).get(k, 0), look.gap_y)

    mid_x = [x + w / 2 for x, w in zip(xs, col_w)]
    mid_y = [y + t / 2 for y, t in zip(ys, row_tile)]

    def line_x(at, off, room):
        return gap_x[at // 2] + off * look.lane if at % 2 == 0 else mid_x[at // 2] + port(off, room)

    def line_y(at, off, room):
        return gap_y[at // 2] + off * look.lane if at % 2 == 0 else mid_y[at // 2] + port(off, room)

    def port(off, room):
        """Lines that end on the same side of a tile share its length."""
        most, reach = room
        return off * min(9, reach / most) if most else 0

    room = {}
    for (level, at), runs in [*lines.items(), *under.items()]:
        if at % 2:
            for group in clusters(runs, level, at, taken):
                most = max(abs(r.off) for r in group)
                k = 2 if level else 1
                reach = min([size[s][k] / 2 - 7 for s, (c, r) in cell.items()
                             if (r if level else c) == at // 2], default=16)
                for r in group:
                    room[id(r)] = (most, reach)

    out = {"nodes": {}, "groups": {}, "areas": {}}
    for s, (c, r) in cell.items():
        cw, tw, th, nh = size[s]
        out["nodes"][s] = {"x": round(mid_x[c], 1), "y": round(mid_y[r] - th / 2, 1), "w": tw, "h": th, "cw": cw}
    for l in links:
        rs, pts = runs_of(l.path), []
        place = []
        for level, at, p, q in rs:
            run = (run_under if l.rank == 3 else run_at)(level, at, l.net, p)
            place.append((line_y if level else line_x)(at, run.off, room.get(id(run), (0, 0))))
        for i, (level, at, p, q) in enumerate(rs):
            if i == 0:
                pts.append(end_point(cell, size, mid_x, mid_y, l.a, level, q > p, place[0], look.into))
            if i < len(rs) - 1:
                pts.append((place[i + 1], place[i]) if level else (place[i], place[i + 1]))
            else:
                pts.append(end_point(cell, size, mid_x, mid_y, l.b, level, q < p, place[-1], look.into))
        l.points = [(round(x, 1), round(y, 1)) for x, y in tidy(pts)]
    for kind, rects, pad, title in (("groups", groups, look.group_pad, look.group_title),
                                    ("areas", places.area, look.group_pad + look.area_pad, look.area_title)):
        for k, (c, r, w, h) in rects.items():
            c2, r2 = c + w - 1, r + h - 1
            top = look.group_title if kind == "areas" and any(
                g in titled_groups and gr[1] == r and c <= gr[0] < c + w for g, gr in groups.items()) else 0
            has = title if k in (titled_groups if kind == "groups" else titled_areas) else 6
            x0, x1 = xs[c] - pad, xs[c2] + col_w[c2] + pad
            y0, y1 = ys[r] - has - top - (above or {}).get(r, 0) * (kind == "areas"), ys[r2] + row_h[r2] + (pad if kind == "groups" else pad - 2)
            out[kind][k] = [round(v, 1) for v in (x0, y0, x1 - x0, y1 - y0)]
    out["size"] = [round(width), round(height)]
    return out


def end_point(cell, size, mid_x, mid_y, s, level, forward, line, into):
    """Where a line meets a service: at the side of the tile, over it, or under the name."""
    c, r = cell[s]
    _, tw, th, nh = size[s]
    gap, nh = (-8, 0) if into else (3, nh)
    if level:
        return mid_x[c] + (tw / 2 + gap if forward else -tw / 2 - gap), line
    return line, mid_y[r] + (th / 2 + nh + gap if forward else -th / 2 - gap)


def tidy(points):
    """Keeps only the ends and the corners."""
    out = []
    for p in points:
        if len(out) > 1 and ((abs(out[-1][0] - p[0]) < .05 and abs(out[-2][0] - p[0]) < .05)
                             or (abs(out[-1][1] - p[1]) < .05 and abs(out[-2][1] - p[1]) < .05)):
            out.pop()
        out.append(p)
    return out
