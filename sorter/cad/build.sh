#!/bin/sh
# rebuilds the cell's CAD, checks for clashes, exports STEP and STL. Run from the project folder.
python sorter/cad/build_cell.py && solidcraft-cli run sorter/cad/cell.json --save sorter/cad/cell.sc --quiet && solidcraft-cli run sorter/cad/export.json --in sorter/cad/cell.sc --results --json-out sorter/out/check.json --quiet && python sorter/cad/orient_stl.py
