"""An optional cabin on the deck: wall framing, sheathing, a shed or gable
roof, as exact convex parts like the rest of Canopy.

Pure Python. ``build_cabin`` is called by ``model.build`` with the deck's
frame and the trunks grown by the cabin gap; it returns the parts, warnings
and the figures the loads and the report need.

The cabin frame: ``e1`` along the first beam, ``e2`` square to it (counter-
clockwise). Walls are numbered 1 to 4 counter-clockwise from the wall facing
-e2 (wall 1); wall 2 faces +e1, wall 3 faces +e2, wall 4 faces -e1.

- Walls 1 and 3 run the cabin's full width and carry the corner posts; walls
  2 and 4 fit between them.
- Gable roof: the ridge runs along e1, the eaves are over walls 1 and 3, the
  gables are walls 2 and 4. Shed roof: low eave over wall 1, high over wall 3.
- Every stud, plate and sheathing board of a side wall stops at the roof's
  underside planes, so raked tops are exact.
- A trunk inside the cabin passes through the roof: rafters stop at trimmers
  (headers) round it, roof boards stop on the next full rafters, the
  roofing stops at the boards' ends. The gap is ``cabin_gap`` all round; a
  flexible collar closes it (noted, not drawn).
"""

import math

from . import vec as V
from .convex import Plane, convex

UP = (0.0, 0.0, 1.0)
STUD = 45.0          # stud thickness along the wall
WALL = 95.0          # stud depth: the wall's thickness
PLATE = 45.0
HEADER = 145.0       # lintel depth over doors and windows
SHEATH = 22.0        # exterior boarding
RAFTER = (45.0, 145.0)
RIDGE = (45.0, 195.0)
ROOF_BOARD = (22.0, 120.0)
ROOFING = 5.0        # the roofing layer (felt or sheet), drawn as one layer
STUD_SPACING = 600.0
RAFTER_SPACING = 600.0
ROOFS = ("gable", "shed", "none")


def _slab(n, lo, hi):
    return [Plane(n, hi), Plane(V.mul(n, -1), -lo)]


def _hplane(n, d):
    ln = V.length(n)
    return Plane(V.mul(n, 1 / ln), d / ln)


def snow_mu(pitch):
    """EN 1991-1-3 Table 5.2, mu1 for a monopitch or each side of a duopitch
    roof: 0.8 up to 30 degrees, 0.8 (60 - a) / 30 to 60, then 0."""
    if pitch <= 30:
        return 0.8
    if pitch >= 60:
        return 0.0
    return 0.8 * (60 - pitch) / 30


class Slope:
    """One roof plane. The rafters' underside is z = Z0 + tan(a) (dir . x - h0);
    rafters run from dir . x = lo (the eave's plumb cut) to hi."""

    def __init__(self, name, dir_, h0, Z0, a, lo, hi, hi_boards):
        self.name, self.dir, self.h0, self.Z0, self.a = name, dir_, h0, Z0, a
        self.lo, self.hi, self.hi_b = lo, hi, hi_boards
        self.t = math.tan(a)
        c, s = math.cos(a), math.sin(a)
        self.N = V.add(V.mul(dir_, -s), V.mul(UP, c))    # out of the roof
        self.S = V.add(V.mul(dir_, c), V.mul(UP, s))     # up the slope
        self.c_under = c * Z0 - s * h0                   # N . x on the rafters' underside

    def Z(self, h):
        return self.Z0 + self.t * (h - self.h0)

    def below(self, off=0.0):
        """z <= Z(x) - off."""
        n = V.add(V.mul(self.dir, -self.t), UP)
        return _hplane(n, self.Z0 - self.t * self.h0 - off)

    def above(self, off=0.0):
        """z >= Z(x) + off."""
        n = V.add(V.mul(self.dir, self.t), V.mul(UP, -1))
        return _hplane(n, -(self.Z0 - self.t * self.h0 + off))

    def layer(self, c0, c1):
        return _slab(self.N, self.c_under + c0, self.c_under + c1)

    def plumb(self, lo, hi):
        return _slab(self.dir, lo, hi)


def _intervals_cut(lo, hi, cuts):
    """[lo, hi] minus the union of cuts, as a list of intervals."""
    out = []
    x = lo
    for a, b in sorted(cuts):
        if b <= x:
            continue
        if a > x:
            out.append((x, min(a, hi)))
        x = max(x, b)
        if x >= hi:
            break
    if x < hi:
        out.append((x, hi))
    return [(a, b) for a, b in out if b - a > 1e-6]


def _ext(planes, axis):
    q = convex(planes)
    if q is None:
        return None
    vs = [V.dot(axis, p) for p in q.verts]
    return min(vs), max(vs)


def build_cabin(spec, z_deck, centre, e1, edges, obstacles):
    """Parts, warnings and figures of the cabin.

    centre: (x, y) of the cabin's centre in plan; e1: unit vector along its
    width; edges: the deck outline [(m, d)], m . x <= d; obstacles: [(tree
    index, planes of the trunk grown by the cabin gap)]."""
    e1 = V.unit((e1[0], e1[1], 0.0))
    e2 = (-e1[1], e1[0], 0.0)
    ac, bc = V.dot(e1, (centre[0], centre[1], 0.0)), V.dot(e2, (centre[0], centre[1], 0.0))
    W, Dp = spec.cabin_width, spec.cabin_depth
    P0, P1 = ac - W / 2, ac + W / 2
    J0, J1 = bc - Dp / 2, bc + Dp / 2
    mid = (J0 + J1) / 2
    t = WALL
    z0 = z_deck
    zs = z0 + PLATE                       # sole plate top
    zt = z0 + spec.wall_height            # top of the top plate at the low eave
    parts, warnings = [], []
    a = math.radians(spec.roof_pitch)
    roof = spec.roof if spec.roof in ROOFS else "gable"
    rt = RIDGE[0]
    eave = spec.eave
    if roof == "gable":
        slopes = [Slope("front", e2, J0, zt, a, J0 - eave, mid - rt / 2, mid),
                  Slope("back", V.mul(e2, -1), -J1, zt, a, -(J1 + eave), -(mid + rt / 2), -mid)]
    elif roof == "shed":
        slopes = [Slope("shed", e2, J0, zt, a, J0 - eave, J1 + eave, J1 + eave)]
    else:
        slopes = []

    def zroof(b):
        """Lowest roof underside over the line e2 . x = b (the flat top if no roof)."""
        if not slopes:
            return zt
        return min(s.Z(V.dot(s.dir, V.mul(e2, b))) for s in slopes)

    def under(off=0.0):
        """z <= the roof's underside - off, everywhere (convex)."""
        if not slopes:
            return [Plane(UP, zt - off)]
        return [s.below(off) for s in slopes]

    def box(a0, a1, b0, b1, z_lo, z_hi, tag, extra=()):
        pl = _slab(e1, a0, a1) + _slab(e2, b0, b1) + _slab(UP, z_lo, z_hi) + list(extra)
        return convex(pl, tag)

    def add(q):
        if q is not None:
            parts.append(q)
        return q

    # ---------------------------------------------------------------- walls
    # wall k: along axis, along-range, cross-range on the other axis
    walls = [dict(k=0, ax=e1, cross=(J0, J0 + t), out=(J0 - SHEATH, J0), A=(P0, P1)),
             dict(k=1, ax=e2, cross=(P1 - t, P1), out=(P1, P1 + SHEATH), A=(J0, J1)),
             dict(k=2, ax=e1, cross=(J1 - t, J1), out=(J1, J1 + SHEATH), A=(P0, P1)),
             dict(k=3, ax=e2, cross=(P0, P0 + t), out=(P0 - SHEATH, P0), A=(J0, J1))]

    def wbox(w, a0, a1, c0, c1, z_lo, z_hi, tag, extra=()):
        if w["ax"] is e1:
            return box(a0, a1, c0, c1, z_lo, z_hi, tag, extra)
        return box(c0, c1, a0, a1, z_lo, z_hi, tag, extra)

    for w in walls:
        k = w["k"]
        if k in (0, 2):
            b0, b1 = w["cross"]
            w["top"] = min(zroof(b0), zroof(b1))
            w["flat"] = True
            w["studs"] = (P0 + t, P1 - t)
        else:
            w["top"] = None
            w["flat"] = not slopes
            if not slopes:
                w["top"] = zt
            w["studs"] = (J0 + t, J1 - t)

    def stud_top(w):
        """Planes: under this wall's top plate."""
        if w["flat"]:
            return [Plane(UP, w["top"] - PLATE)]
        return under(PLATE / math.cos(a))

    # Openings: door and windows, (a0, a1, z_lo, z_hi, kind) in wall coordinates.
    openings = {w["k"]: [] for w in walls}
    dw = spec.door_wall % 4
    for w in walls:
        s0, s1 = w["studs"]
        lo, hi = s0 + STUD, s1 - STUD                   # room for the king studs
        if w["k"] == dw:
            width, zl, zh, kind = spec.door_width, zs, zs + spec.door_height, "door"
            at = spec.door_at
        elif spec.windows:
            width, zl, zh, kind = spec.window_width, z0 + spec.sill_height, z0 + spec.sill_height + \
                spec.window_height, "window"
            at = 0.5
        else:
            continue
        if hi - lo < width:
            warnings.append(f"Cabin wall {w['k'] + 1} is too short for a {width:.0f} mm {kind}")
            continue
        c = lo + width / 2 + at * (hi - lo - width)
        openings[w["k"]].append((c - width / 2, c + width / 2, zl, zh, kind))

    ridge_top = ridge_bot = None
    if roof == "gable":
        s = slopes[0]
        ridge_top = s.Z(mid - rt / 2) + RAFTER[1] / math.cos(a)
        ridge_bot = ridge_top - RIDGE[1]

    for w in walls:
        k = w["k"]
        c0, c1 = w["cross"]
        A0, A1 = w["A"]
        s0, s1 = w["studs"]
        # sole plate
        add(wbox(w, A0 if w["flat"] and k in (0, 2) else s0, A1 if k in (0, 2) else s1, c0, c1, z0, zs,
                 ("sole", k)))
        # top plate(s)
        if k in (0, 2):
            add(wbox(w, A0, A1, c0, c1, w["top"] - PLATE, w["top"], ("topplate", k, 0)))
            # corner posts at both ends
            add(wbox(w, A0, A0 + t, c0, c1, zs, w["top"] - PLATE, ("corner", k, 0)))
            add(wbox(w, A1 - t, A1, c0, c1, zs, w["top"] - PLATE, ("corner", k, 1)))
        elif not slopes:
            add(wbox(w, s0, s1, c0, c1, zt - PLATE, zt, ("topplate", k, 0)))
        else:
            hv = PLATE / math.cos(a)
            for i, sl in enumerate(slopes):
                if roof == "gable":
                    r0, r1 = (s0, mid - rt / 2) if i == 0 else (mid + rt / 2, s1)
                else:
                    r0, r1 = s0, s1
                add(wbox(w, r0, r1, c0, c1, zs, 1e6, ("topplate", k, i), [sl.below(0.0), sl.above(-hv)]))
        # studs: regular positions, then openings
        top_pl = stud_top(w)
        ops = openings[k]
        special = []                           # (centre, width, top planes): the ridge post
        if roof == "gable" and k in (1, 3):
            special.append((mid, rt, [Plane(UP, ridge_bot)]))
        centres = []
        x = s0 + STUD / 2
        while x <= s1 - STUD / 2 + 1e-6:
            centres.append(x)
            x += STUD_SPACING
        if centres and s1 - STUD / 2 - centres[-1] > 1.0:
            centres.append(s1 - STUD / 2)
        blocked = [(o[0] - STUD, o[1] + STUD) for o in ops] + [(c - wd / 2, c + wd / 2) for c, wd, _ in special]

        def clear(cx, wd=STUD):
            return all(cx + wd / 2 <= b0 + 1e-6 or cx - wd / 2 >= b1 - 1e-6 for b0, b1 in blocked)

        for i, cx in enumerate(centres):
            if clear(cx):
                add(wbox(w, cx - STUD / 2, cx + STUD / 2, c0, c1, zs, 1e6, ("stud", k, i), top_pl))
        for j, (cx, wd, tp) in enumerate(special):
            inside = [o for o in ops if o[0] < cx + wd / 2 and o[1] > cx - wd / 2]
            zlo = zs if not inside else inside[0][3] + HEADER
            add(wbox(w, cx - wd / 2, cx + wd / 2, c0, c1, zlo, 1e6, ("ridgepost", k, j), tp))
        for oi, (o0, o1, zl, zh, kind) in enumerate(ops):
            add(wbox(w, o0 - STUD, o0, c0, c1, zs, 1e6, ("king", k, oi, 0), top_pl))
            add(wbox(w, o1, o1 + STUD, c0, c1, zs, 1e6, ("king", k, oi, 1), top_pl))
            hd = wbox(w, o0, o1, c0, c1, zh, zh + HEADER, ("lintel", k, oi))
            full = (o1 - o0) * t * HEADER
            hq = wbox(w, o0, o1, c0, c1, zh, zh + HEADER, ("lintel", k, oi), top_pl)
            if hq is None or hq.volume < full - 1.0:
                warnings.append(f"The {kind} in cabin wall {k + 1} reaches the roof line: make it lower")
                continue
            add(hd)
            if kind == "window":
                add(wbox(w, o0, o1, c0, c1, zl - PLATE, zl, ("sill", k, oi)))
            for i, cx in enumerate(centres):
                if o0 + STUD / 2 <= cx <= o1 - STUD / 2 and all(abs(cx - c) > (wd + STUD) / 2 for c, wd, _ in special):
                    q = wbox(w, cx - STUD / 2, cx + STUD / 2, c0, c1, zh + HEADER, 1e6, ("cripple", k, oi, i, 0),
                             top_pl)
                    if q is not None and q.extent(UP) > 30:
                        add(q)
                    if kind == "window" and zl - PLATE - zs > 30:
                        add(wbox(w, cx - STUD / 2, cx + STUD / 2, c0, c1, zs, zl - PLATE, ("cripple", k, oi, i, 1)))

        # sheathing: outside the frame, cut round the openings, up to the roof's underside
        o0_, o1_ = w["out"]
        if k in (0, 2):
            S0, S1 = P0 - SHEATH, P1 + SHEATH
        else:
            S0, S1 = J0, J1
        top_s = under(0.0)
        strips = []
        x = S0
        for (oa, ob, zl, zh, kind) in sorted(ops):
            strips.append((x, oa, None))
            strips.append((oa, ob, (zl, zh)))
            x = ob
        strips.append((x, S1, None))
        for i, (sa, sb, hole) in enumerate(strips):
            if sb - sa < 1.0:
                continue
            if hole is None:
                add(wbox(w, sa, sb, o0_, o1_, z0, 1e6, ("sheathing", k, i, 0), top_s))
            else:
                if hole[0] - z0 > 10:
                    add(wbox(w, sa, sb, o0_, o1_, z0, hole[0], ("sheathing", k, i, 1)))
                q = wbox(w, sa, sb, o0_, o1_, hole[1], 1e6, ("sheathing", k, i, 2), top_s)
                if q is not None and q.extent(UP) > 10:
                    add(q)

    # ---------------------------------------------------------------- roof
    roof_area = 0.0          # horizontal projection of the roofing, mm2
    stack = RAFTER[1] + ROOF_BOARD[0] + ROOFING
    ga = spec.gable_overhang
    rc = []
    x = P0 + RAFTER[0] / 2
    while x <= P1 - RAFTER[0] / 2 + 1e-6:
        rc.append(x)
        x += RAFTER_SPACING
    if rc and P1 - RAFTER[0] / 2 - rc[-1] > 1.0:
        rc.append(P1 - RAFTER[0] / 2)
    ridge_cuts = []
    for si, sl in enumerate(slopes):
        span = _slab(e1, P0 - ga, P1 + ga)
        region = sl.layer(0.0, stack) + sl.plumb(sl.lo, sl.hi_b) + span
        holes = []
        for ti, obs in obstacles:
            q = convex(region + obs)
            if q is None:
                continue
            ex1 = [V.dot(e1, p) for p in q.verts]
            exh = [V.dot(sl.dir, p) for p in q.verts]
            qb = convex(sl.layer(RAFTER[1], stack) + sl.plumb(sl.lo, sl.hi_b) + span + obs)
            exs = [V.dot(sl.S, p) for p in qb.verts] if qb is not None else [0.0, 0.0]
            holes.append(dict(tree=ti, p0=min(ex1), p1=max(ex1), h0=min(exh), h1=max(exh),
                              s0=min(exs), s1=max(exs), live=qb is not None))
            if roof == "gable":
                rq = convex(_slab(e2, mid - rt / 2, mid + rt / 2) + _slab(UP, ridge_bot, ridge_top) +
                            _slab(e1, P0, P1) + obs)
                if rq is not None:
                    ridge_cuts.append((min(V.dot(e1, p) for p in rq.verts), max(V.dot(e1, p) for p in rq.verts),
                                       ti))
        # rafters
        rafter_pl = [sl.above(0.0), sl.below(-RAFTER[1] / math.cos(a))]
        full = []
        hw = RAFTER[0]
        for i, cx in enumerate(rc):
            mine = [h for h in holes if cx + hw / 2 > h["p0"] and cx - hw / 2 < h["p1"]]
            if not mine:
                full.append(cx)
            cuts = [(h["h0"] - hw, h["h1"] + hw) for h in mine]
            for j, (h0, h1) in enumerate(_intervals_cut(sl.lo, sl.hi, cuts)):
                q = convex(_slab(e1, cx - hw / 2, cx + hw / 2) + rafter_pl + sl.plumb(h0, h1), ("rafter", si, i, j))
                if q is not None and q.extent(sl.dir) > 50:
                    add(q)
        stops = []
        for hi_, h in enumerate(holes):
            left = max((c for c in full if c + hw / 2 <= h["p0"] + 1e-6), default=None)
            right = min((c for c in full if c - hw / 2 >= h["p1"] - 1e-6), default=None)
            q0 = left + hw / 2 if left is not None else P0
            q1 = right - hw / 2 if right is not None else P1
            for side, (h0, h1) in enumerate(((h["h0"] - hw, h["h0"]), (h["h1"], h["h1"] + hw))):
                if h0 < sl.lo or h1 > sl.hi:
                    continue               # the opening reaches the eave or the ridge
                add(convex(_slab(e1, q0, q1) + rafter_pl + sl.plumb(h0, h1), ("trimmer", si, hi_, side)))
            # Side trimmers down the slope at the opening's sides, between the
            # headers, so the roof boards stop close to the gap; where a full
            # rafter already stands there, it takes their place.
            stop = []
            for side, (a0, a1, edge) in enumerate(((h["p0"] - hw, h["p0"], left), (h["p1"], h["p1"] + hw, right))):
                if edge is not None and edge + hw / 2 > a0 and edge - hw / 2 < a1 or not P0 <= a0 <= a1 <= P1:
                    stop.append(edge if edge is not None else (h["p0"] if side == 0 else h["p1"]))
                    continue
                add(convex(_slab(e1, a0, a1) + rafter_pl + sl.plumb(max(h["h0"], sl.lo), min(h["h1"], sl.hi)),
                           ("trimmer", si, hi_, 2 + side)))
                stop.append((a0 + a1) / 2)
            stops.append((h, stop[0], stop[1]))
        # roof boards: strips up the slope, cut round the holes
        bt, bwid = ROOF_BOARD
        lay = sl.layer(RAFTER[1], RAFTER[1] + bt)
        pts = []
        for h in (sl.lo, sl.hi_b):
            for c in (sl.c_under + RAFTER[1], sl.c_under + RAFTER[1] + bt):
                z = (c + math.sin(a) * h) / math.cos(a)
                pts.append(math.cos(a) * h + math.sin(a) * z)
        smin, smax = min(pts), max(pts)
        row = 0
        sx = smin
        while sx < smax - 1.0:
            s1_ = min(sx + bwid, smax)
            band = _slab(sl.S, sx, s1_)
            cuts = [(pl, pr) for h, pl, pr in stops if h["live"] and s1_ > h["s0"] and sx < h["s1"]]
            for j, (p0_, p1_) in enumerate(_intervals_cut(P0 - ga, P1 + ga, cuts)):
                q = convex(band + lay + sl.plumb(sl.lo, sl.hi_b) + _slab(e1, p0_, p1_), ("roofboard", si, row, j))
                if q is not None and q.extent(e1) > 30:
                    add(q)
            row += 1
            sx = s1_
        # roofing: the slope minus each hole's rectangle, as strips
        rl = sl.layer(RAFTER[1] + bt, stack) + sl.plumb(sl.lo, sl.hi_b)
        sh = sorted((h["s0"], h["s1"], pl, pr) for h, pl, pr in stops if h["live"])
        bands = _intervals_cut(smin - 10, smax + 10, [(s0_, s1_) for s0_, s1_, _, _ in sh])
        pieces = [(b0, b1, [(P0 - ga, P1 + ga)]) for b0, b1 in bands]
        for s0_, s1_, pl, pr in sh:
            pieces.append((s0_, s1_, _intervals_cut(P0 - ga, P1 + ga, [(pl, pr)])))
        for j, (b0, b1, spans) in enumerate(pieces):
            for m, (p0_, p1_) in enumerate(spans):
                q = convex(rl + _slab(sl.S, b0, b1) + _slab(e1, p0_, p1_), ("roofing", si, j, m))
                if q is not None:
                    add(q)
                    roof_area += q.volume / ROOFING * math.cos(a)
    if roof == "gable":
        for j, (p0_, p1_) in enumerate(_intervals_cut(P0, P1, [(c0, c1) for c0, c1, _ in ridge_cuts])):
            add(box(p0_, p1_, mid - rt / 2, mid + rt / 2, ridge_bot, ridge_top, ("ridge", j)))
        for c0, c1, ti in ridge_cuts:
            warnings.append(f"Tree {ti + 1} passes through the cabin's ridge: the ridge is cut; a shed roof "
                            "or a cabin beside the trunk is simpler")

    # ---------------------------------------------------------------- checks
    for ti, obs in obstacles:
        for q in parts:
            if q.tag[0] in ("rafter", "trimmer", "roofboard", "roofing", "ridge"):
                continue
            c = convex(q.planes + obs)
            if c is not None and c.volume > 1.0:
                warnings.append(f"Tree {ti + 1} comes within the cabin gap ({spec.cabin_gap:.0f} mm) of the "
                                "cabin's walls: move the cabin or the tree out of the wall")
                break
    foot = [V.add(V.mul(e1, x), V.mul(e2, y)) for x in (P0 - SHEATH, P1 + SHEATH) for y in (J0 - SHEATH, J1 + SHEATH)]
    if any(V.dot(m, p) > d + 1e-6 for p in foot for m, d in edges):
        warnings.append("The cabin reaches past the deck edge: make it smaller or move it")
    ztop = max((p[2] for q in parts for p in q.verts), default=zt)
    info = dict(e1=e1, e2=e2, P=(P0 - SHEATH, P1 + SHEATH), J=(J0 - SHEATH, J1 + SHEATH),
                floor_area=(W + 2 * SHEATH) * (Dp + 2 * SHEATH), roof_area=roof_area, ridge_z=ztop,
                pitch=spec.roof_pitch if slopes else 0.0, roof=roof, slopes=slopes,
                openings=openings)
    return parts, warnings, info
