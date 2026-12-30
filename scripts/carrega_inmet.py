"""Lê todos os CSV horários do INMET de uma pasta e grava um parquet longo.
Uso: python3 -I carrega_inmet.py <pasta_csv> <saida.parquet> <saida_meta.csv>"""
import sys, glob, os, re
import numpy as np, pandas as pd
src, out, outm = sys.argv[1:4]
COLS = {"PRECIPITA": "prec", "BULBO SECO": "temp", "PONTO DE ORVALHO": "td",
        "UMIDADE RELATIVA DO AR": "ur", "UMIDADE REL. MAX": "urmax_h", "UMIDADE REL. MIN": "urmin_h",
        "TEMPERATURA M\u00c1XIMA": "tmax_h", "TEMPERATURA M\u00cdNIMA": "tmin_h", "RADIACAO": "rad", "VENTO, VELOCIDADE": "vento",
        "PRESSAO ATMOSFERICA AO NIVEL": "pres"}
frames, meta = [], []
for f in sorted(glob.glob(os.path.join(src, "*.CSV"))):
    with open(f, encoding="latin-1") as fh:
        head = [next(fh).strip() for _ in range(8)]
    md = {l.split(";")[0].rstrip(":"): l.split(";")[1] for l in head}
    cod = [v for k, v in md.items() if "CODIGO" in k][0]
    lat = float([v for k, v in md.items() if "LATITUDE" in k][0].replace(",", "."))
    lon = float([v for k, v in md.items() if "LONGITUDE" in k][0].replace(",", "."))
    alt = float([v for k, v in md.items() if "ALTITUDE" in k][0].replace(",", "."))
    nome = [v for k, v in md.items() if k.startswith("ESTA")][0]
    ano = int(re.findall(r"(\d{4})\.CSV$", f, re.I)[0])
    meta.append(dict(cod=cod, nome=nome, ano=ano, lat=lat, lon=lon, alt=alt, arquivo=os.path.basename(f)))
    df = pd.read_csv(f, sep=";", decimal=",", skiprows=8, encoding="latin-1", na_values=["-9999", "-9999,0", ""], dtype=str)
    c0, c1 = df.columns[:2]
    use = {}
    for c in df.columns[2:]:
        u = c.upper()
        for k, v in COLS.items():
            if u.startswith(k) or (k in u and v not in use.values()):
                if v not in use.values(): use[c] = v
                break
    d = df[list(use)].rename(columns=use).apply(lambda s: pd.to_numeric(s.str.replace(",", "."), errors="coerce"))
    data = df[c0].str.replace("/", "-"); hora = df[c1].str.extract(r"(\d{2})")[0]
    d.insert(0, "t", pd.to_datetime(data + " " + hora + ":00", errors="coerce"))
    d.insert(0, "cod", cod)
    d = d.replace(-9999, np.nan)
    frames.append(d)
h = pd.concat(frames, ignore_index=True).dropna(subset=["t"]).drop_duplicates(["cod", "t"])
h.to_parquet(out, index=False); pd.DataFrame(meta).to_csv(outm, index=False)
print(h.shape, h.cod.nunique())
