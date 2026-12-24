#!/bin/sh
# Exports a saved copy of the design to exact solids and meshes, part by part (the whole robot at once runs out of memory).
# sh export.sh EXPORT 'CAD COMMAND'     EXPORT/project holds the design's files; CAD COMMAND is the 3D Builds command line tool, e.g. 'node path/to/cli.mjs'
set -e
X="$1"; export X CAD="$2"; HERE="$(dirname "$0")"; mkdir -p "$X/step" "$X/out"; python "$HERE/list_bodies.py" "$X"
$CAD "$X/project" --places > "$X/places.txt"
ls "$X/project" | sed -n 's/^\(zz[0-9]*\)\.asm\.txt$/\1/p' | xargs -P 2 -I{} sh -c '
  test -s "$X/step/{}.step" || $CAD "$X/project" --only {}.asm --step "$X/step/{}.step" > "$X/step/{}.log" 2>&1
  test -s "$X/out/{}.stl"   || $CAD "$X/project" --only {}.asm --stl  "$X/out/{}.stl"   > "$X/out/{}.log" 2>&1'
echo "$(ls "$X"/step/*.step | wc -l) solids, $(ls "$X"/out/zz*.stl | wc -l) meshes"
