"""Document objects: one Canopy holding every value, and one CanopyPart per
kind of part (Trees, Bolts, Brackets, Beams, Braces, Joists, Deck, Railing,
Stair). The geometry comes from ``model.py``."""

from collections import OrderedDict

import FreeCAD as App
import Part

from . import hardware as H
from . import model as M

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
FLAGS = [
    ("braces", "Braces", "Braces", "Knee braces from a lower bolt on the static tree, each way the beam reaches"),
    ("railing", "Railing", "Railing", "Posts, balusters and a top rail round the deck"),
    ("risers", "Risers", "Stair", "Stair: closed risers (BFS 2024:9: openings at most 100 mm)"),
]
TREE_PROPS = [("x", "X", "App::PropertyDistance", "Base centre, x"),
              ("y", "Y", "App::PropertyDistance", "Base centre, y"),
              ("dbh", "Diameter", "App::PropertyLength", "Diameter at breast height (1.3 m)"),
              ("taper", "Taper", "App::PropertyFloat", "Diameter lost per metre of height, mm"),
              ("lean", "Lean", "App::PropertyAngle", "From vertical"),
              ("lean_az", "LeanDirection", "App::PropertyAngle", "Direction of the lean in plan")]


def _spec_values(spec):
    """Spec -> {property: value}."""
    out = {prop: getattr(spec, f) for f, prop, *_ in SCALARS}
    out.update({prop: getattr(spec, f) for f, prop, *_ in FLAGS})
    out.update(TreeCount=len(spec.trees), StaticTree=spec.static_tree + 1, Bolt=spec.bolt, Beam=spec.beam,
               Joist=spec.joist, Stair=spec.stair, StairEdge=spec.stair_edge + 1,
               DeckBoardThickness=spec.deck_board[0], DeckBoardWidth=spec.deck_board[1])
    for i in range(MAX_TREES):
        t = spec.trees[i] if i < len(spec.trees) else M.Tree(x=1500.0 * i, y=0.0)
        for f, prop, *_ in TREE_PROPS:
            out[f"Tree{i + 1}{prop}"] = getattr(t, f)
        out[f"Tree{i + 1}Species"] = t.species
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
        enum("Bolt", "Brackets", "Tree attachment bolt (sizes and test loads: see README)", list(H.BOLTS),
             vals["Bolt"])
        enum("Beam", "Deck", "Main beams, doubled or solid", list(H.BEAMS), vals["Beam"])
        enum("Joist", "Deck", "Joists and rim", list(H.JOISTS), vals["Joist"])
        add("App::PropertyLength", "DeckBoardThickness", "Deck", "", vals["DeckBoardThickness"])
        add("App::PropertyLength", "DeckBoardWidth", "Deck", "", vals["DeckBoardWidth"])
        enum("Stair", "Stair", "Ladder, stair or none", M.STAIRS, vals["Stair"])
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
        for name in ("DeckArea", "OwnWeight", "BoltLoads", "Warnings"):
            obj.setEditorMode(name, 1)
        self._setting = False

    def onDocumentRestored(self, obj):
        self.setup(obj)

    def onChanged(self, obj, prop):
        if _restoring(obj) or "Warnings" not in obj.PropertiesList or getattr(self, "_setting", False):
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
        obj.BoltLoads = [f"{b.id + 1}: tree {b.tree + 1}, {b.load / 1000:.2f} kN" for b in cp.bolts]
        obj.Warnings = cp.warnings
        # The deck outline, as the object's own (hidden) shape.
        pts = [App.Vector(c[0], c[1], cp.spec.deck_height) for c in cp.corners]
        obj.Shape = Part.makePolygon(pts + [pts[0]])


def spec_of(obj):
    n = min(max(int(obj.TreeCount), 1), MAX_TREES)
    trees = []
    for i in range(1, n + 1):
        kw = {f: _v(getattr(obj, f"Tree{i}{prop}")) for f, prop, *_ in TREE_PROPS}
        trees.append(M.Tree(species=str(getattr(obj, f"Tree{i}Species")), **kw))
    kw = {f: _v(getattr(obj, prop)) for f, prop, *_ in SCALARS}
    kw.update({f: bool(getattr(obj, prop)) for f, prop, *_ in FLAGS})
    return M.Spec(trees=tuple(trees), static_tree=min(max(int(obj.StaticTree), 1), n) - 1, bolt=str(obj.Bolt),
                  beam=str(obj.Beam), joist=str(obj.Joist), stair=str(obj.Stair),
                  stair_edge=max(int(obj.StairEdge), 1) - 1,
                  deck_board=(_v(obj.DeckBoardThickness), _v(obj.DeckBoardWidth)), **kw)


def build_cached(spec):
    """({kind: [solid]}, canopy), cached by the spec's values."""
    key = spec.key()
    if key in _CACHE:
        _CACHE.move_to_end(key)
        return _CACHE[key]
    cp = M.build(spec)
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
    for q, s in zip(cp.parts["Trees"], shapes["Trees"]):
        i = q.tag[1]
        holes = [bp[k] for b in cp.bolts if b.tree == i for bp in [bolt_parts[b.id]]
                 for k in ("thread", "collar", "perch")]
        trunks.append(s.cut(Part.makeCompound(holes)) if holes else s)
    shapes["Trees"] = [x for t in trunks for x in t.Solids]
    out = []
    for q, s in zip(cp.parts["Bolts"], shapes["Bolts"]):
        if q.tag[0] in ("nut", "washer"):
            s = s.cut(bolt_parts[q.tag[1]]["perch"])
            out.extend(s.Solids)
        else:
            out.append(s)
    shapes["Bolts"] = out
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
