"""Address equipment eligibility and the two operating-day clocks."""
from collections import Counter, defaultdict
from copy import deepcopy

TYPES = ('ASL','RL')
STREAMS = ('garbage', 'recycling', 'organics')
RATE = .90


def daily_capacity(config, stream, kind):
    return config[stream]['daily_capacity'][kind]

def equipment_partition(partition):
    by_parent=defaultdict(Counter)
    for p in partition['points']:
        kind=p.get('pickup_type')
        if kind not in TYPES:
            raise ValueError('This saved partition needs an address upload with PickupType set to ASL or RL before generating new truck routes.')
        by_parent[p['section']][kind]+=1
    result=deepcopy(partition)
    sections={}
    features=[]
    for f in result['areas']['features']:
        parent=f['id']
        for kind,count in sorted(by_parent[parent].items()):
            ident=parent if len(by_parent[parent])==1 else f'{parent}-{kind}'
            sections[parent,kind]=ident
            item={**f,'id':ident,'properties':{**f['properties'],'id':ident,'parent_section':parent,'pickup_type':kind,
                'shared_equipment_extent':len(by_parent[parent])>1,'addresses':count}}
            features.append(item)
    result['areas']['features']=features
    for p in result['points']:p['section']=sections[p['section'],p['pickup_type']]
    return result

def for_equipment(config,stream,kind):
    return {**config,'operating_equipment':kind,stream:{**config[stream],'equipment':kind}}

def section_types(partition):
    return {f['id']:f['properties'].get('pickup_type') for f in partition['areas']['features']}
