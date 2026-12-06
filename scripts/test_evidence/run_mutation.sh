#!/bin/sh
# Mutation testing for one package module, inside a Linux container (mutmut needs fork(), which
# Windows lacks). The repository is mounted read-only and copied, so nothing on the host changes.
#   run_mutation.sh <package-dir> <module path inside it> <test path inside it>
# e.g. run_mutation.sh dawacheck dawacheck/price_basis.py tests/test_price_basis.py
set -e
PKG="$1"; MOD="$2"; TESTS="$3"
mkdir -p /tmp/work && cp -r "/packages/$PKG" /tmp/work/ && cd "/tmp/work/$PKG"
pip install --quiet --target /tmp/tools mutmut==2.5.1 pytest pytest-asyncio 2>&1 | tail -3
export PYTHONPATH="/tmp/work/$PKG:/tmp/tools" MAIL_TRANSPORT=disabled GROQ_API_KEY=
python -m pytest -q -p no:cacheprovider "$TESTS" 2>&1 | tail -2
python -m mutmut run --paths-to-mutate "$MOD" --runner "python -m pytest -x -q -p no:cacheprovider $TESTS" --no-progress || true
python -m mutmut results > /out/${PKG}_$(basename "$MOD" .py).txt || true
python -m mutmut junitxml > /out/${PKG}_$(basename "$MOD" .py).xml || true
echo done
