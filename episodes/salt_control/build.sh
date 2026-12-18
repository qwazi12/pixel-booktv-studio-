#!/bin/sh
set -eu
flat=$(python3 -m pbs build episodes/salt_run --blocking flat | tail -1 | awk '{print $NF}')
base="$(dirname "$flat")"
dest="$base/legacy"
mkdir -p "$dest"
cp "$base/mix_raw.wav" "$dest/"
printf '{"total":10}\n' > "$dest/cues.json"
python3 -m pbs build episodes/salt_control --stages video,mux --workers 3 --build-dir "$dest"
