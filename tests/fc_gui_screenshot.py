"""GUI check under xvfb: build each preset and save views.

Run under xvfb-run (see run_freecad_tests.sh), never on the desktop.
Log: tests/out/fc_gui_screenshot.txt (success marker CANOPY_GUI_OK).
Images: tests/out/canopy_*.png
"""
import faulthandler
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc_util as U  # noqa: E402

log = U.Log("fc_gui_screenshot")
OUT = U.OUT
_HANG = open(os.path.join(OUT, "fc_gui_hang.txt"), "w")


def arm(what):
    log("step", what)
    faulthandler.dump_traceback_later(180, repeat=True, file=_HANG)


try:
    U.setup_path()
    import FreeCAD as App
    import FreeCADGui as Gui
    import freecad.canopy.init_gui  # noqa: F401
    Gui.activateWorkbench("CanopyWorkbench")
    # Pictures without the navigation cube (this is the throwaway test home).
    App.ParamGet("User parameter:BaseApp/Preferences/View").SetBool("ShowNaviCube", False)
    doc = App.newDocument("CanopyGui")
    from freecad.canopy import features as F
    c = F.make_canopy(doc=doc)
    log("parts", {p.Kind: p.Count for p in F.parts_of(c)})
    log("tree children", [o.Name for o in c.ViewObject.claimChildren()])
except Exception:
    log("EXCEPTION")
    log(traceback.format_exc())


def shoot():
    try:
        from pivy import coin
        mw = Gui.getMainWindow()
        mw.resize(1600, 1000)
        mw.showMaximized()
        for _ in range(5):
            Gui.updateGui()
        view = Gui.ActiveDocument.ActiveView
        view.setCameraType("Perspective")

        def look(name, target, eye):
            arm("look " + name)
            cam = view.getCameraNode()
            cam.position.setValue(coin.SbVec3f(*eye))
            cam.pointAt(coin.SbVec3f(*target), coin.SbVec3f(0, 0, 1))
            for _ in range(3):
                Gui.updateGui()
            # The off-screen render keeps the clipping planes of the last
            # on-screen frame, which cut parts near and far: open them up.
            cam.nearDistance.setValue(50.0)
            cam.farDistance.setValue(200000.0)
            view.saveImage(os.path.join(OUT, name), 1600, 1000, "White")
            log("saved", name)

        def rebuild(**values):
            arm("rebuild " + repr(values))
            for k, v in values.items():
                setattr(c, k, v)
            doc.recompute()
            view.fitAll()
            Gui.updateGui()
            return F.build_cached(F.spec_of(c))[1]

        def centre(cp):
            xs = [p[0] for p in cp.corners]
            ys = [p[1] for p in cp.corners]
            return (sum(xs) / len(xs), sum(ys) / len(ys))

        def overview(name, cp, dist=1.0):
            cx, cy = centre(cp)
            h = cp.spec.deck_height
            look(name, (cx, cy, h * 0.8), (cx + 6400 * dist, cy - 5400 * dist, h + 3000 * dist))

        def bracket(name, cp, b, side=1):
            bw = F.H.BEAMS[cp.spec.beam][0]
            a, u = b.axis, b.along
            t = [b.origin[i] + a[i] * (b.s_plane + bw / 2) for i in range(3)]
            e = [t[i] + a[i] * 650 + u[i] * 520 * side for i in range(3)]
            look(name, tuple(t), (e[0], e[1], t[2] - 260))

        cp = rebuild(Preset="Two trees")
        overview("canopy_two_trees.png", cp)
        fl = next(b for b in cp.bolts if b.floating)
        bracket("canopy_floating_bracket.png", cp, fl)
        st = next(b for b in cp.bolts if not b.floating)
        bracket("canopy_static_bracket.png", cp, st)
        t = cp.spec.trees[0]
        look("canopy_deck_opening.png", (t.x, t.y, cp.spec.deck_height),
             (t.x + 1300, t.y - 1700, cp.spec.deck_height + 2300))
        cx, cy = centre(cp)
        look("canopy_underneath.png", (cx, cy, cp.spec.deck_height - 300), (cx + 2600, cy - 3800, 700))

        cp = rebuild(Preset="Three trees, triangle deck")
        overview("canopy_three_trees.png", cp)
        cx, cy = centre(cp)
        look("canopy_three_trees_below.png", (cx, cy, cp.spec.deck_height - 200), (cx - 1500, cy - 5200, 600))

        cp = rebuild(Preset="Four trees, square deck")
        overview("canopy_four_trees.png", cp)
        k = cp.spec.stair_edge
        (m, d) = cp.edges[k]
        p0, p1 = cp.corners[k], cp.corners[(k + 1) % len(cp.corners)]
        mid = ((p0[0] + p1[0]) / 2 + m[0] * 1500, (p0[1] + p1[1]) / 2 + m[1] * 1500)
        look("canopy_stair.png", (mid[0], mid[1], 1300), (mid[0] + m[0] * 3000 + 2500, mid[1] + m[1] * 3000 - 2500,
                                                         2600))

        cp = rebuild(Preset="One tree with knee braces")
        overview("canopy_one_tree.png", cp, 0.8)
        low = next(b for b in cp.bolts if b.lower)
        t = [low.origin[i] + low.axis[i] * 500 for i in range(3)]
        look("canopy_knee_braces.png", (t[0], t[1], low.z + 500),
             (t[0] + low.axis[0] * 3200, t[1] + low.axis[1] * 3200, low.z + 700))
        parts = {p.Kind: p for p in F.parts_of(c)}

        def show(kind, on):
            parts[kind].ViewObject.Visibility = on

        cp = rebuild(Preset="Two-tree house with a cabin")
        overview("canopy_house.png", cp, 1.15)
        cx, cy = centre(cp)
        look("canopy_house_back.png", (cx, cy, cp.spec.deck_height + 900),
             (cx - 5200, cy + 6400, cp.spec.deck_height + 3200))
        show("Sheathing", False)
        show("Roofing", False)
        look("canopy_house_framing.png", (cx, cy, cp.spec.deck_height + 1100),
             (cx + 3600, cy - 4300, cp.spec.deck_height + 2600))
        show("Roof", False)
        look("canopy_house_walls.png", (cx, cy, cp.spec.deck_height + 900),
             (cx - 3000, cy - 4200, cp.spec.deck_height + 3400))
        for k in ("Sheathing", "Roofing", "Roof"):
            show(k, True)

        cp = rebuild(Preset="One tree on posts, round the trunk")
        overview("canopy_posts.png", cp, 0.9)
        look("canopy_posts_below.png", (0, 0, 900), (2600, -4200, 500))

        cp = rebuild(Preset="Two trees, one on a cable")
        overview("canopy_cable.png", cp)
        b = next(x for x in cp.bolts if x.role == "cable")
        col = b.column
        look("canopy_cable_detail.png", (col[0], col[1], cp.spec.deck_height + 500),
             (col[0] + 900 * b.axis[0] + 1500, col[1] + 2200 * b.axis[1], cp.spec.deck_height + 1300))

        cp = rebuild(Preset="Organic trees, measured")
        overview("canopy_organic.png", cp, 1.1)
        look("canopy_organic_below.png", (2000, 150, cp.spec.deck_height - 300), (2800, -4300, 700))

        cp = rebuild(Preset="One tree on posts, round the trunk", Cabin=True, Roof="shed", RoofPitch=15,
                     CabinWidth=2400, CabinDepth=2400, BeamSpread=750, Overhang=500, DoorWall=3, TrunkAbove=4500,
                     Tree1Diameter=450)
        overview("canopy_roof_trunk.png", cp, 1.0)
        look("canopy_roof_opening.png", (0, 0, cp.spec.deck_height + 2300), (1700, -2300, cp.spec.deck_height + 4300))
        log("CANOPY_GUI_OK")
    except Exception:
        log("EXCEPTION")
        log(traceback.format_exc())
    os._exit(0)


from PySide import QtCore  # noqa: E402

QtCore.QTimer.singleShot(2000, shoot)
