#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
unset PYTHONOPTIMIZE PYTHONPATH
export PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c SHA256SUMS
python3 reproduce.py > observed.txt
cmp EXPECTED.txt observed.txt
(cd legacy && python3 rebuild.py events/pyomo__pyomo-2849/start0.json events/pyomo__pyomo-2849/start1.json events/pyomo__pyomo-2849/trim0.json events/pyomo__pyomo-2849/trim1.json)
tail -n 11 observed.txt
