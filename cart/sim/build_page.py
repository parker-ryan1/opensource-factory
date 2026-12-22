"""Makes page.h (the page the robot serves) and drive.html (the same page driving a pretend robot in the browser). python cart/sim/build_page.py. Needs zig."""
import base64,os,subprocess
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); ui=open('firmware/ui.html',encoding='utf8').read()
HEAD='<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>%s</title>'
page=HEAD%'Shelf robot'+'<style>body{margin:0;padding:14px;background:#f3f5f6}@media(prefers-color-scheme:dark){body{background:#15191d}}</style></head><body>'+ui+'</body></html>'
assert ')HTML"' not in page; open('firmware/cart_controller/page.h','w',encoding='utf8',newline='\n').write('// Made by sim/build_page.py from firmware/ui.html. Do not edit here.\n#pragma once\nstatic const char PAGE[] PROGMEM = R"HTML('+page+')HTML";\n')
subprocess.run('zig c++ -w -std=c++17 -Os -s -target wasm32-wasi -mexec-model=reactor sim/wasm.cpp -o out/robot.wasm',shell=True,check=True)
w=base64.b64encode(open('out/robot.wasm','rb').read()).decode()
sim=open('sim/drive_template.html',encoding='utf8').read().replace('__HEAD__',HEAD%'Shelf robot simulator').replace('__UI__',ui).replace('__WASM__',w); open('drive.html','w',encoding='utf8',newline='\n').write(sim); print('page.h',len(page),'drive.html',len(sim),'wasm',len(w)*3//4)
