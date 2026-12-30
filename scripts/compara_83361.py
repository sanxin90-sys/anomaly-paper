"""Compara A901 (automática) com 83361 (convencional, Cuiabá) nos horários sinóticos 00, 12 e 18 UTC.
Uso: python3 -I compara_83361.py <mt.parquet> <c83361.parquet> <saida_dir>"""
import sys, json, numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
h = pd.read_parquet(sys.argv[1]); c = pd.read_parquet(sys.argv[2]); O = sys.argv[3]
a = h[h.cod == 'A901'][['t', 'temp', 'ur']].rename(columns={'temp': 'T'})
a = a[a.t.dt.hour.isin([0, 12, 18])]
m = a.merge(c, on='t', suffixes=('_a', '_c')).dropna()
m['hr'] = m.t.dt.hour
R = {}
def snht(x):
    z = (x - x.mean())/x.std(); n = len(z)
    T = np.array([k*z[:k].mean()**2 + (n-k)*z[k:].mean()**2 for k in range(6, n-6)]); return int(np.argmax(T))+6, float(T.max())
G0, G1 = pd.Timestamp('2019-07-12'), pd.Timestamp('2019-09-17')
fig, ax = plt.subplots(2, 1, figsize=(6.5, 4.6), sharex=True)
for i, v in enumerate(['T', 'ur']):
    m['d'+v] = m[v+'_a'] - m[v+'_c']
    mm = m.set_index('t')['d'+v].resample('MS').agg(['mean', 'count']); mm = mm[mm['count'] >= 30]['mean']
    k, T0 = snht(mm.values)
    pre = m[m.t < G0]; pos = m[m.t >= G1]
    R[v] = dict(n_meses=len(mm), quebra=str(mm.index[k].date()), T0=round(T0, 1),
                dif_antes=round(pre['d'+v].mean(), 2), dif_depois=round(pos['d'+v].mean(), 2),
                salto=round(pos['d'+v].mean() - pre['d'+v].mean(), 2),
                por_hora={int(hh): round(pos[pos.hr == hh]['d'+v].mean() - pre[pre.hr == hh]['d'+v].mean(), 2) for hh in [0, 12, 18]},
                por_ano=m.groupby(m.t.dt.year)['d'+v].mean().round(2).to_dict())
    ax[i].plot(mm.index, mm.values, '.', ms=3, color='0.3')
    for s0, s1, ss in [(m.t.min(), G0, pre), (G1, m.t.max(), pos)]:
        ax[i].hlines(ss['d'+v].mean(), s0, s1, color='#C44E52', lw=1.5)
    ax[i].axvspan(G0, G1, color='#DD8452', alpha=.3, lw=0); ax[i].axhline(0, color='0.7', lw=.6)
    ax[i].set_ylabel(['A901 − 83361, T (°C)', 'A901 − 83361, UR (pp)'][i]); ax[i].spines[['top', 'right']].set_visible(False)
fig.tight_layout(); fig.savefig(O + '/figuras/fig_A901_vs_83361.png', dpi=300)
json.dump(R, open(O + '/resultados/compara_83361.json', 'w'), indent=1)
print(json.dumps(R, indent=1))
