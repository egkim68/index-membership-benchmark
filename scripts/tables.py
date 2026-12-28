"""Tables 1, 3, 4, and 5."""
from pathlib import Path
import numpy as np
import pandas as pd
from data import counts

OUT = Path(__file__).resolve().parents[1] / 'results'
OUT.mkdir(exist_ok=True)
REPS, SEED = 200_000, 20261222
INDEXES = {'S&P 500': (counts('sp500'), 100, 400), 'FTSE 350': (counts('ftse350'), 100, 250)}


def movement(c, top, lower):
    """One matrix per year: rows = top, lower; columns = top, lower, left."""
    return [np.array([[top - r.top_to_lower - r.top_left, r.top_to_lower, r.top_left],
                      [r.lower_to_top, lower - r.lower_to_top - r.lower_left, r.lower_left]]) for r in c.itertuples()]


def expected(M, start, N):
    """Expected number still present after each year: uniform and hierarchy-aware."""
    u, v, U, H = float(sum(start)), np.array(start, float), [], []
    for m in M:
        u *= 1 - m[:, 2].sum() / N
        v = v @ (m[:, :2] / m.sum(axis=1, keepdims=True))
        U.append(u)
        H.append(v.sum())
    return U, H


def simulate(M, start, N):
    s, a, b = np.full(REPS, sum(start)), np.full(REPS, start[0]), np.full(REPS, start[1])
    rng = np.random.default_rng(SEED)
    path = []
    for m in M:
        d = m[:, 2].sum()
        s = s - rng.hypergeometric(d, N - d, s)
        path.append(s)
    rng = np.random.default_rng(SEED)
    for m in M:
        a1 = rng.hypergeometric(m[0, 0], m[0, 1] + m[0, 2], a)
        a2 = rng.hypergeometric(m[0, 1], m[0, 2], a - a1)
        b1 = rng.hypergeometric(m[1, 0], m[1, 1] + m[1, 2], b)
        b2 = rng.hypergeometric(m[1, 1], m[1, 2], b - b1)
        a, b = a1 + b1, a2 + b2
    return path, a + b


def main():
    t1, t3, t4, t5 = [], [], [], []
    for name, (c, top, lower) in INDEXES.items():
        M, N = movement(c, top, lower), top + lower
        S = sum(M)
        rate = S[:, 2] / S.sum(axis=1)
        one = S[:, 2].sum() / S.sum()
        t1.append((name, N * (1 - one) ** 17, top * (1 - rate[0]) ** 17, lower * (1 - rate[1]) ** 17))
        t3 += [(name, g, *row, r) for g, row, r in zip(('top', 'lower'), S, rate)]
        last = c.iloc[-1]
        J = lambda s: s / (2 * N - s)
        for group, start, obs in (('top', (top, 0), last.top_still_present), ('lower', (0, lower), last.lower_still_present),
                                  ('total', (top, lower), last.top_still_present + last.lower_still_present)):
            U, H = expected(M, start, N)
            path, h = simulate(M, start, N)
            for label, e, z in (('uniform', U[-1], path[-1]), ('hierarchy-aware', H[-1], h)):
                low, high = np.quantile(z, [.025, .975], method='inverted_cdf')
                p = min(1, 2 * min((z >= obs).sum() + 1, (z <= obs).sum() + 1) / (REPS + 1))
                t4.append((name, group, obs, label, e, low, high, p))
        yearly = np.mean([J(N - m[:, 2].sum()) for m in M])
        t5.append((name, yearly, J(obs), J(U[-1]), J(H[-1])))

    tables = {'table1': (t1, ['index', 'one_rate', 'top', 'lower']),
              'table3': (t3, ['index', 'group', 'to_top', 'to_lower', 'left', 'exit_rate']),
              'table4': (t4, ['index', 'group', 'observed', 'benchmark', 'expected', 'low', 'high', 'p']),
              'table5': (t5, ['index', 'yearly', 'observed', 'uniform', 'hierarchy_aware'])}
    for name, (rows, columns) in tables.items():
        t = pd.DataFrame(rows, columns=columns)
        t.to_csv(OUT / f'{name}.csv', index=False)
        print(f'\n{name}\n{t.round(3).to_string(index=False)}')


if __name__ == '__main__':
    main()
