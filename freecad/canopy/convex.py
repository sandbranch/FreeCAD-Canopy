"""Convex polyhedra as intersections of half-spaces, exact and pure Python.

Copied from the Dome workbench (freecad/dome/framing.py), where it is
tested against a plane-triple reference on 600 sampled parts.
"""

import math

from . import vec as V

EPS = 1e-6


class Plane:
    """Half-space n . x <= d (n unit)."""

    __slots__ = ("n", "d")

    def __init__(self, n, d):
        self.n, self.d = n, d

    def inside(self, p, eps=EPS):
        return V.dot(self.n, p) <= self.d + eps

    def flipped(self, offset=0.0):
        """The opposite half-space, n . x >= d - offset: its boundary moved
        ``offset`` into the original half-space."""
        return Plane(V.mul(self.n, -1), -self.d + offset)

    def __repr__(self):
        return f"Plane({self.n}, {self.d:.3f})"


def plane_through(p, n):
    """Half-space n . x <= n . p."""
    n = V.unit(n)
    return Plane(n, V.dot(n, p))


class Poly:
    """A convex polyhedron: vertices and faces (index loops, outward CCW)."""

    def __init__(self, verts, faces, planes):
        self.verts, self.faces, self.planes = verts, faces, planes

    @property
    def volume(self):
        c = V.centroid(self.verts)
        vol = 0.0
        for f in self.faces:
            a = self.verts[f[0]]
            for i in range(1, len(f) - 1):
                b, cc = self.verts[f[i]], self.verts[f[i + 1]]
                vol += V.dot(V.sub(a, c), V.cross(V.sub(b, c), V.sub(cc, c))) / 6
        return vol

    def extent(self, u):
        ps = [V.dot(p, u) for p in self.verts]
        return max(ps) - min(ps)


def convex(planes, tag=None):
    """Convex polyhedron from half-spaces; None if empty, flat or unbounded.

    Starts from a large cube and clips it by each half-space in turn, keeping
    for every vertex the set of planes through it (an edge joins two vertices
    that share two planes)."""
    planes = list(planes)
    L = 1e7
    cube = [Plane((1.0, 0.0, 0.0), L), Plane((-1.0, 0.0, 0.0), L), Plane((0.0, 1.0, 0.0), L),
            Plane((0.0, -1.0, 0.0), L), Plane((0.0, 0.0, 1.0), L), Plane((0.0, 0.0, -1.0), L)]
    verts = []
    for sx in (0, 1):
        for sy in (2, 3):
            for sz in (4, 5):
                p = (L if sx == 0 else -L, L if sy == 2 else -L, L if sz == 4 else -L)
                verts.append((p, frozenset((-1 - sx, -1 - sy, -1 - sz))))
    eps = 1e-7
    # A plane given twice would make every pair of vertices on its face share
    # "two" planes and look like an edge: clip by each distinct plane once.
    alias = {}
    for i, pl in enumerate(planes):
        for j in range(i):
            q = planes[j]
            if j not in alias and abs(pl.d - q.d) < 1e-9 * max(1.0, abs(q.d)) + 1e-9 and \
                    abs(pl.n[0] - q.n[0]) + abs(pl.n[1] - q.n[1]) + abs(pl.n[2] - q.n[2]) < 1e-12:
                alias[i] = j
                break
    for i, pl in enumerate(planes):
        if i in alias:
            continue
        n, d = pl.n, pl.d
        vals = [n[0] * p[0] + n[1] * p[1] + n[2] * p[2] - d for p, _ in verts]
        if all(v <= eps for v in vals):
            verts = [(p, S | {i}) if abs(v) <= eps else (p, S) for (p, S), v in zip(verts, vals)]
            continue
        if all(v >= -eps for v in vals):
            return None
        new = []
        for (p, S), v in zip(verts, vals):
            if v <= eps:
                new.append((p, S | {i} if v >= -eps else S))
        m = len(verts)
        for a in range(m):
            va = vals[a]
            if va >= -eps:
                continue
            pa, Sa = verts[a]
            for b in range(m):
                vb = vals[b]
                if vb <= eps:
                    continue
                pb, Sb = verts[b]
                common = Sa & Sb
                if len(common) < 2:
                    continue
                t = va / (va - vb)
                q = (pa[0] + t * (pb[0] - pa[0]), pa[1] + t * (pb[1] - pa[1]), pa[2] + t * (pb[2] - pa[2]))
                # Exactly, from the new plane and two through the edge (the
                # interpolation above loses precision on edges out at the cube).
                cl = sorted(common)
                for x in range(len(cl)):
                    for y in range(x + 1, len(cl)):
                        A = cube[-1 - cl[x]] if cl[x] < 0 else planes[cl[x]]
                        B = cube[-1 - cl[y]] if cl[y] < 0 else planes[cl[y]]
                        r = V.solve3((A.n, B.n, n), (A.d, B.d, d))
                        if r is not None and V.length(V.cross(V.cross(A.n, B.n), n)) > 1e-6 or \
                                (r is not None and abs(V.dot(V.cross(A.n, B.n), n)) > 1e-3):
                            q = r
                            break
                    else:
                        continue
                    break
                new.append((q, common | {i}))
        # Merge duplicates (several edges can meet the plane at one point).
        merged = []
        for p, S in new:
            for k, (q, T) in enumerate(merged):
                if abs(p[0] - q[0]) < 1e-6 and abs(p[1] - q[1]) < 1e-6 and abs(p[2] - q[2]) < 1e-6:
                    merged[k] = (q, T | S)
                    break
            else:
                merged.append((p, S))
        verts = merged
        if len(verts) < 4:
            return None
    if any(min(S) < 0 and any(x < 0 for x in S) for _, S in verts if any(x < 0 for x in S)):
        return None                                   # the cube still bounds it: unbounded
    pts = [p for p, _ in verts]
    sets = [S for _, S in verts]
    faces, used = [], []
    for k, pl in enumerate(planes):
        kk = alias.get(k, k)
        on = [i for i, S in enumerate(sets) if kk in S]
        if len(on) < 3 or set(on) in used:
            continue
        used.append(set(on))
        c = V.centroid([pts[i] for i in on])
        u = V.unit(V.sub(pts[on[0]], c)) if V.length(V.sub(pts[on[0]], c)) > 1e-12 else (1.0, 0.0, 0.0)
        w = V.cross(pl.n, u)
        on.sort(key=lambda i: math.atan2(V.dot(V.sub(pts[i], c), w), V.dot(V.sub(pts[i], c), u)))
        faces.append(on)
    poly = Poly(pts, faces, planes)
    if poly.volume < 1e-3:
        return None
    poly.tag = tag
    return poly


def prism_planes(c, axis, r, n):
    """Side planes of an n-sided prism around the line through c along axis,
    circumradius r (no end planes)."""
    axis = V.unit(axis)
    ref = (1.0, 0.0, 0.0) if abs(axis[0]) < 0.9 else (0.0, 1.0, 0.0)
    e1 = V.unit(V.sub(ref, V.mul(axis, V.dot(ref, axis))))
    e2 = V.cross(axis, e1)
    apo = r * math.cos(math.pi / n)
    out = []
    for k in range(n):
        t = 2 * math.pi * (k + 0.5) / n
        nn = V.add(V.mul(e1, math.cos(t)), V.mul(e2, math.sin(t)))
        out.append(Plane(nn, V.dot(nn, c) + apo))
    return out
