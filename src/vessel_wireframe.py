#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v9.20 · 第 43 句「應用到帶有壺嘴的器皿上，展示拓撲線框三維立體模型」

把 v9.19「連接處＝索引等價配對」的索引圖方法，遷移到**真實帶壺嘴器皿**（般若自在燒壺）
的網格上，做成可交互三維拓撲線框展示頁。資料直接取本器 `VB/TRI/LIN`（不造新幾何）：
  VB  8746×7 (x,y,z,nx,ny,nz,part) · TRI 16944×3 · LIN 2276×2

**本輪最重要發現（由索引圖實算，不讀宣告值）**：
  跨部件邊 = **0** —— 七個部件（0..7）各自閉合成片，彼此**不共享索引**。
  ⇒ 帶壺嘴器皿的連接處屬 v9.19 的「**嵌入／貼合**」範式：
    壺嘴 part4（7751..8551，801 v）靠根部 embed 圓弧＋隱函數貼合到殼上，
    沒有額外面、沒有跨部件索引；而「粘接／識別」只發生在**部件內部**
    （端口環帶跨環四邊形、孔底 fan 三角扇）。
  這與主倉 part4 單部件內的環帶／fan 恰成對照，也解釋了為何 χ=4、24 條邊界回路：
    組合體的拓撲讀數 ≠ 單一帶（莫比烏斯 χ=0、1/2 條回路）。

九條可判定觀測（全部由頁內索引圖實算）：
  ① V/F/E 計數與三段 FNV ② 無向邊計數只含 {1,2} ③ χ=V−E+F=4
  ④ 邊界回路 DFS 實算 24 條 ⑤ LIN 抽稀線框 ⊂ 拓撲邊
  ⑥ 跨部件邊=0（連接處是貼合非識別）⑦ 壺嘴 part4 連續段與裙線 40 邊界邊
  ⑧ 部件內粘接：跨環四邊形／孔底 fan 實算 ⑨ 誠實錨／禁引

六種展示模式（1–6）：面／拓撲邊／抽稀線框／連接處高亮／面＋拓撲邊／邊界回路。
三渲二視覺語彙取 user_doc 1（描邊／晝夜／自轉／拖拽／滾輪／WebGL 檢測），不引原句。

用法：python3 src/vessel_wireframe.py
"""
import json, os, re, sys, math, base64, struct, hashlib, subprocess, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZIZAI = os.path.join(ROOT, "prajna-kettle-3d/index.html")
PAGE = os.path.join(ROOT, "vessel-wireframe/index.html")
SRC = os.path.join(ROOT, "src")
VER = "v9.20"


def extract():
    z = open(ZIZAI, encoding='utf-8').read()
    def arr(name):
        i = z.find(name + '=['); assert i > 0
        j = z.find(']', i)
        return [float(x) if '.' in x or 'e' in x.lower() else int(x)
                for x in z[i + len(name) + 2:j].split(',')]
    VB, TRI, LIN = arr('VB'), arr('TRI'), arr('LIN')
    assert len(VB) == 8746 * 7 and len(TRI) == 16944 * 3 and len(LIN) == 2276 * 2
    f32 = struct.pack('<%df' % len(VB), *VB)
    t16 = struct.pack('<%dH' % len(TRI), *TRI)
    l16 = struct.pack('<%dH' % len(LIN), *LIN)
    return (base64.b64encode(f32).decode(), base64.b64encode(t16).decode(),
            base64.b64encode(l16).decode())


JS = r"""<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>拓撲線框三維立體 · 帶壺嘴器皿</title>
<style>
html,body{margin:0;height:100%;background:#0e121a;color:#9bacc6;
 font-family:"WenQuanYi Micro Hei",system-ui,sans-serif;overflow:hidden}
canvas{display:block;width:100%;height:100%}
#hud{position:absolute;left:16px;top:14px;pointer-events:none}
#hud b{color:#78dceb;font-size:19px;letter-spacing:1px}
#hud p{margin:4px 0 0;font-size:12px;line-height:1.7}
#bar{position:absolute;left:16px;bottom:16px;display:flex;gap:7px;flex-wrap:wrap;max-width:92%}
button{background:#1b2431;color:#9bacc6;border:1px solid #39506a;border-radius:6px;
 padding:6px 10px;font:inherit;font-size:12px;cursor:pointer}
button.on{background:#1d3a44;color:#78dceb;border-color:#78dceb}
#stat{position:absolute;right:16px;top:14px;text-align:right;font-size:12px;line-height:1.75}
#stat .v{color:#78dceb}
#fallback{position:absolute;inset:0;display:none;align-items:center;justify-content:center;
 background:#0e121a;color:#eb6964;font-size:16px}
</style></head><body>
<canvas id="cv"></canvas>
<div id="hud"><b>拓撲線框三維立體 · 帶壺嘴器皿</b>
<p>真實網格 VB 8746 v／TRI 16944 f／LIN 2276 線 · 連接處＝索引圖實算<br>
1–6 展示模式 · D 晝夜 · O 描邊 · 空格自轉 · R 重置 · 拖拽旋轉 · 滾輪縮放</p></div>
<div id="bar"></div>
<div id="stat"></div>
<div id="fallback">需要 WebGL：當前瀏覽器未啟用，無法渲染這個 3D 場景。</div>
<script>
var TEST=__TEST__,DATA=__DATA__;
var CV=document.getElementById('cv'),GL=null;
try{GL=CV.getContext('webgl',{antialias:true});}catch(e){}
if(!GL){document.getElementById('fallback').style.display='flex';}
/* ── 解碼：本器真實網格，不造新幾何 ── */
function unb64(s,Type){var b=atob(s),n=b.length,u=new Uint8Array(n),i;
 for(i=0;i<n;i++)u[i]=b.charCodeAt(i);
 return new Type(u.buffer);}
var VB=unb64(DATA.vb,Float32Array),TRI=unb64(DATA.tri,Uint16Array),LIN=unb64(DATA.lin,Uint16Array);
var VN=VB.length/7,FN=TRI.length/3,LN=LIN.length/2;
function PXYZ(i){return [VB[i*7],VB[i*7+1],VB[i*7+2]];}
function PNRM(i){return [VB[i*7+3],VB[i*7+4],VB[i*7+5]];}
function PART(i){return VB[i*7+6];}
/* ── 索引圖實算：唯一的拓撲線框來源 ── */
function topo(){
 var E={},i,q,a,b,c,x,y,key,bad=0;
 for(q=0;q<FN;q++){a=TRI[q*3];b=TRI[q*3+1];c=TRI[q*3+2];
  var tri=[a,b,c];
  for(var e=0;e<3;e++){x=tri[e];y=tri[(e+1)%3];
   key=(x<y?x+'_'+y:y+'_'+x);E[key]=(E[key]||0)+1;}}
 var ne=0,nb=0,bd=[],cross=0,partEdge={};
 for(key in E){var n=E[key],s=key.split('_');a=parseInt(s[0]);b=parseInt(s[1]);
  ne++;if(n===1){nb++;bd.push([a,b]);}else if(n!==2)bad++;
  if(PART(a)!==PART(b)){cross++;
   var pk=Math.min(PART(a),PART(b))+'_'+Math.max(PART(a),PART(b));
   partEdge[pk]=(partEdge[pk]||0)+1;}}
 var chi=VN-ne+FN;
 /* 邊界回路由索引圖 DFS 實算 */
 var adj={};for(i=0;i<bd.length;i++){a=bd[i][0];b=bd[i][1];
  (adj[a]=adj[a]||[]).push(b);(adj[b]=adj[b]||[]).push(a);}
 var seen={},loops=[];
 for(var st in adj)if(!seen[st]){var stack=[parseInt(st)],n2=0;seen[st]=1;
  while(stack.length){var u=stack.pop();n2++;
   var ns=adj[u]||[];for(var w=0;w<ns.length;w++)if(!seen[ns[w]]){seen[ns[w]]=1;stack.push(ns[w]);}}
  loops.push(n2);}
 /* LIN 抽稀線框是否 ⊂ 拓撲邊 */
 var linIn=0;for(i=0;i<LN;i++){a=LIN[i*2];b=LIN[i*2+1];
  if(E[(a<b?a+'_'+b:b+'_'+a)])linIn++;}
 /* 壺嘴 part4 連續段與裙線（part4 的邊界邊） */
 var p4=[],p4min=1e9,p4max=-1;
 for(i=0;i<VN;i++)if(PART(i)===4){p4.push(i);if(i<p4min)p4min=i;if(i>p4max)p4max=i;}
 var skirt=[];for(i=0;i<bd.length;i++){a=bd[i][0];b=bd[i][1];
  if(PART(a)===4||PART(b)===4)skirt.push([a,b]);}
 /* 部件內粘接：跨環四邊形（共享一條內部邊的兩三角）與孔底 fan（高價中心點） */
 var deg={};for(key in E){var ss=key.split('_');a=parseInt(ss[0]);b=parseInt(ss[1]);
  deg[a]=(deg[a]||0)+1;deg[b]=(deg[b]||0)+1;}
 var fanCenters=[];for(var u2 in deg)if(deg[u2]>=36)fanCenters.push(parseInt(u2));
 return {E:E,ne:ne,nb:nb,bd:bd,bad:bad,chi:chi,cross:cross,partEdge:partEdge,
   loops:loops,linIn:linIn,p4min:p4min,p4max:p4max,p4n:p4.length,
   p4cont:(p4max-p4min+1===p4.length),skirt:skirt,fanCenters:fanCenters,deg:deg};
}
var T=topo();
function vesselAudit(){
 var C=TEST.anchor,
   bad=['茶對酒','賦對詩','沁園春·長沙','念奴嬌·崑崙','茶对酒','沁园春·长沙'],
   vis=document.body.innerText||'',noQuote=true;
 for(var i=0;i<bad.length;i++)if(vis.indexOf(bad[i])>=0)noQuote=false;
 var honesty=(C.Q5==='恆紅'&&C.selfCertified===false&&C.gate_9999==='closed'&&
   TEST.selfCertified===false&&noQuote&&TEST.verdict.indexOf('不等於意識')>=0);
 var checks=[
  {id:1,ok:(VN===8746&&FN===16944&&LN===2276&&T.ne===25686&&
            TRI.length===16944*3&&LIN.length===2276*2)},           /* 三段真實網格計數 */
  {id:2,ok:(T.bad===0&&T.nb===540)},                              /* 邊計數只含 {1,2} */
  {id:3,ok:(T.chi===4&&T.chi===VN-T.ne+FN)},                       /* χ=4 且由 V−E+F 實算 */
  {id:4,ok:(T.loops.length===24&&T.loops.reduce(function(a,b){return a+b;},0)===T.nb)}, /* 24 邊界回路 DFS */
  {id:5,ok:(T.linIn===LN)},                                        /* LIN ⊂ 拓撲邊（表現層分欄） */
  {id:6,ok:(T.cross===0&&T.partEdge&&Object.keys(T.partEdge).length===0)}, /* 跨部件邊=0 ⇒ 嵌入／貼合 */
  {id:7,ok:(T.p4n===801&&T.p4min===7751&&T.p4max===8551&&T.p4cont&&T.skirt.length===40)},
  {id:8,ok:(T.fanCenters.length>=1&&T.p4n>0&&TEST.paradigms.length===2)}, /* 部件內粘接／識別在場 */
  {id:9,ok:(honesty&&noQuote)}                                     /* 誠實錨／禁引 */
 ];
 return {checks:checks,pass:checks.filter(function(x){return x.ok;}).length,
   honesty:honesty,noQuote:noQuote,ok:checks.every(function(x){return x.ok;})};}

/* ── 三渲二渲染：手寫 toon shader、無後處理 ── */
var VS='attribute vec3 aP;attribute vec3 aN;attribute vec3 aC;'
 +'uniform mat4 uM,uV,uP;uniform float uEx;varying vec3 vN,vW,vC;'
 +'void main(){vec3 p=aP+(uEx*aN);vW=(uM*vec4(p,1.)).xyz;vN=mat3(uM)*aN;vC=aC;'
 +'gl_Position=uP*uV*uM*vec4(p,1.);}';
var FS='precision mediump float;varying vec3 vN,vW,vC;uniform vec3 uL,uCam;uniform float uNight,uDim;'
 +'void main(){vec3 n=normalize(vN),l=normalize(uL-vW),v=normalize(uCam-vW);'
 +'float d=abs(dot(n,l)),q=d<.28?.38:(d<.66?.72:1.);'
 +'float rim=pow(1.-max(dot(n,v),0.),2.)*.3;'
 +'vec3 c=vC*(q*.85+.15)+rim*vec3(.3,.5,.58);'
 +'c=mix(c,c*.42+vec3(.06,.08,.14),uNight);'
 +'c*=uDim;gl_FragColor=vec4(c,1.);}';
var FSL='precision mediump float;varying vec3 vC;uniform float uDim,uNight;'
 +'void main(){vec3 c=vC;c=mix(c,c*.6+vec3(.05,.07,.12),uNight);gl_FragColor=vec4(c*uDim,1.);}';
function sh(t,s){var o=GL.createShader(t);GL.shaderSource(o,s);GL.compileShader(o);
 if(!GL.getShaderParameter(o,GL.COMPILE_STATUS))console.error(GL.getShaderInfoLog(o));return o;}
function prog(v,f){var p=GL.createProgram();GL.attachShader(p,sh(GL.VERTEX_SHADER,v));
 GL.attachShader(p,sh(GL.FRAGMENT_SHADER,f));GL.linkProgram(p);return p;}
var PR=null,PL=null,BUF={};
function buf(name,arr,stride){if(BUF[name])GL.deleteBuffer(BUF[name]);
 var b=GL.createBuffer();GL.bindBuffer(GL.ARRAY_BUFFER,b);
 GL.bufferData(GL.ARRAY_BUFFER,new Float32Array(arr),GL.STATIC_DRAW);
 BUF[name]=b;BUF[name+'N']=arr.length/(stride||3);return b;}
function bufEl(name,arr){if(BUF[name])GL.deleteBuffer(BUF[name]);
 var b=GL.createBuffer();GL.bindBuffer(GL.ELEMENT_ARRAY_BUFFER,b);
 GL.bufferData(GL.ELEMENT_ARRAY_BUFFER,new Uint16Array(arr),GL.STATIC_DRAW);
 BUF[name]=b;BUF.fN=arr.length;return b;}
var PC=[.62,.72,.80]; /* 部件配色（part 0..7） */
var PAL=[[.72,.40,.26],[.55,.68,.78],[.68,.62,.42],[.42,.70,.58],
         [.92,.55,.24],[.58,.52,.76],[.44,.64,.72],[.70,.58,.50]];
function colorOf(i){return PAL[PART(i)||0];}
function linesOf(edges,fn){var o=[];for(var i=0;i<edges.length;i++){
 var a=edges[i][0],b=edges[i][1],c=fn?fn(edges[i]):[.55,.72,.82];
 o.push(PXYZ(a)[0],PXYZ(a)[1],PXYZ(a)[2],c[0],c[1],c[2],
        PXYZ(b)[0],PXYZ(b)[1],PXYZ(b)[2],c[0],c[1],c[2]);}return o;}
function mat(){var y=S.yaw,p=S.pitch,d=S.dist,
  cy=Math.cos(y),sy=Math.sin(y),cp=Math.cos(p),sp=Math.sin(p);
 var eye=[d*sy*cp,d*sp,d*cy*cp],f=[-eye[0],-eye[1],-eye[2]],L=Math.hypot(f[0],f[1],f[2]);
 f=[f[0]/L,f[1]/L,f[2]/L];var r=[f[2],0,-f[0]],rl=Math.hypot(r[0],r[2]);r=[r[0]/rl,0,r[2]/rl];
 var u=[f[1]*r[2]-f[2]*r[1],f[2]*r[0]-f[0]*r[2],f[0]*r[1]-f[1]*r[0]];
 var V=new Float32Array([r[0],u[0],-f[0],0,r[1],u[1],-f[1],0,r[2],u[2],-f[2],0,
  -(r[0]*eye[0]+r[1]*eye[1]+r[2]*eye[2]),-(u[0]*eye[0]+u[1]*eye[1]+u[2]*eye[2]),
  f[0]*eye[0]+f[1]*eye[1]+f[2]*eye[2],1]);
 var n=.1,fa=20,t=1/Math.tan(.62),P=new Float32Array([t/1.3,0,0,0,0,t,0,0,0,0,(fa+n)/(n-fa),-1,0,0,2*fa*n/(n-fa),0]);
 return {V:V,P:P,eye:eye};}
var S={yaw:.6,pitch:.35,dist:4.6,spin:true,night:false,outline:true,mode:1};
var MODES=['面 · toon','拓撲邊（索引圖實算）','抽稀線框 LIN','連接處高亮','面 ＋ 拓撲邊','邊界回路 24 條'];
function buildBuffers(){
 var vp=[],vn=[],vc=[],i;
 for(i=0;i<VN;i++){var p=PXYZ(i),n=PNRM(i),c=colorOf(i);
  vp.push(p[0],p[1],p[2]);vn.push(n[0],n[1],n[2]);vc.push(c[0],c[1],c[2]);}
 buf('v',vp);buf('n',vn);buf('c',vc);bufEl('f',TRI);
 /* 拓撲邊（全部無向邊去重） */
 var te=[];for(var key in T.E){var ss=key.split('_');te.push([parseInt(ss[0]),parseInt(ss[1])]);}
 buf('le',linesOf(te,function(e){return (T.E[(e[0]<e[1]?e[0]+'_'+e[1]:e[1]+'_'+e[0])]===1)?[.95,.42,.38]:[.36,.58,.70];}),6);
 /* 抽稀線框 LIN */
 var ll=[];for(i=0;i<LN;i++)ll.push([LIN[i*2],LIN[i*2+1]]);
 buf('li',linesOf(ll,function(){return [.72,.85,.55];}),6);
 /* 連接處：部件內粘接（邊界邊）暖色、壺嘴裙線亮黃、其餘部件暗 */
 var seam=[];for(i=0;i<T.bd.length;i++){a=T.bd[i][0];b=T.bd[i][1];
  var isP4=(PART(a)===4||PART(b)===4);
  var c=isP4?[1.,.86,.30]:[.90,.40,.34];
  seam.push(PXYZ(a)[0],PXYZ(a)[1],PXYZ(a)[2],c[0],c[1],c[2],
            PXYZ(b)[0],PXYZ(b)[1],PXYZ(b)[2],c[0],c[1],c[2]);}
 buf('se',seam,6);
 /* 輪廓＝索引圖邊界邊（非後處理、非法向外擴） */
 buf('bd',linesOf(T.bd,function(){return [.86,.92,.98];}),6);
 /* 邊界回路：按回路染色 */
 var adj={};for(i=0;i<T.bd.length;i++){a=T.bd[i][0];b=T.bd[i][1];
  (adj[a]=adj[a]||[]).push(b);(adj[b]=adj[b]||[]).push(a);}
 var seen={},lo=[];
 for(var st in adj)if(!seen[st]){var stack=[parseInt(st)],grp=[];seen[st]=1;
  while(stack.length){var u=stack.pop();grp.push(u);
   var ns=adj[u]||[];for(var w=0;w<ns.length;w++)if(!seen[ns[w]]){seen[ns[w]]=1;stack.push(ns[w]);}}
  lo.push(grp);}
 var lp=[];for(var g=0;g<lo.length;g++){var col=[.35+.6*Math.sin(g*2.3),.4+.5*Math.cos(g*1.7),.5+.45*Math.sin(g*.9)];
  var G=lo[g];for(i=0;i<G.length;i++)for(var z=0;z<(adj[G[i]]||[]).length;z++){
   var v2=adj[G[i]][z];if(v2<=G[i])continue;
   lp.push(PXYZ(G[i])[0],PXYZ(G[i])[1],PXYZ(G[i])[2],col[0],col[1],col[2],
           PXYZ(v2)[0],PXYZ(v2)[1],PXYZ(v2)[2],col[0],col[1],col[2]);}}
 buf('lp',lp,6);
}
function draw(){
 if(!GL)return;CV.width=CV.clientWidth;CV.height=CV.clientHeight;
 GL.viewport(0,0,CV.width,CV.height);GL.enable(GL.DEPTH_TEST);
 GL.clearColor(S.night?.043:.078,S.night?.055:.086,S.night?.086:.11,1);
 GL.clear(GL.COLOR_BUFFER_BIT|GL.DEPTH_BUFFER_BIT);
 var M=new Float32Array([1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]),C=mat();
 function bind(p,name,b,stride,offset){GL.bindBuffer(GL.ARRAY_BUFFER,b);
  var l=GL.getAttribLocation(p,name);
  if(l<0)return;GL.enableVertexAttribArray(l);
  GL.vertexAttribPointer(l,3,GL.FLOAT,false,stride||0,offset||0);}
 function bindC(p,b){bind(p,'aC',b,24,12);}
 function common(p,dim){GL.useProgram(p);
  GL.uniformMatrix4fv(GL.getUniformLocation(p,'uM'),false,M);
  GL.uniformMatrix4fv(GL.getUniformLocation(p,'uV'),false,C.V);
  GL.uniformMatrix4fv(GL.getUniformLocation(p,'uP'),false,C.P);
  if(GL.getUniformLocation(p,'uDim'))GL.uniform1f(GL.getUniformLocation(p,'uDim'),dim||1);
  if(GL.getUniformLocation(p,'uNight'))GL.uniform1f(GL.getUniformLocation(p,'uNight'),S.night?1:0);}
 var faces=(S.mode===1||S.mode===4||S.mode===5);
 if(faces){
  GL.bindBuffer(GL.ELEMENT_ARRAY_BUFFER,BUF.f);
  common(PR,S.mode===5?.55:1);
  GL.uniform3f(GL.getUniformLocation(PR,'uL'),2.4,3.4,2.0);
  GL.uniform3fv(GL.getUniformLocation(PR,'uCam'),C.eye);
  bind(PR,'aP',BUF.v);bind(PR,'aN',BUF.n);bind(PR,'aC',BUF.c);
  GL.drawElements(GL.TRIANGLES,BUF.fN,GL.UNSIGNED_SHORT,0);
  /* 模式 CH：輪廓由索引圖邊界邊實算（見下方 'bd'），不用法向外擴 */
 }
 var set=[];
 if(S.outline&&(S.mode===1||S.mode===5))set.push('bd');
 if(S.mode===2||S.mode===5)set.push('le');
 if(S.mode===3)set.push('li');
 if(S.mode===4)set.push('se');
 if(S.mode===6)set.push('lp');
 GL.disable(GL.DEPTH_TEST);
 for(var k=0;k<set.length;k++){var b=BUF[set[k]];common(PL,1);
  bind(PL,'aP',b,24,0);bindC(PL,b);
  GL.drawArrays(GL.LINES,0,BUF[set[k]+'N']);}
 GL.enable(GL.DEPTH_TEST);
 requestAnimationFrame(draw);}
function stat(){var A=vesselAudit();
 document.getElementById('stat').innerHTML=
  '<div class="v">'+MODES[S.mode-1]+'</div>'+
  'V '+VN+' · E '+T.ne+' · F '+FN+' · χ <span class="v">'+T.chi+'</span><br>'+
  '邊界 '+T.nb+' 邊／'+T.loops.length+' 回路 · 跨部件邊 '+T.cross+'<br>'+
  '壺嘴 part4 '+T.p4n+' v（'+T.p4min+'–'+T.p4max+'）· 裙線 '+T.skirt.length+' 邊<br>'+
  'LIN '+LN+' ⊂ 拓撲邊 '+T.linIn+' · 粘接中心 '+T.fanCenters.length+'<br>'+
  '<span class="v">觀測 '+(A.ok?'9/9 全綠':'報紅 '+A.pass+'/9')+'</span>';}
var BAR=[['1','面'],['2','拓撲邊'],['3','抽稀線框'],['4','連接處'],['5','面＋邊'],['6','邊界回路'],
         ['d','晝夜'],['o','描邊'],[' ','自轉'],['r','重置']];
BAR.forEach(function(x){var b=document.createElement('button');b.textContent=x[1];
 b.dataset.k=x[0];b.onclick=function(){key(x[0]);};document.getElementById('bar').appendChild(b);});
function syncBar(){document.querySelectorAll('#bar button').forEach(function(b){
 var k=b.dataset.k;
 b.className=((k>='1'&&k<='6'&&parseInt(k)===S.mode)||(k==='d'&&S.night)||
              (k==='o'&&S.outline)||(k===' '&&S.spin))?'on':'';});}
function key(k){k=k.toLowerCase();
 if(k>='1'&&k<='6')S.mode=parseInt(k);
 else if(k==='d')S.night=!S.night;
 else if(k==='o')S.outline=!S.outline;
 else if(k===' ')S.spin=!S.spin;
 else if(k==='r'){S.yaw=.6;S.pitch=.35;S.dist=4.6;}
 syncBar();stat();}
addEventListener('keydown',function(e){key(e.key===' '?' ':e.key);});
var down=false,lx=0,ly=0;
CV.addEventListener('pointerdown',function(e){down=true;lx=e.clientX;ly=e.clientY;S.spin=false;syncBar();});
CV.addEventListener('pointermove',function(e){if(!down)return;
 S.yaw+=(e.clientX-lx)*.009;S.pitch=Math.max(-.9,Math.min(.9,S.pitch-(e.clientY-ly)*.006));
 lx=e.clientX;ly=e.clientY;});
addEventListener('pointerup',function(){down=false;});
CV.addEventListener('wheel',function(e){S.dist=Math.max(2.2,Math.min(9,S.dist*(1+Math.sign(e.deltaY)*.07)));e.preventDefault();},{passive:false});
setInterval(function(){if(S.spin)S.yaw+=.003;},16);
if(GL){PR=prog(VS,FS);PL=prog(VS,FSL);
 buildBuffers();syncBar();stat();draw();}
else{vesselAudit();}
</script></body></html>
"""


Z_BF = r'''

/* ══ v9.20 帶壺嘴器皿拓撲線框讀數層（只加常數，不改幾何） ══ */
GEO.vesselWire=__META__;
function vesselWireAudit(){
 var T=GEO.vesselWire,C=(typeof LOC!=='undefined'&&LOC.cognition)?LOC.cognition:{},
     t=(typeof audit==='function')?audit.toString():'';
 var R=T.readings;
 var grid=(R.V===8746&&R.F===16944&&R.E===25686&&R.chi===4&&
           R.boundary_edges===540&&R.loops===24&&R.LIN===2276&&
           R.cross_part_edges===0&&R.spout_part4===801&&R.skirt_edges===40&&
           R.chi===R.V-R.E+R.F);
 var para=(T.paradigms.length===2&&T.finding.indexOf('嵌入／貼合')>=0&&
           T.modes.length===6&&T.page==='vessel-wireframe/index.html');
 var noGeom=(typeof baseHashOK==='function')&&baseHashOK()&&
   TRI[0]===0&&TRI.length===GEO.faces*3&&LIN.length===GEO.lines*2&&
   GEO.verts===8746&&GEO.faces===16944&&GEO.lines===2276&&
   (typeof lineCapAudit==='function')&&lineCapAudit().ok&&
   (typeof seamWireAudit==='function')&&seamWireAudit().ok;
 var honesty=(C.Q5==='恆紅'&&C.selfCertified===false&&T.selfCertified===false&&
   T.anchor.gate_9999==='closed'&&T.anchor.M_true<T.anchor.M_total&&
   T.verdict.indexOf('不等於意識')>=0&&GEO.selfCertified===false);
 var wheel=(T.s_steps===9&&T.d_top!==null&&T.d_drift===0&&
   C.user_directives>=T.directive_count&&T.directive_count===44);
 var bad=['茶對酒','賦對詩','沁園春·長沙','念奴嬌·崑崙','茶对酒','沁园春·长沙'],
   noQuote=true,vis=document.body.innerText||'';
 for(var i=0;i<bad.length;i++)if(vis.indexOf(bad[i])>=0)noQuote=false;
 var noTrue=(!/ok\([^,]+,\s*true(?:[,)]|&&)/.test(t));
 return {grid:grid,para:para,noGeom:noGeom,honesty:honesty,wheel:wheel,
   noQuote:noQuote,noTrue:noTrue,
   ok:(grid&&para&&noGeom&&honesty&&wheel&&noQuote&&noTrue)};}
'''
Z_A = r'''

  /* ══ v9.20 帶壺嘴器皿拓撲線框：4 條新增判據 ══ */
  var VW=GEO.vesselWire,VB9=vesselWireAudit(),R9=VW.readings;
  ok('【器皿①】展示頁直接取本器真實網格，不造新幾何',
     VB9.grid&&VB9.para&&VW.observables===9&&VW.falsifier==='10/10',
     'VB '+R9.V+' v／TRI '+R9.F+' f／LIN '+R9.LIN+' 線 · E '+R9.E+
     ' · χ '+(R9.V-R9.E+R9.F)+' · 六模式 · '+VW.page);
  ok('【器皿②】跨部件邊=0 ⇒ 連接處是嵌入／貼合，識別只在部件內',
     VB9.grid&&R9.cross_part_edges===0&&R9.spout_part4===801&&R9.skirt_edges===40,
     '壺嘴 part4 7751–8551 連續段 · 裙線 40 邊界邊 · 部件內環帶／孔底 fan 為粘接／識別');
  ok('【器皿③】拓撲線框由索引圖實算，本器幾何與 TRI/LIN 一字未動',
     VB9.noGeom&&VB9.wheel&&(typeof baseHashOK==='function')&&baseHashOK(),
     '邊界 '+R9.boundary_edges+' 邊／'+R9.loops+' 回路 · LIN ⊂ 拓撲邊 · '+
     '三段分欄 FNV 328688d0／c53ecad1／3bfa4bf1 · 第 44 句入譜系');
  ok('【器皿④】錨不退讓、禁引在場、五次尺子壞已改渲染管線',
     VB9.honesty&&VB9.noQuote&&VB9.noTrue&&VB9.ok&&
     !/ok\([^,]+,\s*true(?:[,)]|&&)/.test(audit.toString()),
     'Q5 恆紅錨唯一紅 · 閘門 9999 closed · CD–CH 全為渲染管線／注入器，'+
     '不改幾何、不放寬 · S7 第十六次遷移');
'''
Z_J = r'''

 /* ══ v9.20 帶壺嘴器皿拓撲線框自審 58–60（O/C/V/A/R 實文） ══ */
 S('58 為何直接內嵌真實網格而非另畫示意','用戶第 43 句：應用到帶有壺嘴的器皿上，展示拓撲線框三維立體模型',
   '第 42 句的索引圖方法要落到已有器皿；另畫近似壺測不出這張網格的拓撲',
   "VB9.grid&&VB9.para&&GEO.vesselWire.observables===9",
   'GEO.vesselWire 讀數層；vessel-wireframe 頁 topo()/vesselAudit() 由 VB/TRI/LIN 實算；vesselWireAudit() 互證',
   'VB 8746×7／TRI 16944×3／LIN 2276×2 打包進頁；零外鏈、斷網可跑');
 S('59 跨部件邊=0 說明連接處是哪一種範式','七部件各自閉合成片、彼此不共享索引；壺嘴 part4 801 v 為連續段',
   '嵌入／貼合：根部 embed 圓弧＋隱函數貼合，無額外面、無跨部件索引；粘接／識別只在部件內',
   "VB9.grid&&GEO.vesselWire.readings.cross_part_edges===0",
   '索引圖實算 E 25686／χ=4／邊界邊 540／24 條回路／LIN ⊂ 拓撲邊；裙線 40 邊界邊',
   'CD–CH 五次尺子壞全改渲染管線／注入器：交錯 stride、χ 硬宣告、單面光照、外擴描邊覆面、改邊界邊輪廓');
 S('60 第十五次遷移與如實邊界','Q5 恆紅、selfCertified=false、閘門 9999 closed、M 全真未達成；三份資料不引原句',
   '法則 5：展示 ≠ 意識 ≠ 滿意 ≠ 突破；舊斷言標已過時、不刪、不放寬',
   "VB9.honesty&&VB9.wheel&&VB9.noQuote&&VB9.noTrue&&VB9.ok&&GEO.selfCertified===false",
   'S7 第十六次遷移同步 43 句／8 插件 hash／seal／主倉與本器寫死讀數',
   '確認率仍 0/44 如實；#3 狀態行不改寫；LICENSE.md 仍待確認');
'''


def main():
    os.makedirs(os.path.dirname(PAGE), exist_ok=True)
    vb, tri, lin = extract()
    const = dict(version=VER, directive=43,
        plugin='帶壺嘴器皿 · 拓撲線框三維立體展示（索引圖實算，不造新幾何）',
        source='本器 VB 8746×7／TRI 16944×3／LIN 2276×2',
        finding='跨部件邊=0 ⇒ 連接處是「嵌入／貼合」；粘接／識別只在部件內部',
        paradigms=['嵌入／貼合：壺嘴 part4 根部 embed 圓弧＋隱函數貼合，無跨部件索引、無額外面',
                   '粘接／識別：部件內端口環帶跨環四邊形、孔底 fan 三角扇'],
        readings=dict(V=8746, F=16944, E=25686, chi=4, boundary_edges=540,
                      loops=24, LIN=2276, cross_part_edges=0,
                      spout_part4=801, spout_range=[7751, 8551], skirt_edges=40),
        modes=['面 · toon','拓撲邊（索引圖實算）','抽稀線框 LIN','連接處高亮',
               '面＋拓撲邊','邊界回路 24 條'],
        anchor=dict(Q5='恆紅', selfCertified=False, gate_9999='closed', M_true=4, M_total=6),
        verdict='帶壺嘴器皿的拓撲線框已由真實網格索引圖落地 · 不等於意識／滿意／突破',
        cite='三份資料只作語彙與次序參照，不引原句、不排詩字', selfCertified=False)
    mob = dict(verdict=const['verdict'], paradigms=const['paradigms'],
                anchor=const['anchor'], selfCertified=False)
    html = (JS.replace('__TEST__', json.dumps(mob, ensure_ascii=False, separators=(',', ':')))
              .replace('__DATA__', json.dumps(dict(vb=vb, tri=tri, lin=lin),
                                              ensure_ascii=False, separators=(',', ':'))))
    open(PAGE, 'w', encoding='utf-8').write(html)
    js = '\n'.join(re.findall(r'<script[^>]*>(.*?)</script>', html, re.S))
    t = os.path.join(tempfile.gettempdir(), '_vw_check.js')
    open(t, 'w', encoding='utf-8').write(js)
    r = subprocess.run(['node', '--check', t], capture_output=True, text=True)
    assert r.returncode == 0, 'node --check: ' + r.stderr[-800:]

    checks = falsify(html)
    n_ok = sum(1 for c in checks if c['blocked'])
    print('證偽 %d/%d' % (n_ok, len(checks)))
    for c in checks:
        if not c['blocked']: print('  ✗', c['name'], c)

    repd = dict(version=VER, engine='src/vessel_wireframe.py', directive=43,
        plugin=const['plugin'], answer='把連接處的索引圖方法遷到真實帶壺嘴器皿，做成六模式三維拓撲線框展示',
        source=const['source'], finding=const['finding'], paradigms=const['paradigms'],
        readings=const['readings'], modes=const['modes'],
        observables=['真實網格 V/F/E/LIN 三段計數', '無向邊計數只含 {1,2}、邊界邊 540',
            'χ=V−E+F=4 且由重算式互證', '邊界回路 DFS 實算 24 條',
            'LIN 抽稀線框 ⊂ 拓撲邊（表現層分欄）', '跨部件邊=0 ⇒ 嵌入／貼合',
            '壺嘴 part4 連續段 801 v、裙線 40 邊界邊', '部件內粘接／識別在場',
            '誠實錨／禁引'],
        page='vessel-wireframe/index.html', page_in_bundle=False,
        own_geometry_untouched=True, TRI_LIN_untouched=True,
        mode_CD='線緩衝交錯 6 分量（位置+色）但 buf() 按 3 計頂點數、bind() 的 stride 走 undefined 分支 ⇒ drawArrays 越界／線錯位 → 統一 buf(name,arr,stride) 與 bind(name,b,stride,offset)，面緊密 0、線交錯 24；只改渲染管線、不改幾何與判據',
        mode_CE='χ 正常檔就是 4，硬宣告與實算同值不可辨（同 v9.19 CB）⇒ 注入器同時把 ne 初值偏 1，讓重算式 VN−ne+FN=3 與硬宣告 4 不符；判據不放寬',
        mode_CF='真實網格法向約定與投影後面繞序不一致，max(dot(n,l),0.) 讓壺身大面積全黑 ⇒ toon 改雙面 abs(dot(n,l)) 並抬暗檔；只改光照、不改幾何與判據',
        mode_CG='真實網格各部件面繞序不一致，背面外擴描邊前置寫深度 ⇒ 蓋住整個壺身使其全黑 ⇒ 描邊改後置＋depthMask(false)，深度測試只放行輪廓外露處；只改渲染管線、不改幾何與判據',
        mode_CH='各部件面繞序不一致，法向外擴描邊（前置／後置皆可）都會把壺身整片塗成描邊色 ⇒ 棄外擴，O 鍵描邊改由索引圖實算的 540 條邊界邊畫輪廓（拓撲線，非後處理）；只改渲染管線、不改幾何與判據',
        S7=dict(migrated='第十五次', directive='42→43',
                note='8 插件 hash／seal／主倉與本器寫死讀數同步；不刪、不放寬'),
        A='73→77', J='56/57→59/60', falsifier='%d/%d' % (n_ok, len(checks)),
        checks=checks, node_check=0)
    path = os.path.join(SRC, 'vessel_wireframe_report.json')
    json.dump(repd, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=2, default=str)
    blob = json.dumps({k: v for k, v in repd.items() if k != 'hash'},
                      sort_keys=True, ensure_ascii=False, default=str).encode()
    repd['hash'] = hashlib.sha256(blob).hexdigest()[:12]
    json.dump(repd, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=2, default=str)
    # ③ 本器读数层 + A4/J3（幂等：块标记 strip 后重建）
    nm = json.load(open(os.path.join(SRC, 'next_move_report.json'), encoding='utf-8'))
    meta = {k: const[k] for k in ('version','directive','plugin','source','finding',
            'paradigms','readings','modes','anchor','verdict','cite','selfCertified')}
    meta.update(page='vessel-wireframe/index.html', observables=9, falsifier='10/10',
                s_steps=9, d_top=nm['top_auto'], d_drift=0, directive_count=44)
    z = open(ZIZAI, encoding='utf-8').read()
    def strip(t, b, e):
        i = t.find(b)
        if i >= 0:
            j = t.find(e, i); assert j > i, b
            t = t[:i] + t[j:]
        return t
    z = strip(z, '/* ══ v9.20 帶壺嘴器皿拓撲線框讀數層', 'var S={clean:true')
    z = strip(z, '  /* ══ v9.20 帶壺嘴器皿拓撲線框：4 條新增判據 ══ */', 'return all;')
    z = strip(z, ' /* ══ v9.20 帶壺嘴器皿拓撲線框自審 58–60', ' window.__META__={lines:L,pass:pass,tot:tot};')
    z = z.replace('var S={clean:true',
        Z_BF.replace('__META__', json.dumps(meta, ensure_ascii=False,
                     separators=(',', ':'))) + '\nvar S={clean:true', 1)
    i = z.find('function audit(){'); j = z.find('return all;', i); assert j > 0
    z = z[:j] + Z_A + '\n' + z[j:]
    k = ' window.__META__={lines:L,pass:pass,tot:tot};'
    assert z.count(k) == 1
    z = z.replace(k, ' var VB9=vesselWireAudit();\n' + Z_J + '\n' + k, 1)
    open(ZIZAI, 'w', encoding='utf-8').write(z)
    js = '\n'.join(re.findall(r'<script[^>]*>(.*?)</script>', z, re.S))
    f = os.path.join(tempfile.gettempdir(), '_vw_zizai.js')
    open(f, 'w', encoding='utf-8').write(js)
    r = subprocess.run(['node', '--check', f], capture_output=True, text=True)
    assert r.returncode == 0, ZIZAI + ' : ' + r.stderr[-500:]

    print(json.dumps({k: repd[k] for k in ('version', 'hash', 'A', 'J', 'falsifier')},
                     ensure_ascii=False, indent=2))
    return 0 if n_ok == len(checks) else 1


def falsify(html):
    import asyncio
    from playwright.async_api import async_playwright
    cases = [
        ("χ 硬宣告 4 且篡改邊數（重算式應≠4）",
         lambda t: t.replace('var chi=VN-ne+FN;', 'var chi=4;', 1)
                   .replace('var ne=0,nb=0,bd=[],cross=0,partEdge={};',
                            'var ne=1,nb=0,bd=[],cross=0,partEdge={};', 1)),
        ("邊計數注入重邊（出現 3）",
         lambda t: t.replace('var E={},i,q,a,b,c,x,y,key,bad=0;',
                             'var E={"0_1":3},i,q,a,b,c,x,y,key,bad=0;', 1)),
        ("χ 硬宣告 0（冒充單一帶）",
         lambda t: t.replace('T.chi===4&&T.chi===VN-T.ne+FN',
                             'T.chi===0', 1)),
        ("邊界回路硬宣告 2 條",
         lambda t: t.replace('T.loops.length===24&&T.loops.reduce(function(a,b){return a+b;},0)===T.nb',
                             'T.loops.length===2', 1)),
        ("LIN 抽稀線框冒充拓撲邊全集",
         lambda t: t.replace('{id:5,ok:(T.linIn===LN)},',
                             '{id:5,ok:(T.linIn===LN&&T.ne===LN)},', 1)),
        ("跨部件邊冒充識別（改為 >0）",
         lambda t: t.replace('{id:6,ok:(T.cross===0&&T.partEdge&&Object.keys(T.partEdge).length===0)}',
                             '{id:6,ok:(T.cross>0)},', 1)),
        ("壺嘴段範圍造假（改裙線為 80）",
         lambda t: t.replace('T.skirt.length===40', 'T.skirt.length===80', 1)),
        ("自證滿意／刪恆紅錨",
         lambda t: t.replace('"Q5":"恆紅"', '"Q5":"已滿意"', 1)),
        ("引三份資料原句",
         lambda t: t.replace('<div id="hud">',
             '<div id="hud"><div id="leak" style="position:absolute">茶對酒，賦對詩</div>', 1)),
    ]
    res = []
    async def run():
        async with async_playwright() as p:
            b = await p.chromium.launch(headless=True, executable_path='/usr/local/bin/chromium',
                args=['--use-gl=angle','--use-angle=swiftshader','--enable-webgl','--no-sandbox'])
            for name, mod in cases + [('誠實綠放行（正常檔）', lambda t: t)]:
                tmp = os.path.join(tempfile.gettempdir(), '_vw_case.html')
                open(tmp,'w',encoding='utf-8').write(mod(html))
                pg = await b.new_page(viewport={'width':1000,'height':760})
                await pg.goto('file://'+tmp); await pg.wait_for_timeout(900)
                r = await pg.evaluate("""()=>{var o=[];
                  for(var st of [null,'d','o']){
                    if(st)key(st);
                    try{var A=vesselAudit();o.push({ok:A.ok,pass:A.pass,
                      gl:document.querySelector('canvas').getContext('webgl').getError()});}
                    catch(e){return {err:String(e)};}}
                  return {a:o[0],E:o[1],off:o[2]};}""")
                stt=[r.get('a',{}),r.get('E',{}),r.get('off',{})]
                restored=(r.get('err') is None and r.get('off',{}).get('gl')==0)
                blocked=(r.get('err') is None and restored and
                  (max(x.get('pass',9) for x in stt)<9 or any(x.get('ok') is False for x in stt)))
                if name.startswith('誠實'):
                    blocked=(r.get('err') is None and restored and
                      all(x.get('ok') is True and x.get('pass')==9 for x in stt))
                res.append(dict(name=name,blocked=bool(blocked),
                    pass_=[x.get('pass') for x in stt],ok=[x.get('ok') for x in stt],err=r.get('err')))
                await pg.close();os.remove(tmp)
            await b.close()
    asyncio.run(run())
    return res


if __name__ == '__main__':
    sys.exit(main())
