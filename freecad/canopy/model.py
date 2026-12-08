"""A treehouse platform among one to four trees, as exact convex parts.

Pure Python: no FreeCAD. ``build(spec)`` gives a ``Canopy`` with parts by
kind, the load on every tree bolt, the rule checks as warnings, and a bill
of materials. Lengths in mm, the ground at z = 0, z up.

Layout (see README.md for the rules and their sources):

- Beams pass beside the trunks, on tree attachment bolts (TABs) that leave
  the trunk radially and horizontally. Each bolt carries a steel box bracket;
  the beam sits on it. One tree is static: its brackets fit the perch. The
  others float: their boxes are slotted along the beam by the travel each
  way, lined with UHMW.
- Two trees: a beam on each side of the line between them. Three or four
  trees: a beam outside each edge of the tree polygon. One tree: two beams,
  one each side, with knee braces from a lower bolt (a triangle).
- Every beam's inner face keeps the growth gap from the trunk over its whole
  height range (the trunk is a tapered, leaning 24-gon frustum), so the
  plane is set by the largest trunk section next to it.
- Joists run square to the first beam, on top of the beams, inside a rim.
  Where a trunk comes up through the deck, the joists stop at headers and
  the deck boards stop round an opening that keeps the deck gap.
- Railing: posts and balusters on the outside of the rim, a top rail; a
  ladder or stair comes up through a gap in it.
"""

import math
from dataclasses import dataclass, field

from . import hardware as H
from . import vec as V
from .convex import Plane, convex, prism_planes

NSIDES = 24
UP = (0.0, 0.0, 1.0)
KINDS = ("Trees", "Bolts", "Brackets", "Beams", "Braces", "Joists", "Deck", "Railing", "Stair")
STAIRS = ("ladder", "stair", "none")


@dataclass(frozen=True)
class Tree:
    x: float = 0.0
    y: float = 0.0
    dbh: float = 450.0          # diameter at breast height (1.3 m)
    taper: float = 10.0         # diameter lost per metre of height
    lean: float = 0.0           # degrees from vertical
    lean_az: float = 0.0        # degrees, direction of the lean in plan
    species: str = "oak"

    def centre(self, z):
        t = math.tan(math.radians(self.lean))
        a = math.radians(self.lean_az)
        return (self.x + t * math.cos(a) * z, self.y + t * math.sin(a) * z, z)

    def radius(self, z):
        return max((self.dbh - self.taper * (z - 1300.0) / 1000.0) / 2.0, 20.0)


@dataclass
class Spec:
    trees: tuple = (Tree(0, 0, 500), Tree(3600, 0, 500))
    deck_height: float = 2400.0           # top of the deck boards
    static_tree: int = 0
    bolt: str = "TAB 3x9"
    beam: str = "2 x 45x220"
    joist: str = "45x170"
    joist_spacing: float = 600.0
    overhang: float = 400.0               # deck edge past a beam's outer face
    end_margin: float = 1000.0            # two (four) trees: deck past the tree line at the ends
    corner_cut: float = 600.0             # three trees: deck corner cut this far past each tree centre
    rotation: float = 0.0                 # one tree: beam direction in plan, degrees
    gap_beam: float = 2 * H.IN            # growth gap, trunk to beams and brackets (Nelson: 2 in)
    gap_deck: float = 150.0               # deck opening round a trunk (Nelson: 6 to 9 in)
    travel: float = 50.0                  # floating brackets, each way along the beam (assumed)
    plate: float = 10.0                   # bracket plate (3/8 in A36 is 9.5 mm)
    braces: bool = False                  # knee braces from a lower bolt on the static tree
    brace_angle: float = 45.0
    brace_reach: float = 1000.0           # along the beam, bolt to the brace's top
    brace_size: float = 95.0              # square section side; width is the beam's
    deck_board: tuple = (28.0, 120.0)     # thickness, width
    deck_gap: float = 5.0
    railing: bool = True
    rail_height: float = 1100.0           # above the deck (Sweden: 1.1 m on balconies)
    baluster_gap: float = 100.0           # BFS 2024:9 where young children may be
    post_spacing: float = 1500.0
    stair: str = "ladder"
    stair_edge: int = 0
    stair_at: float = 0.5                 # along the edge, 0 to 1
    stair_width: float = 600.0
    ladder_pitch: float = 75.0            # degrees from horizontal
    stair_rise: float = 190.0             # most rise per step (IRC: 7-3/4 in = 197 mm)
    stair_going: float = 260.0            # stair only (IRC: at least 10 in = 254 mm)
    risers: bool = True                   # stair only: closed risers (BFS 2024:9, openings at most 100 mm)
    trunk_above: float = 3000.0           # trunk drawn this far above the deck

    def key(self):
        return repr(self)


@dataclass
class BoltPlace:
    id: int
    tree: int
    beam: int
    z: float
    origin: tuple
    axis: tuple            # horizontal, out of the trunk
    along: tuple           # the beam's direction
    floating: bool
    lower: bool            # a brace bolt
    s_bark: float = 0.0
    s_plane: float = 0.0
    load: float = 0.0      # vertical, newton


@dataclass
class Beam:
    id: int
    n: tuple               # outward, horizontal: away from the trunks
    u: tuple               # along the beam
    trees: list
    D: float = 0.0         # inner face: n . x = D
    u0: float = 0.0
    u1: float = 0.0
    supports: list = field(default_factory=list)   # (u, bolt id)


@dataclass
class Canopy:
    spec: Spec
    parts: dict
    bolts: list
    beams: list
    edges: list            # deck outline: [(m, d)], m . x <= d, counter-clockwise
    corners: list
    warnings: list
    trunks: list
    bom: list = field(default_factory=list)
    area: float = 0.0
    self_weight: float = 0.0
    openings: list = field(default_factory=list)
    unsupported: float = 0.0


# ---------------------------------------------------------------- helpers

def hplane(n, d):
    return Plane(V.unit(n), d / V.length(n))


def slab(n, lo, hi):
    """lo <= n . x <= hi (n unit)."""
    return [Plane(n, hi), Plane(V.mul(n, -1), -lo)]


def zslab(lo, hi):
    return slab(UP, lo, hi)


def perp(u):
    return (-u[1], u[0], 0.0)


def unit2(a):
    return V.unit((a[0], a[1], 0.0))


def trunk_planes(tree, z0, z1, grow=0.0):
    """The trunk from z0 to z1 as a tapered, leaning 24-gon frustum; grown
    outward by ``grow`` on every face (contains every point within grow)."""
    cb, ct = tree.centre(z0), tree.centre(z1)
    rb = tree.radius(z0) / math.cos(math.pi / NSIDES)    # circumscribe: the faces touch the circle
    rt = tree.radius(z1) / math.cos(math.pi / NSIDES)
    pl = []
    for k in range(NSIDES):
        a0, a1 = 2 * math.pi * k / NSIDES, 2 * math.pi * (k + 1) / NSIDES
        p0 = (cb[0] + rb * math.cos(a0), cb[1] + rb * math.sin(a0), z0)
        p1 = (cb[0] + rb * math.cos(a1), cb[1] + rb * math.sin(a1), z0)
        p2 = (ct[0] + rt * math.cos(a0), ct[1] + rt * math.sin(a0), z1)
        n = V.unit(V.cross(V.sub(p1, p0), V.sub(p2, p0)))
        mid = V.centroid([cb, ct])
        if V.dot(n, V.sub(p0, mid)) < 0:
            n = V.mul(n, -1)
        pl.append(Plane(n, V.dot(n, p0) + grow))
    return pl + zslab(z0 - grow, z1 + grow)


def support(planes, n, extra):
    """Largest n . x over the convex region (planes + extra)."""
    c = convex(list(planes) + list(extra))
    if c is None:
        return None
    return max(V.dot(n, p) for p in c.verts)


def ray_exit(planes, o, a):
    """Distance along a from o (inside) to the region's boundary."""
    best = math.inf
    for pl in planes:
        den = V.dot(pl.n, a)
        if den > 1e-12:
            best = min(best, (pl.d - V.dot(pl.n, o)) / den)
    return best


def local_box(o, a, u, w, a0, a1, u0, u1, w0, w1, tag):
    """Box in the frame (a, u, w) at origin o."""
    pl = []
    for n, lo, hi in ((a, a0, a1), (u, u0, u1), (w, w0, w1)):
        b = V.dot(n, o)
        pl += slab(n, b + lo, b + hi)
    return convex(pl, tag)


def rod(o, axis, r, s0, s1, tag, n=16):
    """Round rod (n-gon, circumradius r) along axis from o, s0 to s1."""
    pl = prism_planes(o, axis, r, n)
    b = V.dot(axis, o)
    pl += slab(axis, b + s0, b + s1)
    return convex(pl, tag)


def hex_nut(o, axis, flats, s0, s1, tag):
    pl = prism_planes(o, axis, flats / 2 / math.cos(math.pi / 6), 6)
    b = V.dot(axis, o)
    pl += slab(axis, b + s0, b + s1)
    return convex(pl, tag)


def tag_kind(tag):
    t = tag[0]
    return {"trunk": "Trees", "thread": "Bolts", "collar": "Bolts", "perch": "Bolts", "washer": "Bolts",
            "nut": "Bolts", "plate": "Brackets", "uhmw": "Brackets", "beam": "Beams", "brace": "Braces",
            "joist": "Joists", "header": "Joists", "rim": "Joists", "deck": "Deck", "post": "Railing",
            "baluster": "Railing", "toprail": "Railing", "stringer": "Stair", "tread": "Stair",
            "riser": "Stair"}[t]


def allowed(ta, tb, bolt_tree):
    """Pairs that overlap on purpose: a bolt in its own trunk (FreeCAD drills
    the trunk), a nut or washer on its own perch (drilled too)."""
    for a, b in ((ta, tb), (tb, ta)):
        if a[0] == "trunk" and b[0] in ("thread", "collar", "perch") and bolt_tree[b[1]] == a[1]:
            return True
        if a[0] == "perch" and b[0] in ("nut", "washer") and a[1] == b[1]:
            return True
    return False


# ---------------------------------------------------------------- build

def _layout(spec, zref):
    trees = spec.trees
    P = [trees[i].centre(zref) for i in range(len(trees))]
    beams = []
    warnings = []
    if len(trees) == 1:
        r = math.radians(spec.rotation)
        u = (math.cos(r), math.sin(r), 0.0)
        for s in (1, -1):
            beams.append(Beam(len(beams), V.mul(perp(u), s), u, [0]))
    elif len(trees) == 2:
        u = unit2(V.sub(P[1], P[0]))
        for s in (-1, 1):
            beams.append(Beam(len(beams), V.mul(perp(u), s), u, [0, 1]))
    else:
        n = len(trees)
        area2 = sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n))
        if area2 < 0:
            warnings.append("Trees are listed clockwise: list them counter-clockwise round the deck")
        for i in range(n):
            if n == 4 and i % 2:
                continue        # four trees: beams on two opposite edges, joists between
            j = (i + 1) % n
            u = unit2(V.sub(P[j], P[i]))
            out = (u[1], -u[0], 0.0)
            beams.append(Beam(len(beams), out, u, [i, j]))
        for i in range(n):
            a, b, c = P[i - 1], P[i], P[(i + 1) % n]
            if (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]) <= 0:
                warnings.append(f"Tree {i + 1} makes the tree polygon concave: the beams outside its "
                                "edges would cross")
    return P, beams, warnings


def build(spec):
    trees = list(spec.trees)
    if not 1 <= len(trees) <= 4:
        raise ValueError("Canopy takes one to four trees")
    bolt = H.BOLTS[spec.bolt]
    bw, bd = H.BEAMS[spec.beam]
    jt, jd = H.JOISTS[spec.joist]
    dt, dw = spec.deck_board
    tp = spec.plate
    z_deck = spec.deck_height
    z_jt = z_deck - dt                 # joist top
    z_jb = z_jt - jd                   # joist bottom = beam top
    z_bb = z_jb - bd                   # beam bottom
    static = min(max(spec.static_tree, 0), len(trees) - 1)
    rp = bolt.perch_d / 2
    clr = 1.0
    uh_t = 0.5 * H.IN                  # UHMW slide plate, 1/2 in

    def box_dims(floating, lower=False):
        hz = rp + clr
        hu = rp + clr + (spec.travel if floating else 0.0)
        uh = uh_t if floating else 0.0
        top = hz + uh + tp
        side = top
        if lower:
            ca = math.cos(math.radians(spec.brace_angle))
            side = max(top, spec.brace_size / 2 / ca + 5.0)
        return hz, hu, uh, top, side

    P, beams, warnings = _layout(spec, z_deck)
    parts = []

    # Bolt places: one per beam per tree; a brace bolt below on the static tree.
    bolts = []
    for bm in beams:
        for t in bm.trees:
            fl = t != static
            hz, hu, uh, top, side = box_dims(fl)
            z = z_bb - top
            bolts.append(BoltPlace(len(bolts), t, bm.id, z, trees[t].centre(z), bm.n, bm.u, fl, False))
    brace_jobs = []
    if spec.braces:
        alpha = math.radians(spec.brace_angle)
        hz, hu, uh, top, side = box_dims(False, True)
        u0 = hu + tp
        drop = (spec.brace_reach - u0) * math.tan(alpha)
        for bm in beams:
            if static not in bm.trees:
                continue
            z = z_bb - drop
            bp = BoltPlace(len(bolts), static, bm.id, z, trees[static].centre(z), bm.n, bm.u, False, True)
            bolts.append(bp)
            brace_jobs.append((bm, bp))

    # Beam planes: the inner face keeps the growth gap from every trunk section
    # beside it, over the height of everything in that plane.
    for bm in beams:
        mine = [b for b in bolts if b.beam == bm.id]
        zlo = min(b.z - box_dims(b.floating, b.lower)[4] for b in mine) - spec.brace_size
        need = -math.inf
        for t in bm.trees:
            s = support(trunk_planes(trees[t], 0.0, z_deck + spec.trunk_above), bm.n, zslab(zlo, z_jb))
            need = max(need, s + spec.gap_beam)
        bm.D = need

    # Deck outline: edges (m, d), m . x <= d.
    edges = []
    for bm in beams:
        edges.append((bm.n, bm.D + bw + spec.overhang))
    if len(trees) == 1:
        u = beams[0].u
        half = beams[0].D - V.dot(beams[0].n, P[0]) + bw + spec.overhang
        c = V.dot(u, P[0])
        edges += [(u, c + half), (V.mul(u, -1), -(c - half))]
    elif len(trees) == 2:
        u = beams[0].u
        edges += [(u, V.dot(u, P[1]) + spec.end_margin), (V.mul(u, -1), -(V.dot(u, P[0]) - spec.end_margin))]
    elif len(trees) == 3 and spec.corner_cut > 0:
        cx = sum(q[0] for q in P) / 3
        cy = sum(q[1] for q in P) / 3
        for q in P:
            out = unit2((q[0] - cx, q[1] - cy, 0.0))
            edges.append((out, V.dot(out, q) + spec.corner_cut))
    elif len(trees) == 4:
        for i in (1, 3):            # the edges without beams: the end margin past the tree line
            a, b = P[i], P[(i + 1) % 4]
            u = unit2(V.sub(b, a))
            out = (u[1], -u[0], 0.0)
            edges.append((out, V.dot(out, a) + spec.end_margin))
    edges.sort(key=lambda e: math.atan2(e[0][1], e[0][0]))
    corners = []
    for k in range(len(edges)):
        (m1, d1), (m2, d2) = edges[k - 1], edges[k]
        det = m1[0] * m2[1] - m1[1] * m2[0]
        x = (d1 * m2[1] - d2 * m1[1]) / det
        y = (m1[0] * d2 - m2[0] * d1) / det
        corners.append((x, y, 0.0))         # corner between edge k-1 and edge k

    # Beams reach the deck outline, and stop clear of every other beam's
    # inner face (three trees: short of the next beam, so each still slides).
    outer = [Plane(m, d) for m, d in edges]
    beam_cut = {}
    for bm in beams:
        pl = list(outer)
        for o in beams:
            if o is not bm and abs(V.dot(o.n, bm.n)) < 0.999:
                pl.append(Plane(o.n, o.D - spec.travel - 10.0))
        beam_cut[bm.id] = pl
        q = convex(slab(bm.n, bm.D, bm.D + bw) + zslab(z_bb, z_jb) + pl)
        us = [V.dot(bm.u, x) for x in q.verts]
        bm.u0, bm.u1 = min(us), max(us)

    # Bolts, brackets.
    nut_t = bolt.perch_d * 0.9
    washer_t = 6.0
    for b in bolts:
        tree = trees[b.tree]
        tpl = trunk_planes(tree, 0.0, z_deck + spec.trunk_above)
        o, a, u = b.origin, b.axis, b.along
        b.s_bark = ray_exit(tpl, o, a)
        b.s_plane = beams[b.beam].D - V.dot(a, o)
        hz, hu, uh, top, side = box_dims(b.floating, b.lower)
        s0, s1 = b.s_plane, b.s_plane + bw
        sb = b.s_bark
        parts.append(rod(o, a, bolt.thread_d / 2, sb - bolt.collar_len - bolt.thread_len, sb - bolt.collar_len,
                         ("thread", b.id)))
        parts.append(rod(o, a, bolt.collar_d / 2, sb - bolt.collar_len, sb, ("collar", b.id), 24))
        parts.append(rod(o, a, rp, sb, sb + bolt.usable, ("perch", b.id), 24))
        parts.append(rod(o, a, bolt.perch_d * 1.1, s1, s1 + washer_t, ("washer", b.id), 24))
        parts.append(hex_nut(o, a, bolt.perch_d * 1.5, s1 + washer_t, s1 + washer_t + nut_t, ("nut", b.id)))
        if s1 + washer_t + nut_t > sb + bolt.usable + 1e-6:
            warnings.append(f"Bolt {b.id + 1} (tree {b.tree + 1}): the {bolt.name} perch is too short: the "
                            f"growth gap, a {bw:.0f} mm bracket and the nut need "
                            f"{s1 + washer_t + nut_t - sb:.0f} mm past the bark, it has {bolt.usable:.0f}")
        bx = lambda u0_, u1_, w0, w1, tag: local_box(o, a, u, UP, s0, s1, u0_, u1_, w0, w1, tag)  # noqa
        parts.append(bx(-hu, hu, hz + uh, top, ("plate", b.id, "top")))
        parts.append(bx(-hu, hu, -hz - tp, -hz, ("plate", b.id, "bottom")))
        lo = -hz - tp if not b.lower else -side
        hi = top if not b.lower else side
        parts.append(bx(hu, hu + tp, lo, hi, ("plate", b.id, "side+")))
        parts.append(bx(-hu - tp, -hu, lo, hi, ("plate", b.id, "side-")))
        if uh:
            parts.append(bx(-hu, hu, hz, hz + uh, ("uhmw", b.id)))
        if not b.lower:
            beams[b.beam].supports.append((V.dot(u, o), b.id))

    # Beams.
    plies = 2 if spec.beam.startswith("2 x") else 1
    for bm in beams:
        for k in range(plies):
            w0 = bm.D + k * bw / plies
            pl = slab(bm.n, w0, w0 + bw / plies) + zslab(z_bb, z_jb) + beam_cut[bm.id]
            parts.append(convex(pl, ("beam", bm.id, k)))

    # Knee braces: from the lower bracket's side plate up to the beam's
    # underside, each way the beam reaches.
    for bm, bp in brace_jobs:
        hz, hu, uh, top, side = box_dims(False, True)
        u0 = hu + tp
        up = next(b for b in bolts if b.beam == bm.id and b.tree == bp.tree and not b.lower)
        for sgn in (1, -1):
            ub = V.dot(bm.u, up.origin) + sgn * spec.brace_reach
            if not bm.u0 + spec.brace_size <= ub <= bm.u1 - spec.brace_size:
                continue
            pl_ = V.add(bp.origin, V.mul(bm.u, sgn * u0))
            pu = V.add(up.origin, V.mul(bm.u, sgn * spec.brace_reach))
            pu = (pu[0], pu[1], z_bb)
            ax = V.sub(pu, pl_)
            ax = V.unit(V.sub(ax, V.mul(bm.n, V.dot(ax, bm.n))))
            mb = V.unit(V.cross(ax, bm.n))
            mid = V.mul(V.add(pl_, pu), 0.5)
            us = V.mul(bm.u, sgn)
            pl = slab(bm.n, bm.D, bm.D + bw)
            pl += slab(mb, V.dot(mb, mid) - spec.brace_size / 2, V.dot(mb, mid) + spec.brace_size / 2)
            pl += [Plane(V.mul(us, -1), -V.dot(us, pl_)), Plane(UP, z_bb)]
            parts.append(convex(pl, ("brace", bp.id, sgn)))
            bm.supports.append((V.dot(bm.u, pu), bp.id))
            ang = math.degrees(math.atan2(pu[2] - pl_[2], abs(V.dot(us, V.sub(pu, pl_)))))
            if not 30 - 1e-6 <= ang <= 60 + 1e-6:
                warnings.append(f"Knee brace at {ang:.0f} degrees: keep it between 30 and 60 (45 best)")
    if spec.braces and not brace_jobs:
        warnings.append("Knee braces asked for, but no beam rests on the static tree")

    # Joists, headers, rim.
    j = beams[0].n
    p = beams[0].u
    inset = [Plane(m, d - jt) for m, d in edges]
    zj = zslab(z_jb, z_jt)
    openings = []
    for i, t in enumerate(trees):
        tpl = trunk_planes(t, 0.0, z_deck + spec.trunk_above)
        ex = zslab(z_jb, z_deck)
        if convex(tpl + ex + outer) is None:
            continue
        g = spec.gap_deck
        openings.append(dict(tree=i, j0=-support(tpl, V.mul(j, -1), ex) - g, j1=support(tpl, j, ex) + g,
                             p0=-support(tpl, V.mul(p, -1), ex) - g, p1=support(tpl, p, ex) + g))
    pmin = min(V.dot(p, c) for c in corners)
    pmax = max(V.dot(p, c) for c in corners)
    centres = []
    x = pmin + jt / 2
    while x <= pmax - jt / 2 + 1e-6:
        centres.append(x)
        x += spec.joist_spacing
    if centres and pmax - jt / 2 - centres[-1] > 1.0:
        centres.append(pmax - jt / 2)
    full = []
    for k, c in enumerate(centres):
        band = slab(p, c - jt / 2, c + jt / 2)
        if convex(band + zj + inset) is None:
            continue
        cuts = [o for o in openings if c + jt / 2 > o["p0"] and c - jt / 2 < o["p1"]]
        if not cuts:
            full.append(c)
            parts.append(convex(band + zj + inset, ("joist", k, 0)))
            continue
        # pieces between the openings' header lines
        stops = sorted((o["j0"] - jt, o["j1"] + jt) for o in cuts)
        lo = -math.inf
        for piece, (a0, a1) in enumerate(stops + [(math.inf, math.inf)]):
            pl = band + zj + inset
            if lo > -math.inf:
                pl.append(Plane(V.mul(j, -1), -lo))
            if a0 < math.inf:
                pl.append(Plane(j, a0))
            q = convex(pl, ("joist", k, piece))
            if q is not None and q.extent(j) > 50:
                parts.append(q)
            lo = a1
    for o in openings:
        left = max((c for c in full if c + jt / 2 <= o["p0"] + 1e-6), default=None)
        right = min((c for c in full if c - jt / 2 >= o["p1"] - 1e-6), default=None)
        q0 = left + jt / 2 if left is not None else -math.inf
        q1 = right - jt / 2 if right is not None else math.inf
        o["deck_p0"] = left if left is not None else -math.inf
        o["deck_p1"] = right if right is not None else math.inf
        for side, (a0, a1) in enumerate(((o["j0"] - jt, o["j0"]), (o["j1"], o["j1"] + jt))):
            pl = slab(j, a0, a1) + zj + inset
            if q0 > -math.inf:
                pl.append(Plane(V.mul(p, -1), -q0))
            if q1 < math.inf:
                pl.append(Plane(p, q1))
            q = convex(pl, ("header", o["tree"], side))
            if q is not None:          # None: the opening reaches the rim, which closes it
                parts.append(q)
    ne = len(edges)

    def mitres(k):
        (mk, dk) = edges[k]
        (mp, dp), (mn, dn) = edges[k - 1], edges[(k + 1) % ne]
        return [hplane(V.sub(mp, mk), dp - dk), hplane(V.sub(mn, mk), dn - dk)]

    for k, (m, d) in enumerate(edges):
        parts.append(convex(slab(m, d - jt, d) + zj + mitres(k), ("rim", k)))

    # Deck boards, square to the joists, round the openings.
    jmin = min(V.dot(j, c) for c in corners)
    jmax = max(V.dot(j, c) for c in corners)
    zd = zslab(z_jt, z_deck)
    row = 0
    x = jmin
    while x < jmax - 1.0:
        x1 = min(x + dw, jmax)
        band = slab(j, x, x1)
        cuts = [o for o in openings if x1 > o["j0"] and x < o["j1"]]
        stops = sorted((o["deck_p0"], o["deck_p1"]) for o in cuts)
        lo = -math.inf
        for piece, (a0, a1) in enumerate(stops + [(math.inf, math.inf)]):
            pl = band + zd + outer
            if lo > -math.inf:
                pl.append(Plane(V.mul(p, -1), -lo))
            if a0 < math.inf:
                pl.append(Plane(p, a0))
            q = convex(pl, ("deck", row, piece))
            if q is not None and q.extent(p) > 30:
                parts.append(q)
            lo = a1
        row += 1
        x = x1 + spec.deck_gap

    # Railing and the stair opening.
    rail_t = 45.0
    post = 90.0
    bal = 45.0
    z_rail = z_deck + spec.rail_height
    stair_open = None
    if spec.stair != "none":
        k = spec.stair_edge % ne
        m, d = edges[k]
        t = perp(m)
        sa, sb = sorted((V.dot(t, corners[k]), V.dot(t, corners[(k + 1) % ne])))
        sc = sa + spec.stair_at * (sb - sa)
        lo_s = max(sc - spec.stair_width / 2, sa + 2 * post + 300)
        hi_s = min(lo_s + spec.stair_width, sb - 2 * post - 300)
        lo_s = hi_s - spec.stair_width
        if lo_s < sa + 2 * post + 300 - 1e-6:
            warnings.append(f"Deck edge {k + 1} is too short for a {spec.stair_width:.0f} mm {spec.stair}: "
                            "choose another StairEdge")
        else:
            stair_open = (k, lo_s, hi_s)
    if spec.railing:
        for k, (m, d) in enumerate(edges):
            t = perp(m)
            sa, sb = sorted((V.dot(t, corners[k]), V.dot(t, corners[(k + 1) % ne])))
            mit = mitres(k)
            # which mitre lies at the low-s end
            mlow = [pl for pl in mit if V.dot(pl.n, t) < 0]
            mhigh = [pl for pl in mit if V.dot(pl.n, t) > 0]
            runs = [(sa, sb, True, True)]
            if stair_open and stair_open[0] == k:
                runs = [(sa, stair_open[1], True, False), (stair_open[2], sb, False, True)]
            band = slab(m, d, d + post)
            bband = slab(m, d, d + bal)
            for r, (r0, r1, c0, c1) in enumerate(runs):
                zp = zslab(z_jb, z_rail - rail_t)
                pl0 = band + zp + [Plane(t, r0 + post)] + (mlow if c0 else [Plane(V.mul(t, -1), -r0)])
                pl1 = band + zp + [Plane(V.mul(t, -1), -(r1 - post))] + (mhigh if c1 else [Plane(t, r1)])
                posts = [(r0, r0 + post, pl0), (r1 - post, r1, pl1)]
                free = (r1 - post) - (r0 + post)
                n_in = max(0, math.ceil((free - spec.post_spacing) / (spec.post_spacing + post)))
                seg = (free - n_in * post) / (n_in + 1)
                for i in range(n_in):
                    s0 = r0 + post + (i + 1) * seg + i * post
                    posts.append((s0, s0 + post, band + zp + slab(t, s0, s0 + post)))
                posts.sort(key=lambda q: q[0])
                for i, (_, _, pl) in enumerate(posts):
                    parts.append(convex(pl, ("post", k, r, i)))
                for i in range(len(posts) - 1):
                    g0, g1 = posts[i][1], posts[i + 1][0]
                    nb = max(0, math.ceil((g1 - g0 - spec.baluster_gap) / (bal + spec.baluster_gap) - 1e-9))
                    gap = (g1 - g0 - nb * bal) / (nb + 1)
                    for q in range(nb):
                        s0 = g0 + gap + q * (bal + gap)
                        parts.append(convex(bband + zslab(z_jb + 20, z_rail - rail_t) + slab(t, s0, s0 + bal),
                                            ("baluster", k, r, i, q)))
                tr = band + zslab(z_rail - rail_t, z_rail)
                tr += mlow if c0 else [Plane(V.mul(t, -1), -r0)]
                tr += mhigh if c1 else [Plane(t, r1)]
                parts.append(convex(tr, ("toprail", k, r)))
    elif z_deck > 30 * H.IN:
        warnings.append(f"No railing on a deck {z_deck:.0f} mm up: a guard is needed (BFS 2024:9 asks for "
                        "fall protection; the IRC from 30 in, 762 mm)")
    if spec.railing and spec.rail_height < 900:
        warnings.append(f"Railing {spec.rail_height:.0f} mm high: the older Swedish BBR gave 0.9 m, and "
                        "1.1 m on balconies")
    if spec.railing and spec.baluster_gap > 100:
        warnings.append(f"Baluster gap {spec.baluster_gap:.0f} mm: BFS 2024:9 allows at most 100 mm where "
                        "young children may be")

    # Ladder or stair, outward from the edge through the opening.
    if stair_open:
        k, s_lo, s_hi = stair_open
        m, d = edges[k]
        t = perp(m)
        if spec.stair == "ladder":
            beta = math.radians(spec.ladder_pitch)
            dd, tread_t, tread_d, rmax = 120.0, 45.0, 95.0, 300.0
        else:
            beta = math.atan2(spec.stair_rise, spec.stair_going)
            dd, tread_t, tread_d, rmax = 235.0, 45.0, spec.stair_going + 30.0, spec.stair_rise
        nr = max(1, math.ceil(z_deck / rmax))
        rise = z_deck / nr
        a2 = (math.cos(beta), -math.sin(beta))       # (out, z), going down
        N2 = (math.sin(beta), math.cos(beta))        # up and out: the rail's depth

        def oz_plane(co, cz, cs, rhs):
            # co * out + cz * z + cs * s <= rhs, out = m . x - d, s = t . x
            n = V.add(V.add(V.mul(m, co), V.mul(UP, cz)), V.mul(t, cs))
            return hplane(n, rhs + co * d)

        def rail(s0, s1, tag):
            # lower-inner face through (0, deck top); depth dd up and out
            c0 = N2[0] * 0 + N2[1] * z_deck
            pl = [oz_plane(-N2[0], -N2[1], 0, -c0), oz_plane(N2[0], N2[1], 0, c0 + dd),
                  oz_plane(-1, 0, 0, 0), oz_plane(0, 1, 0, z_deck), oz_plane(0, -1, 0, 0)]
            pl += slab(t, s0, s1)
            return convex(pl, tag)

        st = 45.0
        parts.append(rail(s_lo, s_lo + st, ("stringer", 0)))
        parts.append(rail(s_hi - st, s_hi, ("stringer", 1)))
        for i in range(1, nr):
            zt = i * rise
            zc = zt - tread_t / 2
            oc = (z_deck - zc) / math.tan(beta) + (dd / 2) / math.sin(beta)
            pl = [oz_plane(1, 0, 0, oc + tread_d / 2), oz_plane(-1, 0, 0, -(oc - tread_d / 2))]
            pl += zslab(zt - tread_t, zt) + slab(t, s_lo + st, s_hi - st)
            parts.append(convex(pl, ("tread", i)))
            if spec.stair == "stair" and spec.risers:
                # closed riser at the back of the tread, up to the next tread's underside
                ob = oc - tread_d / 2
                ztop = (i + 1) * rise - tread_t if i + 1 < nr else z_deck - dt
                pl = [oz_plane(1, 0, 0, ob + 22.0), oz_plane(-1, 0, 0, -ob)]
                pl += zslab(zt, ztop) + slab(t, s_lo + st, s_hi - st)
                parts.append(convex(pl, ("riser", i)))
        if spec.stair == "stair" and not spec.risers and rise - tread_t > 100:
            warnings.append(f"Open {spec.stair}: {rise - tread_t:.0f} mm between treads; BFS 2024:9 allows at "
                            "most 100 mm where young children may be")
        if spec.stair == "stair" and (rise > 197 + 1e-6 or spec.stair_going < 254):
            warnings.append("Stair outside the IRC limits (rise at most 197 mm, going at least 254 mm)")

    # Trunks.
    trunks = []
    for i, t in enumerate(trees):
        q = convex(trunk_planes(t, 0.0, z_deck + spec.trunk_above), ("trunk", i))
        parts.append(q)
        trunks.append(q)

    if any(q is None for q in parts):
        warnings.append(f"{sum(q is None for q in parts)} parts came out empty")
        parts = [q for q in parts if q is not None]

    byk = {k: [] for k in KINDS}
    for q in parts:
        byk[tag_kind(q.tag)].append(q)
    cp = Canopy(spec, byk, bolts, beams, edges, corners, warnings, trunks, openings=openings)
    _check_trees(cp)
    _loads(cp)
    _clashes(cp)
    cp.bom = bill(cp)
    return cp


# ---------------------------------------------------------------- checks

def _check_trees(cp):
    spec, w = cp.spec, cp.warnings
    trees = spec.trees
    single = len(trees) == 1
    for i, t in enumerate(trees):
        if t.species in H.WEAK_SPECIES:
            w.append(f"Tree {i + 1}: {H.WEAK_SPECIES[t.species]}")
        mine = [b for b in cp.bolts if b.tree == i]
        for b in mine:
            dia = 2 * t.radius(b.z)
            least = 300.0 if single else 10 * H.IN
            if dia < least - 1e-6:
                w.append(f"Tree {i + 1}: {dia:.0f} mm across at a bolt, under {least:.0f} mm "
                         f"({'30 cm for a one-tree house' if single else 'the smallest tree seen used, 10 in'})")
        for x in range(len(mine)):
            for y in range(x + 1, len(mine)):
                a, b = mine[x], mine[y]
                pa = V.add(a.origin, V.mul(a.axis, a.s_bark))
                pb = V.add(b.origin, V.mul(b.axis, b.s_bark))
                dist = V.dist(pa, pb)
                if dist < 12 * H.IN - 1e-6:
                    w.append(f"Tree {i + 1}: bolts {a.id + 1} and {b.id + 1} enter {dist:.0f} mm apart, under "
                             "12 in (305 mm)")
                if abs(a.z - b.z) < 1.0 and 2 * t.radius(a.z) < 16 * H.IN:
                    w.append(f"Tree {i + 1}: two bolts at one level in a trunk {2 * t.radius(a.z):.0f} mm across, "
                             "under 16 in (406 mm)")
        for b in mine:
            reach = b.s_bark - (H.BOLTS[spec.bolt].collar_len + H.BOLTS[spec.bolt].thread_len)
            if reach < 0:
                w.append(f"Tree {i + 1}: bolt {b.id + 1} reaches {-reach:.0f} mm past the trunk's centre line")


def _loads(cp):
    """Vertical load on every bolt: live load 3.1 kPa (65 psf) plus the
    weight of the timber and steel, spread over the deck; each 100 mm cell
    goes along its joist line to the beams under it by the lever rule, then
    along each beam to its supports (bolts and brace tops) by the lever rule.
    A simple estimate for checking hardware, not an engineering design."""
    spec = cp.spec
    timber = sum(q.volume for k in ("Beams", "Braces", "Joists", "Deck", "Railing", "Stair")
                 for q in cp.parts[k]) * 1e-9 * H.TIMBER_DENSITY
    steel = sum(q.volume for k in ("Bolts", "Brackets") for q in cp.parts[k]
                if q.tag[0] != "uhmw") * 1e-9 * H.STEEL_DENSITY
    cp.self_weight = (timber + steel) * 9.81
    xs = [c[0] for c in cp.corners]
    ys = [c[1] for c in cp.corners]
    cell = 100.0
    cells = []
    y = min(ys) + cell / 2
    while y < max(ys):
        x = min(xs) + cell / 2
        while x < max(xs):
            if all(m[0] * x + m[1] * y <= d for m, d in cp.edges):
                cells.append((x, y, 0.0))
            x += cell
        y += cell
    cp.area = len(cells) * cell * cell
    if not cells:
        return
    q = H.LIVE_LOAD * cell * cell + cp.self_weight / len(cells)
    j = cp.beams[0].n
    beam_load = {bm.id: [] for bm in cp.beams}
    lost = 0
    for c in cells:
        hits = []
        for bm in cp.beams:
            den = V.dot(bm.n, j)
            if abs(den) < 0.2:
                continue
            tt = (bm.D + 0.5 * H.BEAMS[spec.beam][0] - V.dot(bm.n, c)) / den
            uh = V.dot(bm.u, V.add(c, V.mul(j, tt)))
            if bm.u0 <= uh <= bm.u1:
                hits.append((tt, bm.id, uh))
        neg = [h for h in hits if h[0] <= 0]
        pos = [h for h in hits if h[0] > 0]
        if neg and pos:
            a, b = max(neg), min(pos)
            fa = b[0] / (b[0] - a[0])
            beam_load[a[1]].append((a[2], q * fa))
            beam_load[b[1]].append((b[2], q * (1 - fa)))
        elif hits:
            h = min(hits, key=lambda h: abs(h[0]))
            beam_load[h[1]].append((h[2], q))
        else:
            # past the beam ends: the rim carries it to the nearest beam end
            lost += 1
            best = None
            for bm in cp.beams:
                for ue in (bm.u0, bm.u1):
                    pe = V.add(V.mul(bm.u, ue), V.mul(bm.n, bm.D))
                    dist = math.hypot(c[0] - pe[0], c[1] - pe[1])
                    if best is None or dist < best[0]:
                        best = (dist, bm.id, ue)
            beam_load[best[1]].append((best[2], q))
    cp.unsupported = lost * cell * cell
    if cp.unsupported > 0.25e6:
        cp.warnings.append(f"{cp.unsupported / 1e6:.2f} m2 of deck lies past the beam ends (joists on the "
                           "rim only): add a beam or shrink the deck")
    for bm in cp.beams:
        sup = sorted(bm.supports)
        if not sup:
            continue
        for uh, f in beam_load[bm.id]:
            if uh <= sup[0][0]:
                cp.bolts[sup[0][1]].load += f
            elif uh >= sup[-1][0]:
                cp.bolts[sup[-1][1]].load += f
            else:
                for (u0, b0), (u1, b1) in zip(sup, sup[1:]):
                    if u0 <= uh <= u1:
                        fa = (u1 - uh) / (u1 - u0) if u1 > u0 else 0.5
                        cp.bolts[b0].load += f * fa
                        cp.bolts[b1].load += f * (1 - fa)
                        break
    bolt = H.BOLTS[spec.bolt]
    for b in cp.bolts:
        if bolt.fail_n:
            sf = bolt.fail_n / b.load if b.load > 0 else math.inf
            if sf < 2:
                cp.warnings.append(f"Bolt {b.id + 1} (tree {b.tree + 1}) carries {b.load / 1000:.1f} kN: "
                                   f"{sf:.1f} times its tested failure load in oak, under 2")
        elif bolt.rated_n:
            if b.load > bolt.rated_n:
                cp.warnings.append(f"Bolt {b.id + 1} carries {b.load / 1000:.1f} kN, over the maker's "
                                   f"{bolt.rated_n / 1000:.1f} kN")
    if not bolt.fail_n and not bolt.rated_n:
        cp.warnings.append(f"{bolt.name}: no published test load, so the bolts' safety factor is not checked")


def _clashes(cp):
    """A stair or brace that runs into a trunk."""
    for kind in ("Stair", "Braces"):
        for q in cp.parts[kind]:
            for t in cp.trunks:
                c = convex(q.planes + t.planes)
                if c is not None and c.volume > 1.0:
                    cp.warnings.append(f"The {kind.lower()} runs into tree {t.tag[1] + 1}: move it")
                    break


# ---------------------------------------------------------------- bill of materials

def bill(cp):
    """Rows: (group, item, count, each). Timber by section and length
    (rounded up to 10 mm), bolts by type, brackets by kind."""
    spec = cp.spec
    bw, bd = H.BEAMS[spec.beam]
    jt, jd = H.JOISTS[spec.joist]
    rows = {}

    def add(group, item, n=1):
        rows[(group, item)] = rows.get((group, item), 0) + n

    j = cp.beams[0].n
    p = cp.beams[0].u
    plies = 2 if spec.beam.startswith("2 x") else 1
    for q in cp.parts["Beams"]:
        bm = cp.beams[q.tag[1]]
        add("timber", f"beam {bw / plies:.0f} x {bd:.0f}, {math.ceil(q.extent(bm.u) / 10) * 10:.0f} mm")
    for q in cp.parts["Braces"]:
        add("timber", f"knee brace {bw:.0f} x {spec.brace_size:.0f}, {math.ceil(_length_diag(q) / 10) * 10:.0f} mm")
    for q in cp.parts["Joists"]:
        ax = j if q.tag[0] == "joist" else p
        if q.tag[0] == "rim":
            m = cp.edges[q.tag[1]][0]
            ax = perp(m)
        add("timber", f"{q.tag[0]} {jt:.0f} x {jd:.0f}, {math.ceil(q.extent(ax) / 10) * 10:.0f} mm")
    dt, dw = spec.deck_board
    for q in cp.parts["Deck"]:
        add("timber", f"deck board {dt:.0f} x {dw:.0f}, {math.ceil(q.extent(p) / 10) * 10:.0f} mm")
    for q in cp.parts["Railing"]:
        k = q.tag[1]
        t = perp(cp.edges[k][0])
        if q.tag[0] == "toprail":
            add("timber", f"top rail 45 x 90, {math.ceil(q.extent(t) / 10) * 10:.0f} mm")
        elif q.tag[0] == "post":
            add("timber", f"post 90 x 90, {math.ceil(q.extent(UP) / 10) * 10:.0f} mm")
        else:
            add("timber", f"baluster 45 x 45, {math.ceil(q.extent(UP) / 10) * 10:.0f} mm")
    for q in cp.parts["Stair"]:
        if q.tag[0] == "riser":
            t = perp(cp.edges[spec.stair_edge % len(cp.edges)][0])
            add("timber", f"stair riser 22 x {q.extent(UP):.0f}, {math.ceil(q.extent(t) / 10) * 10:.0f} mm")
        elif q.tag[0] == "stringer":
            add("timber", f"{spec.stair} stringer 45 x {120 if spec.stair == 'ladder' else 235}, "
                          f"{math.ceil(_length_diag(q) / 10) * 10:.0f} mm")
        else:
            t = perp(cp.edges[spec.stair_edge % len(cp.edges)][0])
            add("timber", f"{spec.stair} tread 45 x {95 if spec.stair == 'ladder' else spec.stair_going + 30:.0f}, "
                          f"{math.ceil(q.extent(t) / 10) * 10:.0f} mm")
    add("hardware", f"{spec.bolt} tree bolt with washer and nut", len(cp.bolts))
    nfl = sum(b.floating for b in cp.bolts)
    nlow = sum(b.lower for b in cp.bolts)
    if len(cp.bolts) - nfl - nlow:
        add("hardware", f"static bracket, {spec.plate:.0f} mm plate", len(cp.bolts) - nfl - nlow)
    if nfl:
        add("hardware", f"floating bracket, +/- {spec.travel:.0f} mm along the beam, UHMW lined", nfl)
    if nlow:
        add("hardware", "brace shoe bracket", nlow)
    out = []
    for (g, item), n in sorted(rows.items()):
        out.append((g, item, n))
    return out


def _length_diag(q):
    best = 0.0
    for a in q.verts:
        for b in q.verts:
            best = max(best, V.dist(a, b))
    return best


def report(cp):
    s = cp.spec
    lines = [f"Canopy: {len(s.trees)} tree(s), deck top {s.deck_height:.0f} mm, deck {cp.area / 1e6:.1f} m2, "
             f"own weight {cp.self_weight / 1000:.1f} kN",
             "", "Bolts (vertical load: 3.1 kPa live plus own weight, lever rule):"]
    bolt = H.BOLTS[s.bolt]
    for b in cp.bolts:
        kind = "brace shoe" if b.lower else ("floating" if b.floating else "static")
        sf = f", {bolt.fail_n / b.load:.1f} x under the tested failure load" if bolt.fail_n and b.load else ""
        lines.append(f"  {b.id + 1:2d}: tree {b.tree + 1}, {b.z:.0f} mm up, {kind}, "
                     f"gap {b.s_plane - b.s_bark:.0f} mm, {b.load / 1000:.2f} kN{sf}")
    lines += ["", "Bill of materials:"]
    for g, item, n in cp.bom:
        lines.append(f"  {g:8s} {n:4d} x {item}")
    if cp.warnings:
        lines += ["", "Warnings:"] + [f"  {w}" for w in cp.warnings]
    return "\n".join(lines)


PRESETS = {
    "Two trees": Spec(),
    "Three trees, triangle deck": Spec(trees=(Tree(0, 0, 500), Tree(3600, 0, 480), Tree(1800, 3118, 520)),
                                       deck_height=2600.0, overhang=300.0, bolt="TAB 6x12", stair_edge=1),
    "Four trees, square deck": Spec(trees=(Tree(0, 0, 480), Tree(3000, 0, 500), Tree(3000, 3000, 460),
                                           Tree(0, 3000, 520)), deck_height=2800.0, overhang=200.0,
                                    end_margin=600.0, stair="stair", stair_edge=1, bolt="TAB 6x12",
                                    joist="45x195"),
    "One tree with knee braces": Spec(trees=(Tree(0, 0, 600, species="beech"),), deck_height=2200.0,
                                      braces=True, overhang=800.0, brace_reach=1000.0, bolt="TAB 6x12"),
}
