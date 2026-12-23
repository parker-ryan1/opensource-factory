#!/bin/sh
# rebuilds one machine's CAD, checks clashes and exports print files. From the project folder: sh common/cad/build.sh binlift
M=$1; R="solidcraft-cli run"; C=$M/cad; mkdir -p $M/out $M/results $M/stl $M/step $M/images
python $C/build.py | sed 's#.*[/\\]##' && $R $C/model.json --save $C/model.sc --quiet || exit 1
python common/cad/clash.py $M > $M/results/clash.txt &
solidcraft-cli snapshot --in $C/model.sc --out $M/images/machine.png >/dev/null &
$R $C/export.json --in $C/model.sc --quiet && python common/cad/orient_stl.py $M
wait; cat $M/results/clash.txt
