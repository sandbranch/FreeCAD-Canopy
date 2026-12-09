"""Trees as measured in the field: positions from tape distances, and
trunk sections from a CSV file.

Positions: tape the distances between trunks at one height (centre to
centre; a face-to-face tape plus half of each diameter gives that). Tree 1
sits at the origin and tree 2 on the bearing (compass degrees, clockwise
from north = +y; 90 = east = +x), the rest on the left of the line from
tree 1 to tree 2 unless ``mirror`` puts them on its right. With more
distances than the 2n - 3 a plan needs, a least-squares fit (Gauss-Newton)
spreads the tape errors, and the RMS residual tells how well they agree.

Sections CSV: one row per section, with a header row:

    tree,stem,z,dx,dy,d1,d2,angle,sound

tree counts from 1; stem 0 is the main stem, 1, 2, ... are fork stems
(their first row at the fork height); z, dx, dy (offset from the tree's
base point), d1, d2 (d2 empty or 0: round) in mm; angle of d1 in plan,
degrees; sound 1 or 0 (0: decay, a wound or a cavity at that section).
"""

import csv
import math

from . import model as M


def _solve(A, b):
    """Least squares by the normal equations, Gaussian elimination."""
    n = len(A[0])
    N = [[sum(A[k][i] * A[k][j] for k in range(len(A))) for j in range(n)] for i in range(n)]
    r = [sum(A[k][i] * b[k] for k in range(len(A))) for i in range(n)]
    for c in range(n):
        piv = max(range(c, n), key=lambda i: abs(N[i][c]))
        if abs(N[piv][c]) < 1e-12:
            raise ValueError("The distances do not fix the trees: add more")
        N[c], N[piv] = N[piv], N[c]
        r[c], r[piv] = r[piv], r[c]
        for i in range(n):
            if i != c:
                f = N[i][c] / N[c][c]
                N[i] = [x - f * y for x, y in zip(N[i], N[c])]
                r[i] -= f * r[c]
    return [r[i] / N[i][i] for i in range(n)]


def locate(n, distances, bearing=90.0, mirror=False, origin=(0.0, 0.0)):
    """Tree centres [(x, y)] from distances [(i, j, d)] (trees from 0), and
    the RMS residual in mm. Needs at least 2n - 3 distances that fix the plan."""
    dist = {}
    for i, j, d in distances:
        dist.setdefault((min(i, j), max(i, j)), []).append(d)
    if n == 1:
        return [origin], 0.0
    if len(distances) < 2 * n - 3:
        raise ValueError(f"{n} trees need at least {2 * n - 3} distances, {len(distances)} given")

    def d(i, j):
        v = dist.get((min(i, j), max(i, j)))
        return sum(v) / len(v) if v else None

    # A first guess in a local frame: tree 0 at 0, tree 1 on +x.
    pos = [(0.0, 0.0)] * n
    if d(0, 1) is None:
        raise ValueError("The distance from tree 1 to tree 2 is needed")
    pos[1] = (d(0, 1), 0.0)
    side = -1.0 if mirror else 1.0
    for k in range(2, n):
        known = [i for i in range(k) if d(i, k) is not None]
        if len(known) < 2:
            raise ValueError(f"Tree {k + 1} needs distances to two trees placed before it")
        a, b = known[0], known[1]
        (xa, ya), (xb, yb) = pos[a], pos[b]
        L = math.hypot(xb - xa, yb - ya)
        ra, rb = d(a, k), d(b, k)
        t = (ra * ra - rb * rb + L * L) / (2 * L)
        h = math.sqrt(max(ra * ra - t * t, 0.0))
        ux, uy = (xb - xa) / L, (yb - ya) / L
        pos[k] = (xa + t * ux - side * h * uy, ya + t * uy + side * h * ux)
    # Gauss-Newton: unknowns x1, then (x, y) of trees 2 on.
    pairs = [(min(i, j), max(i, j), dd) for i, j, dd in distances]
    for _ in range(30):
        rows, res = [], []
        for i, j, dd in pairs:
            (xi, yi), (xj, yj) = pos[i], pos[j]
            L = math.hypot(xj - xi, yj - yi) or 1e-9
            gx, gy = (xj - xi) / L, (yj - yi) / L
            row = [0.0] * (1 + 2 * (n - 2))

            def put(k, sx, sy):
                if k == 1:
                    row[0] += sx
                elif k >= 2:
                    row[1 + 2 * (k - 2)] += sx
                    row[2 + 2 * (k - 2)] += sy
            put(j, gx, gy)
            put(i, -gx, -gy)
            rows.append(row)
            res.append(dd - L)
        step = _solve(rows, res)
        pos[1] = (pos[1][0] + step[0], 0.0)
        for k in range(2, n):
            pos[k] = (pos[k][0] + step[1 + 2 * (k - 2)], pos[k][1] + step[2 + 2 * (k - 2)])
        if max(abs(x) for x in step) < 1e-9:
            break
    rms = math.sqrt(sum((dd - math.hypot(pos[j][0] - pos[i][0], pos[j][1] - pos[i][1])) ** 2
                        for i, j, dd in pairs) / len(pairs))
    # Into the plan: tree 1 to tree 2 along the bearing.
    th = math.radians(90.0 - bearing)
    c, s = math.cos(th), math.sin(th)
    out = [(origin[0] + c * x - s * y, origin[1] + s * x + c * y) for x, y in pos]
    return out, rms


def place_trees(trees, distances, z=1300.0, bearing=90.0, mirror=False, origin=(0.0, 0.0)):
    """The trees moved so their centres at height z are where the distances
    put them. Returns (trees, rms)."""
    pts, rms = locate(len(trees), distances, bearing, mirror, origin)
    out = []
    for t, (x, y) in zip(trees, pts):
        c = t.centre(z)
        out.append(M.Tree(**{**t.__dict__, "x": t.x + x - c[0], "y": t.y + y - c[1]}))
    return tuple(out), rms


def read_sections(path):
    """{tree index from 0: (sections, stems)} from a CSV file."""
    rows = {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            if not r.get("tree"):
                continue
            t, st = int(r["tree"]) - 1, int(r.get("stem") or 0)
            s = M.Section(float(r["z"]), float(r.get("dx") or 0), float(r.get("dy") or 0), float(r["d1"]),
                          float(r.get("d2") or 0), float(r.get("angle") or 0),
                          str(r.get("sound", "1")).strip() not in ("0", "no", "false", "False"))
            rows.setdefault(t, {}).setdefault(st, []).append(s)
    out = {}
    for t, stems in rows.items():
        main = tuple(sorted(stems.get(0, []), key=lambda s: s.z))
        forks = tuple(tuple(sorted(v, key=lambda s: s.z)) for k, v in sorted(stems.items()) if k)
        out[t] = (main, forks)
    return out


def write_sections(path, trees):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["tree", "stem", "z", "dx", "dy", "d1", "d2", "angle", "sound"])
        for i, t in enumerate(trees):
            for k, stack in enumerate((t.sections,) + tuple(t.stems)):
                for s in stack:
                    w.writerow([i + 1, k, s.z, s.dx, s.dy, s.d1, s.d2, s.angle, 1 if s.sound else 0])


def with_sections(trees, table):
    """The trees with the sections of a read_sections table applied."""
    out = []
    for i, t in enumerate(trees):
        if i in table:
            main, forks = table[i]
            t = M.Tree(**{**t.__dict__, "sections": main, "stems": forks})
        out.append(t)
    return tuple(out)
