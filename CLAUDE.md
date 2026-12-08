# Canopy: FreeCAD workbench for treehouse platforms

## Scope

Treehouse platforms among one to four trees:

- trees
- tree attachment bolts
- brackets, one tree static and the rest floating
- beams, joists, deck, railing, ladder or stair
- a bill of materials, the bolt loads and the rule checks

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

**Open:**

- Push and a forge repository: not done; David decides. `package.xml`'s
  repository URL is a placeholder by analogy with Dome.
- No beam or joist span check (no verified span table: AWC DCA 6 snippets
  were garbled; a Swedish C24 table would do).
- Posts to the ground, cable suspension, GTS triangles on several trees.
- Wind and sway; floating travel from tree height (the Bradley FE trend).
- A cabin and roof on the platform (in Sweden that can make it a
  building).
- Railing posts at a triangle's acute corners are mitred wedges; fine as
  solids, odd to cut.
