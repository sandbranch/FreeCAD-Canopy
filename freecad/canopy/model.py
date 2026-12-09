"""A treehouse platform among one to four trees, as exact convex parts.

Pure Python: no FreeCAD. ``build(spec)`` gives a ``Canopy`` with parts by
kind, the load on every support, the rule checks as warnings, notes, and a
bill of materials. Lengths in mm, the ground at z = 0, z up.

Layout (see README.md for the rules and their sources):

- Beams pass beside the trunks. Each tree carries them in its own way
  (``Tree.attach``):
  - "tree bolt": a tree attachment bolt (TAB) leaving the trunk radially and
    horizontally, with a steel box bracket the beam sits on. One tree is
    static: its brackets fit the perch. The others float: their boxes are
    slotted along the beam by the travel each way, lined with UHMW.
  - "tree screw": the same with a screw-in tree bolt of the GTS type (a 74 mm
    cylinder and a 40 mm shaft), with its maker's species and load rules.
  - "cable": the beam hangs from a steel cable on a TAB higher on the
    trunk (eye, cable, turnbuckle, beam fitting). The platform can sway; the
    cable passes through the deck opening round the trunk.
  - "posts": no tree contact at all. Posts on footings stand under the
    beams to either side of the tree, braced along the beam and across.
- Two trees: a beam on each side of the line between them. Three or four
  trees: a beam outside each edge of the tree polygon (four: two opposite
  edges). One tree: two beams, one each side; with bolts, knee braces from a
  lower bolt make the triangles.
- Trunks are measured, not ideal: each is a stack of sections (height,
  centre offset, two diameters and an angle), the solid between two sections
  their convex hull, and a fork splits a tree into stems, each its own stack.
  A tree without sections is a tapered, leaning 24-gon frustum.
- Every beam's inner face keeps the growth gap from the trunk over its whole
  height range, so the plane is set by the largest trunk section beside it.
- Joists run square to the first beam, on top of the beams, inside a rim.
  Where a trunk comes up through the deck, the joists stop at headers and
  the deck boards stop round an opening that keeps the deck gap.
- Railing: posts and balusters on the outside of the rim, a top rail; a
  ladder or stair comes up through a gap in it.
- An optional cabin (cabin.py) stands on the deck.
"""

import math
from dataclasses import dataclass, field

from . import cabin as CB
from . import hardware as H
from . import vec as V
from .convex import Plane, convex, prism_planes

NSIDES = 24
UP = (0.0, 0.0, 1.0)
KINDS = ("Trees", "Bolts", "Brackets", "Beams", "Braces", "Joists", "Deck", "Railing", "Stair",
         "Cables", "Posts", "Footings", "Walls", "Sheathing", "Roof", "Roofing")
STAIRS = ("ladder", "stair", "none")
BOLTED = ("tree bolt", "tree screw")


@dataclass(frozen=True)
class Section:
    """A measured trunk section: height above the ground, centre offset from
    the tree's base point, two diameters (d2 = 0: round) and the angle of d1
    in plan, degrees. ``sound`` False marks decay, a wound or a cavity."""
    z: float
    dx: float = 0.0
    dy: float = 0.0
    d1: float = 450.0
    d2: float = 0.0
    angle: float = 0.0
    sound: bool = True

    @property
    def a(self):
        return self.d1 / 2

    @property
    def b(self):
        return (self.d2 or self.d1) / 2


@dataclass(frozen=True)
class Tree:
    x: float = 0.0
    y: float = 0.0
    dbh: float = 450.0          # diameter at breast height (1.3 m)
    taper: float = 10.0         # diameter lost per metre of height
    lean: float = 0.0           # degrees from vertical
    lean_az: float = 0.0        # degrees, direction of the lean in plan
    species: str = "oak"
    attach: str = "tree bolt"   # H.ATTACH
    sections: tuple = ()        # measured sections of the main stem, by height
    stems: tuple = ()           # forks: each a tuple of sections, from the fork up
    included_bark: bool = False  # the fork has included bark (a weak union)

    def centre(self, z):
        if self.sections:
            s = _interp(self.sections, z)
            return (self.x + s[0], self.y + s[1], z)
        t = math.tan(math.radians(self.lean))
        a = math.radians(self.lean_az)
        return (self.x + t * math.cos(a) * z, self.y + t * math.sin(a) * z, z)

    def radius(self, z):
        """Half the smallest diameter at z."""
        if self.sections:
            s = _interp(self.sections, z)
            return min(s[2], s[3]) / 2
        return max((self.dbh - self.taper * (z - 1300.0) / 1000.0) / 2.0, 20.0)

    def ovality(self, z):
        if not self.sections:
            return 1.0
        s = _interp(self.sections, z)
        return max(s[2], s[3]) / min(s[2], s[3])

    @property
    def fork_z(self):
        return min((st[0].z for st in self.stems if st), default=None)

    def unsound(self, z):
        """True when z lies between two sections of which one is marked unsound,
        or at an unsound section."""
        ss = self.sections
        for a, b in zip(ss, ss[1:]):
            if a.z <= z <= b.z and not (a.sound and b.sound):
                return True
        return any(abs(s.z - z) < 1.0 and not s.sound for s in ss)


def _interp(ss, z):
    """(dx, dy, d1, d2) at z, linear between sections, constant past the ends."""
    if z <= ss[0].z:
        s = ss[0]
        return (s.dx, s.dy, s.d1, s.d2 or s.d1)
    for a, b in zip(ss, ss[1:]):
        if z <= b.z:
            f = (z - a.z) / (b.z - a.z) if b.z > a.z else 0.0
            return (a.dx + f * (b.dx - a.dx), a.dy + f * (b.dy - a.dy), a.d1 + f * (b.d1 - a.d1),
                    (a.d2 or a.d1) + f * ((b.d2 or b.d1) - (a.d2 or a.d1)))
    s = ss[-1]
    return (s.dx, s.dy, s.d1, s.d2 or s.d1)


@dataclass
class Spec:
    trees: tuple = (Tree(0, 0, 500), Tree(3600, 0, 500))
    deck_height: float = 2400.0           # top of the deck boards
    static_tree: int = 0
    bolt: str = "TAB 3x9"                 # trees on tree bolts, and the TABs that hold cables
    screw: str = "GTS Allstar 2.0"        # trees on tree screws
    beam: str = "2 x 45x220"
    joist: str = "45x170"
    joist_spacing: float = 600.0
    overhang: float = 400.0               # deck edge past a beam's outer face
    end_margin: float = 1000.0            # two (four) trees: deck past the tree line at the ends
    corner_cut: float = 600.0             # three trees: deck corner cut this far past each tree centre
    rotation: float = 0.0                 # one tree: beam direction in plan, degrees
    beam_spread: float = 0.0              # beams this much further from the trunks than the growth gap
    gap_beam: float = 2 * H.IN            # growth gap, trunk to beams and brackets (Nelson: 2 in)
    gap_deck: float = 150.0               # deck opening round a trunk (Nelson: 6 to 9 in)
    travel: float = 50.0                  # floating brackets, each way along the beam (assumed)
    auto_travel: bool = False             # travel from the bolt heights by Bradley's sway curve
    plate: float = 10.0                   # bracket plate (3/8 in A36 is 9.5 mm)
    braces: bool = False                  # knee braces from a lower bolt on the static tree
    brace_angle: float = 45.0
    brace_reach: float = 1000.0           # along the beam, bolt to the brace's top
    brace_size: float = 95.0              # square section side; width is the beam's
    fork_clear: float = 1.0               # bolts this many stem diameters below a fork (assumed)
    # cable suspension
    cable: str = "wire rope 8 mm"
    turnbuckle: str = "M16"
    cable_height: float = 1600.0          # beam top to the TAB that holds the cable
    cable_sway: float = 100.0             # deck opening past the cable on every side
    # posts
    post_size: float = 120.0              # along the beam; across it the post is as wide as the beam
    post_offset: float = 1000.0           # along the beam from the tree, each way
    post_brace_reach: float = 600.0
    footing_depth: float = 700.0          # thetreehouse.shop: 50 to 70 cm; frost depth: check locally
    pier_diameter: float = 300.0          # thetreehouse.shop: 30 to 40 cm
    pier_height: float = 150.0            # above the ground
    standoff: float = 200.0               # post base stand-off (PBH: 216 mm)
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
    # cabin
    cabin: bool = False
    cabin_width: float = 2400.0           # along the first beam
    cabin_depth: float = 2000.0           # across it
    cabin_shift: float = 0.0              # along the first beam from the deck's centre
    cabin_shift_across: float = 0.0
    wall_height: float = 1900.0           # deck top to the top plate at the low eave
    roof: str = "gable"                   # cabin.ROOFS
    roof_pitch: float = 27.0
    eave: float = 300.0
    gable_overhang: float = 150.0
    door_wall: int = 3                    # 0 to 3: walls 1 to 4
    door_at: float = 0.5
    door_width: float = 700.0
    door_height: float = 1700.0
    windows: bool = True
    window_width: float = 600.0
    window_height: float = 600.0
    sill_height: float = 800.0
    cabin_gap: float = 150.0              # round a trunk through the roof or the cabin
    s0: float = 2.0                       # ground snow load, kN/m2 (Boverket's map)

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
    role: str = "bracket"  # bracket, brace or cable
    hw: str = ""           # hardware.BOLTS key
    column: tuple = None   # cable: the plan point the cable hangs on


@dataclass
class PostPlace:
    id: int
    tree: int
    beam: int
    u: float
    centre: tuple          # plan point of the post's axis
    toward: int            # +1 / -1: the tree lies that way along the beam; 0: both
    load: float = 0.0
    z_foot: float = 0.0    # bottom of the timber post


@dataclass
class Beam:
    id: int
    n: tuple               # outward, horizontal: away from the trunks
    u: tuple               # along the beam
    trees: list
    D: float = 0.0         # inner face: n . x = D
    u0: float = 0.0
    u1: float = 0.0
    supports: list = field(default_factory=list)   # (u, (kind, id))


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
    posts: list = field(default_factory=list)
    notes: list = field(default_factory=list)
    cabin: dict = None
    cabin_weight: float = 0.0
    snow: float = 0.0
    travel: float = 0.0
    pieces: list = field(default_factory=list)     # per tree: the trunk's convex pieces (planes)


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
    """A tree without sections from z0 to z1 as a tapered, leaning 24-gon
    frustum; grown outward by ``grow`` on every face."""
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


def section_poly(tree, s, z=None):
    """The 24-gon circumscribing a section's ellipse (each side touches it),
    counter-clockwise, at height z (default the section's own)."""
    a, b = s.a, s.b
    th = math.radians(s.angle)
    c, sn = math.cos(th), math.sin(th)
    z = s.z if z is None else z
    pts = []
    for k in range(NSIDES):
        t1 = 2 * math.pi * (k - 0.5) / NSIDES
        t2 = 2 * math.pi * (k + 0.5) / NSIDES
        # tangents x cos t / a + y sin t / b = 1
        r = ((math.cos(t1) / a, math.sin(t1) / b), (math.cos(t2) / a, math.sin(t2) / b))
        det = r[0][0] * r[1][1] - r[0][1] * r[1][0]
        x = (r[1][1] - r[0][1]) / det
        y = (r[0][0] - r[1][0]) / det
        pts.append((tree.x + s.dx + c * x - sn * y, tree.y + s.dy + sn * x + c * y, z))
    return pts


def hull_planes(A, B, grow=0.0):
    """Half-spaces of the convex hull of two horizontal convex polygons
    (counter-clockwise), A below B. Every side facet holds an edge of one
    polygon and the other polygon's vertex furthest out square to that edge."""
    za, zb = A[0][2], B[0][2]
    cen = V.centroid(A + B)
    out = [Plane((0.0, 0.0, -1.0), -za + grow), Plane(UP, zb + grow)]
    for P, Q in ((A, B), (B, A)):
        for i in range(len(P)):
            p, q = P[i], P[(i + 1) % len(P)]
            m = (q[1] - p[1], -(q[0] - p[0]), 0.0)
            w = max(Q, key=lambda r: m[0] * r[0] + m[1] * r[1])
            n = V.unit(V.cross(V.sub(q, p), V.sub(w, p)))
            if V.dot(n, V.sub(cen, p)) > 0:
                n = V.mul(n, -1)
            pl = Plane(n, V.dot(n, p) + grow)
            if not any(abs(o.d - pl.d) < 1e-6 and V.dist(o.n, pl.n) < 1e-9 for o in out):
                out.append(pl)
    return out


def stacks(tree, top):
    """The tree's section stacks (main stem first, then each fork stem), each
    reaching from its first section (the main one from the ground) to top."""
    if not tree.sections:
        return []
    main = list(tree.sections)
    if main[0].z > 0:
        main.insert(0, Section(0.0, main[0].dx, main[0].dy, main[0].d1, main[0].d2, main[0].angle))
    out = [main]
    for st in tree.stems:
        out.append(list(st))
    for s in out:
        if s[-1].z < top and (s is not main or not tree.stems):
            last = s[-1]
            s.append(Section(top, last.dx, last.dy, last.d1, last.d2, last.angle))
    return out


def trunk_pieces(tree, top, grow=0.0):
    """The trunk from the ground to top as convex pieces: lists of planes."""
    if not tree.sections:
        return [trunk_planes(tree, 0.0, top, grow)]
    out = []
    for st in stacks(tree, top):
        for a, b in zip(st, st[1:]):
            if b.z - a.z < 1.0:
                continue
            out.append(hull_planes(section_poly(tree, a), section_poly(tree, b), grow))
    return out


def extent_all(pieces, axis, extra):
    """(lowest, highest) of axis . x over the pieces clipped by extra; None if
    nothing is left."""
    lo, hi = math.inf, -math.inf
    for pl in pieces:
        c = convex(list(pl) + list(extra))
        if c is None:
            continue
        vs = [V.dot(axis, p) for p in c.verts]
        lo, hi = min(lo, min(vs)), max(hi, max(vs))
    return (lo, hi) if lo <= hi else None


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


def ray_exit_all(pieces, o, a):
    """Distance from o to the bark along a: the furthest exit among the
    pieces that hold o."""
    best = None
    for pl in pieces:
        if all(V.dot(p.n, o) <= p.d + 1e-6 for p in pl):
            e = ray_exit(pl, o, a)
            best = e if best is None else max(best, e)
    return best if best is not None else 0.0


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


TAG_KIND = {"trunk": "Trees", "thread": "Bolts", "stem": "Bolts", "collar": "Bolts", "perch": "Bolts", "washer": "Bolts",
            "nut": "Bolts", "plate": "Brackets", "uhmw": "Brackets", "postbase": "Brackets", "beam": "Beams",
            "brace": "Braces", "joist": "Joists", "header": "Joists", "rim": "Joists", "deck": "Deck",
            "post": "Railing", "baluster": "Railing", "toprail": "Railing", "stringer": "Stair",
            "tread": "Stair", "riser": "Stair", "eye": "Cables", "cable": "Cables", "turnbuckle": "Cables",
            "fitting": "Cables", "standpost": "Posts", "pbrace": "Posts", "xbrace": "Posts",
            "pier": "Footings", "pad": "Footings", "sole": "Walls", "topplate": "Walls", "corner": "Walls",
            "stud": "Walls", "king": "Walls", "lintel": "Walls", "sill": "Walls", "cripple": "Walls",
            "ridgepost": "Walls", "sheathing": "Sheathing", "rafter": "Roof", "trimmer": "Roof",
            "roofboard": "Roof", "ridge": "Roof", "roofing": "Roofing"}


def tag_kind(tag):
    return TAG_KIND[tag[0]]


def allowed(ta, tb, bolt_tree):
    """Pairs that overlap on purpose: a bolt in its own trunk (FreeCAD drills
    the trunk), a nut, washer or eye on its own perch (drilled too), and the
    pieces of one trunk (FreeCAD fuses them)."""
    for a, b in ((ta, tb), (tb, ta)):
        if a[0] == "trunk" and b[0] in ("thread", "stem", "collar", "perch") and bolt_tree[b[1]] == a[1]:
            return True
        if a[0] == "perch" and b[0] in ("nut", "washer", "eye") and a[1] == b[1]:
            return True
        if a[0] == "trunk" and b[0] == "trunk" and a[1] == b[1]:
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


def _knee(bm, bw, size, pl_, pu, sgn, z_bb, tag):
    """A knee brace in the beam's plane, from a vertical face through pl_
    (cut there) up along pl_ -> pu to the beam's underside."""
    ax = V.sub(pu, pl_)
    ax = V.unit(V.sub(ax, V.mul(bm.n, V.dot(ax, bm.n))))
    mb = V.unit(V.cross(ax, bm.n))
    mid = V.mul(V.add(pl_, pu), 0.5)
    us = V.mul(bm.u, sgn)
    pl = slab(bm.n, bm.D, bm.D + bw)
    pl += slab(mb, V.dot(mb, mid) - size / 2, V.dot(mb, mid) + size / 2)
    pl += [Plane(V.mul(us, -1), -V.dot(us, pl_)), Plane(UP, z_bb)]
    return convex(pl, tag)


def build(spec):
    trees = list(spec.trees)
    if not 1 <= len(trees) <= 4:
        raise ValueError("Canopy takes one to four trees")
    for t in trees:
        if t.attach not in H.ATTACH:
            raise ValueError(f"Unknown attachment {t.attach!r}: one of {H.ATTACH}")
    att = [t.attach for t in trees]
    bw, bd = H.BEAMS[spec.beam]
    jt, jd = H.JOISTS[spec.joist]
    dt, dw = spec.deck_board
    tp = spec.plate
    z_deck = spec.deck_height
    z_jt = z_deck - dt                 # joist top
    z_jb = z_jt - jd                   # joist bottom = beam top
    z_bb = z_jb - bd                   # beam bottom
    top_z = z_deck + spec.trunk_above
    clr = 1.0
    uh_t = 0.5 * H.IN                  # UHMW slide plate, 1/2 in
    notes = []
    pieces = [trunk_pieces(t, top_z) for t in trees]

    def hw(t):
        return H.BOLTS[spec.screw if att[t] == "tree screw" else spec.bolt]

    posts_any = "posts" in att
    static = min(max(spec.static_tree, 0), len(trees) - 1)
    P, beams, warnings = _layout(spec, z_deck)
    if posts_any:
        static_eff = None
        if any(a in BOLTED for a in att):
            notes.append("With posts, every tree bracket floats; the posts hold the platform in place "
                         "(Treehouse Supplies)")
    elif att[static] in BOLTED:
        static_eff = static
    else:
        static_eff = None
        if any(a in BOLTED for a in att):
            warnings.append(f"Tree {static + 1}, the static tree, hangs by cables: make a bolted tree static")
        else:
            warnings.append("Every tree holds the platform by cables: it swings freely; add a bolted tree "
                            "or posts to hold it in place")

    # Floating travel: as set, or from the sway of a tree at the bolt height
    # (Bradley's FE curve; two trees can move opposite ways: twice that).
    travel = spec.travel
    if spec.auto_travel:
        zb_guess = z_bb - 60.0
        travel = max(25.0, math.ceil(2 * H.sway(zb_guess) / 5.0) * 5.0)

    def box_dims(floating, lower, rp):
        hz = rp + clr
        hu = rp + clr + (travel if floating else 0.0)
        uh = uh_t if floating else 0.0
        top = hz + uh + tp
        side = top
        if lower:
            ca = math.cos(math.radians(spec.brace_angle))
            side = max(top, spec.brace_size / 2 / ca + 5.0)
        return hz, hu, uh, top, side

    def bdims(b):
        return box_dims(b.floating, b.lower, H.BOLTS[b.hw].perch_d / 2)

    parts = []

    # Bolt places: per beam per bolted tree a bracket bolt; per cable tree a
    # TAB higher up; a brace bolt below on the static tree.
    bolts = []
    for bm in beams:
        for t in bm.trees:
            if att[t] in BOLTED:
                fl = t != static_eff
                z = z_bb - box_dims(fl, False, hw(t).perch_d / 2)[3]
                bolts.append(BoltPlace(len(bolts), t, bm.id, z, trees[t].centre(z), bm.n, bm.u, fl, False,
                                       hw=hw(t).name))
            elif att[t] == "cable":
                z = z_jb + spec.cable_height
                bolts.append(BoltPlace(len(bolts), t, bm.id, z, trees[t].centre(z), bm.n, bm.u, False, False,
                                       role="cable", hw=spec.bolt))
    brace_jobs = []
    if spec.braces and static_eff is not None:
        alpha = math.radians(spec.brace_angle)
        hz, hu, uh, top, side = box_dims(False, True, hw(static_eff).perch_d / 2)
        u0 = hu + tp
        drop = (spec.brace_reach - u0) * math.tan(alpha)
        for bm in beams:
            if static_eff not in bm.trees:
                continue
            z = z_bb - drop
            bp = BoltPlace(len(bolts), static_eff, bm.id, z, trees[static_eff].centre(z), bm.n, bm.u, False, True,
                           role="brace", hw=hw(static_eff).name)
            bolts.append(bp)
            brace_jobs.append((bm, bp))

    # Beam planes: the inner face keeps the growth gap from every trunk section
    # beside it, over the height of everything in that plane.
    rp_eye = 50.0
    for bm in beams:
        mine = [b for b in bolts if b.beam == bm.id and b.role != "cable"]
        zlo = min((b.z - bdims(b)[4] for b in mine), default=z_bb) - spec.brace_size
        if any(att[t] == "posts" for t in bm.trees):
            zlo = min(zlo, z_bb - spec.post_brace_reach * math.tan(math.radians(spec.brace_angle)) -
                      spec.brace_size)
        need = -math.inf
        for t in bm.trees:
            zhi = z_jb
            if att[t] == "cable":
                zhi = z_jb + spec.cable_height + H.BOLTS[spec.bolt].perch_d / 2 + 10.0
            s = extent_all(pieces[t], bm.n, zslab(zlo, zhi))
            if s is not None:
                need = max(need, s[1] + spec.gap_beam)
        # A collar sunk only part way (the makers' "halfway") stands out of
        # the bark: the bracket and beam start past its face.
        for b in mine:
            bo = H.BOLTS[b.hw]
            if bo.proud > 0:
                sb = ray_exit_all(pieces[b.tree], b.origin, b.axis)
                face = V.dot(bm.n, b.origin) + (sb + bo.proud + 10.0) * V.dot(bm.n, b.axis)
                need = max(need, face)
        bm.D = need + spec.beam_spread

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
                pl.append(Plane(o.n, o.D - travel - 10.0))
        beam_cut[bm.id] = pl
        q = convex(slab(bm.n, bm.D, bm.D + bw) + zslab(z_bb, z_jb) + pl)
        us = [V.dot(bm.u, x) for x in q.verts]
        bm.u0, bm.u1 = min(us), max(us)

    # Bolts, brackets, cable gear.
    washer_t = 6.0
    occupied = {bm.id: [] for bm in beams}      # u intervals under each beam
    for b in bolts:
        bolt = H.BOLTS[b.hw]
        rp = bolt.perch_d / 2
        nut_t = bolt.perch_d * 0.9
        o, a, u = b.origin, b.axis, b.along
        b.s_bark = ray_exit_all(pieces[b.tree], o, a)
        b.s_plane = beams[b.beam].D - V.dot(a, o)
        s0, s1 = b.s_plane, b.s_plane + bw
        sb = b.s_bark
        # In the tree: thread, smooth stem, the sunk part of the collar; out of
        # it: the rest of the collar, then the perch from the collar's face.
        c0 = sb - bolt.depth
        st = c0 - bolt.stem_len
        parts.append(rod(o, a, bolt.thread_d / 2, st - bolt.thread_len, st, ("thread", b.id)))
        if bolt.stem_len > 0:
            parts.append(rod(o, a, bolt.stem_d / 2, st, c0, ("stem", b.id), 24))
        face = sb
        if bolt.collar_len > 0:
            face = c0 + bolt.collar_len
            parts.append(rod(o, a, bolt.collar_d / 2, c0, face, ("collar", b.id), 24))
        parts.append(rod(o, a, rp, face, face + bolt.usable, ("perch", b.id), 24))
        avail = bolt.proud + bolt.usable           # past the bark
        if b.role == "cable":
            sc = s0 + bw / 2
            need = sc + 25.0 - sb
            if need > avail + 1e-6:
                warnings.append(f"Bolt {b.id + 1} (tree {b.tree + 1}): the {bolt.name} perch is too short for "
                                f"the cable's eye: it needs {need:.0f} mm past the bark, it has {avail:.0f}")
            parts.append(local_box(o, a, u, UP, sc - 25.0, sc + 25.0, -12.0, 12.0, -(rp + rp_eye), rp + 8.0,
                                   ("eye", b.id)))
            C = V.add(o, V.mul(a, sc))
            b.column = (C[0], C[1])
            continue
        hz, hu, uh, top, side = bdims(b)
        parts.append(rod(o, a, bolt.perch_d * 1.1, s1, s1 + washer_t, ("washer", b.id), 24))
        parts.append(hex_nut(o, a, bolt.perch_d * 1.5, s1 + washer_t, s1 + washer_t + nut_t, ("nut", b.id)))
        if s1 + washer_t + nut_t > sb + avail + 1e-6:
            warnings.append(f"Bolt {b.id + 1} (tree {b.tree + 1}): the {bolt.name} perch is too short: the "
                            f"growth gap, a {bw:.0f} mm bracket and the nut need "
                            f"{s1 + washer_t + nut_t - sb:.0f} mm past the bark, it has {avail:.0f}")
        if s0 < sb + bolt.proud - 1e-6:
            warnings.append(f"Bolt {b.id + 1} (tree {b.tree + 1}): the {bolt.name} collar stands "
                            f"{bolt.proud:.0f} mm out of the bark, into the growth gap: the bracket sits on it")
        bx = lambda u0_, u1_, w0, w1, tag: local_box(o, a, u, UP, s0, s1, u0_, u1_, w0, w1, tag)  # noqa
        parts.append(bx(-hu, hu, hz + uh, top, ("plate", b.id, "top")))
        parts.append(bx(-hu, hu, -hz - tp, -hz, ("plate", b.id, "bottom")))
        lo = -hz - tp if not b.lower else -side
        hi = top if not b.lower else side
        parts.append(bx(hu, hu + tp, lo, hi, ("plate", b.id, "side+")))
        parts.append(bx(-hu - tp, -hu, lo, hi, ("plate", b.id, "side-")))
        if uh:
            parts.append(bx(-hu, hu, hz, hz + uh, ("uhmw", b.id)))
        uc = V.dot(u, o)
        occupied[b.beam].append((uc - hu - tp, uc + hu + tp))
        if not b.lower:
            beams[b.beam].supports.append((uc, ("bolt", b.id)))

    # Cables: eye on the TAB above, cable, turnbuckle, cable, beam fitting.
    rc_, _ = H.CABLES[spec.cable]
    tb_n, tb_len, tb_r = H.TURNBUCKLES[spec.turnbuckle]
    for b in bolts:
        if b.role != "cable":
            continue
        bm = beams[b.beam]
        rp = H.BOLTS[b.hw].perch_d / 2
        cx, cy = b.column
        base = (cx, cy, 0.0)
        uc = V.dot(bm.u, base)
        z_fit = z_jb + 10.0
        z_lug = z_fit + 40.0
        z_e = b.z - rp - rp_eye
        parts.append(convex(slab(bm.n, bm.D, bm.D + bw) + slab(bm.u, uc - 60.0, uc + 60.0) +
                            zslab(z_jb, z_fit), ("fitting", b.id, 0)))
        parts.append(convex(slab(bm.n, bm.D + bw / 2 - 8.0, bm.D + bw / 2 + 8.0) + slab(bm.u, uc - 25.0, uc + 25.0)
                            + zslab(z_fit, z_lug), ("fitting", b.id, 1)))
        z_t0 = z_deck + 300.0
        z_t1 = z_t0 + tb_len
        if z_t1 > z_e - 100.0:
            z_t0 = (z_lug + z_e - tb_len) / 2
            z_t1 = z_t0 + tb_len
        parts.append(rod(base, UP, rc_ / 2, z_lug, z_t0, ("cable", b.id, 0), 12))
        parts.append(rod(base, UP, tb_r, z_t0, z_t1, ("turnbuckle", b.id), 12))
        parts.append(rod(base, UP, rc_ / 2, z_t1, z_e, ("cable", b.id, 1), 12))
        if z_e - z_lug < 4 * 12 * H.IN:
            warnings.append(f"Cable on tree {b.tree + 1} is {z_e - z_lug:.0f} mm long: 4 ft (1219 mm) or more "
                            "keeps the level change as it swings negligible (thetreehouseguide.com)")
        bm.supports.append((uc, ("bolt", b.id)))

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
        hz, hu, uh, top, side = bdims(bp)
        u0 = hu + tp
        up = next(b for b in bolts if b.beam == bm.id and b.tree == bp.tree and b.role == "bracket")
        for sgn in (1, -1):
            ub = V.dot(bm.u, up.origin) + sgn * spec.brace_reach
            if not bm.u0 + spec.brace_size <= ub <= bm.u1 - spec.brace_size:
                continue
            pl_ = V.add(bp.origin, V.mul(bm.u, sgn * u0))
            pu = V.add(up.origin, V.mul(bm.u, sgn * spec.brace_reach))
            pu = (pu[0], pu[1], z_bb)
            parts.append(_knee(bm, bw, spec.brace_size, pl_, pu, sgn, z_bb, ("brace", bp.id, sgn)))
            bm.supports.append((V.dot(bm.u, pu), ("bolt", bp.id)))
            occupied[bm.id].append(tuple(sorted((V.dot(bm.u, pl_), V.dot(bm.u, pu) + sgn * spec.brace_size))))
            us = V.mul(bm.u, sgn)
            ang = math.degrees(math.atan2(pu[2] - pl_[2], abs(V.dot(us, V.sub(pu, pl_)))))
            if not 30 - 1e-6 <= ang <= 60 + 1e-6:
                warnings.append(f"Knee brace at {ang:.0f} degrees: keep it between 30 and 60 (45 best)")
    if spec.braces and not brace_jobs:
        warnings.append("Knee braces asked for, but no beam rests on a bolted static tree")

    # Posts: under each beam to either side of a tree on posts.
    posts = []
    ps = spec.post_size
    z_pier = spec.pier_height
    z_post = z_pier + 8.0 + spec.standoff + 8.0
    for bm in beams:
        for t in bm.trees:
            if att[t] != "posts":
                continue
            ut = V.dot(bm.u, trees[t].centre(z_bb))
            cs = []
            for sg in (-1, 1):
                c = min(max(ut + sg * spec.post_offset, bm.u0 + ps / 2), bm.u1 - ps / 2)
                cs.append((c, -sg))
            if abs(cs[0][0] - cs[1][0]) < ps + 1.0:
                cs = [((cs[0][0] + cs[1][0]) / 2, 0)]
            for c, toward in cs:
                if any(abs(c - q.u) < ps + 50.0 for q in posts if q.beam == bm.id):
                    continue
                pt = V.add(V.mul(bm.u, c), V.mul(bm.n, bm.D + bw / 2))
                posts.append(PostPlace(len(posts), t, bm.id, c, (pt[0], pt[1]), toward, z_foot=z_post))
    for q in posts:
        bm = beams[q.beam]
        base = (q.centre[0], q.centre[1], 0.0)
        r_p = spec.pier_diameter / 2
        parts.append(rod(base, UP, r_p, -spec.footing_depth, z_pier, ("pier", q.id), 24))
        parts.append(convex(slab(bm.u, q.u - 250.0, q.u + 250.0) +
                            slab(bm.n, bm.D + bw / 2 - 250.0, bm.D + bw / 2 + 250.0) +
                            zslab(-spec.footing_depth - 200.0, -spec.footing_depth), ("pad", q.id)))
        parts.append(convex(slab(bm.u, q.u - 75.0, q.u + 75.0) + slab(bm.n, bm.D + bw / 2 - 75.0, bm.D + bw / 2 + 75.0)
                            + zslab(z_pier, z_pier + 8.0), ("postbase", q.id, 0)))
        parts.append(rod(base, UP, 15.0, z_pier + 8.0, z_pier + 8.0 + spec.standoff, ("postbase", q.id, 1), 12))
        parts.append(convex(slab(bm.u, q.u - ps / 2, q.u + ps / 2) + slab(bm.n, bm.D, bm.D + bw) +
                            zslab(z_post - 8.0, z_post), ("postbase", q.id, 2)))
        parts.append(convex(slab(bm.u, q.u - ps / 2, q.u + ps / 2) + slab(bm.n, bm.D, bm.D + bw) +
                            zslab(z_post, z_bb), ("standpost", q.id)))
        bm.supports.append((q.u, ("post", q.id)))
        occupied[bm.id].append((q.u - ps / 2, q.u + ps / 2))
    # Knee braces from each post toward its tree, along the beam.
    alpha = math.radians(spec.brace_angle)
    for q in posts:
        bm = beams[q.beam]
        for sgn in ((q.toward,) if q.toward else (1, -1)):
            uf = q.u + sgn * ps / 2
            ut = uf + sgn * spec.post_brace_reach
            lo_, hi_ = sorted((uf, ut + sgn * spec.brace_size))
            if not bm.u0 <= lo_ and hi_ <= bm.u1:
                continue
            if any(a0 < hi_ and a1 > lo_ for a0, a1 in occupied[bm.id] if not (a0 <= q.u <= a1)):
                continue
            drop = spec.post_brace_reach * math.tan(alpha)
            c = V.add(V.mul(bm.u, uf), V.mul(bm.n, bm.D + bw / 2))
            pl_ = (c[0], c[1], z_bb - drop)
            cu = V.add(V.mul(bm.u, ut), V.mul(bm.n, bm.D + bw / 2))
            pu = (cu[0], cu[1], z_bb)
            parts.append(_knee(bm, bw, spec.brace_size, pl_, pu, sgn, z_bb, ("pbrace", q.id, sgn)))
            bm.supports.append((ut, ("post", q.id)))
            occupied[bm.id].append((lo_, hi_))
    # Cross braces between posts that face each other on two parallel beams.
    xb = (45.0, 145.0)
    for qa in posts:
        for qb in posts:
            if qb.id <= qa.id or qa.beam == qb.beam:
                continue
            A, B = beams[qa.beam], beams[qb.beam]
            if V.dot(A.n, B.n) > -0.999 or abs(qa.u - qb.u) > 1.0:
                continue
            side = -(qa.toward or 1)
            f0 = qa.u + side * ps / 2
            us = sorted((f0, f0 + side * xb[0]))
            n0 = A.n
            lo_n, hi_n = -(B.D + bw), A.D + bw
            drop = min(hi_n - lo_n, z_bb - z_post - 300.0 - xb[1])
            k = drop / (hi_n - lo_n)
            zl = z_bb - drop
            pl = slab(A.u, us[0], us[1]) + slab(n0, lo_n, hi_n)
            nt = V.add(V.mul(n0, -k), UP)
            pl.append(hplane(nt, zl - k * lo_n))
            pl.append(hplane(V.mul(nt, -1), -(zl - k * lo_n - xb[1] * math.sqrt(1 + k * k))))
            parts.append(convex(pl, ("xbrace", qa.id, qb.id)))

    # Joists, headers, rim.
    j = beams[0].n
    p = beams[0].u
    inset = [Plane(m, d - jt) for m, d in edges]
    zj = zslab(z_jb, z_jt)
    openings = []
    for i, t in enumerate(trees):
        ex = zslab(z_jb, z_deck)
        inside = any(convex(list(pl) + ex + outer) is not None for pl in pieces[i])
        cab = [b for b in bolts if b.tree == i and b.role == "cable"]
        if not inside and not cab:
            continue
        g = spec.gap_deck
        ej = extent_all(pieces[i], j, ex)
        ep = extent_all(pieces[i], p, ex)
        o = dict(tree=i, j0=ej[0] - g, j1=ej[1] + g, p0=ep[0] - g, p1=ep[1] + g)
        for b in cab:
            bm = beams[b.beam]
            col = (b.column[0], b.column[1], 0.0)
            uc = V.dot(bm.u, col)
            pts = []
            for su in (-1, 1):
                for sn in (-1, 1):
                    pts.append(V.add(col, V.add(V.mul(bm.u, su * (60.0 + 10.0)), V.mul(bm.n, sn * (bw / 2 + 10.0)))))
                    pts.append(V.add(col, V.add(V.mul(j, su * spec.cable_sway), V.mul(p, sn * spec.cable_sway))))
            del uc
            o["j0"] = min(o["j0"], min(V.dot(j, x) for x in pts))
            o["j1"] = max(o["j1"], max(V.dot(j, x) for x in pts))
            o["p0"] = min(o["p0"], min(V.dot(p, x) for x in pts))
            o["p1"] = max(o["p1"], max(V.dot(p, x) for x in pts))
        openings.append(o)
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
                rposts = [(r0, r0 + post, pl0), (r1 - post, r1, pl1)]
                free = (r1 - post) - (r0 + post)
                n_in = max(0, math.ceil((free - spec.post_spacing) / (spec.post_spacing + post)))
                seg = (free - n_in * post) / (n_in + 1)
                for i in range(n_in):
                    s0 = r0 + post + (i + 1) * seg + i * post
                    rposts.append((s0, s0 + post, band + zp + slab(t, s0, s0 + post)))
                rposts.sort(key=lambda q: q[0])
                for i, (_, _, pl) in enumerate(rposts):
                    parts.append(convex(pl, ("post", k, r, i)))
                for i in range(len(rposts) - 1):
                    g0, g1 = rposts[i][1], rposts[i + 1][0]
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

    # Cabin.
    cabin_info = None
    if spec.cabin:
        cx = sum(c[0] for c in corners) / len(corners)
        cy = sum(c[1] for c in corners) / len(corners)
        e1 = beams[0].u
        e2 = perp(e1)
        cen = (cx + e1[0] * spec.cabin_shift + e2[0] * spec.cabin_shift_across,
               cy + e1[1] * spec.cabin_shift + e2[1] * spec.cabin_shift_across)
        obstacles = [(i, pl) for i, t in enumerate(trees) for pl in trunk_pieces(t, top_z, spec.cabin_gap)]
        cparts, cw, cabin_info = CB.build_cabin(spec, z_deck, cen, e1, edges, obstacles)
        parts += cparts
        warnings += cw

    # Trunks.
    trunks = []
    for i, t in enumerate(trees):
        for k, pl in enumerate(pieces[i]):
            q = convex(pl, ("trunk", i, k))
            parts.append(q)
            trunks.append(q)

    if any(q is None for q in parts):
        warnings.append(f"{sum(q is None for q in parts)} parts came out empty")
        parts = [q for q in parts if q is not None]
        trunks = [q for q in trunks if q is not None]

    byk = {k: [] for k in KINDS}
    for q in parts:
        byk[tag_kind(q.tag)].append(q)
    cp = Canopy(spec, byk, bolts, beams, edges, corners, warnings, trunks, openings=openings, posts=posts,
                notes=notes, cabin=cabin_info, travel=travel, pieces=pieces)
    _check_trees(cp)
    _loads(cp)
    _clashes(cp)
    _notes(cp)
    cp.bom = bill(cp)
    return cp


# ---------------------------------------------------------------- checks

def _check_trees(cp):
    spec, w = cp.spec, cp.warnings
    trees = spec.trees
    single = len(trees) == 1
    for i, t in enumerate(trees):
        mine = [b for b in cp.bolts if b.tree == i]
        if mine and t.species in H.WEAK_SPECIES:
            w.append(f"Tree {i + 1}: {H.WEAK_SPECIES[t.species]}")
        if t.attach == "tree screw":
            if t.species in H.SCREW_EXCLUDED:
                w.append(f"Tree {i + 1}: the tree screw's maker rules out {t.species} (poor wound healing)")
        for b in mine:
            dia = 2 * t.radius(b.z)
            if H.BOLTS[b.hw].min_trunk > 0:
                bo = H.BOLTS[b.hw]
                least, why = bo.min_trunk, f"the {bo.name} maker asks for {bo.min_trunk / 10:.0f} cm and more"
            elif single:
                least, why = 300.0, "30 cm for a one-tree house"
            else:
                least, why = 10 * H.IN, "the smallest tree seen used, 10 in"
            if dia < least - 1e-6:
                w.append(f"Tree {i + 1}: {dia:.0f} mm across at a bolt, under {least:.0f} mm ({why})")
            if t.sections and t.unsound(b.z):
                w.append(f"Tree {i + 1}: bolt {b.id + 1} at {b.z:.0f} mm is in a section marked unsound "
                         "(decay, a wound or a cavity): move it")
            fz = t.fork_z
            if fz is not None:
                clear = spec.fork_clear * 2 * t.radius(fz)
                if b.z > fz - clear:
                    w.append(f"Tree {i + 1}: bolt {b.id + 1} at {b.z:.0f} mm is within {clear:.0f} mm below the "
                             f"fork at {fz:.0f} mm{' (included bark: a weak union)' if t.included_bark else ''}: "
                             "keep bolts below it, in the single stem")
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
            bolt = H.BOLTS[b.hw]
            reach = b.s_bark - bolt.in_tree
            if reach < 0:
                w.append(f"Tree {i + 1}: bolt {b.id + 1} reaches {-reach:.0f} mm past the trunk's centre line")
        if t.included_bark and t.fork_z is None:
            w.append(f"Tree {i + 1}: included bark is set but the tree has no fork stems")


def _screw_rating(cp, b):
    t = cp.spec.trees[b.tree]
    bo = H.BOLTS[b.hw]
    return bo.rated_n if t.species in H.SCREW_VERY_HIGH else (bo.rated_low_n or H.SCREW_LOW_N)


def _loads(cp):
    """Vertical load on every support: live load 3.1 kPa (65 psf) plus the
    weight of the deck's timber and steel spread over the deck, and the
    cabin's weight and roof snow spread over the cabin's floor. Each 100 mm
    cell goes along its joist line to the beams under it by the lever rule,
    then along each beam to its supports (bolts, brace tops, cables, posts)
    by the lever rule. Characteristic loads added up, no combination factors:
    a simple estimate for choosing hardware, not an engineering design."""
    spec = cp.spec
    timber = sum(q.volume for k in ("Beams", "Braces", "Joists", "Deck", "Railing", "Stair")
                 for q in cp.parts[k]) * 1e-9 * H.TIMBER_DENSITY
    steel = sum(q.volume for k in ("Bolts", "Brackets", "Cables") for q in cp.parts[k]
                if q.tag[0] not in ("uhmw", "postbase")) * 1e-9 * H.STEEL_DENSITY
    cp.self_weight = (timber + steel) * 9.81
    if cp.cabin:
        wood = sum(q.volume for k in ("Walls", "Sheathing", "Roof") for q in cp.parts[k]) * 1e-9 * H.TIMBER_DENSITY
        cp.cabin_weight = wood * 9.81 + H.ROOFING_LOAD * cp.cabin["roof_area"]
        cp.snow = CB.snow_mu(cp.cabin["pitch"]) * spec.s0 * 1e-3 * cp.cabin["roof_area"] if cp.cabin["slopes"] \
            else 0.0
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
    q_cell = [H.LIVE_LOAD * cell * cell + cp.self_weight / len(cells)] * len(cells)
    if cp.cabin:
        ci = cp.cabin
        inside = [k for k, c in enumerate(cells) if ci["P"][0] <= V.dot(ci["e1"], c) <= ci["P"][1] and
                  ci["J"][0] <= V.dot(ci["e2"], c) <= ci["J"][1]]
        if inside:
            extra = (cp.cabin_weight + cp.snow) / len(inside)
            for k in inside:
                q_cell[k] += extra
        else:
            cp.warnings.append("The cabin stands on no deck")
    if 0.8 * spec.s0 * 1e-3 > H.LIVE_LOAD:
        cp.warnings.append(f"Snow on the open deck (0.8 x S0 = {0.8 * spec.s0:.1f} kN/m2) exceeds the "
                           f"{H.LIVE_LOAD * 1e3:.1f} kN/m2 live load used")
    j = cp.beams[0].n
    beam_load = {bm.id: [] for bm in cp.beams}
    lost = 0
    bwid = H.BEAMS[spec.beam][0]
    for c, q in zip(cells, q_cell):
        hits = []
        for bm in cp.beams:
            den = V.dot(bm.n, j)
            if abs(den) < 0.2:
                continue
            tt = (bm.D + 0.5 * bwid - V.dot(bm.n, c)) / den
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

    def give(key, f):
        if key[0] == "bolt":
            cp.bolts[key[1]].load += f
        else:
            cp.posts[key[1]].load += f

    for bm in cp.beams:
        sup = sorted(bm.supports)
        if not sup:
            if beam_load[bm.id]:
                cp.warnings.append(f"Beam {bm.id + 1} has no support")
            continue
        for uh, f in beam_load[bm.id]:
            if uh <= sup[0][0]:
                give(sup[0][1], f)
            elif uh >= sup[-1][0]:
                give(sup[-1][1], f)
            else:
                for (u0, b0), (u1, b1) in zip(sup, sup[1:]):
                    if u0 <= uh <= u1:
                        fa = (u1 - uh) / (u1 - u0) if u1 > u0 else 0.5
                        give(b0, f * fa)
                        give(b1, f * (1 - fa))
                        break
    nopub = set()
    for b in cp.bolts:
        bolt = H.BOLTS[b.hw]
        if bolt.fail_n:
            sf = bolt.fail_n / b.load if b.load > 0 else math.inf
            if sf < 2:
                cp.warnings.append(f"Bolt {b.id + 1} (tree {b.tree + 1}) carries {b.load / 1000:.1f} kN: "
                                   f"{sf:.1f} times its tested failure load in oak, under 2")
        elif b.hw in H.SCREWS:
            r = _screw_rating(cp, b)
            if b.load > r:
                cp.warnings.append(f"Bolt {b.id + 1} (tree {b.tree + 1}, tree screw) carries {b.load / 1000:.1f} kN, "
                                   f"over the maker's {r / 1000:.1f} kN for {spec.trees[b.tree].species}")
            lever = b.s_plane + H.BEAMS[spec.beam][0] / 2 - b.s_bark
            arm = bolt.rated_lever or H.SCREW_LEVER
            if lever > arm + 1e-6:
                cp.warnings.append(f"Bolt {b.id + 1} ({bolt.name}): the beam's centre is {lever:.0f} mm from the "
                                   f"bark, past the {arm:.0f} mm lever arm its rating is for")
        elif bolt.rated_n:
            if b.load > bolt.rated_n:
                cp.warnings.append(f"Bolt {b.id + 1} carries {b.load / 1000:.1f} kN, over the maker's "
                                   f"{bolt.rated_n / 1000:.1f} kN")
        else:
            nopub.add(bolt.name)
        if b.role == "cable":
            _, mbf = H.CABLES[spec.cable]
            if b.load * H.CABLE_FACTOR > mbf:
                cp.warnings.append(f"Cable on bolt {b.id + 1} carries {b.load / 1000:.1f} kN: the {spec.cable} "
                                   f"breaks at {mbf / 1000:.1f} kN, under the factor of 5 for wire rope")
            tb = H.TURNBUCKLES[spec.turnbuckle][0]
            if b.load > tb:
                cp.warnings.append(f"Turnbuckle on bolt {b.id + 1}: {b.load / 1000:.1f} kN, over the "
                                   f"{spec.turnbuckle}'s permissible {tb / 1000:.1f} kN")
    for name in sorted(nopub):
        cp.warnings.append(f"{name}: no published test load, so the bolts' safety factor is not checked")


def _clashes(cp):
    """A stair, a brace or a post brace that runs into a trunk."""
    for kind in ("Stair", "Braces", "Posts", "Footings", "Cables"):
        for q in cp.parts[kind]:
            hit = None
            for t in cp.trunks:
                c = convex(q.planes + t.planes)
                if c is not None and c.volume > 1.0:
                    hit = t.tag[1]
                    break
            if hit is not None:
                cp.warnings.append(f"The {kind.lower()} run into tree {hit + 1}: move them")
                break


def _notes(cp):
    """Advice that is not a rule break: it goes in the report."""
    spec, n = cp.spec, cp.notes
    trees = spec.trees
    n.append("Padded slings round a trunk are for temporary use only: anything left wrapped round a "
             "trunk can girdle it, so Canopy does not offer them as a permanent attachment")
    for b in cp.bolts:
        if b.role == "cable":
            lever = b.s_plane + H.BEAMS[spec.beam][0] / 2 - b.s_bark
            n.append(f"Bolt {b.id + 1} (tree {b.tree + 1}) holds a cable: at rest the cable hangs plumb, so the "
                     f"TAB is loaded in shear ({b.load / 1000:.1f} kN) and bends over a {lever:.0f} mm lever; as "
                     "the platform sways the cable tilts and adds tension along the bolt (pull-out). Keep the "
                     "cable within 30 degrees of plumb (thetreehouse.shop)")
    for i, t in enumerate(trees):
        if t.attach == "tree screw":
            n.append(f"Tree {i + 1}: a tree screw holds only about a third of its rating sideways and in "
                     "pull-out (thetreehouse.shop); keep loads vertical")
    for q in cp.posts:
        t = trees[q.tree]
        c = t.centre(0.0)
        dist = math.hypot(q.centre[0] - c[0], q.centre[1] - c[1])
        rpa = H.RPA_FACTOR * 2 * t.radius(1500.0)
        if dist < rpa:
            n.append(f"Post {q.id + 1}'s footing is {dist / 1000:.1f} m from tree {q.tree + 1}, inside its root "
                     f"protection radius of {rpa / 1000:.1f} m (12 x stem diameter, BS 5837): dig by hand, "
                     "keep roots over 4 cm (thetreehouse.shop), and ask an arborist")
    if cp.posts:
        n.append(f"Footings {spec.footing_depth:.0f} mm deep (thetreehouse.shop: 50 to 70 cm, 30 to 40 cm "
                 "across); frost depth in Sweden depends on the soil, snow and winter (SMHI): check it locally")
    if cp.travel != spec.travel or spec.auto_travel:
        n.append(f"Floating travel {cp.travel:.0f} mm each way: twice the sway at the bolt height on Bradley's FE "
                 "curve for one 61 ft cottonwood in peak wind (an estimate; lean is not used, no source found)")
    if cp.cabin:
        ci = cp.cabin
        n.append(f"Cabin: {ci['floor_area'] / 1e6:.1f} m2 outside the walls, ridge {ci['ridge_z'] / 1000:.2f} m above "
                 "the ground. In Sweden a lasting structure with a roof that people can stay in is a building even "
                 "on trees (PBL 1 kap. 4 §; Nacka MMD P 6951-16, a 6 m2 tree hut); since 1 December 2025 a "
                 "komplementbyggnad needs no bygglov at up to 30 m2 and a 4.0 m ridge inside a detaljplan (50 m2, "
                 "4.5 m outside), 4.5 m from the boundary unless the neighbours agree: see "
                 "docs/swedish-rules-for-tree-houses.md")
        if ci["ridge_z"] > 4000.0:
            n.append(f"The ridge is {ci['ridge_z'] / 1000:.2f} m above the ground: over the 4.0 m (4.5 m outside a "
                     "detaljplan) of a komplementbyggnad without bygglov, if the cabin counts as a building")
        if any(o for o in ci["slopes"]):
            gaps = [i for i, t in enumerate(trees) if any(q.tag[0] == "trimmer" for q in cp.parts["Roof"])]
            if gaps:
                n.append(f"Trunks through the roof keep {spec.cabin_gap:.0f} mm all round: close the gap with a "
                         "flexible collar that lets the trunk grow and sway")


# ---------------------------------------------------------------- bill of materials

def _len(q, axes):
    return max(q.extent(a) for a in axes)


def bill(cp):
    """Rows: (group, item, count). Timber by section and length (rounded up to
    10 mm), bolts by type, brackets by kind, cable gear, footings, the cabin."""
    spec = cp.spec
    bw, bd = H.BEAMS[spec.beam]
    jt, jd = H.JOISTS[spec.joist]
    rows = {}

    def add(group, item, n=1):
        rows[(group, item)] = rows.get((group, item), 0) + n

    def mm(x):
        return f"{math.ceil(x / 10) * 10:.0f} mm"

    j = cp.beams[0].n
    p = cp.beams[0].u
    plies = 2 if spec.beam.startswith("2 x") else 1
    for q in cp.parts["Beams"]:
        bm = cp.beams[q.tag[1]]
        add("timber", f"beam {bw / plies:.0f} x {bd:.0f}, {mm(q.extent(bm.u))}")
    for q in cp.parts["Braces"]:
        add("timber", f"knee brace {bw:.0f} x {spec.brace_size:.0f}, {mm(_length_diag(q))}")
    for q in cp.parts["Joists"]:
        ax = j if q.tag[0] == "joist" else p
        if q.tag[0] == "rim":
            m = cp.edges[q.tag[1]][0]
            ax = perp(m)
        add("timber", f"{q.tag[0]} {jt:.0f} x {jd:.0f}, {mm(q.extent(ax))}")
    dt, dw = spec.deck_board
    for q in cp.parts["Deck"]:
        add("timber", f"deck board {dt:.0f} x {dw:.0f}, {mm(q.extent(p))}")
    for q in cp.parts["Railing"]:
        k = q.tag[1]
        t = perp(cp.edges[k][0])
        if q.tag[0] == "toprail":
            add("timber", f"top rail 45 x 90, {mm(q.extent(t))}")
        elif q.tag[0] == "post":
            add("timber", f"post 90 x 90, {mm(q.extent(UP))}")
        else:
            add("timber", f"baluster 45 x 45, {mm(q.extent(UP))}")
    for q in cp.parts["Stair"]:
        if q.tag[0] == "riser":
            t = perp(cp.edges[spec.stair_edge % len(cp.edges)][0])
            add("timber", f"stair riser 22 x {q.extent(UP):.0f}, {mm(q.extent(t))}")
        elif q.tag[0] == "stringer":
            add("timber", f"{spec.stair} stringer 45 x {120 if spec.stair == 'ladder' else 235}, "
                          f"{mm(_length_diag(q))}")
        else:
            t = perp(cp.edges[spec.stair_edge % len(cp.edges)][0])
            add("timber", f"{spec.stair} tread 45 x {95 if spec.stair == 'ladder' else spec.stair_going + 30:.0f}, "
                          f"{mm(q.extent(t))}")
    for q in cp.parts["Posts"]:
        if q.tag[0] == "standpost":
            add("timber", f"post {bw:.0f} x {spec.post_size:.0f}, {mm(q.extent(UP))}")
        elif q.tag[0] == "pbrace":
            add("timber", f"post knee brace {bw:.0f} x {spec.brace_size:.0f}, {mm(_length_diag(q))}")
        else:
            add("timber", f"cross brace 45 x 145, {mm(_length_diag(q))}")
    for b in cp.bolts:
        add("hardware", f"{b.hw} {'tree screw' if b.hw in H.SCREWS else 'tree bolt'}"
                        f"{' with eye nut' if b.role == 'cable' else ' with washer and nut'}")
    brk = [b for b in cp.bolts if b.role != "cable"]
    nfl = sum(b.floating for b in brk)
    nlow = sum(b.lower for b in brk)
    if len(brk) - nfl - nlow:
        add("hardware", f"static bracket, {spec.plate:.0f} mm plate", len(brk) - nfl - nlow)
    if nfl:
        add("hardware", f"floating bracket, +/- {cp.travel:.0f} mm along the beam, UHMW lined", nfl)
    if nlow:
        add("hardware", "brace shoe bracket", nlow)
    for q in cp.parts["Cables"]:
        if q.tag[0] == "cable" and q.tag[2] == 1:
            low = next(x for x in cp.parts["Cables"] if x.tag[0] == "cable" and x.tag[1] == q.tag[1] and x.tag[2] == 0)
            add("hardware", f"{spec.cable} with thimbles and grips, {mm(q.extent(UP) + low.extent(UP) + 400)}")
        elif q.tag[0] == "turnbuckle":
            add("hardware", f"turnbuckle {spec.turnbuckle} (DIN 1480)")
        elif q.tag[0] == "fitting" and q.tag[2] == 0:
            add("hardware", "beam fitting: plate with lug, lag screwed")
    if cp.posts:
        add("hardware", "post base with stand-off", len(cp.posts))
        add("concrete", f"pier {spec.pier_diameter:.0f} mm on a 500 x 500 pad, {spec.footing_depth:.0f} mm deep",
            len(cp.posts))
    if cp.cabin:
        ci = cp.cabin
        axes = [ci["e1"], ci["e2"], UP] + [s.S for s in ci["slopes"]]
        names = {"sole": "sole plate 45 x 95", "topplate": "top plate 45 x 95", "corner": "corner post 95 x 95",
                 "stud": "stud 45 x 95", "king": "king stud 45 x 95", "lintel": "lintel 95 x 145",
                 "sill": "window sill 45 x 95", "cripple": "cripple stud 45 x 95", "ridgepost": "ridge post 45 x 95",
                 "rafter": "rafter 45 x 145", "trimmer": "roof trimmer 45 x 145", "ridge": "ridge board 45 x 195",
                 "roofboard": "roof board 22 x 120"}
        sheath = roofing = 0.0
        for k in ("Walls", "Roof", "Sheathing", "Roofing"):
            for q in cp.parts[k]:
                if q.tag[0] == "sheathing":
                    sheath += q.volume / CB.SHEATH
                elif q.tag[0] == "roofing":
                    roofing += q.volume / CB.ROOFING
                else:
                    add("cabin", f"{names[q.tag[0]]}, {mm(_len(q, axes))}")
        add("cabin", f"exterior boarding 22 mm, {sheath / 1e6:.1f} m2")
        if roofing:
            add("cabin", f"roofing, {roofing / 1e6:.1f} m2")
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
             f"own weight {cp.self_weight / 1000:.1f} kN"]
    if cp.cabin:
        lines.append(f"Cabin: {cp.cabin['roof']} roof at {s.roof_pitch:.0f} degrees, weight {cp.cabin_weight / 1000:.1f} "
                     f"kN, roof snow {cp.snow / 1000:.1f} kN (S0 {s.s0} kN/m2, mu {CB.snow_mu(s.roof_pitch):.2f}, "
                     f"{cp.cabin['roof_area'] / 1e6:.1f} m2 in plan)")
    lines += ["", "Trees:"]
    for i, t in enumerate(s.trees):
        extra = ""
        if t.sections:
            extra = f", {len(t.sections)} measured sections"
        if t.fork_z is not None:
            extra += f", forks at {t.fork_z:.0f} mm into {len(t.stems)} stems"
        lines.append(f"  {i + 1}: {t.species}, {t.attach}{extra}")
    lines += ["", "Supports (vertical load: 3.1 kPa live plus own weight, the cabin and its snow; lever rule):"]
    for b in cp.bolts:
        bolt = H.BOLTS[b.hw]
        kind = {"brace": "brace shoe", "cable": "holds a cable"}.get(b.role, "floating" if b.floating else "static")
        sf = f", {bolt.fail_n / b.load:.1f} x under the tested failure load" if bolt.fail_n and b.load else ""
        t = s.trees[b.tree]
        ov = f", oval {t.ovality(b.z):.2f}" if t.sections else ""
        lines.append(f"  bolt {b.id + 1:2d}: tree {b.tree + 1}, {b.hw}, {b.z:.0f} mm up, {kind}, "
                     f"gap {b.s_plane - b.s_bark:.0f} mm{ov}, {b.load / 1000:.2f} kN{sf}")
    for q in cp.posts:
        lines.append(f"  post {q.id + 1:2d}: beside tree {q.tree + 1}, {q.load / 1000:.2f} kN to its footing")
    lines += ["", "Bill of materials:"]
    for g, item, n in cp.bom:
        lines.append(f"  {g:8s} {n:4d} x {item}")
    if cp.notes:
        lines += ["", "Notes:"] + [f"  {w}" for w in cp.notes]
    if cp.warnings:
        lines += ["", "Warnings:"] + [f"  {w}" for w in cp.warnings]
    return "\n".join(lines)


def organic_trees():
    """Two measured trees for the organic preset: an oval oak leaning and
    curving, and a forked beech (no included bark)."""
    oak = Tree(0.0, 0.0, 560, species="oak", sections=(
        Section(0.0, 0, 0, 760, 640, 20),
        Section(600.0, 15, 5, 640, 560, 25),
        Section(1300.0, 40, 10, 600, 520, 30),
        Section(2200.0, 85, 30, 570, 500, 35),
        Section(3200.0, 150, 60, 540, 470, 40),
        Section(4500.0, 260, 110, 500, 440, 45),
        Section(6000.0, 420, 170, 450, 400, 50)))
    beech = Tree(4000.0, 300.0, 520, species="beech", sections=(
        Section(0.0, 0, 0, 680, 680),
        Section(1300.0, -20, 0, 540, 520, 0),
        Section(2600.0, -40, 10, 520, 500, 90),
        Section(3600.0, -50, 15, 560, 470, 90)),
        stems=((Section(3600.0, -50, 120, 330, 330), Section(5200.0, -150, 520, 280, 280),
                Section(6400.0, -260, 850, 240, 240)),
               (Section(3600.0, -50, -90, 300, 300), Section(5200.0, 120, -420, 250, 250),
                Section(6400.0, 260, -700, 210, 210))))
    return (oak, beech)


PRESETS = {
    "Two trees": Spec(),
    "Three trees, triangle deck": Spec(trees=(Tree(0, 0, 500), Tree(3600, 0, 480), Tree(1800, 3118, 520)),
                                       deck_height=2600.0, overhang=300.0, bolt="TAB 6x12", stair_edge=1),
    "Four trees, square deck": Spec(trees=(Tree(0, 0, 480), Tree(3000, 0, 500), Tree(3000, 3000, 500),
                                           Tree(0, 3000, 520)), deck_height=2800.0, overhang=200.0,
                                    end_margin=600.0, stair="stair", stair_edge=1, bolt="TAB 6x12",
                                    joist="45x195"),
    "One tree with knee braces": Spec(trees=(Tree(0, 0, 600, species="beech"),), deck_height=2200.0,
                                      braces=True, overhang=800.0, brace_reach=1000.0, bolt="TAB 6x12"),
    "Two-tree house with a cabin": Spec(trees=(Tree(0, 0, 600), Tree(4400, 0, 600)), deck_height=2400.0,
                                        bolt="TAB 6x12", beam="glulam 115x270", joist="45x195", overhang=700.0,
                                        end_margin=900.0, s0=1.5, cabin=True, cabin_width=2400.0, cabin_depth=2000.0,
                                        roof="gable", roof_pitch=27.0, door_wall=3, trunk_above=4000.0,
                                        stair_edge=0, stair_at=0.15),
    "One tree on posts, round the trunk": Spec(trees=(Tree(0, 0, 550, species="birch", attach="posts"),),
                                               deck_height=2000.0, beam_spread=700.0, overhang=350.0,
                                               post_offset=1000.0, stair_edge=0),
    "Two trees, one on a cable": Spec(trees=(Tree(0, 0, 520), Tree(4200, 0, 500, attach="cable")),
                                      bolt="TAB 6x12", cable="wire rope 10 mm", turnbuckle="M16"),
    "Organic trees, measured": Spec(trees=organic_trees(), deck_height=2400.0, bolt="TAB 6x12",
                                    auto_travel=True, trunk_above=4000.0),
}
