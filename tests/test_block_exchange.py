from itertools import product
from types import SimpleNamespace

import pytest
from shapely.geometry import LineString
from shapely.strtree import STRtree

from partition_app.geography import project
from routing_app.block_exchange import block_offers, through_streets
from routing_app.curb_cleanup import cleanup_portfolios, select_measured


def point(x, y):
    return -97.3 + .01*x, 49.88 + .01*y


def line(x, y, u, v):
    return LineString([point(x, y), point(u, v)])


def grid(first, second, prefix):
    streets = [(prefix + str(i), line(i, -.1, i, 1.1)) for i in range(3)]
    streets += [(prefix + str(i+3), line(-.1, i, 2.1, i)) for i in range(2)]
    owners = dict(a=first, b=second, c=first, d=second, e='rear')
    sites = dict(a=(.2, .3), b=(.7, .5), c=(1.2, .3), d=(1.7, .5), e=(.4, .4))
    review = SimpleNamespace(anchors={k:{'original':point(*v)} for k,v in sites.items()},
                             groups=[{'id':k,'members':[k]} for k in sites],
                             trucks={t:{'equipment':'ASL'} for t in (first,second)})
    review.trucks['rear'] = {'equipment':'RL'}
    return review, owners, streets


@pytest.mark.parametrize('first,second,prefix', [('1','9','road'), ('south','north','renamed')])
def test_two_mixed_cells_generate_both_trades_and_both_transfers_without_labels(first, second, prefix):
    review, owners, streets = grid(first, second, prefix)
    ways = block_offers(review, owners, streets, STRtree([]))
    assignments = set()
    for offer in ways:
        after = {**owners, **offer['targets']}
        assert after['a']==after['b'] and after['c']==after['d'] and after['e']=='rear'
        assert offer['road']==prefix+'1'
        assignments.add((after['a'], after['c']))
    assert assignments==set(product((first,second),repeat=2))


def test_intact_or_open_blocks_and_occupied_banks_are_protected():
    review, owners, streets = grid('A', 'B', 'road')
    assert not block_offers(review, {**owners,'b':'A'}, streets, STRtree([]))
    assert not block_offers(review, owners, streets[1:], STRtree([]))
    divided = STRtree([project(line(.45, -.1, .45, 1.1))])
    assert not block_offers(review, owners, streets, divided)
    empty_road_space = STRtree([project(line(.01, -.1, .01, 1.1))])
    assert len(block_offers(review, owners, streets, empty_road_space))==4


def test_dead_ends_and_alley_names_do_not_form_city_boundaries():
    roads = {name:[geometry] for name,geometry in [('central ave',line(-1,0,1,0)),('lane',line(0,-1,0,1)),
             ('short',line(0,0,.03,0)),('bay',LineString([point(0,0),point(0,.6),point(.04,.01)]))]}
    evidence = [{'name':n,'tags':{'highway':'residential','service':'alley'} if n=='lane'
                 else {'highway':'residential'}} for n in roads]
    assert [name for name,_ in through_streets(roads,evidence)]==['central ave']


def offer(pair, variant):
    return {'pair':pair, 'road':'example', 'dividers':[], 'targets':{pair[0]:pair[1]},
            'blocks':(1,2), 'assignment':variant}


def test_pricing_compares_both_directions_and_replays_winners_together(monkeypatch):
    monkeypatch.setattr('routing_app.frontage_refinement.measured_operating_score',
                        lambda routes, cfg:sum(r['cost'] for r in routes))
    pairs = [('A','B'), ('C','D')]
    portfolios = [[offer(pair,i) for i in (0,1)] for pair in pairs]
    history = []

    def measure(batch):
        history.append([o['assignment'] for o in batch])
        routes = []
        for o in batch:
            good = (o['pair']==pairs[0]) == (o['assignment']==0)
            routes += [{'id':t,'cost':1 if good else 7,'km':2} for t in o['pair']]
        return {'routes':routes}, {r['id']:'tested' for r in routes}

    report = {'deferred':[], 'comparisons':[]}
    base = {'routes':[{'id':t,'cost':3} for t in 'ABCD']}
    _, chosen, clocks = select_measured(portfolios, measure, {}, base, report)
    assert history==[[0,0],[1,1],[0,1]]
    assert [o['assignment'] for o in chosen]==[0,1] and set(clocks)==set('ABCD')


def test_failed_measurement_retains_incumbent():
    def unavailable(batch):
        raise ValueError('confirmed rear access required')
    base = {'routes':['accepted']}
    result, chosen, clocks = select_measured([[offer(('A','B'),0)]], unavailable, {}, base,
                                            {'deferred':[], 'comparisons':[]})
    assert result is base and not chosen and not clocks


def test_a_better_boundary_on_one_pair_cannot_pay_for_an_unproductive_other_pair(monkeypatch):
    monkeypatch.setattr('routing_app.frontage_refinement.measured_operating_score',
                        lambda routes, cfg:sum(r['cost'] for r in routes))
    pairs = [('A','B'), ('C','D')]
    options = [[offer(pair,0)] for pair in pairs]
    base = {'routes':[{'id':t,'cost':50,'km':5} for t in 'ABCD']}
    def measure(batch):
        active = {t for o in batch for t in o['pair']}
        routes = [{**r,'cost':(1 if r['id'] in 'AB' else 65) if r['id'] in active else 50}
                  for r in base['routes']]
        return {'routes':routes}, {t:'tested' for t in active}
    report = {'deferred':[], 'comparisons':[]}
    result,chosen,_ = select_measured(options,measure,{},base,report)
    assert [o['pair'] for o in chosen]==[pairs[0]]
    assert result['routes'][2:]==base['routes'][2:]
    assert next(c for c in report['comparisons'] if c['pair']==pairs[1])['net_improvement']<0


def test_a_failed_joint_replay_cannot_fall_back_to_a_cover_with_a_losing_pair(monkeypatch):
    monkeypatch.setattr('routing_app.frontage_refinement.measured_operating_score',
                        lambda routes, cfg:sum(r['cost'] for r in routes))
    pairs = [('A','B'), ('C','D')]
    base = {'routes':[{'id':t,'cost':20} for t in 'ABCD']}
    def measure(batch):
        if len(batch)==1:
            raise RuntimeError('unavailable receiver')
        routes = [{'id':t,'km':5,'cost':1 if t in 'AB' else 90} for t in 'ABCD']
        return {'routes':routes}, dict.fromkeys('ABCD','tested')
    result, chosen, clocks = select_measured([[offer(p,0)] for p in pairs],measure,{},base,
                                             {'deferred':[], 'comparisons':[]})
    assert result is base and not chosen and not clocks


def test_previously_continuous_bank_cannot_be_reopened(monkeypatch):
    monkeypatch.setattr('routing_app.curb_cleanup.size_check',lambda *args:None)
    item = offer(('A','B'),0)
    report = {'deferred':[]}
    assert not cleanup_portfolios(None,{},[item],{'A':{'B'}},report)
    assert 'intact road boundary' in report['deferred'][0]['detail']
