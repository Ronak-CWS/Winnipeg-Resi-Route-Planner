"""Finite connected road chains, with checked short endpoint completions."""
import hashlib,heapq,math
from collections import defaultdict
from shapely.geometry import Point,LineString
from shapely.ops import unary_union,nearest_points
from shapely.strtree import STRtree
from .geography import line_parts,canonical


def natural_edge_completions(parent,geography,roads,*,maximum_metres=300,limit=24):
    """Join road junctions to mapped water edges through corroborated parcel gaps.

    These are finite planning boundaries, never additional roads or truck links.
    Require two mapped cadastral flanks, an actual road junction at the start,
    a mapped water boundary at the end, and no property-interior crossing.
    Unsupported length keeps its ordinary physical/continuity score.
    """
    if not hasattr(geography,'parcel_tree'):return []
    from .geography import divider_line,subdivide
    water=geography.nearby_features(parent.boundary.buffer(8),{'waterway','water_area'})
    if not water:return []
    natural=unary_union([divider_line(f) for f in water])
    base=getattr(geography,'base_roads',geography.roads)
    if getattr(geography,'continuity_road_source',None) is not base:
        geography.continuity_road_source=base
        geography.continuity_road_tree=STRtree([r['geometry'] for r in base])
    found={}
    for road in roads:
        line=road['geometry']
        if line.geom_type!='LineString' or line.length<50:continue
        for at_end in (False,True):
            start=line.interpolate(line.length if at_end else 0)
            if not parent.contains(start) or start.distance(parent.boundary)<=8:continue
            inner=line.interpolate(max(0,line.length-50) if at_end else min(50,line.length))
            dx,dy=start.x-inner.x,start.y-inner.y;length=math.hypot(dx,dy)
            if not length:continue
            junction=[base[int(j)] for j in geography.continuity_road_tree.query(start.buffer(.05),predicate='intersects')]
            junction=[r for r in junction if r['id'] not in road.get('road_ids',[])
                      and r.get('type')!='BRIDGE' and r['geometry'].distance(start)<.05]
            if not junction:continue
            ray=LineString([start,(start.x+dx/length*maximum_metres,start.y+dy/length*maximum_metres)])
            hits=ray.intersection(parent.boundary)
            endpoints=[p for p in getattr(hits,'geoms',[hits]) if p.geom_type=='Point' and p.distance(start)>8]
            if not endpoints:continue
            end=min(endpoints,key=start.distance)
            if end.distance(natural)>8:continue
            gap=LineString([start,end])
            if gap.difference(parent.buffer(.02)).length>.05:continue
            nearby=[geography.parcels[int(j)] for j in geography.parcel_tree.query(gap.buffer(12),predicate='intersects')]
            if any(gap.intersection(p['geometry'].buffer(-.02)).length>1e-6 for p in nearby):continue
            # Paired, roughly parallel parcel edges corroborate a real narrow
            # unserviced gap. Empty land by itself is not boundary evidence.
            flanks={-1:[],1:[]};parcel_ids=set()
            for parcel in nearby:
                for edge in line_parts(parcel['geometry'].boundary):
                    coords=list(edge.coords)
                    for a,b in zip(coords,coords[1:]):
                        ex,ey=b[0]-a[0],b[1]-a[1];size=math.hypot(ex,ey)
                        if size<5 or abs(ex*dx+ey*dy)/(size*length)<.95:continue
                        segment=LineString([a,b]);middle=segment.interpolate(.5,normalized=True)
                        side=1 if dx*(middle.y-start.y)-dy*(middle.x-start.x)>0 else -1
                        mask=segment.buffer(12,cap_style=2)
                        if gap.intersection(mask).length<5:continue
                        flanks[side].append(mask);parcel_ids.add(parcel['id'])
            paired=gap.intersection(unary_union(flanks[-1])).intersection(unary_union(flanks[1])).length
            if paired<max(30,gap.length*.35):continue
            # Two centimetres of numerical contact are confined to the mapped
            # receiving edge. It is not a new land connector.
            contact=LineString([start,(end.x+dx/length*.02,end.y+dy/length*.02)])
            candidate=unary_union([line,contact])
            try:
                if len(subdivide(parent,[candidate]))<2:continue
            except ValueError:continue
            key=canonical(candidate)
            found[key]={'id':'road-natural-edge-'+hashlib.sha256(key.encode()).hexdigest()[:16],
                'name':road['name']+' / mapped natural edge','geometry':candidate,
                'road_ids':road.get('road_ids',[]),'cost':candidate.length,
                'completion_evidence':{'kind':'parcel-bounded gap to mapped water boundary',
                    'gap_metres':round(gap.length,3),'paired_parcel_edge_metres':round(paired,3),
                    'parcel_ids':sorted(parcel_ids),'natural_feature_ids':sorted(f['id'] for f in water if divider_line(f).distance(end)<=8),
                    'road_junction_ids':sorted(r['id'] for r in junction),
                    'truck_access_inferred':False}}
    return sorted(found.values(),key=lambda r:(r['cost'],r['id']))[:limit]


def complete(line,parent,geography):
    """Close a source endpoint on mapped road space, never through property."""
    closures=[]
    if not hasattr(geography,'parcel_tree'):return line
    for part in line_parts(line):
        for xy in [part.coords[0],part.coords[-1]]:
            start=Point(xy);end=nearest_points(start,parent.boundary)[1];gap=start.distance(end)
            if not .001<gap<=8:continue
            path=LineString([start,end])
            if path.difference(parent.buffer(.02)).length>.1:continue
            # Both ends must have mapped roadway support. This also resolves
            # source-centreline endpoints a few centimetres short of a boundary.
            roads=[geography.roads[int(j)]['geometry'] for j in geography.road_tree.query(path.buffer(3),predicate='intersects')]
            if not roads or path.difference(unary_union(roads).buffer(3)).length>.1:continue
            parcels=[geography.parcels[int(j)]['geometry'] for j in geography.parcel_tree.query(path.buffer(.25),predicate='intersects')]
            if any(path.intersection(p.buffer(-.02)).length>1e-6 for p in parcels):continue
            service=getattr(geography,'boundary_service_tree',None)
            if service is not None and any(len(service.query(p,predicate='intersects')) and path.intersection(p.buffer(.25)).length>1 for p in parcels):continue
            closures.append(path)
    return unary_union([line,*closures]) if closures else line


def chains(parent,geography,limit=96):
    """Compare real road paths between separated footprint boundary junctions."""
    base=getattr(geography,'base_roads',geography.roads)
    roads=[r for r in base if r.get('name') and r.get('type')!='BRIDGE' and r['geometry'].intersects(parent)]
    graph=defaultdict(list);edges=[];boundary=parent.boundary
    for road in roads:
        for line in line_parts(complete(road['geometry'],parent,geography).intersection(parent)):
            if line.length<1:continue
            a,b=tuple(line.coords[0]),tuple(line.coords[-1]);index=len(edges);edges.append((line,road))
            graph[a].append((b,index));graph[b].append((a,index))
    ends=sorted([n for n in graph if Point(n).distance(boundary)<.03])
    if len(ends)>64:ends=[ends[round(i*(len(ends)-1)/63)] for i in range(64)]
    found={};minimum=max(250,math.sqrt(parent.area)*.45)
    for source in ends:
        best={(source,''):0.};queue=[(0.,source,'',())];finished=set()
        while queue:
            cost,node,name,path=heapq.heappop(queue)
            if cost!=best.get((node,name)):continue
            if node in ends and node!=source and node not in finished:
                finished.add(node)
                if math.dist(source,node)>=minimum and path:
                    line=unary_union([edges[i][0] for i in path]);key=canonical(line)
                    if line.length<=math.dist(source,node)*2.4 and line.difference(boundary.buffer(12)).length>line.length*.5:
                        sources=[edges[i][1] for i in path]
                        found[key]={'id':'road-chain-'+hashlib.sha256(key.encode()).hexdigest()[:16],
                            'name':' / '.join(dict.fromkeys(r['name'] for r in sources)), 'geometry':line,
                            'road_ids':sorted({r['id'] for r in sources}),'cost':cost,'composite':True}
                continue
            for other,index in graph[node]:
                if index in path:continue
                line,road=edges[index];following=road['name']
                penalty=100 if name and name!=following else 0
                new=cost+line.length+penalty;state=(other,following)
                if new<best.get(state,math.inf):best[state]=new;heapq.heappush(queue,(new,other,following,path+(index,)))
    return sorted(found.values(),key=lambda r:(r['cost'],r['id']))[:limit]
