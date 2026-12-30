"""English figures for the RBMet submission (17 cm wide, 300 dpi, 8-pt text).
Usage: python3 -I figuras_en.py <diff_daily.parquet> <anomalia_anual.csv> <mt.parquet> <c83361.parquet> <out_dir>"""
import sys, numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.size': 8, 'font.family': 'DejaVu Sans', 'axes.linewidth': .6})
dd = pd.read_parquet(sys.argv[1]); an = pd.read_csv(sys.argv[2]); O = sys.argv[5]
G0, G1 = pd.Timestamp('2019-07-12'), pd.Timestamp('2019-09-17')
W = 17.0/2.54
def panel(ax, mm, pre, pos, lab):
    ax.plot(mm.index, mm.values, '.', ms=2.5, color='0.3')
    for s0, s1, v in [(mm.index.min(), G0, pre), (G1, mm.index.max(), pos)]:
        ax.hlines(v, s0, s1, color='#C44E52', lw=1.3)
    ax.axvspan(G0, G1, color='#DD8452', alpha=.35, lw=0); ax.axhline(0, color='0.7', lw=.5)
    ax.set_ylabel(lab); ax.spines[['top', 'right']].set_visible(False)
# Fig 1
fig, ax = plt.subplots(2, 1, figsize=(W, 3.9), sharex=True)
for i, (v, lab) in enumerate([('T', 'Temperature diff. (°C)'), ('ur', 'RH diff. (p.p.)')]):
    s = dd[v].dropna(); c = s.resample('MS').count(); mm = s.resample('MS').mean()[c >= 15]
    pre, pos = s[:G0].mean(), s[G1:].mean(); print('fig1', v, round(pre, 2), round(pos, 2))
    panel(ax[i], mm, pre, pos, lab)
fig.tight_layout(); fig.savefig(O + '/Figure1.png', dpi=300); plt.close(fig)
# Fig 3 (annual anomalies)
fig, ax = plt.subplots(figsize=(W, 2.6))
ax.plot(an.t, an.bruta, 'o-', ms=3, lw=1, color='#C44E52', label='A901, raw')
ax.plot(an.t, an.ajust, 's-', ms=3, lw=1, color='#4C72B0', label='A901, adjusted')
ax.plot(an.t, an.viz, '^--', ms=3, lw=1, color='0.45', label='Mean of neighbours')
ax.axvspan(2019 - .5, 2019 + .5, color='#DD8452', alpha=.25, lw=0); ax.axhline(0, color='0.7', lw=.5)
ax.set_ylabel('Annual anomaly (°C)'); ax.legend(frameon=False, loc='upper left'); ax.spines[['top', 'right']].set_visible(False)
fig.tight_layout(); fig.savefig(O + '/Figure3.png', dpi=300); plt.close(fig)
# Fig 2 (A901 vs conventional 83361)
h = pd.read_parquet(sys.argv[3], columns=['cod', 't', 'temp', 'ur']); c = pd.read_parquet(sys.argv[4])
a = h[(h.cod == 'A901') & h.t.dt.hour.isin([0, 12, 18])][['t', 'temp', 'ur']].rename(columns={'temp': 'T'})
m = a.merge(c, on='t', suffixes=('_a', '_c')).dropna()
fig, ax = plt.subplots(2, 1, figsize=(W, 3.9), sharex=True)
for i, (v, lab) in enumerate([('T', 'A901 − 83361, T (°C)'), ('ur', 'A901 − 83361, RH (p.p.)')]):
    m['d'] = m[v + '_a'] - m[v + '_c']; s = m.set_index('t')['d'].sort_index()
    g = s.resample('MS').agg(['mean', 'count']); mm = g[g['count'] >= 30]['mean']
    panel(ax[i], mm, s[:G0].mean(), s[G1:].mean(), lab)
fig.tight_layout(); fig.savefig(O + '/Figure2.png', dpi=300); plt.close(fig)
