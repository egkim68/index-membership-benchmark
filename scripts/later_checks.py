"""Tables 7 and 8."""
import numpy as np
from data import positions

# X has one row per company and one column per year end: 2 = top group, 1 = lower group, 0 = outside
R = 200_000
SEED = 20261222


def later_years(X, names, size, cut=8):
    """Table 7: rates from 2008-2016 used to predict the members of 2016 through 2025."""
    rng = np.random.default_rng(SEED)
    N = size.sum()
    moves = np.array([[[((X[:, t] == a) & (X[:, t + 1] == b)).sum() for b in (2, 1, 0)] for a in (2, 1)]
                      for t in range(cut)])
    rates = moves / size[None, :, None]
    exit_all = moves[:, :, 2].sum(1) / N
    years = 17 - cut
    stayed = (X[:, cut:] > 0).all(1)
    uniform = size * (1 - exit_all.mean()) ** years
    aware = size * np.linalg.matrix_power(rates.mean(0)[:, :2], years).sum(1)

    # intervals: each later year takes the rates of one earlier year, drawn at random
    u = [np.full(R, n) for n in size]
    h = [[np.full(R, size[i] * (i == j)) for j in (0, 1)] for i in (0, 1)]
    for _ in range(years):
        y = rng.integers(0, cut, R)
        u = [rng.binomial(n, 1 - exit_all[y]) for n in u]
        for i in (0, 1):
            top, lower = 0, 0
            for g in (0, 1):
                up = rng.binomial(h[i][g], rates[y, g, 0])
                down = rng.binomial(h[i][g] - up, rates[y, g, 1] / (1 - rates[y, g, 0]))
                top, lower = top + up, lower + down
            h[i] = [top, lower]
    h = [a + b for a, b in h]
    show = lambda e, z: '{:.1f} ({:.0f}-{:.0f})'.format(e, *np.quantile(z, [.025, .975]))
    print('Table 7')
    for i, name in enumerate(names):
        print(f'{name:10}', (stayed & (X[:, cut] == 2 - i)).sum(), show(uniform[i], u[i]), show(aware[i], h[i]))
    print(f'{"Total":10}', stayed.sum(), show(uniform.sum(), sum(u)), show(aware.sum(), sum(h)))


def recent_entry(X, N, first=5):
    """Table 8: the lower group divided by years in the index, 2013-2025."""
    years = np.zeros(X.shape, int)
    for t in range(1, 18):
        years[:, t] = np.where((X[:, t] > 0) & (X[:, t - 1] > 0), years[:, t - 1] + 1, 0)
    observed = (X[:, first:] > 0).all(1).sum()
    uniform = N * np.prod([1 - ((X[:, t] > 0) & (X[:, t + 1] == 0)).sum() / N for t in range(first, 17)])
    print('\nTable 8\nlimit  recent  established  expected  share')
    for limit in range(6):
        # 0 = top, 1 = recent, 2 = established, 3 = outside. Limit 0 leaves the lower group whole.
        g = np.where(X == 2, 0, np.where(X == 0, 3, np.where(years < limit, 1, 2) if limit else 1))
        v = np.bincount(g[:, first], minlength=4)[:3].astype(float)
        n, left = np.zeros(3), np.zeros(3)
        for t in range(first, 17):
            m = np.array([[((g[:, t] == a) & (g[:, t + 1] == b)).sum() for b in range(4)] for a in range(3)])
            missing = N - m.sum()          # a few additions are missing from the FTSE records
            m[1, 1] += missing
            n += m.sum(1); left += m[:, 3]
            v = v @ (m[:, :3] / np.maximum(m.sum(1), 1)[:, None])
        rate = 100 * left / np.maximum(n, 1)
        share = 100 * (v.sum() - uniform) / (observed - uniform)
        a, b = (f'{rate[1]:.1f}%', f'{rate[2]:.1f}%') if limit else ('-', '-')
        print(f'{limit or "none":<6} {a:7} {b:12} {v.sum():.1f}     {share:.1f}%')


for index, X, names, size in (('S&P 500', positions('sp500'), ('S&P 100', 'Other 400'), np.array([100, 400])),
                              ('FTSE 350', positions('ftse350'), ('FTSE 100', 'Other 250'), np.array([100, 250]))):
    print(f'\n{index}')
    later_years(X, names, size)
    recent_entry(X, size.sum())
