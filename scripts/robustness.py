"""Table 6: other starting years, duplicate records, and random errors in the S&P 100 rosters."""
import numpy as np
import pandas as pd
from data import DATA, positions


def compare(X, first=0):
    """Observed, uniform, hierarchy-aware, and share of the surplus accounted for."""
    X = X[:, first:]
    size = np.array([100, 400 if (X[:, 0] == 1).sum() > 300 else 250], float)
    u, v = size.sum(), size.copy()
    for a, b in zip(X.T, X.T[1:]):
        # the lower group is counted by its fixed size, since a few FTSE additions are missing
        m = np.array([[((a == g) & (b == h)).sum() for h in (2, 1, 0)] for g in (2, 1)], float)
        m[1, 1] = size[1] - m[1, 0] - m[1, 2]
        u *= 1 - m[:, 2].sum() / size.sum()
        v = v @ (m[:, :2] / size[:, None])
    seen = (X > 0).all(1).sum()
    return seen, u, v.sum(), 100 * (v.sum() - u) / (seen - u)


def show(name, r):
    print(f'{name:30}{r[0]:4.0f} {r[1]:7.1f} {r[2]:7.1f} {r[3]:6.1f}%')


S, F = positions('sp500'), positions('ftse350')
print('S&P 500')
show('Main analysis', compare(S))
show('Starting year 2009', compare(S, 1))
show('Starting year 2013', compare(S, 5))

d = pd.read_csv(DATA / 'sp500_coded.csv').set_index('id')
for a, b in pd.read_csv(DATA / 'sp500_duplicates.csv').itertuples(index=False):
    d.loc[a] = d.loc[[a, b]].max()
    d = d.drop(b)
show('Duplicate records merged', compare(d.to_numpy()))

rng = np.random.default_rng(1)
for n, name in ((1, 'One random error per year'), (5, 'Five random errors per year')):
    runs = []
    for _ in range(1000):
        X = S.copy()
        for t in range(18):
            top = rng.choice(np.where(S[:, t] == 2)[0], n, False)
            low = rng.choice(np.where(S[:, t] == 1)[0], n, False)
            X[top, t], X[low, t] = 1, 2
        runs.append(compare(X))
    show(name, np.mean(runs, 0))

print('FTSE 350')
show('Main analysis', compare(F))
show('Starting year 2009', compare(F, 1))
show('Starting year 2013', compare(F, 5))
