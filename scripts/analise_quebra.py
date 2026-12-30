"""Análise de homogeneidade relativa da estação A901 (Cuiabá). Uso: python3 -I analise_quebra.py <mt.parquet> <saida_dir>"""
import sys, json, numpy as np, pandas as pd
from scipy import stats
h = pd.read_parquet(sys.argv[1]); O = sys.argv[2]
NB = ['A902', 'A907', 'A912', 'A935', 'A944']
GAP0, GAP1 = pd.Timestamp('2019-07-12'), pd.Timestamp('2019-09-17')
m = h[h.cod.isin(['A901'] + NB)].copy(); m['d'] = m.t.dt.floor('D')
g = m.groupby(['d', 'cod']).agg(T=('temp', 'mean'), ur=('ur', 'mean'), tx=('temp', 'max'), tn=('temp', 'min'),
                                 n=('temp', 'count'), nu=('ur', 'count')).reset_index()
g.loc[g.n < 20, ['T', 'tx', 'tn']] = np.nan; g.loc[g.nu < 20, 'ur'] = np.nan
R = {}
def snht(x):
    z = (x - x.mean()) / x.std(); n = len(z)
    T = np.array([k*z[:k].mean()**2 + (n-k)*z[k:].mean()**2 for k in range(6, n-6)])
    return int(np.argmax(T)) + 6, float(T.max())
def pettitt(x):
    n = len(x); r = stats.rankdata(x); U = np.array([2*r[:k].sum() - k*(n+1) for k in range(1, n)])
    k = int(np.argmax(np.abs(U))) + 1; K = np.abs(U).max(); p = 2*np.exp(-6*K**2/(n**3+n**2)); return k, float(K), float(min(p, 1))
for v in ['T', 'ur', 'tx', 'tn']:
    p = g.pivot(index='d', columns='cod', values=v)
    an = p - p.groupby(p.index.dayofyear).transform('mean')
    out = {}
    refs = {'media_vizinhas': an[NB].mean(axis=1)} | {c: an[c] for c in NB}
    for nome, ref in refs.items():
        d = (an['A901'] - ref).dropna()
        mm = d.resample('MS').mean()[d.resample('MS').count() >= 15]
        if len(mm) < 36: continue
        k, T0 = snht(mm.values); kp, K, pp = pettitt(mm.values)
        antes, depois = d[:GAP0], d[GAP1:]
        out[nome] = dict(n_meses=len(mm), snht_quebra=str(mm.index[k].date()), snht_T0=round(T0, 1),
                         pettitt_quebra=str(mm.index[kp].date()), pettitt_p=pp,
                         salto=round(depois.mean() - antes.mean(), 2),
                         ic95=round(1.96*np.sqrt(antes.resample('MS').mean().var()/antes.resample('MS').mean().count() + depois.resample('MS').mean().var()/depois.resample('MS').mean().count()), 2),
                         n_dias_antes=int(antes.count()), n_dias_depois=int(depois.count()))
    R[v] = out
# segunda quebra após 2019?
p = g.pivot(index='d', columns='cod', values='T'); an = p - p.groupby(p.index.dayofyear).transform('mean')
d = (an['A901'] - an[NB].mean(axis=1)).dropna()[GAP1:]; mm = d.resample('MS').mean()[d.resample('MS').count() >= 15]
k, T0 = snht(mm.values); R['T_pos2019_segunda_quebra'] = dict(data=str(mm.index[k].date()), T0=round(T0, 1), n=len(mm), antes=round(mm[:k].mean(), 2), depois=round(mm[k:].mean(), 2))
json.dump(R, open(O + '/resultados/testes_quebra.json', 'w'), indent=1, ensure_ascii=False)
print(json.dumps(R, indent=1, ensure_ascii=False))
