#!/bin/sh
# Rebuilds the FreeCAD robot and runs every test. sh run_all.sh EXPORT 'FreeCAD folder'/bin/python.exe      (about 1 to 2 hours)
cd "$(dirname "$0")" && X="$1" && PY="$2" || exit 1
"$PY" test_solids.py "$X" && "$PY" build.py "$X" && "$PY" colour.py && "$PY" test_overlap.py "$X"
rm -rf "$X/motion"; "$PY" test_motion.py "$X" 0/2 & "$PY" test_motion.py "$X" 1/2; wait; "$PY" test_motion.py "$X" merge
"$PY" test_linkage.py "$X"; "$PY" test_fem_check.py "$X"; "$PY" test_strength.py "$X"; "$PY" summary.py; "$PY" pictures.py "$X"
