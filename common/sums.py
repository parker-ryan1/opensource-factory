"""Small engineering sums shared by the machines. Every check prints its number and limit; failures are counted."""
import math,sys
bad=0
def need(name,got,op,lim,unit=''):
    global bad; ok=got>=lim if op=='>=' else got<=lim; bad+=not ok; print(f"{'ok  ' if ok else 'FAIL'} {name}: {got:.2f} {unit} (needs {op} {lim:.2f})")
def screw_torque(F,d,lead,mu=.2):
    """Nm to raise F newtons on a trapezoid screw, mean diameter d mm"""
    c=mu/math.cos(math.radians(15)); return F*d/2000*(lead+math.pi*c*d)/(math.pi*d-c*lead)
def holds(d,lead,mu): return math.degrees(math.atan(mu/math.cos(math.radians(15))))-math.degrees(math.atan(lead/math.pi/d))     # degrees to spare before the load turns the screw
def whip_rpm(root,L,k=1.2e8): return k*root/L**2
def buckle(root,L,E=2e5): return math.pi**2*E*math.pi*root**4/64/L**2
def deflect(F,L,E,I): return F*L**3/48/E/I            # simply supported, load in the middle
def end():
    print('all sums pass' if not bad else f'{bad} FAILED'); sys.exit(bad>0)
