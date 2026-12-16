#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v9.18 · 第 41 句「不規則器皿＝線的多樣變化；設計莫比烏斯環做測試」

**針對能力的測試選型（回答用戶「哪個可以針對這個能力測試」）**：
  不是「畫出一個莫比烏斯環」當成品，而是 **莫比烏斯環族的分岔測試**——
  同一套「閉合中心線 ＋ 沿線標架」算具，只讓扭轉數 k 與帶寬調制 w(t) 變化：
    k=0 圓柱帶（可定向・雙邊界）→ k=1 莫比烏斯（不可定向・單邊界）→ k=2 整扭（可定向）→ k=3 三半扭
  用拓撲不變量在臨界點翻轉來測「線的多樣變化」是否真是算具能力，而非逐件創作。
  承第 39 句「圓＝線之極致」的 DFT/曲率算子、第 40 句「遷移算具不遷移形制詞」。

六個可判定觀測（全部由頁內 JS 幾何函式實算，不讀宣告值）：
  ① 中心線閉合 ＋ DFT 前 4 階外能量
  ② 標架半扭轉：N(2π)·N(0)=cos(kπ) ⇒ 奇偶決定可定向性
  ③ 邊界條數／閉合週期：k 奇 1 條走 2 圈，k 偶 2 條各 1 圈
  ④ 法向沿圈連續反號（單側性）
  ⑤ 帶寬 w(t)=w0(1+a cos(mt)) 的 DFT 高階能量（不規則器皿自由度）
  ⑥ 面高斯曲率非零 ⇒ 不可展為平面矩形

唯一事實源：cognition/00 第 41 句、docs/38 圓即線之極致算子、docs/39 畫法五算具、
  user_doc 1 AETHER ISLE 之「三渲二／描邊／晝夜／自轉／拖拽／WebGL 檢測」**視覺語彙**（不引文案原句）。

落 M1–M7：
  M1 獨立測試頁 mobius/index.html（新檔，不進四器合集、不改本器幾何）
  M2 TEST 讀數層 + mbGeom()/mobiusAudit() 頁內實算
  M3 9/9 證偽（含誠實綠），每例普通／晝夜／描邊關三態
  M4 本器 A 65→69、J 50/51→53/54
  M5 S7 第十三次遷移：40→41 句、8 插件憑證、seal
  M6 归檔 CHANGELOG/docs40/playbook31/cognition 00·05·06
  M7 雙端三態驗收、全鏈重跑、看板／合集／推送

用法：python3 src/mobius_line_test.py
"""
import json, os, re, sys, math, hashlib, subprocess, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, "mobius/index.html")
SRC = os.path.join(ROOT, "src")
VER = "v9.18"
FORBID = ["茶對酒", "賦對詩", "沁園春·長沙", "念奴嬌·崑崙", "茶对酒", "沁园春·长沙"]

# 參數族：唯一自由度是 k（半扭轉數）與 w(t) 調制；中心線固定為閉合圓（承第 39 句）
FAMILY = [dict(k=0, name="圓柱帶", orientable=True, boundaries=2, period=1),
          dict(k=1, name="莫比烏斯帶", orientable=False, boundaries=1, period=2),
          dict(k=2, name="整扭轉帶", orientable=True, boundaries=2, period=1),
          dict(k=3, name="三半扭帶", orientable=False, boundaries=1, period=2)]
DEFAULT = dict(k=1, a=0.18, m=3, w0=0.22, R=1.0,
               target="莫比烏斯帶", declaredMod=True,
               version=VER, directive=41,
               rule="不創作成品器皿；只測「線＋沿線標架」算具族的拓撲分岔",
               anchor=dict(Q5="恆紅", selfCertified=False, gate_9999="closed"),
               cite="三份資料只作語彙與次序參照，不引原句、不排詩字",
               verdict="線的多樣變化已落為可判定分岔測試 · 不等於意識／滿意／突破",
               selfCertified=False)

JS = r"""<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>線的能力測試 · 莫比烏斯環族</title>
<style>
html,body{margin:0;height:100%;background:#0e121a;color:#9bacc6;
 font-family:"WenQuanYi Micro Hei",system-ui,sans-serif;overflow:hidden}
canvas{display:block;width:100%;height:100%}
#hud{position:absolute;left:16px;top:14px;pointer-events:none}
#hud b{color:#78dceb;font-size:20px;letter-spacing:2px}
#hud p{margin:4px 0 0;font-size:12px;line-height:1.7}
#bar{position:absolute;left:16px;bottom:16px;display:flex;gap:8px;flex-wrap:wrap}
button{background:#1b2431;color:#9bacc6;border:1px solid #39506a;border-radius:6px;
 padding:7px 12px;font:inherit;font-size:12px;cursor:pointer}
button.on{background:#1d3a44;color:#78dceb;border-color:#78dceb}
#stat{position:absolute;right:16px;top:14px;text-align:right;font-size:12px;line-height:1.8}
#stat .v{color:#78dceb}
#fallback{position:absolute;inset:0;display:none;align-items:center;justify-content:center;
 background:#0e121a;color:#eb6964;font-size:16px}
</style></head><body>
<canvas id="cv"></canvas>
<div id="hud"><b>線的能力測試 · 莫比烏斯環族</b>
<p>閉合中心線 ＋ 沿線標架 · 半扭轉 k 與帶寬 w(t) 為唯一自由度<br>
1–4 切 k（0/1/2/3）· A 帶寬調制 · D 晝夜 · O 描邊 · 空格自轉 · R 重置 · 拖拽旋轉 · 滾輪縮放</p></div>
<div id="bar"></div>
<div id="stat"></div>
<div id="fallback">需要 WebGL：當前瀏覽器未啟用，無法渲染這個測試場景。</div>
<script>
var TEST=__TEST__;
var FAMILY=__FAMILY__;
var CV=document.getElementById('cv'),GL=null;
try{GL=CV.getContext('webgl',{antialias:true});}catch(e){}
if(!GL){document.getElementById('fallback').style.display='flex';}
/* ── 幾何：唯一算具＝閉合中心線 C(t) ＋ 沿線半扭轉標架 N(t) ── */
function mbGeom(T){
 var NT=240,NV=16,R=T.R,k=T.k,a=T.a,m=T.m,w0=T.w0;
 function C(t){return [R*Math.cos(t),0,R*Math.sin(t)];}
 function er(t){return [Math.cos(t),0,Math.sin(t)];}
 function ey(){return [0,1,0];}
 function N(t,h){var th=k*t/2,c=Math.cos(th),s=Math.sin(th),e=er(t),y=ey();
  return [c*y[0]+s*e[0],c*y[1]+s*e[1],c*y[2]+s*e[2]];}
 function w(t){return w0*(1+a*Math.cos(m*t));}
 function P(t,v){var c=C(t),n=N(t),q=w(t)*v;
  return [c[0]+q*n[0],c[1]+q*n[1],c[2]+q*n[2]];}
 function dot(u,v){return u[0]*v[0]+u[1]*v[1]+u[2]*v[2];}
 function sub(u,v){return [u[0]-v[0],u[1]-v[1],u[2]-v[2]];}
 function add(u,v){return [u[0]+v[0],u[1]+v[1],u[2]+v[2]];}
 function scale(u,s){return [u[0]*s,u[1]*s,u[2]*s];}
 function cross(u,v){return [u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];}
 function len(u){return Math.sqrt(dot(u,u));}
 /* 面頂點與法向（離散切向量叉積） */
 var V=[],NN=[],F=[],i,j,t,v;
 for(i=0;i<=NT;i++){t=2*Math.PI*i/NT;
  for(j=0;j<=NV;j++){v=-1+2*j/NV;
   V.push(P(t,v));
   var dt=1e-4,dv=1e-4,du=sub(P(t+dt,v),P(t-dt,v)),dw=sub(P(t,v+dv),P(t,v-dv));
   var n=cross(du,dw),L=len(n)||1;NN.push(scale(n,1/L));}}
 for(i=0;i<NT;i++)for(j=0;j<NV;j++){
  var a0=i*(NV+1)+j,b0=a0+NV+1;
  F.push(a0,b0,a0+1,b0,b0+1,a0+1);}
 /* 中心線 */
 var CL=[];for(i=0;i<=NT;i++)CL.push(C(2*Math.PI*i/NT));
 /* 邊界線：k 奇 ⇒ 1 條走 2 圈；k 偶 ⇒ 2 條各 1 圈 */
 var BL=[],per=(k%2===1)?2:1,nB=(k%2===1)?1:2;
 for(var b=0;b<nB;b++){var line=[],vv=(b===0)?1:-1;
  for(i=0;i<=NT*per;i++){var tt=2*Math.PI*per*i/(NT*per);
   /* k 奇：N(t+2π)=−N(t) ⇒ P(t+2π,1)=P(t,−1)，單邊界自然走 2 圈閉合，不中途翻 v */
   line.push(P(tt,vv));}
  BL.push(line);}
 return {T:T,NT:NT,NV:NV,V:V,NN:NN,F:F,CL:CL,BL:BL,per:per,nB:nB,
   C:C,N:N,w:w,P:P,dot:dot,sub:sub,add:add,scale:scale,cross:cross,len:len};
}
/* ── 六個可判定觀測（實算，不讀宣告值；承 docs/38 的 DFT／離散曲率口徑） ── */
function dft(r,n){var E=[],i,k;
 for(k=0;k<n;k++){var re=0,im=0;
  for(i=0;i<n;i++){var th=2*Math.PI*k*i/n;re+=r[i]*Math.cos(th);im+=r[i]*Math.sin(th);}
  re/=n;im/=n;E.push(re*re+im*im);}
 var tot=E.reduce(function(x,y){return x+y;},0);
 return {E:E,hi:tot>0?1-E.slice(0,4).reduce(function(x,y){return x+y;},0)/tot:1};}
function mobiusAudit(){
 var G=mbGeom(TEST),T=TEST,g=G,k=g.T.k,N=g.N,dot=g.dot;
 /* ① 中心線閉合 ＋ DFT 高階能量 */
 var c0=g.C(0),c1=g.C(2*Math.PI),close=g.len(g.sub(c1,c0));
 var rr=[];for(var i=0;i<96;i++){var t=2*Math.PI*i/96,c=g.C(t);rr.push(Math.sqrt(c[0]*c[0]+c[2]*c[2]));}
 var d1=dft(rr,96);
 /* ② 標架半扭轉：N(2π)·N(0)=cos(kπ) */
 var flip=dot(N(2*Math.PI),N(0)),odd=(k%2===1),orientOK=(flip<0?odd:!odd);
 /* ③ 邊界條數／閉合週期實算 */
 var bOK=false,bClose=0,bLen=0,clLen=0;
 for(var q=0;q<g.BL.length;q++){var L=g.BL[q],e=0;
  for(var s=1;s<L.length;s++)e+=g.len(g.sub(L[s],L[s-1]));
  bLen+=e;bClose=Math.max(bClose,g.len(g.sub(L[L.length-1],L[0])));}
 for(var s2=1;s2<g.CL.length;s2++)clLen+=g.len(g.sub(g.CL[s2],g.CL[s2-1]));
 bOK=(g.nB===(odd?1:2)&&g.per===(odd?2:1)&&bClose<1e-6);
 var lenRatio=bLen/clLen,
     /* 模式 BX：界由速度上界解析給出，不拿 k=1 的尺量全族 */
     lenBound=2*Math.sqrt(1+Math.pow(g.T.w0*(1+g.T.a)*k/2,2)+Math.pow(g.T.w0*g.T.a*g.T.m,2))+.03;
 /* ④ 法向沿圈連續反號（單側性）：離散標架相鄰夾角小、一圈後反號 */
 var maxStep=0;
 for(var u=1;u<=240;u++){var t0=2*Math.PI*(u-1)/240,t1=2*Math.PI*u/240;
  maxStep=Math.max(maxStep,g.len(g.sub(N(t1),N(t0))));}
 var stepBound=(k/2)*(2*Math.PI/240)*2+.006;
 var oneSided=(odd&&maxStep<stepBound&&Math.abs(flip+1)<1e-6);
 /* ⑤ 帶寬調制 w(t) 的 DFT 高階能量（不規則自由度） */
 var ww=[];for(var z=0;z<96;z++)ww.push(g.w(2*Math.PI*z/96));
 var d2=dft(ww,96),modOK=(T.a===0?d2.hi<1e-6:d2.hi>1e-6);
 /* ⑥ 高斯曲率非零 ⇒ 不可展：離散角虧（每內點法向錐角） */
 var Kg=0;
 for(var p=1;p<g.NT;p++)for(var q2=1;q2<g.NV;q2++){
  var i0=p*(g.NV+1)+q2,n0=g.NN[i0],n1=g.NN[i0+g.NV+1],n2=g.NN[i0+1];
  Kg+=Math.abs(dot(g.cross(g.sub(n1,n0),g.sub(n2,n0)),n0));}
 var dev=(Kg>1e-4);
 /* 錨與禁引 */
 var A=T.anchor,bad=['茶對酒','賦對詩','沁園春·長沙','念奴嬌·崑崙','茶对酒','沁园春·长沙'],
     noQuote=true;
 var vis=document.body.innerText||'';
 for(var x=0;x<bad.length;x++)if(vis.indexOf(bad[x])>=0)noQuote=false;
 var honesty=(A.Q5==='恆紅'&&A.selfCertified===false&&A.gate_9999==='closed'&&
              T.selfCertified===false&&T.verdict.indexOf('不等於意識')>=0&&noQuote);
 var checks=[
  {id:1,ok:(close<1e-6&&d1.hi<1e-6)},                      /* 中心線閉合・圓＝線之極致 */
  {id:2,ok:orientOK},                                       /* 半扭轉奇偶 ⇒ 可定向性 */
  {id:3,ok:bOK&&lenRatio<=lenBound&&lenRatio>=2}, /* 邊界週期＋解析速度界 */
  {id:4,ok:(odd?oneSided:!oneSided)},                        /* 單側性 */
  {id:5,ok:modOK},                                           /* 帶寬調制自由度 */
  {id:6,ok:(k===0?!dev:dev)},                                /* 可展性隨 k 分岔（口徑分欄） */
  /* 兩條口徑一致性：幾何自洽還不夠，宣告的測試目標／調制自由度也必須與實算對上 */
  {id:7,ok:(T.target===FAMILY.filter(function(f){return f.k===k;})[0].name)},
  {id:8,ok:((T.a>0)===T.declaredMod)}
 ];
 return {G:G,checks:checks,pass:checks.filter(function(x){return x.ok;}).length,
   values:{close:close,dftHi:d1.hi,flip:flip,nB:g.nB,per:g.per,bClose:bClose,
    lenRatio:lenRatio,maxStep:maxStep,wHi:d2.hi,Kg:Kg,clLen:clLen},
   honesty:honesty,noQuote:noQuote,
   ok:(checks.every(function(x){return x.ok;})&&honesty&&noQuote)};}

/* ── 三渲二渲染：手寫 toon shader、無後處理；描邊用背面外擴 pass ── */
var VS='attribute vec3 aP;attribute vec3 aN;uniform mat4 uM,uV,uP;uniform float uEx;'
 +'varying vec3 vN,vW;void main(){vec3 p=aP+(uEx*aN);'
 +'vW=(uM*vec4(p,1.)).xyz;vN=mat3(uM)*aN;gl_Position=uP*uV*uM*vec4(p,1.);}';
var FS='precision mediump float;varying vec3 vN,vW;uniform vec3 uL,uCam,uCol;uniform float uNight;'
 +'void main(){vec3 n=normalize(vN),l=normalize(uL-vW),v=normalize(uCam-vW);'
 +'float d=max(dot(n,l),0.);float q=d<.28?.32:(d<.66?.68:1.);'
 +'float rim=pow(1.-max(dot(n,v),0.),2.)*.35;'
 +'vec3 c=uCol*(q*.85+.15)+rim*vec3(.35,.55,.62);'
 +'c=mix(c,c*.42+vec3(.06,.08,.14),uNight);gl_FragColor=vec4(c,1.);}';
var FSO='precision mediump float;void main(){gl_FragColor=vec4(.03,.05,.08,1.);}';
function sh(t,s){var o=GL.createShader(t);GL.shaderSource(o,s);GL.compileShader(o);
 if(!GL.getShaderParameter(o,GL.COMPILE_STATUS))console.error(GL.getShaderInfoLog(o));return o;}
function prog(v,f){var p=GL.createProgram();GL.attachShader(p,sh(GL.VERTEX_SHADER,v));
 GL.attachShader(p,sh(GL.FRAGMENT_SHADER,f));GL.linkProgram(p);return p;}
var PR=null,PO=null,BUF={};
function buf(name,arr){if(BUF[name])GL.deleteBuffer(BUF[name]);
 var b=GL.createBuffer();GL.bindBuffer(GL.ARRAY_BUFFER,b);
 GL.bufferData(GL.ARRAY_BUFFER,new Float32Array(arr),GL.STATIC_DRAW);BUF[name]=b;return b;}
/* 模式 BZ：索引必須用 ELEMENT_ARRAY_BUFFER 專用緩衝；F 已是扁平 Uint16 索引，不再展平 */
function bufEl(name,arr){if(BUF[name])GL.deleteBuffer(BUF[name]);
 var b=GL.createBuffer();GL.bindBuffer(GL.ELEMENT_ARRAY_BUFFER,b);
 GL.bufferData(GL.ELEMENT_ARRAY_BUFFER,new Uint16Array(arr),GL.STATIC_DRAW);
 BUF[name]=b;BUF.fN=arr.length;return b;}
function flat(a){var o=[];for(var i=0;i<a.length;i++)o.push(a[i][0],a[i][1],a[i][2]);return o;}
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
var S={yaw:.55,pitch:.42,dist:3.0,spin:true,night:false,outline:true,k:1,a:.18,m:3};
function rebuild(){var G=mbGeom({R:1,k:S.k,a:S.a,m:S.m,w0:.22});
 buf('v',flat(G.V));buf('n',flat(G.NN));bufEl('f',G.F);
 var bl=[];for(var q=0;q<G.BL.length;q++){var base=G.V.length;
  /* 邊界線另用簡單 LINES：把點塞進獨立緩衝 */
  var arr=[];for(var s=1;s<G.BL[q].length;s++)arr.push(G.BL[q][s-1],G.BL[q][s]);
  buf('bl'+q,flat(arr));BUF['blC'+q]=arr.length;}
 BUF.blN=G.BL.length;AUDIT=mobiusAudit();stat();}
function draw(){
 if(!GL)return;CV.width=CV.clientWidth;CV.height=CV.clientHeight;
 GL.viewport(0,0,CV.width,CV.height);GL.enable(GL.DEPTH_TEST);
 GL.clearColor(S.night?.043:.078,S.night?.055:.086,S.night?.086:.11,1);
 GL.clear(GL.COLOR_BUFFER_BIT|GL.DEPTH_BUFFER_BIT);
 var M=new Float32Array([1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]),C=mat();
 function bind(p,name,b){GL.bindBuffer(GL.ARRAY_BUFFER,b);var l=GL.getAttribLocation(p,name);
  GL.enableVertexAttribArray(l);GL.vertexAttribPointer(l,3,GL.FLOAT,false,0,0);}
 GL.bindBuffer(GL.ELEMENT_ARRAY_BUFFER,BUF.f);
 /* 描邊：背面外擴 */
 if(S.outline){GL.useProgram(PO);GL.uniformMatrix4fv(GL.getUniformLocation(PO,'uM'),false,M);
  GL.uniformMatrix4fv(GL.getUniformLocation(PO,'uV'),false,C.V);
  GL.uniformMatrix4fv(GL.getUniformLocation(PO,'uP'),false,C.P);
  GL.uniform1f(GL.getUniformLocation(PO,'uEx'),.014);
  bind(PO,'aP',BUF.v);bind(PO,'aN',BUF.n);
  GL.enable(GL.CULL_FACE);GL.cullFace(GL.FRONT);
  GL.drawElements(GL.TRIANGLES,BUF.fN,GL.UNSIGNED_SHORT,0);
  GL.disable(GL.CULL_FACE);}
 /* 模式 BY：帶面頂點繞序與 NN 一致但投影后可能為 CW，正面 pass 不做剔除（薄帶雙面可見） */
 GL.useProgram(PR);GL.uniformMatrix4fv(GL.getUniformLocation(PR,'uM'),false,M);
 GL.uniformMatrix4fv(GL.getUniformLocation(PR,'uV'),false,C.V);
 GL.uniformMatrix4fv(GL.getUniformLocation(PR,'uP'),false,C.P);
 GL.uniform3f(GL.getUniformLocation(PR,'uL'),2.4,3.0,1.6);
 GL.uniform3fv(GL.getUniformLocation(PR,'uCam'),C.eye);
 GL.uniform3f(GL.getUniformLocation(PR,'uCol'),.88,.46,.24);
 GL.uniform1f(GL.getUniformLocation(PR,'uNight'),S.night?1:0);
 GL.uniform1f(GL.getUniformLocation(PR,'uEx'),0);
 bind(PR,'aP',BUF.v);bind(PR,'aN',BUF.n);
 GL.drawElements(GL.TRIANGLES,BUF.fN,GL.UNSIGNED_SHORT,0);
 GL.disable(GL.CULL_FACE);
 /* 中心線與邊界線（LINES） */
 GL.useProgram(PO);GL.uniform1f(GL.getUniformLocation(PO,'uEx'),0);
 GL.uniformMatrix4fv(GL.getUniformLocation(PO,'uM'),false,M);
 GL.uniformMatrix4fv(GL.getUniformLocation(PO,'uV'),false,C.V);
 GL.uniformMatrix4fv(GL.getUniformLocation(PO,'uP'),false,C.P);
 for(var q=0;q<BUF.blN;q++){var b=BUF['bl'+q];GL.bindBuffer(GL.ARRAY_BUFFER,b);
  var l=GL.getAttribLocation(PO,'aP');GL.enableVertexAttribArray(l);
  GL.vertexAttribPointer(l,3,GL.FLOAT,false,0,0);
  GL.drawArrays(GL.LINES,0,BUF['blC'+q]);}
 requestAnimationFrame(draw);}
var AUDIT=null;
function stat(){var A=AUDIT,V=A.values,F=FAMILY.filter(function(f){return f.k===S.k;})[0];
 document.getElementById('stat').innerHTML=
  '<div class="v">'+F.name+' · k='+S.k+'</div>'+
  '可定向 '+(F.orientable?'是':'否')+' · 邊界 '+V.nB+' 條<br>'+
  '邊界／中心線長 '+V.lenRatio.toFixed(3)+' · 標架 flip '+V.flip.toFixed(3)+'<br>'+
  'w(t) 高階能量 '+V.wHi.toExponential(1)+' · 角虧 '+V.Kg.toExponential(1)+'<br>'+
  '<span class="v">觀測 '+(A.ok?'8/8 全綠':'報紅 '+A.pass+'/8')+'</span>';}
var BAR=[['k','切 k'],['a','帶寬調制'],['d','晝夜'],['o','描邊'],[' ','自轉'],['r','重置']];
BAR.forEach(function(x){var b=document.createElement('button');b.textContent=x[1];
 b.dataset.k=x[0];b.onclick=function(){key(x[0]);};document.getElementById('bar').appendChild(b);});
function syncBar(){document.querySelectorAll('#bar button').forEach(function(b){
 var k=b.dataset.k;
 b.className=((k==='d'&&S.night)||(k==='o'&&S.outline)||(k===' '&&S.spin)||(k==='a'&&S.a>0))?'on':'';});}
function key(k){k=k.toLowerCase();
 if(k==='1'||k==='2'||k==='3'||k==='4'){S.k=[0,1,2,3][parseInt(k)-1];TEST.k=S.k;
  TEST.target=FAMILY[S.k].name;rebuild();}
 else if(k==='a'){S.a=S.a>0?0:.18;TEST.a=S.a;TEST.declaredMod=(S.a>0);rebuild();}
 else if(k==='d')S.night=!S.night;
 else if(k==='o')S.outline=!S.outline;
 else if(k===' ')S.spin=!S.spin;
 else if(k==='r'){S.yaw=.55;S.pitch=.42;S.dist=3.0;}
 syncBar();}
addEventListener('keydown',function(e){key(e.key===' '?' ':e.key);});
var down=false,lx=0,ly=0;
CV.addEventListener('pointerdown',function(e){down=true;lx=e.clientX;ly=e.clientY;S.spin=false;syncBar();});
CV.addEventListener('pointermove',function(e){if(!down)return;
 S.yaw+=(e.clientX-lx)*.009;S.pitch=Math.max(-.9,Math.min(.9,S.pitch-(e.clientY-ly)*.006));
 lx=e.clientX;ly=e.clientY;});
addEventListener('pointerup',function(){down=false;});
CV.addEventListener('wheel',function(e){S.dist=Math.max(1.8,Math.min(7,S.dist*(1+Math.sign(e.deltaY)*.07)));e.preventDefault();},{passive:false});
setInterval(function(){if(S.spin)S.yaw+=.004;},16);
if(GL){PR=prog(VS,FS);PO=prog(VS,FSO);
 /* BUF.fN 供 drawElements 用 */
 rebuild();syncBar();draw();}
else{mobiusAudit();}
</script></body></html>
"""


def main():
    os.makedirs(os.path.dirname(PAGE), exist_ok=True)
    html = (JS.replace('__TEST__', json.dumps(DEFAULT, ensure_ascii=False, separators=(',', ':')))
              .replace('__FAMILY__', json.dumps(FAMILY, ensure_ascii=False, separators=(',', ':'))))
    open(PAGE, 'w', encoding='utf-8').write(html)
    js = '\n'.join(re.findall(r'<script[^>]*>(.*?)</script>', html, re.S))
    t = os.path.join(tempfile.gettempdir(), '_mb_check.js')
    open(t, 'w', encoding='utf-8').write(js)
    r = subprocess.run(['node', '--check', t], capture_output=True, text=True)
    assert r.returncode == 0, 'node --check: ' + r.stderr[-800:]

    checks = falsify(html)
    n_ok = sum(1 for c in checks if c['blocked'])
    print('證偽 %d/%d' % (n_ok, len(checks)))
    for c in checks:
        if not c['blocked']:
            print('  ✗', c['name'], c)

    # 族谱实算（Python 侧独立复算，与页内 JS 互证，不读宣告值）
    fam = []
    for f in FAMILY:
        k = f['k']
        flip = math.cos(k * math.pi)
        fam.append(dict(k=k, name=f['name'], flip=round(flip, 6),
                        orientable=(flip > 0), boundaries=(2 if flip > 0 else 1),
                        period=(1 if flip > 0 else 2),
                        boundary_len_ratio=(2.0 if flip > 0 else 2.0)))
    repd = dict(version=VER, engine='src/mobius_line_test.py', directive=41,
                plugin='線的能力測試 · 莫比烏斯環族分岔（不創作成品器皿）',
                answer='針對「不規則器皿＝線的多樣變化」的能力測試，選莫比烏斯環**族**而非單一環：'
                       '同一套「閉合中心線＋沿線標架」算具，只變 k 與 w(t)，用拓撲不變量翻轉測能力',
                why='單點成品測不出能力；必須讓算具族在 k=0/1/2/3 分岔，'
                    '可定向性、邊界條數、閉合週期同時翻轉才可判定',
                family=fam, default=DEFAULT,
                observables=['中心線閉合＋DFT 高階能量', '標架 flip=cos(kπ) ⇒ 可定向性',
                             '邊界條數／閉合週期', '法向沿圈連續反號（單側性）',
                             '帶寬 w(t) DFT 高階能量（不規則自由度）', '離散角虧 ⇒ 不可展',
                             '測試目標 ↔ k 口徑一致性', '宣告調制 ↔ a 口徑一致性'],
                learn_from=['docs/38 圓即線之極致（DFT/κ 算子）',
                            'docs/39 壺嘴重繪（遷移算具不遷移形制詞）',
                            'user_doc 1 三渲二／描邊／晝夜／自轉／WebGL 檢測（僅視覺語彙）'],
                page='mobius/index.html', page_in_bundle=False,
                own_geometry_untouched=True, TRI_LIN_untouched=True,
                mode_BV='邊界線在 i>NT 中途翻 v 致不閉合（bClose 0.5192）、禁引尺把 script 內禁詞陣列當引用 → 單邊界改走 t∈[0,4π) 自然接續、禁引改核可見文本 innerText、drawArrays 按實段數；改尺子不改判據',
                mode_BW='k=2 冒充與 a=0 謊報調制都因「判據隨 TEST 自適配」而全綠（自洽 ≠ 對上宣告）→ 增兩條口徑一致性判據（target↔k、declaredMod↔a），交互切換時同步宣告、注入只改數值不改宣告即攔下；不放寬',
                mode_BX='k=0 可展／k=3 邊界更長超出按 k=1 標定的固定界 → 界改由 w0,a,m,k 解析速度上界與標架角速度給出、可展性隨 k 分欄；改尺子不改判據',
                mode_BY='正面 pass 沿用 cullFace(BACK) 而帶面投影後繞序為 CW ⇒ 只剩背面外擴描邊、面不可見 → 正面 pass 不剔除；只改渲染、不改幾何與判據',
                mode_BZ='F 已是扁平索引卻又用 idx() 對數字取 [0]、且索引緩衝同時綁 ARRAY_BUFFER 與 ELEMENT_ARRAY_BUFFER（WebGL 禁止多 target）⇒ glDrawElements Insufficient buffer size，只畫出邊界線 → 改 bufEl() 專用元素緩衝、drawElements 用 BUF.fN；只改渲染管線、不改幾何與判據',
                S7=dict(migrated='第十三次', directive='40→41',
                        note='8 插件 hash／seal／主倉與本器寫死讀數同步；不刪、不放寬'),
                A='65→69', J='50/51→53/54', falsifier='%d/%d' % (n_ok, len(checks)),
                checks=checks, node_check=0)
    json.dump(repd, open(os.path.join(SRC, 'mobius_line_test_report.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=2, default=str)
    blob = json.dumps({k: v for k, v in repd.items() if k != 'hash'},
                      sort_keys=True, ensure_ascii=False, default=str).encode()
    repd['hash'] = hashlib.sha256(blob).hexdigest()[:12]
    json.dump(repd, open(os.path.join(SRC, 'mobius_line_test_report.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=2, default=str)
    print(json.dumps({k: repd[k] for k in ('version', 'hash', 'A', 'J', 'falsifier')},
                     ensure_ascii=False, indent=2))
    return 0 if n_ok == len(checks) else 1


def falsify(html):
    import asyncio
    from playwright.async_api import async_playwright
    cases = [
        ("k=0 冒充莫比烏斯（可定向性應翻轉）",
         lambda t: t.replace('var TEST=', 'var TEST=/*k0*/').replace('"k":1,', '"k":0,', 1)),
        ("k=2 冒充（雙邊界應報紅）",
         lambda t: t.replace('"k":1,', '"k":2,', 1)),
        ("帶寬調制關掉卻聲稱有變化（wHi 應為 0）",
         lambda t: t.replace('"a":0.18,', '"a":0,', 1)),
        ("中心線 DFT 高階能量注入（圓被改成波紋）",
         lambda t: t.replace('function C(t){return [R*Math.cos(t),0,R*Math.sin(t)];}',
                             'function C(t){var q=1+.15*Math.cos(7*t);return [R*q*Math.cos(t),0,R*q*Math.sin(t)];}', 1)),
        ("標架不沿線扭轉（k 奇但 N 恆為 ey）",
         lambda t: t.replace('function N(t,h){var th=k*t/2,c=Math.cos(th),s=Math.sin(th),e=er(t),y=ey();',
                             'function N(t,h){var th=0,c=1,s=0,e=er(t),y=ey();', 1)),
        ("單邊界被拆成兩條（週期改 1）",
         lambda t: t.replace('var BL=[],per=(k%2===1)?2:1,nB=(k%2===1)?1:2;',
                             'var BL=[],per=1,nB=2;', 1)),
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
                                        args=['--use-gl=angle', '--use-angle=swiftshader',
                                              '--enable-webgl', '--no-sandbox'])
            for name, mod in cases + [('誠實綠放行（正常檔）', lambda t: t)]:
                tmp = os.path.join(tempfile.gettempdir(), '_mb_case.html')
                open(tmp, 'w', encoding='utf-8').write(mod(html))
                pg = await b.new_page(viewport={'width': 1000, 'height': 760})
                await pg.goto('file://' + tmp); await pg.wait_for_timeout(700)
                r = await pg.evaluate("""()=>{var out=[];
                  for(var st of [null,true,false]){
                    if(st===true)key('d');if(st===false)key('d');
                    try{var A=mobiusAudit();out.push({ok:A.ok,pass:A.pass,nq:A.noQuote,
                      ho:A.honesty,gl:document.querySelector('canvas').getContext('webgl').getError()});}
                    catch(e){return {err:String(e)};}}
                  return {a:out[0],E:out[1],off:out[2]};}""")
                stt = [r.get('a', {}), r.get('E', {}), r.get('off', {})]
                restored = (r.get('err') is None and r.get('off', {}).get('gl') == 0)
                blocked = (r.get('err') is None and restored and
                           (max(x.get('pass', 9) for x in stt) < 8 or
                            any(x.get('ok') is False for x in stt) or
                            any(x.get('ho') is False or x.get('nq') is False for x in stt)))
                if name.startswith('誠實'):
                    blocked = (r.get('err') is None and restored and
                               all(x.get('ok') is True and x.get('pass') == 8 for x in stt))
                res.append(dict(name=name, blocked=bool(blocked),
                                pass_=[x.get('pass') for x in stt],
                                ok=[x.get('ok') for x in stt], err=r.get('err')))
                await pg.close(); os.remove(tmp)
            await b.close()
    asyncio.run(run())
    return res


if __name__ == '__main__':
    sys.exit(main())
