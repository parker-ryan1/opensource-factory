"""Writes one stop test + one range sweep per joint. Stop test: clear 1 deg before, touching 1 deg after."""
import json
stop={'J1':(130,-130,["PIN6_J1"],["P22_1","P22_2"]),'J2':(120,-25,["PIN8_SR"],["P11R"]),'J3':(70,-115,["PIN6_J31","PIN6_J32"],["P15"]),
'J4':(95,-95,["PIN6_J41","PIN6_J42"],["P20"]),'J5':(125,-125,["PIN4_J5"],["P21"])}
sweep={'J1':(-125,125,["PIN6_J1","P07"],["P04_J1","P02","P03"]),'J2':(-20,115,["P11R","P13","P12R"],["P10R","P09","PIN8_AR"]),
'J3':(-110,65,["P17","P18","P04_J3","PIN6_J31"],["P13","P14","P15"]),'J4':(-90,90,["P20","DS3235_J5"],["P17","P18","P04_J4"]),'J5':(-120,120,["P23","P24","P25"],["P21","P20"])}
for J,(hi,lo,A,B) in stop.items():
    C=[{"command":"joint.limits","params":{"joint":J,"min":lo-10,"max":hi+10}}]
    for v in (hi-1,hi+1,lo+1,lo-1):
        C+=[{"command":"joint.drive","params":{"joint":J,"value":v,"quiet":True}},{"command":"inspect.interference","params":{"bodies":A,"against":B}}]
    json.dump({"commands":C},open(f'calc/out/stop_{J}.json','w'))
    lo,hi,A,B=sweep[J]; C=[]
    n=6
    for i in range(n+1):
        C+=[{"command":"joint.drive","params":{"joint":J,"value":lo+(hi-lo)*i/n,"quiet":True}},{"command":"inspect.interference","params":{"bodies":A,"against":B}}]
    json.dump({"commands":C},open(f'calc/out/sweep_{J}.json','w'))
