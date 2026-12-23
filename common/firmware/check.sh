#!/bin/sh
# compiles machine.ino for every machine against stand-in headers, to catch mistakes. It does not replace compiling with the real ESP32 tools.
mkdir -p common/out; if command -v zig >/dev/null; then CC="zig c++ -w"; else CC="g++ -w"; fi; bad=0
for h in */firmware/machine.h; do m=${h%%/*}; $CC -std=c++20 -Icommon/firmware/host_test -Icommon -I$m/firmware -x c++ -c common/firmware/machine/machine.ino -o common/out/ino.o && echo "$m: compiles" || bad=1; done; exit $bad
