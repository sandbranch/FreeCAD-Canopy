# Canopy: FreeCAD workbench for treehouse platforms and tree houses

## Scope

Treehouse platforms and tree houses among one to four trees:

- trees as measured: sections, ovals, lean, forks; positions from tape
  distances
- per tree: tree attachment bolts, tree screws, a cable from a bolt above,
  or posts beside the tree
- brackets, one tree static and the rest floating
- beams, joists, deck, railing, ladder or stair
- an optional cabin: wall framing, sheathing, a gable or shed roof
- a bill of materials, the loads (with the cabin and roof snow), the rule
  checks and notes

Standalone: no dependency on the Dome workbench, whose pure geometry helpers
(`vec.py`, the `convex()` half-space solver) are copied here, not imported.

David asked for it on 2026-12-08 ("should we do a freecad-canopy workbench
for tree houses? If you think it is a good idea, you can start it over
night"). Step 1 was built that night.

## Status

### Step 1 done (2026-12-08)

The facts come from `docs/treehouse-engineering.md`: research with sources,
each marked checked or search summary. The 6x12 HD TAB figures were checked
on the maker's page that night.

**Code (`freecad/canopy/`):**

- `hardware.py`: bolt table (perch, thread, collar, usable length, tested
  failure load or rated capacity, with sources), beam and joist sections,
  densities, live load, weak species.
- `convex.py`, `vec.py`: copied from Dome.
- `model.py` (pure Python): `Tree`, `Spec`, `build()` giving a `Canopy` with
  parts by kind (Trees, Bolts, Brackets, Beams, Braces, Joists, Deck,
  Railing, Stair).
  - It also gives the bolt places, the beams, the deck outline, the loads,
    the warnings and the bill of materials.
  - `PRESETS` holds the four presets; `report()` prints all of the above.
  - Every part is an exact convex polyhedron.
- `features.py`: `Canopy` (every value as a property: four tree groups,
  presets in `onChanged`) and one `CanopyPart` per kind. The trunks are
  drilled by their own bolts, the nuts and washers by their perches.
- `commands.py` (`Canopy_New`, `Canopy_Bill` with CSV), `viewproviders.py`,
  `init_gui.py`, `resources/icons/canopy.svg`.

**Layout decisions (measured, not guessed):**

- Beams pass beside the trunks. Each beam's inner face is set by the
  largest trunk section beside it over its whole height (`support()` of the
  frustum clipped to that height), plus the growth gap. Leaning trees
  therefore push the beam out.
- Two trees: a beam each side. Three: a beam outside each edge.
  - The first try stopped the beams 150 mm past the trees. That left 2.56 m2
    of the two-tree deck with no beam under its joist line.
  - Beams now run to the deck outline, stopping short of every other beam's
    inner face by the travel plus 10 mm, so each beam can still slide.
- Four trees: beams on edges 0 and 2 only. With a beam on every edge, the
  two beams parallel to the joists carried 0 kN.
- Three trees: the deck corners are cut 600 mm past each tree centre.
  - Sharp corners left 0.65 m2 past the beam ends.
  - At 450 mm the top trunk's opening reached the rim (no header fitted).
  - At 600 mm, 0.14 m2 past the beam ends remains. The rim carries it to the
    nearest beam end; the warning starts above 0.25 m2.
- Headers are skipped where an opening reaches the rim (the rim closes it).
- Loads: lever rule, 100 mm cells, along joist lines to the beams, then
  along the beams to bolts and brace tops. The test `test_loads_add_up`
  checks that the sum equals area x 3.1 kPa plus the self weight.

**Verification (2026-12-08):**

- `python3 -m pytest tests`: 49 passed. They cover:
  - exact pairwise overlap on all four presets and on a leaning, tapering
    pair (only bolt-in-own-trunk and nut-on-own-perch are allowed);
  - beams, brackets and braces outside the trunk grown by the growth gap
    (minus 1 mm for the 24-gon's corners);
  - joists and deck outside the trunk grown by the deck gap;
  - one static tree; bolts radial and horizontal; beams resting on their
    brackets; floating slot widths; railing gaps and height; stair rise
    under 197 mm with closed risers; braces making triangles;
  - each rule warning on a spec built to trigger it; the bill of materials.
- Mutation check: a negative growth gap gives 4 beam-trunk clashes and 38
  overlaps; with the allowed pairs switched off, 20 overlaps
  appear (bolts in trunks, nuts on perches). So the checks can fail.
- FreeCAD 26.3 headless (`tests/fc_headless_test.py`), interference
  measured as OCCT common volume over every pair of solids whose boxes meet:

  | Run | Valid solids | Interference | Pairs |
  | --- | --- | --- | --- |
  | Two trees | 200 | 0.0000 mm3 | 622 |
  | Three trees | 264 | 0.0000 mm3 | 898 |
  | Four trees | 257 | 0.0000 mm3 | 811 |
  | One tree | 163 | 0.0000 mm3 | 508 |
  | Two leaning trees | 193 | 0.0000 mm3 | 786 |

  - The two leaning trees rightly warn that the 3x9 perch is too short
    (220 and 224 mm needed, 203 usable).
  - The trunks are drilled, and the document saves, reopens and rebuilds.
- GUI under xvfb (`tests/fc_gui_screenshot.py`): 11 pictures, all looked
  at; copies in `docs/images/`.
  - **Clipping trap:** after `fitAll()` and a camera move, the off-screen
    render kept the last frame's clipping planes (near plane 7.9 m) and cut
    a trunk top. Setting `nearDistance` and `farDistance` on the camera
    after `updateGui()` fixed it. A further camera with a narrower lens made
    it worse.

**Environment notes:** as Dome:

- Flatpak FreeCAD 26.3, with `FREECAD_USER_HOME=tests/out/fchome` (never
  answer the version migration dialog).
- Memory capped with `systemd-run --user --scope`.
- `timeout`, not `pkill -f`.

**Open after step 1** (what step 2 did with each is below):

- Push and a forge repository: not done; David decides. (Since then the
  repository is public on GitHub, sandbranch/FreeCAD-Canopy.)
- No beam or joist span check (no verified span table: AWC DCA 6 snippets
  were garbled; a Swedish C24 table would do).
- Posts to the ground, cable suspension, GTS triangles on several trees.
- Wind and sway; floating travel from tree height (the Bradley FE trend).
- A cabin and roof on the platform (in Sweden that can make it a
  building).
- Railing posts at a triangle's acute corners are mitred wedges; fine as
  solids, odd to cut.

### Step 2 done (2026-12-09): attachments, measured trees, a cabin

David asked: "For canopy, lets look at both tree houses as well as
platforms on trees. And tree friendly attachment systems." Then, the same
day: "Because of the way that trees grow organically, can we make canopy
be adjustable to organic location and shapes of the trees it builds on?"

**Facts** (sources in the docs; a research subagent read the pages, I
read the Bartlett PDF and searched the fork rule myself):

- `docs/swedish-rules-for-tree-houses.md`: the law changed on 2025-12-01
  (Lag 2025:974): no more friggebod and attefallshus, one komplement-
  byggnad rule: 30 m2 and a 4.0 m ridge inside a detaljplan, 50 m2 and 4.5
  m outside, 45 / 65 m2 in total, 4.5 m from the boundary unless the
  neighbours agree, no anmälan. A roofed tree house is a building: PBL 1
  kap. 4 § and Nacka MMD P 6951-16 (a 6 m2 tree hut on two trees and two
  posts, ridge about 4 m above the ground). Lekstugor are buildings. No
  size threshold for playhouses found. Altan rules (1.8 / 1.2 m) and the
  duty to meet the rules without bygglov, all verified with URLs.
- `docs/tree-attachment-and-patents.md`, new section: GTS screw sizes,
  wood classes and lever arm; cable facts (no sizes on any treehouse page;
  PFEIFER wire rope breaking forces, the Machinery Directive's factor 5,
  DIN 1480 turnbuckles); footings 50 to 70 cm (thetreehouse.shop); root
  protection 12 x stem diameter (BS 5837 via the Woodland Trust; ISA the
  same ratio); no Swedish frost depth figure found; included bark is weak
  (Bartlett, Wikipedia) but **no published bolt-to-fork distance exists**
  that I found: `ForkClearance` (one stem diameter) is an assumption.

**Code:**

- `model.py`:
  - `Section` and `Tree.sections` / `Tree.stems` / `included_bark`; the
    trunk is `trunk_pieces()`: the convex hull of each pair of sections
    (`hull_planes`: every side facet holds an edge of one 24-gon and the
    other's furthest vertex square to it), or the old frustum when there
    are no sections, so step 1 results are unchanged. Everything that used
    the frustum (beam planes, bolt bark distance, deck openings, the gap
    tests, the cabin) works on the pieces.
  - `Tree.attach`: tree bolt, tree screw, cable, posts (`H.ATTACH`).
    `BoltPlace.role` (bracket, brace, cable) and `.hw` (per-bolt hardware);
    `PostPlace`; beam supports are keyed `("bolt", id)` or `("post", id)`.
  - Seven new kinds: Cables, Posts, Footings, Walls, Sheathing, Roof,
    Roofing. `Canopy.notes` holds advice that is not a rule break (padded
    slings, cable TAB loading, root zones, frost, permits).
- `cabin.py`: walls 1 to 4 counter-clockwise from the wall facing -e2
  (e1 = the first beam). Walls 1 and 3 run full width with corner posts;
  2 and 4 between them. Every stud, plate and board of a side wall is cut
  by the roof's underside planes, so raked tops are exact convex parts
  (the gable's two planes together are still convex below). Openings:
  king studs, lintel, sill, cripples; a ridge post in each gable that
  turns into a cripple over a door. Roof holes round trunks: headers
  across the slope, side trimmers down it, boards and roofing stopping on
  them.
- `survey.py`: `locate()` (first guess by trilateration, then
  Gauss-Newton, RMS residual; tree 1 at the origin, tree 2 on the compass
  bearing), `place_trees()` (centres at the tape height, so leaning trees
  keep their base offsets), CSV read and write.
- `hardware.py`: the screw, cables, turnbuckles, root factor, roofing load
  (0.15 kN/m2, assumed), Bradley's sway curve.
- FreeCAD: per tree `Attachment` and `IncludedBark`; `Sections` (CSV
  lines stored in the document) and `SectionsFile`; `TreeDistances`,
  `SurveyHeight`, `Bearing`, `SurveyMirror`, `SurveyResidual`; cable,
  post, cabin and `GroundSnow` properties; `Notes`. A tree's pieces are
  fused before drilling; eye nuts are drilled by their perches (the first
  headless run found 2 x 33,830 mm3 of eye in perch: the drill only
  looked at Bolts, and the eyes are Cables).

**Decisions (measured):**

- The cable hangs plumb from an eye on a TAB `CableHeight` (1.6 m) above
  the beam top, at the beam's centre plane, so the TAB is in shear at
  rest; the deck opening round that trunk grows to hold the beam fitting
  and `CableSway` (100 mm) round the cable. The turnbuckle sits 300 mm
  above the deck, where it can be reached. With 8 mm rope the cable preset
  was at 9.3 kN against 34.8 / 5 = 7.0: it uses 10 mm (10.9 kN allowed).
- Posts stand `PostOffset` (1 m) along the beam each side of the tree,
  as wide as the beam, so the beam's growth gap covers them. Knee braces
  only toward the tree, cross braces on the face away from it, so the two
  never meet. For the round-the-trunk preset, `BeamSpread` (700 mm)
  moves the beams off the trunk: with the beams hugging it the joists
  would cantilever 1 m past a 0.8 m backspan.
- Two-tree house: with 4.8 m between trees and a 1.2 m end margin the
  TAB 6x12s were at 1.7 x their failure load; 4.4 m, 0.9 m and S0 1.5
  (Stockholm) give 2.1 x. Its ridge is 5.0 m above the ground: over the
  4.0 m limit, and the report says so.
- The shed roof's low eave is over wall 1: a 1.7 m door there overran
  the 1.9 m wall (the check fired in a test spec), so doors go in a
  higher wall.
- Roof holes: the boards first stopped on the next full rafters, a hole
  about 1.2 m square round a 0.45 m trunk (seen in the picture). Side
  trimmers fixed it; the hole is now the gap plus half a trimmer.
- Automatic travel: twice Bradley's sway at the bolt height (two trees
  moving apart): 50 mm at 2 m, the same as the old assumed default.
- Loads: characteristic values added up (no combination factors). The
  cabin's weight and roof snow are spread over its floor cells, then the
  lever rule as before. The 3.1 kPa live load already allows for "a
  structure on it" (Treehouse Supplies), so adding the cabin's weight is
  on the safe side.

**Verification (2026-12-09):**

- `python3 -m pytest tests`: 111 passed, 62 new: 22 in `test_step2.py`
  and 40 from the four new presets in the preset fixtures. Exact pairwise overlap and trunk gaps
  (growth gap for beams, brackets, braces, cables, posts, footings; deck
  gap; cabin gap for walls, sheathing, roof) on every preset, an oval
  leaning trunk, the forked tree, a trunk through a shed roof, a trunk
  through a gable ridge; loads adding up with the cabin and snow; the
  triangulation recovering four known trees exactly, spreading tape
  errors, and a leaning tree placed at the tape height; the CSV round
  trip; every new warning triggered by a spec built for it.
- Mutation checks: the roof against the trunk grown 60 mm past the cabin
  gap clashes in 6 places; the organic preset with a negative growth gap
  clashes in 6.
- FreeCAD 26.3 headless, OCCT common volume over every pair of solids
  whose boxes meet:

  | Run | Valid solids | Interference | Pairs |
  | --- | --- | --- | --- |
  | Two trees | 200 | 0.0000 mm3 | 622 |
  | Three trees | 264 | 0.0000 mm3 | 898 |
  | Four trees | 257 | 0.0000 mm3 | 811 |
  | One tree with knee braces | 163 | 0.0000 mm3 | 508 |
  | Two-tree house with a cabin | 328 | 0.0000 mm3 | 1398 |
  | One tree on posts, round the trunk | 173 | 0.0000 mm3 | 527 |
  | Two trees, one on a cable | 212 | 0.0000 mm3 | 642 |
  | Organic trees, measured | 200 | 0.0000 mm3 | 884 |
  | Two leaning trees | 193 | 0.0000 mm3 | 786 |
  | Organic trees, taped (CSV sections, one distance and a bearing) | 200 | 0.0000 mm3 | 888 |
  | One-tree house on posts, shed roof, trunk through it | 293 | 0.0000 mm3 | 1299 |

  The taped trees land 4015.000 mm apart as taped; the document saves,
  reopens and rebuilds. `Mesh.crossSections` on a cylinder mesh gave one
  closed polyline per plane (73 points): sections from a scanned trunk are
  possible (not built).
- GUI under xvfb: 12 new pictures, all looked at; copies in
  `docs/images/` (`canopy_house*.png`, `canopy_posts*.png`,
  `canopy_cable*.png`, `canopy_organic*.png`, `canopy_roof_*.png`). Fixed
  from them: the oversized roof hole. The step 1 pictures render as before.

**Open:**

- Railing along a cabin wall stands 0.3 m in front of it on the house
  preset: drop the railing where a wall is close.
- The gable ridge always runs along the first beam and the shed always
  falls to wall 1: no ridge direction choice yet.
- No span checks (joists, beams, rafters, lintels), no joist uplift check
  for long cantilevers, no wind.
- Bolt heights follow the beam; the report gives the ovality and warns on
  unsound sections and forks, but does not move a bolt to a better spot.
- Sections from a scanned mesh or point cloud (`Mesh.crossSections`).
- Documents saved in step 1 get the new properties on restore but not the
  seven new part objects.
- No published bolt-to-fork distance, no rating for an eye nut on a TAB
  perch, no Swedish frost depth figure; the roofing load is assumed.
