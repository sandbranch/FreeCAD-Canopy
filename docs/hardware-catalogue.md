# Tree attachment hardware you can buy (researched 2026-12-09)

The goal: let a user pick a commercially available tree attachment product
and have Canopy use that product's published dimensions and ratings. This
file gathers the facts only; no code was changed.

Builds on [tree-attachment-and-patents.md](tree-attachment-and-patents.md),
[connectors-and-play-safety.md](connectors-and-play-safety.md) and
[treehouse-engineering.md](treehouse-engineering.md); facts already
recorded there are referred to, not repeated.

Labels on every number:

- **verified**: read on the maker's own page, PDF or drawing in this
  session.
- **verified (crawl, 2026-12-09)**: read on the maker's own live page in a
  follow-up session the same day, fetched through a Crawl4AI service (the
  page itself, or the shop's own Shopify product JSON, which carries the
  same product text, variants and prices). Pictures were downloaded and
  looked at.
- **snippet**: from a web search summary only; the page itself was not
  read. Treat as a lead, not a fact.
- **derived**: plain arithmetic on verified figures (for example overall
  length minus perch minus collar). No other estimates are made here.
- **not published**: looked for and not found on the maker's pages read.

Inch values are converted at 25.4 mm. "Collar" and "boss" are the same
part (makers use both words).

**Access problems on 2026-12-09.** Three of the makers run Shopify shops
that answered HTTP 429 (too many requests) to every fetch, by curl and by
the web fetch tool, all session: treehousesupplies.com, thetreehouse.shop
and store.beinatree.com (Nelson), also tentsile.com and the Tree Top
Builders product list. The browser extension was not connected. Their
product pages could therefore not be read, and most numbers for those
makers below are **snippets**. A later session should read those pages
(one fetch at a time, not in a loop) and promote or correct each snippet.

**Follow-up the same day (crawl).** All of those shops answered through the
crawl service, one request per page: Treehouse Supplies, TheTreehouse.Shop
(now a Shopify shop with English pages under /en/), store.beinatree.com,
tentsile.com and the Tree Top Builders site (moved to
https://treetopbuilders.net/pages/...). No page stayed blocked. Values read
there are tagged **verified (crawl, 2026-12-09)**; snippets that turned out
different are corrected and say so; snippets not found on the maker's pages
keep their snippet tag.

## Who makes what (the makers and how they relate)

| Maker | Country | Products found | Source |
| --- | --- | --- | --- |
| Tree Top Builders (Exton, PA) | US | builder; designs and sells custom brackets; refers buyers of bolts to Treehouse Supplies | verified: https://www.treetopbuilders.net/fasteners/ and its "SHOP DIY" link to https://www.treehousesupplies.com/ |
| Treehouse Supplies, Inc. (Exton, PA) | US | TABs 1x9, 3x9, 6x12, 6x12 HD, 3x4 HD, CoreTAB (the 1x6 only as a sold-out "scratch and dent" item); brackets; TISS struts, cables, suspension anchors; drill bit kits | verified address in its install guide (below); product pages verified (crawl, 2026-12-09) |
| Out 'n' About Treesort, Michael Garnier (treehouses.com, store treehouseparts.com) | US | Garnier Limb (GL) bolts, sliding and fixed brackets, knee braces, bits, lags, suspender | verified: https://treehouses.com/new-parts/ |
| Nelson Treehouse and Supply (store.beinatree.com) | US | Tree Fort, Short, Standard Limb (SL), Heavy Limb (HL) and Paddle TABs, pilot bits | verified (blog): https://nelsontreehouse.com/blog/hardware-highlight-tab ; store verified (crawl, 2026-12-09) |
| TreehouseBrackets.com, a division of TyCa Industries LLC (Lincolnton, NC) | US | TABs C1/C3/C6, PRO 1.75 in TAB, static and floating brackets, knee braces, lags, kits | verified: https://www.treehousebrackets.com/ |
| TheTreehouse.Shop (Schliersee, Bavaria) | DE | GTS tree screws Allstar 2.0, Top 2.0, Friend 2.0, Free 2.0, Side, Safety 2.0; GTS+ BackUp and Cable; beam brackets fixed and dynamic; strut connectors | earlier verified pages (tree-attachment-and-patents.md); product pages verified (crawl, 2026-12-09) |

Tree Top Builders and Treehouse Supplies: the Tree Top Builders site footer
says "A Treehouse Group Company" and its shop links go to Treehouse
Supplies (verified, https://www.treetopbuilders.net/). Its "Plans &
Supplies" page calls Treehouse Supplies "a partner company with over 30
treehouse plans and all of the tree fasteners and hardware that we use"
and says "we use the exact same fasteners & hardware" (verified (crawl,
2026-12-09), https://treetopbuilders.net/pages/plans-supplies). The wording
"exclusive source" and that both were founded by Dan Wright were not found
on the pages read; still snippet only. So the Tree Top Builders bolts are
the Treehouse Supplies bolts.

No other maker of tree bolts or brackets was found in Sweden, the Nordics,
the UK or France. Swedish searches ("trädhusskruv", "trädhus bult")
returned only general screw retailers. French searches returned advice
articles only. TheTreehouse.Shop calls itself the only maker in Europe
(snippet, its own claim; not checked further).

## 1. Tree Top Builders

From https://www.treetopbuilders.net/fasteners/ (verified):

| Item | Value | Source |
| --- | --- | --- |
| Steel | "Most are made of 4140 steel", after designs by Charley Greenwood, P.E. | verified |
| Range of loads | TABs "that can support loads from 2,000 to 25,000" (unit not stated on the page; pounds by context) "when properly installed and backed up as necessary" | verified |
| HL models | "designed for up to 44,000 on one tree house attachment point" | verified |
| Smallest bolt they use | 1 in diameter | verified |
| Large lag bolts | "1" in diameter and up, which are typically 12" long"; "1" and 1 1/4" bolts readymade" | verified |
| Brackets | made in their own welding shop, mostly custom, quoted case by case from a drawing | verified |
| Per-model sizes, drilling, ratings | not published on the Tree Top Builders site; it points to the Treehouse Supplies shop | verified (absence) |
| Standard sizes they use | 3x9 and 6x12; 1 in collars "seldom" | verified (crawl, 2026-12-09), stated on the Treehouse Supplies TAB page FAQ: "Tree Top Builders ... seldom uses 1" collars for construction, except in rare situations. The 3x9 and 6x12 TABs are their standard." |

Their per-model data is therefore the Treehouse Supplies data in section 2.

## 2. Treehouse Supplies

### The naming, from the maker's own install guide

The "TREEHOUSE SUPPLIES TAB Bolt Powder Coated Installation Guide", a copy
of the maker's guide on manuals.plus (published there 2023-07-28, updated
2026-03-24), was downloaded and its drawings looked at
(https://manuals.plus/treehouse-supplies/tab-bolt-powder-coated-manual.pdf,
verified). It gives the anatomy for every model:

- "STEM: 6" on all our TABs"; "BOSS: can be 1", 3", or 6""; "PERCH: can be
  6", 9", or 12""; a TAB nut keeps the bracket on the perch.
- So the model name "AxB" is boss (collar) length A by perch length B. This
  is the reading of the drawing; the guide does not say it in one sentence.
- The stem is two parts: 2 in of smooth stem behind the collar, then 4 in
  of coarse thread.
- Drilling, three steps: the collar with a 3 in self-feeding bit, the
  smooth stem 2 in deep with a 1-1/8 in auger, the coarse thread 4 in
  deeper with a 1 in auger (standard TABs); 1-5/8 in and 1-1/2 in augers
  for the heavy-duty TABs.
- Softwoods (pine, fir, spruce, cedar, redwood): the 1 in auger may do the
  whole stem. Very hard woods (hickory, pecan, maple): ream the coarse
  section with a 1-1/16 in auger.
- "Installing the boss on our 3x9 and 6x12 TABs further than the initial
  halfway recommendation ... may increase the load-carrying capability."

### TAB dimensions

In this table **crawl** means verified (crawl, 2026-12-09) on the product
pages: "Treehouse Attachment Bolt (TAB) - Powder Coated (SD)" (one page with
a spec list each for the 1x9, 3x9 and 6x12,
https://www.treehousesupplies.com/products/tab-powder-coated), "6x12
Heavy-Duty Treehouse TAB", "3x4 Heavy-Duty Treehouse TAB" and "CoreTAB
1.75" x 15"". The product pages call the part inside the tree the
"spindle" and give its diameter.

| Model | Perch d | Perch total / usable | Collar d x length | Collar sunk | Smooth stem | Coarse thread | Overall | Bits (collar / smooth / thread) | Tree penetration |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1x6 | 1.25 in (snippet; no product page now, only a sold-out "TAB 1X6 - SCRATCH AND DENT" listing without sizes) | 6 in / not published | 3 in x 1 in (guide drawing, verified) | 1 in (verified) | 2 in, 1-1/8 bit (verified) | 4 in, 1 in bit (verified) | 13 in (derived) | 3 in / 1-1/8 / 1 in (verified) | about 7 in (verified) |
| 1x9 | 1.25 in (crawl); spindle 1.22 in (crawl) | 9 in / 8 in (crawl) | 3 in (crawl) x 1 in | 1 in (verified; page "Recommended Embedded Collar Depth: 1"", crawl) | 2 in (verified) | 4 in (verified); page 4 to 5 in of coarse threading (crawl) | 16 in (snippet; 16 derived) | as 1x6 (verified) | about 7 in (verified) |
| 3x9 | 1.25 in (crawl); spindle 1.22 in (crawl) | 9 in / 8 in (crawl) | 3 in (crawl) x 3 in | 1.5 in, "initial halfway" (verified); page 1.5 to 2 in (crawl) | 2 in (verified) | 4 in (verified); page 4 to 5 in (crawl) | 18 in (snippet, the 3x9 HP; 18 derived) | as 1x6 (verified) | about 7.5 in (verified) |
| 6x12 (SD) | 1.25 in (crawl); spindle 1.22 in (crawl) | 12 in / 11 in (crawl) | 3 in (crawl) x 6 in | 3 in, halfway (verified); page 3 to 4 in (crawl) | 2 in (verified) | 4 in (verified); page 4 to 5 in (crawl) | 24 in (derived) | as 1x6 (verified) | about 9 in (verified) |
| 6x12 Heavy-Duty | 1.75 in, spindle 1.72 in (verified 2026-12-08, treehouse-engineering.md; crawl) | 12 in / 11 in (verified 2026-12-08; crawl) | 3 in x 6 in | 3 in in the drawing (verified); page says 3 to 4 in (verified 2026-12-08; crawl) | 2 in, 1-5/8 bit (verified) | 4 in, 1-1/2 bit (verified); page 4 to 5 in (crawl) | 24 in (derived) | 3 in / 1-5/8 / 1-1/2 in (verified) | not published |
| 3x4 Heavy-Duty | 1.75 in (crawl) | 4 in / not published | 3 in x 3 in (crawl: "3" diameter and 3" long collar") | 1.5 in (verified, drawing) | 2 in, 1-5/8 bit (verified); page "6" long stem" in all (crawl) | 4 in, 1-1/2 bit (verified) | 13 in (crawl: "13" total length"; 6 + 3 + 4 = 13 derived) | 3 in / 1-5/8 / 1-1/2 in (verified) | about 7 in (snippet) |
| CoreTAB 1.75 x 15 | 1.25 in (crawl) | 9 in / 8 in (crawl) | 1.75 in (crawl) x not published | 2 in (crawl) | not published | spindle 1.5 in (crawl; the description text says "a 1.75" diameter stem"); 4 to 5 in of coarse thread (crawl) | 15 in (name) | page: 1-5/8 in auger in hardwood, 1-1/2 in in very soft woods; the CoreTAB bit kit is exactly those two augers (crawl) | not published |

- Thread pitch: "4 threads per inch", verified (crawl) on the 3x4 HD page,
  the only product page that states it. The nut: the TAB pages say "Comes
  with nut on outside end (fits in 1⅞" socket)"; the 6x12 HD installs with
  a 2-5/8 in socket (crawl). The nut thread on the perch: not published by
  Treehouse Supplies (kits pair the CoreTAB with a "1-1/4"-12 TAB nut",
  snippet, not on the pages read).
- Pre-drill on the product pages differs from the install guide: 1-1/8 in
  auger in hardwood and 1-1/16 in in "very soft woods" for the 1x9, 3x9 and
  6x12; 1-5/8 in and 1-1/2 in for the 6x12 HD and the CoreTAB (crawl). The
  guide says 1 in for softwoods and 1-1/16 in to ream very hard woods
  (above). Both are the maker's.
- Steel: "Made of heat-treated steel", "Tensile Strength: 143,000 PSI" on
  the 1x9, 3x9, 6x12 and 6x12 HD spec lists (crawl); grade not published by
  Treehouse Supplies; Tree Top Builders says most such bolts are 4140
  (verified, above). CoreTAB: tensile strength 63,800 PSI (crawl; confirms
  the snippet). Only powder coated TABs are in the shop's product list now
  (no raw TABs).
- Brackets: "Only 1¼" brackets will work with TABs" and "Only 1¾" brackets
  will work with HD-TABs" (crawl). The HD page adds: "We do not recommend
  using the HD-TAB 3x4 with our floating bracket. It is too short to allow
  for proper movement." (crawl).
- Ratings: no formal ratings ("Our Tree Attachment Bolts (TABs) are not
  assigned specific weight ratings", crawl). The TAB page says they are
  "engineered to hold between 1,500 lbs to over 10,000 lbs depending on the
  bolt specifications, tree type and leverage applied"; its FAQ says "The
  smallest TABs with 1" collars, such as our 1x6 or 1x9 TABs, have been
  tested at 2,000 [to] 12,000 pounds each, based on the type of tree" and that
  the smallest tree seen used is 10 in (all crawl). Failure in oak 1x9
  3,000 lb, 3x9 4,500 lb, 6x12 8,000 lb (verified 2026-12-08 on the
  hardware FAQ, see treehouse-engineering.md); none published for the HD,
  3x4 HD, 1x6 or CoreTAB. CoreTAB: "Ideal for supporting structures up to
  100 square feet" (crawl; corrects the snippet's "rated for").
- Prices, USD (crawl): powder coated TAB 1x9 136.45, 3x9 173.95, 6x12
  241.95; 6x12 HD 426.45; 3x4 HD 278.45; CoreTAB 94.00 (powder coated is
  the only CoreTAB now; the snippet's raw CoreTAB at 85.99 / 90.95 is not in
  the shop's product list). Standard TAB installation kit 393.95 to 430.95
  by length of water level tube (sold out that day; 1 in, 1-1/8 in and
  1-1/16 in ship augers, 3 in Speedbor, 3/4 in ratchet, 1-7/8 in socket);
  drill bit rental kit 293.45; single bits 7/8 in 37.95, 1 in 66.95,
  1-1/16 in 67.95, 1-1/8 in 70.45, 3 in Speedbor 103.95; HD bit kit
  325.45; CoreTAB bit kit 210.00 (all crawl).
- Shipping: free shipping over USD 650 "applies only to the contiguous
  United States"; "International orders may be subject to duties & taxes by
  the receiving country"; transit "4-8 days for the west coast or
  international" after dispatch; the shop's country selector lists Sweden
  (SEK) and the other EU countries (all crawl). The cost of shipping to
  Sweden was not read (it shows only at checkout).

### Brackets, struts, suspension

| Item | Published facts | Source |
| --- | --- | --- |
| Universal Floating Bracket (BRK-FLT-UNI-V2) | 3/8 in A36 steel base plate, powder coated; 1/4 in steel uplift arrestor; 1/2 in UHMW pad that lets the fastener "displace in any direction horizontally"; four 5/16 x 4 in structural screws included; the arrestor "window" fits the SD TABs (CORE, 3x9, 6x12), the 1.25 in lag bolts, the 1.75 in HD TABs and the SD TAB Extensions; USD 135.00, shipping weight 6.8 kg. Slot length or travel: not published | verified (crawl, 2026-12-09), https://www.treehousesupplies.com/products/universal-floating-bracket (shop product JSON) |
| 1.25 in Static Pipe Bracket (BR-P1.25) | "no-weld" design; slides onto the Standard TABs and 1-1/4 in lag bolts; "will only allow movement in one direction where the floating allows 360 degree movement"; USD 49.45. Plate thickness and sizes not published | verified (crawl, 2026-12-09), product JSON |
| Standard brackets (SD, for 1.25 in perches) | collection exists; the list also has 1.25 in knee brace, double knee brace and pipe suspension brackets and a 1.75 in HD static bracket and HD double knee brace; sizes not read | collection page not fetched; product names verified (crawl, 2026-12-09) in the shop's product list |
| TISS Suspension Anchor Kit SD / HD | SD "is compatible with our 6x12 SD TAB": SD TAB support end, universal suspension bracket, 5 ft thimbled eye 1/2 in wire rope sling, 5/8 in shackle, 7/8 x 12 in turnbuckle, 1.25 x 8 in lag bolt; USD 424.95. HD fits the 6x12 HD TAB, same sling, shackle and turnbuckle with a 1.25 x 15 in lag; USD 484.95. Ratings: not published | verified (crawl, 2026-12-09), product JSON |
| TISS Strut Kit SD / HD | SD: 24 in strut body, SD TAB support end, universal suspension bracket, 1.25 x 8 in lag, 7/8 in LH and RH turnbuckle ends and jam nuts, two grade 5 3/4-10 x 3-1/2 in bolts with locknuts and four washers; USD 485.95. Rating: not published. "The support end of a TISS Kit uses up a couple of inches of Perch real estate, so it is better to use it on a 12" perch" | verified (crawl, 2026-12-09), product JSON |
| TISS TAB Extender | install guide: at least 3 in of perch exposed beyond the bark | verified 2026-12-08 (treehouse-engineering.md) |
| Extra cable kits, 6 to 30 ft | "1 main 3/8" diameter cable rated at 14,400 lbs"; "typically for commercial installations where three or more cables have been specified"; "We cannot provide loads or other engineering data"; USD 107.95 (6 ft) to 165.95 (30 ft) | verified (crawl, 2026-12-09), https://www.treehousesupplies.com/products/standard-extra-cable-kits-6-to-30 |
| When to add struts or cables | not needed on anything smaller than a 6x12 TAB on a new build; upgrade the bolt first: "Lag Bolt to CORE TAB, CORE TAB to 3x9, then 3x9 to a 6x12" | verified 2026-12-09 (tree-attachment-and-patents.md); upgrade order verified (crawl, 2026-12-09) on the TISS kit pages |

## 3. TheTreehouse.Shop (GTS), Germany

The Allstar 2.0 figures verified earlier are in
tree-attachment-and-patents.md (shaft 40 mm, cylinder 74 mm, 36 mm auger
20 cm deep, 74 mm Forstner 8 cm deep, rated at an 11 cm lever arm,
vertical 1,500 to 3,800 kg, horizontal 500 to 1,300, pull-out 500 to
1,000; species classes; excluded species). The first pass this session had
only snippets (all pages HTTP 429); the follow-up read every product page
through the crawl service (English pages,
https://thetreehouse.shop/en/products/baumhaus-schraube-gts-allstar and the
like, plus the FAQ at https://thetreehouse.shop/en/a/faq). Each page gives
its ratings "when loaded in the centre of the shank" at a stated lever arm,
as "guidelines", and says "The load capacity should never be pushed to its
limits!". Drilling depths are from the FAQ table. "Crawl" below means
verified (crawl, 2026-12-09); prices are in EUR, tax included.

| Model | Shaft | Other dimensions | Drilling | Rating | Price | Source |
| --- | --- | --- | --- | --- | --- | --- |
| Allstar 2.0 | 40 mm (verified earlier; crawl) | cylinder ("Cylinder HL") 74 mm with "four fine grooves" marking the depth; weight 6,980 g with hex nut (crawl; corrects the snippet's 7.03 kg); delivered with an M30 hex nut and greased washer (crawl). "Shank length 185 mm", "anchored about two thirds into the tree" and a pivot about 11 cm inside the tree: not on the page (still snippet) | 36 mm auger 20 cm deep (at least 16 cm), 74 mm Forstner 8 cm (at least 4 cm); the shallower cylinder costs about 15 % of the capacity (crawl, FAQ) | at an 11 cm lever arm: vertical 1,500 to 3,800 kg, horizontal 500 to 1,300, pull-out 500 to 1,000; "1,500 kg in softwood and up to 3,800 kg in hardwood (e.g. oak)"; for trunks of 35 cm and more (crawl; corrects the snippet's "at least 2.0 t in hardwood") | 221 | crawl |
| Top 2.0 | 40 mm, with a "Top Plate" bearing on the trunk (bark removed under it) | for trunks 30 to 35 cm; 4,550 g with nut; screws on opposite sides of a trunk under 40 cm must be offset 10 to 20 cm in height | 36 mm auger; the page says 17 cm deep, the FAQ table 17.5 cm | at an 11 cm lever arm: vertical 900 to 2,100 kg, horizontal 400 to 700, pull-out 400 to 800; "should mainly be loaded vertically" | 199 on sale, regular 237 (corrects the snippet's 229) | crawl |
| Friend 2.0 | 40 mm | 2,780 g with nut; trunks from 30 cm (German product text); "primarily an auxiliary screw" | 36 mm auger, 17 cm (FAQ) | at a 6 cm lever arm: vertical 700 to 1,700 kg, horizontal 300 to 700, pull-out 300 to 700 | 132 (corrects the snippet's 125) | crawl |
| Free 2.0 | 34.5 mm, fits the 36 mm auger hole so the beam slides straight on; stainless A2 | 2,500 g with nut and four 6.5 x 120 mm wood screws; keep the platform "ideally less than 10 m²". Total 295 mm, shaft section 120 mm: not on the page (still snippet) | 36 mm auger, 14 cm (FAQ) | at a 7 cm lever arm: vertical 600 to 1,400 kg, horizontal 300 to 600, pull-out 300 to 600 | 139 (corrects the snippet's 129) | crawl |
| Side | flat plate 250 x 90 x 8.0 mm, weldable (crawl; the 6 mm listing was wrong); 30 mm mounting hole for turning it in | 2,770 g; trunks from 25 cm (German product text); "may only be used in combination with a strut, a rope suspension or another support" | 36 mm auger, 14 cm (FAQ; 13 cm for the old Side 1.0) | at a 15 cm lever arm (centre of the plate): vertical 500 to 1,200 kg, horizontal 300 to 600, pull-out 300 to 600 | 109 on sale, regular 129 (corrects the snippet's 115) | crawl |
| Safety 2.0 | 30 mm, 35 mm long; stainless A2; two SW 27 flats | 950 g with nut; trunks from 20 cm; nut listed as "stainless steel SW 46; internal thread M20" (the delivery note on the same page says "nut M30"); takes an M20 ring nut for ropes | 24 mm auger, 13 cm (FAQ; corrects the snippet's 14.0 cm, which is the old Safety 1.0) | at a 1 cm lever arm: vertical 400 to 1,100 kg, horizontal 300 to 600, pull-out 300 to 600; as a rope anchor up to 400 kg softwood, 800 kg hardwood (crawl). "Must never be used alone as a load-bearing screw for large loads": not on the page (still snippet) | 99 (2.0), 89 (1.0) | crawl |
| GTS+ BackUp / GTS+ Cable | fit the 40 mm shank of Allstar, Top, Friend; each comes with a GTS Safety 1.0. BackUp: turnbuckle pushing up from below, includes a 24 mm bit, 4,220 g. Cable: M14 turnbuckle pulling up from about 1.3 m above, 4,320 g. The 110 mm clamping travel and "about 50 cm below": not on the pages (still snippet) | | 24 mm auger for the Safety | "the load capacity of the GTS can be almost doubled" (crawl) | BackUp 222, Cable 199 (crawl; corrects "about 156 to 260") | crawl |
| Strut-Connector GTS | threaded rod 24 mm with an adjusting disc; fits Allstar, Top, Friend; 2,440 g | timber struts 9 x 9 cm up to 2 m long, 12 x 12 cm up to 3 m; or steel tube 25 to 28 mm inside, 4 to 10 mm wall; strut at most 3 m | 24 mm hole in the strut end, five wood screws | "should not exceed 1000 kg (at 45° pressure in the direction of the boom)" per connector (crawl; the snippet's "2,000 kg" was not found) | 131 | crawl |
| Beam Bracket Fix / Dynamic | fit Allstar, Top, Friend | Dynamic has a UHMW sliding plate, 1,250 g; Fix 1,620 g with "6-fold screw connection". The screw for the Fix bracket is drilled 5 mm deeper (same offset as the snippet, stated the other way round). Dynamic: one is enough under 1,000 kg with little movement, two side by side above. High loads: two 12 mm carriage bolts into the beam; the screw set is four 8 x 100 mm A2 wood screws and two DIN 571 12 x 100 mm A2 lag screws. Position rings keep the beam's distance from the tree | not applicable | not published | Fix 121, Dynamic 132, screw set 8.44, position ring 24 (crawl; corrects the b2b and UK snippet prices) | crawl |

- Thread length and pitch, collar (cylinder) length of the Allstar, arm
  length outside the tree: not published on the product page or the FAQ
  (crawl). The thread is a "double-threaded" "Tree Thread 2.0".
- Steel: "Certified DIN quality steel", "Special steel alloy (shaft cannot
  be welded!)", black KTL dip coating; Free and Safety in stainless A2
  (crawl). Warranty: 10 years on the screws, 5 years on accessories; 30-day
  returns; "Made in Germany" (crawl). Made by ROW Präzisionstechnik,
  Schliersee: snippet, not on the pages read.
- Shipping: parcels leave the warehouse in Schliersee (83727), twice a week;
  "Ready for dispatch in 3 - 5 working days", delivery 1 to 14 working
  days by zone; shipping cost by weight (crawl,
  https://thetreehouse.shop/pages/versand-service). The country selector
  lists Sweden (prices in EUR), and EU orders have 30-day returns. Non-EU
  European countries (UK, Switzerland, Liechtenstein, Norway) are shipped
  DDP with duties in the price; overseas orders only from "approximately
  €1,500" (crawl, FAQ; corrects the snippet's "over EUR 1,500").
- The FAQ's capacities are "internal tests, not officially certified"
  (verified earlier; not searched for again).

## 4. Garnier (treehouses.com) and Nelson

### Garnier Limb (GL), Out 'n' About Treesort, Oregon

All verified on the treehouses.com product pages or the treehouseparts.com
store page named; prices in USD.

| Model (maker's name) | Overall | Perch | Boss | Steel | Finish | Price | Page |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Garnier Limb Standard | 12-1/4 in | 6 in | 1 in | 4150 QT, R-32 (the store URL says 4140, R-28 to 32) | not stated | 85 | https://treehouses.com/garnier-limb-gl-standard/ |
| Standard Yellow Zinc GL | 12 in | 6 in | 1 in | 4150 QT, R-32 | yellow zinc | 95 | https://treehouses.com/standard-yellow-zinc-plate-gl/ |
| 15 in GL with 9 in perch | 15 in | 9 in | 1 in | 4150 QT, R-32 | not stated | 100 | https://treehouses.com/15-gl-with-9-perch-4140/ |
| 18 in long GL | 18 in | 12 in | 1 in ("you can add more Boss") | 4150 QT, R-32 | not stated | 115 | https://treehouses.com/18-long-garnier-limb-gl/ |
| 17 in GL Yellow Zinc | 17 in | 9 in | 3 in | 4150 QT, R-32 | yellow zinc | 150 | https://treehouses.com/17-gl-yellow-zinc-with-3-boss/ |
| 24 in GL Yellow Zinc | 24 in | 14 in | 4 in | 4150 QT, R-36 (product page), R-32 (store page) | yellow zinc | 205; weight 17 lb (store) | https://treehouses.com/?p=368450 , https://treehouseparts.com/24-gl-yellow-zinc-with-4-boss/ |
| GL Short | 9 in | 3 in | 1 in | 4150 QT, R-32 | not stated | 70; "mostly used for attaching cables" | https://treehouses.com/gl-short/ |
| 15 in GL Yellow Zinc | name only | 9 in (name) | not read | not read | yellow zinc | 115 | https://treehouses.com/garnier-limbsgl/ |

- Diameter: "All of our Brackets and designed to fit a 1 1/4″ diameter GL"
  (verified, https://treehouses.com/fixed-beam-bracket-3/). Collar
  diameter, thread diameter, thread length, pitch: not published.
- Stem (in the tree, behind the boss): derived as overall minus perch
  minus boss: 5.25 in (Standard), 5 in (15, 18, 17 in and Short), 6 in
  (24 in). The Yellow Zinc Standard gives 12 in overall, so 5 in.
- Ratings: not published on any GL page; GL Short "two and a half times
  stronger than a 1-1/4″ lag bolt" (verified).
- Drill bits: "1-Step, 3-Stage" GL bit USD 400, "a 1-piece Bit and Boss
  drill guide"; "2-Step, 2-Stage" USD 175; rentals 300 and 150. Diameters
  not published (verified, https://treehouses.com/bits-new/).
- Accessories: GL nut (nut plate) USD 5, loop nut 40, extra bosses 1 in
  24, 2 in 35, 3 in 45, 1-1/4 in washers 2.50 (verified,
  https://treehouses.com/accessories-new/).
- Lags: 1x6 USD 18, 1x8 20, 1.25x12 35 (names only, verified).
- Shipping: "We are happy to ship Internationally also, taking 6-to 12
  days" (verified, https://treehouses.com/new-parts/).

GL brackets (verified on each page):

| Bracket | Published facts | Price |
| --- | --- | --- |
| Fixed Beam Bracket 3 in | "10″ long, 5″ wide and 2″ tall, with 1/2″ bolt holes"; holds the beam 3 in from the tree; fits a 1-1/4 in GL | 70 |
| Standard Sliding Beam Bracket | "brings your beam out 2-3 inches away from the tree"; for kid to standard treehouses low to the ground | 70 |
| UHMW Sliding Beam Bracket | 5 in or 8 in UHMW tube | 85 / 95 |
| Super Sliding Beam Bracket | for a GL "with a 9” or longer perch"; used with fixed brackets for one static point | 120 |
| Standard Splined Sliding, 4x6 and 4x8 Radial Spline, Fixed Extension, Loop Extension, Pipe Extension 12 in | names and prices only | 30 to 100 |
| Adjustable Knee Bracket; Heavy Duty Double Adjustable Knee Brace; GL 4x4 / 4x6 knee braces | names and prices only | 80 to 325 |
| Long Perch Suspender | "5′ of 3/8″ cable, clips, swaged a 5/8″ turnbuckle, and 1″x 6″ lag bolt"; length 82 to 92 in; use with a 9 in or longer perch GL; no rating | 100 |

None of the GL bracket pages give plate thickness, slot length or travel,
steel or a rating.

### Nelson Treehouse and Supply

- Verified (https://nelsontreehouse.com/blog/hardware-highlight-tab):
  the boss is "3-inch diameter steel"; a Standard Limb TAB "may support
  between 8,000 and 10,000 pounds of force" installed correctly, less in
  pines and cedars; "made of hardened steel" by a local Seattle machinist.
  Store: https://store.beinatree.com/collections/treehouse-hardware .
- Load tests at WSU's Composite Materials and Engineering Center, 2016, in
  Douglas fir and western red cedar logs, gravity, lateral and withdrawal,
  with and without cable or strut backup (verified,
  https://nelsontreehouse.com/blog/tab-testing/). The results are a chart
  image (https://nelsontreehouse.com/wp-content/uploads/2018/01/TAB_Load_Values.webp,
  looked at): a bar per hardware from one value to another on an axis 0 to
  25,000 **with no unit and no legend** (the text calls the values
  "working load and peak load"; pounds by context). Read off the chart,
  to about 500: TF TAB 2,000 to 4,500; TF cable 3,500 to 6,800; TF strut
  3,800 to 8,200; SL TAB 4,300 to 11,000; HL TAB 5,400 to 13,800; SL cable
  7,300 to 19,800; SL strut 8,200 to 21,800; HL cable 9,300 to 24,500; HL
  strut 11,800 to 25,000. Which end is which species is not shown. The
  text separately says an HL TAB with suspension took "over 50 kips" in
  gravity, beyond the chart's axis.
- Store (verified (crawl, 2026-12-09) on the product pages
  https://store.beinatree.com/products/tab-treehouse-attachment-bolt and
  .../treehouse-attachment-bolt-tab-tree-fort, and the store's product JSON
  for the others): SL TAB, "4140 Carbon Steel", "Boss length: 6" x 3"",
  "Stem that sticks out of the tree: 12" long", about 18 lb, "may support
  between 8,000 to 10,000 pounds of force, depending on the species"; needs
  the SL Pilot Bit Combo (USD 279.95, "used after a 1" diameter pilot hole",
  cuts the 3 in boss seat) and a 1 in auger; USD 274.95 (backordered that
  day). HL TAB: "1 3/4" 4140 heat treated steel shank with a mild steel 3"
  diameter boss hydraulically pressed on", "may eclipse the load capacity
  of a standard TAB by up to three times", 24.55 lb; needs the HL Pilot Bit
  Combo (USD 299.95, used after a 1-3/8 in pilot hole) and a 1-3/8 x 18 in
  auger; USD 469.95. Both pages: "our TABs do not have weight ratings".
  Short TAB ("stubby", for bridges and backups): "Boss length: 6"x3"",
  "Stem that sticks out of the tree: 7" long", USD 249.95 (corrects the
  snippet's "no sizes"). Paddle TAB (knee brace to tree): paddle 4 x 14 x
  1/4 in, holes for 3/4 in bolts, on a 1 in lag, "about 22"" end to end,
  USD 69.95. Tree Fort TAB: "1" in Shaft Diameter, 2" in Boss Diameter, and
  20" in overall length", USD 144.95 (backordered). Its thread, "1"-8" on
  an Amazon listing, is not on the maker's page (still snippet). The Tree
  Fort install bit (USD 129.95) now combines the three cutters in one: a
  3/4 in auger with a cutting tooth, a 2 in Forstner-style cutter and a
  pilot, with a depth mark for "the recommended 3" past the bark" boss
  embedment (corrects the snippet's 13/16 in auger).
- Tree Fort working loads: the product page has a chart, "Tree Fort Hardware
  System, Working Load Capacity Chart", working load in lbs, each bar
  shaded from softwood (left end) to hardwood (right end); looked at. Read
  off to about 200 lb: TAB only 2,100 to 5,000; TAB with cable backup
  4,000 to 8,000; TAB with strut backup 5,400 to 11,900. The page
  "strongly recommend[s] backing up all TABs".
- Shipping to Sweden: the store's country selector lists Sweden (SEK)
  (crawl); no shipping terms for Sweden were read.

### TreehouseBrackets.com (TyCa Industries), North Carolina

Verified on each product page (prices USD):

| Model | Perch d x length | Collar d x length | Overall | Collar sunk past the bark | Steel, finish | Nut | Price |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1.25"x6"-C1 | 1.25 x 6 in | 3 x 1 in | 13 in | 1 in | 4140 heat treated, black powder coat | 1-1/4x12 zinc hex | 94.99 |
| 1.25"x9"-C1 | 1.25 x 9 in | 3 x 1 in | 16 in | 1 in | same | same | 109.99 |
| 1.25"x9"-C3 | 1.25 x 9 in | 3 x 3 in | 18 in | 2 to 2.5 in | same | same | 139.99 |
| 1.25"x12"-C6 | 1.25 x 12 in | 3 x 6 in | 24 in, 18 lb | 4.5 to 5 in | same | same | 204.99 |
| PRO 1.75x12-C6 | 1.75 x 12 in | 3 x 6 in | 24 in, 22 lb | not published | same | 1-3/4-12 structural hex | 349.99 |

- Drilling (all 1.25 in models): 3 in Forstner for the collar first,
  level; then a 1 in (softwood) or 1-1/8 in (hardwood) ship auger "6 to 7”
  deeper than the back of the first hole". PRO: not published.
- Stem behind the collar: derived 6 in (13 - 6 - 1, 16 - 9 - 1, 18 - 9 -
  3, 24 - 12 - 6), the same as Treehouse Supplies.
- Thread: "1.25-12 UNF" for the nut, masked during coating (verified,
  https://www.treehousebrackets.com/treehouse101). Coarse wood thread
  pitch: not published.
- Ratings: none on any page.
- Lags: 1x12, 1.25x12, 1.25x15 in, hot dip galvanised, "5-6” of coarse
  thread", from USD 38.99; pilot 3/4 in soft / 7/8 hard (1 in lag), 1 in /
  1-1/8 in (1.25 in lags); about 6 to 7 in deep; 1x12 for a single knee
  brace on platforms to 70 sq ft, 1.25x12 to 250 sq ft (verified,
  treehouse101 and https://www.treehousebrackets.com/lagbolts/large-lag-bolts-apdfg).

TyCa brackets (verified):

| Bracket | Published facts | Price |
| --- | --- | --- |
| Static (pipe) bracket | 1/4 in formed steel plate, powder coat or 304 stainless, no weld; fits 1.25 in lags or TABs; four 3/8 x 4 in GRK screws optional; mount holes line up with doubled 2x lumber; must be the top bracket on a tribeam | from 36.99 |
| Floating bracket 1.25 in | 1/4 in steel plate, 1/2 in UHMW bearing pre-installed; powder coat or 304 stainless; only for TABs with a 9 in or longer perch or 1.25x15 in lags; the TAB with a floating bracket goes 1/2 in lower than one with a static bracket; centre the bracket on the perch | from 94.99 |
| PRO float bracket | 1/2 in plate, 3/8 in strap, 1/2 in UHMW, 2 in square tube; only for 1.75 in PRO TABs; two 3/4 x 5 in lags | 149.99 |
| Single knee brace | for 4x6 treated lumber at 45 degrees; 1/4 in plate; two 5/8 x 5 in hot dip galvanised carriage bolts | from 79.99 |
| Double knee brace | forms a 4x6 tribeam at 90 degrees; four 5/8 x 4.5 in carriage bolts | from 119.99 |
| 1/2 in UHMW sheet 12 x 12 in | | 39.99 |

No overall bracket dimensions, slot length, travel or rating is published.
Shipping: USPS Priority under 20 lb within the US; nothing about export
(verified absence on the home page).

## 5. Not penetrating the tree

No commercial product was found that carries a treehouse platform without
penetrating the trunk and publishes a rating. What exists:

- **Tree tent straps (Tentsile)** (verified (crawl, 2026-12-09),
  https://www.tentsile.com/products/additional-straps-and-ratchets):
  "Standard Tension Force" and "Max Load" per ratchet and strap: Ultralight
  20 mm, 500 kg, 750 kg (the page gives no strap length for it; the
  snippet's 4 m is not confirmed, and the same page also calls it 3/4 in /
  22 mm); Small 6 m x 25 mm, 750 kg, 1.5 ton; Standard 6 m x 35 mm,
  1,500 kg, 3 ton; XL 6 m x 50 mm, 2,500 kg, 5 ton. Tree protector wraps:
  Tentsile's own spare page (https://www.tentsile.com/products/tree-protector-wraps)
  gives no size and no rating, only that they "protect bark and the
  delicate cambium layer" and come with every tent (crawl); the
  disagreeing third-party listings (2 m x 75 mm and "50 kN", 100 mm and "5
  tons") stay snippets. For a tent, not a platform; the girdling caution in
  tree-attachment-and-patents.md applies to anything left on a trunk.
- **Slackline tree protection** (verified earlier): slings at least 5 cm
  wide, padding about 20 cm high, trunks at least 30 cm.
- **Clamping collars** ("Stahlmanschetten", steel cuffs round the trunk,
  adjusted as it grows): described in a German advice article only; no
  product with a rating found.
- **Growing bands**: the Edgington patents (US9149009 and family, for
  signs and feeders) are in tree-attachment-and-patents.md; no product
  found on sale.
- **Arborist cabling** (Sherrill Cobra, dynamic, "no drilling of healthy
  wood"): supports tree limbs, not platforms; no rating read.
- **Petzl Treesbee** (friction saver): its page renders by script and
  could not be read.

Canopy's "posts" attachment remains the only non-penetrating option with
real numbers behind it.

## 6. Open-licensed designs

| Design | Author | Licence (exact) | What it is | Source |
| --- | --- | --- | --- | --- |
| "Treehouse Hardware Series - Tree Attachment Bolt (TAB)", with "TAB - Drawing.pdf" and "Rigging-Hook-Bend.pdf" | dustinfeider (drawings signed DDF), published 2014-11-04 | Creative Commons Attribution-NonCommercial-ShareAlike 4.0 (by-nc-sa, https://creativecommons.org/licenses/by-nc-sa/4.0/) | verified through the Instructables JSON API; both PDFs downloaded and looked at | https://www.instructables.com/Treehouse-Hardware-Series-Tree-Attachment-Bolt-TAB/ |
| Bracket plans on thetreehouseguide.com (J, box and strong box brackets; at least 1/4 in steel, 3/4 x 8 in lag minimum, 2 x 12 in bearing strip 1/4 in thick) | Patrick Fulton | "All contents are copyright © 2026 Patrick Fulton"; no open licence | verified | https://thetreehouseguide.com/constructiontutorials/metalbrackets.htm |

The Instructables TAB drawing (verified, looked at): 1-1/4 in threaded rod,
mild steel, 11-1/2 in overall; 6-1/2 in out of the tree; a bushing 3 in
diameter by 3 in long welded on, its bore 1-1/4 in with a 1/8 in bevel
(1-1/2 in at the face) for a flush weld; 2 in of rod behind the bushing.
The title block says "Mild Steel 4045"; the text calls the bushing 4145.
The rigging hook: 3/8 in mild steel, two holes, bent 30 degrees between
them. Two cautions: the NonCommercial and ShareAlike terms do not fit an
LGPL workbench that anyone may sell, so the drawings must not be copied
into Canopy (only cited); and it is built on all-thread, which Tree Top
Builders says should not carry a shear load (verified, fasteners page).

No design under a permissive or LGPL-compatible licence (CC BY, CC0,
CERN-OHL, GPL) was found for any tree bolt or tree bracket. Searches of
Printables, Thingiverse and MakerWorld found only light items (a bird box
bracket, tree-stand parts, a scale model).

## 7. Patents for these products

Cross-checked against the table in tree-attachment-and-patents.md; the
same search limits apply (web search and single Google Patents pages; no
Espacenet, DPMA or PRV queries). Not legal advice.

| Product | Patent found | Note |
| --- | --- | --- |
| Garnier Limb | none; Garnier never patented it (verified earlier) | "Garnier Limb" and "GL" are trademarks (®) |
| Treehouse Supplies TABs, CoreTAB, TISS | none found | "CoreTAB" and "TISS" carry ™ |
| Nelson SL, HL, Tree Fort TABs | none found | |
| TyCa TABs and brackets | none found | |
| GTS screws and brackets | none found; the active DE102017117246B4 (trapezoid-thread shaft, collar outside the bark with a radial disc; opposition filed 2026-02-13) was not compared with the GTS | a product page Impressum gives "Deutsches Patent- und Markenamt Nummer: 30 2020 222 147.9 / 06" (snippet). That number has the form of a DPMA trademark file with lead class 6 (metal goods), not of a patent; not checked in DPMAregister |
| Floating brackets, knee braces, cable suspension in general | none active found | EP4361461B1 (overgrowth sleeve on a tree bolt) is listed as lapsed in Sweden, Denmark, Finland and Norway |

## For the workbench

Canopy's `hardware.Bolt` today has `perch_d`, `thread_d`, `thread_len`,
`collar_d`, `collar_len` (read as "sunk into the trunk, flush with the
bark"), `usable`, `fail_n`, `rated_n`, `note`; `model.build` draws the
thread directly behind the collar and the perch from the bark. Brackets
are generic boxes from `PlateThickness`, `Travel` and a 1/2 in UHMW plate;
cables from `CABLES` and `TURNBUCKLES`.

What a catalogue entry needs, and how it maps:

| Catalogue field | Maps to | Notes |
| --- | --- | --- |
| maker, model, URL, date read, verified/snippet per field | `note` now; better a `source` dict per field | so the report can say which numbers are a maker's and which are not |
| perch diameter | `perch_d` | direct |
| perch length total and usable | `usable` | Treehouse Supplies publishes both (9/8, 12/11); TyCa and GL only total. Use usable where given, else total minus the nut |
| collar diameter | `collar_d` | direct (3 in for every US model found; 2 in Tree Fort; 1.75 in CoreTAB; 74 mm GTS) |
| collar length (whole) and sunk depth | `collar_len` splits into two fields | **New**: Treehouse Supplies and TyCa sink the 3 in and 6 in collars only part way (halfway, 2 to 2.5 in, 4.5 to 5 in), so part of the collar stands proud of the bark; Canopy's flush collar is wrong for them. The perch then starts at the collar face, not at the bark |
| smooth stem length and diameter | **new** (`stem_len`, `stem_d`) | 2 in at the 1-1/8 in bit (Treehouse Supplies); today folded into the thread |
| coarse thread diameter, length, pitch | `thread_d`, `thread_len`, new `tpi` | Treehouse Supplies 4 in coarse in the guide, "4 to 5 in" on the product pages (Canopy uses 4.5 in); spindle 1.22 in (SD) and 1.72 in (HD); 4 tpi verified (crawl) on the 3x4 HD page |
| nut thread | new, for the bill | 1-1/4-12 (TyCa), 1-3/4-12 (PRO) |
| bits: collar, smooth stem, thread (soft and hard), depths | new, for the bill and drilling notes | e.g. 3 in / 1-1/8 / 1 in, about 7 to 9 in in total |
| failure load and species | `fail_n` | Treehouse Supplies oak tests; Nelson chart (unit unlabelled) |
| rating, lever arm, per direction, per wood class | `rated_n` plus new `rated_lever`, `rated_by_class`, `lateral_factor`, `pullout_factor` | GTS publishes all of these; Canopy's `SCREW_*` constants become per-model data |
| minimum trunk, excluded species | new per model (`min_trunk_d`, `excluded`) | GTS Allstar 35 cm, Top 30 to 35 cm, Safety 20 cm; today `SCREW_MIN_D` is global |
| compatible brackets (perch diameter) | new `fits` on brackets | US brackets are by perch: 1.25 in or 1.75 in; GTS brackets by model |
| bracket: plate t, UHMW t, base plate, strap | `PlateThickness`, the UHMW constant | TyCa 1/4 in, PRO 1/2 in plate and 3/8 strap, Treehouse Supplies 3/8 in base and 1/4 in arrestor (verified, crawl), GTS not published (the GTS Side's 8 mm plate is a screw, not a bracket) |
| bracket offset of a floating TAB | new | TyCa: 1/2 in lower; GTS: the screw under a Fix bracket is drilled 5 mm deeper (verified, crawl), which is the same as the Dynamic sitting 5 mm higher |
| bracket travel | `Travel` | **not published by any maker**; keep Canopy's assumption and say so |
| beam offset from the tree | `GrowthGap` check | GL fixed bracket 3 in, sliding 2 to 3 in |
| suspension kit: cable d, length, turnbuckle | `CABLES`, `TURNBUCKLES`, `CableHeight` | GL suspender 3/8 in cable, 5/8 in turnbuckle, 82 to 92 in; Treehouse Supplies 3/8 in rated 14,400 lb (verified, crawl); TISS anchor kits 1/2 in sling, 7/8 x 12 in turnbuckle, no rating. Canopy's cables are metric EN 12385-4; add imperial entries with their maker's rating |
| price, currency, ships to EU/Sweden | bill of materials, optional | GL ships internationally; GTS ships in Europe and lists Sweden; Treehouse Supplies and Nelson list Sweden in their country selectors (terms not read); TyCa not found |

Entries ready to add with verified numbers: the four TyCa 1.25 in TABs
and the PRO (all dimensions but the coarse thread; no rating), the GL
models (no diameters beyond the 1-1/4 in bracket fit; no rating), and the
Treehouse Supplies drilling and stem anatomy from the install guide.
After the crawl follow-up, also ready: the Treehouse Supplies 1x9, 3x9,
6x12, 6x12 HD, 3x4 HD and CoreTAB (perch, spindle, collar diameter, sunk
depth, perch lengths, pitch on the 3x4 HD; no formal rating), every GTS
screw (shaft, ratings at a stated lever arm, drilling depth, minimum trunk;
no thread length), the Nelson SL, HL, Short and Tree Fort TABs (shaft or
boss and stem out of the tree; Tree Fort working load chart). Still
snippet: the Treehouse Supplies 1x6 perch, the 3x4 HD tree penetration,
the Nelson Tree Fort thread.

Suggested corrections to existing Canopy values (for a later code step,
not made here): TAB 3x9 sunk 1.5 in (guide) rather than 1.75; TAB 6x12
sunk 3 in (guide, "initial halfway") rather than 3.5, both with the rest
of the collar outside the bark; the coarse thread 4 in plus 2 in of
smooth stem rather than 4.5 in of thread; "Tree screw 74/40" arm length
250 mm is an assumption; the snippet "shank length 185 mm" is not on the
Allstar page or in the FAQ (crawl), so the arm length outside the tree is
still unpublished.

## Not verified

- Treehouse Supplies (after the crawl follow-up): the 1x6 TAB's perch
  (no product page now), the 3x4 HD tree penetration, the CoreTAB collar
  length, the perch nut thread, bracket sizes other than plate
  thicknesses, any TISS rating, the shipping cost to Sweden.
- GTS (after the crawl follow-up): the Allstar's thread length, cylinder
  length and overall length ("shank length 185 mm" not found); the Free's
  295 mm and 120 mm; the GTS+ 110 mm travel and 50 cm spacing; the Safety
  "never alone" wording; ROW Präzisionstechnik as maker.
- Nelson: the Tree Fort thread (Amazon only); shipping terms; the units and
  species split of the WSU chart (the Tree Fort chart, by contrast, is
  labelled: working load in lbs, softwood to hardwood).
- GL diameters, thread, collar diameter, drill bit sizes, bracket plate
  thickness and travel, every rating.
- Any rating at all for TyCa products, GL products and Treehouse Supplies
  brackets.
- Floating bracket travel or slot length: not published by any maker read.
- Whether "30 2020 222 147.9 / 06" is a trademark (inferred from the number
  format only).
- European makers other than TheTreehouse.Shop: none found, but the
  searches were web searches only (no trade directories).
- Tentsile: the Ultralight strap length; any size or rating for the tree
  protector wraps. Petzl Treesbee, Sherrill Cobra ratings.
- Whether any active patent's claims read on a listed product: claims were
  not compared.
