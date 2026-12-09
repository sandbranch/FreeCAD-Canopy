import math

import pytest

from freecad.canopy import hardware as H
from freecad.canopy import model as M
from freecad.canopy import vec as V
from overlap_util import gap_clashes, overlaps

NAMES = list(M.PRESETS)


@pytest.fixture(scope="module", params=NAMES)
def built(request):
    return request.param, M.build(M.PRESETS[request.param])


def test_presets_build_without_warnings(built):
    name, cp = built
    assert cp.warnings == [], (name, cp.warnings)
    for k in M.KINDS:
        for q in cp.parts[k]:
            assert q.volume > 0


def test_no_part_overlaps_another(built):
    name, cp = built
    assert overlaps(cp) == [], name


def test_beams_and_brackets_keep_the_growth_gap(built):
    name, cp = built
    g = cp.spec.gap_beam - 1.0      # the frustum's grown faces reach 0.9 % further at the corners
    assert gap_clashes(cp, ("Beams", "Brackets", "Braces"), g) == [], name


def test_deck_keeps_the_deck_gap(built):
    name, cp = built
    g = cp.spec.gap_deck - 2.0
    assert gap_clashes(cp, ("Joists", "Deck"), g) == [], name


def test_nothing_but_bolts_touches_a_trunk(built):
    name, cp = built
    kinds = [k for k in M.KINDS if k not in ("Trees", "Bolts")]
    assert gap_clashes(cp, kinds, 0.0) == [], name


def test_exactly_one_static_tree(built):
    name, cp = built
    brk = [b for b in cp.bolts if b.role == "bracket"]
    static = {b.tree for b in brk if not b.floating}
    if cp.posts:
        assert static == set()          # with posts every bracket floats
        return
    assert static == {cp.spec.static_tree}
    for b in brk:
        assert b.floating == (b.tree != cp.spec.static_tree)


def test_bolts_are_radial_and_horizontal(built):
    name, cp = built
    for b in cp.bolts:
        assert abs(b.axis[2]) < 1e-12
        t = cp.spec.trees[b.tree]
        c = t.centre(b.z)
        assert V.dist(b.origin, c) < 1e-9
        # the perch leaves at least 3 in past the bark, and the bracket keeps the gap
        assert H.BOLTS[cp.spec.bolt].usable >= 3 * H.IN
        assert b.s_plane - b.s_bark >= cp.spec.gap_beam - 1e-6


def test_beams_rest_on_their_brackets(built):
    name, cp = built
    bw, bd = H.BEAMS[cp.spec.beam]
    for b in cp.bolts:
        if b.role != "bracket":
            continue
        top = next(q for q in cp.parts["Brackets"] if q.tag == ("plate", b.id, "top"))
        beam = [q for q in cp.parts["Beams"] if q.tag[1] == b.beam]
        assert max(p[2] for p in top.verts) == pytest.approx(min(p[2] for q in beam for p in q.verts))


def test_loads_add_up(built):
    name, cp = built
    total = sum(b.load for b in cp.bolts) + sum(q.load for q in cp.posts)
    expect = cp.area * H.LIVE_LOAD + cp.self_weight + cp.cabin_weight + cp.snow
    assert total == pytest.approx(expect, rel=1e-9)


def test_railing_gaps_and_height(built):
    name, cp = built
    s = cp.spec
    top = max(p[2] for q in cp.parts["Railing"] for p in q.verts)
    assert top == pytest.approx(s.deck_height + s.rail_height)
    # gaps between balusters and posts along each edge run at most baluster_gap
    for k, (m, d) in enumerate(cp.edges):
        t = M.perp(m)
        spans = sorted((q.extent(t), min(V.dot(t, p) for p in q.verts), max(V.dot(t, p) for p in q.verts))
                       for q in cp.parts["Railing"] if q.tag[0] in ("post", "baluster") and q.tag[1] == k)
        iv = sorted((a, b) for _, a, b in spans)
        for (a0, a1), (b0, b1) in zip(iv, iv[1:]):
            gap = b0 - a1
            if gap > s.stair_width - 1:       # the stair opening
                continue
            assert gap <= s.baluster_gap + 1e-6


def test_stair_rules():
    s = M.PRESETS["Four trees, square deck"]
    cp = M.build(s)
    treads = sorted(max(p[2] for p in q.verts) for q in cp.parts["Stair"] if q.tag[0] == "tread")
    rises = [b - a for a, b in zip([0.0] + treads, treads + [s.deck_height])]
    assert max(rises) <= 197 and max(rises) == pytest.approx(min(rises))
    assert any(q.tag[0] == "riser" for q in cp.parts["Stair"])


def test_one_tree_braces_are_triangles():
    cp = M.build(M.PRESETS["One tree with knee braces"])
    assert len(cp.parts["Braces"]) == 4
    lower = [b for b in cp.bolts if b.lower]
    upper = [b for b in cp.bolts if not b.lower]
    assert len(lower) == 2 and len(upper) == 2
    for b in lower:
        assert b.load > 0
        u = next(x for x in upper if x.beam == b.beam)
        assert u.z - b.z >= 12 * H.IN


def test_rule_warnings():
    def warn(**kw):
        return " ".join(M.build(M.Spec(**kw)).warnings)
    assert "under 254 mm" in warn(trees=(M.Tree(0, 0, 230), M.Tree(3600, 0, 230)))
    assert "under 16 in" in warn(trees=(M.Tree(0, 0, 380), M.Tree(3600, 0, 380)))
    assert "poplar" in warn(trees=(M.Tree(0, 0, 500, species="poplar"), M.Tree(3600, 0, 500)))
    assert "a guard is needed" in warn(railing=False)
    assert "under 2" in warn(bolt="TAB 1x9", trees=(M.Tree(0, 0, 500), M.Tree(6000, 0, 500)))
    assert "no published test load" in warn(bolt="TAB 6x12 HD")
    assert "perch is too short" in warn(beam="glulam 115x270", gap_beam=120.0)
    assert "under 30 cm" not in warn()
    one = M.build(M.Spec(trees=(M.Tree(0, 0, 280),), braces=True, overhang=800)).warnings
    assert any("300 mm" in w for w in one)


def test_lean_and_taper_keep_the_gap():
    s = M.Spec(trees=(M.Tree(0, 0, 520, taper=25, lean=6, lean_az=30),
                      M.Tree(3600, 0, 480, taper=15, lean=4, lean_az=200)))
    cp = M.build(s)
    assert overlaps(cp) == []
    assert gap_clashes(cp, ("Beams", "Brackets"), s.gap_beam - 1.0) == []
    assert gap_clashes(cp, ("Joists", "Deck"), s.gap_deck - 2.0) == []


def test_floating_brackets_slide_along_the_beam():
    cp = M.build(M.PRESETS["Two trees"])
    s = cp.spec
    for b in cp.bolts:
        top = next(q for q in cp.parts["Brackets"] if q.tag == ("plate", b.id, "top"))
        width = top.extent(b.along)
        perch = H.BOLTS[s.bolt].perch_d
        expect = perch + 2 * 1.0 + (2 * s.travel if b.floating else 0)
        assert width == pytest.approx(expect)


def test_bill_of_materials():
    cp = M.build(M.PRESETS["Two trees"])
    rows = {item: n for g, item, n in cp.bom}
    assert rows["TAB 3x9 tree bolt with washer and nut"] == 4
    assert rows["floating bracket, +/- 50 mm along the beam, UHMW lined"] == 2
    assert sum(n for g, item, n in cp.bom if item.startswith("beam")) == 4
    text = M.report(cp)
    assert "Bill of materials" in text and "kN" in text
