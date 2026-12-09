"""GUI commands."""

import os

import FreeCAD as App
import FreeCADGui as Gui

from . import features
from . import model as M
from .init_gui import ICON


def _fit():
    if Gui.ActiveDocument and Gui.ActiveDocument.ActiveView:
        Gui.ActiveDocument.ActiveView.viewIsometric()
        Gui.SendMsgToActiveView("ViewFit")


def _selected():
    for o in Gui.Selection.getSelection():
        if features.is_type(o, features.Canopy):
            return o
        if features.is_type(o, features.CanopyPart):
            return o.Canopy
    doc = App.ActiveDocument
    if doc:
        found = [o for o in doc.Objects if features.is_type(o, features.Canopy)]
        if len(found) == 1:
            return found[0]
    return None


class NewCanopyCommand:
    def GetResources(self):
        return {"Pixmap": ICON, "MenuText": "Treehouse platform",
                "ToolTip": "A treehouse platform among one to four trees, each held by tree bolts, tree "
                "screws, a cable from a bolt above, or posts beside it; beams beside the trunks, joists, "
                "deck boards round the trunks, a railing, a ladder or stair, and an optional cabin. Trees "
                "can be measured: sections, forks and tape distances. Pick a preset; every value stays "
                "editable"}

    def IsActive(self):
        return True

    def Activated(self):
        from PySide import QtGui
        names = features.PRESET_NAMES[1:]
        name, ok = QtGui.QInputDialog.getItem(Gui.getMainWindow(), "Canopy", "Preset:", names, 0, False)
        if not ok:
            return
        doc = App.ActiveDocument or App.newDocument("Canopy")
        doc.openTransaction("Canopy")
        features.make_canopy(doc=doc, preset=name)
        doc.commitTransaction()
        _fit()


class BillCommand:
    def GetResources(self):
        return {"Pixmap": ICON, "MenuText": "Bill of materials",
                "ToolTip": "For the selected canopy: bolt loads, timber by section and length, bolts and "
                "brackets, and the warnings, in the report view; optionally as a CSV file"}

    def IsActive(self):
        return _selected() is not None

    def Activated(self):
        from PySide import QtGui
        obj = _selected()
        _, cp = features.build_cached(features.spec_of(obj))
        App.Console.PrintMessage(M.report(cp) + "\n")
        start = os.path.dirname(obj.Document.FileName or os.path.expanduser("~/x"))
        path, _ = QtGui.QFileDialog.getSaveFileName(Gui.getMainWindow(), "Save the bill as CSV (or cancel)",
                                                    os.path.join(start, "canopy_bill.csv"), "CSV (*.csv)")
        if path:
            write_csv(cp, path)
            App.Console.PrintMessage(f"Wrote {path}\n")


def write_csv(cp, path):
    import csv
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["group", "item", "count"])
        for row in cp.bom:
            w.writerow(row)


Gui.addCommand("Canopy_New", NewCanopyCommand())
Gui.addCommand("Canopy_Bill", BillCommand())
