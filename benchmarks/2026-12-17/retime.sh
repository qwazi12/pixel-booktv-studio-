#!/bin/sh
# Optional local macOS speech fixture. Run from proof directory.
set -eu
cd "$(dirname "$0")"
export PYTHONPATH="$(pwd)/../..:${PYTHONPATH:-}"
say -v Samantha -o phrase.aiff 'Light the way.'
say -v Samantha -o prefix.aiff 'Ready now.'
ffmpeg -v error -y -i phrase.aiff -af 'silenceremove=start_periods=1:start_threshold=-52dB' -ar 48000 -ac 1 light.wav
ffmpeg -v error -y -i prefix.aiff -ar 48000 -ac 1 lead.wav
ffmpeg -v error -y -i lead.wav -af atempo=0.65 slow.wav
for k in lead slow; do python3 film.py harbor.json "$k" --line "$k.wav"; done
