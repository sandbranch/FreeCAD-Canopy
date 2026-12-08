import pytest

from freecad.canopy import convex as C
from freecad.canopy import model as M


def test_box_volume():
    q = C.convex(M.slab((1.0, 0.0, 0.0), 0, 2) + M.slab((0.0, 1.0, 0.0), 0, 3) + M.zslab(0, 4))
    assert q.volume == pytest.approx(24.0)
    assert len(q.verts) == 8 and len(q.faces) == 6


def test_empty_and_unbounded():
    assert C.convex(M.zslab(0, 1) + M.slab((1.0, 0.0, 0.0), 2, 1)) is None
    assert C.convex(M.zslab(0, 1)) is None


def test_trunk_frustum_volume():
    t = M.Tree(0, 0, 400, taper=0.0)
    q = C.convex(M.trunk_planes(t, 0.0, 1000.0))
    # a 24-gon circumscribing a 200 mm circle: area 24 r^2 tan(pi/24)
    import math
    assert q.volume == pytest.approx(24 * 200 ** 2 * math.tan(math.pi / 24) * 1000, rel=1e-9)
