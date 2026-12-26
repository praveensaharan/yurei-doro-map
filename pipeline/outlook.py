"""Completion outlook: when would a planned road be finished if work kept the pace it has kept so far?

pace = built_pct / years since decision (percentage points per year)
finish_year = now + (100 - built_pct) / pace

This is deliberately simple and reproducible: it is the answer to "at the rate so far, when?",
not a forecast. Roads with no built part get "not at this pace"; roads at 80% or more count as done.
Years after `outlook_horizon` are reported as "after 2100".
"""
from .common import PARAMS

NOW = PARAMS["now_year"]
HORIZON = PARAMS["outlook_horizon"]
DONE = PARAMS["status_thresholds"]["built"]


def outlook(built_pct, year):
    """(finish_year or None, code) with code in done / year / after / never / unknown."""
    if built_pct is None or not year:
        return None, "unknown"
    if built_pct >= DONE:
        return None, "done"
    age = NOW - int(year)
    if built_pct <= 0 or age < PARAMS["min_age_for_pace"]:
        return None, "never" if built_pct <= 0 else "unknown"
    pace = built_pct / age
    fin = NOW + (100 - built_pct) / pace
    if fin > HORIZON:
        return int(round(fin)), "after"
    return int(round(fin)), "year"
