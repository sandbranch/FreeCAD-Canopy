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
    collar_len: float   # the whole collar (boss)
    usable: float       # perch length usable outside the collar face
    fail_n: float = 0.0       # tested to failure in oak (TABs), newton; 0 = none published
    rated_n: float = 0.0      # maker's stated capacity at its best (GTS: hardwood), newton
    note: str = ""
    sunk: float = -1.0        # collar depth into the trunk; -1: the whole collar, flush with the bark
    stem_len: float = 0.0     # smooth stem between the collar and the coarse thread
    stem_d: float = 0.0
    maker: str = ""
    url: str = ""
    nut: str = ""             # nut thread on the perch
    rated_low_n: float = 0.0  # tree screws: the low wood class (softwood)
    rated_lever: float = 0.0  # tree screws: the lever arm the rating is for, from the bark
    min_trunk: float = 0.0    # the maker's least trunk diameter, mm

    @property
    def depth(self):
        """Collar sunk depth."""
        return self.collar_len if self.sunk < 0 else self.sunk

    @property
    def proud(self):
        """Collar standing out of the bark."""
        return self.collar_len - self.depth

    @property
    def in_tree(self):
        return self.depth + self.stem_len + self.thread_len


TS = "Treehouse Supplies (US)"
TS_URL = "https://www.treehousesupplies.com/products/tab-powder-coated"
TYCA = "TreehouseBrackets.com (TyCa Industries, US)"
GL = "Garnier, Out 'n' About Treesort (US)"
GTS = "TheTreehouse.Shop (GTS, Germany)"
KG = 9.81

# Catalogue: every number from the maker's pages (docs/hardware-catalogue.md,
# read 2026-12-09, most through the crawl service) unless the note says ours.
BOLTS = {
    # Treehouse Supplies: install guide (collar sunk "halfway", 2 in of smooth
    # stem at the 1-1/8 in bit, 4 in of coarse thread at the 1 in bit) and
    # product pages (perch, spindle, usable length); failure loads in oak (TSF).
    "TAB 1x9": Bolt("TAB 1x9", 1.25 * IN, 1.22 * IN, 4 * IN, 3 * IN, 1 * IN, 8 * IN, fail_n=3000 * LBF,
                    sunk=1 * IN, stem_len=2 * IN, stem_d=1.125 * IN, maker=TS, url=TS_URL,
                    note="stem diameter is the bit's"),
    "TAB 3x9": Bolt("TAB 3x9", 1.25 * IN, 1.22 * IN, 4 * IN, 3 * IN, 3 * IN, 8 * IN, fail_n=4500 * LBF,
                    sunk=1.5 * IN, stem_len=2 * IN, stem_d=1.125 * IN, maker=TS, url=TS_URL,
                    note="collar sunk 1.5 in (guide; the page says 1.5 to 2)"),
    "TAB 6x12": Bolt("TAB 6x12", 1.25 * IN, 1.22 * IN, 4 * IN, 3 * IN, 6 * IN, 11 * IN, fail_n=8000 * LBF,
                     sunk=3 * IN, stem_len=2 * IN, stem_d=1.125 * IN, maker=TS, url=TS_URL,
                     note="collar sunk 3 in (guide; the page says 3 to 4)"),
    "TAB 6x12 HD": Bolt("TAB 6x12 HD", 1.75 * IN, 1.72 * IN, 4 * IN, 3 * IN, 6 * IN, 11 * IN,
                        sunk=3 * IN, stem_len=2 * IN, stem_d=1.625 * IN, maker=TS,
                        url="https://www.treehousesupplies.com/products/6x12-heavy-duty-tab-powder-coated",
                        note="no failure load published"),
    "TAB 3x4 HD": Bolt("TAB 3x4 HD", 1.75 * IN, 1.72 * IN, 4 * IN, 3 * IN, 3 * IN, 3.25 * IN,
                       sunk=1.5 * IN, stem_len=2 * IN, stem_d=1.625 * IN, maker=TS,
                       note="usable perch ours (4 in total); not for floating brackets (maker)"),
    "CoreTAB 1.75 x 15": Bolt("CoreTAB 1.75 x 15", 1.25 * IN, 1.5 * IN, 4 * IN, 1.75 * IN, 2 * IN, 8 * IN,
                              sunk=2 * IN, maker=TS,
                              note="collar length ours (sunk flush, 2 in); 'ideal for' up to 100 sq ft"),
    # TyCa: product pages (perch, collar, overall, sunk depth); the 6 in in the
    # tree is overall less perch and collar, its smooth part not published.
    "TyCa 1.25x6-C1": Bolt("TyCa 1.25x6-C1", 1.25 * IN, 1.25 * IN, 6 * IN, 3 * IN, 1 * IN, 6 * IN,
                           sunk=1 * IN, maker=TYCA, nut="1-1/4-12", note="usable is the whole perch"),
    "TyCa 1.25x9-C1": Bolt("TyCa 1.25x9-C1", 1.25 * IN, 1.25 * IN, 6 * IN, 3 * IN, 1 * IN, 9 * IN,
                           sunk=1 * IN, maker=TYCA, nut="1-1/4-12", note="usable is the whole perch"),
    "TyCa 1.25x9-C3": Bolt("TyCa 1.25x9-C3", 1.25 * IN, 1.25 * IN, 6 * IN, 3 * IN, 3 * IN, 9 * IN,
                           sunk=2.25 * IN, maker=TYCA, nut="1-1/4-12", note="sunk 2 to 2.5 in"),
    "TyCa 1.25x12-C6": Bolt("TyCa 1.25x12-C6", 1.25 * IN, 1.25 * IN, 6 * IN, 3 * IN, 6 * IN, 12 * IN,
                            sunk=4.75 * IN, maker=TYCA, nut="1-1/4-12", note="sunk 4.5 to 5 in"),
    "TyCa PRO 1.75x12-C6": Bolt("TyCa PRO 1.75x12-C6", 1.75 * IN, 1.75 * IN, 6 * IN, 3 * IN, 6 * IN, 12 * IN,
                                sunk=4.75 * IN, maker=TYCA, nut="1-3/4-12",
                                note="sunk depth ours (as the 1.25 in C6)"),
    # Garnier Limb: overall, perch and boss per model; the 1-1/4 in diameter
    # from the brackets; boss diameter and sunk depth not published (ours).
    "GL Standard": Bolt("GL Standard", 1.25 * IN, 1.25 * IN, 5.25 * IN, 3 * IN, 1 * IN, 6 * IN, maker=GL,
                        url="https://treehouses.com/garnier-limb-gl-standard/",
                        note="boss diameter (3 in) and flush boss ours"),
    "GL 15 in, 9 in perch": Bolt("GL 15 in, 9 in perch", 1.25 * IN, 1.25 * IN, 5 * IN, 3 * IN, 1 * IN, 9 * IN,
                                 maker=GL, note="boss diameter and flush boss ours"),
    "GL 18 in, 12 in perch": Bolt("GL 18 in, 12 in perch", 1.25 * IN, 1.25 * IN, 5 * IN, 3 * IN, 1 * IN, 12 * IN,
                                  maker=GL, note="boss diameter and flush boss ours"),
    "GL 17 in, 3 in boss": Bolt("GL 17 in, 3 in boss", 1.25 * IN, 1.25 * IN, 5 * IN, 3 * IN, 3 * IN, 9 * IN,
                                maker=GL, note="boss diameter and flush boss ours"),
    "GL 24 in, 4 in boss": Bolt("GL 24 in, 4 in boss", 1.25 * IN, 1.25 * IN, 6 * IN, 3 * IN, 4 * IN, 14 * IN,
                                maker=GL, note="boss diameter and flush boss ours"),
    # GTS tree screws: shaft, drilling depth (FAQ), ratings at the stated lever
    # arm (low class softwood, very high class e.g. oak), least trunk. Thread
    # length, cylinder length and the arm outside are not published: ours.
    "GTS Allstar 2.0": Bolt("GTS Allstar 2.0", 40.0, 40.0, 120.0, 74.0, 80.0, 250.0, rated_n=3800 * KG,
                             rated_low_n=1500 * KG, rated_lever=110.0, min_trunk=350.0, maker=GTS,
                             url="https://thetreehouse.shop/en/products/baumhaus-schraube-gts-allstar",
                             note="cylinder 74 mm sunk 80 mm, 36 mm auger 20 cm deep in all (FAQ); "
                                  "the arm outside (250 mm) ours"),
    "GTS Top 2.0": Bolt("GTS Top 2.0", 40.0, 40.0, 175.0, 40.0, 0.0, 200.0, rated_n=2100 * KG,
                        rated_low_n=900 * KG, rated_lever=110.0, min_trunk=300.0, maker=GTS,
                        note="a top plate bears on the trunk (not drawn); 36 mm auger 17.5 cm (FAQ); arm ours"),
    "GTS Friend 2.0": Bolt("GTS Friend 2.0", 40.0, 40.0, 170.0, 40.0, 0.0, 150.0, rated_n=1700 * KG,
                           rated_low_n=700 * KG, rated_lever=60.0, min_trunk=300.0, maker=GTS,
                           note="an auxiliary screw (maker); 36 mm auger 17 cm; arm ours"),
    "GTS Free 2.0": Bolt("GTS Free 2.0", 34.5, 34.5, 140.0, 34.5, 0.0, 175.0, rated_n=1400 * KG,
                         rated_low_n=600 * KG, rated_lever=70.0, maker=GTS,
                         note="stainless; the beam slides straight on; platforms ideally under 10 m2; arm ours"),
    "GTS (metric)": Bolt("GTS (metric)", 40.0, 40.0, 150.0, 74.0, 60.0, 250.0, rated_n=3800 * KG,
                         rated_low_n=1500 * KG, rated_lever=110.0, min_trunk=350.0, maker=GTS,
                         note="kept for older documents: use GTS Allstar 2.0"),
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
SCREWS = ("GTS Allstar 2.0", "GTS Top 2.0", "GTS Friend 2.0", "GTS Free 2.0")
# Names used by documents saved before the catalogue (2026-12-09).
OLD_NAMES = {"Tree screw 74/40": "GTS Allstar 2.0"}
BOLTS.update({old: BOLTS[new] for old, new in OLD_NAMES.items()})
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
