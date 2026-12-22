"""Yearly counts for the two indexes, 2009-2025."""
import re
from pathlib import Path
import pandas as pd

DATA = Path(__file__).resolve().parents[1] / 'data'


def sp500():
    return pd.read_csv(DATA / 'sp500_yearly_counts.csv')


def ftse350():
    """Follow the recorded changes. A company first seen as removed was a member at the end of 2008."""
    changes = {}
    for line in open(DATA / 'ftse_changes.txt', encoding='utf-8'):
        m = re.match(r'(\d{6}) (\d+): ?(.*)', line)
        if m:
            day, index, text = m.groups()
            for x in text.split(';'):
                added, removed = x.strip().lstrip('~?').split('>')
                changes.setdefault(day, []).append((index, added, removed))

    def follow(state):
        start, rows = {}, [dict(state)]
        for year in range(2009, 2026):
            for day in sorted(d for d in changes if d[:2] == f'{year - 2000:02d}'):
                for index, _, removed in changes[day]:
                    if removed:
                        if removed not in state:
                            start[removed] = index
                        state[removed] = 'out'
                for index, added, _ in changes[day]:
                    if added:
                        state[added] = index
            rows.append(dict(state))
        return start, rows

    start, _ = follow({})
    _, rows = follow(dict(start))
    stayed, out = dict(start), []
    for year, a, b in zip(range(2009, 2026), rows, rows[1:]):
        moved = lambda g, h: sum(b[k] == h for k, v in a.items() if v == g)
        stayed = {k: g for k, g in stayed.items() if b[k] != 'out'}
        gone = lambda g: sum(v == g for v in start.values()) - sum(v == g for v in stayed.values())
        out.append((year, moved('100', '250'), moved('100', 'out'), moved('250', '100'), moved('250', 'out'),
                    100 - gone('100'), 250 - gone('250')))
    return pd.DataFrame(out, columns=sp500().columns)
