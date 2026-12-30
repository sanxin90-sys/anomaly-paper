"""Hour-by-hour size of the 2019 step: A901 minus the mean of neighbours (A902, A907, A912, A935, A944),
using hourly anomalies relative to the day-of-year and hour climatology, mean after 17 Sep 2019 minus mean before 12 Jul 2019.
Usage: python3 -I ciclo_diurno.py <mt.parquet> <ciclo_diurno_salto.csv>"""
import sys, pandas as pd
h = pd.read_parquet(sys.argv[1], columns=['cod', 't', 'temp', 'ur']); NB = ['A902', 'A907', 'A912', 'A935', 'A944']
G0, G1 = pd.Timestamp('2019-07-12'), pd.Timestamp('2019-09-17'); out = {}
for v in ['temp', 'ur']:
    p = h[h.cod.isin(['A901'] + NB)].pivot_table(index='t', columns='cod', values=v)
    an = p - p.groupby([p.index.dayofyear, p.index.hour]).transform('mean')
    d = (an['A901'] - an[NB].mean(axis=1)).dropna()
    out[v] = d[G1:].groupby(d[G1:].index.hour).mean() - d[:G0].groupby(d[:G0].index.hour).mean()
r = pd.DataFrame(out).round(2); r.index.name = 'hour_utc'; r.to_csv(sys.argv[2]); print(r.to_string())
