"""Tree bolts and lumber, with where each number comes from.

Sources (see docs/treehouse-engineering.md):
  TSF  treehousesupplies.com/pages/hardware-faq (failure loads in oak)
  TSHD treehousesupplies.com/products/6x12-heavy-duty-tab-powder-coated
       (checked 2026-12-08: HD perch 1.75 in, 12 in total, 11 usable, collar
       3 in sunk 3 to 4 in; the standard TAB shaft is 1.25 in)
  TSS  Treehouse Supplies sizes from a search summary (1x9 and 3x9 lengths,
       collar depths)
  GTS  thetreehouse.shop german-treehouse-screw-bolt (shaft 40 mm, cylinder
       74 mm, up to 3,800 kg), its product page and FAQ (checked 2026-12-09;
       see docs/tree-attachment-and-patents.md)
  PF   PFEIFER 6x19M-FC wire rope data sheet, EN 12385-4 (checked 2026-12-09)
  MD   Machinery Directive 2006/42/EC Annex I 4.1.2.5: wire rope working
       coefficient 5 (checked 2026-12-09; a lifting convention)
  DIN  DIN 1480 turnbuckles, permissible load (Jinbo data sheet; Muepro M16
       17,700 N, checked 2026-12-09)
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
    "Tree screw 74/40": Bolt("Tree screw 74/40", 40.0, 36.0, 120.0, 74.0, 80.0, 250.0, rated_n=3800 * 9.81,
                             note="GTS type (Allstar 2.0): shaft 40, cylinder 74 sunk 80 mm, 36 mm pilot 20 cm "
                                  "deep (GTS FAQ); rated 1.5 to 3.8 t by species at an 11 cm lever arm; "
                                  "the arm length outside is assumed"),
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
           "willow", "horse chestnut", "other")

# Tree screws (GTS type), thetreehouse.shop, checked 2026-12-09.
SCREWS = ("Tree screw 74/40",)
SCREW_EXCLUDED = ("poplar", "horse chestnut", "willow")   # "unsuitable for drilling due to poor wound healing"
SCREW_VERY_HIGH = ("oak", "ash", "beech")                 # wood class rated 3.8 t; the low class 1.5 t
SCREW_LOW_N = 1500 * 9.81                                 # 1.5 t: the low class, and used for every class
                                                          # without a published figure (high, average)
SCREW_LEVER = 110.0                                       # the rating's lever arm, 11 cm
SCREW_MIN_D = 350.0                                       # Allstar: trunks over 35 cm

ATTACH = ("tree bolt", "tree screw", "cable", "posts")

# Wire rope 6x19M-FC, galvanised, grade 1770, minimum breaking force (PF).
CABLES = {"wire rope 6 mm": (6.0, 19.6e3), "wire rope 8 mm": (8.0, 34.8e3),
          "wire rope 10 mm": (10.0, 54.3e3), "wire rope 12 mm": (12.0, 78.2e3)}
CABLE_FACTOR = 5.0                                         # MD, wire rope with its end fittings
# DIN 1480 turnbuckles: permissible load N (DIN); drawn length and body
# radius are assumed (Muepro's M16 is 170 mm long).
TURNBUCKLES = {"M12": (9300.0, 130.0, 14.0), "M16": (17700.0, 170.0, 19.0), "M20": (27000.0, 210.0, 24.0)}

# Footings (thetreehouse.shop FAQ, checked): "approx. 50-70 cm deep and a
# diameter of 30-40 cm"; roots under 4 cm may be cut in a mature tree. Frost
# depth in Sweden varies with soil, snow and winter (SMHI): not a fixed figure.
RPA_FACTOR = 12.0          # root protection radius = 12 x stem diameter (BS 5837 via the Woodland Trust;
                           # ISA's 1 ft per inch DBH is the same ratio)
ROOFING_LOAD = 0.15e-3     # N/mm2 = 0.15 kN/m2: felt or sheet roofing with fixings, assumed

# Sway of a 61 ft cottonwood in peak wind by FE analysis (Bradley thesis,
# checked): height ft -> displacement ft. One tree, one study: an estimate.
BRADLEY_SWAY = ((0.0, 0.0), (10.0, 0.125), (20.0, 0.53), (30.0, 1.16), (40.0, 2.0))


def sway(z_mm):
    """Displacement at a height by Bradley's curve, mm (linear between points,
    straight on past 40 ft)."""
    ft = z_mm / 304.8
    pts = BRADLEY_SWAY
    for (h0, d0), (h1, d1) in zip(pts, pts[1:]):
        if ft <= h1:
            return (d0 + (d1 - d0) * (ft - h0) / (h1 - h0)) * 304.8
    (h0, d0), (h1, d1) = pts[-2], pts[-1]
    return (d1 + (d1 - d0) * (ft - h1) / (h1 - h0)) * 304.8
