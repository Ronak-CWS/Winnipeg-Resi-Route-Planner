# Winnipeg QA and mistake log

## DONE R26 — Tuesday Lodge and Cavalier frontage ownership

Dispatch wants a final ownership check for neighbouring trucks of the same type.
The Tuesday evidence shows two distinct cases. G-04 and G-08 should follow
Cavalier Drive through Crestview. G-13 should own the ASL block between
Bruce and Lodge, bounded by Whytewold and Strathmillan. G-07 should own the
ASL block immediately south to Portage. The confirmed rear-load addresses
retain their own equipment. Check the entire two banks, the whole occupied
property, both affected days and the embedded stops in the new offline map.
Keep opposite curbs separately owned only on a checked street divider, and
never use this exception to cut a curb or separate a marked rear alley.
The five screenshots and the City-road and address evidence are in
`outputs/2026-12-03_garbage_pickup_cleanup/audit/`. The two earlier Wednesday
images match an older map. In the December 2 saved map, 163 Manila is already
on G-13 and all 49 Morava stops in the pictured extent are on G-07.

Dispatch requires the planner to discover the Lodge exchange on the original
fleet. The December 3 measured comparison supplied the owners and proved
feasibility only. Keep example street names, driver labels, comparison files
and address IDs out of the search. Test both orientations of neighbouring
mixed blocks and compare complete truck days. Check the other weekdays and
previously fixed frontages before promoting a revised result.

The independent December 3 run found the two shared blocks from City
street lines. It tested both orientations with the full fleet and selected
G-13 for the 108 ASL pickups from Bruce to Lodge and G-07 for the 91 ASL
pickups from Lodge to Portage. G-12 keeps all nine RL pickups. G-08 takes
the 76 pickups east of Cavalier and G-04 the three west of it. The offline
Tuesday HTML independently verifies both full banks and all 21,097 stops.
The search, its original operating alternative and both measured clocks
are in `outputs/2026-12-03_automatic_garbage_boundaries/audit/Tuesday_run.json`.
The blind search does not read the dispatch examples.

The first broad block search also found a 911-address truck returning at
13:21 near Cullen. Compare every candidate pair with keeping its original
routes. Credit each resolved minority pickup once and retain the original
pair when the productivity and clock loss outweigh the boundary improvement.
Recheck combined routes and every earlier boundary example in the actual
HTML. The other open frontages and the pre-existing Monday exception are
tracked under R25 and R24.

## OPEN R25 — Boundary houses, remote truck sections and corrected equipment

Dispatch flagged isolated Monday properties at Cavendish, Wilton, Academy,
Harrow and Kingsway and the long G-16 reach into South River Heights. Test
the suggested adjacent owner and reciprocal River Heights exchanges on
both trucks' measured days. Tuesday includes the Dale/Rannock/Cullen blocks
in Westdale, Bissett/Cavalier, the Whytewold corridor, Scotswood and Marlton,
and the Morgan/Carson/Cavalier seam. Wednesday includes G-01/G-16,
Templeton and Amber Trails. Apply geographic scoring across all weekdays.
Distinguish dispatch changes to ASL/RL from truck ownership. Preserve the
equipment corrections for the named Tuesday frontages and the Wednesday
Fernbank and residential-site rows by source ID. The 21 original images,
previous truck maps and checks sit in the December 2 garbage delivery under
`audit/dispatch_qa/`. A map screenshot alone cannot establish whether
both trucks fit or whether a dot is on the same servicing side.

On December 3, dispatch identified the 21 circled pickups on the north side of
Templeton Avenue east of Garden Park Drive for G-04 in the Wednesday proposal.
The earlier preview showed them on G-14. Match the circles by original address
ID and use the Templeton centreline that intersects Garden Park. The offline map
check confirms exactly 21 ownership changes, all 80 opposite-side addresses on
G-14, and all 124 outlined Meredith/Farlinger addresses on G-05. The screenshot,
previous proposal and verification are in the Templeton preview under
`audit/templeton_north_g04/`. The revised driving and return times are pending.

The five verified Area 1 garbage maps scheduled 103,339 addresses. One Friday pickup, 76 Cornish Avenue, remains pending access. Same-equipment stretches with multiple drivers changed from 152 to 98. The ASL/RL fleet is Monday 10/6, Tuesday 12/5, Wednesday 11/6, Thursday 8/6, Friday 10/6. 41 truck days return before 15:00 and 0 after 17:00. Every scheduled truck has two measured unloads and every protected residential collection block has one same-equipment driver.

R25 remains open. Monday G-16 still returns at 16:42 with the 232-address South River Heights piece. The attempted complete transfer was infeasible in the tested adjacent fleet with the existing daily ceilings and protected frontages. The dispatch review gives original and published owners, real operating clocks and the limits of each suggested move. Find the 21 original exhibits and replay evidence under outputs/2026-12-02_garbage_truck_routes/audit/dispatch_qa/.

## OPEN R24 — Ownership changes inside residential street runs

Dispatch identified an interior ASL patch in Monday River Heights and two
ASL owners along Tuesday Westgrove Way. The December 2 garbage downloads
place the 260-address MON-015-B-B patch on G-11 inside G-10's work.
On Tuesday G-01 serves 25 Westgrove addresses and G-02 serves 87.
Passing the single-owner check on each finite road edge did not detect
either pattern. Test street continuity between meaningful dividing roads,
both curbs, ownership of surrounding blocks, real two-load day costs and
work traded back to the other truck. Preserve the approved fleet and prior
Marksbridge exchange when improving driver territories. The four dispatch
screenshots are in the December 2 garbage export's audit/street_ownership/.

December 3 follow-up. The earlier street-ownership export kept the 260 Monday
River Heights source IDs together on G-10. The later December 2 dispatch export
has 154 of those same IDs on G-10 and 106 on G-11. The direct return of all
106 puts G-10 at 1,414 against its 1,370 daily maximum. Keep the original
source IDs in the weekly boundary regression check alongside the later
186-address South River Heights correction. A new partition label or a
complete address count cannot establish that either group stayed together.

Both dispatch examples now pass in the saved and locally downloaded HTMLs.
All 260 River Heights addresses went to G-10. Tuesday G-01 took all 112
Westgrove Way ASL addresses. The earlier 74-address Marksbridge and
134-address Hennessey exchanges also passed. The same street and parcel
exchange search ran on all five complete garbage fleets. It preserved
equipment, unique source IDs, pickup coordinates, two loads and truck counts.
Across the week, the number of same-equipment street stretches with multiple
drivers fell from 205 to 152. The number of homes on the smaller owners'
portions fell from 4,494 to 3,398.

Keep R24 open for the remaining 152 stretches. For 15 of those, a direct
transfer to any current participating driver exceeds the gross ceiling.
The other 137 pass this first count test for at least one owner. A simple
count gives no evidence about the resulting neighbours, both truck days or
the receiving windows. On identical parcel geometry, the number of work
areas with weak contact to their own driver rose from 47 to 52. Addresses
in those flagged pieces fell from 11,716 to 11,455, with more flagged pieces
on Tuesday and Wednesday. A flag requires a visual boundary and road access
check. See the per-day `remaining_streets.json`, the common-geography
`equivalent_geography_pockets.json`, before/after ownership checks and map
captures in the street ownership audit. Across 80 truck days, 41 return
early including all 16 Friday trucks. These actual early returns remain
open under R22.

## DONE R23 — A second Monday truck owned the middle of a Linden Woods territory

Dispatch identified MON-002-B-A on G-03 and MON-003-B-A on G-02 in
the productive Monday garbage map. The 74-address Marksbridge piece has
1,007 m of shared boundary with G-02 and only a gap connection to G-03.
The 134-address Hennessey piece shares 761 m with G-03. Both complete
reciprocal truck days were already in the measured pool. Scoring the two
original days gave 504 productive points against 525 for the exchange.
Fragmentation and shared seams came later in the ordered objective.
Keep the original image and measured alternatives in the December 2
garbage export audit. Check the actual ownership, clocks and fleet size
in the saved map and run the other four weekdays with the corrected score.

The saved Monday garbage HTML now gives G-02 the 74-address Marksbridge
piece and G-03 the 134-address Hennessey piece. G-02 has 1,202 addresses
and loads of 519 and 564. G-03 has 1,282 addresses and loads of 579 and
576. The combined distance fell from 223.6 to 220.1 km. Their measured
returns are 13:59 and 14:16. The first exchange preserved the fourteen
other truck records. Address checks, offline map captures and score components
are in the new garbage export's `audit/monday_dispatch_swap/` folder.
Seventeen other Monday pieces initially met the review threshold. Checking
all 16 trucks identified three further improving pairs. After replay,
fourteen pieces meet that threshold. No remaining two-truck exchange in
the 9,428 measured territory options improves the full fleet score.
G-02 and G-03 retain the approved exchange. The final Monday plan has
1,990.86 km of driving and 139.14 paid hours. The original Monday plan had
1,995.72 km and 139.10 paid hours. A flagged piece can be necessary to
satisfy capacity or keep its original territory connected.

Tuesday through Friday ran sequentially with the same scoring. The five
published offline maps and the live downloads match. All 103,339 routable
IDs have one garbage truck and all 8,742 checked equipment-specific local
blocks have one owner. Keep Friday's held ID 142566 visible. Of the 35
remaining contact flags, 32 direct transfers to the adjoining owner with
the most shared border exceed the gross limit or disconnect their original
territory. The other three were priced on Friday roads with both crews'
real loads and clocks. Their productive scores worsened by 466, 1,228 and
277 points. The operating audit contains the per-area evidence in
`*_territory_check.json`, `Friday_direct_move_prices.json`, and
`live_download_checks.json`. The mapped-major-divider, reciprocal-exchange,
capacity and fleet precedence regressions passed with the project test suite.

## OPEN R22 — Long western garbage territory and early Monday returns

In the December 2 productive Monday plan, G-16 serves 267 Wilkes South
addresses, 815 in South Tuxedo, 232 in South River Heights and one in
Mathers. Its most distant pickups are 9.28 km apart. Fifteen of the sixteen
garbage territories span at most 4.29 km. A second measured search tested
a shorter western grouping; the previously saved complete fleet retained
the better combined score. Ten garbage trucks return before 15:00 and the
earliest arrives at 14:04. All 17 recycling trucks return before 15:00.
Keep these actual clocks and the western territory visible. Recheck complete
road and disposal costs when comparing further boundary or workload changes.
The measured comparison is in the productive Monday audit, `compact_trial.json`.

After the R23 exchange, ten Monday garbage trucks still return before
15:00 and the earliest arrives at 13:59. G-16's western span persists.

## DONE R21 — Whole-section preference raised Monday's operating fleet

Dispatch rejected the 14 ASL / 8 RL Monday garbage plan. The previous
clock-focused search used 10 ASL / 7 RL. Prevent small truck days and try
for roughly 1,300 ASL or 1,400 RL addresses. Preserve actual capacity,
street blocks, opposite curbs, occupied sites and both banks of a marked
alley. Allow sections to divide along supported physical boundaries when
this helps the fleet. Score actual returns before 15:00 by how early they
are. Dispatch also moved all Monday properties inside Renfrew, Cambridge,
Academy and Kingsway to ASL. Check the operating intake, measured truck
loads, stop ownership and saved maps before closing.

The December 2 operating map covers 13,268 ASL and 8,043 RL addresses with
ten ASL and six RL garbage trucks. The lightest garbage day serves 1,222
addresses. All 32 garbage loads meet capacity and minimum fill. The saved
HTML assigns all 230 homes on the six reported Linden Woods streets to G-02.
All 2,013 checked local collection blocks have one truck per equipment type
per stream. Gross-capacity, fleet search, access-preserving subdivision and
offline map tests passed. The evidence is in
`outputs/2026-12-01_weekday_truck_routes/audit/2026-12-01_productive_monday/`,
including `actual_monday.json` and `linden_woods_garbage.png`.

## DONE R20 — Friday fleet cover stopped at a high-priority tie

The first complete community run scheduled 59 garbage and 64 recycling
trucks for 19,739 Friday addresses. Six recycling trucks each had one
address. The fleet solver proved the planning-section split count, then
timed out on community ownership before minimizing truck count. A feasible
cover tied on an early objective can still scatter a community across
drivers. Keep a complete, measured community grouping as the incumbent,
compare the entire ordered objective and continue lower-priority work
within the budget. In the corrected Friday HTML, 20 garbage and 19 recycling
trucks serve the same 19,739 addresses. The number of truck assignments
across City neighbourhoods fell from 82 to 50 for garbage and 86 to 50 for
recycling. No truck serves a lone address, each of the 1,208 checked local
blocks keeps one truck per equipment type and stream, and 76 Cornish remains
on hold. A forced-timeout regression and the actual exported stops are
checked in the December 1 weekday batch audit.

## OPEN R19 — Friday ASL pickup access at 76 Cornish Avenue

Dispatch placed Friday ID 142566 on hold. The saved graph prohibits the
right turn from Sherbrook onto Cornish (restriction 20163425). Trucks can
pass the property westbound. The eastbound approach needed to reach the
right curb is unreachable from the yard and both receivers. The nearest
reachable eastbound position is beyond the frontage of parcel 182701.
Preserve the property's ASL assignment, show its location as pending and
exclude it from truck loads and schedules until dispatch confirms the cart
location. Directional tests, parcel evidence and the original receipt
are in the December 1 weekday truck batch audit.

## DONE R18 — Direction-specific access on a mapped collection street

The first Friday truck run requested a northbound pass on Arlington Street.
The frozen road inventory marks forward travel closed. Local OSRM rejected
that bearing and measured the reverse pass at 60.8 m. There were 29 Friday
pickup anchors facing the closed direction. The preceding four saved weekdays
had no anchors on a directionally restricted edge. Check directional vehicle
access when choosing both the pickup road and the legal direction. Preserve
each address and flag any unverified opposite-curb or back-lane service.
Closure dates printed in an old road note do not establish local network access.
In each verified Friday stream, one of the 29 homes was rematched to an
accessible segment and 28 use the legal reverse bearing with their curb
access flagged for review. The local router and the saved route bearings
agree. Both rows of homes backing onto McMicken retain 121 confirmed alley
pickups. The separate dispatch hold on Cornish remains open under R19.

## DONE R17 — Truck allocation separated opposite curbs and scattered Monday work

The saved Monday garbage review assigned 64 Tweedsmuir Road addresses to
G-16 and 42 to G-02, on opposite passes of the same three mapped road links.
On Whidden Gate, G-16 served 13 and G-02 served nine on its other carriageway.
G-16 joined that Linden Woods piece to work in Brockville, South River Heights
and J. B. Mitchell. The four dispatch screenshots and the before/after checks
belong in the December 1 weekday truck batch audit under
`2026-12-01_community_territories/`. Retain whole same-equipment sections,
protect both sides of actual collection blocks and prefer nearby community
work over a 15:00–17:00 return. Recheck the actual exported stops.

The verified Monday map assigns all 106 Tweedsmuir Road and 22 Whidden Gate pickups, plus Hawkesbury, Sedgeley, Sandcliffe and Brentcliffe, to G-01 for garbage and R-02 for recycling. The garbage truck serving that cluster spans 1.69 km between its farthest properties. The former G-16 spanned 4.02 km. The new intake has 21,311 addresses per stream, 41 equipment work areas and 0 planning subdivisions. Joining the shared Corydon blocks before checking limits reduced the largest RL group from 1,426 to 1,399 addresses. Preserve original planning IDs on every moved frontage. Check both carriageways, the outside houses on the same physical block and the span of the truck in the downloaded HTML.

## DONE M15 — Thursday map 15 interrupted along its public-road perimeter

Dispatch marked an uninterrupted road circuit on the screenshot. The correct
perimeter follows Sinclair, Alfred, Aikins, College, Main and Pritchard.
On all four copies the saved polygon follows the municipal network for
5,412.26 m. In the saved HTML, 292 samples per copy checked both sides of
the roads while distinguishing the original coloured street marks. All
19,316 source points kept their previous side. The original screenshot,
source geometry, prior HTML, new screen view and checks are in the Thursday
equipment audit under `2026-12-01_road_boundary/`.

## OPEN M16 — Geographic and address coverage across the five weekdays

The City-coloured weekday lands total 224.75 km² after clipping to Area 1
and taking their union. On the correct day, 85.80 km² lacks a closed
route-sheet territory. This includes 1.43 km² with open marks. A marked
access street can establish service for its homes without establishing a
closed area. Compare every source address and geographic footprint
independently. Never extend an equipment territory over a blank sheet frame.

The five registers cover every original Sheet1 row, including 420 equipment
or sheet holds and 203 boundary holds. The weekly map and exceptions CSV in
`outputs/2026-12-01_area1_weekly_coverage/` show the open cases by day.
Following dispatch approval, 23 formerly out-of-day IDs now have a checked
receiving weekday and compatible equipment. The transfer file preserves
both days, the original row and the receiving sheet. Where a property is
near a weekday edge, check its containing parcel. Keep previously generated
truck schedules associated with the exact operating upload they used.
Operations confirmed the Wednesday supplemental frontages against the other
sheets. The six existing Thursday holds and the two Friday frontage questions
remain open.

## OPEN M14 — Friday sheet edges and serving access

Operations confirmed McMicken Street acts as a rear alley from Ellice to
Cumberland. Matching on the street name alone found one Friday address.
The street and aerial photos, cadastral frontages and finite marked length
establish 121 ASL addresses with alley access. At three unit coordinates
between survey parcels, both possible lots back onto McMicken. The same
check resolves the unit on Simcoe adjoining the page 3 alley. Keep each
original ID and store the City's pickup-side reading separately.

Friday 1 page 5 reaches Ellice. On page 13, only the two marked blocks
west of Weston are RL. On page 16, the unmarked territory is ASL. The
Friday register distinguishes the page, the printed map and the operating
map. The same printed number can refer to different locations in two books.
The dispatch images, the two McMicken photos, original map backup, marked
lots and saved-result checks are under
`outputs/2026-11-30_thursday_friday_shading/audit/2026-12-01_friday_equipment/`.

Twenty-one Friday source addresses still lack a confirmed operating sheet.
271 Albany Street touches the end of the marked lane at Bruce. At 1401
Wolever Avenue a large site borders the marked lane, but the bin location
is unverified. These 23 stay in the review register until operations
identifies the sheet or collection access.

## DONE M12 — Thursday green frontages, blue streets and repeat pages

Operations found missing green front streets and rear lanes on Thursday 1
page 2 and incomplete blue frontages on page 3. The original grid-scale
filter discarded some marker ink where a printed line ran down its centre.
Read the high-resolution scan, follow each visible stroke between its ends,
and register each copy independently. A printed page number belongs to the
book. The map number in its footer identifies the route.

Page 2 now shows Alexander, Pacific, the marked portion of Ross, its
connectors and the full marked rear runs. Operations confirmed the three
blue Magnus stretches as ASL. All 137 of those source IDs are in the ASL
upload. The intervening segments remain RL. Verify the rows on both sides
of a marked frontage or alley. At 64 addresses with both forms of access
evidence the marked rear lane supplies one pickup per original ID.

Checking pale paper against the second book also restored the Scotia
riverbank, the blocks west of Main on printed map 9, and faint edges on
maps 1, 2, 8, 12 and 15. Compare streets, lots and the registered paper
where thin lines, building symbols or near-white tint interrupt a fill.
All 26 original pages, the saved map's address decisions, the Excel
register and the app upload were verified. The ten dispatch images, street
and lot overlays, original map backup, checks and live download receipt
are in `outputs/2026-11-30_thursday_friday_shading/audit/2026-12-01_thursday_equipment/`.

## OPEN M13 — Six Thursday addresses need dispatch confirmation

274 McAdam Avenue lies at the edge of printed maps 9 and 11, which give
different equipment. The serving frontage remains uncertain at 353 Elgin
Avenue, 379 and 381 William Avenue, 214 Selkirk Avenue and 960 Arlington
Street. All six remain in the review register with their source IDs. Hold
them out of the routing upload until the serving access is confirmed.
685 Matheson Avenue spans the edges of maps 11 and 13. Both maps give ASL
at that lot, and the register retains both references.

## DONE R06 — Out-of-window attempts were published as ordinary truck schedules

The dispatcher required all yard returns between 15:00 and 17:00 and asked
why Monday still showed early trucks. The fallback calculation stayed useful
for evaluating clean geographic refinements. Its publication went through
the normal schedule and download paths. The completed job reported “routes
ready” even when the original result already recorded failed clocks.

Check the complete fleet's measured yard arrivals before publishing. Check
both endpoints before rounding, exclude post-trip work, and retain the actual
early/late diagnostics. Only a qualifying fleet advances the operating
pointer. A rejected attempt has separate, labelled downloads. Its normal
schedule endpoints reject the request. Regression cases exercise both
endpoints, both streams, preserved prior schedules, older saved files and
the downloadable package. The saved Monday review retains all 42,618 address
visits and all 34 printed return times. Its ordinary operating exports have
been archived. Verification is under
`outputs/2026-11-30_route_operating_parameters/monday_4_per_minute/audit/2026-12-01_yard_window/`.

## OPEN R05 — Sixteen Monday garbage trucks and the earliest yard return

Operations reported 10 ASL and 6 RL garbage trucks, a fixed 06:15 start and
no return before 15:00. At a 1,450 daily RL maximum, six trucks fall 138
addresses short. At a trial 1,500 maximum, six RL trucks complete every
assigned address, both landfill visits and the 15:00–17:00 return. Nine
of the ten ASL trucks in that test finish early. The operating plan also
has early returns. Compare productive ASL time with actual truck-day
records before adopting the fleet. Preserve actual clocks on all maps.
The evidence is in `outputs/2026-11-30_route_operating_parameters/monday_4_per_minute/audit/`.

## DONE R04 — Comparison ranges blocked measured pickup settings

The saved operating form rejected the supplied four active garbage pickups
per minute, 11.5 stopped recycling seconds and 710 pickups per RL garbage
load. The comparison ranges had been applied to measured inputs. The form
and server now accept the operating values and check the comparison range
order separately. The saved settings, per-truck load caps and clocks were
checked against the normal Monday run, its exported schedules and offline
map. The original screenshots and verification are in
`outputs/2026-11-30_route_operating_parameters/monday_4_per_minute/audit/`.

## OPEN M11 — Faint Friday boundaries and duplicate printed map numbers

Friday 1 pages 9, 10 and 16 (printed 8, 9 and 14) contain faint background
extents. Retain the source, enhanced tint and confirmed strokes together.
The second Friday book's map labelled 10 is at Armstrong Point. The first
book also contains a map numbered 10 in the western industrial district.
Match these pages to their roads and retain separate equipment decisions.
The outline comparison shows the portion identifiable from the originals.
Keep the remaining coverage open pending confirmation. The source and map
checks are in `outputs/2026-11-30_thursday_friday_shading/audit/`.

## OPEN M10 — Wednesday source copies and unnumbered ASL streets

Operations identified the RL pocket on Wednesday 2 page 3, between Adsum,
Pipeline and Jefferson. The other copy of map 5 outlines a different pocket.
On map 11, the southeast blue runs serve RL. The separate northern blue and
black marks have ASL service. Check the original page and the dispatcher’s
selected mark together. A single colour can have different meanings on
different sheets. Map 3 uses the Winnipeg Beach Subdivision railway.

The section 2 rear lanes have adjoining source lots on both banks. Preserve
the cross-run between the branches when tracing the original red lanes.
Differentiate marked service sites from the printed territory beneath them.
The 97 units at 1655 Leila use map 8’s marked RL site and lie on the printed
map 6 territory. Bender Bay is the ASL exception on map 15.

Wednesday 1 page 5 is handwritten ASL and has no closed service boundary.
Use frontage evidence to identify addresses on the streets actually printed.
The register records their confirmation status. The sheet frame also contains
blank space. On map 8, operations confirmed both sides of the cropped alley
mark. The shared residential driveway has six Mandalay Unit B addresses on
one bank and twelve directly backing Nihal Bay dwellings on the other. Mapped
building footprints distinguish the back-to-back units. The review map shows
the interpreted driveway and the original pen mark. All ten submitted
images, original source crops, a rail comparison, frontage matches and the
saved-file checks are under
`outputs/2026-11-30_tuesday_wednesday_shading/audit/2026-11-30_wednesday_equipment/`.

## DONE R03 — RL garbage daily capacity and per-load exception

Operations confirmed a preferred daily minimum of 1,350 and a hard maximum
of 1,450 addresses passed for RL garbage. Each load may contain up to 700
pickups. The earlier form applied the shared 650 limit to RL and used a
single daily reference for that equipment across streams.

Apply the stream and equipment pair when screening section sizes, pricing a
truck day, selecting the fleet and checking the replay. Count every assigned
address toward the daily limit and apply the pickup limit between actual
dumps. Keep the lower end of the range as a fleet preference.

The solver accepted a 1,450-address RL garbage case with a 700-pickup load.
It independently rejected 1,451 addresses and a 701-pickup indivisible site.
A day with 1,349 addresses recorded a one-address shortfall. The saved
form, backup, solver examples and live Monday verification are in
`outputs/2026-11-30_route_operating_parameters/audit/stream_daily_capacity/`.
The selected Monday plan remains the 2.1 result with its original settings.

## DONE R02 — Truck load limits and pickup pace in the operating form

The November 30 screenshots showed preferred pickups per load in one panel
and normal maxima and tolerance under the receivers. They showed a single
active pace next to two stationary times and gave no per-truck maximum.
The running settings and saved Monday plan had the same garbage ceiling for
ASL and RL. The two ten-hour benchmarks measure addresses passed.

The revised form groups the minimum, target, normal maximum, tolerance and
truck limits by stream. Test that an equipment override survives saving,
reloading, subdivision screening, load selection and the full-set-out dump
check. Check that clearing it restores the shared limit and that the garbage
pace readout follows the configured value. A 1,300-address RL recycling
fixture with a 1,200-pickup limit needs one load at 90% and two at 100%.

The live check verified the effective limits in the form and all 34 loads of
the saved Monday garbage plan. The reported screenshots, updated form and
saved-settings checks are in
`outputs/2026-11-30_route_operating_parameters/audit/`.

## OPEN M09 — Tuesday rear-alley coverage and multifamily exclusions

Operations confirmed that a marked back alley serves homes on both sides
that access that run. Sections 1, 4, 5 and 8 include such cases. Match the
actual length of the marked lane to parallel parcel edges on each side.
A postal street name or a nearby road crossing does not establish access.
In section 5 both banks of both marked alleys have assigned houses, including
addresses on Buchanan Boulevard and Risbey Crescent.

The Tuesday evidence, the fourteen supplied views, the original map and
saved-file checks are in the delivery under
`audit/2026-11-30_tuesday_equipment/`. Preserve the source IDs for excluded
multifamily addresses and unresolved service access in the review register.
Keep them out of the assigned upload. The remaining interpretation questions
and address exceptions are recorded separately in that register.

The November 30 saved register and upload reconcile 21,233 IDs to the source
workbook. The two section 5 lanes have 6 and 2 IDs on opposite sides of the
short run and 41 and 61 on opposite sides of the long run. The offline map
and normal app importer reproduce the assignments. Operations confirmed RL for
the four Greenway Crescent addresses and both banks of the shared Acorn and
Berkley stretches. Section 2 follows Ness Avenue across its full width,
including addresses on Thompson Drive. Retire earlier street-specific
interpretations when applying that split. Section 11's named eastern streets
are RL and 1 Abercorn Grove is excluded. Keep the remaining properties with
uncertain access or unclear sheet coverage in the review register.

## DONE M08 — Tuesday map 9 omitted Woodhaven south of Portage

The November 30 screenshot showed a gap from Shelley Street to Sharp Boulevard
between Portage Avenue and the Assiniboine River. Both Tuesday 1 page 9 and
the letter copy show pale yellow territory there. The first trace picked up
the bright street markings north of Portage and missed the pale fill to the south.

The corrected map shows the territory in green. It contains 1,098 distinct
Tuesday source addresses that were outside every sheet marking on the first map.
Check faint tint in both copies against nearby white paper, then follow the
visible perimeter against road junctions and the riverbank. Preserve street
highlights as separate marks. The saved HTML passed offline checks on both
copies, including street locations on each side of the corrected boundary.
The reported view, before and after maps, enhanced scan and verification are in
`outputs/2026-11-30_tuesday_wednesday_shading/audit/2026-11-30_tuesday_map9_woodhaven/`.

## OPEN M07 — Weekday route copies with different ink or an unclear edge

The November 30 Area 1 review includes two legal Tuesday books, one cropped
Tuesday letter scan and two legal Wednesday books. In Wednesday 2, pages 2
and 3 both say map 5 and outline different pockets. Wednesday 1 page 4 has
long strokes without a closed perimeter. Wednesday 1 page 5 is a faded
supplemental drawing with no legible route boundary. Tuesday 1 page 9 has
bright marks on individual streets and the pale territory recorded in M08.
Operations requested a shading review to decide ASL/RL.

Use the full legal sheets for an overview and retain each copy’s marks and
margin notes in its own view. Keep the open extent approximate and the faded
page available as a registered scan. Equipment assignments for these examples
remain open. The original renders, City road alignments, traced overlays and
saved-map checks are in `outputs/2026-11-30_tuesday_wednesday_shading/audit/`.

## DONE M06 — Street names missing in the downloaded truck map

On November 29 the Monday G-01 screenshots showed the Street names control
checked at two zoom levels. The sidebar gave three work-area IDs and the map
showed no street names. The export accepted LineString label geometry, while
all 17,805 City road features in the frozen reference are MultiLineString.
The before file and both screenshots are in the Monday delivery under
`audit/2026-11-29_truck_street_detail/`.

The regenerated HTML labels both City road geometry types and shows the
neighbourhoods and address streets for the selected truck and load. All
21,309 property coordinates matched a City neighbourhood. Original stops,
sequences, route geometry and clocks match the submitted plan. The selected
street test found 33 G-01 addresses on Deer Run Dr in Load 1 and 68 in Load 2.
The saved HTML, direct download, preview and zipped HTML match byte for byte.
Chrome opened the saved file offline, switched trucks and loads, and highlighted
the correct locations at desktop and mobile widths. A historical two-stream
result also passed. The audit contains the final screenshots and verification
receipt. Keep both road geometry types in regressions and check a street shared
between loads in the actual download.

## DONE R01 — Missing section connections and idle routing workers

The November 16 sequencing changes existed on a separate branch. On the
November 25 equipment-aware planner, a truck could arrive at an expensive
section entrance because only yard/receiver-oriented alternatives were saved.
The November 26 implementation retains several complete orders and ranks
retries by measured directed driving time. At a disposal break the adjacent
trip uses the receiver. Reprice the affected truck days before fleet selection.
The job owns one bounded process pool and joins it at completion or cancellation.

The pre-change Monday benchmark also stopped after 318.94 seconds. An exchange
candidate reached the facility-pool cache key as a Python frozenset. Sorted
section lists now serialize consistently across rounds. A regression exercises
the second exchange round, both equipment types, complete library checkpoints
and replay from the candidate cache. The original failure receipt, isolated
control with this serialization fix, and revised measurements are in
`outputs/2026-11-26_routing_search/audit/`.

During the first repaired control the local road service closed a connection
after 1,449.69 seconds of computation. Docker stayed up and the next local
health check succeeded. OSRM advertised a five-second keep-alive timeout.
Both comparison programs use a fresh local HTTP connection on cache misses;
road queries remain serialized and bounded. The second facility round now
evaluates new exchange memberships and affected nearby orders while retaining
the complete first-round candidate pool for whole-stream selection.

The following automatic Monday refinement produced 5,503 garbage candidates.
Its proposed exchanges added zero viable days. The planner solved that same
set twice with identical objective values and spent 79.28 seconds on the
repeat. Keep the existing assignment in this case. A regression covers both
a duplicate-only exchange round and one that produces a genuinely new day.

The matched 41-area Monday run covered all 21,309 source IDs on their assigned
equipment in each stream. Direct trips between work areas on one load fell
from 138.56 to 116.11 minutes with the released configuration. Both streams
reused their completed fleet cover after the exchange round. All 53 loads met
capacity, minimum fill and receiver hours. Both solvers returned 22 trucks early, so this scenario still
has a return-window exception. Per-truck records and hashes are linked from
`outputs/2026-11-26_routing_search/Monday_solver_comparison.json`.

The released four-round Monday run and the control both assigned 32 trucks.
Elapsed time fell from 6,488.151 to 2,897.217 seconds with matching first-pass
cache conditions. Same-load trips between work areas fell from 305.54 to
221.16 minutes. The saved result and its address, equipment, load and replay
checks are in `outputs/2026-11-26_routing_search/Monday_automatic_refinement_comparison.json`.
All 301 Python tests and two JavaScript suites passed. The 15 early recycling
returns and the 12,922 pickup-access review entries remain visible in the plan.

## OPEN M05 - Address equipment at conflicting frontages and green site access

The November 25 confirmation supersedes historical M01/M02 readings. The
shared 42 Montrose–Waverley addresses are ASL. Across Area 1 Monday, 101
address IDs still need an equipment decision. This includes 21 on the odd side
of 451–497 Centennial (MR 3/17 and 6 give RL, MR 4 gives ASL), 74 on MR 15
where the serving access is unclear, 43 and 47 Folkestone at the break in
Edgeland Boulevard, and four addresses outside all MR coverage. Circled
Kenaston access and a green rear lane on MR 15 are different evidence from
the sheet's background shading. Retain property and pickup-side evidence.
The 62 scope-edge rows are a separate review.

The paired published workbook/map checks preserve all 21,507 source IDs and
the typed upload contains the 21,309 assigned in-target addresses. Source
image, parcel overlays, exact road traces and saved-file receipts are in
`outputs/2026-11-23_mr_vs_tm_monday_coverage/audit/2026-11-25_address_truck_types/`.
Do not infer equipment from the waste stream, a drawing-wide label, the
opposite frontage, proximity to a green access, or an isolated PL colour.

## DONE M04 - The route index obscured individual Monday Legal pages

The user flagged the sheet controls while viewing printed route 9 (MR 10).
The only source button there was Legal 1 page 5. The route index offered no
way to browse the seven Legal 2 pages directly. It also combined handwritten
truck labels from different copies of MR 6 and MR 15.

Keep the source book and PDF page number attached to each scan. The updated
map offers each book and both sets together. The route index identifies
missing counterparts. In the published file, all 24 pages opened with their
own labels and overlaid at their registered locations. The screenshot and
saved-file checks are in `audit/2026-11-24_legal_sheet_browser/` in the
Monday coverage delivery.

## DONE M03 - Omitted Monday hatching and a jagged Lindenwood route boundary

The user identified the large diagonal marker south of McGillivray on printed
route 10 and a sawtooth yellow strip near Thorncliff Bay, Hennessey Drive and
Brigantine Bay. For total Monday coverage, include the whole outlined marker
area, including white blocks inside the line. Show the hatching separately
and reproduce each scan's vehicle wording. Keep operational questions from
M01 and M02 open where alternate copies disagree.

The two legal sheets share Lindenwood Drive East. Trace one municipal road
for both sides. Farther west both sheets use the same rear edge behind the
Waterbury frontage. Printed titles can interrupt continuous fill, and narrow
pen bands can straddle a street. Preserve those widths and compare the
affected boundary with the scans before changing a coverage count.

The two user screenshots, registered legal sheets, source traces and
street-level checks are kept in the delivery's
`audit/2026-11-24_legal_hatches/` directory.

The November 24 saved map and workbook include 9.27 km² of hatched MR
territory in Area 1. The source check includes an uncoloured block inside
the McGillivray outline and three narrow pen bands on printed route 7.
Checks on both sides of Lindenwood Drive East and Kenaston Boulevard verify
the shared road edges. All 42 Thorncliff, 45 Hennessey and 44 Brigantine
addresses land inside both maps. The offline browser test also opened all
24 legal scans and checked the hatching at street scale. The four clearly
in-target addresses with no sheet match remain visible in the workbook.

## 2026-11-24 - Letter-size Monday scans cut off coloured route territory

The user flagged a pink route cut off at the bottom of the PDF viewer.
The clipped screenshot matches page 9 of the letter-size Monday Routes PDF,
printed map 8. Page 11 of Monday Legal 1 shows the same pink route continuing
through the former edge to Kenaston Boulevard. The 17 pages of Legal 1 match
the 17 original sheets in a different order. Legal 2 contains seven scans
of five of those street maps with alternate markings.

The three previously queried points at 354 Waverley St, 417 Oxford St and
447 Cambridge St fall in the newly visible shaded part of printed route 4
on Legal 1 page 15. Keep the November 23 coverage counts tied to the letter
scans. Future counts need the complete legal sheet frames and the reviewed
marker rules. The earlier 3/17 and 14/16 truck assignments remain open.
The original and legal PDF measurements, page matches, source overlays and
cut-edge comparison are in `outputs/2026-11-24_monday_legal_size_comparison/`.

## 2026-11-23 - The City contract divider crosses the southwest Monday region

The user confirmed that only Area 1 is served. The former whole-drawing
comparison treated all City Monday A and B territory as eligible. Choosing
the southwest Monday polygon alone would still include 11.58 km² of Area 2.
Trace the printed contract divider, check the labels in both SWS-2025-01
and SWS-2025-02, then intersect the MR and TM footprints. Preserve original
AddressIds regardless of which side the property point plots on.

The revised comparison has 25 clear Area 2 addresses and 22 addresses
within 35 m of the divider, including Taylor Avenue and Guelph Street.
Those 22 remain visible for review. Ten further addresses in Area 1 are
clearly outside Monday and 40 are near its weekday edge. The two review
bands are mutually exclusive in the workbook. The Area 1 shortfall is
45.59 km² and 2,789 clearly in-target addresses. The original drawings,
registered trace overlays, earlier delivery, calculations and saved-file
checks are referenced in
`outputs/2026-11-23_mr_vs_tm_monday_coverage/audit/2026-11-23_area1/`.

## OPEN M02 - RL marker interpretation, pending sheets and competing readings

Historical November 23 investigation. Use the November 25 address assignments
and M05 for current operations. The named Heubach pocket is now ASL.

On 2026-11-23 the user confirmed that the black-marked pocket north of
Grant on sheet 6 is RL and the rest of the shaded route is ASL. The same
marking is visible on sheets 1, 2 and 5. Previously, the overlay removed
these pockets altogether and interpreted the remaining route as RL.
Preserve black marker traces as positive RL evidence on these four sheets.
The user also confirmed that ASL can collect from a back lane. Derive the
truck reading from MR and the pickup side from PL independently.

The yellow territories on sheets 14 and 16 are pending at the user's
request. Sheets 3/17 remain pending under M01. At 42 addresses the black
marker on sheet 2 overlaps the ASL footprint on sheet 15. One example is
704 Montrose St, AddressId 136528. PL shows back lane there. Both MR sources
remain visible for operations review. The 274 addresses in the RL pocket on
sheet 6 give an independent check on the truck-to-side assumption. PL shows
265 front-street pickups, eight mixed-colour readings and one uncoloured reading.

The user subsequently requested a single comparison of all MR geography
with TM. Truck-type uncertainty on sheets 3/17 and 14/16, and overlapping
labels on 2/15, still count as geographic coverage. Use the union for the
area calculation and include the matched sheet 8 frontages for the address
calculation. The earlier two-area comparison identified 2,814 missing
addresses across both contract areas and preserved the reasons at AddressId level. See
`outputs/2026-11-23_mr_vs_tm_monday_coverage/`.

On sheet 6 thin pink lines on white paper east of Doncaster and Kenaston
previously entered the traced shaded territory. Compare the solid fill and
the marker outline with the original scan. Revised overlays and regression
points are saved under
`outputs/2026-11-20_monday_pickup_comparison/audit/2026-11-23_marker_correction/`.

## OPEN M01 - Shared MR sheet labels and crossed portions of ASL sheets

Historical investigation. Apply the November 25 two-pocket RL interpretation
and ASL remainder on MR 3/17. The outstanding Centennial frontage is in M05.

On 2026-11-20 the user confirmed that crossed patches are excluded, including
the strip on ASL sheet 4. MR sheets 3 (ASL) and 17 (RL) depict the same printed
territory. The user asked to leave their truck type open while comparing the
remaining footprint with City drawing SWS-2025-02 (PL). Keep both scans as
evidence, remove crossed patches from both, and count the common footprint
once. PL indicates back lane for 1,335 of its 1,336 in-scope addresses and
has one unclear reading. An operating assignment still requires confirmation.
The later clarification in M02 governs black-marked pockets on RL sheets.

The 17 scans include both coloured territories and sheet 8's highlighted road
sections. Drawing a polygon around sheet 8 would add unmarked properties.
Some other hatching lacks a precise outer line, and sheet 15 has an unscaled
handwritten Fleet extension. Preserve those limits in any subsequent review.

On the separate TM collection-day drawing, the wide black contract dashes
and overprinted road labels obscure the adjacent fills. Using the inside
edge of the black ink briefly misclassified Taylor and Guelph addresses.
Reconstruct the boundary from both fills, check the original drawing, and
flag the 35 m edge band. Ten source AddressIds are clearly outside Monday A
plus B and 59 lie inside that band on the Monday side. The source list
retains all 21,507 AddressIds. Evidence, scan overlays, and saved-file checks
are under `outputs/2026-11-20_monday_pickup_comparison/audit/`.

## 2026-11-18 - General boundary completion and tiny enclosed sites

Engine 4.8 evaluates a bounded continuation from an actual mapped road junction
to an existing mapped water boundary. It requires corroborating parallel parcel
edges on both sides of the gap, no property-interior crossing, and the complete
site, street/alley, parcel and connected-population checks. Candidate generation
has a 300 m search limit and never adds a road to the access network. A continuation
retains its unsupported-length penalty and an explicit planning-access warning.
Street names, section IDs and desired example counts are not algorithm branches.

The earlier Matheson East candidate stopped at Scotia and did not form two
polygons, so it never received a split score. Continuing it also met an
over-broad ordinary-frontage-group gate at the legitimate road intersection.
That gate now consults the actual boundary continuity assessment, accepting only
the affected road segments at a real road-following intersection. Coordinate,
site and parcel protections and genuine street/alley cuts are unchanged.

The general search generates Matheson and Polson alternatives from the same
geometry rules. Focused scores are 18.936079 for Matheson (1,071/964), 26.173310
for Polson (1,541/494), and 23.612593 unsplit. Lower is better; these are planning
costs, not travel times or a score out of 100. No weights were adjusted to force
Matheson to win. Its approximately 220 m inferred continuation contributes to
the ordinary unsupported-boundary costs and does not prove legal truck access.

The operator clarified that meaningful railway-separated communities remain
distinct, but fewer than ten surrounded service addresses should not become
their own tiny planning area. Whole pockets now join a larger contiguous owner
sharing at least 80% of their actual perimeter. Water/highway barriers remain
protected. Recorded railway exceptions cover fewer than ten addresses in total;
the remaining community must still pass the rail test. Literal rail separation
and the permitted planning exception are reported separately and truthfully.

All 270 Python regressions pass; the JavaScript map checks also pass without
network calls. Independent checks use the actual saved geometry and original
source fields, inventory all changed neighbours, and check serviced parcels,
coverage, overlap and major dividers. Chrome inspection covers 12 saved
comparison views, including parcel-gap detail, using local vectors only.

- Wednesday: 22,202 source IDs; 43 areas; 0 errors; 4 above 1,100; 3 enclosed-site unions; 3 changed comparison groups. Complete run 1196.8 s; optional search complete: True. Cache `5f4d9e246fe19dd141712b52891fb83b284198c8e396f8a19ca94d96b33fd5ff`.
- Thursday: 19,316 source IDs; 30 areas; 0 errors; 4 above 1,100; 2 enclosed-site unions; 3 changed comparison groups. Complete run 693.2 s; optional search complete: True. Cache `d50b6c458c9360587d4a9f7cb666bb5b85243ef5d46df06e8cd327abea220479`.
  Selected completion: Matheson Ave E / mapped natural edge, counts [1071, 964], score 23.612593 → 18.936079.

The six Wednesday/Thursday exports missing after the interrupted session are
restored with the checked results. All 22 other delivery-root files retain their
baseline hashes. The app at http://127.0.0.1:8765 serves the saved replacement and
preserves the active weekday. Original 4.7 results, screenshots, source backups,
code hashes and publication receipts remain in the existing delivery audit:
`outputs/2026-11-04_monday_map/audit/partition_app/enclosure_2026-11-17/`.

Local B08 is complete after saved-result and visual verification. B07 remains
open for other unresolved oversized areas and boundary/access examples. The
earlier statement that the finite road alone cannot split THU-004 remains true;
the new, explicitly inferred continuation is a different checked candidate.
No workbook upload, truck solve or live basemap request was performed.


## DONE B08 - Tiny enclosed railway sites retained as separate planning areas

User clarification 2026-11-17: railway and limited-access boundaries should
divide meaningful community populations, but should not strand fewer than ten
addresses in their own surrounded planning area. Restore the general enclosure
repair with the strict under-ten threshold; the interrupted under-100 exception
was broader than this clarification. Require one larger contiguous surrounding
owner along at least 80% of the actual perimeter. Preserve whole polygons and
all AddressIds. Retain water/highway and genuine property/frontage protections.
Record each railway exception and preserve unverified truck-access warnings;
never report literal railway separation as preserved when an exception crosses it.

Current examples are THU-025/006, THU-024/020, WED-037/004, WED-038/008 and
WED-039/022. IDs identify evidence only. Baseline engine 4.7 caches and the
pre-recovery source snapshot are preserved in the existing enclosure audit.
DONE requires regression checks, independent saved-result checks and visual QA.

Additional B07 user QA on 2026-11-17: evaluate the drawn Matheson East extension
in current THU-004 and improve the general candidate/scoring rules, with no
example-specific implementation. The screenshot is preserved as
`enclosure_2026-11-17/matheson_user_proposal_2026-11-17.png`. A diagnostic
continuation gives 1,071/964 addresses, score 18.936079 versus 23.612593 unsplit
(lower is better). It cuts no serviced parcel and creates no measured street/
alley violation or new disconnected address group. The finite mapped road alone
does not divide the parent; the extended proposal also hits an ordinary-frontage
group at a valid Scotia intersection. The approximately 220 m continuation has
unverified mapped support and is not yet an accepted/generated saved split.

## OPEN B07 - Count merges and boundary scoring ignore useful road access

Additional user QA 2026-11-18: why does the current WED-010 / WED-030 /
WED-016 arrangement use Novara Drive while crossing Leila Avenue? Interpret
the user's `0101` as WED-010 from the named streets and adjoining areas.
The current 4.8 owners contain 1,350 / 432 / 1,005 addresses respectively.
No Novara/Leila-specific production-code branch was found. The saved evidence
nevertheless does not establish that this is the best complete arrangement.

The range search first selects the complete Templeton / Novara / Amber Trail /
Strasbourg / Mandalay chain inside a 3,357-address parent: 1,920 / 1,437,
cost 47.441907. The valid Leila / Mandalay alternative produces 2,545 / 812,
cost 65.031803. These are immediate split comparisons; the search does not
compare every resulting complete multi-area arrangement before choosing.

For the later 1,437-address parent (current WED-016 plus WED-030), Leila
produces 812 / 625 with cost 18.024388, versus 1,005 / 432 at 5.673448 for
the selected connected park/road-space path. Both logged candidates have zero
street/alley continuity penalties. Leila's count component is actually lower:
0.802925 versus 0.9704. Its loss comes from full seam physical cost 10.028353
versus 4.601051 and population-enclosure cost 7.193111 versus 0.101997.
The enclosure heuristic counts 81 other addresses inside the 812-address
child's convex hull and 125 inside the 625-address child's hull. A hull is
not proof of an actual wrapping service strip or an access violation; visually
check this penalty when comparing coordinated alternatives.

Cached local Leila source segments carry 50 km/h where a speed is present;
one local segment has no speed. Novara is mapped residential with unknown
speed. Leila is inventoried as a supported municipal corridor; do not infer
that it is absent from the candidate set, or apply speeds from its eastern
segments to this western location. Keep the distinction between a mandatory
major divider and a valid, stronger optional road boundary explicit.

Reproduced the 812 / 625 membership and its enclosure score from native saved
geometry, and recalculated all four recorded comparison totals. Preserved
the exact decision entries, mapped tags, current-result hash and diagnostic
script in `audit/partition_app/novara_leila_2026-11-18/` within the existing
delivery. This is diagnosis only: no new boundary result is published. Keep
this example OPEN pending a complete affected-area comparison, protection/
access checks and visual review; do not describe the local scores as proof
that Novara is physically stronger or globally preferable to Leila.

User QA 2026-11-16, Wednesday 4.6 result `7899007b2c8f6638593e9b22f0b307abfafc5c242396fca196067fec46f388e5`
and Thursday 4.6 result `42ca46633dfc5cc58ef662789855f40d388fbcea4f35ff7e36325027399fe977`.
The user requests general rules and before/after visual QA, preserving previous
partitions. Street names and IDs below identify examples only.

- Keep under-limit natural populations separate unless a direct mapped road
  connection joins them. WED-009's northern population may combine better with
  WED-003 during truck allocation; geometric contact is not access evidence.
- Compare Templeton against the WED-008/016 Diplomat/Beecher detour. Prefer the
  stronger continuous boundary when counts and protected frontages permit it.
- Review WED-014/022 around the park and Jefferson: separate weakly accessible
  eastern strips; compare the western/southern population with the closer area.
- Separate WED-012's population north of Jefferson when its internal access is
  disconnected from the rest of its owner.
- Compare WED-005/022 alternatives using Adsum, Mandalay, Sheppard and Jefferson.
  Rear-alley service is reported as likely, not confirmed per address; preserve
  that uncertainty while comparing real road-aligned planning alternatives.
- WED-010 has two user-marked possible soft divisions through mapped roads.
  Generate multi-road alternatives usable by later whole-fleet allocation.
- THU-004 has a long unserviced industrial/rail appendage; inspect its cause.
- Compare THU-026's single address with THU-021 using actual road access.
- Compare Rupert's Land/Matheson East divisions inside oversized THU-005.
- Compare THU-012 north of Jefferson with THU-024's access and adjacency.
- Compare THU-022/020/007/003 using Arlington, McGregor, Salter, Main and
  Burrows; prevent interlocking sections and give stronger multilane roads
  appropriate physical weight using mapped evidence, never street names.
- Compare THU-013/021/017 using William, McPhillips, Sherbrook, Notre Dame and
  Isabel; preserve useful connected frontages and prefer the stronger corridor.

Additional user QA during comparison review: the first WED-010 candidate left
an orange outer ribbon wrapping the two central sections, with narrow serviced
strips along Moselle and the western/eastern edges. This is unacceptable even
when counts, parcels and coverage pass. Preserve
`wed010_wrapping_sliver_user_qa.png`; compare service-population enclosure and
complete road paths, without penalising genuinely unserved park space or
turning a population hull into a published boundary. Keep B07 OPEN until the
saved replacement has been visually checked.

Further user QA rejects the subsequent 701/657/617 focused candidate: the
green stepped residential-road boundary is worse than leaving the parent
unsplit. The user prefers a two-area option along the continuous park strip,
keeping potential pickups on both sides of a road together. Preserve
`wed010_park_two_way_user_qa.png` and `wed010_stepped_road_user_qa.png`. A valid
road path is not automatically a useful planning division. Generate complete
park/road alternatives and compare their frontage cohesion and complexity;
retain the unsplit parent when no better supported division passes. The
three-area focused candidate is withdrawn, not an accepted correction.

Cause found: averaging boundary strength omitted the cost of its full length,
and the candidate search did not connect mapped park edges with checked road
space. An early ordinary-segment group veto also rejected legitimate park-gap
alternatives before the actual street/alley assessment. The revised focused
pipeline chooses 847/1,128 along the stronger park path, retaining its explicit
28-address excess. A subsequent road-network check rejects that candidate too:
92 Baltic Bay/Innsbruck Way addresses would need the other child's roads to
reach the rest of their owner. The split and fallback stages now reject newly
stranded road populations, using the same access check as later refinements.
The earlier focused accepted-for-full-testing option was 444/1,531 on a complete park
path, with one connected mapped road population per child (four addresses still
have unmatched road access). The 1,531 count remains explicitly unresolved.
No named street is an exception. Site/coordinate/parcel protections and real
street/alley rejection remain. This was an isolated proposal, not the final
full-day result; completed whole-day findings are recorded below.

Apply full seam physical cost to fallback and continuity refinement too. A
later road-only score must not undo a better park edge selected earlier. A
passing count or a visually plausible park line is not road-connectivity QA.

Performance prevention: the first combined-path generator rebuilt an identical
path buffer for every connection. Reuse that buffer per candidate; the change
does not relax geometry checks or alter candidate choices. The indexed frontage
lookup was also checked against the complete scan on real alternatives.

Two full-day checks then reached the 30-minute app limit during optional
land-use polishing, losing their otherwise completed work. Reuse prepared
boundary linework and repeated ground searches without changing acceptance.
All 14 saved park-path alternatives have identical frontage groups and physical
scores under the reference and revised calculations. Reserve the last five
minutes for final validation: optional polishing may retain its completed
state with an explicit incomplete-search warning, but never skip ownership,
parcel, major-divider, street/alley or overlap checks. The complete result still
must pass those checks before publication. Both final runs completed the
optional search and all mandatory checks, as recorded below.

A later QA attempt was interrupted when a requested 30-second wait returned
after approximately 32 minutes. Its wall-clock deadline expired without a
completed result. Do not use those aborted wall times as compute-performance
benchmarks. The local QA workers now make a temporary system-availability
request while running, retain real elapsed and CPU times separately, and
release the request when they exit. No power-plan settings are changed.
The indexed park-path generator also reproduces all 114 reference paths in
the focused cohort, including their order and mapped connection evidence.

Screenshots, original result copies, ownership hashes and a per-example receipt
belong in `audit/partition_app/access_boundary_2026-11-16/`. Coverage alone is
insufficient. DONE requires saved outputs, access/parcel/major-divider and
overlap regression checks, plus visual review of every affected example.

Full-day Chrome QA rejected another draft: the Thursday 1,188/847 division
wrapped a service strip around 448 addresses belonging to its neighbour. A
linear enclosure penalty of `4r` was insufficient; use `4r + 120r²`, where `r`
is enclosed other addresses divided by the area's own count. This is a general
soft penalty, not a street exception. Empty parks and rivers contribute no
addresses. Preserve `browser-qa/thursday-review-2.png` as rejected evidence.
A preliminary quadratic weight of 40 still selected a smaller wrapping
458/1,577 division; preserve `thursday_small_wrapping_rejected.json` and
`browser-qa/thursday-shape-correction-probe.png` as rejected evidence too.

An optional Wednesday school/park comparison also failed parent coverage by
18.373 m² and aborted the whole calculation. Reject that specific candidate,
record the reason, and retain the valid regions. Do not suppress unrelated
errors or loosen final geometry checks. The regression suite has 248 passing
tests; the final saved-result and visual checks are recorded below.

Do not hide final access remnants behind the general road-QA warning. The
Thursday draft retained 41 Burrows and 22 Alfred/Main addresses without a
demonstrated internal connection to their area's main population. These are
specific unresolved planning-access warnings, not proved legal truck routes.
The general final-area review accounts for real short intersection links and
keeps unmatched addresses unknown.

Final engine 4.7 results, visually reviewed in Chrome using cached local vectors:

- Wednesday `8f805fc391887a4e83e4600d202306cb55ae018e3539e320b649ac2ce1f7c228`:
  22,202 unchanged source IDs, 46 areas, zero errors and zero published overlap;
  20,724 independently checked serviced parcels. Complete runtime 1,144.594 s.
- Thursday `6028b0f3bba02da73e15029034c672fa44e47dfb869f91a9e747144a44bc97a6`:
  19,316 unchanged source IDs, 31 areas, zero errors and zero published overlap;
  18,405 independently checked serviced parcels. Complete runtime 804.572 s.
- All 38 case records have actual before/after visual findings and screenshots;
  the rejected outer-ribbon comparison makes 39 views. Both optional searches
  completed. No live basemap requests, input uploads or truck solves were used.
- The full-day Amber Trails cohort is 1,350 / 469 / 156, joining complete owners
  of 1,350 / 1,005 / 432. Its rejected stepped green area and outer ribbon are
  gone. Do not describe the earlier isolated 444/1,531 option as the saved result.
- Tyndall 911/543 populations remain exact. Eighteen of the old 39 Wednesday
  populations and 19 of Thursday's 32 remain exact; not all previous satisfactory
  populations are preserved. Thursday's 2,035-address parent remains whole.

B07 remains OPEN. Four Wednesday and five Thursday areas exceed 1,100. The
Templeton split, exact two-way Amber Trails alternative, Thursday Matheson/
Rupert's Land split, requested Arlington/McGregor/Salter and Isabel arrangement,
THU-026 merge and smaller Jarvis lobe remain unresolved. Wednesday's narrow
northern road-space extension by old WED-006/023 and isolated one/two-address
site populations also remain review items. Thursday's 41/22-address access
remnants are explicitly warned. See the per-example outcomes in
[partition-access-validation.md](partition-access-validation.md) and local
`case_review.json`; REVIEWED_OPEN means inspected, not corrected or approved.

Follow-up user QA 2026-11-17 uses the current Thursday IDs, not the earlier
numbering: why not merge THU-025/006 and THU-024/020, and why is THU-004 unsplit?
Read-only checks of the native final balancing checkpoint preserve the evidence
in `thursday_native_merge_diagnostic_2026-11-17.json` in the same audit folder.
THU-025 has two addresses and THU-006 has 803. Park/recreation and railway-land
footprints trigger the small-pocket veto. The mapped local network connects
90 Sinclair to 006, but does not connect 581 McPhillips within the combined
footprint; this is not a count-limit rejection or proof of impossible access.
THU-024 is 1057 Logan, one address inside THU-020's mapped enclosure. The combined
count is 688 and a mapped road connection exists. However, the real finite rail
lines divide the combined footprint into a bank with that one service address
and a bank with 020's 687 addresses. The rail-first merge policy rejects it;
do not describe this as missing road access. Separate planning areas do not
require separate trucks. The native checkpoint is decisive: diagnostic points
from the older review context are centimetre-rounded and cannot be used as
exact keys in the raw-coordinate access lookup.
Current THU-004 is the former THU-005, with 2,035 addresses. The focused saved
comparison tested 403 split candidates: 242 gave no useful serviced division,
51 created tiny children, two divided protected groups, and 108 scored worse
than leaving the parent whole. Direct Matheson East/Rupertsland candidates did
not produce a usable division; the 1,577/458 wrapping option also lost on score.
This does not prove that a good division is impossible. The unresolved split
and the two pocket questions remain visible; no algorithm or saved result was
changed by this investigation.

## DONE B06 - Clear internal park corridor omitted from an oversized Wednesday area

User QA 2026-11-16: WED-001 in result
`d782c943502a7a6d801f52e903e39e71f9902677cba2c3d13d2e7429c0eda357`
holds 1,454 addresses. The supplied screenshot marks the continuous school/park
corridor from Inkster to Burrows. Compare useful children even when both fall
below 900; the user's approximate 800/600 counts are an example, not a quota.
The street-only Garden Grove candidates do not close through the park and
produce no useful split or tiny remnants. Generate complete supported land-use
alternatives, then retain all street/site/parcel/major-divider checks.
Preserve the screenshot and candidate evidence in the existing partition audit.
Resolved in engine 4.6, result
`7899007b2c8f6638593e9b22f0b307abfafc5c242396fca196067fec46f388e5`.
The full 22,202-address run took 503.639 seconds and splits the original cohort
into 911 and 543. It preserves every source point, all 20,724 checked serviced
parcels, major dividers and street/alley continuity. The cached before/after
map and saved CSV/GeoJSON/review verify the affected result. Two other
above-1,100 areas remain unresolved; this repair does not declare the whole
weekday balanced.

Cause and prevention: generate complete connected mapped land-use corridors as
well as ordinary streets. Union duplicate outlines before making short checked
road-space closures; omit unrelated outer-edge strips. Remove serviced property
components from imprecise public park footprints so their outlines cannot slice
residential lots. Never waive the parcel/street gates to accept a candidate.
Regressions cover a below-preferred 600/800 split, a road-gap connection blocked
by property interiors, and a public park outline intruding into a serviced lot.
Evidence: `audit/partition_app/wednesday_boundary_validation_2026-11-16.json`
and `wednesday_tyndall_before_after_2026-11-16.png`.

## DONE D04 - Shared-edge export slivers block Wednesday routing

User QA 2026-11-16 on the same saved result: address ownership passes for all
22,202 IDs, but published WGS84 polygons overlap by 30.013593 m2 along Leila.
The WED-009/010 and WED-009/017 slivers are about 4 cm wide, with areas
6.323646 and 23.689947 m2. Native overlap is zero. Shared vertices must stay
consistent through coordinate conversion; retain the material-overlap failure
gate. Explain the actual failed check in the routing UI. Evidence:
`audit/partition_app/wednesday_overlap_diagnostic.json` and the saved failed
result.

Resolved in the same engine 4.6 result. Native and published overlap are both
zero; an independent intersection-in-WGS84-then-project check confirms zero
across all 741 section pairs. Both owners now carry the same existing collinear
metric vertices before inverse projection. Numerical validity repair preserves
all polygon components and checks symmetric difference; real overlap is never
trimmed by this preparation. The existing material-overlap failure gate remains.
Regressions reproduce different nonlinear WGS84 chords from mismatched vertex
spacing and prove actual overlaps/disjoint land remain unchanged. Saved exports
and the live result API pass; 25 other root delivery files remain unchanged.
Prevention: intersect published polygons before projecting the intersection.
Projecting each polygon separately can conceal the four-centimetre export
slivers. Show actual failed error findings before secondary count warnings.

Read OPEN issues before each change and retain the prevention lessons from DONE
issues. Example streets and section IDs identify evidence only; they must never
be algorithm exceptions. Record the affected input/result, cause, correction and
verification. DONE requires a checked result, not just a proposed code change.

## DONE B05 — Ordinary road chosen over a stronger nearby land-use edge

Reported 2026-11-09 on result `08f40d8260c09abff4233e8ec837402a5078f5c7f8ad4c8edb396988706e8f4c`:
TUE-001's west-side Cullen Drive frontage should join TUE-009 using the large
school/open-space boundary behind it. A road-following split is valid but should
score worse than an available coherent school edge. TUE-012's commercial area
similarly offers a stronger division than an ordinary road. These are quality
comparisons, not new mid-block-cut violations. Highways retain higher precedence.

Expected: generate real school/commercial/open-space alternatives, then score
their continuity and separation of residential frontage above ordinary roads.
Do not manufacture connectors or route through school/commercial land. Preserve
all source IDs, served parcels, major barriers and complete-site protections.
TUE-004/TUE-009 illustrate that a weak planning seam should encourage adjacent
truck ownership; no named pair may become a forced routing exception.

Implementation and additional QA, 2026-11-10: the previous repair searched City
street corridors only, so it never compared the coherent school-edge transfer.
The new proposal search uses mapped land-use/City parcel faces, with all affected
neighbours scored before acceptance. Non-residential strength is below protected
major roads and above ordinary streets. Truck allocation receives the same weak
shared-edge evidence as a preference after feasibility and fleet priorities.

Visual QA also caught a proposed corner cut between adjacent Betsworth homes
despite a clean automated check. A projected edge ended nanometres short of its
road, so an exact intersection missed it; a new 3 cm intersection tolerance
retains this check. A property side line is not road space: proposed short
connections must avoid serviced parcel sides as well as property interiors.
The corrected local proposal keeps the complete corner frontage and uses the
actual school access gap (27 addresses transferred, candidate counts 993/930).
Resolved 2026-11-10 in engine 4.5, result `448e517113575ac1ea886fa3055b469bba454435eb7f2f33695a79a92f41b27f`. The full Tuesday run transfers 27 addresses from TUE-001 to TUE-009; their counts are 993/930. All 21,233 source IDs and coordinate/address fields reconcile, with zero material parcel cuts, major-road crossing areas or street/alley boundary flags. The offline Chrome before/after map verifies the school frontage and corner access gap. Refinement from the saved partition took 551.1 seconds; 200 Python tests pass. Receipt: `audit/partition_app/landuse_qa_validation.json`. No Tuesday truck routes were regenerated; the new affinity applies to future solves. TUE-006's unresolved oversized section remains OPEN B04.

The first whole-day comparison exposed a second scoring problem: an optional
land-use reshuffle took a satisfactory neighbour outside the requested range,
and prevented the smaller Cullen improvement. Reject such optional refinements
before accepting their edge score. Required major-divider corrections remain
earlier in the pipeline. Retest from the unchanged street-repair checkpoint and
assert the complete geometry, membership and protection groups match that saved
state; do not publish the rejected intermediate run.

The full-neighbour comparison also exposed a false 1,000-point cut at a
three-area junction: the shared road-following edge stopped at the school gap,
and the checker compared the nearest homes on opposite curbs. For a partly
road-aligned endpoint, compare ownership changes along each curb separately.
Keep the original transverse-cut check when the boundary actually crosses the
road. The complete school candidate then scores 74.7603 versus 76.1461 for the
saved boundaries; the smaller incomplete-corner alternative still fails.

Published scope: only the 27 school-frontage/corner addresses changed owner.
TUE-004 remains 645 and TUE-012 remains 858. The commercial-edge preference is
implemented, but this run did not find a better admissible replacement for
TUE-012. Do not describe its commercial example as a completed redraw or infer
that TUE-004/TUE-009 have already been assigned to the same truck.

## DONE B01 — Fragmented sections accepted despite street/alley penalties

Reported 2026-11-09: Tuesday 001/004 and 003/021 have rear-lane seams,
mid-block cuts and narrow frontage fingers. The saved Tuesday result
`3c9b51e9d347b781f2e062c80e859453c717a59157cabd0ea6e9a8135639d164`
flags 11 street breaks/3 alley splits for 001/004 and 2/3 for 003/021.
The whole-frontage fallback optimizes counts before continuity; repair can leave
violations as warnings. A section's last repaired edge may report zero penalty
although another shared edge still fails. Count status is not boundary status.

Expected: use consistent street/alley quality across every split path and all
affected neighbours. Prefer complete supported road/school/park edges over
opposite-curb strips and back-lane detours. A boundary following a road through
intersections is valid; a transverse cut between adjacent homes is different.
Do not erase frontage protections globally just because one valid road-aligned
boundary is permitted. Retain the best complete state and prevent repair cycles.

Resolved 2026-11-09 in engine 4.4. Standard and fallback admission now both pay
1,000 points for each unsupported street/opposing-alley split. Repair compares
all affected neighbours, requires strict improvement and disallows repeated
complete states. Frontage exceptions remain scoped to their actual children.
The regenerated Tuesday result has zero flagged street/alley boundaries across
all final shared edges. Chrome comparison verifies the reported frontage and
Westdale detours are removed. Receipt: `audit/partition_app/boundary_qa_validation.json`;
190 Python tests and two JavaScript suites pass.

Lesson: apply quality before accepting a candidate, and audit the whole final
partition. A clean last-edited edge cannot clear a dirty neighbouring edge.

## DONE B02 — Valid connected street corridor omitted at parent boundary

Reported 2026-11-09: the finite Dale/Rannock combination was never a candidate.
An arm reaching the parent boundary exactly was rejected for not extending
outside a buffer. Diagnostic `audit/partition_app/tue001_tue004_dale_rannock_diagnostic.json`
shows 807/1,097 addresses with complete ownership and no material parcel cuts,
versus saved 843/1,061. This diagnostic alone is not an accepted replacement.

Expected: accept mapped arms reaching the real boundary, without extending a
dead end or inventing a connector. Evaluate complete candidate quality.

Resolved 2026-11-09. Finite arms reaching the actual parent boundary are now
eligible. The corrected candidate check generates 807/1,097 with all 1,904 IDs
and zero street/alley violations. Full optimization considers the surrounding
sections too and chooses continuous road divisions without forcing this example.
Evidence: `audit/partition_app/tue001_tue004_corrected_candidate_check.json` and
the final comparison map. Lesson: boundary contact is sufficient; do not require
an artificial extension outside the parent. Keep dead-end rejection tested.

## DONE B03 — Strong roads replaced by parcel detours

Reported 2026-11-09: Portage Avenue's major corridor is crossed by commercial
parcel-shaped fingers. Related screenshot: a narrow opposite-curb strip near
Bruce/Lodge has a school boundary behind it; Conway/Moorgate between Ness and
Bruce is another poor ownership protrusion at 003/021.

Expected: rail, water and physically major roads take precedence over count
balancing. Use mapped speed, carriageways, lanes/width and actual land-use edges,
never street names. A single frontage/parcel must not silently dissolve a major
corridor or drag neighbouring residential territory across it. Audit every
final boundary, including boundaries inherited from natural sections.

Implemented speed policy: explicit speeds above 60 km/h are strong dividers;
60 km/h roads also qualify with mapped arterial/highway classification.
Unknown speed is unknown. Ordinary residential roads do not become major roads
merely to reach an address target.

Resolved 2026-11-09. Controlled-road evidence propagates to matching finite City
centreline segments despite source offsets. The final major-road gate checks
populated banks independently. Portage now follows the corridor, the reported
Conway/Moorgate strip's 80 IDs all belong to revised TUE-003, and the Strathmillan
frontage detour is removed. No street-name or area-ID exception was added.
Final Tuesday: 21,233 IDs, 36 areas, zero major-road crossing areas, zero material
parcel cuts and zero ownership/geometry errors. Comparison:
`Tuesday_boundary_QA_review.html`; complete evidence in the validation receipt.

Lesson: carry physical evidence between source representations and independently
check the published geometry. Count/parcel protection cannot silently dissolve
a major corridor. Retain small isolated populations when a real barrier prevents
merging them.

## OPEN B04 — Municipal split gate inconsistent with fallback

Reported 2026-11-09: TUE-006 has 3,432 addresses. Westwood/Kirkfield gives
2,586/846. A fully road-aligned opposing-curb group was vetoed just because the
candidate is municipal, while another group genuinely separates neighbouring
same-side homes and parcel 187470 is materially cut. The separate whole-frontage
fallback stopped on one disconnected protected group.

Expected: apply road-following exceptions by geometry, not candidate label.
Preserve real coordinate/site/parcel and mid-block protections. Do not waive all
municipal checks or imply that the municipal split alone meets 1,800/2,000.
Evidence: `audit/partition_app/tue006_municipal_split_diagnostic.json` and
`Tuesday_TUE-006_municipal_boundary_review.html` in the existing delivery folder.

Partial correction 2026-11-09: municipal candidates now receive the same genuine
road-following exception as other candidates, and fallback quality is scored
consistently. TUE-006 still has 3,432 addresses in the checked 4.4 result. Real
same-frontage/parcel constraints remain; no artificial 1,800/2,000 cap or waiver
was introduced. Keep this issue OPEN until a valid better division is generated.

## DONE D02 — Disconnected cadastral land joined populations across highways

The new major-road gate found five rural addresses grouped across highways.
One source parcel ID covered four disconnected pieces; only one held the service
point. Whole-ID geometric protection pulled the remote pieces and their populated
neighbours into one section. Protect each complete connected serviced component,
preserving its original parcel ID. Shared sites and coincident points remain
protected. The full run now keeps the three physically separated populations
apart and passes all parcel/coverage/major-road checks. Synthetic regressions
also verify whole local parcels and real shared-site conflicts.

Lesson: a cadastral identifier is not proof of physical connectivity. Unoccupied
remote land must not establish collection adjacency across a major barrier.

## DONE D03 — Geometry comparison failures and repeated scoring work

Expanded all-neighbour scoring exposed mixed-precision GEOS overlays and isolated
corner contacts masquerading as shared dividers. Compare unchanged coordinates
without precision metadata and keep only actual shared linework. Repeated seam
buffers and full municipal/park buffers also dominated runtime; reuse local
buffers and clip evidence to the relevant window. One difficult edge fell from
37.428 to 2.121 seconds with identical complete quality output. The final full
Tuesday run completed in 544.367 seconds. Evidence: regression tests,
`boundary_score_equivalence_1.json` and `boundary_qa_staged.log` in the audit folder.

Lesson: profile and prove score equivalence instead of weakening geographic
checks to make the calculation faster.

## DONE D01 — Monday-only upload and stale day state

Resolved 2026-11-09. Row weekday takes precedence over worksheet/filename;
mixed-day input requires selection, and old map/routes clear on replacement.
Tuesday CSV/XLSX retain all 21,233 IDs; Monday remains 21,507. Receipt:
`audit/partition_app/tuesday_webapp_validation.json`; 177 Python tests and two
JavaScript suites passed at delivery. The user handles uploads/flow review.

Lesson: day identity must follow import, labels, cache, exports and route
compatibility; changing a filter alone is insufficient. Preserve original IDs
and never concatenate overlapping workbook sheets.

## Standing lessons from earlier user QA

- Natural geography first, then merge/regroup only where useful. Do not raid a
  satisfactory neighbour simply to enlarge an undersized section.
- A small count deviation is preferable to an unsupported mid-block or
  opposing-alley split. A whole ordinary road can be a supported divider when
  stronger alternatives do not give a useful division.
- Merge under-100 pockets to a compatible nearby larger area within 500 m,
  unless a real major boundary or remoteness prevents it.
- Truck counts are outputs. Keep adjacent work together, prefer whole sections,
  include every disposal trip and right-side road pass, and never manufacture
  waiting to make a short route look productive.
- Preserve accepted outputs and source files. Back up corrections in their
  existing audit folder, validate offline first, and distinguish a diagnostic,
  a code fix and an actually regenerated/verified app result.
