"""Bounded complete section alternatives over real directed road passes."""
import hashlib
import json
import math
from pathlib import Path

import numpy as np

from .load_sites import endpoint_key


def problem_matrix(cache, units, road):
    """Reuse the numeric problem across streams, facilities and search budgets."""
    if cache is None:
        return road.table([g['end'] for g in units], [g['start'] for g in units])[0]
    material = ['section-matrix-1', getattr(road, 'fingerprint', None),
                [(g['id'], endpoint_key(g['start']), endpoint_key(g['end']),
                  g['start'].get('snap_radius_m'), g['end'].get('snap_radius_m')) for g in units]]
    key = hashlib.sha256(json.dumps(material, sort_keys=True).encode()).hexdigest()
    path = Path(cache) / f'routing-{key}.section-matrix.json'
    if path.exists():
        result = np.array(json.loads(path.read_text()), dtype=float)
        result[np.isnan(result)] = np.inf
        return result
    matrix, _ = road.table([g['end'] for g in units], [g['start'] for g in units])
    from .engine import dump
    dump(path, [[float(v) if math.isfinite(v) else None for v in row] for row in matrix])
    return matrix


def measured_variant(order, units, core, cfg, road, connectors=None):
    from .engine import measured_seconds
    if sorted(order) != list(range(len(units))):
        raise ValueError('A section alternative must contain every complete directed pass once.')
    connectors = connectors if connectors is not None else {}
    joins = []; reversals = 0
    for a, b in zip(order, order[1:]):
        key = endpoint_key(units[a]['end']), endpoint_key(units[b]['start'])
        if key not in connectors:
            connectors[key] = road.route([units[a]['end'], units[b]['start']])
        path = connectors[key]
        if not math.isfinite(path['seconds']):
            raise ValueError('A section alternative has an unreachable directed connector.')
        joins.append(measured_seconds(path, cfg)); reversals += path['reversals']
    ids = [units[i]['id'] for i in order]
    return {'groups':ids, 'joins':joins,
            'internal_seconds':sum(measured_seconds(core[g], cfg) for g in ids) + sum(joins),
            'reversals':reversals, 'start':units[order[0]]['start'], 'end':units[order[-1]]['end']}


def select_variants(variants, expected, limit, score=None, previous=()):
    """Keep compatible incumbents and useful distinct entry/exit pairs."""
    expected = sorted(expected); unique = {}; protected = []
    for v in [*previous, *variants]:
        order = tuple(v['groups'])
        if sorted(order) == expected:
            unique.setdefault(order, v)
    if not unique:
        raise ValueError('No complete compatible section alternatives remain.')
    for v in previous[:2]:
        if tuple(v['groups']) in unique and v not in protected:
            protected.append(v)
    score = score or (lambda v:v.get('internal_seconds', 0))
    ranked = sorted(unique.values(), key=lambda v:(score(v), tuple(v['groups'])))
    result = protected[:limit]
    def add(v):
        if len(result) < limit and all(v['groups'] != x['groups'] for x in result):
            result.append(v)
    add(ranked[0])
    add(min(ranked, key=lambda v:(v.get('internal_seconds', 0), tuple(v['groups']))))
    pairs = {(v['groups'][0], v['groups'][-1]) for v in result}
    for v in ranked:
        pair = v['groups'][0], v['groups'][-1]
        if pair not in pairs:
            add(v); pairs.add(pair)
    for v in ranked:
        add(v)
    return result


def expand_variant(variant, atoms, macro_core, cfg):
    """Expand a new whole-pass order without reversing or interleaving sites."""
    from .engine import measured_seconds
    by_pass = {}
    for atom in atoms:
        by_pass.setdefault(atom.get('road_pass', atom['id']), []).append(atom['id'])
    ids = []; joins = []
    for i, group in enumerate(variant['groups']):
        if i:
            joins.append(variant['joins'][i-1])
        children = by_pass[group]
        within = macro_core[group].get('legs', [])
        if len(within) != len(children)-1:
            raise ValueError('A context order does not match its complete physical pickup sites.')
        ids.extend(children)
        joins.extend(measured_seconds(path, cfg) for path in within)
    return {**variant, 'groups':ids, 'joins':joins}
