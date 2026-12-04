# Winnipeg residential ASL and rear-load routing

## December 3 Tuesday driver boundaries

For the two Tuesday ASL trucks that meet in Crestview, G-08 owns the east
side of Cavalier Drive and G-04 the west side. Between Whytewold Road and
Strathmillan Road, G-13 owns the 108 ASL properties from Bruce Avenue south
to Lodge Avenue. From Lodge to Portage Avenue, G-07 owns 91 ASL properties
and G-12 serves the nine confirmed RL pickups. Dispatch chose these boundaries
with a fixed fleet. A workload target can be exceeded within the saved hard
daily ceiling and actual load capacity.

For productive garbage routes, check the final fleet for small detached
pickup groups and consistent ownership on both banks of a mapped street.
An independently supported street divider may have a different driver on
each bank. Preserve directed passes, parcels, marked alley pairs, pickup
coordinates and field access flags. Price the complete affected truck days
and record their actual return times. The Tuesday replay moved 190 addresses
among four trucks. All 21,097 addresses and both disposal trips per truck
were verified in the December 3 offline garbage map.

The subsequent independent run starts with the December 2 fleet and the
mapped roads. It found the two Lodge blocks, measured both driver
orientations and selected the requested boundary. G-13 has 1,322 addresses
and returns at 14:57. G-07 has 1,293 and returns at 14:48. A straight
boundary at Whytewold would have given G-07 1,401. The same search kept the
original Cullen routes when a consolidated alternative left one driver
with 911 addresses and a 13:21 return. The final search prices keeping the
original routes for each pair as well as changing their boundary.

Record dispatch feedback as local address groups and check every saved
weekday revision against them. Source identity, ASL/RL, pickup access,
original and pickup coordinates, actual load limits and the previously
verified territories are independent checks. See
`scripts/check_truck_boundary_feedback.py` and the review under
`outputs/2026-12-03_automatic_garbage_boundaries/`. The older Monday
River Heights split is open under R24.

## December 3 Wednesday Templeton proposal

Assign the 21 circled ASL pickups on the north side of Templeton Avenue east
of Garden Park Drive to G-04 in the review map. The 80 opposite-side pickups
belong to G-14 and the 124-home Meredith/Farlinger pocket belongs to G-05.
The proposed truck days contain 1,354, 1,248 and 1,296 addresses respectively.
The proposal covers ownership. Revised route times are pending.

## December 2 dispatch frontage review

The Tuesday operating list has 14,790 ASL and 6,307 RL addresses. Dispatch
confirmed both backing rows along the Olive–Whytewold alley from Portage to
Ness (127 addresses, including six rear-access corner sites on Bruce and Lodge)
and the Strathmillan–Davidson alley from Portage to Lodge
(46). Each address carries the exact mapped collection segment. The other
Tuesday operating decisions cover Kay at Redfern, Turner, Vavasour, Fidler,
Harmon, Hind, Rowand and the marked western frontage ends at Hearne, Keating,
Kane and Traill. Across Tuesday, 85 existing RL addresses became ASL and 34
existing ASL addresses became RL. The Wednesday list has 13,964 ASL and 7,930
RL after confirming 234 ASL pickups on the Rivergrove and Riverbend exhibits.
The original property coordinates, weekday transfers and intake IDs are preserved.

For productive garbage days, compare joint exchanges among nearby drivers
of the same equipment type. Use occupied parcels, both sides of a finite
collection block, uninterrupted street runs, physically connected neighbours
and City neighbourhoods. Check a genuine transfer of a late driver's detached
work when adjacent trucks already serve that area. Price complete days for
the alternative before choosing it, including both unloads and the yard
return. The gross workload targets and hard ceilings still apply.

The five verified Area 1 garbage maps scheduled 103,339 addresses. One Friday pickup, 76 Cornish Avenue, remains pending access. Same-equipment stretches with multiple drivers changed from 152 to 98. The ASL/RL fleet is Monday 10/6, Tuesday 12/5, Wednesday 11/6, Thursday 8/6, Friday 10/6. 41 truck days return before 15:00 and 0 after 17:00. Every scheduled truck has two measured unloads and every protected residential collection block has one same-equipment driver.

## 2026-12-02 — Driver ownership between major intersections

Dispatch wants one driver on a continuous residential street between major
cross streets wherever the truck can carry the work. Apply this preference
throughout the weekday garbage fleet. Treat ordinary intersections and
changes in road-network segment IDs as continuous service. Check both
frontages of a local block, occupied parcels and opposing houses using the
same mapped rear lane. A road, rail or water barrier can support a change
in territory. A different truck in the middle of a residential cluster needs
operating evidence. Compare full truck days for both sides of a transfer.

The 1,300 ASL and 1,400 RL targets count every assigned address. A complete
street can justify some overtime while the trucks stay within the gross
ceilings, receiver hours and per-load limits. Prefer a return between 15:00
and 17:00, and as close to 15:00 as feasible for an early crew. Retain real
arrival times and the existing fleet when evaluating geographic improvements.

The revised offline maps and the live planner downloads match. Across the five
days, 205 continuous stretches had multiple same-equipment drivers in the
previous maps and 152 do in this revision. Same-equipment handoffs fell from
220 to 164. All 8,742 protected collection blocks have a single owner. The
five fleets serve 103,339 distinct routable addresses, exactly once apiece,
and retain Friday 76 Cornish Avenue as pending. Every scheduled truck makes
two loads within its limits. Of the 80 truck days, 39 return between 15:00
and 17:00 and 41 return early. A start at 06:15 remains fixed.

| Garbage day | ASL / RL trucks | Shared street stretches, previous to current | Before 15:00 |
| --- | --- | --- | --- |
| Monday | 10 / 6 | 57 to 39 | 11 |
| Tuesday | 12 / 5 | 36 to 23 | 11 |
| Wednesday | 11 / 6 | 28 to 20 | 2 |
| Thursday | 8 / 6 | 48 to 38 | 1 |
| Friday | 10 / 6 | 36 to 32 | 16 |

Monday G-10 now serves the 260-address River Heights interior patch. Its
complete day has 1,363 addresses and a 14:40 return. G-11 serves 1,367 and
returns at 14:44. Tuesday G-01 serves all 112 Westgrove Way ASL addresses.
G-01 and G-02 share the larger north Westdale workload, with 685 and 417 ASL
addresses north of Rannock/Acorn respectively. The five verified HTMLs and
ZIP are in `outputs/2026-12-02_garbage_truck_routes/`. The comparison on the
same parcel geography, remaining street owners and truck capacities are in
the delivery's `audit/street_ownership/` folder.

## 2026-12-02 - Earlier five-day garbage maps with shared-boundary scoring

The five-day garbage archive covers 103,339 of 103,340 input addresses. Friday ASL 76 Cornish Avenue remains pending pickup access. Each routable AddressId appears exactly once. Workloads use gross addresses. Expected lifts use 90% set-out. Capacity and final unloading were checked against each truck and day. The HTML files and ZIP are in outputs/2026-12-02_garbage_truck_routes/. After dispatch's G-02/G-03 exchange, the same test improved three additional Monday truck pairs. The final 16-truck Monday fleet has no further improving pair among the 9,428 measured territory choices checked. Monday garbage travel fell from 1,995.72 to 1,990.86 km and paid hours changed from 139.10 to 139.14.

Monday uses 10 ASL and 6 RL trucks for 21,311 addresses. Crews return from 13:58:47 to 16:41:55, with 10 before 15:00 and 0 after 17:00. The saved map has 2,013 checked collection blocks and 14 work areas flagged for boundary review.

Tuesday uses 12 ASL and 5 RL trucks for 21,097 addresses. Crews return from 14:02:34 to 15:27:46, with 11 before 15:00 and 0 after 17:00. The saved map has 1,896 checked collection blocks and 3 work areas flagged for boundary review.

Wednesday uses 11 ASL and 6 RL trucks for 21,894 addresses. Crews return from 14:25:36 to 15:54:08, with 3 before 15:00 and 0 after 17:00. The saved map has 1,872 checked collection blocks and 4 work areas flagged for boundary review.

Thursday uses 8 ASL and 6 RL trucks for 19,298 addresses. Crews return from 14:59:58 to 16:53:32, with 1 before 15:00 and 0 after 17:00. The saved map has 1,753 checked collection blocks and 10 work areas flagged for boundary review.

Friday uses 10 ASL and 6 RL trucks for 19,739 addresses. Crews return from 13:54:10 to 14:51:36, with 16 before 15:00 and 0 after 17:00. The saved map has 1,208 checked collection blocks and 4 work areas flagged for boundary review.

## 2026-12-02 - Garbage territory ownership at Marksbridge and Hennessey

Dispatch approved a reciprocal exchange between Monday garbage G-02 and G-03.
G-02 now serves all 74 addresses in the Marksbridge piece, and G-03 serves
all 134 in the Hennessey piece. Their workloads are 1,202 and 1,282 addresses
and their measured yard arrivals are 13:59 and 14:16. They use two loads each.
A Monday fleet-wide check subsequently improved three other truck pairs at
the same fleet size. Across the four exchanges, eight truck schedules changed.
Total garbage travel fell from 1,995.72 to 1,990.86 km. The remaining fourteen
weakly attached work areas have no improving two-truck exchange among the
9,428 measured territory options checked. The
Monday garbage-only map is in `outputs/2026-12-02_garbage_truck_routes/`.
The earlier combined Monday link also includes the exchange.

On productive routes a work area incurs 120 score points when another
compatible, road-accessible neighbour shares at least 100 m of border and
more than four times the contact with its own truck's territory. The
allocator tests complete transfers and reciprocal exchanges. It checks the
best available pairs against the entire ordered fleet score after a
time-limited solve. Load requirements, lateness and truck count keep
precedence. Protected blocks, gross-address limits and measured clocks apply.
The revised Monday garbage range is 13:59–16:42, with ten returns before 15:00.

## 2026-12-02 - Verified Monday workload and fleet

Monday covers 21,311 addresses per stream, including 13,268 ASL and 8,043 RL. Garbage uses 10 ASL and 6 RL with 1,222–1,379 addresses per truck. Crews start at 06:15. Garbage yard arrivals run from 14:04 to 16:42, with 10 before 15:00 and zero after 17:00. Recycling uses 11 ASL and 6 RL with 17 loads, returning from 12:29 to 14:52. Both streams cover every operating ID exactly once. The public Monday download and five-day archive are in outputs/2026-12-01_weekday_truck_routes/.

The whole-section plan used 14 ASL and 8 RL garbage trucks. The revised Monday plan uses six fewer trucks. All 2,013 checked equipment-specific local collection blocks have one owner per stream. The offline map assigns all 230 addresses on Tweedsmuir, Whidden, Hawkesbury, Sedgeley, Sandcliffe and Brentcliffe to G-02 for garbage. Use supported physical subdivision candidates, retain measured incumbents and compare complete connected covers against gross workload, early returns and community cohesion. The longest garbage territory (G-16) spans 9.28 km between its most distant serviced properties. The western Wilkes South addresses and actual early returns remain visible for dispatch review.

## 2026-12-02 – Monday garbage workload targets

Dispatch assigned the Monday properties east of Renfrew, west of Cambridge,
south of Academy and north of Kingsway to ASL for both streams. This moved
797 addresses from RL to ASL. The operating upload contains 13,268 ASL and
8,043 RL addresses. Source IDs and pickup access carry forward.

The garbage solver targets 1,300 addresses passed per ASL and 1,400 per RL.
The workload penalty increases gradually through 1,340 ASL and 1,430 RL,
then more steeply up to the hard maxima of 1,370 and 1,450. Garbage trucks
plan two loads with at most 650 ASL or 710 RL pickups per load. Recycling
retains its own capacity profile. The 06:15 start, 90% set-out assumption
and 15:00–17:00 yard target apply to measured truck days. The supervisor's
10 ASL and 6 RL comparison applies to garbage.

## 2026-12-01 - Truck maps after verified weekday transfers

Monday, Tuesday, Wednesday, Thursday and Friday ran in that order after the verified transfers. All used the saved Monday equipment limits and community priority. Crews start at 06:15 and target a 16:00 yard return within the 15:00–17:00 window at 90% set-out. Each operating address is accounted for once per stream. Dispatch placed 76 Cornish Avenue (Friday ASL, ID 142566) on hold until its right-side collection access is confirmed. The Friday HTML marks its location and excludes it from both truck schedules. All selected trucks passed the daily and load-capacity checks. The offline HTML maps and verification receipts are in outputs/2026-12-01_weekday_truck_routes/.

Monday · 21,311 routed addresses per stream. garbage 22 trucks (14 ASL, 8 RL), returns 11:03–15:10, 21 early and 0 late. recycling 22 trucks (14 ASL, 8 RL), returns 10:18–13:52, 22 early and 0 late.

Tuesday · 21,097 routed addresses per stream. garbage 27 trucks (18 ASL, 9 RL), returns 10:26–15:08, 26 early and 0 late. recycling 27 trucks (18 ASL, 9 RL), returns 08:58–13:53, 27 early and 0 late.

Wednesday · 21,894 routed addresses per stream. garbage 28 trucks (15 ASL, 13 RL), returns 10:23–15:27, 26 early and 0 late. recycling 28 trucks (15 ASL, 13 RL), returns 08:26–13:28, 28 early and 0 late.

Thursday · 19,298 routed addresses per stream. garbage 21 trucks (12 ASL, 9 RL), returns 10:06–15:27, 18 early and 0 late. recycling 21 trucks (12 ASL, 9 RL), returns 08:37–13:30, 21 early and 0 late.

Friday · 19,739 routed addresses per stream. 1 pending pickup. garbage 20 trucks (13 ASL, 7 RL), returns 10:16–14:57, 20 early and 0 late. recycling 19 trucks (12 ASL, 7 RL), returns 10:20–13:27, 19 early and 0 late.

Community maps report the actual early and late arrivals for each truck.

## 2026-12-01 - First Friday fleet before the community-search timeout correction (superseded)

Monday, Tuesday, Wednesday, Thursday and Friday ran in that order after the verified transfers. All used the saved Monday equipment limits and community priority. Crews start at 06:15 and target a 16:00 yard return within the 15:00–17:00 window at 90% set-out. Each operating address is accounted for once per stream. Dispatch placed 76 Cornish Avenue (Friday ASL, ID 142566) on hold until its right-side collection access is confirmed. The Friday HTML marks its location and excludes it from both truck schedules. All selected trucks passed the daily and load-capacity checks. The offline HTML maps and verification receipts are in outputs/2026-12-01_weekday_truck_routes/.

Monday · 21,311 routed addresses per stream. garbage 22 trucks (14 ASL, 8 RL), returns 11:03–15:10, 21 early and 0 late. recycling 22 trucks (14 ASL, 8 RL), returns 10:18–13:52, 22 early and 0 late.

Tuesday · 21,097 routed addresses per stream. garbage 27 trucks (18 ASL, 9 RL), returns 10:26–15:08, 26 early and 0 late. recycling 27 trucks (18 ASL, 9 RL), returns 08:58–13:53, 27 early and 0 late.

Wednesday · 21,894 routed addresses per stream. garbage 28 trucks (15 ASL, 13 RL), returns 10:23–15:27, 26 early and 0 late. recycling 28 trucks (15 ASL, 13 RL), returns 08:26–13:28, 28 early and 0 late.

Thursday · 19,298 routed addresses per stream. garbage 21 trucks (12 ASL, 9 RL), returns 10:06–15:27, 18 early and 0 late. recycling 21 trucks (12 ASL, 9 RL), returns 08:37–13:30, 21 early and 0 late.

Friday · 19,739 routed addresses per stream. 1 pending pickup. garbage 59 trucks (33 ASL, 26 RL), returns 09:36–14:43, 59 early and 0 late. recycling 64 trucks (38 ASL, 26 RL), returns 08:14–12:51, 64 early and 0 late.

Community maps report the actual early and late arrivals for each truck.

## December 1, 2026 · Community truck territories

Dispatch ranks compact territories and single-truck ownership of both sides
of a residential collection block ahead of the 15:00–17:00 yard target.
The 06:15 start, receiver hours, final unload, equipment and capacity limits
still apply. The default truck calculation retains whole sections for each
equipment type. First test whether a neighbouring section can serve an
entire shared block within its limits. This reduced Monday's largest RL
section from 1,426 to 1,399 addresses on the verified intake. A remaining
daily limit, planned-load capacity or infeasible receiver visit can require a
mapped split. The original return-window scenario is
available in Operating parameters.

## December 1, 2026 · Five-day Area 1 coverage

The five City A + B weekday regions on SWS-2025-01 cover 224.75 km² in
Area 1. Closed same-day route territories, including dispatch-confirmed
Friday extensions, cover 138.95 km². A further 1.43 km² has only open
hatching or street ink. The weekly union counts overlapping weekday edges
once. The offline map shows the City drawing, same-day gaps and individual
address decisions in `outputs/2026-12-01_area1_weekly_coverage/`.

The original Sheet1 contains 104,022 distinct IDs. Dispatch approved a
weekday change when the receiving City day, route sheet and equipment agree.
All 23 candidates passed, including the parcel check at 3406 Assiniboine.
The five operating uploads now contain 64,087 ASL and 39,253 RL addresses.
The 682 exceptions comprise 420 equipment or sheet holds, 203 boundary
holds, 58 outside the five weekday colours and one explicit exclusion.
The original workbook weekday and row are preserved in the transfer CSV
beside the weekly map. Each ID has one operating disposition.

Thursday printed map 15 follows Sinclair, Alfred, Aikins, College, Main
and Pritchard. All four copies use the City road centrelines. The corrected
5.41 km perimeter leaves all 19,316 source-address memberships intact.

On Wednesday 1 page 5, dispatch confirmed ASL for matched homes without
another serving sheet. Of 1,707 visible frontages, 570 already had an owner
and 1,000 had only the supplemental sheet. The remaining 137 also touch map
4's open marks. Either reading gives ASL, and each address enters the upload
once. This produced 13,724 ASL and 8,161 RL addresses on the original
Wednesday intake. Nine verified transfers bring the operating figures to
13,730 ASL and 8,164 RL.

## December 1, 2026 · Friday equipment assignments

The Friday intake has 19,764 original address IDs. The routing upload contains
12,379 ASL and 7,360 RL addresses. Both streams use the same truck type at
each address. The register holds 23 addresses for review and records two
outside the Area 1 Friday boundary.

On Friday 1 page 2, McMicken Street serves as the pickup alley from Ellice
to Cumberland. All 121 adjoining Friday addresses have ASL and alley access,
including the homes facing Furby and Langside. Page 3 has three ASL alleys
serving 321 addresses. The upper limit on page 5 is Ellice Avenue. On page 13,
the two marked blocks west of Weston contain 94 RL addresses. The rest of
the sheet is ASL. On page 16, both banks of the Sackville–Amherst alley
are RL (119 addresses) and the remaining section is ASL.

Friday's upload carries McMicken in the optional PickupStreet column. The
planner matched all 121 properties to the named public road in the local
network, with the correct travel direction on either side. The furthest
property coordinate is 37.02 m from its mapped pickup position.

The offline Friday map and both Excel files are in
`outputs/2026-11-30_thursday_friday_shading/`. The register's Pages sheet
relates all 25 source pages to the 15 operating territories. Friday 1 pages
11 and 17 repeat pages 2 and 4. Printed map 10 means Armstrong Point in
Friday 2 and the Wall Street industrial area in Friday 1.

## December 1, 2026 · Thursday equipment assignments

Operations provided rules for all 15 Thursday routes in Area 1. Thursday 1
has 18 pages. Pages 14, 17 and 18 repeat the printed routes on pages 5, 3
and 8, respectively. The eight pages of Thursday 2 show additional copies.
Each copy retains its own pen marks. The address register's Pages sheet
relates every source page to the instructions used.

The red printed lines identify rear alleys and the yellow lines identify
front streets. A marked alley serves the lots backing onto either bank. A
marked front street serves the frontages on either side. When both are
marked for the same house, the rear lane supplies access. Garbage and
recycling use the same assigned equipment. The three marked stretches of
Magnus Avenue on Thursday 1 page 3 are ASL, as are Burrows from McKenzie
to Main and the marked Alfred and McKenzie frontages. The two intermediate
unmarked stretches of Magnus are RL.

The verified register retains all 19,316 original Thursday IDs. The app
upload includes 10,767 ASL and 8,531 RL. Six need an equipment or frontage
decision and 12 lie outside Area 1 Thursday. The printable source inventory,
offline address map and Excel workbooks are under
`outputs/2026-11-30_thursday_friday_shading/`.

## December 1, 2026 · Hard yard-return window

Every truck in a published schedule must arrive at the yard from 15:00 to
17:00 inclusive at 90% set-out. The 06:15 crew start is fixed and 16:00 is
preferred. Post-trip work contributes to paid hours after arrival. The
planner checks actual arrival seconds and keeps failed attempts as explicitly
labelled reviews. A later failed attempt preserves any previous qualifying
schedule and displays the outcome of the latest calculation.

The December 1 check used all 32 saved territory pools from the November 30
Monday run. Across all four subdivisions, 24,145 garbage route options and
24,049 recycling options were evaluated. Even when the in-window territories
from all subdivisions were available together, 3,123 ASL garbage addresses
had zero eligible candidates. The hard window also left 14,225 recycling
addresses outside the tested in-window territories. No tested combination
could meet the window for either stream under the saved limits. The archived
truck clocks remain available in the Monday return-window review.

## Monday supervisor fleet and Thursday/Friday map review, November 30, 2026

Operations confirmed a fixed 06:15 start for every truck. At 90% set-out,
15:00 is the earliest yard return, 16:00 is the target and 17:00 is the
latest. The supervisor's 10 ASL and 6 RL comparison applies to Monday garbage.
The workspace uses 4 active garbage pickups per minute, 11.5 stopped seconds
in both streams, and maximum garbage loads of 650 ASL and 710 RL pickups.
The saved RL garbage daily range is 1,350–1,450 addresses passed.

Each stream covered all 21,309 Monday addresses once. With 10 ASL and 7 RL,
13 garbage trucks returned early (fleet range 13:28–16:23) and 16 recycling
trucks returned early (12:30–15:27). Every planned load met capacity, minimum
fill and receiving hours. Six RL trucks at 1,450 can pass 8,700 of the 8,838
RL addresses. A separate test raised only the RL garbage daily maximum to
1,500. Six RL trucks served 1,462–1,484 addresses each and returned from
15:02 to 16:14. With ten ASL trucks, nine returned before 15:00. The full
16-truck return window remains unresolved. Both maps and their schedules are
in `outputs/2026-11-30_route_operating_parameters/monday_4_per_minute/`.

The Thursday and Friday area reviews include 26 and 25 source pages,
respectively. Both City A+B drawings are clipped to Area 1. Routes with the
same printed number can have different extents or ink in the two books.
Each page can be reviewed and classified separately. Friday 1 pages 9, 10
and 16 have faint territory boundaries. Their enhanced scans are available
beside the traced evidence. The maps and their checks are in
`outputs/2026-11-30_thursday_friday_shading/`.

## Wednesday equipment and revised yard returns, November 30, 2026

The assigned Wednesday workbook is available through the normal weekday
selector. The full register preserves all 22,202 source IDs and distinguishes
the operating sheet from any overlapping printed territory. The offline
review map includes all 20 source pages and searchable address decisions.
The third marked alley on section 8 serves the six Mandalay Drive Unit B
addresses and twelve Nihal Bay dwellings directly backing the shared drive.
The current upload contains 12,587 ASL and 8,161 RL addresses. The register
retains 1,326 for assignment review, 110 for boundary review and 18 outside
the Area 1 Wednesday target. The 1,326 include 1,137 matched only to the
unnumbered ASL sheet.
The delivery is in `outputs/2026-11-30_tuesday_wednesday_shading/`.
The separate operating instruction for new garbage and recycling truck plans
is a 15:00–17:00 return to the yard, with 16:00 onward preferred, at 90%
set-out. With the 06:15 crew start, 16:00 represents 9 h 45 min on duty.
The earlier November 30 Monday run assigned each stream 10 ASL and 7 RL trucks
with 21,309 address visits per stream. G-07 and G-13 returned at 14:48.
The other 15 garbage trucks met the window. Recycling returned between
11:35 and 14:30 on all 17 trucks. The saved plan has unresolved early returns.

## Truck load limits and pickup pace, November 30, 2026

The operating form shows ASL and RL limits for each collection stream. Both
garbage and recycling are in operation. Operations confirmed a preferred
1,350–1,450 addresses passed per day for RL garbage, a hard daily maximum of
1,450 and 700 pickups per load. ASL garbage starts at 1,300 per day and 650
per load. Recycling starts at 1,300 ASL and 1,400 RL addresses per day,
with a normal load maximum of 1,350 and up to 27 additional pickups.
New plans use each row's daily maximum for territory and fleet selection.
The preferred minimum can yield to coverage and the operating clock.
The effective load maximum also governs the comparison at 100% set-out.
Organics has separate ASL and RL capacity rows. It starts unselected, with
the capacity, stopped time, planned loads and receiver left for the operator.

Garbage's 3.25 pickups per minute includes local driving and stopped service.
At full set-out the planner compares the measured collection time with 18.46
seconds per pickup. At 90% it saves only the stopped time for absent carts.
The default stopped times are 12.5 seconds for garbage and 8.5 for recycling.

## Tuesday address equipment, November 30, 2026

The Tuesday Area 1 map and address register now apply operations' decisions by
printed section. A marked rear alley serves the adjoining properties on both
sides. An address may be on another street. Use the containing property and
the actual marked run to establish that connection. The City pickup-side
drawing remains a separate field. Each assigned ID has one truck type for
both garbage and recycling.

The Tuesday review and upload workbooks are in
`outputs/2026-11-30_tuesday_wednesday_shading/`. The review records the
source ID, section, evidence and decision for every Tuesday address. The
assigned upload is the Tuesday example in the app. The map supports lookup by
address or source ID. Operations confirmed that map 9 and Greenway Crescent
are RL. The rules for sections 13 and 14 apply to named frontages. The marked streets east of section 14 and
the blue streets on section 15 were read separately.

In section 2, all 162 addresses north of Ness Avenue are RL and all 1,386 south
of Ness are ASL. This includes the 89 Thompson Drive addresses south of Ness.
In section 11, 1 Abercorn Grove is excluded. Both sides of Acorn Place, Berkley
Street, West Park Place and Dumore Bay are RL. The Charleswood Road run between
Roblin and Rannock is RL. Both sides of Roblin Boulevard, Betsworth Avenue
and Rannock Avenue are RL between Charleswood and Berkley. The map shows the
named street segments. The rest of section 11 follows its ASL sheet label.
Membership near the City Tuesday edge uses the source point, route-sheet
evidence and the containing parcel.

The upload contains 21,086 addresses, with 14,730 ASL and 6,356 RL. Of the
remaining rows, 101 need a truck or route-sheet decision, 31 need a scope
boundary check, 14 fall outside the Tuesday target and one is excluded.

## Tuesday and Wednesday route sheets, November 30, 2026

Operations is reviewing the Tuesday and Wednesday Area 1 truck assignments.
Each weekday has an offline map with separate views for shaded and unshaded
territory, open pen strokes and colour-marked streets. Each legal source page
and the 15 Tuesday letter copies can be inspected individually. The blue
reference boundary is the union of that weekday’s City A and B regions in Area 1.
The two HTML files and their source checks are in
`outputs/2026-11-30_tuesday_wednesday_shading/`.

Tuesday 1 page 9 and its letter copy show pale yellow territory south of Portage
Avenue, from Shelley Street to Sharp Boulevard along the Assiniboine River. The
review map shows this area in green. It contains 1,098 distinct Tuesday source
addresses. The sheet is marked RL. Operations is reviewing address assignments.

The two Wednesday 2 copies of map 5 outline different pockets. Wednesday 1
page 4 has open hatching, and Wednesday 1 page 5 has a faint supplemental
drawing without a legible route extent. The review records truck choices by
source and marking, pending operations confirmation for the address intake.

## Truck map street detail, November 29, 2026

The downloadable truck map identifies the City neighbourhoods and address
streets served by the selected truck and load. It uses the assigned property
coordinates and the frozen City street and neighbourhood references. Selecting
a street highlights its assigned addresses. Individual pickup details retain
the separately inferred collection road and access review.

In the saved November 29 garbage plan, G-01 serves 1,431 addresses across
46 Linden Woods streets. Load 1 serves 27 streets and Load 2 serves 24.
Five streets have addresses on both loads. The offline map is
`outputs/2026-11-04_monday_map/Monday_truck_route_maps.html`.

## Monday solver and sequencing, November 26, 2026

Use four local processes by default, capped to leave a logical CPU available.
Retain several directed orders for each equipment-specific section, and use
actual connecting road time and receiver visits to select sections to resequence.
The final fleet search uses one to three threads on a single stream-wide model.
The matched code comparison used one fleet thread. The workstation now uses
three. On 5,503 garbage candidates they proved a 17-truck minimum in a
52.43-second fleet selection. One thread found 17 in 78.67 seconds. Keep the
12-second section setting and the 120-second fleet budget. Time released by early
fleet stages can be used to search truck count and paid time within that budget.
Keep the completed whole-stream assignment when proposed exchanges add no new
feasible truck day. The separate overtime comparison still runs.

The paired Monday benchmark uses 21,309 assigned addresses, both streams,
four processes and the 90% operating clocks. The audit and comparison are in
`outputs/2026-11-26_routing_search/`. The historical 29-truck scenario used a
different intake and equipment assignment.

With matching first-pass cache conditions, the released application completed
the four-round Monday calculation in 48m 17s. The previous equipment-aware
solver took 1h 48m 08s. Both used 17 garbage and 15 recycling trucks. The
released plan drove 64.95 fewer kilometres and used 40.38 fewer paid truck
minutes. Every garbage truck met the return window. Every recycling truck
returned early in both plans. The verified result is
`outputs/2026-11-26_routing_search/Monday_automatic_refinement_comparison.json`.

## Monday address equipment and route-day planning, November 25, 2026

Operate the same address as ASL or RL for garbage and recycling. The required
upload field is `PickupType`. The City front-street or back-lane reading is
separate. ASL can collect from a back lane.

The November 25 instructions supersede the earlier marker readings below. East
of Cambridge is RL. MR 2 west of Cambridge is ASL. MR 5 is RL throughout.
MR 6 is RL except for the ASL pocket by Heubach Park, Park Boulevard,
Cuthbertson, Edgeland and Grant. MR 4 is ASL except between Beaverbrook and
Lanark. MR 3/17 is ASL except the small Lanark–Renfrew pocket and its shaded
western section, both RL. MR 15 is ASL except the individual green streets and
lanes on Monday Legal 2 page 7. The shared Montrose–Waverley block is ASL.
MR 7 and MR 9–13 are ASL. MR 8 retains its earlier ASL marked-frontage reading.

The coverage workbook and offline map in the existing November 23 delivery
now carry the per-address decision. The assigned Monday upload contains
12,471 ASL and 8,838 RL addresses. Another 101 in-target addresses require
truck review, 62 require boundary review and 35 are outside the target.
The audit preserves the source screenshot, registered green links, decision
reasons, before copies and saved-file checks in `audit/2026-11-25_address_truck_types/`.

The operator reports 1,300 addresses passed by ASL and 1,400 by RL in a
complete 10-hour day, including breaks and receiver visits. This is a
productivity reference for both streams. Garbage uses two loads and recycling
one, including final unload. Existing cart and payload limits still govern
actual loads. Plan and check the return window at 90% set-out for both streams.
The 100% clock uses the same address sequence and rechecks load capacity.
Scale stationary pickup time with participation. Retain road travel, approach
allowances, breaks and facility service, and recalculate actual opening waits.
The reported operating ranges are 85–90% garbage and 80–85% recycling.
Crew start is 06:15. The November 30 update sets the yard-return window to 15:00–17:00, with 16:00 onward preferred.
Existing saved fleet counts describe their historical scenarios.

## Monday legal route coverage and hatching - 2026-11-24

The user confirmed that the diagonal marker areas count in the total Monday
footprint. The Area 1 comparison uses all 17 pages of Monday Legal 1 and
the seven alternate scans in Monday Legal 2. The map displays the handwritten
RL and ASL labels by scan and retains the printed vehicle codes. Both labels
appear on territories where the copies differ. Truck assignment and pickup
side still require their own operational evidence.

The legal route polygons cover 32.54 km² of the 68.63 km² Area 1 Monday
target, leave 36.09 km² outside the polygons, and extend 0.149 km² beyond
TM Monday within Area 1. The polygons include 9.27 km² of hatched territory.
Of the 21,410 listed addresses clearly inside Area 1 Monday, 21,406 match a
route polygon or marked frontage and four remain unmatched. Original sheet 8
contributes 19.03 km of marked streets and 268 matched frontage addresses.

The paired workbook and HTML are in
`outputs/2026-11-23_mr_vs_tm_monday_coverage/`. The legal scans, source
checks and preceding delivery are referenced in its
`audit/2026-11-24_legal_hatches/` folder.

Under **Monday route sheets**, choose **Monday Legal 1**, **Monday Legal 2**
or **Both legal sets** to see each page's own number and vehicle label.
Selecting a page offers its full scan and a registered overlay on the map.
The printed route index also lists the corresponding pages in both books.

## Monday legal scans restore clipped map edges - 2026-11-24

The user supplied two 8.5 × 14 inch PDFs. Monday Legal 1 contains all
17 original sheets at essentially the same map scale in a different order.
Monday Legal 2 contains seven alternate scans across five of those street
maps. All 17 former sheets were 8.5 × 11 inches. The pink route in the
user's screenshot is printed map 8, original page 9 and Legal 1 page 11.
The new scan shows the coloured territory reaching Kenaston Boulevard.
Legal 1 page 15 also shows the source-address locations at 354 Waverley,
417 Oxford and 447 Cambridge inside the newly visible shading on printed
map 4. The November 23 totals below describe the original letter scans.
Source comparisons are in `outputs/2026-11-24_monday_legal_size_comparison/`.

## Area 1 is the service contract - 2026-11-23

The user confirmed service is limited to Area 1. On City drawing SWS-2025-01
the contract divider cuts through the southwest Monday region. Drawing
SWS-2025-02 corroborates the boundary. The northeast Monday territory
(15.45 km²) and 11.58 km² in the south belong to Area 2. The revised Monday
comparison uses the estimated 68.63 km² of Monday A + B within Area 1.
The numbered MR polygons share 23.04 km² with this target, leave 45.59 km²
uncovered and extend 0.113 km² beyond Monday within Area 1. Sheet 8
contributes 19.03 km of marked streets and 268 matched frontages.

Of 21,507 original Monday AddressIds, 21,460 are clearly in Area 1, 25 are
clearly in Area 2 and 22 plot on the Area 1 side within 35 m of the contract
divider. Among the 21,460, TM places 21,410 clearly inside Monday, 40 on its
edge and 10 clearly outside. MR covers 18,657 and leaves 2,803 unmatched.
Among the 21,410 clearly inside Area 1 Monday, 18,621 have MR coverage and
2,789 are missing. The 25 in Area 2 and the 10 in Area 1 outside Monday
comprise the 35 clearly outside the target. The boundary review retains 62
unique IDs across the two boundaries. The intake's operational completeness
still requires confirmation. These are map comparisons of the original list.

The current workbook and offline map are in
`outputs/2026-11-23_mr_vs_tm_monday_coverage/`. The prior two-area delivery
and the traced contract boundary are in its `audit/2026-11-23_area1/` folder.

## Historical two-area Monday Routes coverage against TM - 2026-11-23

The user requested a single footprint for all 17 Monday Routes sheets. This
coverage view counts the 3/17 territory once and includes sheets 14 and 16
and the overlapping portions of sheets 2 and 15. Truck-type uncertainty
can remain open while an address is geographically covered. Confirmed
crossed exclusions and visible scan limits still apply.

Across both Monday regions in SWS-2025-01, TM covers 95.66 km². About
23.06 km² appears in both polygon maps, 72.60 km² lies only in TM and
0.115 km² lies only in MR. The southwest accounts for 57.15 km² of the
shortfall and the northeast for 15.45 km². Sheet 8 adds 19.03 km of marked
streets and 267 matches among addresses clearly inside TM. No street width
was assigned. All 4.01 km of marked street plotted outside TM are within the
35 m boundary band.

Of 21,438 listed addresses clearly inside TM Monday, 18,624 are covered and
2,814 are missing. The missing list contains 1,508 addresses in crossed
areas and 1,306 beyond visible coverage. Zero Monday-list addresses plotted
clearly outside TM are covered by MR. In the 35 m band, 55 are covered and
four are missing. Ten source addresses fall outside both maps. The coverage
map, missing-address workbook and audit are in
`outputs/2026-11-23_mr_vs_tm_monday_coverage/`.

The user requested three pairwise comparisons and a map showing all three
sources together. The map shows MR PDF page numbers and boundaries, the TM
Monday outline and all 21,507 Monday addresses. Its sheet index also records
the printed route number where legible. MR covers 18,679 source addresses
and leaves 2,828 outside. On TM, 21,497 plot on the Monday side including
the 59 in the boundary band. The workbook contains each source AddressId
and the per-sheet readings.

## Monday collection-day and pickup map comparison - revised 2026-11-23

The user supplied the City collection-day drawing SWS-2025-01 (TM), the
City pickup-location drawing SWS-2025-02 (PL), and 17 annotated Monday
Routes sheets (MR). This reference comparison uses all Monday A and Monday B
regions on TM and the original 21,507 Monday AddressIds. Ten addresses plot
in other weekday regions. Fifty-nine additional points on the Monday side
lie within 35 m of the printed edge. The operating list retains every row.

The user confirmed the black-marked pocket north of Grant on MR sheet 6
as RL and the remainder of the shaded route as ASL. The same black marker
identifies the RL pockets on sheets 1, 2 and 5. On ASL sheets, including
sheet 4, crossed patches are excluded from that sheet. Sheet 8 identifies
eight marked street segments. The shared sheet 3/17 territory is counted
once as pending. The user also left the yellow territories on sheets 14
and 16 pending confirmation.

MR supplies the truck type and PL supplies the pickup side. An ASL route
can serve either side. Among the 21,438 addresses clearly inside TM Monday,
ASL accounts for 6,708 PL front, 7,687 back and 204 unclear readings.
RL accounts for 346 front, 484 back and 21 unclear. These counts include
469 ASL and 25 RL addresses near an MR edge. A further 42 addresses have
competing positive readings on sheets 2 and 15. The map and Excel file
identify both sources at each of those addresses.

The workbook and offline map are in
`outputs/2026-11-20_monday_pickup_comparison/`. The November 20 files
and November 23 source, geometry and saved-file checks are in the existing
audit folder under `2026-11-23_marker_correction/`. The revised comparison
supersedes the earlier truck-to-side correspondence used for map review.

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


## Connected service populations and coherent park boundaries - 2026-11-16

Engine 4.7 uses actual mapped road nodes before optional count merges. Touching
polygons and empty industrial land do not establish collection access. Complete
finite road paths and mapped park paths compete using their full physical
boundary cost, with a penalty for one service population wrapping around another.
Major dividers and actual street/alley, site and parcel protections remain.
No example street names, section IDs or user-drawn lines are algorithm exceptions.

User visual QA rejected an outer ribbon and then a stepped three-area division.
Those drafts are withdrawn. An earlier focused test of the original
1,975-address Amber Trails population selected 444/1,531 along a complete park
path. That isolated test is not the final full-day result. The full-day result
assigns that cohort 1,350 / 469 / 156 into complete owners of 1,350 / 1,005 / 432,
sharing southern work with adjacent areas. The rejected stepped green area and
outer ribbon are removed; the 1,350 count and the user's preferred two-area
alternative remain unresolved. Retaining a larger complete area is preferable
to forcing a worse road division to reach the preferred count range.
An earlier 847/1,128 park alternative is rejected because it strands 92 addresses
whose connection passes through the other proposed child.

All 248 Python tests pass. Reused geometry calculations agree with the reference
frontage groups and physical scores on all 14 saved park alternatives. An
interactive run reserves five minutes of its 30-minute limit for mandatory final
validation. Optional school/park polishing may stop with its complete current
state and an explicit untested-alternatives warning; final checks never become
optional. Candidate ordering is deterministic, while the amount of optional
search completed can depend on runtime.

The enclosure score is now `4r + 120r²`, where `r` measures other addresses
surrounded by a population relative to its own size. This rejects heavily
wrapping ribbons more strongly while ignoring empty park space. A failed
optional geographic subdivision is recorded and rejected without discarding
the completed valid areas; mandatory final checks remain unchanged.
Final areas expose significant populations without a demonstrated internal
road connection as specific Checks warnings. Unmatched access stays unknown;
planning connectivity does not establish a legal directed truck route.

Full Wednesday/Thursday saved-result validation and Chrome comparison are
complete: 39 before/after views cover 38 recorded cases, including every
materially changed population or boundary and the rejected outer-ribbon draft.
Wednesday preserves all 22,202 IDs in 46 areas; Thursday preserves all 19,316 IDs
in 31 areas. Both have zero published overlap and zero validation errors, with
20,724 / 18,405 independent serviced-parcel checks. Actual complete partition
times were 1,144.594 / 804.572 seconds; both optional searches completed.
These are partition timings, not truck-route solver estimates.

Four Wednesday and five Thursday areas remain above 1,100. Eighteen of the
previous 39 Wednesday populations and 19 of Thursday's 32 are exactly preserved;
the Tyndall 911/543 split remains intact. Thursday's 2,035-address parent stays
whole rather than accepting either rejected wrapping division. Remaining access,
small-area and preservation concerns are recorded individually. OPEN B07 remains
open; passing geometry does not establish operationally ideal boundaries.
Evidence, backups, rejected drafts, user screenshots and receipts are kept in
the existing delivery's `audit/partition_app/access_boundary_2026-11-16/`.
The six Wednesday/Thursday exports and matching cache entries are updated;
all 22 other root delivery files remain byte-identical. The restarted app
serves both verified 4.7 results and preserves Thursday as the active day.
The user still uploads workbooks manually; no truck solve was started.
See [partition-access-validation.md](partition-access-validation.md).

## Wednesday park corridor and publication repair - 2026-11-16

Engine 4.6 result
`7899007b2c8f6638593e9b22f0b307abfafc5c242396fca196067fec46f388e5`
repairs the user's Wednesday QA. The full 22,202-address check took 503.639
seconds, has zero native/published overlap and preserves every source point,
20,724 serviced-parcel checks, major dividers and street/alley continuity.
The original 1,454-address Tyndall Park cohort becomes 911/543 along the mapped
school/park corridor. Useful children may be below the preferred minimum;
900-1,100 is a scoring preference, not an eligibility veto on a good split.

The original 30.013593 m2 published overlap consisted of four-centimetre slivers
caused by differing shared-edge vertex spacing during inverse projection.
Shared metric vertices are now inserted on both owners before publication,
with unchanged real geometry and the overlap failure gate retained. Complete
connected school/park/commercial alternatives are generated; checked short
road-space closures cannot cross properties. Imprecise public land-use outlines
are clipped away from serviced residential parcel components.

Saved Wednesday GeoJSON/assignments/review and the live result API were checked.
Evidence and backup remain under the existing delivery's `audit/partition_app/`,
including `wednesday_boundary_validation_2026-11-16.json` and the offline
before/after PNG. All 25 other root delivery files and the original intake
workbook remain unchanged. Tuesday stays the active app day. The user still
uploads inputs manually; no truck solve was started. Reusing the identical
Wednesday file/range can now reuse the validated cached result.

Validation: 225 Python tests pass, along with isolated facility/stream browser
checks and existing weekday/map JavaScript regressions. No public map requests
or address uploads were made by those checks.

Wednesday remains PROVISIONAL: WED-005 (1,147) and WED-010 (1,975) are above the
requested maximum. Their unresolved reasons remain visible; no overlap or
coverage pass establishes ideal boundaries or field-verified pickup access.

## Confirmed coordinates and selectable operations - 2026-11-16

This supersedes the earlier pending-estimate entries below. The user corrected
six locations and confirmed seven existing coordinates. Thursday and Friday's
existing workbooks now contain no unconfirmed estimates. Independent saved-file
checks verify 50 changed cells (22 Thursday, 28 Friday), all other cells and
formatting unchanged, and Wednesday's byte-identical file. All 22,202 / 19,316 /
19,764 weekday AddressIds and original six intake fields reconcile. The review
keeps source labels and reviewed labels separately, including the fractional
Selkirk and Sherbrook records. Private overrides preserve the user's exact
coordinates and provenance. Backups, before/after evidence and validation are in
`outputs/2026-11-16_weekday_uploads/audit/`; no files were uploaded by the agent.

The user requested a reusable facility editor: add/remove depots and receivers,
then choose one or multiple locations for a run. Multiple selected locations
produce measured complete-day alternatives before one whole-stream fleet cover.
Each truck starts/returns at one selected depot and uses one selected receiver
for every load. Capacity ranges remain shared operating inputs per stream.

The Truck routes header now selects Garbage, Recycling, or both. Both start
selected. An empty selection cannot run. Unselected streams skip facility road
snapping, section sequencing, fleet allocation and replay; their results show
Not calculated. Scenario/cache keys, coverage checks, exports and offline truck
review retain exactly the selected streams. Failed partitions report their
actual error checks before a routing job can start. These controls pass an
isolated browser/form/API check with no public requests or address uploads,
and synthetic full pipeline checks exercise both single-stream paths.

Saved accepted service areas survive an app upgrade with their original engine
identified. Recreate service areas to apply changed boundary rules. Restarting
does not generate routes or upload inputs.

## Thursday coordinates complete and estimate review - 2026-11-16

This update supersedes the missing-coordinate status in the earlier delivery
entry below. The user supplied coordinates for AddressIds 178051, 240416 and
240504. They are recorded as User supplied in Thursday's existing workbook and
persisted privately in `data/reference/thursday_coordinate_overrides.json`.
All 19,316 Thursday records now have coordinates and pass offline import
validation; Wednesday's 22,202 and Friday's 19,764 records also pass.

Exactly 12 cells across the three requested Thursday rows changed. All other
cells, formatting, table/filter definitions, panes and dimensions are preserved.
Wednesday and Friday workbooks remain byte-identical. The previous Thursday
delivery is backed up in the existing audit folder. Evidence:
`audit/thursday_coordinate_update_validation.json` and `audit/file_validation.json`.

Five Thursday and eight Friday estimates remain unconfirmed, with their
approximate status unchanged. The user requested the complete list to confirm
or correct them; it is retained privately in
`audit/coordinate_estimates_for_confirmation.json`. Wednesday has no estimates.
The supplied three coordinates do not confirm those other 13 locations.
No files were uploaded and no partitions or truck routes were generated.

## Wednesday, Thursday and Friday upload files - 2026-11-16

The user requested the running app and three separate Excel inputs, with
uploads left to the user. The new local delivery is
`outputs/2026-11-16_weekday_uploads/`. It preserves all six original intake
fields, distinct AddressIds, repeated address strings and Sheet1 row numbers:
Wednesday 22,202, Thursday 19,316 and Friday 19,764 rows. The original workbook
and all existing Monday/Tuesday root deliverables remain unchanged.

Coordinates use the frozen official Winnipeg address cache, explicit
address-label reconciliations, and bounded cached supplementary checks.
Assessment parcel centres and a fractional parent-building fallback are
labelled approximate; the importer treats them as estimates. They are property
display locations, not confirmed curbside/alley pickup points. An exact OSM
building address resolves one Thursday property without a City address match.
No public records add service rows, and no road centroids replace houses.

Wednesday and Friday have coordinates for every row. Thursday is incomplete:
AddressIds 178051 (434 Salter St), 240416 (769 Pritchard Ave), and 240504
(731 Mountain Ave) retain blank coordinates after City address, assessment
and OSM checks. All three source records remain in the workbook. Its complete
day cannot pass import until these locations are resolved. Keep this limitation
visible; do not publish a partial service universe as the full Thursday input.

Preparation, source hashes, lookup receipts, workbook inspections and saved-file
validation are in the delivery's `audit/` folder. No upload, partition or truck
optimization was requested or performed. The existing app runs on port 8765.
The user also authorized small logical project commits and a push to
`Ronak-CWS/Winnipeg-Resi-Route-Planner`; private data, outputs and caches stay
ignored and local.

## School and commercial boundary preference - 2026-11-10

The latest QA distinguishes a valid road-following boundary from the best available
boundary. A coherent school/park/commercial edge should beat an ordinary road;
rail, water and protected major-road evidence remain stronger. The previous final
repair search considered complete City streets but omitted land-use replacements,
so zero street/alley violations did not prove that a stronger nearby edge was
compared. Cullen Drive is evidence for this general issue, not an exception.

The 4.5 change proposes transfers of complete mapped frontage/parcel faces around
nearby non-residential grounds, compares all affected neighbours and retains strict
score improvement. Actual service-bearing parcels cannot become open-land evidence.
Mapped institutional/commercial use may corroborate the complete unserviced City
parcel component. Short completions across road space need mapped land-use and road
endpoints and cannot cross property interiors. All ownership, contiguity, parcel,
street/alley and major-road gates remain. Unrelated zero-service detours are removed.

Final shared boundaries export physical strength for routing. Adjacent work across
a weak seam is preferred on one truck after feasibility, truck-count, load-fill,
small-pocket and whole-parent priorities. This does not force TUE-004/TUE-009 or any
other named pair together. No Tuesday truck solve has been performed in this update.

Resolved 2026-11-10 in engine 4.5, result `448e517113575ac1ea886fa3055b469bba454435eb7f2f33695a79a92f41b27f`. The full Tuesday run transfers 27 addresses from TUE-001 to TUE-009; their counts are 993/930. All 21,233 source IDs and coordinate/address fields reconcile, with zero material parcel cuts, major-road crossing areas or street/alley boundary flags. The offline Chrome before/after map verifies the school frontage and corner access gap. Refinement from the saved partition took 551.1 seconds; 200 Python tests pass. Receipt: `audit/partition_app/landuse_qa_validation.json`. No Tuesday truck routes were regenerated; the new affinity applies to future solves. TUE-006's unresolved oversized section remains OPEN B04.

## Boundary scoring QA - 2026-11-09

The user requested that ongoing QA be retained in `docs/mistakes.md`, with OPEN
issues and evidence-backed DONE fixes, and made required reading in `AGENTS.md`.
Example road names and section IDs remain diagnostic evidence, never exceptions.

The 4.4 correction applies the same 1,000-point penalty per unsupported street
cut or opposing-alley split to the range candidate and frontage-fallback paths.
Complete finite City street combinations are considered before parcel/frontage
regrouping. A street arm reaching a parent boundary is eligible; a dead end is
not extended. A municipal line that follows a street can receive the same
geometric frontage exception as a street candidate, while same-side mid-block,
shared-site, coincident-point and material-parcel protections remain.

Continuity replacements compare all affected neighbouring edges, retain strict
score improvement and reject repeated complete states. A permitted opposing-curb
division retains protection within the resulting frontages and outside the
edited pair. Final section quality aggregates every shared edge, including
inherited natural boundaries, rather than only the last edge that was repaired.

Mapped speed above 60 km/h is major-road evidence. At exactly 60 km/h, a mapped
arterial/highway classification also qualifies; unknown speed is never assumed.
Controlled-road evidence must propagate to matching finite City road segments,
including modest offsets between source centreline datasets. Final validation
independently checks serviced populations across complete major-road dividers,
as it already does for rail. Geometry or count PASS is not boundary-quality PASS.

A cadastral identifier can contain disconnected pieces of land. Protect the
complete connected component containing each service point, rather than pulling
unoccupied remote pieces and their neighbours across a highway. Preserve the
source parcel identifier and component evidence; actual shared site IDs and
coincident service points remain indivisible. Reapply complete physical dividers
after cell protection, with independent ownership, parcel and coverage gates.

Tuesday was regenerated and saved separately after geographic and Chrome visual
checks: 21,233 source IDs, 36 areas from 33 natural areas, zero geometry/ownership
errors, zero material parcel cuts, zero major-road crossing areas and zero flagged
street/alley boundaries. Runtime was 544.367 seconds. Nine areas meet 900–1,100;
24 are below and three above. TUE-006 remains 3,432 and is OPEN in the local QA log.
There is no claim that all sections satisfy the requested range.

Result key: `08f40d8260c09abff4233e8ec837402a5078f5c7f8ad4c8edb396988706e8f4c`.
The original workbook, Tuesday input coordinates and accepted Monday routing
package are unchanged. A concurrent Monday app result and its saved day pointer
are retained. The user handles uploads and the Create action. The offline
`Tuesday_boundary_QA_review.html` compares previous/revised boundaries with City
neighbourhood lines and service points. See `boundary_qa_validation.json` in the
existing delivery's `audit/partition_app/` folder; 190 Python tests and both
JavaScript suites pass. No Tuesday truck solve was performed in this correction.

## Weekday-aware uploads - 2026-11-09

The user has now requested Tuesday support in the app, superseding the earlier
file-first deferral. Each run uses one weekday from the collection-day column,
or the worksheet/filename when no day column exists. Recognised abbreviations
are normalised. Mixed-day files require an explicit day selection; excluded
other-day rows are counted. Unknown/blank row days are rejected. Ambiguous
multi-sheet workbooks require a worksheet choice; sheets are never concatenated.

The existing-list picker includes Monday and Tuesday. Day metadata follows the
input through section IDs, map labels, result caches and exports. Tuesday section
IDs start `TUE-`; assignments add a collision-safe `PartitionCollectionDay` field
without modifying source columns. A new upload clears the previous map, counts,
exports and route state even if validation fails. In-flight old route responses
cannot restore another day's lines. Saved routing results require both the same
partition hash and collection day. Routing metadata and export names follow the
selected day; this change does not run Tuesday truck optimization or change
boundary/fleet scoring or operating assumptions.

The initial full Tuesday run reached the existing ten-minute limit during
continuous-boundary refinement. The partition calculation ceiling is now 30
minutes for every weekday, with cancellation and failed-run preservation kept.
This allows the existing algorithm to finish without weakening geometry checks.

HTTP checks accept all 21,233 Tuesday records in both the CSV and XLSX, with no
excluded rows, and retain Monday's 21,507-record import. Source files remain in
`outputs/2026-11-04_monday_map/`; backups and validation are in its existing
`audit/partition_app/` area. See `tuesday_webapp_validation.json` there for the
full Tuesday partition and export check. Browser-independent UI tests exercise
day changes, errors and stale response isolation. Chrome connected successfully
and displayed the completed Tuesday result. Automated Chrome file selection was
blocked by the extension's file-access permission; the user then requested to
handle uploads and inspect the flow manually. No Chrome upload completed and no
extension setting was changed. Uploading validates/loads only; partitioning waits
for the separate Create service areas action.

The complete Tuesday partition took 18m08s and contains 31 areas from 29 natural
areas. All 21,233 source IDs are assigned once; exported polygon/ownership checks
pass with no geometry errors. Seven areas meet 900-1,100, 21 fall below and three
exceed it (largest 3,432). Range and street/alley continuity exceptions remain
visible; this is not a claim that all sections satisfy the requested range or
that Tuesday truck routing has been calculated. All 17 protected input/Monday
delivery hashes remained unchanged.

## Tuesday coordinate file - 2026-11-07

The user initially requested Tuesday extraction first and deferred app support
until the November 9 follow-up above. `outputs/2026-11-04_monday_map/Tuesday_addresses_lat_long.xlsx`
and its CSV companion retain all 21,233 Tuesday AddressIds from original
`Sheet1`, all six source fields and source row references. Monday outputs and
the source workbook are preserved. Both collection-day fields remain TUESDAY.

All 21,233 Tuesday rows now have coordinates: 21,227 exact City address matches,
two building points for missing unit labels, two documented street-type matches
and two user-supplied coordinates received on 2026-11-09.
`326 ZIMMERMAN` and `53 ZIMMERMAN RD` use the unique corresponding City
ZIMMERMAN DR civic records without changing their original service labels.
The user supplied 383 OAKDALE DR (AddressId 86573) at
`49.86106583290263, -97.27007927716208` and 391 OAKDALE DR (AddressId 88627)
at `49.860789165162146, -97.27013839293876`. These replace the two blanks in
the initial November 7 export and are labelled User supplied, separately from
City matches. Overrides are persisted in `data/reference/tuesday_coordinate_overrides.json`.
No external lookup or map load was needed for the correction; the earlier
official address and assessment queries remain historical evidence.

Coordinates are WGS 84 property/building points. At initial delivery the importer
filtered for Monday; the November 9 update above enables Tuesday uploads. The
coordinate delivery itself did not include truck routes. Saved-file reconciliation
are in the existing delivery's `audit/tuesday_*` files. The previous Tuesday
delivery is preserved in `audit/before_tuesday_oakdale_coordinates_2026-11-09.zip`.

## Productive days and sparse pockets - 2026-11-06

Truck count must be calculated, never supplied as a ten-truck quota. Fleet
comparison figures are read-only in the app and excluded from allocation keys
and solver objectives. The full revised scenario uses four bounded local CPU
workers; default future settings remain two.

The expanded search uses a 12-second section budget, preserving compatible
earlier orders. Its 1,200-group beam at each size includes intermediate receiver
round trips in ranking; the optimistic feasibility screen and exact load/replay
clocks remain separate. Tests change fleet comparisons from 1 to 99 without
changing the allocation. The longer search is not a request for ten vehicles.

The user reports current operations at 17 garbage and 12 recycling trucks, with
some shifts reaching 12 hours. The user subsequently set a stronger recycling target of 10 trucks. Keep the
reported 12-truck operation as historical comparison. Use 17 garbage and 10
recycling as search benchmarks, not forced answers. Test the same 21,507 Monday pickups per stream with a
10-10.5-hour ceiling: crew 06:15, earliest acceptable return 14:30, preferred
return 15:30-16:45, absolute latest 16:45. Eight paid hours is the overtime
threshold. A 16:45 return is 10.5 paid hours and 2.5 overtime hours; do not
manufacture waiting or longer travel to fill a day. Fewer feasible trucks takes
precedence over avoiding overtime. The preferred return is secondary to actual
paid time so extra driving cannot earn a better score.

Test complete truck merges, transfers and absorption of a short truck into
several adjacent territories. Retain whole road passes, physical sites, load
limits and final unloading. Every possible section entry gets order candidates;
a global shortlist must not be exhausted by the alphabetically first entry.
The fleet solver budget is 120 seconds per staged fleet solve, prioritizing truck-count search; this is not the
end-to-end runtime. Local CPU workers remain bounded at two by default.

Apply the under-100 check to isolated service pockets within large sections,
not only the section's total count. A pocket separated from its own population
by over 500 m can be exposed on existing finite municipal/physical boundaries,
with protected street/site/parcel/alley checks. Merge with the nearest compatible
neighbour; a rail, water or major highway divider still vetoes a planning merge.
Truck ownership can combine nearby sections using actual mapped road access.
Score excess road connection to a small pocket relative to its closest neighbour;
this assignment penalty never becomes elapsed time. No example names or IDs are
algorithm exceptions.

A full R-05/R-06 counterfactual on the previous published plan covers 2,702
pickups in loads 1,336/1,366, but returns 18:29 (12h14). That exact merge does not
fit the new ceiling. Test nearby redistribution instead. The complete expanded
run now publishes 18 garbage and 11 recycling trucks: 43,014 service events,
57 dumps, all within pickup-count capacity, fill and 14:30-16:45 return limits.
Actual returns are 15:00-16:22 for garbage and 15:37-16:44 for recycling. It took
53m39s with four workers and retained the 54-work-area refinement inside the
33 planning sections. Ten recycling trucks was not demonstrated; this is not a
global minimum proof or a field-certified fleet requirement. Access diagnostics
and missing garbage mass evidence remain. The app, offline HTML and six-file
package are updated in place; 157 tests and independent reconciliation pass.
See docs/routing-app.md for exact results and provenance.


## Pickup access and fleet cohesion - 2026-11-06

Recycling's normal maximum remains 1,350; the user confirmed a 2% planning
tolerance, giving an absolute maximum of 1,377. Garbage remains capped at 650.
Aim for at least 60% of normal capacity at every dump (810 recycling, 390
garbage), including the final unload. A remaining shortfall is penalized and
reported, never hidden by omitting the final dump or adding fictitious time.

Prefer one truck owning a complete planning section. Explicitly test complete
parents plus adjacent companions and reciprocal moves/swaps that reunite
siblings. Both resulting territories must remain connected; evaluate their
actual roads, load breaks and complete-day clocks before assigning the entire
stream fleet together. Similar counts alone do not establish a useful exchange.
Names and MON IDs are regression examples only, never algorithm exceptions.

Try the full 15:00-16:00 return window first. If no such cover is found, mark
the exception and prioritize the latest deadline, fewer trucks, dump fill,
whole-section ownership and paid hours. Do not reward extra driving merely
because it reduces an unavoidable early-return shortfall.

Postal street names are not reliable pickup-road evidence inside complexes.
Consider closer eligible internal service roads connected by actual road nodes
to the postal street. Preserve ordinary frontage, access restrictions and
right-side direction; do not jump across another public street or infer links
from lines that merely cross. Distinct interior unit locations can support
near-entrance units in the same civic site. Source coordinates stay unchanged.
Validate original-property distance as well as anchor-to-route coverage.

Routing 1.4 is published against the unchanged partition: 19 garbage and 14
recycling trucks, 60 loads, 43,014 source-verified pickups, all dumps at least
60% full and no late returns. Four garbage and six recycling trucks return
before 15:00 (earliest recycling 11:26), so this is still TIME_LIMITS_UNMET,
not an accepted fleet requirement. Planning sections shared between drivers
fell from 11 to 8 for garbage and from 8 to 6 for recycling. The 35m33s solve
retained iteration 1; finer later iterations worsened the selected objectives.

Independent replay finds nearby, correctly directed path segments with each
illustrated property on the right: all 62 in the first complex and all 20
Fairhaven units, in both streams. Final snapped pickup offsets are at most
30.46 m and 24.25 m respectively. One first-complex address still has a detailed
direction diagnostic; it is shown explicitly. Across Monday, 313 property
offsets exceed 80 m and 16 direction diagnostics remain. Their warnings are
preserved in individual pickup exports/popups as well as the global review.
The source workbook and five coordinate deliverables remain byte-identical.

Result key: `771fde3ca5bf53c26fb39e307abf907e7ab49d4146a6d0a331debe87c0c78977`.
All six exports, API package and offline HTML passed reconciliation and Chrome
review. The final warning-only refresh took 7.3s from cache and preserved all
route paths, load choices, clocks and pickup sequences. See the routing notes.

## Boundary clarification - 2026-11-06

A boundary following a mapped street through intersections is valid. The four
previous flags at Lindsay, Borebank, Campbell and Niagara on Grosvenor were
false positives for this requirement. They are not mid-block cuts. Unsupported
cuts between neighbouring homes and opposing alley-side splits retain the same
heavy penalty. A road-following boundary is compared with other valid corridors
by strength, continuity, municipal evidence, count fit and neighbourhood cohesion.
The user's preference for Corydon and Queenston illustrates stronger or more
consistent alternatives; these names are QA examples, never code exceptions.

The old MON-016/018 seam followed official neighbourhood edges for only 12.14 m
of 1,657.14 m (0.73%, 8 m comparison tolerance). The full finite Queenston
candidate had 1.44% alignment, so the old 60% eligibility gate excluded it even
though it could give 891/1,328 versus 792/1,427. Municipal alignment now supports
comparison rather than vetoing that candidate. Actual mapped speeds above
60 km/h form major barriers. Preserve coherent neighbourhoods and score weak
internal seams for merging before crossing stronger highways or commercial gaps.

Engine 4.2 is published locally: 31 areas, all 21,507 IDs preserved, no overlap,
no material serviced-parcel cuts and no crossings of the 366 checked rail
features. The illustrated northern Whyte Ridge group plus the former 272 west
of Kenaston now forms 946; its southern neighbour has 1,156. The 283 across the
railway stay separate. The former alley pair shares an owner, and all 144 Fleet
Avenue records in the illustrated cohort stay together. No example names occur
in partition or routing algorithm code. The source workbook and all five
coordinate deliverables are byte-identical.

The later corner screenshot is the old parcel/alley detour near Academy and
Niagara. In 4.2, 420 Academy, 174/178/180 Niagara and 171 Waterloo share MON-016.
Within 50 m of 174 Niagara, all remaining section boundary follows Academy;
no off-road corner seam remains. The address IDs are regression fixtures only.

Five areas are within 900-1,100, 21 below and five above; the range remains
unmet and is not described as achieved. The City boundaries toggle uses local
neighbourhood GIS. Of 59.30 km of shared section boundaries, 30.74 km (51.84%)
lies within 8 m of the municipal lines; this is alignment, not a quality score.
The corrected North River Heights internal seam follows 1,163.55 m of mapped
street but only 16.71 m of municipal boundary. Internal roads need not be City
neighbourhood edges to be valid candidates.

Partition key: `fc836082d794748d9d2e2ac69b55c1f2817a1ee4b7579000fcb7f4595682fbfc`.
Routing 1.3 completed against that partition in 58 minutes 59 seconds. The
published review plan has 19 garbage and 13 recycling trucks, with 43,014
independently reconciled pickups, 62 loads and no returns after 16:00. One
garbage and six recycling routes return before 15:00, so the utilization rule
remains unmet; this is not an accepted required-fleet recommendation. All six
exports, including the offline truck HTML, are saved in the existing folder
and the app/HTML passed Chrome review. See `docs/routing-app.md` for the exact
result, counts, clock exceptions and receipts.

New calculations default to two local worker processes (editable 1-4) for
complete section alternatives and route/load evaluations. OR-Tools runs on the
PC; Docker runs OSRM. Keep HTTP/cache coordination and the final fleet-wide
assignment together. Never obtain parallelism by independently assigning two
geographical halves. The real cached component benchmark showed 1.726x load
evaluation and 1.524x section-search speedups with two workers; no full-run
speedup has been measured. The published route files remain the serial run.

## Earlier fleet priorities (superseded return window) - 2026-11-06

The previous 30-garbage / 29-recycling plan was rejected for poor utilization.
Coverage and geometry checks did not make its truck allocation efficient.
The current objective is the fewest trucks, then the least paid worker time,
within a **15:00-16:00 yard-return window**. Do not add waiting, needless RF
visits or longer driving merely to make a short day appear productive. If the
search cannot satisfy the window, expose those routes as unresolved.

A truck may collect several adjacent or nearby sections. Choose section order
using actual yard, inter-section and receiver travel. Carry remaining capacity
into the next section before dumping; a necessary dump can interrupt a section
and the same truck resumes it. Connect isolated service pockets to their nearest
road-accessible territory, without inventing shared polygon boundaries. Clean
mapped operational subdivisions can rebalance work; the selected planning
sections remain unchanged. No named roads or section IDs are code exceptions.

Garbage: preferred 580-650 pickups/load, midpoint target 615, hard maximum 650;
12.5 seconds stationary plus driving, calibrated to 3-3.5 pickups/minute total
(default 3.25). Recycling: preferred 1,200-1,350/load, target 1,300, hard maximum
1,350 normally, with a confirmed 2% tolerance and absolute maximum 1,377;
7-10 seconds stationary (default 8.5) plus driving, with no garbage pace floor.
Two loads is a reference, not a fixed restriction. All dump visits, including
final loads, target at least 60% of normal capacity. Score penalties remain
separate from real clock time; final unloading is always required.

Crew 06:15, pretrip 15 minutes, departure 06:30, total breaks 30 minutes; no added
lunch/posttrip/fueling. Eight paid hours remains the overtime threshold, not a
reason to buy extra trucks. The requested return window means 8h45-9h45 paid.
Mapped yard and receiver access is sufficient; assigned gates are outside scope.
All 21,507 Monday AddressIds receive one pickup per stream. Curbside/right-side
collection is the current user-directed scenario; inferred access and garbage
mass remain limitations. See [routing app](routing-app.md) for the current run.

The app includes a self-contained offline truck-review HTML with stream, truck
and load selectors, pickup details, direction arrows and complete yard/RF trips.
All outputs and validation remain in the existing Monday delivery/audit folder.

Earlier entries below are historical and superseded where they conflict.

## Current Monday section correction and routing intake

The user explicitly keeps the section correction active. The routing discussion
is the next step, not a replacement for the requested street/alley seam repair
and single range workflow. Engine 4.1 is now published locally and verified
with a fresh-process replay, independent source/rail/seam checks and Chrome.

Latest routing clarification supersedes the intake text below: treat every
address as curbside for now; garbage uses ASL and recycling rear load, with
separate route plans. Recycling receiver is the user-supplied GFL MRF address
335 Mazenod Rd (formerly Canada Fibers). Collect only to the right of travel;
serve opposite owned curbs through correct-direction return passes/legal loops.
One pickup per AddressId per stream still applies, so two-direction travel does
not double pickup demand. Break allowance is 30 minutes overall, no separate
unpaid lunch, and no added posttrip time. The preferred eight-paid-hour finish
from 06:15 is 14:15. The ignored operating-input JSON contains the updated
record. Road-side routing, effective load count and fleet optimisation have
not yet been implemented or solved. The user authorizes OSRM table resizing
to fit complete section/load problems and adjustment of solver time. The
current 800-location server ceiling is not a section-size or route-size rule.
Do not create independently solved sequence chunks merely to fit HTTP tables.
Build section pickup orders and entry/exit options first, then optimize
adjacent sections and their stream-specific RF visits. Keep one driver per
section; capacity-driven dumps can interrupt the same truck's section work.

The corrected user-example footprint retains all 2,027 original addresses and
exactly the same polygon union, with 830 and 1,197 addresses divided along
776.5 m of continuous City street geometry. Its 11 former street-run cuts and
three opposite-alley-side splits are removed. All 144 Fleet Avenue records in
that footprint now share one owner. Names and former MON labels occur only in
QA fixtures. A second related seam improves through the same generic rule.
One remaining seam has four street cuts and one opposing-alley split and stays
flagged for review; no eligible continuous replacement was found.

The default 900-1,100 run has 29 areas, four in range, 20 below and five above,
with a largest count of 1,431. These are explicit exceptions, not a claim that
the range was achieved. All 21,507 source IDs and coordinates are preserved;
19,946 serviced parcels have no material cuts, and all 366 rail features were
independently checked. All five original coordinate deliverables and the
workbook remain byte-identical. See `docs/partitioner-review.md` and the existing
`outputs/2026-11-04_monday_map/audit/partition_app/` receipts. No extra delivery
folder was made. The single range form, click-only area/address details and
expanded map passed Chrome review with zero new provider calls.

## Monday routing discussion and operating intake - 2026-11-05

The next step is Monday fleet sizing for **two separate route plans**, garbage
and recycling, with no organics. The user confirms one pickup per Monday
AddressId per stream: 21,507 pickups per stream, 43,014 service events total.
Distinct source identities and co-located demand must be preserved. Each stream
is optimized separately using the common geography and road cache.

The supplied operating reply and follow-up answers are recorded, with provenance
and pending fields, in the local ignored file
`data/reference/monday_routing_operating_inputs_2026-11-05.json`.
The user gives stationary pickup time of 10-15 seconds, excluding driving,
and a combined active-collection pace of 3-3.5 pickups/minute. The latter is
approximately 17.1-20 seconds per pickup including nearby driving. It is a
calibration/check on the complete active block, not another delay to add to
stationary service plus OSRM pickup-to-pickup travel.

For the current routing scenario, treat every address as curbside. Garbage
uses ASL; recycling uses rear load. Collect only to the right of travel, using
correct-direction return passes or legal loops for opposite owned curbs.
The earlier back-lane rule is retained for future access inference, not applied
to this scenario. Keep inferred access, field-confirmed access, derived pickup
coordinates and original property points separate. Mapped alley geometry is
not field confirmation. Opposite pickup sides of an alley should stay together.

Reported yard is 385 Eagle Drive: crew start 06:15, pretrip/FLHA 15 minutes,
road departure 06:30, originally requested return 16:00. Include 30 minutes
of breaks overall, with no additional unpaid lunch. Fueling time is explicitly
zero because OSR fueling is supplied. Post-trip time is explicitly zero.
The latest preference is to avoid/minimise overtime and finish early. Seek
minimum fleet for zero overtime at eight paid hours, then show smaller-fleet
tradeoffs. Preferred crew completion and yard return are 14:15. Retain 16:00
as the separate latest return from the operating reply.

Waste goes to Brady Landfill (reported winter 06:00-18:00, summer 05:00-19:00);
recycling to the GFL MRF, formerly Canada Fibers, at the user-supplied
335 Mazenod Rd address (reported 06:00-18:00). Each receiving visit averages
15 minutes on site, and every truck returns unloaded. Do not charge another
15 minutes independently for queue, weighing and unloading without evidence.
Garbage pickup capacity is 570-630 per load and recycling 1,200-1,300 per load.
Waste also has a reported nine-tonne payload limit; mass-per-pickup/load evidence
is still needed for independent tonne validation. Two loads is a reference
scenario; the user explicitly wants effective load counts optimized. Partial
loads are allowed; no other city's nonfinal minimum or 650-pickup cap is imported.

Truck territories must be connected, adjacent service-section clusters, with
consecutive physical pickup groups. Do not justify a north/south disconnected
assignment by a cheap nearest-neighbour link. Remote outliers need an explicit
handling decision. Required fleet is an output; 45 available trucks remains a
comparison, not a preset answer or required-fleet ceiling.

Reviewed the ODA routing history/mistakes and the Wood Buffalo optimizer's
input, connected-flow assignment, load-break dynamic program, exact replay,
current client-adjusted policy and verification contracts. Its reference
travel profile divides general OSRM drive time by 0.95 and active drive time
by 0.855. Confirmed local reversals require at least 150 degrees and use a
30-second allowance when preferable to forward travel; review 60 seconds as
sensitivity, retain highway legal-forward rules, and keep maneuver allowances
outside speed factors. These are a reviewed reference profile, to be checked
against Winnipeg's observed collection pace. Do not also stack Alberta's
separate long-haul 0.90 calibration. Winnipeg requires the complete yard-to-yard
working day, unlike Wood Buffalo's historical 11-hour collection-only clock.

No routing solve or best fleet recommendation has been produced. Actual site
entrance coordinates, payload evidence and field access restrictions remain
pending. Local OSRM is available at http://127.0.0.1:5001, using Manitoba MLD
data and an 800-location table ceiling; the live command and a small road-route
probe were checked. This does not establish truck restrictions or posted
speed-limit coverage. The earlier conditional intake calculations predate the
latest break clarification and are superseded, not feasible truck plans.

The section correction is published as engine 4.1. Repeated-candidate stability,
local opposite-alley-side checks and fresh-process replay pass. The current
version and exact section exceptions are recorded above; engine 4.0 remains
preserved in the existing audit backup. No source or original coordinate
deliverable changed for this work.

## Natural-first range correction - 2026-11-05

The user's latest review supersedes the count-first refinement below. Build
the same natural partition in both modes, then score whole-area merges and
credible splits against an editable preferred range (opening at 900-1,100).
The range has priority among geometrically sound alternatives, while ordinary
street frontages, shared sites and serviced parcels stay whole. Alleys cannot
be ordinary count dividers. Do not enlarge an undersized area by taking a
satisfactory neighbour outside its range. Prefer useful near-range sections
over multiple small fragments; retain specific exceptions where the necessary
boundary evidence is absent. Rail, water and controlled-highway separators
remain protected regardless of count. Municipal lines and actual broad-road,
park and open-land corridors are candidates, not automatic permission to cut
an ordinary street. Examples supplied with MON labels and road names are
regression references only and are not algorithm rules.

A numerical fault in the earlier subdivision/audit path was found: clipping
a finite diagonal before noding could miss a genuine railway crossing. The
engine now nodes complete finite lines before filtering to the original
parent. The railway verifier uses a separate library split of the full rail
network and rejects the former natural result's two missed crossings. Earlier
railway-pass claims below do not establish correctness under this stronger
test. The saved source and coordinate files are unaffected.

Standard target splits use municipal/broad-road evidence. Only after those
fail, and only inside a natural area with at least two preferred minimum-size
sections, may whole-frontage regrouping be attempted. It cannot split sites,
coordinates, serviced parcels or ordinary paired curbs. Any resulting rear
property/alley boundary is flagged for actual pickup-access review.

Area details are click-only. The settings panel collapses after results load,
and Expand map hides the remaining panels while resizing the existing map.
Chrome is now connected through the installed control-chrome skill; the prior
connector failure below is historical. The unrelated Portal preview on port
8190 refused its connection; the Monday app uses port 8765.

Verified local engine `winnipeg-geography-4.0`: 28 natural areas; the opening
900-1,100 range has 29 areas (7 in band, 18 below, 4 above; largest 1,431).
All 21,507 rows remain assigned once. Range exceptions and five last-resort
frontage areas remain review items. Eight user-example checks, 70 Python cases,
independent railway/source/export checks, fresh-process CSV/XLSX replay and
Chrome Natural/range/area-click/address-click checks pass. The expanded map is
1,890 x 824 pixels with no page errors. Automated file selection needs the
Chrome extension's file-URL permission; app Excel upload passes API checks.
Receipts, screenshots and publication status are recorded in
docs/partitioner-review.md and the existing delivery's audit/partition_app.

## Earlier partition preference clarification - 2026-11-05

The earlier review setting was 900 +/-12% (792-1,008), superseding the earlier
600 +/-15% default below. Most areas should remain within the preferred upper
value. A small number of larger whole geographic areas may remain as explicit
review exceptions; the user's examples of 1,500 or below 2,000 are not a new
blanket capacity allowance. Do not change settings to make compliance appear
green, and do not weaken railway/major-boundary or whole-curb protection.
Consolidate pockets below 100 with an adjacent larger area or one within 500 m
where no important boundary intervenes. Prefer a merge within the range; a
larger neighbour is not by itself a reason to leave a tiny area isolated.
Larger is relative: a 1-address pocket may join a 30-address neighbour. Keep
the real pieces and record a nearby grouping; never invent connecting land.
The earlier local release was `winnipeg-geography-3.0`: 65 provisional areas,
all 21,507 Monday records assigned once, largest 1,001 and none above 1,008.
Six areas are in the preferred band; smaller geographic areas remain visible.
Independent railway, source/export and fresh-process CSV/XLSX replay checks
passed before the local API published the result. Original workbook and
coordinate deliverables are unchanged. Chrome visual QA remains unavailable
because the browser connector cannot reach its host; no desktop fallback used.

The later UI preference is click-only area details: remove area hover tooltips.
Clicking inside an area shows its details; address clicks show address details.

Last reviewed: 2026-11-05
Status: Monday partition web app available locally; operational requirements under review. No routes approved.

## Purpose and scope

Determine the operating ASL/rear-load fleet needed for each collection day,
then generate collection routes, load divisions, full-trip driving sequences,
and maps from the supplied addresses and operational requirements. Report
daily and peak fleet needs, route hours and loads, and compare with 45 trucks. Keep this
project separate from the existing front-load recycling planner. Reuse proven
inspection and map-delivery methods after checking suitability, while retaining
Winnipeg residential source authority and operating parameters.

## Authoritative inputs

- User-supplied workbook, received 2026-10-27, originally at
  `C:/Projects/ODA Data Generation/data/Winnipeg - Area 1 addresses.xlsx`.
- Current path: `data/source/Winnipeg - Area 1 addresses.xlsx`.
- SHA-256: `fbff92cbe50d4a56aa39883a8fafbe0de97ac3a542c47df2f02a8e106c18d5a2`. Size: 5,099,663 bytes.
- This is the intake address source. Completeness for Area 1 and the collection
  streams covered remain unconfirmed. Other project workbooks do not expand it.
- Email screenshot supplied in this conversation, retained at
  `data/reference/michael-loewen-email-received-2026-10-27.png`.
  The date in that filename is receipt date, not the undated email's send date.
- User confirms 45 available trucks. Michael's screenshot requests 20 ASL and 12 rear-load
  routes, near 1,300 and 1,500 calls per route respectively, retaining Miller
  areas where possible. This is historical email context. The user's later
  2026-10-27 clarification supersedes its fixed route counts and Miller-area
  preservation: calculate fleet needs and design routes without Miller maps.

## Current baseline and deliverable

Project: `C:/Projects/Routing/winnipeg-residential-route-planner`.
Evidence: `outputs/2026-10-27_intake/source_audit.json` and
`outputs/2026-10-27_intake/intake_receipt.json`.

Sheet1 has 104,022 populated address records, 104,022 distinct AddressIds,
no blank ID/address/postal/day/cycle values, and no duplicate full rows.
It has 103,997 distinct exact address strings. Preserve the 25 repeated-string
occurrences with their different source IDs pending review.

| Garbage weekday | Source address rows |
| --- | ---: |
| Monday | 21,507 |
| Tuesday | 21,233 |
| Wednesday | 22,202 |
| Thursday | 19,316 |
| Friday | 19,764 |
| Total | 104,022 |

Monday contains exactly the same 21,507 IDs as Sheet1's Monday subset.
One field differs: AddressId 248343 has a backtick at Sheet1!E103942, versus
MONDAY in the Monday sheet. Sheet1's column E header is whitespace; Monday's
corresponding header is RecyclingCollectionDay. Record this interpretation
and discrepancy without editing the source or concatenating the two sheets.

No coordinates, ASL/RL classification, collection-access side, Miller route IDs,
cart quantities, depot/receiver details, or truck capacities are supplied in
the workbook. Existing garbage days and yard-waste A/B labels are present;
permission to change days and calendar meaning remain to be confirmed.

## Decisions and assumptions

### Address preference and whole-frontage correction - 2026-11-05

The user initially confirmed **600 Â±15% (510â€“690)**; the later 900 Â±12%
clarification above superseded that opening preference; the latest range
correction now takes precedence. Count and
tolerance remain editable, and an explicit range is also supported. Tolerance
under 10% is widened to 10%. The lower end is a preference: useful smaller areas
with strong boundaries must not be enlarged merely to hit 600. Any area above
the upper end is explicitly target unresolved, even if geometric checks pass.
These address counts are neither truck capacity nor an operational route count.

The user also confirmed keeping both curbs together until pickup access is
confirmed. Mapped rear alleys alone cannot enable a road divider; the UI has no
inferred-alley override, and the API/engine reject that option. An optional
CollectionAccess field accepts confirmed alley/curbside evidence, separately
from truck compatibility. Missing access remains unknown. Street names from the
user's examples are not hardcoded.

Frozen City neighbourhoods, streets, parks and assessment parcels are used.
Additional local-only PBF inventories add road width/lane and opposing-carriageway
evidence, recreation/schools, mapped open land, alleys and non-sidewalk greenways.
No geocoding, tile, Overpass or new City requests occur during these corrections.
Road speed 40/50 or road class alone does not establish a divider.

Version 2.1 nodes street protection at actual mapped intersections. Before an
oversized group is split, it refines its coarse cells with actual parcel edges,
street geometry and finite junction-to-nearest-parcel-edge connectors (3â€“45 m,
no parcel-interior crossing). It attaches road-space faces to whole ordinary
frontages, then uses a deterministic adjacency queue. No coordinate scan cut,
infinite ray, point hull or buffer bridge is used. The boundary ledger preserves
parcel IDs, street segment IDs and the exact junction/parcel connector anchors.

All edges are noded together before WGS 84 publication. Unserved enclosed faces
receive one owner. A serviced inner pocket may remain its own bounded area;
every interior ring must be completely covered by other valid sections, with
no overlap or unassigned gap. This preserves useful small areas instead of
merging them only to erase an otherwise legitimate enclosed pocket. Single
connected polygon, ID, containment, parcel and frontage gates still apply.

Area hover and empty-space click show the area's name and address count.
Address clicks take priority and show service details. Separate map renderers
and explicit geometry hit testing avoid the address canvas swallowing area
events. There remains one map instance and the bounded, cached optional basemap.
Chrome-only access currently reports browser access host unavailable; local
geometry/event regression tests are not represented as a new visual Chrome QA.

The original coordinate files stay byte-identical in the existing Monday
folder. Its Excel file is downloadable from the app as the Monday upload.
Old v1 natural/target figures below are historical and superseded by this
correction; the prior partition delivery is preserved in its existing audit.

### Monday partition web app - 2026-11-05

The user requested a thorough review of the existing CWS service-area
partitioner and central rule/mistake/result histories, followed by a running
local web app for uploaded Monday addresses with latitude/longitude.
The review, differences and evidence are in [partitioner-review.md](partitioner-review.md).

The app runs at `http://127.0.0.1:8765`; `Start Monday Partitioner.cmd` starts
the local server. It accepts CSV/TSV/XLSX, preserves every AddressId and raw
source field, and selects Monday once without appending Sheet1. Files without
a day column require explicit Monday-only confirmation or a Monday sheet.
Invalid Monday coordinates or blank/duplicate IDs reject the upload; other
explicit weekdays are excluded and counted. No service rows are added from GIS.

Use a Winnipeg-specific adaptation rather than the generic legacy importer,
which collapses repeated address keys, or the legacy map writer, which defaults
to blocked OSMF raster. Repeated strings alone are not must-link proof. Fixed
official neighbourhood geometry and finite physical separators create candidate
pieces; shared points, explicit sites, ordinary road segments and serviced
parcels protect membership. Estimated coordinates are assigned after boundaries
are fixed. No coordinate hull, H3, Voronoi outline, extended ray or buffer bridge.

Natural mode produces 21 draft sections for the current 21,507 records. The
optional 600-address example produces 36 draft sections, with a soft preference
and a 3,616-record largest area. This does not inherit the reference tool's
600-tip hard ceiling or any fleet/capacity assumptions. All otherwise passing
results are PROVISIONAL because full areal-gap/road/crossing/access proof is
pending. Failed topology, ownership, protected groups or material parcel cuts
are shown explicitly; the last valid result remains available.

References are frozen locally: 237 neighbourhoods, 17,805 official road
segments, 1,401 parks, 163,919 assessment parcel geometries and 8,162 physical
features extracted from the existing Manitoba PBF. Receipts capture source
dates, licence, coverage and hashes. The large survey export and a truncated
assessment extract were rejected; the final bounded extract is cached. Never
repeat reference acquisition per upload. Property/coordinate sources do not
expand the service universe or establish pickup positions.

Default mapping uses local streets and performs zero provider requests.
Optional OpenFreeMap detail shares the existing all-resource limits (4 / 200
URLs / 25 MiB / 200 ms / 12 seconds), successful/failed URL cache and stop/no-retry
behavior. One map instance, actual input extent plus 50 km and zoom capped at
19; no idle/render-triggered fits, recreation, reload or recurring refresh.
Cached QA replays 13 resources / 586,961 bytes with zero upstream requests and
zero stationary render frames. Resize handling only invalidates actual changed
container dimensions.

Keep the same requested delivery directory. New root files are
`Monday_partition_assignments.csv`, `Monday_partition_areas.geojson` and
`Monday_partition_review.json`; flat content-keyed caches and receipts are
inside `audit/partition_app/`. Do not replace original coordinate outputs or
create a new dated folder on each click. A single worker supports progress,
checkpoint cancellation and a ten-minute budget. Uploads stay local.

The target example assigns all 21,507 IDs once, contains all reliable points,
keeps protected groups intact and has zero material cuts among 19,946 serviced
parcels checked. Native numerical overlap is about 0.1893 mÂ². Publication uses
an approximately 1 mm WGS 84 grid and normalizes only numerical edge overlaps
of at most 1 mÂ² per section. Published polygons undergo separate validity,
containment and overlap checks after inverse projection. Parcel references cover
20,833 reliable records; 670 reliable records lack a containing parcel and
remain a visible review issue. The four estimates retain their count/provenance
without affecting boundary discovery. Source/coordinate fields, the original
workbook hash, fresh-process determinism, CSV/XLSX upload, search, selections,
exports, desktop/mobile and mocked/cached HTTP behavior are checked.

No operating truck count, route duration, load count, equipment compatibility,
depot/receiver, shift or service-time assumption is introduced by this app.

### Monday coordinate map - 2026-11-04

Current completion: all 21,507 Monday AddressIds now have coordinates, with no
unlocated records. The user supplied `49Â°51'00.3"N 97Â°13'29.8"W` for AddressId
49738, 2194 West Taylor Blvd. Decimal conversion is `49.85008333333333,
-97.22494444444444`. This is labelled **User supplied**, with the original DMS
and receipt date in CoordinateNote; it is not relabelled as an official city
match or a confirmed collection position. The persistent local override is
`data/reference/coordinate_overrides.json`, applied only to that existing ID
after checking its source address. All original source fields are unchanged.

Update the same delivery folder's HTML, CSV, GeoJSON, review list and workbook.
Only AddressId 49738 and dependent completion/status labels change; all other
21,506 records are identical. There are now 21,290 distinct coordinates. The
previous deliverables and metadata are preserved in
`audit/before_coordinate_49738.zip`. Workbook verification checks the requested
cells, recalculated totals and unchanged unrelated values, styles, tables,
panes, views and dimensions. Map checks use offline/cached resources, with no
new external requests. Evidence: `audit/coordinate_49738_change.json`,
`audit/coordinate_49738_validation.json` and refreshed data/basemap checks.

Basemap correction, same day: the user reported the OSMF raster 403 block and
directed reuse of ODA's rendering policy. Update the existing output folder,
not a new run. During that basemap correction, address CSV/Excel/GeoJSON/review
data remained byte-identical; the subsequent coordinate update is recorded above.
The original HTML is retained as an inert text backup in the existing audit
area. The map now uses OpenFreeMap Liberty with locally embedded, pinned
MapLibre 5.7.1, its Leaflet bridge 0.1.3 and Leaflet 1.9.4.

Rendering policy follows `ODA Data Generation/docs/roadmap.md` (Public Basemap
And HTTP Request Policy), `c9-address-router/c9addr/basemap.py` and
`bounded_basemap.py`, plus the map-exporter's cache and idle-readiness checks.
Reference revision: `853785ea04492f378ab41a955608332d715104db`. The map is
bounded to the actual Monday address extent plus 50 km, with matching minimum
zoom and a maximum zoom of 19. Provider attribution is retained; the blocked
OSMF raster server and Carto raster endpoints are absent.

Unlike an image-only limiter, every style, source, vector tile, glyph and
sprite passes through a single custom-protocol request queue. Limits are four
concurrent requests, 200 unique URLs per page, a 25 MiB transfer-stop threshold,
at least 200 ms between starts and a 12-second request timeout. Successful and
failed URLs are memoized; failures, policy limits and timeouts halt further
automatic requests. Only the approved OpenFreeMap host can be fetched. No
automatic retry, expired-tile refresh, world copies, recurring render timer,
or idle/render-triggered fit/reload/recreation is allowed. The address layer
and search remain usable if the basemap pauses.

Offline mock tests verify request caps, concurrency, pacing, cache reuse,
worker-safe buffers, rejected hosts, timeouts, and stop-on-403/429/500 behavior.
Offline browser checks precede one bounded live overview: 13 requests, 586,961
bytes, peak three concurrent, successful style/tile/idle readiness, no provider
errors and no further requests while stationary. The captured resources are
reused for subsequent visual checks, with no additional provider requests.
Receipts: `audit/basemap_policy_unit_validation.json`,
`audit/basemap_offline_validation.json`, `audit/basemap_live_validation.json`
and `audit/basemap_cached_validation.json`.

The user requested only Monday addresses and latitude/longitude at this stage.
Current local delivery: `outputs/2026-11-04_monday_map/`, containing a portable
HTML address map, Excel and CSV lists, GeoJSON, a location-review CSV and audit
receipts. The Monday sheet alone supplies all 21,507 distinct service AddressIds.
All original fields, source row references, repeated address strings and IDs
are retained; the source workbook hash remains unchanged.

The official City of Winnipeg Addresses dataset (`cam2-ii3u`) downloaded
2026-11-04 has 244,986 reference rows and was updated 2026-11-02. It supplies
coordinates only and does not expand the intake universe. No other weekday is
geocoded. Coordinate status is explicit:

- 21,215 exact address matches, including civic suffixes and unit identity.
- 287 building address points where the source unit is absent from the public
  reference. The unit and its separate service ID are retained.
- Four approximate site centres: AddressIds 41005 (188 Centennial St), 166241
  (112 Pulford St), 167228 (112 Wilmot Pl) and 229327 (592 Stradbrook Ave).
  Each is the mean of three official unit/subdivision points for the same
  parent civic address, with maximum pairwise separation below 15 m. This is
  a labelled display estimate, not a confirmed pickup position.
- One user-supplied coordinate: AddressId 49738, 2194 West Taylor Blvd, resolved
  using the user's DMS location. It remains absent from the current official
  address and assessment references; provenance stays distinct from city matches.

In total 21,507 records are mapped at 21,290 distinct coordinates. Map popups
show all source IDs at a shared coordinate. All locations are property/building
points in WGS 84; collection access, truck compatibility and actual pickup
positions remain unknown. Matching normalizes case, accents, punctuation,
spacing and the intervening space before a civic suffix. It preserves civic
suffixes, street direction, unit strings and every source row.

Validation independently reconciles all original Monday fields and city
coordinates across CSV, GeoJSON, embedded HTML and the saved workbook; checks
spreadsheet tables/panes and formula errors; and exercises map search, all
status filters, colocation, pagination and mobile layout. Receipts are in
`audit/data_validation.json` and `audit/browser_validation.json`.

### Operating scope retained

- Follow the agreed canonical Routing sibling layout with an independent Git
  repository. Keep source data and outputs ignored; no commit or push is part
  of this setup.
- Preserve the workbook byte for byte and retain the email as intake evidence.
- Count source AddressIds once. An address is not automatically a call, a lift,
  a vehicle stop, or a weekly collection event.
- Daily operating truck counts by type, peak fleet, final route counts, hours,
  and loads are model outputs. The available 45 trucks form an availability
  comparison, not the required fleet size or an implicit hard cap.
- The earlier 20 ASL / 12 rear-load counts and 1,300/1,500 call targets are
  historical comparisons only. They do not constrain the new route design
  or establish load capacity. Apply confirmed physical/time limits separately.
- Require address-level alley versus curbside collection classification, with
  stream-specific exceptions and actual pickup points. Record ASL/rear-load
  compatibility separately; do not assume alley means rear load.
- Evaluate the smallest practical fleet supported by the tested scenarios,
  report uncertainty, and keep operating trucks separate from spare allowance.
  Daily fleet demand is not the sum of all weekly route starts.
- Start/end points, receivers, capacity, service time, unload/queue time, shift
  limits, crew, and permissible day/area changes are unknown. The existing
  Winnipeg front-load yard and receiver are not adopted for this project.
- The user explicitly removed Miller maps and route boundaries from the
  required inputs. Design routes from the service list and operating inputs.
- No optimizer run or operational maps are part of the intake setup.

## Run and validate

`scripts/audit_source.py` uses Python and openpyxl in read-only mode. Run the
command in README.md into a new dated output folder. It counts populated rows,
IDs, repeated exact addresses, day/cycle values, invalid day cells, and the
Monday/master overlap. It hashes the workbook before and after inspection.

The setup receipt records the original/destination workbook hashes and the
email screenshot hash. Verify the new Git root and that data/outputs are ignored.

## Open questions and next action

Use the operations questions in [inputs-needed.md](inputs-needed.md). Obtain
collection scope/calendar, address-level alley/curbside and truck compatibility,
truck specifications and crew availability, yards, receivers, load limits, and
shift/service times. Address preparation can proceed independently; practical
fleet sizing and route feasibility depend on these inputs. Do not ask for
Miller maps or a predetermined number of trucks/routes to complete the model.

## Knowledge returned to ODA

The new `knowledge/projects/winnipeg-residential.md`, START_HERE index, roadmap,
and mistake log record this separate intake and its counting/assumption risks.
The parent Routing README and projects.json identify the new sibling project.

## Staff website hosting requested - 2026-11-25

Status: user-confirmed hosting goal; deployment not performed. The route planner
must be an always-on website for staff. The destination is a Windows Server 2025
VM; the user reports WSL is absent and now permits a planned Windows reboot.
Nested virtualization and the hypervisor remain unverified. Docker is used for
OSRM, while Python/OR-Tools run on Windows; Microsoft SQL Server is not a current
dependency. The current web server is localhost-only with shared state and no
staff authentication. See [server deployment](server-deployment.md) for the
inspected constraints, proposed Linux VM/WSL2 options and pending work. The
Linux VM recommendation is not an approved infrastructure change. Preserve
private geography, caches and accepted outputs; no routing solve was started.

## VMware platform clarification - 2026-11-25

The user reports "VMware 7.1"; exact VMware product/build and host-console
access remain unknown. Nested virtualization is not yet established, and no
WSL/Docker/VM setting was installed or changed. A new SQL result is for
CGYSQL01\TRUX (2019 Standard/Windows Server 2016), not post-upgrade evidence for
WEB01\SQLEXPRESS. See the residential project's `docs/server-deployment.md` for
these reported facts and the conditional vSphere CPU-setting check. The staff
hosting goal remains requested, with infrastructure selection still pending.

## SQL engine verification corrected - 2026-11-25

The user's follow-up query now identifies the intended
`CWS-YYC-WEB01\SQLEXPRESS`, SQL Server 2025 Express `17.0.1000.7` RTM on
Windows Server 2025. This supersedes the earlier pending engine-version
verification: the upgraded engine is installed and running. The user reports
no Windows reboot or reboot prompt; Setup completion/restart-note review and
current SQL servicing remain separate. This does not change the route planner's
current dependencies or verify WSL2, nested virtualization or Docker startup.
