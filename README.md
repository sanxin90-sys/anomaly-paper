# Homogeneity break at INMET station A901 (Cuiabá, Brazil) in 2019

Code for the manuscript *"A 2019 homogeneity break at the INMET automatic weather station in Cuiabá, Brazil (A901), and its effect on temperature and humidity trends"* (submitted to *Revista Brasileira de Meteorologia*).

The INMET automatic station A901 shows a step of about +1.1 °C in temperature and −8 percentage points in relative humidity relative to neighbouring stations after a data gap from 12 July to 16 September 2019. These scripts detect the break (SNHT and Pettitt tests on daily anomaly differences), estimate its size, compute raw and adjusted trends, compare A901 with the conventional station 83361 and draw the figures.

## Data

The data are not included. Download them from INMET:

- **Automatic stations**: annual zip files from the [INMET historical data portal](https://portal.inmet.gov.br/dadoshistoricos), 2002–2026. Extract the hourly CSV files for Mato Grosso (A901, A902, A907, A912, A935, A944) into one folder.
- **Conventional station 83361 (Cuiabá)**: hourly CSV from INMET's BDMEP, 2000-01-01 to 2026-02-28 (file `dados_83361_H_2000-01-01_2026-02-28.csv`).

## Requirements

Python 3.10+ with the packages in `requirements.txt`:

```
pip install -r requirements.txt
```

## Running

`run_all.sh` runs the full pipeline in order:

```
bash run_all.sh <folder_with_INMET_CSVs> <dados_83361_H_*.csv> <output_folder>
```

| Step | Script | Output |
|---|---|---|
| 1 | `scripts/carrega_inmet.py` | `mt.parquet` (all hourly records), `meta.csv` (header metadata per file) |
| 2 | `scripts/prepara_83361.py` | `c83361.parquet` (83361 at 00, 12, 18 UTC) |
| 3 | `scripts/analise_quebra.py` | `resultados/testes_quebra.json` (SNHT, Pettitt, step sizes; Table 2) |
| 4 | `scripts/snht_critico.py` | 5% critical values of the SNHT (Monte Carlo) |
| 5 | `scripts/tendencias.py` | `resultados/tendencias.json` (Table 3), adjusted daily series, annual means |
| 6 | `scripts/compara_83361.py` | `resultados/compara_83361.json` (section 3.3) |
| 7 | `scripts/diferenca_diaria.py` | `diff_daily.parquet` (A901 minus neighbour mean) |
| 8 | `scripts/ciclo_diurno.py` | `resultados/ciclo_diurno_salto.csv` (step by hour of day; section 3.2) |
| 9 | `scripts/anomalia_anual.py` | `resultados/anomalia_anual.csv` |
| 10 | `scripts/figuras_en.py` | `figuras/Figure1.png` to `Figure3.png` |

Comments and some variable names in the scripts are in Portuguese.

## Notes

- A day is valid with at least 20 hourly records, and a month with at least 15 valid days.
- The adjustment subtracts a single step, estimated against the composite of neighbours, from every day from 17 September 2019 onwards. It does not correct the gradual drift of the humidity sensor or the possible second change in 2025 discussed in the manuscript.
- Trend confidence intervals assume independent residuals.
