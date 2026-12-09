"""View providers: the Canopy claims its parts in the tree; parts get colours."""

import os

ICON = os.path.join(os.path.dirname(__file__), "resources", "icons", "canopy.svg")

COLOURS = {
    "Trees": (0.42, 0.33, 0.25),
    "Bolts": (0.18, 0.19, 0.21),
    "Brackets": (0.30, 0.32, 0.35),
    "Beams": (0.76, 0.56, 0.33),
    "Braces": (0.70, 0.50, 0.30),
    "Joists": (0.82, 0.64, 0.40),
    "Deck": (0.86, 0.72, 0.50),
    "Railing": (0.80, 0.66, 0.44),
    "Stair": (0.66, 0.47, 0.28),
    "Cables": (0.55, 0.57, 0.60),
    "Posts": (0.72, 0.53, 0.32),
    "Footings": (0.62, 0.62, 0.60),
    "Walls": (0.84, 0.70, 0.48),
    "Sheathing": (0.55, 0.30, 0.22),
    "Roof": (0.78, 0.60, 0.38),
    "Roofing": (0.22, 0.23, 0.25),
}


class ViewProviderCanopy:
    def __init__(self, vobj):
        vobj.Proxy = self

    def attach(self, vobj):
        self.Object = vobj.Object

    def getIcon(self):
        return ICON

    def claimChildren(self):
        from .features import parts_of
        return parts_of(self.Object)

    def dumps(self):
        return None

    def loads(self, state):
        return None


class ViewProviderPart:
    def __init__(self, vobj):
        vobj.Proxy = self

    def attach(self, vobj):
        self.Object = vobj.Object

    def getIcon(self):
        return ICON

    def dumps(self):
        return None

    def loads(self, state):
        return None


def attach(canopy):
    from .features import parts_of
    ViewProviderCanopy(canopy.ViewObject)
    canopy.ViewObject.Visibility = False
    for p in parts_of(canopy):
        ViewProviderPart(p.ViewObject)
        c = COLOURS.get(p.Kind)
        if c:
            p.ViewObject.ShapeColor = c
        p.ViewObject.LineWidth = 1
