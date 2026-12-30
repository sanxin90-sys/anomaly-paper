"""Daily anomaly differences A901 minus the mean of neighbours (A902, A907, A912, A935, A944), for Figure 1.
Usage: python3 -I diferenca_diaria.py <mt.parquet> <diff_daily.parquet>"""
import sys, numpy as np, pandas as pd
h = pd.read_parquet(sys.argv[1]); NB = ['A902', 'A907', 'A912', 'A935', 'A944']
m = h[h.cod.isin(['A901'] + NB)].copy(); m['d'] = m.t.dt.floor('D')
g = m.groupby(['d', 'cod']).agg(T=('temp', 'mean'), ur=('ur', 'mean'), td=('td', 'mean'), tx=('temp', 'max'), tn=('temp', 'min'),
                                 n=('temp', 'count'), nu=('ur', 'count')).reset_index()
g.loc[g.n < 20, ['T', 'tx', 'tn', 'td']] = np.nan; g.loc[g.nu < 20, 'ur'] = np.nan
out = {}
for v in ['T', 'ur', 'td', 'tx', 'tn']:
    p = g.pivot(index='d', columns='cod', values=v)
    an = p - p.groupby(p.index.dayofyear).transform('mean')
    out[v] = an['A901'] - an[NB].mean(axis=1)
pd.DataFrame(out).dropna(how='all').to_parquet(sys.argv[2])
