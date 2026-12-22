#!/bin/sh
# Builds both firmwares as PC programs for the simulation. Prefers zig (native Windows program, about 100x quicker to talk to than a Cygwin one), else g++.
cd "$(dirname "$0")/firmware/host_test" || exit 1
if command -v zig >/dev/null; then CC="zig c++ -w"; else CC=g++; fi
$CC -std=gnu++17 -O2 -I../../../firmware/host_test arm_sim.cpp -o ../../out/arm_sim.exe && $CC -std=gnu++17 -O2 -I. belt_sim.cpp -o ../../out/belt_sim.exe
