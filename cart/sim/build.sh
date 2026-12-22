#!/bin/sh
# builds and runs the robot's tests on this PC. Needs zig or g++. Run from the project folder.
if command -v zig >/dev/null; then CC="zig c++ -w"; else CC=g++; fi
$CC -std=c++17 -O2 cart/sim/test.cpp -o cart/out/test.exe && cart/out/test.exe "$@"
