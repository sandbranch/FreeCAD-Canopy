"""Step 2: measured and forked trunks, field survey, the attachment
systems (tree screws, cables, posts) and the cabin."""
import math

import pytest

from freecad.canopy import cabin as CB
from freecad.canopy import convex as C
from freecad.canopy import hardware as H
from freecad.canopy import model as M
from freecad.canopy import survey as S
from freecad.canopy import vec as V
from overlap_util import gap_clashes, overlaps

CABIN_KINDS = ("Walls", "Sheathing", "Roof", "Roofing")


def warn(**kw):
    return " ".join(M.build(M.Spec(**kw)).warnings)


def clean(cp):
    s = cp.spec
    assert overlaps(cp) == []
    assert gap_clashes(cp, ("Beams", "Brackets", "Braces", "Cables", "Posts", "Footings"), s.gap_beam - 1.0) == []
    assert gap_clashes(cp, ("Joists", "Deck"), s.gap_deck - 2.0) == []
    if s.cabin:
        assert gap_clashes(cp, CABIN_KINDS, s.cabin_gap - 2.0) == []


# ---------------------------------------------------------------- measured trunks

def test_two_round_sections_make_the_frustum():
    t = M.Tree(0, 0, 400, taper=0.0)
    ts = M.Tree(0, 0, 400, sections=(M.Section(0.0, 0, 0, 400), M.Section(1000.0, 0, 0, 400)))
    a = C.convex(M.trunk_planes(t, 0.0, 1000.0))
    b = C.convex(M.trunk_pieces(ts, 1000.0)[0])
    assert b.volume == pytest.approx(a.volume, rel=1e-9)


def test_hull_holds_both_sections_and_touches_the_ellipse():
    t = M.Tree(0, 0, sections=(M.Section(0.0, 0, 0, 700, 500, 30), M.Section(1500.0, 120, -60, 520, 380, 75)))
    pcs = M.trunk_pieces(t, 1500.0)
    assert len(pcs) == 1
    for s in t.sections:
        for p in M.section_poly(t, s):
            assert all(V.dot(pl.n, p) <= pl.d + 1e-6 for pl in pcs[0])
        # a point on the ellipse lies inside, the polygon circumscribes it
        th = math.radians(s.angle)
        for k in range(36):
            u = 2 * math.pi * k / 36
            x, y = s.a * math.cos(u), s.b * math.sin(u)
            p = (s.dx + x * math.cos(th) - y * math.sin(th), s.dy + x * math.sin(th) + y * math.cos(th), s.z)
            assert all(V.dot(pl.n, p) <= pl.d + 1e-6 for pl in pcs[0])


def oval_leaning():
    return M.Tree(0, 0, 600, species="oak", sections=(
        M.Section(0.0, 0, 0, 820, 600, 80), M.Section(1200.0, 60, 10, 680, 520, 100),
        M.Section(2400.0, 160, 25, 640, 470, 110), M.Section(3600.0, 300, 40, 600, 430, 120),
        M.Section(5500.0, 520, 60, 520, 400, 130)))


def test_oval_leaning_trunk_is_built_clean():
    cp = M.build(M.Spec(trees=(oval_leaning(), M.Tree(3800, 200, 500)), bolt="TAB 6x12", trunk_above=3000))
    assert cp.warnings == []
    clean(cp)
    # the beams follow the lean: their inner faces differ from a straight trunk's
    straight = M.build(M.Spec(trees=(M.Tree(0, 0, 600), M.Tree(3800, 200, 500)), bolt="TAB 6x12"))
    assert abs(cp.beams[0].D - straight.beams[0].D) > 10


def test_forked_tree_is_built_clean():
    cp = M.build(M.PRESETS["Organic trees, measured"])
    clean(cp)
    beech = cp.spec.trees[1]
    assert beech.fork_z == 3600.0 and len(beech.stems) == 2
    assert len(cp.pieces[1]) == 3 + 2 * 2     # main stem 3 pieces, each stem 2


def test_bolt_near_a_fork_warns():
    _, beech = M.organic_trees()
    low = M.Tree(**{**beech.__dict__, "stems": tuple(tuple(M.Section(s.z - 1500, s.dx, s.dy, s.d1, s.d2)
                                                           for s in st) for st in beech.stems),
                    "sections": beech.sections[:2] + (M.Section(2100.0, -40, 10, 520, 500, 90),),
                    "included_bark": True})
    w = " ".join(M.build(M.Spec(trees=(M.Tree(0, 0, 560), low), bolt="TAB 6x12")).warnings)
    assert "below the fork" in w and "included bark" in w


def test_unsound_section_warns():
    t = M.Tree(3600, 0, 500, sections=(M.Section(0.0, 0, 0, 560), M.Section(1500.0, 0, 0, 520, sound=False),
                                       M.Section(2500.0, 0, 0, 500), M.Section(5500.0, 0, 0, 440)))
    assert "marked unsound" in warn(trees=(M.Tree(0, 0, 500), t))


def test_auto_travel_from_height():
    cp = M.build(M.Spec(auto_travel=True))
    z = cp.bolts[0].z
    assert cp.travel >= 2 * H.sway(z - 60) - 1e-6
    assert H.sway(10 * 304.8) == pytest.approx(0.125 * 304.8)


# ---------------------------------------------------------------- survey

def test_triangulation_recovers_positions():
    truth = [(0.0, 0.0), (4000.0, 0.0), (3100.0, 2900.0), (-300.0, 3300.0)]
    d = [(i, j, math.dist(truth[i], truth[j])) for i in range(4) for j in range(i + 1, 4)]
    pts, rms = S.locate(4, d)
    for p, q in zip(pts, truth):
        assert p == pytest.approx(q, abs=1e-6)
    assert rms < 1e-6
    # bearing 0: tree 2 due north of tree 1
    pts, _ = S.locate(4, d, bearing=0.0)
    assert pts[1] == pytest.approx((0.0, 4000.0), abs=1e-6)


def test_triangulation_spreads_tape_errors():
    truth = [(0.0, 0.0), (4000.0, 0.0), (3100.0, 2900.0), (-300.0, 3300.0)]
    err = [12.0, -8.0, 5.0, -15.0, 9.0, 4.0]
    d = [(i, j, math.dist(truth[i], truth[j]) + e) for (i, j), e in
         zip([(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)], err)]
    pts, rms = S.locate(4, d)
    assert 0.01 < rms < 15.0
    for p, q in zip(pts, truth):
        assert math.dist(p, q) < 40.0
    with pytest.raises(ValueError):
        S.locate(4, d[:3])


def test_place_trees_uses_the_height():
    t = M.Tree(0, 0, 500, lean=5, lean_az=0)
    trees, _ = S.place_trees((t, M.Tree(0, 0, 500)), [(0, 1, 3000.0)], z=2000.0)
    assert math.dist(trees[0].centre(2000.0)[:2], trees[1].centre(2000.0)[:2]) == pytest.approx(3000.0)


def test_sections_csv_round_trip(tmp_path):
    trees = M.organic_trees()
    path = tmp_path / "sections.csv"
    S.write_sections(path, trees)
    table = S.read_sections(path)
    back = S.with_sections(tuple(M.Tree(t.x, t.y, t.dbh) for t in trees), table)
    for a, b in zip(trees, back):
        assert a.sections == b.sections and a.stems == b.stems


# ---------------------------------------------------------------- attachments

def test_tree_screw():
    cp = M.build(M.Spec(trees=(M.Tree(0, 0, 500, attach="tree screw"), M.Tree(3600, 0, 500))))
    assert cp.warnings == []
    clean(cp)
    assert {b.hw for b in cp.bolts if b.tree == 0} == {"GTS Allstar 2.0"}
    assert "rules out poplar" in warn(trees=(M.Tree(0, 0, 500, attach="tree screw", species="poplar"),
                                             M.Tree(3600, 0, 500)))
    assert "35 cm and more" in warn(trees=(M.Tree(0, 0, 330, attach="tree screw"), M.Tree(3600, 0, 500)))
    assert "lever arm" in warn(trees=(M.Tree(0, 0, 500, attach="tree screw"), M.Tree(3600, 0, 500)),
                               beam_spread=40.0)
    # spruce is in the low class: rated 1.5 t
    assert "for spruce" in warn(trees=(M.Tree(0, 0, 500, attach="tree screw", species="spruce"),
                                       M.Tree(6000, 0, 500, attach="tree screw", species="spruce")),
                                end_margin=2500.0)


def test_cable_hangs_through_the_deck_opening():
    cp = M.build(M.PRESETS["Two trees, one on a cable"])
    clean(cp)
    cab = [b for b in cp.bolts if b.role == "cable"]
    assert len(cab) == 2
    for b in cab:
        rods = [q for q in cp.parts["Cables"] if q.tag[0] in ("cable", "turnbuckle") and q.tag[1] == b.id]
        for q in rods:          # plumb: the same plan point top and bottom
            xs = [p[0] for p in q.verts]
            assert (max(xs) + min(xs)) / 2 == pytest.approx(b.column[0], abs=1e-6)
        span = sum(q.extent(M.UP) for q in rods)
        assert span >= 4 * 12 * H.IN
    # the cable carries the beam: its TAB takes the load
    assert all(b.load > 0 for b in cab)
    assert any("pull-out" in n for n in cp.notes)


def test_cable_warnings():
    two = (M.Tree(0, 0, 520), M.Tree(4200, 0, 500, attach="cable"))
    assert "factor of 5" in warn(trees=two, bolt="TAB 6x12", cable="wire rope 6 mm")
    assert "permissible" in warn(trees=two, bolt="TAB 6x12", turnbuckle="M12", cable="wire rope 12 mm",
                                 end_margin=2000.0)
    assert "4 ft" in warn(trees=two, bolt="TAB 6x12", cable_height=900.0, cable="wire rope 10 mm")
    assert "make a bolted tree static" in warn(trees=two, static_tree=1, bolt="TAB 6x12", cable="wire rope 10 mm")
    both = (M.Tree(0, 0, 520, attach="cable"), M.Tree(4200, 0, 500, attach="cable"))
    assert "swings freely" in warn(trees=both, bolt="TAB 6x12", cable="wire rope 10 mm")


def test_posts_round_one_trunk():
    cp = M.build(M.PRESETS["One tree on posts, round the trunk"])
    clean(cp)
    assert cp.bolts == [] and len(cp.posts) == 4
    assert gap_clashes(cp, [k for k in M.KINDS if k != "Trees"], 0.0) == []
    assert len([q for q in cp.parts["Posts"] if q.tag[0] == "xbrace"]) == 2
    assert any(o["tree"] == 0 for o in cp.openings)     # the trunk passes through the deck
    assert any("root protection" in n for n in cp.notes)


def test_posts_with_a_bolted_tree_float_every_bracket():
    cp = M.build(M.Spec(trees=(M.Tree(0, 0, 500), M.Tree(3600, 0, 500, attach="posts"))))
    clean(cp)
    assert all(b.floating for b in cp.bolts) and len(cp.posts) == 4
    assert any("every tree bracket floats" in n for n in cp.notes)


def test_padded_slings_are_only_a_note():
    cp = M.build(M.Spec())
    assert any("Padded slings" in n and "temporary" in n for n in cp.notes)
    assert "sling" not in " ".join(H.ATTACH)


# ---------------------------------------------------------------- cabin

def house_on_posts(**kw):
    base = dict(trees=(M.Tree(0, 0, 450, species="oak", attach="posts"),), deck_height=2000.0, beam_spread=750.0,
                overhang=500.0, cabin=True, cabin_width=2400.0, cabin_depth=2400.0, roof="shed", roof_pitch=15.0,
                door_wall=2, trunk_above=4500.0)
    base.update(kw)
    return M.Spec(**base)


def test_cabin_house_is_clean():
    cp = M.build(M.PRESETS["Two-tree house with a cabin"])
    clean(cp)
    tags = {q.tag[0] for k in CABIN_KINDS for q in cp.parts[k]}
    assert {"sole", "topplate", "corner", "stud", "king", "lintel", "sill", "rafter", "ridge", "roofboard",
            "roofing", "sheathing", "ridgepost"} <= tags
    assert cp.cabin_weight > 0 and cp.snow > 0


def test_trunk_through_a_shed_roof():
    cp = M.build(house_on_posts())
    assert not [w for w in cp.warnings], cp.warnings
    clean(cp)
    assert any(q.tag[0] == "trimmer" for q in cp.parts["Roof"])
    assert any("flexible collar" in n for n in cp.notes)


def test_trunk_through_a_gable_ridge_warns_and_stays_clear():
    cp = M.build(house_on_posts(roof="gable", roof_pitch=25.0))
    assert any("ridge" in w for w in cp.warnings)
    assert overlaps(cp) == []
    assert gap_clashes(cp, CABIN_KINDS, cp.spec.cabin_gap - 2.0) == []


def test_snow_load():
    assert CB.snow_mu(27) == 0.8 and CB.snow_mu(45) == pytest.approx(0.4) and CB.snow_mu(60) == 0.0
    a = M.build(M.PRESETS["Two-tree house with a cabin"])
    b = M.build(M.Spec(**{**a.spec.__dict__, "s0": 3.0}))
    assert b.snow == pytest.approx(2 * a.snow)
    assert b.snow == pytest.approx(0.8 * 3.0e-3 * a.cabin["roof_area"])
    assert sum(x.load for x in b.bolts) - sum(x.load for x in a.bolts) == pytest.approx(a.snow, rel=1e-9)
    assert "Snow on the open deck" in warn(s0=4.5)


def test_cabin_warnings():
    house = M.PRESETS["Two-tree house with a cabin"]
    kw = dict(house.__dict__)
    assert "past the deck edge" in " ".join(M.build(M.Spec(**{**kw, "cabin_depth": 3200.0})).warnings)
    assert "reaches the roof line" in " ".join(M.build(M.Spec(**{**kw, "sill_height": 1500.0})).warnings)
    assert "too short for a" in " ".join(M.build(M.Spec(**{**kw, "door_width": 2200.0})).warnings)
    w = " ".join(M.build(house_on_posts(cabin_shift=1150.0)).warnings)
    assert "within the cabin gap" in w
    cp = M.build(M.Spec(**kw))
    assert any("komplementbyggnad" in n for n in cp.notes)
