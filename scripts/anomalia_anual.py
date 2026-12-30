"""Annual means of monthly mean-temperature anomalies (monthly base 2004-2018) for A901 raw/adjusted and the mean of four neighbours (Figure 3).
Years with fewer than 9 valid months are left blank.
Usage: python3 -I anomalia_anual.py <mt.parquet> <A901_diario_ajustado.csv> <anomalia_anual.csv>"""
import sys, numpy as np, pandas as pd
h = pd.read_parquet(sys.argv[1]); aj = pd.read_csv(sys.argv[2], index_col=0, parse_dates=True)
def diario(cod):
    s = h[h.cod == cod].set_index('t').sort_index().temp
    d = s.resample('D').mean(); d[s.resample('D').count() < 20] = np.nan; return d
def anual(d):
    m = d.resample('MS').mean()[d.resample('MS').count() >= 15]
    base = m['2004':'2018']; clim = base.groupby(base.index.month).mean()
    an = m - clim.reindex(m.index.month).values
    a = an.groupby(an.index.year).mean(); a[an.groupby(an.index.year).count() < 9] = np.nan
    return a
out = pd.DataFrame({'bruta': anual(diario('A901')), 'ajust': anual(aj['T'])})
viz = pd.concat([anual(diario(c)) for c in ['A902', 'A907', 'A912', 'A935']], axis=1).mean(axis=1)
out['viz'] = viz; out.index.name = 't'; out.round(2).to_csv(sys.argv[3])
