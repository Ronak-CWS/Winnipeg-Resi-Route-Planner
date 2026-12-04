'use strict';
// One existing Leaflet map; routing never creates or automatically reloads it.
let routingMode=false,routeResult=null,routeSettings=null,routeStream='garbage',routeSelected=null,routeJob=null;
let routingInitialising=false,routingSessionRestored=false;
let routeFacilities=null;
let routeLayer=null,routeSites=null,routeArrows=null,routeTimer=null,workAreaLayer=null,routePointIds=null;
const routeDetails=new Map();
const routeStreams=['garbage','recycling','organics'];
const streamName=s=>s.charAt(0).toUpperCase()+s.slice(1);
const routePalette=['#126e62','#4666a8','#b17824','#8758a0','#bb5b59','#338690','#56783d','#a96a36'];
const minutes=s=>Math.round(s/60),hours=s=>(s/3600).toFixed(2),duration=s=>`${Math.floor(Math.round(s/60)/60)}h ${Math.round(s/60)%60}m`;
function pickupAccess(s){
 const offset=Number.isFinite(s.PickupOffsetM)?s.PickupOffsetM:map.distance([s.Latitude,s.Longitude],[s.PickupLatitude,s.PickupLongitude]);
 const unresolved=offset>80||/oneway_opposite|road_direction|street_name_unmatched|construction_tagged|ambiguous_property|back_lane_pickup/.test(s.AccessIssues||'');
 return {unresolved,text:`${unresolved?'Pickup access unresolved':'Inferred right-curb service'} · ${Math.round(offset)} m from property${s.PickupRoad?' · '+s.PickupRoad:''}`};
}
const navigation=document.createElement('nav');navigation.className='workflow-nav';navigation.setAttribute('aria-label','Planning workflow');
navigation.innerHTML='<button id="sections-view" aria-pressed="true">1 · Service areas</button><button id="routes-view" aria-pressed="false">2 · Truck routes</button>';
document.querySelector('.header-middle').before(navigation);
const toolbar=document.createElement('div');toolbar.id='routing-toolbar';toolbar.className='routing-toolbar';toolbar.hidden=true;
toolbar.innerHTML='<div class="routing-copy" id="routing-params-summary">Loading your operating parameters…</div><fieldset class="route-stream-choice"><legend>Calculate routes for</legend><label><input id="route-calculate-garbage" type="checkbox" checked>Garbage</label><label><input id="route-calculate-recycling" type="checkbox" checked>Recycling</label><label><input id="route-calculate-organics" type="checkbox">Organics</label></fieldset><button id="route-settings-button" class="secondary">Operating parameters</button><button id="route-run-button" class="primary">Generate selected routes →</button><a id="route-export" class="secondary" hidden>↓ Routing package</a>';
$('notice').before(toolbar);
const jobBox=document.createElement('div');jobBox.id='route-progress';jobBox.className='route-job';jobBox.hidden=true;
jobBox.innerHTML='<span id="route-progress-text"></span> <button id="route-cancel" class="text-button">Cancel</button><progress id="route-progress-bar" max="100" value="0"></progress>';
toolbar.after(jobBox);
const htmlLink=document.createElement('a');htmlLink.id='route-html-export';htmlLink.className='secondary';htmlLink.textContent='Truck review HTML';htmlLink.hidden=true;toolbar.appendChild(htmlLink);
const stats=document.createElement('div');stats.id='routing-stats';stats.className='routing-stats';stats.hidden=true;
stats.innerHTML='<div><small>GARBAGE</small><strong id="route-garbage-trucks">—</strong><span id="route-garbage-detail">Trucks to calculate</span></div><div><small>RECYCLING</small><strong id="route-recycling-trucks">—</strong><span id="route-recycling-detail">Trucks to calculate</span></div><div><small>ORGANICS</small><strong id="route-organics-trucks">—</strong><span id="route-organics-detail">Optional stream</span></div><div><small id="route-count-label">TRUCKS IN THIS PLAN</small><strong id="route-total-trucks">—</strong><span id="route-fleet-detail">Independent stream plans</span></div><div><small>ADDRESS ASSIGNMENT</small><strong id="route-coverage">—</strong><span id="route-coverage-detail">Every address in each selected stream</span></div>';
$('summary-stats').after(stats);
const review=document.createElement('details');review.id='routing-review';review.className='routing-review';review.hidden=true;stats.after(review);
const explorer=document.createElement('aside');explorer.id='route-explorer';explorer.className='route-explorer';explorer.hidden=true;explorer.setAttribute('aria-label','Truck routes');
explorer.innerHTML='<div class="stream-toggle"><button id="route-stream-garbage" aria-pressed="true">Garbage</button><button id="route-stream-recycling" aria-pressed="false">Recycling</button><button id="route-stream-organics" aria-pressed="false">Organics</button></div><div id="route-selected-detail" class="route-detail" hidden></div><div id="route-list" class="route-list"><div class="route-empty">Your section boundaries are ready.<br><br>Check your prefilled operating parameters, then generate plans for the selected streams.</div></div>';
$('area-explorer').after(explorer);
const dialog=document.createElement('dialog');dialog.id='routing-settings-dialog';
dialog.innerHTML='<button id="close-routing-settings" class="dialog-close" aria-label="Close operating parameters">×</button><span id="routing-day-label" class="eyebrow">OPERATING PARAMETERS</span><h2>Your collection day.</h2><p>Each stream uses the truck type assigned to the address. Where a split is needed, the planner checks mapped boundaries and both sides of the collection block.</p><form id="routing-settings-form"><div id="routing-form-fields" class="routing-form-grid"></div><p id="routing-form-error" class="notice error" hidden></p><div class="routing-form-actions"><span>Every address is passed in each selected stream · plan at 90% set-out</span><button class="primary" type="submit">Apply parameters</button></div></form>';
document.body.append(dialog);
map.createPane('routing');map.getPane('routing').style.zIndex=402;
const routeRenderer=L.canvas({padding:.25,pane:'routing'});

function partitionProblem(result){const errors=(result.findings||[]).filter(f=>f.severity==='error').map(f=>f.message).filter(Boolean);return `${result.day?result.day[0]+result.day.slice(1).toLowerCase():'Collection-day'} service areas failed validation: ${errors.slice(0,3).join('; ')||'Review the geometry and ownership checks.'} Open Service areas > Checks before generating truck routes.`;}

function field(path,label,type='number',step='1',wide=false){
 const value=path.split('.').reduce((o,k)=>o?.[k],routeSettings);
 const optional=path==='garbage.kg_per_pickup'||path.startsWith('organics.');
 return `<label class="routing-field${wide?' wide':''}">${esc(label)}<input name="${path}" type="${type}" ${type==='number'?`step="${step}"`:''} value="${esc(value??'')}" ${optional?'':'required'} ${path==='garbage.kg_per_pickup'?'placeholder="Not supplied"':''}></label>`;
}

function truckCapacityTable(){
 function entry(path,label,required){
  const value=path.split('.').reduce((o,k)=>o?.[k],routeSettings);
  return `<input type="number" name="${path}" min="1" max="10000" step="1" aria-label="${esc(label)}" value="${esc(value??'')}" ${required?'required':''}>`;
 }
 const rows=routeStreams.flatMap(stream=>['ASL','RL'].map(kind=>{
  const title=streamName(stream)+' '+kind, base=stream+'.daily_capacity.'+kind;
  return `<tr><th scope="row">${title}</th>
   <td>${entry(base+'.preferred_min',title+' preferred daily minimum',false)}</td>
   <td>${entry(base+'.maximum',title+' daily maximum',stream!=='organics')}</td>
   <td>${entry(stream+'.truck_load_limits.'+kind,title+' pickups per load',false)}</td></tr>`;
 }));
 return `<fieldset class="route-capacity-table"><legend>Daily and per-load truck capacity</legend>
  <table><thead><tr><th>Stream and truck</th><th>Preferred daily minimum</th><th>Daily maximum</th><th>Pickups per load</th></tr></thead><tbody>${rows.join('')}</tbody></table>
  <div class="routing-fields">${field('workload_target.ASL','ASL target addresses passed per truck')}${field('workload_target.RL','RL target addresses passed per truck')}</div>
  <p data-workload-help></p>
  <p>Daily capacity counts every address passed. Load capacity counts carts picked up between dumps. The solver enforces both maxima and favours the preferred daily minimum where possible. Blank garbage and recycling load fields use their stream maximum.</p>
 </fieldset>`;
}
function truckLoadFields(stream){
 const name=stream==='garbage'?'Garbage':'Recycling';
 return `<fieldset><legend>${name} shared load settings</legend>
  <div class="routing-fields">
   ${field(stream+'.capacity_low','Preferred minimum · pickups')}
   ${field(stream+'.capacity','Preferred target · pickups')}
   ${field(stream+'.capacity_high','Normal maximum · pickups')}
   ${field(stream+'.capacity_tolerance_percent','Tolerance above normal (%)','number','any')}
  </div>
  <p data-load-ceiling="${stream}"></p>
  <p data-truck-limits="${stream}"></p>
 </fieldset>`;
}

function updateParameterHelp(form){
 const input=name=>form.elements.namedItem(name);
 for(const stream of ['garbage','recycling']){
  const normal=input(stream+'.capacity_high').valueAsNumber;
  const tolerance=input(stream+'.capacity_tolerance_percent').valueAsNumber;
  const extra=Math.floor(normal*tolerance/100+1e-9);
  const ceiling=normal+extra;
  const valid=Number.isFinite(ceiling)&&normal>0&&tolerance>=0;
  const ceilingText=form.querySelector(`[data-load-ceiling="${stream}"]`);
  ceilingText.textContent=valid?`${fmt(normal)} normal + ${fmt(extra)} tolerance = ${fmt(ceiling)} pickups per load when a truck limit is blank.`:'Enter the normal maximum and tolerance to see the load limit.';
  const kg=input('garbage.kg_per_pickup').valueAsNumber;
  const tonnes=input('garbage.payload_tonnes').valueAsNumber;
  const weightLimit=stream==='garbage'&&kg>0&&tonnes>0?Math.floor(tonnes*1000/kg):Infinity;
  const inherited=Math.min(ceiling,weightLimit);
  const effective=['ASL','RL'].map(kind=>{
   const limit=input(stream+'.truck_load_limits.'+kind);
   limit.min=1;
   const truckCeiling=stream==='garbage'&&kind==='RL'?710:ceiling;
   if(valid)limit.max=String(truckCeiling);else limit.removeAttribute('max');
   limit.placeholder=valid?String(inherited):'';
   const value=limit.value===''?ceiling:Math.min(truckCeiling,limit.valueAsNumber);
   return `${kind} ${fmt(Math.min(weightLimit,value))}`;
  });
  form.querySelector(`[data-truck-limits="${stream}"]`).textContent=valid?`${effective.join(' · ')} pickups per load${stream==='garbage'?'. RL garbage allows up to 710.':'.'}`:'';
 }
 const bands=['ASL','RL'].map(kind=>{
  const target=input('workload_target.'+kind).valueAsNumber;
  const band=Math.max(1,Math.round(target*(kind==='ASL'?.03:.02)/10)*10);
  return Number.isFinite(target)?kind+' above '+fmt(target+band):null;
 }).filter(Boolean);
 form.querySelector('[data-workload-help]').textContent=bands.length?'With productive routes, the workload penalty rises gently above target, then steeply for '+bands.join(' and ')+'. Daily maxima apply to all addresses passed.':'Enter a target for each truck type.';
 const pace=input('garbage.active_collection_pickups_per_minute').valueAsNumber;
 const enabled=input('garbage.use_observed_collection_pace').checked;
 const paceText=form.querySelector('[data-pace-help]');
 paceText.textContent=enabled&&pace>0?`At ${pace} pickups/min, garbage collection averages at least ${(60/pace).toFixed(1)} seconds per pickup at full set-out, including the stop and local driving. The planner adds only the shortfall.`:'Garbage collection uses stationary time and measured local driving while the pace check is off or unset.';
}
function fillRouteForm(){
 $('routing-day-label').textContent=(current?.day?current.day+' / ':'')+'OPERATING PARAMETERS';
 const fields=$('routing-form-fields');
 fields.innerHTML=`${truckCapacityTable()}${truckLoadFields('garbage')}${truckLoadFields('recycling')}
 <fieldset><legend>Dump visits and payload</legend><div class="routing-fields">${field('minimum_dump_fill_percent','Minimum planned dump fill (%)')}${field('garbage.payload_tonnes','Garbage payload · tonnes','number','.1')}${field('garbage.kg_per_pickup','Garbage kg per pickup · optional','number','.1')}</div><p>Plan two garbage loads and one recycling load per truck at 90% set-out. The preferred minimum and target guide the dump point when choices score equally. Each dump aims for the selected percentage of the truck’s normal maximum. Supplying kg per pickup also limits garbage loads by weight.</p></fieldset>
 <fieldset><legend>Pickup time and pace</legend><div class="routing-fields">
  ${field('garbage.pickup_seconds','Garbage stopped · seconds per pickup','number','.5')}
  ${field('recycling.pickup_seconds','Recycling stopped · seconds per pickup','number','.5')}
  ${field('garbage.active_collection_pickups_per_minute','Garbage pickups/min including local driving','number','.05')}
  <label class="routing-pace-check"><input name="garbage.use_observed_collection_pace" type="checkbox" ${routeSettings.garbage.use_observed_collection_pace?'checked':''}>Apply observed garbage pace</label>
 </div><p data-pace-help></p><p>Recycling uses its stopped time plus measured local driving. At 90% set-out both streams pass every address and save the stopped time for the 10% without a cart.</p></fieldset>
 <fieldset><legend>Working day</legend><label class="routing-field">Territory priority<select name="territory_policy"><option value="productive_blocks" ${routeSettings.territory_policy==='productive_blocks'?'selected':''}>Productive routes with protected blocks</option><option value="whole_sections" ${routeSettings.territory_policy==='whole_sections'?'selected':''}>Keep communities and blocks together</option><option value="return_window" ${routeSettings.territory_policy==='return_window'?'selected':''}>Prioritize the yard-return window</option></select></label><div class="routing-fields">${field('crew_start','Crew start','time')}${field('pretrip_minutes','Pretrip / FLHA · minutes')}${field('minimum_paid_hours','Minimum paid hours','number','.25')}${field('preferred_paid_hours','Overtime starts after paid hours','number','.25')}${field('earliest_return','Earliest acceptable return','time')}${field('preferred_return','Preferred return from','time')}${field('latest_return','Latest yard return','time')}${field('break_minutes','Total breaks · minutes')}</div><p>Productive routing favours fewer trucks, balanced workloads and nearby blocks. A split needs a mapped boundary. The return clock uses 90% set-out and includes each disposal trip.</p></fieldset>
 <fieldset><legend>Depots & mapped access</legend><div data-facility-group="depots"></div><p>Choose one depot or let trucks use multiple selected depots. Each truck departs from and returns to the same depot.</p></fieldset>
 <fieldset><legend>Road time & calculation</legend><div class="routing-fields">${field('active_speed_factor','Active driving factor','number','.001')}${field('general_speed_factor','Other driving factor','number','.001')}${field('reversal_seconds','Confirmed reversal · seconds')}${field('search_seconds_per_section','Section search budget · seconds')}${field('fleet_search_seconds','Fleet solver budget · seconds')}${field('local_solver_workers','Section and truck-plan processes (1 to 4)')}${field('fleet_solver_workers','Fleet search threads (1 to 3)')}${field('section_order_limit','Orders to keep per section (2 to 8)')}${field('connection_refinement_limit','Extra entry/exit searches (0 to 4)')}${field('table_locations','Max locations per road-time request')}</div><p>Speed factors multiply mapped speed. A smaller factor gives a longer drive. The reversal allowance applies to a confirmed turnback.</p><p>Section processes compare pickup orders and entry or exit points. Fleet search threads choose trucks for the whole stream. The budgets limit each search stage. Road requests can use smaller batches.</p></fieldset>
 <details><summary>Receiving facilities and additional parameters</summary><div class="routing-form-grid">${routeStreams.map(s=>`<fieldset><legend>${streamName(s)} receiving facilities</legend>${s==='organics'?`<div class="routing-fields">${field('organics.pickup_seconds','Seconds stopped per pickup','number','any')}${field('organics.planned_loads','Planned loads per truck day')}</div><p>Enter these and a receiver when you plan organics for the current address list.</p>`:''}<div data-facility-group="${s}_receivers"></div><p>With multiple receivers selected, each truck's complete-day alternatives are costed before the whole fleet is assigned. Each truck uses one receiver for all its loads.</p></fieldset>`).join('')}<fieldset><legend>Other time allowances</legend><div class="routing-fields">${field('unpaid_lunch_minutes','Extra unpaid lunch · minutes')}${field('posttrip_minutes','Posttrip · minutes')}${field('fueling_minutes','Fueling · minutes')}${field('reversal_sensitivity_seconds','Reversal sensitivity · seconds')}</div><p>The supplied scenario uses zero extra lunch, posttrip and fueling time.</p></fieldset><fieldset><legend>Fleet comparison only</legend><p>${fmt(routeSettings.garbage_trucks_comparison)} garbage / ${fmt(routeSettings.recycling_trucks_comparison)} recycling; reported fleet ${fmt(routeSettings.available_trucks_comparison)}.</p><p>The solver calculates the truck count. These comparisons do not set a truck quota, limit or objective.</p></fieldset><fieldset><legend>Pickup sensitivity</legend><div class="routing-fields">${field('garbage.pickup_seconds_low','Garbage fast pickup · seconds','number','.5')}${field('garbage.pickup_seconds_high','Garbage slow pickup · seconds','number','.5')}${field('garbage.observed_pickups_per_minute_low','Garbage pace minimum / minute','number','.1')}${field('garbage.observed_pickups_per_minute_high','Garbage pace maximum / minute','number','.1')}${field('recycling.pickup_seconds_low','Recycling fast pickup - seconds','number','.5')}${field('recycling.pickup_seconds_high','Recycling slow pickup - seconds','number','.5')}</div><p>These low and high values are comparison scenarios. The route clock uses the stopped time and active pace set above.</p></fieldset></div></details>`;
 for(const [name,min,max] of [['local_solver_workers',1,4],['fleet_solver_workers',1,3],['section_order_limit',2,8],['connection_refinement_limit',0,4]]){const input=fields.querySelector(`input[name="${name}"]`);input.min=min;input.max=max;}
 for(const [stream,maxNormal,maxTolerance] of [['garbage',650,0],['recycling',1350,2]]){
  for(const key of ['capacity_low','capacity','capacity_high']){const el=fields.querySelector(`input[name="${stream}.${key}"]`);el.min=1;el.max=maxNormal;}
  const tolerance=fields.querySelector(`input[name="${stream}.capacity_tolerance_percent"]`);tolerance.min=0;tolerance.max=maxTolerance;
 }
 fields.oninput=()=>updateParameterHelp($('routing-settings-form'));
 updateParameterHelp($('routing-settings-form'));
 routeFacilities=window.FacilityForm.mount(fields,routeSettings);
}
function chosenStreams(){return routeStreams.filter(s=>$('route-calculate-'+s).checked);}
function updateRouteRun(){
 const selected=chosenStreams();
 const missingType=current?.points?.some(p=>p.pickup_type!=='ASL'&&p.pickup_type!=='RL');
 $('route-run-button').textContent=selected.length>1?`Generate ${selected.length} stream plans →`:selected.length?`Generate ${selected[0]} routes →`:'Select a collection stream';
 if(missingType)$('route-run-button').textContent='Upload ASL / RL addresses to generate routes';
 $('route-run-button').disabled=missingType||!selected.length||!current||current.status==='FAILED'||!!routeJob||jobActive;
 for(const s of routeStreams)$('route-calculate-'+s).disabled=!!routeJob||jobActive;
}
function restoreStreamChoice(){for(const s of routeStreams)$('route-calculate-'+s).checked=(routeSettings?.streams||['garbage','recycling']).includes(s);updateRouteRun();}
for(const s of routeStreams)$('route-calculate-'+s).onchange=()=>{if(routeSettings)routeSettings.streams=chosenStreams();updateRouteRun();};
function paramsSummary(){if(!routeSettings)return;$('routing-params-summary').textContent=`${routeSettings.territory_policy==='productive_blocks'?'Productive routes':routeSettings.territory_policy==='whole_sections'?'Whole sections':'Return window first'} · ${routeSettings.crew_start} start · ${routeSettings.preferred_return} target (${routeSettings.earliest_return}–${routeSettings.latest_return}) · 90% set-out · ${routeSettings.break_minutes}m breaks`;}
function showReturnWindowNotice(result){
 const messages=[];
 const window=result?.return_window;
 const community=result?.settings?.territory_policy==='whole_sections';
 const productive=result?.settings?.territory_policy==='productive_blocks';
 const failed=window?.met===false&&!community&&!productive;
 const day=dayName();
 $('workspace-title').textContent=failed?`${day||'Truck'} return-window review.`:`${day?day+' truck':'Truck'} routes.`;
 if(result){
  if(result.pending_pickups?.length)messages.push('Pending pickup access · '+result.pending_pickups.map(p=>p.Address+' ('+p.PickupType+')').join(', ')+'. These addresses are excluded from truck schedules.');
  if(community && window?.met===false)messages.push(`Community routes have returns outside the ${window.earliest}–${window.latest} target.`);
  if(productive && window?.met===false)messages.push('Some trucks return outside the requested window. Times include actual planned work.');
  if(failed)messages.push(`No complete plan found within the required ${window.earliest}–${window.latest} yard-return window.`);
  for(const [stream,counts] of Object.entries(window?.streams||{})){
   const {early,late,unverified}=counts;
   const exceptions=[];
   if(early)exceptions.push(`${early} before ${window.earliest}`);
   if(late)exceptions.push(`${late} after ${window.latest}`);
   if(unverified)exceptions.push(`${unverified} unverified`);
   if(exceptions.length)messages.push(`${stream.charAt(0).toUpperCase()+stream.slice(1)} truck returns · ${exceptions.join(' and ')}.`);
  }
  if(result.requires_recalculation)messages.push('This calculation used an earlier solver version.');
 }
 notice(messages.join(' '),messages.length>0);
}
function routeDownload(result,kind){
 return '/api/routing/download?key='+result.key+'&kind='+kind+(result.return_window?.met===false?'&review=1':'');
}
function routeMode(value){
 document.querySelector('.map-legend span').innerHTML='<i class="legend-area"></i> '+(value?'Truck work area':'Planning area');
 routingMode=value;$('workspace').classList.toggle('routing-mode',value);$('sections-view').setAttribute('aria-pressed',String(!value));$('routes-view').setAttribute('aria-pressed',String(value));
 toolbar.hidden=!value;stats.hidden=!value||expandedMap;review.hidden=!value||!routeResult||expandedMap;
 $('summary-stats').hidden=value||expandedMap;$('area-explorer').hidden=value||expandedMap;explorer.hidden=!value||expandedMap;
 $('export-button').hidden=value;$('settings-button').hidden=value;
 if(value){selected=null;map.closePopup();setSetupVisible(false);showReturnWindowNotice(routeResult);$('workspace-subtitle').textContent='Clean adjacent work areas · separate plans for each selected stream';}
 else{clearRouteLayers();if(workAreaLayer)map.removeLayer(workAreaLayer);workAreaLayer=null;routePointIds=null;if(current)showResult(current,false);else{$('workspace-title').textContent=`${dayName()?dayName()+' service':'Service'} areas.`;$('workspace-subtitle').textContent='Natural boundaries first · Load your addresses to begin.';}}
 updateRouteRun();
 if(value&&current?.status==='FAILED')notice(partitionProblem(current),true);
 if(value&&routeResult)renderRoutes();map.invalidateSize({pan:false});
}
function clearRouteLayers(){for(const layer of [routeLayer,routeSites,routeArrows])if(layer)map.removeLayer(layer);routeLayer=routeSites=routeArrows=null;}
function matchingRouteResult(result){return !!current&&result.partition_hash===current.partition_hash&&(result.day||'MONDAY')===current.day;}
function clearRoutingResult(){
 routeResult=null;routeSelected=null;routePointIds=null;routeDetails.clear();clearRouteLayers();
 if(workAreaLayer)map.removeLayer(workAreaLayer);workAreaLayer=null;
 $('route-export').hidden=true;$('route-export').removeAttribute('href');htmlLink.hidden=true;htmlLink.removeAttribute('href');review.hidden=true;review.replaceChildren();$('route-selected-detail').hidden=true;$('route-selected-detail').replaceChildren();
 for(const stream of routeStreams){$('route-'+stream+'-trucks').textContent='—';$('route-'+stream+'-detail').textContent='Calculate for these service areas';}
 $('route-total-trucks').textContent='—';$('route-fleet-detail').textContent='Truck count to calculate';
 $('route-count-label').textContent='TRUCKS IN THIS PLAN';
 $('route-coverage').textContent='—';$('route-coverage-detail').textContent='Generate routes after partitioning';
 $('route-list').innerHTML='<div class="route-empty">Create service areas, then generate routes for this collection day.</div>';
 updateRouteRun();
}
function showRouteResult(result){
 if(!matchingRouteResult(result))return;
 routeResult=result;routeSelected=null;routeDetails.clear();if(!routeSettings)routeSettings=structuredClone(result.settings);paramsSummary();
 if(!result.streams[routeStream])routeStream=Object.keys(result.streams)[0];
 for(const s of routeStreams){const x=result.streams[s];$('route-stream-'+s).disabled=!x;$('route-'+s+'-trucks').textContent=x?fmt(x.trucks):'—';$('route-'+s+'-detail').textContent=x?`${x.trucks_by_equipment?`${fmt(x.trucks_by_equipment.ASL||0)} ASL · ${fmt(x.trucks_by_equipment.RL||0)} RL · `:''}${fmt(Math.round(x.pickups/x.trucks))} addresses/truck${x.comparison_trucks?` | comparison ${x.comparison_trucks} trucks`:''} | ${x.paid_hours.toFixed(1)} worker hours · ${x.overtime_hours.toFixed(1)}h overtime`:'Not calculated in this run';}
 $('route-total-trucks').textContent=fmt(result.total_trucks);$('route-fleet-detail').textContent=`${fmt(result.settings.available_trucks_comparison)} available for comparison`;
 const coverage=Object.values(result.validation).every(v=>v.exactly_once);$('route-coverage').textContent=coverage?'100%':'Incomplete';$('route-coverage-detail').textContent=`${fmt(Object.values(result.streams)[0].pickups)} addresses · ${Object.keys(result.streams).join(' + ')}`;
 const lowLoads=result.routes.flatMap(r=>r.loads).filter(l=>l.minimum_fill_met===false).length;
 const early=result.routes.filter(r=>r.early_seconds>0).length;const late=result.routes.filter(r=>r.late_seconds>0).length,ot=result.routes.filter(r=>r.overtime_seconds>0).length; $('route-fleet-detail').textContent=(late||early?'Outside yard target · ':'')+`${fmt(result.settings.available_trucks_comparison)} available for comparison`;
 if(routingMode)showReturnWindowNotice(result);
 review.innerHTML=`<summary>${lowLoads?`${lowLoads} dump visits below the minimum fill | `:""}${early?`${early} trucks return before ${esc(result.settings.earliest_return)} - unresolved | `:''}${late?`${late} trucks exceed the latest return · `:''}${ot?`${ot} trucks need overtime`:'All trucks within the preferred day'} · Planning assumptions & checks</summary><p>${result.settings.territory_policy==='productive_blocks'?'The solver balances the number of trucks, addresses passed, return times and the distance between collection blocks.':result.settings.territory_policy==='whole_sections'?'The solver keeps equipment sections and local frontages together, then compares community coverage, distance between pickups and truck count.':'The solver seeks a fleet within the selected yard-return window.'} ${fmt(result.access_review_count??result.access_reviews.length)} access records have mapped-road issues. Property-to-curb positions are inferred.</p><p>Garbage mass: ${result.settings.garbage.kg_per_pickup?'count and supplied mass checked':'9-tonne limit recorded; kg per pickup not supplied'}.</p>${Object.entries(result.access_summary).map(([k,v])=>`<p>${esc(k.replaceAll('_',' '))}: ${fmt(v)}</p>`).join('')}<p>Overtime-first comparisons: ${Object.keys(result.streams).map(s=>{const x=result.streams[s].search.overtime_first_comparison;return `${s} ${x.trucks} trucks / ${x.overtime_minutes} min overtime`}).join(' · ')}.</p>`;
 const reviewOnly=result.return_window?.met===false&&!['productive_blocks','whole_sections'].includes(result.settings.territory_policy);
 $('route-count-label').textContent=reviewOnly?'TRUCKS IN REVIEW':'TRUCKS IN THIS PLAN';
 $('route-export').textContent=reviewOnly?'Download review package':'↓ Routing package';
 htmlLink.textContent=reviewOnly?'Return-window review map':'Truck review HTML';
 $('route-export').href=routeDownload(result,'package');$('route-export').hidden=false;htmlLink.hidden=false;htmlLink.href=routeDownload(result,'maps');
 if(routingMode){renderRoutes();review.hidden=expandedMap;}
}
function renderRoutes(){
 if(!routeResult)return;
 const routes=routeResult.routes.filter(r=>r.stream===routeStream),container=$('route-list');container.replaceChildren();
 for(const [i,r] of routes.entries()){const button=document.createElement('button');button.className='route-card'+(routeSelected===r.id?' active':'');button.dataset.route=r.id;
  button.innerHTML=`<strong><span style="color:${routePalette[i%routePalette.length]}">${esc(r.id)} · ${esc(r.equipment)}</span><span>${fmt(r.pickups)} addresses</span></strong><small>${esc(r.sections.join(' · '))}</small><small>${r.load_count} ${r.load_count===1?"load":"loads"} · ${duration(r.paid_seconds)} · return ${esc(r.return)}</small>${r.early_seconds?`<small class="late">Before earliest return - ${minutes(r.early_seconds)} min underfilled</small>`:''}${r.overtime_seconds?`<small class="${r.late_seconds?'late':'ot'}">${minutes(r.overtime_seconds)} min overtime${r.late_seconds?' · late return':''}</small>`:''}`;button.onclick=()=>selectRoute(r.id,true);container.appendChild(button);
 }
 for(const s of routeStreams)$('route-stream-'+s).setAttribute('aria-pressed',String(routeStream===s));
 const owner=new Map(routes.flatMap((r,i)=>r.sections.map(s=>[s,{id:r.id,colour:routePalette[i%routePalette.length]}])));
 if(areaLayer)map.removeLayer(areaLayer);
 if(workAreaLayer)map.removeLayer(workAreaLayer);
 workAreaLayer=L.geoJSON(routeResult.work_areas||current.areas,{pane:'areas',renderer:areaRenderer,bubblingMouseEvents:false,
  style:f=>{const o=owner.get(f.id),color=f.properties.shared_equipment_extent&&!routeSelected?'#758383':o?.colour||'#81918a';return {color,fillColor:color,fillOpacity:f.properties.frontage_adjusted ? .04 : routeSelected?(o?.id===routeSelected ? .23 : .035):.17,weight:routeSelected&&o?.id===routeSelected?2.5:1.2};},
  onEachFeature:(f,layer)=>layer.on('click',event=>{L.DomEvent.stopPropagation(event);openWorkArea(f,event.latlng);})}).addTo(map);
 routePointIds=routeSelected&&routeDetails.has(routeSelected)?new Set(routeDetails.get(routeSelected).stops.map(s=>s.AddressId)):null;
 drawPoints();
}
async function openWorkArea(feature,latlng){
 const key=routeResult?.key;
 if(feature.properties.shared_equipment_extent){
  const ids=new Set(routeResult.work_areas.features.filter(f=>f.properties.parent_section===feature.properties.parent_section&&
   (f.geometry.type==='Polygon'?[f.geometry.coordinates]:f.geometry.coordinates).some(p=>insideRing(latlng.lng,latlng.lat,p[0])&&!p.slice(1).some(h=>insideRing(latlng.lng,latlng.lat,h)))).map(f=>f.id));
  const eligible=routeResult.routes.filter(r=>r.stream===routeStream&&r.sections.some(s=>ids.has(s)));
  if(eligible.length>1){
   const panel=document.createElement('div'),title=document.createElement('b');title.textContent='Trucks serving this planning area';panel.append(title);
   for(const r of eligible){const button=document.createElement('button');button.type='button';button.className='text-button';button.textContent=r.id+' · '+r.equipment;button.onclick=()=>{map.closePopup();selectRoute(r.id,false);};panel.append(document.createElement('br'),button);}
   L.popup().setLatLng(latlng).setContent(panel).openOn(map);return;
  }
 }
 const route=routeResult?.routes.find(r=>r.stream===routeStream&&r.sections.includes(feature.id));
 if(!route)return;
 await selectRoute(route.id,false);
 if(routeResult?.key!==key||!routingMode)return;
 const p=feature.properties;
 const unresolved=(routeDetails.get(route.id)?.stops||[]).filter(s=>s.WorkArea===feature.id&&pickupAccess(s).unresolved).length;
 L.popup({maxWidth:300}).setLatLng(latlng).setContent(`<div class="popup-title">${esc(feature.id)} · Truck work area</div><div class="popup-record"><b>${esc(p.name)}</b><div class="popup-count">${fmt(p.addresses)} addresses</div><small>${esc(route.id)} · ${esc(route.equipment)}</small>${unresolved?`<small>${fmt(unresolved)} pickups have unresolved road access</small>`:''}${p.shared_equipment_extent?`<small>Both truck types have addresses in this planning section.</small>`:''}${p.parent_section?`<small>Planning section ${esc(p.parent_section)} ${p.routing_boundary?'· '+esc(p.routing_boundary):''}</small>`:''}</div>`).openOn(map);
}
async function selectRoute(id,fit=false){
 if(!routeResult)return;
 const key=routeResult.key;
 try{
  routeSelected=id;renderRoutes();let r=routeDetails.get(id);
  if(!r){r=await api('/api/routing/route?key='+key+'&id='+encodeURIComponent(id));if(routeResult?.key!==key)return;routeDetails.set(id,r);}
  if(routeSelected!==id||!routingMode)return;
  clearRouteLayers();const all=routeResult.routes.filter(x=>x.stream===routeStream),colour=routePalette[Math.max(0,all.findIndex(x=>x.id===id))%routePalette.length];
  routeLayer=L.geoJSON(r.geometry,{pane:'routing',renderer:routeRenderer,style:f=>({color:colour,weight:f.properties.kind==='collection_drive'?3.2:2,opacity:.85,dashArray:f.properties.kind==='collection_drive'?null:'6 5'}),onEachFeature:(f,layer)=>layer.bindPopup(`<strong>${esc(id)} · Load ${f.properties.load}</strong><br>${esc(f.properties.kind.replaceAll('_',' '))}`)}).addTo(map);
  routeSites=L.layerGroup().addTo(map);for(const [key,site] of Object.entries(r.facility_sites||routeResult.sites)){if(key!=='yard'&&key!==routeStream)continue;L.marker([site.coordinate[1],site.coordinate[0]],{icon:L.divIcon({className:'site-dot',html:key==='yard'?'Y':'RF',iconSize:[23,23]})}).addTo(routeSites).bindPopup(`<strong>${esc(site.name)}</strong><br>${esc(site.address)}`);}
  routeArrows=L.layerGroup().addTo(map);const features=r.geometry.features.filter(f=>f.properties.kind==='collection_drive');const step=Math.max(1,Math.ceil(features.length/65));
  for(let i=0;i<features.length;i+=step){const c=features[i].geometry.coordinates;if(c.length<2)continue;let best=-1,dx=0,dy=0,n=0;for(let j=0;j<c.length-1;j++){const x=(c[j+1][0]-c[j][0])*Math.cos(c[j][1]*Math.PI/180),y=-(c[j+1][1]-c[j][1]);if(x*x+y*y>best){best=x*x+y*y;dx=x;dy=y;n=j;}}if(best<1e-16)continue;const deg=Math.atan2(dy,dx)*180/Math.PI;L.marker([c[n][1],c[n][0]],{interactive:false,icon:L.divIcon({className:'route-arrow',html:`<span style="display:block;color:${colour};transform:rotate(${deg}deg)">➜</span>`,iconSize:[18,18]})}).addTo(routeArrows);}
  const detail=$('route-selected-detail');detail.hidden=false;detail.innerHTML=`<button id="route-clear" class="text-button">← All ${esc(routeStream)} trucks</button><h3>${esc(id)} · ${esc(r.equipment)}</h3><div class="mini-grid"><span>Addresses passed<b>${fmt(r.pickups)}</b></span><span>Return to yard<b>${esc(r.return)}</b></span><span>Paid time<b>${duration(r.paid_seconds)}</b></span><span>Distance<b>${r.km.toFixed(1)} km</b></span></div>${Number.isFinite(r.collection_span_km)?`<p><b>Pickup span · ${r.collection_span_km.toFixed(2)} km</b> between the two farthest assigned homes.</p>`:''}<p>${esc(r.sections.join(' → '))}</p><table><thead><tr><th>Load</th><th>Expected lifts</th><th>Fill</th><th>Unload by</th></tr></thead><tbody>${r.loads.map(l=>`<tr><td>${l.load}</td><td>${fmt(l.pickups)} / ${fmt(l.capacity)}</td><td>${l.fill_percent??Math.round(100*l.pickups/l.capacity)}%${l.minimum_fill_met===false?" - below target":""}</td><td>${esc(l.unloaded)}</td></tr>`).join('')}</tbody></table><details><summary>Time breakdown & sequence</summary><p>Pickup ${duration(r.pickup_seconds)} · active driving ${duration(r.collection_drive_seconds)} · other driving ${duration(r.deadhead_seconds)} · unloading ${duration(r.unload_seconds)} · breaks ${minutes(r.break_seconds)}m.</p><p>Active pace ${r.active_pickups_per_minute.toFixed(2)} pickups/minute. ${r.reversals} mapped reversals; +${minutes(r.sensitivity_60s_extra_seconds)}m at the conservative reversal setting.</p><p>${r.stops.slice(0,6).map(s=>`${s.Sequence}. ${esc(s.Address)}`).join('<br>')}<br>… ${fmt(r.stops.length)} pickups in the export.</p><a href="${routeDownload(routeResult,'pickups')}">${routeResult.return_window?.met===false?'Download review pickup order':'Download full pickup order'} · CSV</a></details>`;
  if(r.setout_100){const full=r.setout_100;detail.querySelector('.mini-grid').insertAdjacentHTML('afterend',`<p><b>90% set-out</b> ${duration(r.elapsed_seconds)} · ${fmt(r.addresses_passed)} addresses passed · ${fmt(Math.round(r.expected_pickups))} expected pickups<br><b>100% set-out</b> ${full.elapsed_seconds==null?'Capacity review':duration(full.elapsed_seconds)+' · return '+esc(full.return)+' · '+full.loads+' load(s)'}${full.dump_positions_changed?' · dump plan changed':''}<br>${r.daily_capacity?`Daily capacity · ${r.daily_capacity.preferred_min?fmt(r.daily_capacity.preferred_min)+' preferred minimum · ':''}${fmt(r.daily_capacity.maximum)} addresses maximum`:r.ten_hour_address_benchmark?`10-hour ${esc(r.equipment)} benchmark · ${fmt(r.ten_hour_address_benchmark)} addresses passed`:''}</p>`);}
  if(Object.keys(r.pace_sensitivity||{}).length)detail.querySelector('details').insertAdjacentHTML('beforeend',`<p>Observed-pace allowance: ${duration(r.collection_allowance_seconds||0)}. This is only the difference above pickup plus modeled local driving.</p><p>Same-order pace sensitivity: ${Object.entries(r.pace_sensitivity||{}).map(([pace,v])=>`${pace} pickups/min: ${v.paid_hours.toFixed(2)} paid hours`).join(' / ')}.</p>`);
  if(r.depot_name)detail.insertAdjacentHTML('afterbegin',`<p>Depot: ${esc(r.depot_name)}<br>Receiver: ${esc(r.receiver_name)}</p>`);
  detail.insertAdjacentHTML('beforeend','<button id="route-full-trip" class="text-button">Show yard, receiver and full trip</button>');$('route-full-trip').onclick=()=>{if(routeLayer?.getBounds().isValid())map.fitBounds(routeLayer.getBounds(),{padding:[35,35],animate:false});};
  if(Object.keys(r.pickup_time_sensitivity||{}).length)detail.querySelector('details').insertAdjacentHTML('beforeend',`<p>Recycling pickup sensitivity, same roads and loads: ${Object.entries(r.pickup_time_sensitivity).map(([seconds,v])=>`${seconds}s: ${v.paid_hours.toFixed(2)} paid hours`).join(' / ')}.</p>`);
  $('route-clear').onclick=()=>{routeSelected=null;detail.hidden=true;clearRouteLayers();renderRoutes();};
  routePointIds=new Set(r.stops.map(s=>s.AddressId));drawPoints();if(fit&&r.stops.length)map.fitBounds(L.latLngBounds(r.stops.map(s=>[s.Latitude,s.Longitude])),{padding:[35,35],animate:false,maxZoom:16});
 }catch(error){notice(error.message,true);}
}
async function pollRoute(id){
 try{const job=await api('/api/job?id='+encodeURIComponent(id));$('route-progress-text').textContent=job.message+` · ${Math.round((job.elapsed_seconds||0)/60)}m`;$('route-progress-bar').value=job.progress;
  if(job.state==='done'){routeJob=null;jobBox.hidden=true;showRouteResult(await api('/api/routing/result?key='+job.result));busyInput(false);updateRouteRun();}
  else if(['error','cancelled'].includes(job.state)){routeJob=null;jobBox.hidden=true;busyInput(false);updateRouteRun();notice(job.message,job.state==='error');}
  else routeTimer=setTimeout(()=>pollRoute(id),1500);
 }catch(error){$('route-progress-text').textContent='Progress connection stopped. Reload to reconnect. '+error.message;}
}
async function initialiseRouting(){
 if(routingInitialising)return;routingInitialising=true;
 try{const data=await api('/api/routing/settings'+(current?.day?'?day='+encodeURIComponent(current.day):''));routeSettings=data.settings;restoreStreamChoice();paramsSummary();
  const latest=data.latest||data.current;
  if(latest){const result=await api('/api/routing/result?key='+latest.key);showRouteResult(result);}
  if(session&&!routingSessionRestored){routingSessionRestored=true;if(session.active_kind==='routing'){routeJob=session.active;routeMode(true);jobBox.hidden=false;busyInput(true);pollRoute(routeJob);}}
 }catch(error){$('routing-params-summary').textContent=error.message;}finally{routingInitialising=false;}
}
$('sections-view').onclick=()=>routeMode(false);$('routes-view').onclick=()=>routeMode(true);
$('route-settings-button').onclick=async()=>{if(!routeSettings)await initialiseRouting();if(!routeSettings)return;fillRouteForm();$('routing-form-error').hidden=true;dialog.showModal();};$('close-routing-settings').onclick=()=>dialog.close();
$('routing-settings-form').onsubmit=async event=>{event.preventDefault();const next=structuredClone(routeSettings);for(const input of event.target.querySelectorAll('input[name],select[name="territory_policy"]')){if(input.closest('[data-facility-group]'))continue;const parts=input.name.split('.');let target=next;for(const p of parts.slice(0,-1))target=target[p];target[parts.at(-1)]=input.type==='checkbox'?input.checked:input.type==='number'?(input.value===''?null:Number(input.value)):input.value;}next.facility_options=routeFacilities.read();try{const saved=await api('/api/routing/settings',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({settings:next})});routeSettings=saved.settings;paramsSummary();dialog.close();if(routeResult)notice('Parameters saved. Generate your selected routes to use them.');}catch(error){$('routing-form-error').hidden=false;$('routing-form-error').textContent=error.message;}};
$('route-run-button').onclick=async()=>{if(!current||routeJob||!chosenStreams().length)return;if(current.status==='FAILED'){notice(partitionProblem(current),true);return;}try{notice('');const response=await api('/api/routing/run',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({partition_key:current.key,settings:{...routeSettings,streams:chosenStreams()}})});routeJob=response.job_id;jobBox.hidden=false;busyInput(true);updateRouteRun();pollRoute(routeJob);}catch(error){notice(error.message,true);}};
$('route-cancel').onclick=async()=>{await api('/api/cancel',{method:'POST',body:'{}'});$('route-progress-text').textContent='Stopping at the next road or solve checkpoint…';};
for(const s of routeStreams)$('route-stream-'+s).onclick=()=>{routeStream=s;routeSelected=null;$('route-selected-detail').hidden=true;clearRouteLayers();renderRoutes();};
window.routingUI={isActive:()=>routingMode,jobActive:()=>!!routeJob,inputChanged:()=>{clearRoutingResult();routeMode(false);},openAt:latlng=>{const f=routeResult?.work_areas?.features.find(f=>{const polygons=f.geometry.type==='Polygon'?[f.geometry.coordinates]:f.geometry.coordinates;return polygons.some(rings=>insideRing(latlng.lng,latlng.lat,rings[0])&&!rings.slice(1).some(r=>insideRing(latlng.lng,latlng.lat,r)));});if(f)openWorkArea(f,latlng);},selectSection:id=>{const r=routeResult?.routes.find(r=>r.stream===routeStream&&r.sections.includes(id));if(r)selectRoute(r.id,false);},pointVisible:p=>!routingMode||!routeSelected||!!routePointIds?.has(p.id),
 pointDetails:records=>{if(!routingMode||!routeSelected)return '';const r=routeDetails.get(routeSelected);if(!r)return '';const ids=new Set(records.map(p=>p.id));return r.stops.filter(s=>ids.has(s.AddressId)).map(s=>`<div class="popup-record"><strong>${esc(s.Truck)} · Load ${s.Load} · Pickup ${fmt(s.Sequence)}</strong><small>${esc(pickupAccess(s).text)} · bearing ${s.TravelBearing}°</small></div>`).join('');},
 resized:()=>{if(routingMode){explorer.hidden=expandedMap;stats.hidden=expandedMap;review.hidden=expandedMap||!routeResult;$('summary-stats').hidden=true;$('area-explorer').hidden=true;}},
 partitionChanged:()=>{
  if(routeResult&&!matchingRouteResult(routeResult))clearRoutingResult();
  updateRouteRun();
 }};

// The partition initialisation owns session loading; no repeated map polling.
document.addEventListener('partition-ready',()=>{window.routingUI.partitionChanged();if(!routeSettings||!routeResult)initialiseRouting();});
if(session)initialiseRouting();
