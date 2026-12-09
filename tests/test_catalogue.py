"""Every bolt and tree screw in the hardware catalogue builds a clean
two-tree platform: no overlaps, the growth gaps kept, the bracket past a
collar that stands out of the bark."""
import pytest

from freecad.canopy import hardware as H, model as M
from test_step2 import clean

BOLTS = [k for k in H.BOLTS if k not in H.SCREWS and k not in H.OLD_NAMES and k != "GTS (metric)"]


@pytest.mark.parametrize("name", BOLTS)
def test_bolt_builds_clean(name):
    bo = H.BOLTS[name]
    cp = M.build(M.Spec(trees=(M.Tree(0, 0, 600), M.Tree(3600, 0, 600)), bolt=name))
    clean(cp)
    assert not [w for w in cp.warnings if "past the trunk's centre" in w or "collar stands" in w], cp.warnings
    for b in cp.bolts:
        if b.role != "cable":
            # The beam's inner face is past the collar's face.
            assert b.s_plane >= b.s_bark + bo.proud + 10.0 - 1e-6


@pytest.mark.parametrize("name", H.SCREWS)
def test_screw_builds_clean(name):
    cp = M.build(M.Spec(trees=(M.Tree(0, 0, 600, attach="tree screw", species="oak"), M.Tree(3600, 0, 600)),
                        screw=name))
    clean(cp)
    assert {b.hw for b in cp.bolts if b.tree == 0} == {name}


def test_screw_ratings_are_per_model():
    """Friend 2.0: 700 kg softwood, 1,700 kg hardwood, at a 6 cm lever arm."""
    f = H.BOLTS["GTS Friend 2.0"]
    assert (round(f.rated_low_n / H.KG), round(f.rated_n / H.KG), f.rated_lever) == (700, 1700, 60.0)
    w = " ".join(M.build(M.Spec(trees=(M.Tree(0, 0, 600, attach="tree screw"), M.Tree(3600, 0, 600)),
                                screw="GTS Friend 2.0")).warnings)
    assert "60 mm lever arm" in w


def test_makers_anatomy():
    """Treehouse Supplies 6x12: collar 6 in sunk 3 in, 2 in stem, 4 in thread: about 9 in in the tree."""
    b = H.BOLTS["TAB 6x12"]
    assert abs(b.proud - 3 * H.IN) < 1e-9 and abs(b.in_tree - 9 * H.IN) < 1e-9
