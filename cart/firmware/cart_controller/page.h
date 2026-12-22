// Made by sim/build_page.py from firmware/ui.html. Do not edit here.
#pragma once
static const char PAGE[] PROGMEM = R"HTML(<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Shelf robot</title><style>body{margin:0;padding:14px;background:#f3f5f6}@media(prefers-color-scheme:dark){body{background:#15191d}}</style></head><body><style>
.rb{--ink:#1d2126;--mut:#5c6570;--line:#d3d8dd;--card:#fff;--acc:#b9560a;--bad:#b3261e;font:16px/1.4 system-ui,sans-serif;color:var(--ink);max-width:420px;margin:0 auto}
@media(prefers-color-scheme:dark){.rb{--ink:#eceff2;--mut:#a3adb8;--line:#3d454e;--card:#20252b;--acc:#f09a4a;--bad:#ff8a80}}
.rb *{box-sizing:border-box}.rb p{margin:0 0 10px}.rb .top{display:flex;gap:10px;align-items:center;margin-bottom:8px}.rb .top b{flex:1;font-size:18px}
.rb button{font:inherit;color:inherit;background:var(--card);border:1px solid var(--line);border-radius:8px;min-height:44px;padding:0 14px;cursor:pointer}.rb button:disabled{opacity:.4;cursor:default}
.rb button:focus-visible,.rb .pad:focus-visible{outline:3px solid var(--acc);outline-offset:2px}.rb .stop{background:#b3261e;color:#fff;border-color:#b3261e;font-weight:700;padding:0 26px}
.rb .grid{display:grid;gap:4px;margin:0 0 10px}.rb .grid button{padding:0;min-height:46px;font-size:13px;color:var(--mut)}.rb .grid .s{background:#2f5f9e;color:#fff}.rb .grid .r{border:3px solid var(--acc);color:var(--ink);font-weight:700}.rb .grid .r.s{color:#fff}.rb .grid .p{outline:3px solid var(--ink)}
.rb .row{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px}.rb .row button{flex:1 1 90px}.rb .pad{width:180px;height:180px;border-radius:50%;border:1px solid var(--line);background:var(--card);margin:0 auto;position:relative;touch-action:none}.rb .knob{position:absolute;width:64px;height:64px;left:57px;top:57px;border-radius:50%;background:var(--acc)}
.rb .msg{min-height:1.4em;color:var(--mut)}.rb .msg.bad{color:var(--bad);font-weight:600}.rb h2{font-size:15px;margin:14px 0 6px}
</style>
<div class="rb">
<div class="top"><b id="st">Connecting</b><span id="bt"></span><button class="stop" id="stop">Stop</button></div>
<p class="msg" id="msg" role="status"></p>
<h2>Floor</h2><div class="grid" id="grid"></div>
<div class="row"><button id="go">Go here</button><button id="fetch">Fetch shelf</button><button id="put">Put shelf here</button></div>
<div class="row"><button id="home">Robot is here</button><button id="turn">Facing →</button><button id="mark">Shelf on/off</button></div>
<div class="row"><button id="up">Lift up</button><button id="down">Lift down</button><button id="reset">Reset</button></div>
<h2>Drive by hand</h2><div class="pad" id="pad" tabindex="0" role="application" aria-label="Drive: drag, or use the arrow keys"><div class="knob" id="knob"></div></div>
</div>
<script>
(()=>{const $=i=>document.getElementById(i),send=window.ROBOT_SEND||(c=>fetch('/cmd',{method:'POST',headers:{'X-Robot':'1','Content-Type':'text/plain'},body:c}).then(r=>r.text()));
let W=0,H=0,cells='',pick=null,face=0,at=[-1,-1,0],err='',errT=0,vx=0,wz=0,held=false,keys={};const arrows='→↑←↓';
async function say(c){try{const r=await send(c);if(r.startsWith('ERR')){err=r.slice(4);errT=Date.now()}else err='';return r}catch(e){$('st').textContent='No connection';return ''}}
function draw(){const g=$('grid');if(g.children.length!=W*H||g.dataset.w!=W){g.dataset.w=W;g.style.gridTemplateColumns=`repeat(${W},1fr)`;g.innerHTML='';for(let y=H-1;y>=0;y--)for(let x=0;x<W;x++){const b=document.createElement('button');b.dataset.c=x+' '+y;b.onclick=()=>{pick=[x,y];draw()};g.append(b)}}
 for(const b of g.children){const[x,y]=b.dataset.c.split(' ').map(Number),s=cells[y*W+x]=='1',r=x==at[0]&&y==at[1];b.className=(s?'s ':'')+(r?'r ':'')+(pick&&pick[0]==x&&pick[1]==y?'p':'');b.textContent=(r?arrows[at[2]]+' ':'')+(s?'Shelf':r?'':x+','+y);b.setAttribute('aria-label',`cell ${x},${y}${s?', shelf':''}${r?', robot':''}`)}
 for(const k of['go','fetch','put','home','mark'])$(k).disabled=!pick}
const P=()=>pick.join(' ');$('go').onclick=()=>say('GO '+P());$('fetch').onclick=()=>say('FETCH '+P());$('put').onclick=()=>say('PUT '+P());$('home').onclick=()=>say('HOME '+P()+' '+face);$('turn').onclick=()=>{face=(face+1)%4;$('turn').textContent='Facing '+arrows[face]};
$('mark').onclick=()=>say(`SHELF ${P()} ${cells[pick[1]*W+pick[0]]=='1'?0:1}`);$('up').onclick=()=>say('LIFT UP');$('down').onclick=()=>say('LIFT DOWN');$('reset').onclick=()=>say('RESET');$('stop').onclick=()=>{release();say('STOP')};
const pad=$('pad'),kn=$('knob');function show(x,y){kn.style.transform=`translate(${x*58}px,${-y*58}px)`;vx=y*.4;wz=-x*1.5;held=true}function release(){if(!held)return;held=false;vx=wz=0;kn.style.transform='';say('DRIVE 0 0')}
pad.onpointerdown=pad.onpointermove=e=>{if(e.type=='pointerdown')pad.setPointerCapture(e.pointerId);else if(!pad.hasPointerCapture(e.pointerId))return;const r=pad.getBoundingClientRect();let x=(e.clientX-r.left)/90-1,y=1-(e.clientY-r.top)/90,m=Math.hypot(x,y);if(m>1){x/=m;y/=m}show(Math.abs(x)<.12?0:x,Math.abs(y)<.12?0:y)};pad.onpointerup=pad.onpointercancel=pad.onlostpointercapture=release;
const kd={ArrowUp:1,ArrowDown:1,ArrowLeft:1,ArrowRight:1},kk=()=>{const y=(keys.ArrowUp?1:0)-(keys.ArrowDown?1:0),x=(keys.ArrowRight?1:0)-(keys.ArrowLeft?1:0);x||y?show(x*.6,y*.8):release()};pad.onkeydown=e=>{if(kd[e.key]){keys[e.key]=1;kk();e.preventDefault()}};pad.onkeyup=e=>{if(kd[e.key]){keys[e.key]=0;kk()}};pad.onblur=()=>{keys={};release()};addEventListener('blur',release);document.addEventListener('visibilitychange',()=>{if(document.hidden)release()});
let busy=false;setInterval(async()=>{if(!held||busy)return;busy=true;await say(`DRIVE ${vx.toFixed(3)} ${wz.toFixed(3)}`);busy=false},100);
async function poll(){try{const s=await send('STATUS'),m=await send('MAP'),q=s.split(' '),k=m.split(' ');at=[+q[2],+q[3],+q[4]];W=+k[1];H=+k[2];cells=k[3]||'';const name={IDLE:'Ready',MANUAL:'By hand',RUN:'Working',FAULT:'Stopped'}[q[1]]||'?';$('st').textContent=name+(s.includes(' SHELF')?' · carrying':'');$('bt').textContent=q[8]+' V';
 if(Date.now()-errT>5000)err='';$('msg').textContent=err||s.split(' NOTE ')[1]||'';$('msg').className='msg'+(err||q[1]=='FAULT'?' bad':'');draw()}catch(e){$('st').textContent='No connection'}setTimeout(poll,250)}poll()})();
</script>
</body></html>)HTML";
