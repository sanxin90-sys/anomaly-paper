#!/usr/bin/env bash
# Usage: bash run_all.sh <folder_with_INMET_CSVs> <dados_83361_H_*.csv> <output_folder>
set -euo pipefail
CSV="$1"; C83361="$2"; OUT="$3"; S="$(cd "$(dirname "$0")" && pwd)/scripts"
mkdir -p "$OUT/resultados" "$OUT/figuras"
python3 -I "$S/carrega_inmet.py" "$CSV" "$OUT/mt.parquet" "$OUT/meta.csv"
python3 -I "$S/prepara_83361.py" "$C83361" "$OUT/c83361.parquet"
python3 -I "$S/analise_quebra.py" "$OUT/mt.parquet" "$OUT"
python3 -I "$S/snht_critico.py"
python3 -I "$S/tendencias.py" "$OUT/mt.parquet" "$OUT"
python3 -I "$S/compara_83361.py" "$OUT/mt.parquet" "$OUT/c83361.parquet" "$OUT"
python3 -I "$S/diferenca_diaria.py" "$OUT/mt.parquet" "$OUT/diff_daily.parquet"
python3 -I "$S/ciclo_diurno.py" "$OUT/mt.parquet" "$OUT/resultados/ciclo_diurno_salto.csv"
python3 -I "$S/anomalia_anual.py" "$OUT/mt.parquet" "$OUT/resultados/A901_diario_ajustado.csv" "$OUT/resultados/anomalia_anual.csv"
python3 -I "$S/figuras_en.py" "$OUT/diff_daily.parquet" "$OUT/resultados/anomalia_anual.csv" "$OUT/mt.parquet" "$OUT/c83361.parquet" "$OUT/figuras"
