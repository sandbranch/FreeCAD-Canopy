"""Canopy workbench registration (loaded by FreeCAD as freecad.canopy.init_gui)."""

import os

import FreeCADGui as Gui

ICON = os.path.join(os.path.dirname(__file__), "resources", "icons", "canopy.svg")


class CanopyWorkbench(Gui.Workbench):
    MenuText = "Canopy"
    ToolTip = "Treehouse platforms among trees: tree bolts, brackets, beams, deck, railing, stair"
    Icon = ICON

    def Initialize(self):
        from . import commands  # noqa: F401  registers the commands

        cmds = ["Canopy_New", "Canopy_Bill"]
        self.appendToolbar("Canopy", cmds)
        self.appendMenu("Canopy", cmds)

    def GetClassName(self):
        return "Gui::PythonWorkbench"


Gui.addWorkbench(CanopyWorkbench())
