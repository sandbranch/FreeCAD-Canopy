# Canopy: treehouse platforms for FreeCAD

A FreeCAD workbench for treehouse platforms among one to four trees. It
models the trees, the tree attachment bolts, the steel brackets (one tree
static, the rest floating), the beams, joists, deck, railing and a ladder or
stair. Everything is a parametric solid. A bill of materials comes with the
load on every bolt and the rule checks.

![Two trees](docs/images/canopy_two_trees.png)

Version 0.1, a first step. It is meant for planning and drawing, not as a
structural design: see "What it does not do".

## Presets

| Preset | Trees | Deck top | Deck | Bolts | Most load on a bolt |
| --- | --- | --- | --- | --- | --- |
| Two trees | 2 x 500 mm, 3.6 m apart | 2.4 m | 9.0 m2 | 4 x TAB 3x9 | 8.5 kN (2.4 x under its tested failure load) |
| Three trees, triangle deck | 500, 480, 520 mm, 3.6 m apart | 2.6 m | 14.5 m2, corners cut | 6 x TAB 6x12 | 12.2 kN (2.9 x) |
| Four trees, square deck | 460 to 520 mm, 3 m square | 2.8 m | 17.6 m2 | 4 x TAB 6x12 | 15.9 kN (2.2 x) |
| One tree with knee braces | 600 mm beech | 2.2 m | 6.2 m2 | 4 x TAB 6x12 (2 under the beams, 2 brace shoes) | 7.1 kN (5.0 x) |

The four-tree preset comes up a stair with closed risers; the others have a
ladder. Every value stays editable in the property view: tree positions,
diameters, taper and lean, the bolt type, beam and joist sections, the
growth gaps, bracket travel, railing, stair.

## How it is built

- **Tree bolts** (TAB, treehouse attachment bolt) leave the trunk radially
  and horizontally. The coarse thread is in the trunk and the 3 in collar is
  sunk flush with the bark; the perch carries the bracket, a washer and a nut.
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

No part overlaps another; only the bolts go into their own trunks. FreeCAD
drills the trunks for the bolts and the nuts for the perches.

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

The bolt loads come from a lever-rule estimate. Each 100 mm cell of deck
goes along its joist line to the beams under it, then along each beam to
its bolts and brace tops. That is enough to choose hardware; it is not an
engineering calculation.

## What it does not do (yet)

- No beam or joist span check: the span tables were not verified.
- No wind, snow or sway analysis. No posts to the ground, cable suspension
  or GTS-style triangles on several trees.
- No cabin or roof. In Sweden a treehouse with walls and a roof can count
  as a building (Boverket cites a court case); check the planning rules.
- An arborist should look at the trees before anything is built.

## Commands

- **Treehouse platform** (`Canopy_New`): pick a preset.
- **Bill of materials** (`Canopy_Bill`): prints the bolt loads, the timber
  by section and length, the bolts and brackets, and the warnings in the
  report view. It can also save them as CSV.

## Tests

`python3 -m pytest tests` runs the pure tests (49).
`tests/run_freecad_tests.sh` then runs the headless and GUI tests against
the Flatpak FreeCAD, in a throwaway FreeCAD home under `tests/out/fchome`.
See [CLAUDE.md](CLAUDE.md) for the measured results.

## Licence

LGPL-2.1-or-later (see `LICENSE`).
