#!/bin/sh
# Builds the simulator. Needs zig (or g++) and MuJoCo 4.2.0: set MUJOCO to its folder.
M=${MUJOCO:-$HOME/.cache/robot-tools/mujoco-4.2.0}; command -v cygpath >/dev/null && M=$(cygpath -m "$M"); O=humanoid/out; mkdir -p $O
if command -v zig >/dev/null; then CC="zig c++ -w -Wno-nullability-completeness"; else CC=g++; fi
cp -u "$M"/bin/mujoco.dll $O/ 2>/dev/null; L="$M/lib/mujoco.lib"; [ -f "$L" ] || L="-L$M/lib -lmujoco -Wl,-rpath,$M/lib"
$CC -std=c++17 -O3 -fno-math-errno -mavx2 -mfma -I"$M/include" ${1:-humanoid/sim/main.cpp} $L -o $O/${2:-sim}.exe
