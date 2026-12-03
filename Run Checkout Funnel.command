#!/bin/bash
set -euo pipefail

if [[ $# -gt 1 || ( $# -eq 1 && "$1" != "--no-open" ) ]]; then
    printf 'Usage: %s [--no-open]\n' "$0" >&2
    exit 2
fi

cd "$(dirname "$0")"
python_bin="${CHECKOUT_PYTHON:-python3}"
if ! "$python_bin" -c 'import matplotlib' >/dev/null 2>&1; then
    if [[ -z "${CHECKOUT_PYTHON:-}" && -x /opt/anaconda3/bin/python3 ]] &&
       /opt/anaconda3/bin/python3 -c 'import matplotlib' >/dev/null 2>&1; then
        python_bin=/opt/anaconda3/bin/python3
    else
        printf 'This launcher needs Python with Matplotlib. Install it with %s -m pip install matplotlib.\n' "$python_bin" >&2
        exit 1
    fi
fi

export MPLCONFIGDIR="${MPLCONFIGDIR:-"$PWD/.cache/matplotlib"}"
mkdir -p "$MPLCONFIGDIR"
"$python_bin" run_funnel.py
"$python_bin" make_chart.py
"$python_bin" run_funnel.py --bigquery-sql > results/checkout_bigquery.sql

printf 'Chart: %s/results/checkout-funnel.png\n' "$PWD"
printf 'BigQuery query: %s/results/checkout_bigquery.sql\n' "$PWD"
if [[ "${1:-}" != "--no-open" && "$(uname -s)" == "Darwin" ]]; then
    open "results/checkout-funnel.png"
fi
