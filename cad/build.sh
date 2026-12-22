#!/bin/sh
# regenerate and rebuild the CAD model
python cad/build_arm.py && solidcraft-cli run cad/arm.json --save cad/arm_parts.sc --json-out cad/run.json --quiet
