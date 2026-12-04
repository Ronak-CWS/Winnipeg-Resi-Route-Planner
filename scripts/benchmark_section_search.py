"""Compare orders retained from an unchanged search limit on frozen costs."""
import argparse
import json
from pathlib import Path
import sys
from time import perf_counter

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from routing_app.optimizer import solve_section, solve_section_variants


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fixture',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    fixture=json.loads(args.fixture.read_text());matrix=np.array(fixture['matrix'])
    case=fixture['arguments'][0];arguments=(matrix,case['incoming'],case['outgoing'],case['seconds'])
    runs=[]
    for name in ['single_winner','retained_alternatives']:
        started=perf_counter()
        orders=([solve_section(*arguments)] if name=='single_winner' else
                solve_section_variants(*arguments,limit=4))
        assert all(sorted(o)==list(range(len(matrix))) for o in orders)
        scores=[arguments[1][o[0]]+sum(matrix[a,b] for a,b in zip(o,o[1:]))+arguments[2][o[-1]] for o in orders]
        runs.append({'method':name,'wall_seconds':round(perf_counter()-started,6),
            'limit_seconds':case['seconds'],'orders':orders,'scores':scores,
            'distinct_entry_exit_pairs':len({(o[0],o[-1]) for o in orders}),'complete_pass_coverage':True})
    receipt={'section':fixture['section'],'passes':len(matrix),'case':case['stream']+' '+case['origin'],
        'network_requests':0,'runs':runs,
        'scope':'Frozen Monday section costs; same per-call solver limit. Time-limited search outcomes can differ. This does not measure full-job speedup.'}
    args.output.write_text(json.dumps(receipt,indent=2))
    print(json.dumps({**receipt,'runs':[{k:v for k,v in r.items() if k!='orders'} for r in runs]}),flush=True)


if __name__=='__main__':main()
