"""Document objects: one Canopy holding every value, and one CanopyPart per
kind of part (Trees, Bolts, Brackets, Beams, Braces, Joists, Deck, Railing,
Stair, Cables, Posts, Footings, Walls, Sheathing, Roof, Roofing). The
geometry comes from ``model.py``; measured trees from ``survey.py``."""

import csv
import io

from collections import OrderedDict

import FreeCAD as App
import Part

from . import cabin as CB
from . import hardware as H
from . import model as M
from . import survey as SV

_CACHE = OrderedDict()
MAX_TREES = 4
PRESET_NAMES = ["Custom"] + list(M.PRESETS)
DEFAULT = "Two trees"


def is_type(obj, cls):
    return getattr(obj, "Proxy", None) is not None and type(obj.Proxy).__name__ == cls.__name__


def _restoring(obj):
    return "Restore" in getattr(obj, "State", [])


def _v(q):
    return float(q.Value) if hasattr(q, "Value") else float(q)


# Spec field -> (property, type, group, doc); lengths in mm, angles in degrees.
SCALARS = [
    ("deck_height", "DeckHeight", "App::PropertyLength", "Deck", "Ground to the top of the deck boards"),
    ("overhang", "Overhang", "App::PropertyLength", "Deck", "Deck edge past a beam's outer face"),
    ("end_margin", "EndMargin", "App::PropertyLength", "Deck",
     "Two or four trees: deck past the tree line at the ends without beams"),
    ("corner_cut", "CornerCut", "App::PropertyLength", "Deck",
     "Three trees: deck corners cut this far past each tree centre (0 = sharp corners)"),
    ("rotation", "Rotation", "App::PropertyAngle", "Deck", "One tree: the beams' direction in plan"),
    ("joist_spacing", "JoistSpacing", "App::PropertyLength", "Deck", "Joist centres (400 or 600)"),
    ("deck_gap", "BoardGap", "App::PropertyLength", "Deck", "Between deck boards"),
    ("gap_beam", "GrowthGap", "App::PropertyLength", "Trees",
     "Trunk to beams and brackets, all round (Nelson: 2 in)"),
    ("gap_deck", "DeckGap", "App::PropertyLength", "Trees",
     "Deck and joists clear of a trunk by this much (Nelson: 6 to 9 in round a trunk through a deck)"),
    ("trunk_above", "TrunkAbove", "App::PropertyLength", "Trees", "Trunk drawn this far above the deck"),
    ("travel", "Travel", "App::PropertyLength", "Brackets",
     "Floating brackets: slide each way along the beam. No published figure exists; 50 mm is an "
     "assumption (trunks low down move an inch or two)"),
    ("plate", "PlateThickness", "App::PropertyLength", "Brackets", "Bracket steel (3/8 in is 9.5 mm)"),
    ("brace_angle", "BraceAngle", "App::PropertyAngle", "Braces", "From horizontal: 45 best, 30 to 60"),
    ("brace_reach", "BraceReach", "App::PropertyLength", "Braces", "Along the beam from the bolt"),
    ("brace_size", "BraceSize", "App::PropertyLength", "Braces", "Brace depth (its width is the beam's)"),
    ("rail_height", "RailHeight", "App::PropertyLength", "Railing", "Above the deck (Sweden: 1.1 m)"),
    ("baluster_gap", "BalusterGap", "App::PropertyLength", "Railing",
     "Most clear gap (BFS 2024:9: 100 mm where young children may be)"),
    ("post_spacing", "PostSpacing", "App::PropertyLength", "Railing", "Most clear span between posts"),
    ("stair_at", "StairAt", "App::PropertyFloat", "Stair", "Along its deck edge, 0 to 1"),
    ("stair_width", "StairWidth", "App::PropertyLength", "Stair", "Outside the stringers"),
    ("ladder_pitch", "LadderPitch", "App::PropertyAngle", "Stair", "Ladder: from horizontal"),
    ("stair_rise", "StairRise", "App::PropertyLength", "Stair", "Most rise per step (IRC: 197 mm)"),
    ("stair_going", "StairGoing", "App::PropertyLength", "Stair", "Stair: going per step (IRC: 254 mm at least)"),
]
NEW_SCALARS = [
    ("beam_spread", "BeamSpread", "Deck", "App::PropertyLength", ""),
    ("fork_clear", "ForkClearance", "Trees", "App::PropertyFloat", ""),
    ("cable_height", "CableHeight", "Cables", "App::PropertyLength", ""),
    ("cable_sway", "CableSway", "Cables", "App::PropertyLength", ""),
    ("post_size", "PostSize", "Posts", "App::PropertyLength", ""),
    ("post_offset", "PostOffset", "Posts", "App::PropertyLength", ""),
    ("post_brace_reach", "PostBraceReach", "Posts", "App::PropertyLength", ""),
    ("footing_depth", "FootingDepth", "Posts", "App::PropertyLength", ""),
    ("pier_diameter", "PierDiameter", "Posts", "App::PropertyLength", ""),
    ("pier_height", "PierHeight", "Posts", "App::PropertyLength", ""),
    ("standoff", "StandOff", "Posts", "App::PropertyLength", ""),
    ("cabin_width", "CabinWidth", "Cabin", "App::PropertyLength", ""),
    ("cabin_depth", "CabinDepth", "Cabin", "App::PropertyLength", ""),
    ("cabin_shift", "CabinShift", "Cabin", "App::PropertyDistance", ""),
    ("cabin_shift_across", "CabinShiftAcross", "Cabin", "App::PropertyDistance", ""),
    ("wall_height", "WallHeight", "Cabin", "App::PropertyLength", ""),
    ("roof_pitch", "RoofPitch", "Cabin", "App::PropertyAngle", ""),
    ("eave", "Eave", "Cabin", "App::PropertyLength", ""),
    ("gable_overhang", "GableOverhang", "Cabin", "App::PropertyLength", ""),
    ("door_at", "DoorAt", "Cabin", "App::PropertyFloat", ""),
    ("door_width", "DoorWidth", "Cabin", "App::PropertyLength", ""),
    ("door_height", "DoorHeight", "Cabin", "App::PropertyLength", ""),
    ("window_width", "WindowWidth", "Cabin", "App::PropertyLength", ""),
    ("window_height", "WindowHeight", "Cabin", "App::PropertyLength", ""),
    ("sill_height", "SillHeight", "Cabin", "App::PropertyLength", ""),
    ("cabin_gap", "CabinGap", "Cabin", "App::PropertyLength", ""),
    ("s0", "GroundSnow", "Cabin", "App::PropertyFloat", ""),
]
_DOCS = {
    "BeamSpread": "Beams this much further from the trunks than the growth gap (posts: room round the trunk)",
    "ForkClearance": "Bolts at least this many stem diameters below a fork (an assumption: no published figure)",
    "CableHeight": "Cable trees: beam top to the TAB that holds the cable (4 ft of cable or more)",
    "CableSway": "Cable trees: the deck opening reaches this far past the cable all round",
    "PostSize": "Posts: along the beam (across it a post is as wide as the beam)",
    "PostOffset": "Posts: along the beam from the tree, each way",
    "PostBraceReach": "Posts: knee brace along the beam from the post",
    "FootingDepth": "Posts: pier bottom below the ground (thetreehouse.shop: 50 to 70 cm; check frost depth)",
    "PierDiameter": "Posts: concrete pier (thetreehouse.shop: 30 to 40 cm)",
    "PierHeight": "Posts: pier top above the ground",
    "StandOff": "Posts: post base stand-off",
    "CabinWidth": "Along the first beam", "CabinDepth": "Across the first beam",
    "CabinShift": "Along the first beam from the deck's centre", "CabinShiftAcross": "Across it",
    "WallHeight": "Deck top to the top plate at the low eave",
    "RoofPitch": "Snow: mu 0.8 up to 30 degrees, falling to 0 at 60", "Eave": "Rafters past the eave walls",
    "GableOverhang": "Roof boards past the gable walls", "DoorAt": "Along its wall, 0 to 1",
    "DoorWidth": "", "DoorHeight": "", "WindowWidth": "", "WindowHeight": "", "SillHeight": "Above the deck",
    "CabinGap": "Round a trunk through the roof or the cabin (growth and sway; close it with a flexible collar)",
    "GroundSnow": "S0, kN/m2, from Boverket's map (Stockholm 1.5, Umea 3.0)",
}
SCALARS += [(f, prop, t, g, _DOCS[prop]) for f, prop, g, t, _ in NEW_SCALARS]
FLAGS = [
    ("braces", "Braces", "Braces", "Knee braces from a lower bolt on the static tree, each way the beam reaches"),
    ("railing", "Railing", "Railing", "Posts, balusters and a top rail round the deck"),
    ("risers", "Risers", "Stair", "Stair: closed risers (BFS 2024:9: openings at most 100 mm)"),
    ("auto_travel", "AutoTravel", "Brackets",
     "Floating travel from the bolt height: twice the sway on Bradley's FE curve (one tree, an estimate)"),
    ("cabin", "Cabin", "Cabin", "A cabin on the deck: wall framing, sheathing, a roof"),
    ("windows", "Windows", "Cabin", "A window in each wall without the door"),
]
ENUMS = [("bolt", "Bolt", "Brackets", "Tree attachment bolt (sizes and test loads: see README)",
          [k for k in H.BOLTS if k not in H.SCREWS and k not in H.OLD_NAMES]),
         ("screw", "Screw", "Brackets", "Trees on tree screws: the screw", list(H.SCREWS)),
         ("beam", "Beam", "Deck", "Main beams, doubled or solid", list(H.BEAMS)),
         ("joist", "Joist", "Deck", "Joists and rim", list(H.JOISTS)),
         ("stair", "Stair", "Stair", "Ladder, stair or none", list(M.STAIRS)),
         ("cable", "Cable", "Cables", "Wire rope (6x19, grade 1770; breaking force from the maker)",
          list(H.CABLES)),
         ("turnbuckle", "Turnbuckle", "Cables", "DIN 1480 turnbuckle", list(H.TURNBUCKLES)),
         ("roof", "Roof", "Cabin", "Gable (ridge along the first beam), shed (low over wall 1) or none",
          list(CB.ROOFS))]
TREE_PROPS = [("x", "X", "App::PropertyDistance", "Base centre, x"),
              ("y", "Y", "App::PropertyDistance", "Base centre, y"),
              ("dbh", "Diameter", "App::PropertyLength", "Diameter at breast height (1.3 m)"),
              ("taper", "Taper", "App::PropertyFloat", "Diameter lost per metre of height, mm"),
              ("lean", "Lean", "App::PropertyAngle", "From vertical"),
              ("lean_az", "LeanDirection", "App::PropertyAngle", "Direction of the lean in plan")]
SECTION_HEADER = "tree,stem,z,dx,dy,d1,d2,angle,sound"


def sections_rows(trees):
    """Measured sections as CSV lines (header first), as survey.write_sections."""
    out = [SECTION_HEADER]
    for i, t in enumerate(trees):
        for k, stack in enumerate((t.sections,) + tuple(t.stems)):
            for s in stack:
                out.append(f"{i + 1},{k},{s.z:g},{s.dx:g},{s.dy:g},{s.d1:g},{s.d2:g},{s.angle:g},{1 if s.sound else 0}")
    return out if len(out) > 1 else []


def parse_sections(rows):
    """{tree: (sections, stems)} from CSV lines."""
    if not rows:
        return {}
    text = "\n".join(rows if rows[0].startswith("tree") else [SECTION_HEADER] + list(rows))
    import tempfile
    with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as f:
        f.write(text)
        path = f.name
    try:
        return SV.read_sections(path)
    finally:
        import os
        os.unlink(path)


def parse_distances(rows):
    """[(i, j, d)] from lines "1 2 3600" (trees from 1, mm, centre to centre)."""
    out = []
    for r in rows:
        f = r.replace(",", " ").split()
        if len(f) >= 3:
            out.append((int(f[0]) - 1, int(f[1]) - 1, float(f[2])))
    return out


def _spec_values(spec):
    """Spec -> {property: value}."""
    out = {prop: getattr(spec, f) for f, prop, *_ in SCALARS}
    out.update({prop: getattr(spec, f) for f, prop, *_ in FLAGS})
    out.update({prop: getattr(spec, f) for f, prop, *_ in ENUMS})
    out.update(TreeCount=len(spec.trees), StaticTree=spec.static_tree + 1, StairEdge=spec.stair_edge + 1,
               DoorWall=spec.door_wall + 1, DeckBoardThickness=spec.deck_board[0],
               DeckBoardWidth=spec.deck_board[1], Sections=sections_rows(spec.trees), TreeDistances=[])
    for i in range(MAX_TREES):
        t = spec.trees[i] if i < len(spec.trees) else M.Tree(x=1500.0 * i, y=0.0)
        for f, prop, *_ in TREE_PROPS:
            out[f"Tree{i + 1}{prop}"] = getattr(t, f)
        out[f"Tree{i + 1}Species"] = t.species
        out[f"Tree{i + 1}Attachment"] = t.attach
        out[f"Tree{i + 1}IncludedBark"] = t.included_bark
    return out


class Canopy:
    def __init__(self, obj):
        obj.Proxy = self
        self.setup(obj)

    def setup(self, obj):
        def add(t, name, group, doc, value=None):
            if name not in obj.PropertiesList:
                obj.addProperty(t, name, group, doc)
                if value is not None:
                    setattr(obj, name, value)

        def enum(name, group, doc, values, value):
            if name not in obj.PropertiesList:
                obj.addProperty("App::PropertyEnumeration", name, group, doc)
                setattr(obj, name, list(values))
                setattr(obj, name, value)

        vals = _spec_values(M.PRESETS[DEFAULT])
        self._setting = True
        enum("Preset", "Canopy", "Set the main values at once", PRESET_NAMES, "Custom")
        add("App::PropertyInteger", "TreeCount", "Trees", "One to four trees (three or four: counter-clockwise)",
            vals["TreeCount"])
        add("App::PropertyInteger", "StaticTree", "Trees",
            "The tree whose brackets are fixed; the others float", vals["StaticTree"])
        for i in range(1, MAX_TREES + 1):
            g = f"Tree {i}"
            for f, prop, t, doc in TREE_PROPS:
                add(t, f"Tree{i}{prop}", g, doc, vals[f"Tree{i}{prop}"])
            enum(f"Tree{i}Species", g, "Warns on poplar, willow, ash, elm and spruce", H.SPECIES,
                 vals[f"Tree{i}Species"])
            enum(f"Tree{i}Attachment", g, "Tree bolt (TAB), tree screw (GTS type), a cable from a TAB above, "
                 "or posts beside the tree (no tree contact)", H.ATTACH, vals[f"Tree{i}Attachment"])
            add("App::PropertyBool", f"Tree{i}IncludedBark", g, "The fork has included bark (a weak union)",
                vals[f"Tree{i}IncludedBark"])
        for f, prop, g, doc, values in ENUMS:
            enum(prop, g, doc, values, vals[prop])
        add("App::PropertyLength", "DeckBoardThickness", "Deck", "", vals["DeckBoardThickness"])
        add("App::PropertyLength", "DeckBoardWidth", "Deck", "", vals["DeckBoardWidth"])
        add("App::PropertyInteger", "DoorWall", "Cabin", "Wall with the door, 1 to 4 counter-clockwise from the "
            "wall facing away from the second beam", vals["DoorWall"])
        add("App::PropertyStringList", "Sections", "Survey",
            "Measured trunk sections, CSV lines: " + SECTION_HEADER + " (stem 0 main, 1, 2 fork stems)",
            vals["Sections"])
        add("App::PropertyFile", "SectionsFile", "Survey", "Read sections from this CSV into Sections")
        add("App::PropertyStringList", "TreeDistances", "Survey",
            "Tape distances centre to centre at SurveyHeight, lines 'i j mm'; enough of them place the trees",
            vals["TreeDistances"])
        add("App::PropertyLength", "SurveyHeight", "Survey", "Height the distances were taped at", 1300.0)
        add("App::PropertyAngle", "Bearing", "Survey", "Compass bearing from tree 1 to tree 2 (90 = +x)", 90.0)
        add("App::PropertyBool", "SurveyMirror", "Survey", "Trees 3 and 4 lie right of tree 1 to tree 2", False)
        add("App::PropertyFloat", "SurveyResidual", "Report", "RMS misfit of the tape distances, mm")
        add("App::PropertyInteger", "StairEdge", "Stair", "Deck edge the stair comes up at (1, 2, ...)",
            vals["StairEdge"])
        for f, prop, t, g, doc in SCALARS:
            add(t, prop, g, doc, vals[prop])
        for f, prop, g, doc in FLAGS:
            add("App::PropertyBool", prop, g, doc, vals[prop])
        add("App::PropertyArea", "DeckArea", "Report", "")
        add("App::PropertyFloat", "OwnWeight", "Report", "kN, timber and steel")
        add("App::PropertyStringList", "BoltLoads", "Report", "Vertical load per bolt")
        add("App::PropertyStringList", "Warnings", "Report", "")
        add("App::PropertyStringList", "Notes", "Report", "")
        for name in ("DeckArea", "OwnWeight", "BoltLoads", "Warnings", "Notes", "SurveyResidual"):
            obj.setEditorMode(name, 1)
        self._setting = False

    def onDocumentRestored(self, obj):
        self.setup(obj)
        # Documents from before the hardware catalogue: widen the Bolt and
        # Screw lists and rename the old tree screw.
        for _, prop, _, _, values in ENUMS:
            if prop in ("Bolt", "Screw") and prop in obj.PropertiesList:
                cur = str(getattr(obj, prop))
                cur = H.OLD_NAMES.get(cur, cur)
                if list(obj.getEnumerationsOfProperty(prop)) != list(values):
                    setattr(obj, prop, list(values))
                setattr(obj, prop, cur if cur in values else values[0])

    def onChanged(self, obj, prop):
        if _restoring(obj) or "Warnings" not in obj.PropertiesList or getattr(self, "_setting", False):
            return
        if prop == "SectionsFile" and obj.SectionsFile:
            with open(obj.SectionsFile) as f:
                obj.Sections = [ln.strip() for ln in f if ln.strip()]
            return
        if prop == "Preset" and obj.Preset in M.PRESETS:
            self._setting = True
            try:
                for k, v in _spec_values(M.PRESETS[obj.Preset]).items():
                    setattr(obj, k, v)
            finally:
                self._setting = False

    def execute(self, obj):
        cp = build_cached(spec_of(obj))[1]
        obj.DeckArea = cp.area
        obj.OwnWeight = round(cp.self_weight / 1000, 2)
        obj.BoltLoads = [f"{b.id + 1}: tree {b.tree + 1}, {b.load / 1000:.2f} kN" for b in cp.bolts] + \
            [f"post {q.id + 1}: tree {q.tree + 1}, {q.load / 1000:.2f} kN" for q in cp.posts]
        obj.Warnings = cp.warnings
        obj.Notes = cp.notes
        obj.SurveyResidual = round(getattr(cp, "survey_rms", 0.0), 2)
        # The deck outline, as the object's own (hidden) shape.
        pts = [App.Vector(c[0], c[1], cp.spec.deck_height) for c in cp.corners]
        obj.Shape = Part.makePolygon(pts + [pts[0]])


def spec_of(obj):
    n = min(max(int(obj.TreeCount), 1), MAX_TREES)
    trees = []
    for i in range(1, n + 1):
        kw = {f: _v(getattr(obj, f"Tree{i}{prop}")) for f, prop, *_ in TREE_PROPS}
        trees.append(M.Tree(species=str(getattr(obj, f"Tree{i}Species")), attach=str(obj.getPropertyByName(
            f"Tree{i}Attachment")), included_bark=bool(getattr(obj, f"Tree{i}IncludedBark")), **kw))
    trees = SV.with_sections(tuple(trees), parse_sections(list(obj.Sections)))
    rms = 0.0
    dist = parse_distances(list(obj.TreeDistances))
    if dist and n > 1:
        trees, rms = SV.place_trees(trees, dist, _v(obj.SurveyHeight), _v(obj.Bearing), bool(obj.SurveyMirror),
                                    (trees[0].x, trees[0].y))
    kw = {f: _v(getattr(obj, prop)) for f, prop, *_ in SCALARS}
    kw.update({f: bool(getattr(obj, prop)) for f, prop, *_ in FLAGS})
    kw.update({f: str(getattr(obj, prop)) for f, prop, *_ in ENUMS})
    spec = M.Spec(trees=tuple(trees), static_tree=min(max(int(obj.StaticTree), 1), n) - 1,
                  stair_edge=max(int(obj.StairEdge), 1) - 1, door_wall=max(int(obj.DoorWall), 1) - 1,
                  deck_board=(_v(obj.DeckBoardThickness), _v(obj.DeckBoardWidth)), **kw)
    spec.survey_rms = rms
    return spec


def build_cached(spec):
    """({kind: [solid]}, canopy), cached by the spec's values."""
    key = spec.key()
    if key in _CACHE:
        _CACHE.move_to_end(key)
        return _CACHE[key]
    cp = M.build(spec)
    cp.survey_rms = getattr(spec, "survey_rms", 0.0)
    shapes = solids_of(cp)
    _CACHE[key] = (shapes, cp)
    while len(_CACHE) > 8:
        _CACHE.popitem(last=False)
    return shapes, cp


def poly_solid(p):
    faces = []
    for loop in p.faces:
        pts = [App.Vector(*p.verts[i]) for i in loop]
        faces.append(Part.Face(Part.makePolygon(pts + [pts[0]])))
    s = Part.Solid(Part.Shell(faces))
    if s.Volume < 0:
        s.reverse()
    return s


def solids_of(cp):
    """Every part as an OCCT solid. Each trunk is drilled by its own bolts,
    each nut and washer by its own perch, so no two solids overlap."""
    shapes = {k: [poly_solid(q) for q in cp.parts[k]] for k in M.KINDS}
    bolt_parts = {}
    for q, s in zip(cp.parts["Bolts"], shapes["Bolts"]):
        bolt_parts.setdefault(q.tag[1], {})[q.tag[0]] = s
    trunks = []
    pieces = {}
    for q, s in zip(cp.parts["Trees"], shapes["Trees"]):
        pieces.setdefault(q.tag[1], []).append(s)
    for i, ss in sorted(pieces.items()):
        s = ss[0] if len(ss) == 1 else ss[0].fuse(ss[1:]).removeSplitter()
        holes = [bp[k] for b in cp.bolts if b.tree == i for bp in [bolt_parts[b.id]]
                 for k in ("thread", "stem", "collar", "perch")]
        trunks.append(s.cut(Part.makeCompound(holes)) if holes else s)
    shapes["Trees"] = [x for t in trunks for x in t.Solids]
    for kind in ("Bolts", "Cables"):
        out = []
        for q, s in zip(cp.parts[kind], shapes[kind]):
            if q.tag[0] in ("nut", "washer", "eye"):
                s = s.cut(bolt_parts[q.tag[1]]["perch"])
                out.extend(s.Solids)
            else:
                out.append(s)
        shapes[kind] = out
    return shapes


class CanopyPart:
    def __init__(self, obj, canopy, kind):
        obj.Proxy = self
        obj.addProperty("App::PropertyLink", "Canopy", "Canopy", "The canopy this part belongs to")
        obj.addProperty("App::PropertyString", "Kind", "Canopy", "What this part holds")
        obj.addProperty("App::PropertyInteger", "Count", "Canopy", "Solids in this part")
        obj.setEditorMode("Kind", 1)
        obj.setEditorMode("Count", 1)
        obj.Canopy, obj.Kind = canopy, kind

    def execute(self, obj):
        if obj.Canopy is None:
            obj.Shape = Part.Shape()
            return
        shapes, _ = build_cached(spec_of(obj.Canopy))
        solids = shapes.get(obj.Kind, [])
        obj.Count = len(solids)
        if not solids:
            obj.Shape = Part.Shape()
            return
        # A Part feature puts its own Placement on its shape: follow the canopy's.
        shape = Part.makeCompound(solids)
        if obj.Placement != obj.Canopy.Placement:
            obj.Placement = obj.Canopy.Placement
        shape.Placement = obj.Canopy.Placement
        obj.Shape = shape


def parts_of(canopy):
    return [o for o in canopy.InList if is_type(o, CanopyPart)]


def make_canopy(doc=None, preset=DEFAULT, name="Canopy"):
    doc = doc or App.ActiveDocument or App.newDocument("Canopy")
    obj = doc.addObject("Part::FeaturePython", name)
    Canopy(obj)
    if preset in M.PRESETS:
        obj.Preset = preset
    for kind in M.KINDS:
        p = doc.addObject("Part::FeaturePython", f"{name}{kind}")
        CanopyPart(p, obj, kind)
        p.Label = f"{obj.Label} {kind.lower()}"
    if App.GuiUp:
        from . import viewproviders
        viewproviders.attach(obj)
    doc.recompute()
    return obj
