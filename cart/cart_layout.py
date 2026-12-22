"""The one place for sizes shared by the shelf robot's CAD and sizing sums. mm. Origin on the floor under the middle of the drive axle; x forward, y left, z up."""
WHEEL_D=100.; WHEEL_W=25.; WHEEL_Y=159.; TRACK=2*WHEEL_Y
RAIL_L=480.; RAIL_Y=117.; RAIL_Z=82.                    # 2020 rails: centre line and underside
CASTER_X=190.; CASTER_H=66.; CASTER_GAP=2.              # casters hang 2 mm clear of the floor, so the drive wheels always carry the load
LINE_X=110.; LINE_Z=12.                                 # floor line sensor
SCREW=67.; STROKE=20.; PLATE_TOP=160.; PLATE_D=250.; CONE_R=90.     # four lift screws at (+-SCREW, +-SCREW); plate top when down
BODY_X=249.; BODY_Y=185.; BODY_Z=143.; CORNER=45.       # shell outside
SHELF=240.; PAD_Z=172.; LEG=20.; LEVELS=(182.,324.); LEG_TOP=400.   # shelf half-size, underside of its lifting pad
BIN=(120.,104.,50.); GRID=700.                          # sorting-cell bin; floor grid pitch
