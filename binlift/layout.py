"""The one place for the bin lift station's sizes. mm. Origin on the floor; the shelf parks with its middle at x=PARK; x towards the station, z up."""
LEVELS=(208.,350.); BENCH=750.                 # tops of the two shelf boards and of the arm's bench
COLS=(-122.,0.,122.); BIN=(120.,104.,50.); WALL=2.4; BIN_X=112.   # bin centres in the row nearest the station
TRAY_X=312.; FACE=374.; REACH=215.             # bin centre on the tray; touch face when pulled in; travel
LIMITS=dict(X=(0,REACH),Y=(-130,130),Z=(200,765)); SAFE_Z=520.    # carriage waits here while the shelf robot comes and goes
PARK=-16.; EDGE=224.; ROW2=-144.                         # front edge of shelf and bench; centre of the far row of bins, reached by turning the shelf round
STEP=2.                                        # tray sits this much lower to take a bin, higher to give one
