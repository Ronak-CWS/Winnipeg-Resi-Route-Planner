"""Propose connected reassignments when a measured fleet exceeds its capacity floor."""
from math import ceil
from time import perf_counter
from collections import defaultdict


def connected_capacity_cover(graph, counts, maximum, seconds=4.0):
    """A bounded proposal for the measured fleet solver. Every member stays whole."""
    ids=sorted(graph)
    if len(ids)<2 or seconds<=0:return []
    names={s:i for i,s in enumerate(ids)}
    bits=[1<<i for i in range(len(ids))]
    weights=[counts[s] for s in ids]
    total=sum(weights)
    trucks=ceil(total/maximum)
    if trucks<1 or trucks>=len(ids) or max(weights)>maximum:return []
    minimum=total-(trucks-1)*maximum
    adjacency=[sum(bits[names[n]] for n in graph[s]) for s in ids]
    deadline=perf_counter()+seconds
    # Deduplicate by a bit mask. Enumerate by growing real adjacency so
    # isolated points and arbitrary cross-town combinations cannot be added.
    seen=set(bits)
    queue=[(b,weights[i],adjacency[i]) for i,b in enumerate(bits)]
    eligible=[]
    scanned=0
    while queue:
        mask,weight,neighbours=queue.pop()
        if weight>=minimum:eligible.append((mask,weight))
        scanned+=1
        if scanned%512==0 and (perf_counter()>deadline-seconds*.65 or len(seen)>100000):
            break
        frontier=neighbours&~mask
        while frontier:
            bit=frontier&-frontier
            frontier^=bit
            i=bit.bit_length()-1
            joined=mask|bit
            quantity=weight+weights[i]
            if quantity<=maximum and joined not in seen:
                seen.add(joined)
                queue.append((joined,quantity,neighbours|adjacency[i]))
    if not eligible:return []
    return _select_cover(ids,eligible,total,maximum,deadline)


def measured_capacity_covers(candidates,seconds=2.0):
    """Offer truck-count hints using only fully costed on-time or early truck days."""
    pools=defaultdict(list)
    for c in candidates:
        p=c['plan']
        if c.get('pickup_type') and p.get('addresses_passed'):
            pools[c['pickup_type']].append(c)
    plans=[]
    deadline=perf_counter()+seconds
    for ix,pool in enumerate(pools.values()):
        budget=(deadline-perf_counter())/(len(pools)-ix)
        if budget<=0:break
        end=perf_counter()+budget
        ids=sorted({s for c in pool for s in c['sections']})
        singles={c['sections'][0]:c['plan']['addresses_passed'] for c in pool if len(c['sections'])==1}
        if set(singles)!=set(ids):continue
        total=sum(singles.values())
        bits={s:1<<i for i,s in enumerate(ids)}
        options={sum(bits[s] for s in c['sections']):c['plan']['addresses_passed'] for c in pool
                 if not (c['plan']['late_seconds'] or c['plan'].get('load_count_shortfall'))}
        if not options:continue
        limit=max(options.values())
        minimum=total-(ceil(total/limit)-1)*limit
        eligible=[(group,n) for group,n in options.items() if n>=minimum]
        hint=_select_cover(ids,eligible,total,limit,end)
        if hint:plans.append(hint)
    return plans


def _select_cover(ids,eligible,total,maximum,deadline):
    bits=[1<<i for i in range(len(ids))]
    all_bits=(1<<len(ids))-1
    trucks=ceil(total/maximum)
    minimum=total-(trucks-1)*maximum
    ideal=total/trucks
    eligible.sort(key=lambda row:(abs(row[1]-ideal),row[0].bit_count(),row[0]))
    for margin in (.04,.09,1):
        # Try balanced days first. The final pass accepts the entire legal band.
        masks=[m for m,q in eligible if q>=max(minimum,ideal*(1-margin))]
        if not masks:continue
        # Each section stores its eligible candidates in a bitset. Choosing a
        # truck removes all overlapping candidates in one lookup per section.
        by_section=[0]*len(ids)
        for j,mask in enumerate(masks):
            rest=mask;choice=1<<j
            while rest:
                bit=rest&-rest;rest^=bit
                by_section[bit.bit_length()-1]|=choice
        if not all(by_section):continue
        stage_end=min(deadline,perf_counter()+max(0.,deadline-perf_counter())/(3 if margin==.04 else 2 if margin==.09 else 1))
        def search(uncovered, available, left):
            if not uncovered:return [] if left==0 else None
            if not left or perf_counter()>=stage_end:return None
            rest=uncovered;fewest=None;choices=0
            while rest:
                bit=rest&-rest;rest^=bit
                options=by_section[bit.bit_length()-1]&available
                size=options.bit_count()
                if not size:return None
                if fewest is None or size<fewest:fewest,choices=size,options
            while choices and perf_counter()<stage_end:
                choice=choices&-choices;choices^=choice
                mask=masks[choice.bit_length()-1]
                rest=mask;removed=0
                while rest:
                    bit=rest&-rest;rest^=bit
                    removed|=by_section[bit.bit_length()-1]
                tail=search(uncovered^mask,available&~removed,left-1)
                if tail is not None:return [mask,*tail]
            return None
        answer=search(all_bits,(1<<len(masks))-1,trucks)
        if answer is not None:
            return [frozenset(s for s,b in zip(ids,bits) if b&mask) for mask in answer]
        if perf_counter()>=deadline:break
    return []
