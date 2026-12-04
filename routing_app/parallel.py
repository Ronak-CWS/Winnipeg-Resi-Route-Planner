"""Bounded local CPU workers. Road requests and fleet ownership stay coordinated."""
from concurrent.futures import ProcessPoolExecutor, wait, FIRST_COMPLETED
from contextlib import contextmanager
from contextvars import ContextVar
import multiprocessing
import os
from time import perf_counter

from .optimizer import load_plan, solve_section, solve_section_variants

_job_pool = ContextVar('routing_job_pool', default=None)

def worker_count(requested):
    return max(1, min(int(requested), 4, max(1, (os.cpu_count() or 1) - 1)))


@contextmanager
def workers(requested):
    count = worker_count(requested)
    existing = _job_pool.get()
    if existing is not None:
        existing_count, pool = existing
        if existing_count != count:
            raise ValueError('Nested routing phases must share the job CPU limit.')
        yield pool
        return
    pool = (ProcessPoolExecutor(max_workers=count,
            mp_context=multiprocessing.get_context('spawn')) if count > 1 else None)
    if pool:
        pool.routing_queue_limit = 2 * count
    token = _job_pool.set((count, pool))
    try:
        yield pool
    finally:
        _job_pool.reset(token)
        if pool:
            pool.shutdown(wait=True, cancel_futures=True)


def bounded_map(pool, function, tasks, checkpoint=lambda: None, *, ordered=True, metrics=None):
    """Replenish a bounded queue as jobs finish, with optional ordered results.

    Check cancellation while workers run. No HTTP session, SQLite connection,
    browser, geographic cut or partial fleet is handed to a worker.
    """
    metrics = metrics if metrics is not None else {}
    for key in ['submitted', 'completed', 'peak_in_flight', 'producer_seconds', 'wait_seconds']:
        metrics.setdefault(key, 0)
    if pool is None:
        iterator=iter(tasks)
        while True:
            begin=perf_counter()
            try:
                task=next(iterator)
            except StopIteration:
                break
            finally:
                metrics['producer_seconds']+=perf_counter()-begin
            checkpoint()
            metrics['submitted'] += 1
            metrics['peak_in_flight'] = 1
            result = function(task)
            metrics['completed'] += 1
            yield result
        return
    iterator = iter(tasks)
    pending = {}; ready = {}; submitted = emitted = 0; exhausted = False
    limit = pool.routing_queue_limit
    def fill():
        nonlocal submitted, exhausted
        while not exhausted and len(pending) + len(ready) < limit:
            checkpoint()
            begin = perf_counter()
            try:
                task = next(iterator)
            except StopIteration:
                exhausted = True
                break
            finally:
                metrics['producer_seconds'] += perf_counter() - begin
            pending[pool.submit(function, task)] = submitted
            submitted += 1
            metrics['submitted'] += 1
            metrics['peak_in_flight'] = max(metrics['peak_in_flight'], len(pending))
    try:
        fill()
        while pending or ready:
            checkpoint()
            if pending:
                begin = perf_counter()
                done, _ = wait(pending, timeout=.1, return_when=FIRST_COMPLETED)
                metrics['wait_seconds'] += perf_counter() - begin
                for future in sorted(done, key=lambda f: pending[f]):
                    index = pending.pop(future)
                    result = future.result()
                    metrics['completed'] += 1
                    if ordered:
                        ready[index] = result
                    else:
                        # Submit a replacement before the coordinator measures
                        # this result's roads or writes its checkpoint.
                        fill()
                        yield result
            if ordered:
                while emitted in ready:
                    result = ready.pop(emitted); emitted += 1
                    fill()
                    yield result
            fill()
    finally:
        for future in pending:
            future.cancel()
        close = getattr(iterator, 'close', None)
        if close:
            close()


def section_job(task):
    matrix, incoming, outgoing, seconds = task
    return solve_section(matrix, incoming, outgoing, seconds)


def section_portfolio_job(task):
    """Keep useful orders discovered inside the same existing search limit."""
    token, arguments, limit = task
    begin = perf_counter()
    orders = solve_section_variants(*arguments, limit=limit)
    return token, orders, perf_counter() - begin


def load_job(task):
    """Pure complete-route load evaluation; no independent truck assignment."""
    sequence, internal, joins, dispatch, to_rf, from_rf, return_time, cfg, stream = task
    return load_plan(sequence, internal, joins, dispatch, to_rf, from_rf,
                     return_time, cfg, stream)


def territory_job(task):
    token, alternatives = task
    candidates = []
    for metadata, arguments in alternatives:
        plan = load_job(arguments)
        if plan:
            candidates.append({**metadata, 'plan': plan})
    return token, candidates


def shortlist_territory(task):
    """Send the winning truck day and three order references back to the coordinator."""
    token, candidates = territory_job(task)
    if not candidates:
        return token, None, []
    candidates.sort(key=lambda c:(c['plan']['late_seconds'],
                    c['plan']['seconds']+c['plan']['load_preference_penalty']))
    return token, candidates[0], [(c['sections'],c['variants']) for c in candidates[:3]]
