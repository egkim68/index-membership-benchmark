"""Figures 1 and 2."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from tables import INDEXES, OUT, expected, movement, simulate

plt.rcParams.update({'font.family': 'serif', 'font.serif': ['Times New Roman', 'Liberation Serif', 'DejaVu Serif'],
                     'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.linewidth': .7})
BLUE, RED, GRAY = '#163E60', '#B05437', '#5B6470'
years = list(range(2008, 2026))


def paths(c, top, lower):
    M, N = movement(c, top, lower), top + lower
    obs = np.array([[top, *c.top_still_present], [lower, *c.lower_still_present]])
    U = np.array([N] + expected(M, (top, lower), N)[0])
    H = np.array([[top] + expected(M, (top, 0), N)[1], [lower] + expected(M, (0, lower), N)[1]])
    low, high = np.array([[N, N]] + [np.quantile(z, [.025, .975]) for z in simulate(M, (top, lower), N)[0]]).T
    return obs, H, U, low, high


cases = [('(a) S&P 500', paths(*INDEXES['S&P 500']), (100, 400), ('S&P 100', 'Other 400'), (81, 44.5, 52)),
         ('(b) FTSE 350', paths(*INDEXES['FTSE 350']), (100, 250), ('FTSE 100', 'Other 250'), (63, 34, 25))]

fig, axes = plt.subplots(1, 2, figsize=(6.5, 3.1), sharey=True, layout='constrained')
for ax, (title, (obs, H, U, _, _), size, names, y) in zip(axes, cases):
    ax.plot(years, 100 * U / sum(size), color=GRAY, ls=':', lw=1.8, label='Uniform')
    ax.text(2025.4, y[2], 'Uniform', color='#444B55', va='center', fontsize=8)
    for g, color in enumerate((BLUE, RED)):
        ax.plot(years, 100 * obs[g] / size[g], color=color, lw=1.8)
        ax.plot(years, 100 * H[g] / size[g], color=color, ls='--', lw=1.2)
        ax.text(2025.4, y[g], names[g], color=color, va='center', fontsize=8)
    ax.set_title(title, loc='left', fontsize=9)
    ax.set(xlabel='Year end', xlim=(2007.5, 2030.5), ylim=(15, 102), xticks=[2008, 2014, 2020, 2025])
    ax.grid(axis='y', color='#E3E6EA', lw=.5)
axes[0].plot([], [], color='black', lw=1.8, label='Observed')
axes[0].plot([], [], color='black', ls='--', lw=1.2, label='Hierarchy-aware')
axes[0].legend(frameon=False, fontsize=8, loc='lower left')
axes[0].set_ylabel('Starting companies still present (%)')
fig.savefig(OUT / 'figure1.png', dpi=300)

fig, axes = plt.subplots(1, 2, figsize=(6.5, 2.9), sharey=True, layout='constrained')
for ax, (title, (obs, H, U, low, high), *_) in zip(axes, cases):
    total = obs.sum(axis=0)
    ax.axhline(0, color='black', lw=.8)
    ax.fill_between(years, low - U, high - U, color=GRAY, alpha=.14, lw=0)
    ax.plot(years, total - U, color=GRAY, ls=':', lw=1.8, label='Observed minus uniform')
    ax.plot(years, total - H.sum(axis=0), color=BLUE, ls='--', lw=1.5, label='Observed minus hierarchy-aware')
    ax.set_title(title, loc='left', fontsize=9)
    ax.set(xlabel='Year end', ylim=(-16, 60), xticks=[2008, 2014, 2020, 2025])
axes[0].set_ylabel('Difference in companies')
axes[0].legend(frameon=False, fontsize=8, loc='upper left')
fig.savefig(OUT / 'figure2.png', dpi=300)
