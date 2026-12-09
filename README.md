# Canopy: treehouse platforms for FreeCAD

Website: https://sandbranch.github.io/FreeCAD-Canopy/

A FreeCAD workbench for treehouse platforms and tree houses among one to
four trees. It models the trees as measured (oval, leaning, curved and
forked trunks), how each tree carries the platform (tree attachment bolts,
tree screws, a cable from a bolt higher up, or posts beside the tree with
no tree contact), the steel brackets (one tree static, the rest floating),
the beams, joists, deck, railing, a ladder or stair, and an optional cabin
with framed walls, sheathing and a gable or shed roof. Everything is a
parametric solid. A bill of materials comes with the load on every bolt
and post, the rule checks and notes.

![Two trees](docs/images/canopy_two_trees.png)
![A two-tree house](docs/images/canopy_house.png)

Version 0.2. It is meant for planning and drawing, not as a
structural design: see "What it does not do".

## Presets

| Preset | Trees | Deck top | Deck | Bolts | Most load on a bolt |
| --- | --- | --- | --- | --- | --- |
| Two trees | 2 x 500 mm, 3.6 m apart | 2.4 m | 9.0 m2 | 4 x TAB 3x9 | 8.5 kN (2.4 x under its tested failure load) |
| Three trees, triangle deck | 500, 480, 520 mm, 3.6 m apart | 2.6 m | 14.9 m2, corners cut | 6 x TAB 6x12 | 13.0 kN (2.7 x) |
| Four trees, square deck | 480 to 520 mm, 3 m square | 2.8 m | 18.1 m2 | 4 x TAB 6x12 | 16.4 kN (2.2 x) |
| One tree with knee braces | 600 mm beech | 2.2 m | 6.8 m2 | 4 x TAB 6x12 (2 under the beams, 2 brace shoes) | 8.0 kN (4.5 x) |
| Two-tree house with a cabin | 2 x 600 mm, 4.4 m apart | 2.4 m | 14.9 m2, cabin 2.4 x 2.0 m, gable roof | 4 x TAB 6x12 | 17.3 kN (2.1 x), with the cabin (5.9 kN) and roof snow (8.4 kN at S0 1.5) |
| One tree on posts, round the trunk | 550 mm birch, untouched | 2.0 m | 8.4 m2, trunk through the deck | none: 4 posts on footings, braced | 7.9 kN on a post |
| Two trees, one on a cable | 520 and 500 mm, 4.2 m apart | 2.4 m | 10.5 m2 | 2 x TAB 6x12 with static brackets, 2 x TAB 6x12 holding 10 mm cables | 9.9 kN (3.6 x) |
| Organic trees, measured | an oval, leaning, curving oak; a forked beech | 2.4 m | 9.9 m2 | 4 x TAB 6x12, travel from the bolt height | 9.3 kN (3.8 x) |

The four-tree preset comes up a stair with closed risers; the others have a
ladder. Every value stays editable in the property view: tree positions,
diameters, taper and lean or measured sections, each tree's attachment,
the bolt type, beam and joist sections, the growth gaps, bracket travel,
railing, stair, the cabin and the ground snow load.

![Posts round a trunk](docs/images/canopy_posts.png)
![Cable suspension](docs/images/canopy_cable_detail.png)
![Measured trees](docs/images/canopy_organic.png)
![A trunk through a shed roof](docs/images/canopy_roof_trunk.png)

## How it is built

- **Trees as they grow.** A tree is either a tapered, leaning trunk (DBH,
  taper, lean) or a stack of measured sections: height, centre offset from
  the base, two diameters and an angle (an oval), and whether the wood is
  sound there. The solid between two sections is their convex hull, so
  curved, swollen and oval trunks are exact. A fork splits the tree into
  stems, each its own stack. Positions can come from tape distances
  between trunks (least squares, with the misfit reported) and a bearing;
  sections from a CSV file (`tree,stem,z,dx,dy,d1,d2,angle,sound`).
- **How each tree carries the platform** (a property per tree):
  - tree bolt (TAB), below;
  - tree screw (GTS Allstar 2.0, Top 2.0, Friend 2.0 or Free 2.0), each
    with its maker's ratings for softwood and hardwood, the lever arm
    the rating is for, and the least trunk;
  - cable: the beam hangs plumb from a TAB higher on the trunk (eye,
    10 mm wire rope, DIN 1480 turnbuckle, beam fitting), through the deck
    opening round the trunk, which leaves room to sway. The platform can
    move; the report says the TAB is in shear at rest and pulled out as
    the cable tilts;
  - posts: no tree contact at all. Posts stand under the beams to either
    side of the tree on concrete piers and pads, with post bases, knee
    braces along the beam and cross braces between facing posts. With
    posts, every bracket floats.

  Padded slings are not offered: anything left round a trunk girdles it.
  The patented variants in the attachment doc (overgrowth sleeves,
  particular threads and brackets) are not modelled.
- **Tree bolts** (TAB, treehouse attachment bolt) leave the trunk radially
  and horizontally: coarse thread, smooth stem and the collar sunk as far
  as its maker says (Treehouse Supplies sinks a 6 in collar 3 in, so the
  rest stands out of the bark and the bracket starts past it); the perch
  carries the bracket, a washer and a nut.
- **Hardware catalogue**: the bolt and the screw are chosen by maker and
  model, with the dimensions their makers publish (Treehouse Supplies TABs
  and CoreTAB, TreehouseBrackets.com TABs, Garnier Limb models, GTS tree
  screws). Values a maker does not publish are marked as ours in
  `freecad/canopy/hardware.py`; the sources, read on 2026-12-09, are in
  `docs/hardware-catalogue.md`.
- **Brackets** are steel boxes round the perch, with the beam bolted on top.
  The static tree's brackets fit the perch. On every other tree the box is
  slotted along the beam by the travel each way, with a UHMW slide plate.
- **Beams** pass beside the trunks:
  - two trees: one beam each side of the line between them;
  - three trees: one beam outside each edge of the triangle, each stopping
    short of the next so it can still slide;
  - four trees: beams on two opposite edges, with the joists spanning between;
  - one tree: two beams, one each side, held up by knee braces from a lower
    bolt.

  A beam's inner face keeps the growth gap from the trunk over its whole
  height. The trunk is a tapered, leaning 24-sided frustum, so a leaning
  trunk pushes the beam out.
- **Joists** run square to the first beam, inside a rim. Where a trunk
  comes up through the deck, the joists stop at headers that keep the deck
  gap. The deck boards stop round the same opening.
- **Railing**: posts and balusters on the outside of the rim, under a top
  rail. A ladder or stair comes up through a gap in it.

- **Cabin** (optional): sole and top plates, studs at 600, corner posts,
  a door and windows with king studs, lintels, sills and cripples, 22 mm
  exterior boarding cut round the openings, and a gable roof (ridge board
  on ridge posts) or a shed roof: rafters, roof boards, roofing. A trunk
  inside the cabin passes through the roof: the rafters stop at trimmers
  round it and the boards and roofing keep the cabin gap (a flexible
  collar closes it). The cabin's weight and the roof snow (EN 1991-1-3
  mu1: 0.8 up to 30 degrees, times the ground snow S0) go into the load
  path.

No part overlaps another; only the bolts go into their own trunks. FreeCAD
fuses each tree's pieces, drills the trunks for the bolts, and the nuts and
cable eyes for the perches.

## The rules, and where each comes from

The facts and their sources are in
[docs/treehouse-engineering.md](docs/treehouse-engineering.md). No
treehouse standard exists: these are makers' and builders' published
practice.

| Rule | Value | Source |
| --- | --- | --- |
| Bolt sizes | TAB 1x9, 3x9, 6x12: 1.25 in perch, 3 in collar; 6x12 HD: 1.75 in perch, 12 in (11 usable), collar sunk 3 to 4 in | Treehouse Supplies (HD page checked; 1x9 and 3x9 lengths from a search summary) |
| Tested failure loads, in oak | 1x9 3,000 lb, 3x9 4,500 lb, 6x12 8,000 lb; HD none published | Treehouse Supplies hardware FAQ |
| Safety factor | a warning under 2 | the same FAQ gives 2:1 and 3:1 as examples |
| Design load | 3.1 kPa (65 psf, a deck with a structure on it) plus the timber and steel | the same FAQ |
| Smallest trunk at a bolt | 254 mm (10 in); 300 mm for a one-tree house | Treehouse Supplies; thetreehouse.shop |
| Bolts on one tree | 305 mm (12 in) apart at least; not two at one level in a trunk under 406 mm (16 in) | thetreehouseguide.com; Nelson plans (search summary) |
| Growth gap at beams and brackets | 2 in (51 mm) | Nelson 2004, cited in Bradley's thesis |
| Deck opening round a trunk | 150 mm (Nelson: 6 to 9 in) | Nelson on Houzz |
| One static tree, the rest floating | one static per platform | Treehouse Supplies FAQ |
| Floating travel | **50 mm each way: an assumption.** No published figure exists; trunks low down move "an inch or two" | thetreehouseguide.com |
| Knee braces | 45 degrees, 30 to 60 allowed | thetreehouseguide.com, thetreehouse.shop |
| Railing | 1.1 m by default; balusters at most 100 mm apart, upright only so the lowest 0.8 m cannot be climbed; a warning when there is no guard over 762 mm | BFS 2024:9 (Sweden), older BBR 1.1 m on balconies, IRC 30 in |
| Stair | rise at most 197 mm, going at least 254 mm; closed risers (openings at most 100 mm) | IRC; BFS 2024:9 |
| Species | warnings for poplar, willow (take bolts badly), ash, elm, spruce (disease, bark beetle) | arborist on Houzz; thetreehouse.shop |
| Tree screws | 3.8 t on oak, ash, beech, 1.5 t otherwise; not poplar, horse chestnut, willow; trunk over 35 cm; rated at an 11 cm lever; a third of that sideways | thetreehouse.shop |
| Cables | wire rope breaking force over 5 x the load; turnbuckle permissible load; at least 4 ft of cable; plumb, off the bark | PFEIFER EN 12385-4 sheet; Machinery Directive (a lifting convention); DIN 1480; thetreehouseguide.com |
| Footings | 700 mm deep, 300 mm piers; a note inside 12 x stem diameter of a tree (dig by hand, keep roots over 4 cm) | thetreehouse.shop; BS 5837 via the Woodland Trust; ISA |
| Forks | bolts one stem diameter below a fork (**an assumption**: no published figure found); louder with included bark | Bartlett, Wikipedia (included bark is weak) |
| Unsound wood | a warning for a bolt in a section marked unsound | the measured sections |
| Roof snow | mu 0.8 x S0 up to 30 degrees, to 0 at 60; a warning when 0.8 S0 on the open deck tops 3.1 kPa | EN 1991-1-3 Table 5.2; BFS 2024:6 |
| Swedish permits | a roofed tree house is a building; the report gives area and ridge height against the komplementbyggnad limits (30 m2, 4.0 m in a detaljplan) | PBL, Boverket, Nacka MMD P 6951-16 ([docs](docs/swedish-rules-for-tree-houses.md)) |

The bolt loads come from a lever-rule estimate. Each 100 mm cell of deck
goes along its joist line to the beams under it, then along each beam to
its bolts and brace tops. That is enough to choose hardware; it is not an
engineering calculation.

## What it does not do (yet)

- No beam, joist or rafter span check: the span tables were not verified.
- No wind or sway analysis; loads are characteristic values added up,
  without combination factors.
- Scanned trunks: FreeCAD 26.3's `Mesh.crossSections` cuts a mesh into
  polylines (checked), so sections could be taken from a scanned trunk;
  not built yet.
- In Sweden a tree house with a roof is a building: read
  [docs/swedish-rules-for-tree-houses.md](docs/swedish-rules-for-tree-houses.md)
  and ask the municipality.
- An arborist should look at the trees before anything is built.

## Commands

- **Treehouse platform** (`Canopy_New`): pick a preset.
- **Bill of materials** (`Canopy_Bill`): prints the bolt and post loads,
  the timber by section and length, the bolts, brackets, cable gear,
  footings and the cabin, the notes and the warnings in the report view.
  It can also save them as CSV.
- Measured trees: fill `Sections` (or point `SectionsFile` at a CSV) and
  `TreeDistances` ("1 2 3600" per line, centre to centre at
  `SurveyHeight`) in the property view.

## Tests

`python3 -m pytest tests` runs the pure tests (111).
`tests/run_freecad_tests.sh` then runs the headless and GUI tests against
the Flatpak FreeCAD, in a throwaway FreeCAD home under `tests/out/fchome`.
See [CLAUDE.md](CLAUDE.md) for the measured results.

## Licence

LGPL-2.1-or-later (see `LICENSE`).
