"""Tree bolts and lumber, with where each number comes from.

Sources (see docs/treehouse-engineering.md):
  TSF  treehousesupplies.com/pages/hardware-faq (failure loads in oak)
  TSHD treehousesupplies.com/products/6x12-heavy-duty-tab-powder-coated
       (checked 2026-12-08: HD perch 1.75 in, 12 in total, 11 usable, collar
       3 in sunk 3 to 4 in; the standard TAB shaft is 1.25 in)
  TSS  Treehouse Supplies sizes from a search summary (1x9 and 3x9 lengths,
       collar depths)
  GTS  thetreehouse.shop german-treehouse-screw-bolt (shaft 40 mm, cylinder
       74 mm, up to 3,800 kg)
Numbers marked "assumed" have no published source; they are defaults to edit.
"""

from dataclasses import dataclass

IN = 25.4
LBF = 4.44822          # newton per pound-force


@dataclass(frozen=True)
class Bolt:
    name: str
    perch_d: float      # diameter of the arm outside the tree
    thread_d: float     # coarse thread (spindle) inside the tree
    thread_len: float
    collar_d: float
    collar_len: float   # sunk into the trunk, flush with the bark
    usable: float       # perch length usable outside the bark
    fail_n: float = 0.0       # tested to failure in oak (TABs), newton; 0 = none published
    rated_n: float = 0.0      # maker's stated capacity (GTS), newton
    note: str = ""


BOLTS = {
    "TAB 1x9": Bolt("TAB 1x9", 1.25 * IN, 1.22 * IN, 4.5 * IN, 3 * IN, 1 * IN, 8 * IN,
                    fail_n=3000 * LBF, note="TSS sizes, TSF failure load"),
    "TAB 3x9": Bolt("TAB 3x9", 1.25 * IN, 1.22 * IN, 4.5 * IN, 3 * IN, 1.75 * IN, 8 * IN,
                    fail_n=4500 * LBF, note="TSS sizes (collar sunk 1.5 to 2 in), TSF failure load"),
    "TAB 6x12": Bolt("TAB 6x12", 1.25 * IN, 1.22 * IN, 4.5 * IN, 3 * IN, 3.5 * IN, 11 * IN,
                     fail_n=8000 * LBF, note="TSS sizes (collar sunk 3 to 4 in), TSHD shaft, TSF failure load"),
    "TAB 6x12 HD": Bolt("TAB 6x12 HD", 1.75 * IN, 1.72 * IN, 4.5 * IN, 3 * IN, 3.5 * IN, 11 * IN,
                        note="TSHD; no failure load published"),
    "GTS (metric)": Bolt("GTS (metric)", 40.0, 40.0, 150.0, 74.0, 60.0, 250.0, rated_n=3800 * 9.81,
                         note="GTS shaft and cylinder and capacity; thread length, sunk depth and "
                              "arm length assumed"),
}

# Doubled 2x beams and solid sections: (width across, depth), mm.
BEAMS = {
    "2 x 45x195": (90.0, 195.0), "2 x 45x220": (90.0, 220.0), "2 x 45x245": (90.0, 245.0),
    "2 x 2x8 (76 x 184)": (76.0, 184.0), "2 x 2x10 (76 x 235)": (76.0, 235.0),
    "glulam 90x225": (90.0, 225.0), "glulam 115x270": (115.0, 270.0),
}
JOISTS = {"45x145": (45.0, 145.0), "45x170": (45.0, 170.0), "45x195": (45.0, 195.0),
          "2x6 (38 x 140)": (38.0, 140.0), "2x8 (38 x 184)": (38.0, 184.0)}

TIMBER_DENSITY = 500.0      # kg/m3, assumed (spruce C24 mean is about 420)
STEEL_DENSITY = 7850.0
LIVE_LOAD = 3.1e-3          # N/mm2 = 3.1 kPa (65 psf, TSF: deck with a structure on it)

WEAK_SPECIES = {
    "poplar": "poplar takes bolts badly (arborist, Houzz)",
    "willow": "willow takes bolts badly (arborist, Houzz)",
    "ash": "watch for ash dieback (thetreehouse.shop)",
    "elm": "watch for elm disease (thetreehouse.shop)",
    "spruce": "watch for bark beetle in spruce; conifers suit small houses only (thetreehouse.shop)",
}
SPECIES = ("oak", "beech", "maple", "birch", "pine", "spruce", "larch", "ash", "elm", "poplar",
           "willow", "other")
