"""Converts the INMET conventional-station CSV (83361, Cuiabá) to parquet with columns t, T, ur.
Usage: python3 -I prepara_83361.py <dados_83361_H_*.csv> <c83361.parquet>"""
import sys, pandas as pd
c = pd.read_csv(sys.argv[1], sep=';', skiprows=10, na_values=['null'], dtype=str)
t = pd.to_datetime(c['Data Medicao'] + c['Hora Medicao'].str.zfill(4), format='%Y-%m-%d%H%M')
out = pd.DataFrame({'t': t,
                    'T': pd.to_numeric(c['TEMPERATURA DO AR - BULBO SECO, HORARIA(°C)'].str.replace(',', '.'), errors='coerce'),
                    'ur': pd.to_numeric(c['UMIDADE RELATIVA DO AR, HORARIA(%)'].str.replace(',', '.'), errors='coerce')})
out = out[out.t.dt.hour.isin([0, 12, 18])].dropna(how='all', subset=['T', 'ur']).reset_index(drop=True)
out.to_parquet(sys.argv[2]); print(len(out), 'rows')
