"""Runs one cell's planned joint path on a real AR4 through Annin's Python API. Prints only, unless --live is given.
  python factory/ar4_cell.py R2                      dry run
  python factory/ar4_cell.py R2 --live COM4          moves the arm, asks before every step
NOT tested on a robot. The angles use the ROS driver's joint zeros and MK3 limits: compare each joint with your arm at low speed first.
Hands (servo, vacuum, screwdriver) are not switched here: add nano.gripper_open()/set_output() where marked."""
import json,sys,math
cell=sys.argv[1]; tr=json.load(open(f'factory/cell_{cell}.json'))['track']; live='--live' in sys.argv; last=None; bot=None
if live:
    from ARrobots.ARrobot import ARRobot
    bot=ARRobot(port=sys.argv[sys.argv.index('--live')+1])
    if not bot.connect(): sys.exit('no connection')
try:
    for t,q,label in tr:
        d=[round(math.degrees(x),2) for x in q]
        if d==last: print('      hand action here:',label); continue      # <- switch the hand here
        last=d; print(f'{t:7.1f}s {label:20}',d)
        if live:
            if input('Enter = move, q = quit: ')=='q': break
            r=bot.move_joints(d,speed=10,acc=10,dec=10)
            if isinstance(r,dict) and r.get('msg')=='error': sys.exit(f'robot error: {r}')
finally:
    if bot: bot.disconnect()
