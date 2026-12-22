"""STEP + STL per part number. Printed parts are laid on their print face."""
import json
# outward normal of the face that goes on the print bed
PF={'P02':'-Z','P04_J1':'+Z','P08':'-Z','P10R':'-Z','P10L':'-Z','P12R':'-X','P12L':'-X','P13':'-X','P18':'-Y','P19':'-X','P20':'+X','P21':'+X','P24':'-X','P25':'+Z','P26':'-Z','P27':'+Z','P28':'+Z','P29':'-Z','P30':'-Z','P31':'-Z'}
N={'P01':'base_plate','P02':'base_housing','P03':'J1_servo_shelf','P04_J1':'bearing_cap','P05_J1':'output_coupler','P06_1':'roller_pin','P07':'track_disc','P08':'turret_hub','P09':'turret_deck','P10R':'shoulder_housing_R','P10L':'shoulder_housing_L','P11R':'shoulder_yoke_plate','P12R':'upperarm_spacer','P13':'upperarm_web','P14':'elbow_plate_drive','P15':'elbow_plate_idler','P16_J3':'idler_stub','P17':'forearm_plate_drive','P18':'forearm_plate_idler','P19':'forearm_spacer','P20':'wrist_yoke','P21':'roll_bearing_cap','P22_1':'J1_stop_post','P23':'tool_flange','P24':'gripper_body','P25':'gripper_cover','P26':'pinion_24T_m1','P27':'jaw_R','P28':'jaw_L','P29':'electronics_box','P30':'electronics_lid','P31':'cable_saddle'}
json.dump({f"{b.split('_')[0]}_{N[b]}":PF.get(b,'-Z') for b in N},open('calc/out/orient.json','w'))
ks=list(N); jobs=[ks[i::3] for i in range(3)]
for i,j in enumerate(jobs):
    C=[]
    for b in j:
        nm=f"{b.split('_')[0]}_{N[b]}"
        C.append({"command":"file.export_step","params":{"path":f"step/{nm}.step","bodies":[b]}})
        C.append({"command":"file.export_stl","params":{"path":f"stl/{nm}.stl","bodies":[b]}})
    json.dump({"commands":C},open(f'calc/out/exp{i}.json','w'))
