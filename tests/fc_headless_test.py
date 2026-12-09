"""Headless FreeCAD test of the Canopy objects.

Run: flatpak run --command=FreeCADCmd org.freecad.FreeCAD tests/fc_headless_test.py
Log: tests/out/fc_headless_test.txt (success marker CANOPY_HEADLESS_OK).
"""
import os
import sys
import time
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc_util as U  # noqa: E402

log = U.Log("fc_headless_test")
try:
    U.setup_path()
    import FreeCAD as App
    from freecad.canopy import features as F, model as M

    log("FreeCAD", ".".join(App.Version()[:3]))
    doc = App.newDocument("CanopyTest")

    def solids(c):
        return [((p.Kind, i), s) for p in F.parts_of(c) for i, s in enumerate(p.Shape.Solids)]

    def check(name, c):
        doc.recompute()
        bad = [o.Name for o in doc.Objects if "Invalid" in o.State]
        log.check(not bad, f"{name}: recomputed ({bad})")
        sol = solids(c)
        log("counts", {p.Kind: p.Count for p in F.parts_of(c)})
        log.check(all(s.isValid() and s.Volume > 0 for _, s in sol),
                  f"{name}: all {len(sol)} solids valid with positive volume")
        t0 = time.time()
        total, worst, tested = U.interference(sol, log)
        log(f"{name}: interference {total:.4f} mm3, worst {worst}, {tested} pairs ({time.time() - t0:.1f}s)")
        log.check(total < U.TOL_VOLUME, f"{name}: zero interference")
        log(f"{name}: warnings {list(c.Warnings)}")
        log(f"{name}: bolt loads {list(c.BoltLoads)}")
        return sol

    t0 = time.time()
    c = F.make_canopy(doc=doc)
    log(f"built in {time.time() - t0:.1f}s")
    log.check(sorted(p.Kind for p in F.parts_of(c)) == sorted(M.KINDS), f"{len(M.KINDS)} parts")
    sol = check("Two trees", c)
    trunks = {p.Kind: p for p in F.parts_of(c)}["Trees"].Shape.Solids
    raw = sum(q.volume for q in M.build(F.spec_of(c)).parts["Trees"])
    log.check(sum(s.Volume for s in trunks) < raw - 1000, "trunks drilled by their bolts")

    for preset in F.PRESET_NAMES[2:]:
        c.Preset = preset
        check(preset, c)

    # A leaning, tapering pair and the HD bolt.
    c.Preset = "Two trees"
    c.Tree1Lean, c.Tree1LeanDirection, c.Tree1Taper = 6, 30, 25
    c.Tree2Lean, c.Tree2LeanDirection = 4, 200
    check("Two leaning trees", c)

    # Measured trees: the organic preset placed by tape distances and its
    # sections read back from a CSV file.
    c.Preset = "Organic trees, measured"
    doc.recompute()
    from freecad.canopy import survey as SV
    csv_path = os.path.join(U.OUT, "sections.csv")
    SV.write_sections(csv_path, M.organic_trees())
    c.Sections = []
    c.SectionsFile = csv_path
    log.check(len(c.Sections) == 1 + sum(len(t.sections) + sum(len(s) for s in t.stems) for t in M.organic_trees()),
              "sections read from CSV")
    c.TreeDistances = ["1 2 4015"]
    c.Bearing = 85.7
    sol = check("Organic trees, taped", c)
    sp = F.spec_of(c)
    import math
    d = math.dist(sp.trees[0].centre(1300.0)[:2], sp.trees[1].centre(1300.0)[:2])
    log.check(abs(d - 4015) < 1e-6, f"trees placed by the tape: {d:.3f} mm, residual {c.SurveyResidual}")

    # A trunk through a shed roof, on posts.
    c.Preset = "One tree on posts, round the trunk"
    c.Cabin, c.Roof, c.RoofPitch, c.CabinWidth, c.CabinDepth = True, "shed", 15, 2400, 2400
    c.BeamSpread, c.Overhang, c.DoorWall, c.TrunkAbove, c.Tree1Diameter = 750, 500, 3, 4500, 450
    check("One-tree house on posts, shed roof", c)

    # Scanned trunks: does this FreeCAD's mesh give sections (a note, not a feature)?
    import Mesh
    m = Mesh.createCylinder(250.0, 3000.0, True, 1.0, 36)
    m.rotate(0, -math.pi / 2, 0)
    secs = m.crossSections([((0, 0, 1000.0), (0, 0, 1.0))], 1e-3)
    log(f"Mesh.crossSections: {len(secs)} plane(s), {len(secs[0])} polyline(s), "
        f"{len(secs[0][0]) if secs[0] else 0} points")

    path = os.path.join(U.OUT, "canopy_test.FCStd")
    doc.saveAs(path)
    App.closeDocument(doc.Name)
    doc = App.openDocument(path)
    c = [o for o in doc.Objects if F.is_type(o, F.Canopy)][0]
    c.Preset = "Three trees, triangle deck"
    doc.recompute()
    bad = [o.Name for o in doc.Objects if "Invalid" in o.State]
    log.check(not bad and len(F.parts_of(c)) == len(M.KINDS), "saved, reopened and rebuilt")
    log("CANOPY_HEADLESS_OK")
except Exception:
    log("EXCEPTION")
    log(traceback.format_exc())
