#!/bin/sh
# rebuilds the robot's CAD, then checks clashes, exports print files and the whole model side by side. Run from the project folder.
R="solidcraft-cli run"; C=cart/cad
python $C/build_cart.py && $R $C/cart.json --save $C/cart.sc --quiet || exit 1
$R $C/check.json --in $C/cart.sc --results --json-out cart/out/check.json --quiet & 
$R $C/export_asm.json --in $C/cart.sc --quiet &
$R $C/export.json --in $C/cart.sc --quiet && python $C/orient_stl.py
wait
python -c "
import json; r=json.load(open('cart/out/check.json'))[0]; print(r['checked'],'bodies,',r['count'],'clashes,',r['pairs_not_checked'],'unchecked')
for i in r['interferences']: print(' ',i['a'],i['b'],round(i['volume_mm3'],1),[round(x,1) for x in i['bbox']['min']+i['bbox']['max']])"
