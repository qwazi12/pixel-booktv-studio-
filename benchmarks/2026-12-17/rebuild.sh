#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PYTHONPATH="$(pwd)/../..:${PYTHONPATH:-}"
for pack in harbor garden; do python3 film.py "$pack.json" "$pack"; done
