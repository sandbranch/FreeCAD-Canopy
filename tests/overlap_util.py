"""Exact overlap of convex parts in pure Python (shared by the tests)."""
from freecad.canopy import convex as C
from freecad.canopy import model as M


def boxes(parts):
    out = []
    for p in parts:
        xs, ys, zs = zip(*p.verts)
        out.append((min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))
    return out


def overlaps(cp, tol=1e-3):
    """Every pair of parts that overlaps by more than tol mm3, except the
    pairs model.allowed lets through (bolts in their own trunk, nuts on their
    own perch)."""
    parts = [q for k in M.KINDS for q in cp.parts[k]]
    bolt_tree = {b.id: b.tree for b in cp.bolts}
    bx = boxes(parts)
    order = sorted(range(len(parts)), key=lambda i: bx[i][0])
    bad = []
    for ii, i in enumerate(order):
        bi = bx[i]
        for j in order[ii + 1:]:
            bj = bx[j]
            if bj[0] >= bi[1]:
                break
            if bi[3] <= bj[2] or bj[3] <= bi[2] or bi[5] <= bj[4] or bj[5] <= bi[4]:
                continue
            if M.allowed(parts[i].tag, parts[j].tag, bolt_tree):
                continue
            c = C.convex(parts[i].planes + parts[j].planes)
            if c is not None and c.volume > tol:
                bad.append((round(c.volume, 3), parts[i].tag, parts[j].tag))
    return bad


def gap_clashes(cp, kinds, grow, tol=1e-3):
    """Parts of the given kinds that come within ``grow`` of a trunk."""
    bad = []
    top = cp.spec.deck_height + cp.spec.trunk_above
    for i, t in enumerate(cp.spec.trees):
        for tp in M.trunk_pieces(t, top, grow):
            for k in kinds:
                for q in cp.parts[k]:
                    c = C.convex(tp + q.planes)
                    if c is not None and c.volume > tol:
                        bad.append((i, q.tag, round(c.volume, 3)))
    return bad
