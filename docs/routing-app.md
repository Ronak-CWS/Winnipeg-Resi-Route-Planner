# Monday routing in the app

The default **Productive routes with protected blocks** looks for a small
fleet and balanced truck days. It tests subdivisions along mapped physical
boundaries and keeps the opposing curbs of a local collection block together
for each truck type. It compares the actual distance between households,
City neighbourhood ownership, workload and minutes returning before 15:00.
The 15:00–17:00 return target uses the actual route clock.

After selecting the garbage fleet, the planner checks adjacent trucks of
the same type for isolated pickups and mixed blocks. It builds block
alternatives from the municipal street network. For each pair it compares
keeping the current routes, assigning both blocks to one driver and trading
the blocks in either direction. Each geographically feasible option is
priced with its pickups, disposal visits and actual return. The comparison
credits each resolved minority pickup once. A large loss in workload or
return time can outweigh a cleaner boundary. Each pair has to improve its
own score, including when changes to several pairs are tested together.

To check a revision against dispatch feedback, run
`python scripts/check_truck_boundary_feedback.py BASELINE_FOLDER CANDIDATE_FOLDER EXAMPLES_JSON`.
The folders hold the five exported garbage maps. The private examples file
groups source AddressIds by weekday, equipment and the boundary that
drivers should be able to follow. It can require adjacent groups to have
different owners. Truck labels can change between runs. The checker
compares the published pickups, loads, fleet and yard returns and exits
with a failing status for an unresolved example. The planner generates
alternatives independently of this file.

Under **Daily and per-load truck capacity**, the workload targets count all
addresses assigned to one truck. At the current garbage targets, the penalty
rises gradually from 1,300 to 1,340 ASL addresses, then steeply toward
the 1,370 maximum. RL uses a 1,400 target, a steeper penalty above 1,430
and a 1,450 maximum. A short truck day also carries a penalty. The preferred
counts can vary from truck to truck. The 90% set-out rate determines expected
lifts, disposal loads and the pickup component of the clock.

**Keep communities and blocks together** and **Prioritize the yard-return
window** remain available for reproducing the earlier comparisons.

Enter a reason in the optional `PickupHoldReason` upload column to place
an address on dispatch hold. It keeps its weekday, planning section and
equipment assignment. The truck map lists pending pickups and lets you
locate each property. Truck workloads, loads and projected times include
only scheduled pickups. Clear the reason and reload the upload when the
pickup point is confirmed.

From November 25, every upload requires an address-level `PickupType` of ASL
or RL. Eligibility applies in each selected stream. Route details and schedules show
the 90% planning clock and the 100% comparison. Every address stays in the
order. Stationary pickup time scales with participation. Travel, breaks,
facility service and the final return remain in the calculation. A load over
capacity at 100% triggers a check of dump positions on the same address order.

An optional `PickupStreet` in the upload identifies a road confirmed by
operations. The solver uses its mapped segment and evaluates right-side travel
and access restrictions. A row with an unmatched or inaccessible named pickup
street needs correction. Source property coordinates stay on the original
address. Friday's verified rows on McMicken use this field and alley access.

The operating form has a daily and per-load capacity row for every stream
and truck type. RL garbage prefers 1,350–1,450 addresses, with a hard
maximum of 1,450 per day. The workspace now uses 710 pickups per RL garbage
load. The factory input is 700. The starting daily
maxima are 1,370 for garbage ASL, 1,300 for recycling ASL and 1,400 for
recycling RL. Plan two garbage loads and one recycling load. The 90% scenario drives the
return-window check. Addresses identify the equipment owner where two types
share a planning section. An alley pickup with only a modeled curb approach
remains under access review. Historical fleet results use their original inputs.

Open http://127.0.0.1:8765 and choose **Truck routes** after loading the service
areas. Select the streams in the header. Garbage and recycling are selected
in a new workspace. Organics is optional and starts unconfigured. To run it,
enter the participating equipment capacities, stopped pickup time, planned
loads and a receiving site. Generate starts one cancellable local job for the selected streams.
Operating parameters are prefilled and editable. Reloading reconnects to that job.
Road calculations and complete section orders are cached.

Download **Truck review HTML** for a self-contained map with stream, truck and
load selectors, original address points, pickup sequence, directional arrows,
street names, work areas and full yard/disposal travel. Choose a truck and
load to see the City neighbourhoods and the address count on each street.
Click a street under **Streets served** to zoom to its assigned addresses.
Click an address for the pickup order and inferred collection road.
**Show all streets** restores the selected truck or load. The file works offline.
The app also
exports schedules, pickup order, road lines, work-area polygons and review JSON.
Everything stays in `outputs/2026-11-04_monday_map` and its existing audit area.

## Monday with four active garbage pickups per minute

The November 30 return-window scenario required every truck back between
15:00 and 17:00 at 90% set-out.
The planner considers an exact cover of the weekday addresses using only
eligible truck days. A failed attempt produces a return-window review. The
app shows the short routes and the reason the schedule could not be published.
Its review downloads include `return_window_review` in the filenames and
`REVIEW_ONLY` on schedule and pickup rows. A regular operating download
requires a window-qualified result. The 100% comparison stays informational.

With a fixed 06:15 start, the 15:00–17:00 window requires 8 h 45 min to
10 h 45 min of elapsed work. The 16:00 target is 9 h 45 min. At 90% set-out
and 11.5 stopped seconds for both streams, the tested 10 ASL and 7 RL
garbage trucks return from 13:28 to 16:23, with 13 before 15:00. The ten
ASL and seven RL recycling trucks return from 12:30 to 15:27, with 16
before 15:00. All 21,309 addresses are assigned once per stream. The truck
view displays the early and late counts when opening these results.

The separate Monday garbage map in
`outputs/2026-11-30_route_operating_parameters/monday_4_per_minute/`
tests a 1,500-address RL daily maximum. Its six RL trucks return at 15:02–16:14.
Nine of the ten ASL trucks finish early. Both loads, driving, breaks and
the return to the yard are included for every truck. The workspace continues
to use its confirmed 1,450 RL daily maximum.

## Earlier November 30 Monday return-window check

With the 06:15 crew start and 90% set-out, each stream covers 12,471 ASL
and 8,838 RL addresses using ten ASL and seven RL trucks. This is the
minimum truck count permitted by the equipment-specific daily maxima.
Garbage makes 34 loads. Fifteen trucks return between 15:00 and 17:00.
G-07 and G-13 return at 14:48. Recycling makes 17 loads. Every truck
returns early, between 11:35 and 14:30. Both receiver windows and every
60% minimum dump fill check pass. At 100% set-out, two garbage trucks
would return after 17:00.

The reported 10-hour day is an addresses-passed productivity reference. The
recycling clock uses 8.5 stopped seconds per pickup, measured road travel,
breaks and one receiver visit. It currently has no observed active collection
pace calibration. The 11:35–14:30 forecasts need comparison with observed
recycling truck days. Four RL garbage trucks finish below the preferred
1,350-address minimum. Seven RL trucks are required for the 8,838 RL
addresses and would need 9,450 addresses for all seven to reach that minimum.
The offline map and exported schedules were reconciled against all 42,618
address visits. The audit is in
`outputs/2026-11-30_route_operating_parameters/monday_rerun/`.

## Facilities and stream selection

Use **Add another depot** or **Add another receiver** in Operating parameters.
Each group offers **Choose one** or **Choose multiple**. Select at least one
location. Added locations retain names, addresses, coordinates and receiver
hours/onsite time when parameters are applied and the page is reloaded.

The solver compares complete measured day alternatives for selected locations,
then assigns the entire stream fleet together. Different trucks may use
different selected locations. One truck starts and returns to the same depot
and uses one receiver for every intermediate and final unload. Per-load
switching between receivers is not implemented.

Garbage-only and recycling-only runs omit the other stream from sequencing,
allocation, replay, coverage results and exports. Uncalculated truck counts
remain blank. The downloaded offline map offers only streams in that result.
A new run replaces that day's selected scenario; it does not combine different
runs into an assumed jointly optimized fleet.

The current saved operating scenario has four local CPU workers, a 12-second
section setting and 120 seconds per staged fleet solve. Four workers evaluate
complete independent section/order and load/territory alternatives. A
coordinator handles road/cache requests and complete stream allocation.
The first complete Wednesday run has not been timed. Budget roughly one hour
for both streams based on the comparable Monday 53m39s run, with road-cache,
area complexity and additional facility choices affecting elapsed time.
Selecting one stream saves its omitted search/replay work; common road
preparation still takes time. No Wednesday truck solve was started for this UI
change.

## Current operating inputs

- Monday: 21,507 AddressIds, one garbage pickup and one recycling pickup each.
  Preserve separate source identities and original coordinates.
- Current scenario: curbside, collection on the right. Opposite curbs require
  correct-direction passes. Access inferred from GIS is separate from confirmation.
- Yard 385 Eagle Drive. Crew 06:15; 15-minute pretrip/FLHA; depart 06:30.
  Thirty minutes total paid breaks; no extra lunch, posttrip or fueling.
- Earliest acceptable return **15:00**, preferred from **16:00**, latest **17:00**, with no artificial waiting, needless dumps or
  longer driving to meet the earliest time. Eight paid hours is the overtime
  threshold. A 17:00 return from a 06:15 crew start gives 10 h 45 min on duty, including 2 h 45 min beyond eight hours with the current paid-break settings. Minimum paid day: four
  hours. Minimize trucks first, then total paid worker time within the window.
- Garbage has shared load settings of 580–650 pickups and a target of 615.
  ASL permits 650 per load and the RL profile permits 700.
  The nine-tonne payload also limits the count when
  the operator supplies kg per pickup.
- Recycling has a preferred range of 1,200–1,350 and a target of 1,300.
  The 2% allowance permits up to 27 extra pickups above 1,350. Loads above
  the normal maximum incur a soft penalty. For equally scored intermediate
  dump choices the planner favours the preferred range and then the target.
- Each selected stream uses the ASL or RL truck assigned to the address.
  Blank garbage or recycling load limits inherit the stream limits. A lower truck limit caps its loads
  at both set-outs and lowers its fill reference if below the normal maximum.
  At 90% set-out the planner schedules two garbage loads and one recycling load.
- Target at least 60% of normal capacity on every dump, including the final
  load. The default targets are 390 for ASL garbage, 420 for RL garbage and
  810 for recycling. A shortfall incurs 30 score
  seconds per pickup, and stays visible as an unmet utilization target. Final
  unloading remains mandatory. Scores never become elapsed or paid time.
- Garbage uses 12.5 seconds stopped per pickup, the midpoint of 10–15 seconds.
  At full set-out, 3.25 pickups per active minute gives 18.46 seconds for a
  pickup and its share of local driving. For each load the planner adds the
  measured collection driving and stopped time, then tops up any shortfall.
  At 90% it removes 10% of stopped time and retains the driving and top-up.
- Recycling uses 8.5 seconds stopped per pickup, the midpoint of 7–10 seconds,
  plus measured local driving.
- Garbage receiver: Brady Landfill, 1777 Brady Road. Recycling receiver: Canada
  Fibers / GFL MRF, 335 Mazenod Road. Both use 06:00-18:00 and 15 minutes total
  onsite per visit. Brady summer hours can be edited to 05:00-19:00.
  Final unloading is required before the truck returns to the yard.
- Use mapped facility road access. Gate assignment is outside routing scope.
- General OSRM time / 0.95; active time / 0.855. Confirmed reversals of at least
  150 degrees add 30 seconds outside those factors; 60 seconds is a sensitivity.
  The local car profile does not certify truck-size or field turn restrictions.

## Route construction and truck allocation

Solve each complete section as one asymmetric directed-street-pass problem,
with yard/receiver entry and exit alternatives. Bounded HTTP tables assemble
that complete problem; the 800-location infrastructure ceiling is not a reason
to split truck ownership or restart a sequence at the depot.

Then compare connected, nearby section groups using actual road costs. A truck
can finish one section, carry unused capacity into the next, unload partway
through that next section and resume it. Dump breaks are between physical
pickup sites; co-located IDs remain in one load. Do not impose a dump at every
section seam. Do not hardcode a north-to-south route or the user's example roads.

Disconnected service components can link to their nearest road-accessible
neighbours. These links explicitly record the real gap and road distance;
they do not fabricate shared polygon boundaries or combine random distant work.

A bounded connected-set search keeps geographically diverse candidates at
successive sizes up to ten work areas, using estimated complete-day time rather
than preferring the largest address counts. Each depth retains up to 1,200
geographically diverse groups. Ranking includes estimated intermediate receiver
round trips; this heuristic does not add a new feasibility veto or alter actual
route clocks. Earlier tested territories remain
candidates after refinement. The connected owned territory can include charged
transit through an already served piece; collecting each work area remains one
continuous visit. The best complete measured iteration is retained if later
refinement worsens the result. Complete section orders are shortlisted
using yard/inter-section/receiver travel. Whole-pass load plans screen candidates;
promising and selected territories are refined to exact physical-site dump
positions before publication. Explicit candidates retain complete planning
parents with nearby companions. A further bounded exchange search tests moves
and reciprocal swaps that reunite section pieces; both resulting territories
must remain connected. Actual road/load costs are evaluated before the whole
fleet is reassigned. Each additional truck owning part of one planning section
incurs a fragmentation penalty; subdivisions need not have different drivers.

CP-SAT covers every work area once. First test a complete 15:00–17:00 window
cover. Within that window, prioritize fewer trucks, less dump-fill shortfall,
less excess road connection for small pockets, fewer split planning owners, then total paid time, preferred return and overtime. If the window
cannot be satisfied by the tested pool, minimize latest-return violation first,
then those economic objectives, with early-return shortfall reported afterwards.
This avoids rewarding needless driving to manufacture a later return. An early
route remains an explicit exception. Solver OPTIMAL
is only within the tested candidate pool, not a global fleet-minimum proof.
Truck count is a solver output. The reported fleet of 45 is comparison only,
never a hard solve cap. The user reports 17 garbage and 12 recycling trucks
currently and believes ten recycling trucks are achievable. Compare with ten
only after solving; never provide ten as the required number of vehicles. The
operating form displays comparisons without a truck-count input. An independent
test changes the comparison from 1 to 99 and obtains the identical allocation.

Operational subdivisions can rebalance short or overlong days without changing
the selected planning polygons. Only finite mapped municipal, park, major-road,
continuous City-street or connected street/park boundaries are considered.
Street passes, occupied parcels and opposing alley sides remain whole. Rejected
boundaries and unresolved return windows remain visible. No named-road or MON-ID
exceptions occur in algorithm code. Pickup exports retain `Section` and add
`WorkArea`; load boundaries and truck ownership are separate concepts.

Every selected route is replayed with actual OSRM legs: dispatch, collection,
every intermediate RF visit, breaks, final unloading and return. Source points
remain separate from derived road access. Cached local requests have finite
budgets/timeouts and no automatic retries. Default map review is offline;
optional app street detail retains the bounded OpenFreeMap policy.

Postal street names do not force pickup access onto the outside of a complex.
Eligible closer internal service roads must connect through actual mapped nodes
to the postal street. Preserve ordinary frontage, private/access/construction
restrictions and right-side direction; reject cross-street projections. Internal
anchors use a tight 8 m OSRM snap radius. Independent checks measure the original
property offset as well as whether the replay reaches the inferred anchor.
Large setbacks and conflicting direction/access evidence remain unresolved.

## Current result

Routing 1.6 is published in the existing Monday folder. The expanded search took
53 minutes 39 seconds using four local workers, a 12-second section budget and
120-second staged fleet budget. It tested 33, 54, 77 and 91 work-area layouts,
retaining iteration 1: 54 operational work areas inside 33 planning sections.
Later refinements did not improve the complete result. Ten recycling trucks was
not demonstrated. Solver OPTIMAL describes the tested pool only.

| Stream | Trucks | Pickups/truck | Loads | Paid hours | Yard returns |
| --- | ---: | ---: | ---: | ---: | --- |
| Garbage | 18 | 1,195 | 36 | 170.16 | 15:00-16:22 |
| Recycling | 11 | 1,955 | 21 | 109.86 | 15:37-16:44 |

All 43,014 service events reconcile, each original AddressId exactly once per
stream. All 57 dump visits meet the 60% fill target. Garbage loads range from
454 to 650 pickups; recycling loads range from 811 to 1,375, within its explicit
1,377 maximum. Every truck includes its final unload and yard return. No truck
returns before 14:30 or after 16:45; five garbage routes return before the
preferred 15:30. No waiting, needless dump or extra driving pads a day.
Total paid route time is 280.02 hours, including 48.02 hours above the eight-hour
threshold. This remains a planning result, not a globally minimal or field-
certified required fleet. The reported 17 garbage / 12 recycling operation
included longer shifts and is comparison only, not a like-for-like validation.

The small western pockets share G-17 and R-10 with their western neighbours,
including MON-023. These are outcomes, not named assignments in the algorithm.
Recycling has zero small-pocket road-connection regret in the selected plan.
Planning polygons, protected road passes and physical pickup sites remain whole.

Independent replay again checks all 62 addresses in the first illustrated
complex (G-04 / R-02) and all 20 Fairhaven units (G-15 / R-03). Both have nearby,
correctly directed path segments with the source property on the right. Maximum
pickup offsets remain 30.46 m and 24.25 m. One first-complex address retains its
detailed direction warning. Across Monday, 313 source properties remain over
80 m from inferred pickup access and 16 direction diagnostics remain. Those
warnings, other access uncertainties and the unknown garbage mass per pickup
are not erased by passing coverage/capacity-count checks.

Result key: `9ae48ace9d44518a97bd6855e5908fc61867ce1d318e1ef3523e7950580eb227`.
The original 53m39s solve is
`4b0d70c09a8d787803f2e2abd0bf251799419a8a645c550a8e4b4c46e3a8d238`.
A seven-second cached presentation refresh corrected the HTML window separator
and clarified that the fleet figure is comparison only. Independent comparison
proves every route, load, clock, setting and work-area geometry is unchanged.

All six files match the API ZIP. The offline HTML is served at
http://127.0.0.1:8765/truck-maps.html. Chrome verified final fleet totals, route
selection, pickup details, comparison labels and full yard/receiver travel,
without enabling external basemaps. Tests: 157 pass. Independent receipts are
`routing-independent-validation.json`, `internal-access-replay-validation.json`,
`routing-api-validation.json` and `productive-day-chrome-validation.json` in
`audit/partition_app`. The original workbook and five coordinate deliverables
remain byte-identical. Earlier complete deliveries and search receipts stay in
that same audit folder.

## Local parallel computation

OR-Tools runs in local Windows Python. Docker serves the OSRM road network.
The default is four local worker processes, adjustable from one to four and
capped to leave a logical CPU available. Explicit saved worker settings take
precedence. The coordinator owns road requests, SQLite and checkpoints. One
bounded pool accepts work from multiple sections and is reused across equipment,
streams and facility choices. It joins on completion, cancellation or failure.

The default section setting is 12 seconds, or six seconds per entry search.
Sections of up to eight directed passes use an exact search over entry/exit
pairs. Larger sections use OR-Tools and keep up to four base orders by default.
Numeric road costs and identical section problems are reused. The most expensive
connections in promising territories get up to two extra searches per allocation.
Their ranking uses measured directed roads and the receiver when a dump falls
between sections. Each resulting truck day is evaluated with its complete loads.

Fleet selection uses one thread by default, adjustable to three. The return-window
feasibility check uses one thread. All threads in the optimization stages work on
the same stream-wide fleet model. Early stages release unused time to truck count
and paid-time search, within one 120-second deadline per fleet cover. The
application's overall two-hour limit includes road preparation, section orders,
territory generation, repeated fleet covers, geographic refinement and replay.
The result includes elapsed times for each phase and actual fleet-thread counts.

If an exchange round adds no new feasible truck day, the planner reuses its
completed whole-stream fleet assignment. It still runs the overtime comparison,
which has a different objective. On the 63-area Monday garbage model, a second
solve of the same 5,503 candidates took 79.28 seconds and repeated the first
solve's 17 trucks and all subsequent objective values. The truck-count stage
received about 69 seconds within the 120-second cover budget.

In an offline comparison on the current Monday input, the 243-pass MON-018
section retained four distinct entry/exit pairs and improved its best directed
travel score from 6,577.6 to 6,544.4 seconds within the same six-second limit.
On six-pass MON-028-RL the exact search matched the previous best of 2,264.0
seconds, in 0.0084 seconds versus 6.0017. Both methods covered every pass.
With the same 41 Monday work areas, the previous solver used one fleet thread
and the released settings used three. The full two-stream calculation fell from
404.61 to 366.18 seconds. Road replay recorded 45.74 fewer kilometres and 49.74
fewer paid truck minutes. Direct travel between work areas on the same load
fell from 138.56 to 116.11 minutes. Both runs used 18 garbage trucks and
17 recycling trucks. Every assigned address appeared once per stream on its
specified equipment. Both had 22 early returns and zero late returns.
This comparison held work-area boundaries fixed. The released solver reused
the existing fleet cover after the exchange round in each stream. The results
and compressed route records are indexed by
`outputs/2026-11-26_routing_search/Monday_solver_comparison.json`.

With automatic work-area refinement enabled, both one-thread runs resumed
their own first-pass caches. The previous solver took 1h 48m 08s and the
revised search took 52m 28s. Both selected 32 trucks. Driving fell from
3,412.57 to 3,368.70 km. Total paid time was 259.80 and 259.88 truck-hours,
respectively. The revised search had 14 early returns, compared with 15 in
the control. See `audit/Monday_automatic_comparison_one_fleet_thread.json`.

On the same 298 measured recycling candidates, one, two and three fleet threads
chose the same 17 trucks and objective. Median fleet-selection times over two
runs were 0.382, 0.517 and 0.357 seconds. Section sequencing accounted for
about 205 seconds of the revised fixed-area run.

On a larger frozen garbage pool of 5,503 candidates, three threads proved a
minimum of 17 trucks in 52.43 seconds for the complete fleet selection. One
and two threads found the same fleet objective in 78.67 and 78.36 seconds,
respectively, and ended with a feasible truck count. The Winnipeg workstation
is set to four local processes and three fleet threads. See
`outputs/2026-11-26_routing_search/audit/large_fleet_worker_comparison.json`.

With the released settings and automatic refinement, Monday took 48m 17s
versus 1h 48m 08s for the control. Both started from their own completed
first-pass caches and tested 41, 63, 79 and 87 work areas. The released
planner retained the 79-area result. Both plans used 17 garbage and 15
recycling trucks. Driving fell from 3,412.57 to 3,347.62 km and paid
truck-hours fell from 259.803 to 259.130. Every assigned address appeared
once on its specified truck type in each stream. All 49 loads met capacity,
minimum fill and receiver hours. All 15 recycling trucks returned before
14:30 in both plans. Their combined early-return time increased by 49.52
minutes. The per-stream validation also records outstanding pickup-access
reviews. The measured elapsed times, separate fresh-start estimates and saved
route records are in `outputs/2026-11-26_routing_search/Monday_automatic_refinement_comparison.json`.

The cached Monday benchmark used no HTTP requests and preserved the published
result. With two workers, 260 complete recycling load evaluations took 20.433 s
serially versus 11.841 s in parallel, with identical loads and clocks (1.726x).
Four alternatives for a complete 169-pass section took 8.015 s versus 5.260 s
(1.524x); every pass remained present. Time-limited section orders may vary.
Both measurements include process startup/shutdown. A smaller 26-plan sample
had little improvement because startup dominated. These are component results,
not a measured end-to-end speedup. The earlier 32-truck plan took 58m59s
serially. The earlier 33-truck correction took 35m33s, but changed access/scoring
and cache reuse mean that difference is not a controlled parallel speedup test.
