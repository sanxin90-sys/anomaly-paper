"""Tendências brutas e ajustadas (A901 e vizinhas) e extremos. Uso: python3 -I tendencias.py <mt.parquet> <saida_dir>"""
import sys, json, numpy as np, pandas as pd
from scipy import stats
h = pd.read_parquet(sys.argv[1]); O = sys.argv[2]
Q = json.load(open(O + '/resultados/testes_quebra.json'))
GAP1 = pd.Timestamp('2019-09-17')
def diario(cod):
    s = h[h.cod == cod].set_index('t').sort_index()
    n = s.temp.resample('D').count(); nu = s.ur.resample('D').count()
    d = pd.DataFrame({'T': s.temp.resample('D').mean(), 'tx': s.temp.resample('D').max(), 'tn': s.temp.resample('D').min(), 'ur': s.ur.resample('D').mean()})
    d.loc[n < 20, ['T', 'tx', 'tn']] = np.nan; d.loc[nu < 20, 'ur'] = np.nan
    return d
def tend(d, v, a0, a1):
    s = d[v][str(a0):str(a1)]; mm = s.resample('MS').mean()[s.resample('MS').count() >= 20]
    an = mm.groupby(mm.index.month).transform(lambda x: x - x.mean())
    x = mm.index.year + (mm.index.month - .5)/12
    r = stats.linregress(x, an.values)
    # Sen
    sen = stats.theilslopes(an.values, x)[0]
    return dict(ols_dec=round(10*r.slope, 2), ic95=round(10*1.96*r.stderr, 2), sen_dec=round(10*sen, 2), n_meses=len(mm))
R = {}
c = diario('A901'); ca = c.copy()
for v in ['T', 'tx', 'tn', 'ur']:
    ca.loc[ca.index >= GAP1, v] -= Q[v]['media_vizinhas']['salto']
for a0, a1 in [(2003, 2023), (2003, 2026)]:
    for v in ['T', 'tx', 'tn', 'ur']:
        R[f'A901_bruta_{v}_{a0}_{a1}'] = tend(c, v, a0, a1); R[f'A901_ajust_{v}_{a0}_{a1}'] = tend(ca, v, a0, a1)
for cod in ['A902', 'A907', 'A912', 'A935']:
    d = diario(cod)
    for v in ['T', 'ur']: R[f'{cod}_{v}_2004_2023'] = tend(d, v, 2004, 2023)
# extremos: dias com Tmax >= 40 °C e média anual
ex = {}
for nome, d in [('bruta', c), ('ajustada', ca)]:
    y = d['2003':'2023']
    ex[nome] = dict(dias_tx40_2003_2018=int((y['2003':'2018'].tx >= 40).sum()), dias_tx40_2019_2023=int((y['2019':'2023'].tx >= 40).sum()),
                    T_med_2003_2018=round(y['2003':'2018']['T'].mean(), 2), T_med_2020_2023=round(y['2020':'2023']['T'].mean(), 2))
R['extremos'] = ex
anual = pd.DataFrame({'T_bruta': c['T'].resample('YS').mean(), 'T_ajust': ca['T'].resample('YS').mean(),
                      'ur_bruta': c['ur'].resample('YS').mean(), 'ur_ajust': ca['ur'].resample('YS').mean(),
                      'dias_validos': c['T'].resample('YS').count()})
anual.index = anual.index.year; anual.round(2).to_csv(O + '/resultados/anual_bruta_ajustada.csv')
ca.to_csv(O + '/resultados/A901_diario_ajustado.csv')
json.dump(R, open(O + '/resultados/tendencias.json', 'w'), indent=1)
for k, v in R.items(): print(k, v)
