#!/bin/sh
# builds and runs the shared motion controller's tests. Needs zig or g++. Run from the project folder.
mkdir -p common/out; if command -v zig >/dev/null; then CC="zig c++ -w"; else CC=g++; fi
$CC -std=c++17 -O2 common/test/test.cpp -o common/out/test.exe && common/out/test.exe
