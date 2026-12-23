"""The storage tower's sizes: the bin lift's, with a fixed rack of 6 levels and 5 columns. mm"""
import importlib.util as _I,os as _o; _s=_I.spec_from_file_location('lift_layout',_o.path.join(_o.path.dirname(_o.path.abspath(__file__)),'..','binlift','layout.py')); _m=_I.module_from_spec(_s); _s.loader.exec_module(_m); globals().update({k:v for k,v in vars(_m).items() if k[0]!='_'})
LEVELS=tuple(208.+100*i for i in range(6)); COLS=(-244.,-122.,0.,122.,244.); BIN_X=154.; BENCH=9999.; SAFE_Z=520.
