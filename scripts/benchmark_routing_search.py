"""Offline frozen Monday candidate sample; never contacts OSRM or the live app."""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import statistics
import sys
from time import perf_counter

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from routing_app.optimizer import fleet_cover
from routing_app.saved import saved_library
from routing_app.load_sites import endpoint_key
from routing_app.settings import settings,load_limits


def freeze(cache,result,stream):
    library,groups,record=saved_library(result,cache)
    sections=sorted(library['sections']);owners={};counts={}
    for group in groups:
        previous=None;index=0
        for ident in group['members']:
            point=record[ident];key=endpoint_key(point)
            if key!=previous:index+=1;previous=key
            atom=group['id']+':p'+str(index)
            owners[atom]=group['section'];counts[atom]=counts.get(atom,0)+1
    config=settings(result['settings']);normal,capacity=load_limits(config,stream)
    pool={};sources=[]
    for path in sorted(cache.glob('routing-*.allocation.json')):
        saved=json.loads(path.read_text(encoding='utf-8'));chosen=saved.get('chosen',[])
        cover=Counter(s for c in chosen for s in c['sections'])
        if set(cover)!=set(sections) or any(n!=1 for n in cover.values()):continue
        source_used=False
        for candidate in chosen:
            plan=candidate['plan'];sequence=candidate['sequence']
            if plan.get('normal_capacity')!=normal or plan['capacity']!=capacity:continue
            if len(set(sequence))!=len(sequence) or any(a not in owners for a in sequence):continue
            expected={a for a,s in owners.items() if s in candidate['sections']}
            if set(sequence)!=expected:continue
            # Current plans store addresses passed and expected lifts separately.
            # Historical plans assume a lift at every address.
            if sum(load.get('addresses',load['pickups']) for load in plan['loads'])!=sum(counts[a] for a in sequence):continue
            key=json.dumps([candidate['sections'],sequence,plan],sort_keys=True)
            pool.setdefault(hashlib.sha256(key.encode()).hexdigest(),candidate)
            source_used=True
        if source_used:sources.append(path.name)
    if not pool:raise ValueError('No matching frozen Monday candidate sample was found.')
    candidates=list(pool.values())
    uncovered=set(sections)-{s for c in candidates for s in c['sections']}
    if uncovered:raise ValueError(f'Historical candidate sample does not cover {sorted(uncovered)}')
    return sections,candidates,sources


def objective(chosen,parents):
    scores={name:sum(c['plan'].get(name,0) for c in chosen) for name in (
        'load_count_shortfall','dump_fill_shortfall','daily_minimum_shortfall')}
    for name in ('late_seconds','early_seconds','preferred_return_shortfall_seconds'):
        scores[name]=sum(math.ceil(c['plan'].get(name,0)) for c in chosen)
    scores['overtime_seconds']=sum(round(c['plan'].get('overtime_seconds',0)) for c in chosen)
    scores.update(trucks=len(chosen),paid_seconds=sum(round(c['plan'].get('paid_seconds',c['plan']['seconds'])) for c in chosen),
        pocket_access=sum(c.get('pocket_affinity_regret',0) for c in chosen),
        fragmentation=sum(len({parents.get(s,s) for s in c['sections']}) for c in chosen)-len(set(parents.values())),
        weak_boundaries=sum(c.get('weak_boundary_separation_cost',0) for c in chosen))
    return scores


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    inputs=parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument('--cache',type=Path)
    inputs.add_argument('--fixture',type=Path,help='Complete measured fleet pool frozen before selection')
    parser.add_argument('--result')
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--stream',default='recycling',choices=['garbage','recycling'])
    parser.add_argument('--repetitions',type=int,default=2)
    args=parser.parse_args()
    if args.repetitions<1:parser.error('Use at least one repetition.')
    if args.fixture:
        record=json.loads(args.fixture.read_bytes())
        sections,candidates,parents=record['sections'],record['candidates'],record['parents']
        budget=record['budget'];stream=record.get('stream');sources=[args.fixture.name]
        scope='Worker-only comparison of one complete measured fleet candidate pool.'
    else:
        if not args.result:parser.error('--cache requires a saved --result.')
        result=json.loads((args.cache/f'routing-{args.result}.result.json').read_bytes())
        sections,candidates,sources=freeze(args.cache,result,args.stream)
        parents={f['id']:f['properties'].get('parent_section',f['id']) for f in result['work_areas']['features']}
        budget=result['settings']['fleet_search_seconds'];stream=args.stream
        scope='Worker-only comparison of a historical sample containing selected candidates.'
    fingerprint=hashlib.sha256(json.dumps(candidates,sort_keys=True).encode()).hexdigest()
    runs=[]
    for repetition in range(args.repetitions):
        for workers in ([1,2,3] if repetition%2==0 else [3,2,1]):
            metrics=[];begin=perf_counter()
            chosen,status=fleet_cover(sections,candidates,budget,
                parent_sections=parents,search_workers=workers,metrics=metrics)
            cover=Counter(s for c in chosen for s in c['sections'])
            assert set(cover)==set(sections) and all(n==1 for n in cover.values())
            run={'workers':workers,'repetition':repetition,'wall_seconds':round(perf_counter()-begin,6),
                'objective':objective(chosen,parents),'status':status,'phases':metrics,'exact_cover':True}
            runs.append(run)
            print(json.dumps({k:v for k,v in run.items() if k not in ['phases','status']}),flush=True)
    medians={str(w):statistics.median(r['wall_seconds'] for r in runs if r['workers']==w) for w in [1,2,3]}
    receipt={'source_result':args.result,'stream':stream,'sections':len(sections),
        'candidate_count':len(candidates),'source_allocations':sources,'candidate_sha256':fingerprint,
        'configured_fleet_budget_seconds':budget,
        'runs':runs,'median_wall_seconds':medians,'network_requests':0,
        'scope':scope,
        'same_objective_every_run':all(r['objective']==runs[0]['objective'] for r in runs)}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(receipt,indent=2),encoding='utf-8')
    print(json.dumps({'candidate_count':len(candidates),'medians':medians,'same_objectives':receipt['same_objective_every_run']}),flush=True)


if __name__=='__main__':main()
