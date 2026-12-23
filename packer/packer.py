"""Runs the box packing cell. python packer/packer.py COM6 home | run 5     (needs: pip install pyserial)
run 5 makes five boxes: lay a flat blank in the posts when the light comes on, then put the goods in the open box and press FILLED."""
import os,sys; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../common/sim']
from shop import Trouble,Usb
DOWN=209.; FILL=260.; LABEL_AT=775.; LABEL=60.; OUT=930.                     # plunger travel; slide at the filling place, where the label's edge meets the box, and at the end; label length
class Packer:
    def __init__(s,m): s.m=m
    def home(s): s.m.go('HOME',180)
    def person(s,i,want,what,limit=900):
        """lights the lamp until an input changes; a person does this step"""
        t=0; s.m.set(0,1)
        while s.m.inputs()[i]!=want:
            s.m.pause(.5); t+=.5
            if t>limit: s.m.set(0,0); raise Trouble(f'waited too long for someone to {what}')
        s.m.set(0,0); s.m.pause(1.)                                            # a moment to take hands away
    def align(s):
        """winds the label strip on to the next gap, so the next label starts at the edge"""
        m=s.m; t=float(next(x[1:] for x in m.do('STATUS').split() if x[0]=='T'))
        if t>3500: m.go('HOME',180); t=0.
        if m.inputs()[0]: return
        if 'nothing' in m.go(f'PROBE T{t+LABEL+10:.2f} F40'): raise Trouble('no label gap found: the roll is empty, torn or off its track')
    def box(s):
        m=s.m; s.align(); s.person(1,True,'lay a blank in the posts'); m.go(f'MOVE P{DOWN}'); m.pause(.5); m.go('MOVE P0')
        if m.inputs()[1]: raise Trouble('the blank is still in the posts: it was not pushed through')
        m.go(f'MOVE S{FILL} F80'); m.pause(.2)
        if not m.inputs()[3]: raise Trouble('no box at the filling place: it jammed or came apart')
        s.person(2,True,'fill the box and press FILLED'); t=float(next(x[1:] for x in m.do('STATUS').split() if x[0]=='T'))
        m.go(f'MOVE S{LABEL_AT} F80'); m.go(f'MOVE S{LABEL_AT+LABEL} T{t+LABEL} F60'); m.go(f'MOVE S{OUT} F80')      # box and label move at the same speed while it goes on
        m.go('MOVE S0')
        if m.inputs()[3]: raise Trouble('a box is still at the filling place')
if __name__=='__main__':
    a=sys.argv[1:]
    if len(a)<2: sys.exit(__doc__)
    p=Packer(Usb(a[0]))
    try:
        if a[1]=='home': p.home()
        else:
            for i in range(int(a[2])): p.box(); print('box',i+1,'done')
    except Trouble as e: sys.exit(f'STOPPED: {e}')
