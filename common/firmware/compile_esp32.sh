#!/bin/sh
# Compiles the control code with the real ESP32 tools: sh common/firmware/compile_esp32.sh tower driver ...   (no names: everything)
# Needs arduino-cli with the esp32:esp32 core. Set ARDUINO_CLI if it is not on the PATH.
# On Windows, a "cannot open dependency file" error means the path is too long: set ESP32_OUT to a short folder.
A=${ARDUINO_CLI:-arduino-cli}; O=${ESP32_OUT:-common/out/esp32}; mkdir -p $O; bad=0
[ $# = 0 ] && set -- binlift tower unloader driver inspect bagger packer arm belt cart
for m in "$@"; do
  case $m in arm) S=firmware/arm_controller;; belt) S=$(dirname "$(find sorter -name '*.ino' | head -1)");; cart) S=cart/firmware/cart_controller;;
    *) S=$O/$m/machine; mkdir -p $S; cp common/firmware/machine/machine.ino common/axis_core.h $m/firmware/machine.h $S/;; esac
  if "$A" compile --fqbn esp32:esp32:esp32 --build-path "$O/$m/build" "$S" > $O/$m.txt 2>&1; then echo "ok   $m: $(grep -oE 'Sketch uses [0-9]+ bytes \([0-9]+%\)' $O/$m.txt)"; else bad=1; echo "FAIL $m"; grep -E "error" $O/$m.txt | head -8; fi
done
exit $bad
