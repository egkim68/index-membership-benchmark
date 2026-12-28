"""Yearly membership and counts for the two indexes, 2008-2025."""
from pathlib import Path
import pandas as pd

DATA = Path(__file__).resolve().parents[1] / 'data'


def positions(name):
    """One row per company and one column per year end: 2 = top group, 1 = lower group, 0 = outside."""
    return pd.read_csv(DATA / f'{name}_coded.csv').drop(columns='id').to_numpy()


def counts(name):
    """Companies that moved or left each year, and original companies still present."""
    X, rows = positions(name), []
    for t in range(17):
        a, b = X[:, t], X[:, t + 1]
        stayed = (X[:, :t + 2] > 0).all(1)
        rows.append((2009 + t, ((a == 2) & (b == 1)).sum(), ((a == 2) & (b == 0)).sum(),
                     ((a == 1) & (b == 2)).sum(), ((a == 1) & (b == 0)).sum(),
                     (stayed & (X[:, 0] == 2)).sum(), (stayed & (X[:, 0] == 1)).sum()))
    return pd.DataFrame(rows, columns=['year', 'top_to_lower', 'top_left', 'lower_to_top', 'lower_left',
                                       'top_still_present', 'lower_still_present'])
