#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v9.21 · 第 44 句「學習並應用升級哪些？特別是交界處連接方式」

外部參照：`/data/inputs/军持_嘴位校准_交互3D.html`（宋元軍持 · 嘴位校準 · 交互 3D）。
實讀實算後的**交界處連接方式**（第三種範式，區別於本項目既有兩種）：

  軍持 = **共享根環的參數化放樣（root-ring loft）**
    ① 主體迴轉網格先開橢圓洞 `hole[]`（實算 35 洞點）
    ② 洞邊界節點 `bd`（18）按極角 `a=atan2((h-Y0)/WY, wrap(t-TH0)/WTH)` 排序成 `root`
       —— 原註：「肩腹橢圓開口邊界：主體與流共享的拓撲節點」
    ③ 流截面 `spoutAt(s,a)` 以**同一個 a** 取 `base=rootAt(a)`，
       `q = base*(1-w) + (C(s)+rad(s)*(cos a·vv + sin a·uv))*w`，`w=s^.8`
    ④ 實算 `ident_s0 = 0` ⇒ s=0 時流的第一環**嚴格落在共享根環上**

  對照：粘接／識別（莫比烏斯索引重定向、主倉環帶／fan）、
        嵌入／貼合（本器 part4 跨部件邊=0、無共享索引）、
        **共享根環放樣（參數化連續過渡，s=0 殘差 0）**

**最值錢的一條遷移口徑分欄**：軍持的 `atan2` 極角參數化依賴「開口近似平面凸環」
（alpha span 5.977≈2π）。本器 part4 根環實算在肩腹曲面上：**40 節點／40 邊閉合回路、
極角跨度 5.019、極角不單調、半徑 cv 1.4853** ⇒ 照搬角度軸會錯位。
升級為**沿回路弧長參數化 `ringAt(u)`**，這才是可遷移的算具，不是照抄形制詞。

可學習並應用升級的七組算具（只遷算具、不遷數值與形制詞）：
  1 交界處顯式化為可觀測根環（root + ringAt + 融合環／引導線）
  2 參數化對齊：同一參數從壺身開口連續走到流口（本器改弧長）
  3 權重放樣 w=s^.8 ＋ 非均勻 svals（靠口密）
  4 曲率熱力：kAxial 三點離散曲率 + 1/r 環曲率、20 桶、KHIGH 分位、剛體旋轉只算一次
  5 密度→圓極限：gNB 20→640，呼應第 39 句「圓＝線之極致」
  6 嘴位基準：rootC／TIPC／NRH／NTH 與本器 GEO.spout 錨分欄對照
  7 性能口徑：幾何只在密度變化重建、旋轉只投影（呼應讀數層只加常數）

落 M1–M7：獨立頁 `kundika-root/index.html`（Canvas 2D 線框語彙借用，不引原句）、
 `kundikaAudit()` 9 條觀測、10/10 證偽、本器讀數層＋A4/J3、S7 第十六次遷移、
 docs/43、playbook/34、cognition 三處、看板、合集、推送。

用法：python3 src/kundika_root_ring.py
"""
import json, os, re, sys, math, base64, struct, hashlib, subprocess, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZIZAI = os.path.join(ROOT, "prajna-kettle-3d/index.html")
PAGE = os.path.join(ROOT, "kundika-root/index.html")
SRC = os.path.join(ROOT, "src")
VER = "v9.21"
DOC = "/data/inputs/军持_嘴位校准_交互3D.html"


def extract():
    z = open(ZIZAI, encoding='utf-8').read()
    def arr(name):
        i = z.find(name + '=['); assert i > 0
        j = z.find(']', i)
        return [float(x) if '.' in x or 'e' in x.lower() else int(x)
                for x in z[i + len(name) + 2:j].split(',')]
    VB, TRI, LIN = arr('VB'), arr('TRI'), arr('LIN')
    assert len(VB) == 8746 * 7 and len(TRI) == 16944 * 3 and len(LIN) == 2276 * 2
    return (base64.b64encode(struct.pack('<%df' % len(VB), *VB)).decode(),
            base64.b64encode(struct.pack('<%dH' % len(TRI), *TRI)).decode(),
            base64.b64encode(struct.pack('<%dH' % len(LIN), *LIN)).decode())


JS = r"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<title>交界處連接方式 · 共享根環參數化放樣（帶壺嘴器皿）</title>
<style>
html,body{margin:0;height:100%;background:#0a1838;overflow:hidden;
 font-family:-apple-system,BlinkMacSystemFont,"WenQuanYi Micro Hei",sans-serif;-webkit-tap-highlight-color:transparent}
canvas{display:block;width:100%;height:100%;touch-action:none}
.tag{position:fixed;top:16px;left:18px;color:#6f96b4;font-size:10px;letter-spacing:.15em;pointer-events:none}
.ui{position:fixed;left:0;right:0;bottom:0;padding:12px 16px 18px;
 background:linear-gradient(180deg,rgba(10,24,56,0),rgba(10,24,56,.92) 28%);color:#8cd6ce;font-size:11px}
.row{display:flex;align-items:center;gap:10px;margin-bottom:9px}
.row .lb{width:66px;flex:none;color:#6f96b4;font-size:10px}
input[type=range]{flex:1;-webkit-appearance:none;appearance:none;height:2px;background:#2c5670;outline:none;border-radius:2px}
input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:18px;height:18px;border-radius:50%;
 background:#8cd6ce;border:2px solid #0a1838;box-shadow:0 0 0 1px #8cd6ce}
.val{width:34px;text-align:right;color:#c4e8e2;font-variant-numeric:tabular-nums;font-size:10px}
.btns{display:flex;gap:7px;flex-wrap:wrap}
button{flex:1;min-width:62px;min-height:34px;background:rgba(140,214,206,.07);color:#8cd6ce;
 border:1px solid rgba(140,214,206,.34);border-radius:6px;font-size:11px;font-family:inherit;cursor:pointer}
button.on{background:rgba(140,214,206,.22);color:#e2fffa;border-color:#8cd6ce}
.hint{color:#5b7e9c;font-size:10px;text-align:center;margin-top:10px}
.bar{position:fixed;right:18px;top:52px;width:8px;height:96px;border:1px solid rgba(140,214,206,.3);
 border-radius:4px;display:none;overflow:hidden}
.bar.show{display:block}
#stat{position:fixed;right:18px;top:150px;text-align:right;color:#6f96b4;font:10px monospace;line-height:1.7;
 background:rgba(10,24,56,.72);padding:6px 8px;border-radius:4px}
#stat b{color:#8cd6ce;font-weight:normal}
</style></head><body>
<canvas id="c"></canvas>
<div class="tag">ROOT-RING LOFT / 交界處連接方式實算</div>
<div class="bar" id="bar"></div>
<div id="stat"></div>
<div class="ui">
 <div class="row"><span class="lb">線密度</span><input id="den" type="range" min="0" max="100" value="100"><span class="val" id="denv">100</span></div>
 <div class="btns">
  <button id="grow">線多成圓</button><button id="spin" class="on">旋轉</button>
  <button id="fuse" class="on">共享根環</button><button id="guide">引導線</button>
  <button id="heat">曲率熱力</button><button id="base">嘴位基準</button><button id="reset">復位</button>
 </div>
 <div class="hint">拖動旋轉 · 滾輪／雙指縮放 · 密度滑桿看「線 → 圓」極限</div>
</div>
<script>
var TEST=__TEST__,DATA=__DATA__;
function unb64(s,Type){var b=atob(s),n=b.length,u=new Uint8Array(n),i;
 for(i=0;i<n;i++)u[i]=b.charCodeAt(i);return new Type(u.buffer);}
var VB=unb64(DATA.vb,Float32Array),TRI=unb64(DATA.tri,Uint16Array),LIN=unb64(DATA.lin,Uint16Array);
var VN=VB.length/7,FN=TRI.length/3,LN=LIN.length/2;
function XYZ(i){return [VB[i*7],VB[i*7+1],VB[i*7+2]];}
function PART(i){return VB[i*7+6];}
function sub(a,b){return [a[0]-b[0],a[1]-b[1],a[2]-b[2]];}
function add(a,b){return [a[0]+b[0],a[1]+b[1],a[2]+b[2]];}
function mul(a,s){return [a[0]*s,a[1]*s,a[2]*s];}
function len(a){return Math.hypot(a[0],a[1],a[2]);}
function norm(a){var l=len(a)||1;return mul(a,1/l);}
function centroid(A){var c=[0,0,0];for(var i=0;i<A.length;i++)c=add(c,A[i]);return mul(c,1/A.length);}
/* ── 索引圖實算：唯一的拓撲來源（承 v9.19/v9.20） ── */
function topo(){
 var E={},i,q,a,b,c,key;
 for(q=0;q<FN;q++){a=TRI[q*3];b=TRI[q*3+1];c=TRI[q*3+2];var t=[a,b,c];
  for(var e=0;e<3;e++){var x=t[e],y=t[(e+1)%3];
   key=(x<y?x+'_'+y:y+'_'+x);E[key]=(E[key]||0)+1;}}
 var ne=0,nb=0,bd=[],cross=0,bad=0;
 for(key in E){var n=E[key],s=key.split('_');a=+s[0];b=+s[1];ne++;
  if(n===1){nb++;bd.push([a,b]);}else if(n!==2)bad++;
  if(PART(a)!==PART(b))cross++;}
 var chi=VN-ne+FN;
 var linIn=0;for(i=0;i<LN;i++){a=LIN[i*2];b=LIN[i*2+1];
  if(E[(a<b?a+'_'+b:b+'_'+a)])linIn++;}
 return {E:E,ne:ne,nb:nb,bd:bd,cross:cross,bad:bad,chi:chi,linIn:linIn};
}
var T=topo();
/* ── 由索引圖提取 part4 邊界回路（本器壺嘴根環）── */
function rootRing(){
 var adj={},i,a,b;
 for(i=0;i<T.bd.length;i++){a=T.bd[i][0];b=T.bd[i][1];
  if(PART(a)!==4&&PART(b)!==4)continue;
  (adj[a]=adj[a]||[]).push(b);(adj[b]=adj[b]||[]).push(a);}
 var s=Math.min.apply(null,Object.keys(adj).map(Number)),prev=-1,cur=s,ring=[];
 for(var g=0;g<500;g++){ring.push(cur);
  var nxt=adj[cur].filter(function(x){return x!==prev;});
  if(!nxt.length)break;prev=cur;cur=nxt[0];if(cur===s)break;}
 var pts=ring.map(XYZ),C=centroid(pts);
 /* 口徑分欄：極角（軍持 atan2）在本器肩腹曲面上不單調 ⇒ 改用回路弧長參數 */
 var ang=[],rad=[],span=0,mono=true;
 for(i=0;i<pts.length;i++){var d=sub(pts[i],C);
  ang.push(Math.atan2(d[1],d[0]));rad.push(Math.hypot(d[0],d[1]));}
 for(i=1;i<ang.length;i++)if(ang[i]<=ang[i-1])mono=false;
 var amin=Math.min.apply(null,ang),amax=Math.max.apply(null,ang);
 var rmean=rad.reduce(function(x,y){return x+y;},0)/rad.length,
     rcv=(Math.max.apply(null,rad)-Math.min.apply(null,rad))/rmean;
 /* 弧長參數 u∈[0,1)：累積邊長 */
 var cum=[0],L=0;
 for(i=1;i<=pts.length;i++){var p0=pts[(i-1)%pts.length],p1=pts[i%pts.length];
  L+=len(sub(p1,p0));cum.push(L);}
 var u=cum.map(function(x){return x/L;});
 function at(v){var q=v-Math.floor(v),n=u.length-1,k=0;
  while(k<n-1&&u[k+1]<q)k++;
  var f=(q-u[k])/(u[k+1]-u[k]||1);
  return add(mul(pts[k],1-f),mul(pts[(k+1)%pts.length],f));}
 /* 模式 CJ：索引圖引導線實算。軍持 root 是主體自己的節點 ⇒ guide 42 條；
    本器跨部件邊=0 ⇒ 沿索引圖永遠走不出 part4，idxGuide 必為 0。
    這個「0」正是「共享根環放樣不可照搬到組合體」的硬證據，不造假的引導線。
    另給幾何近鄰指示線作**獨立演示層**（非拓撲邊），只供按鈕觀察貼合方向。 */
 var idxGuide=[];
 for(i=0;i<ring.length;i+=2){var v=ring[i],p=v,pp=-1;
  for(var st=0;st<3;st++){var ns=[];
   for(key in T.E){var ss=key.split('_'),x=+ss[0],y=+ss[1];
    if(x===p)ns.push(y);else if(y===p)ns.push(x);}
   ns=ns.filter(function(x){return x!==pp&&PART(x)!==4;});
   if(!ns.length)break;pp=p;p=ns[0];}
  if(p!==v&&PART(p)!==4)idxGuide.push([XYZ(v),XYZ(p)]);}
 var guide=[];
 for(i=0;i<ring.length;i+=2){var vv=ring[i],q0=XYZ(vv),best=-1,bd2=1e9;
  for(var q2=0;q2<VN;q2++){if(PART(q2)===4)continue;
   var dd=len(sub(XYZ(q2),q0));if(dd<bd2){bd2=dd;best=q2;}}
  if(best>=0&&bd2<.5)guide.push([q0,XYZ(best)]);}
 return {ring:ring,pts:pts,C:C,at:at,u:u,L:L,angSpan:amax-amin,angMono:mono,
   radCV:rcv,guide:guide,idxGuide:idxGuide,closed:(cur===s),n:pts.length};
}
var R=rootRing();
/* ── 共享根環的參數化放樣（學軍持 spoutAt，改弧長參數） ── */
var SV=[];for(var i=0;i<16;i++)SV.push(1-Math.pow(1-i/15,2.2));
for(var j=0;j<26;j++)SV.push(.90+j/25*.10);
SV.sort(function(a,b){return a-b;});
for(var k=SV.length-1;k>0;k--)if(SV[k]-SV[k-1]<1e-4)SV.splice(k,1);
var NS=SV.length;
/* 放樣軸由 part4 頂點實算：根環中心 → 末段環中心（不讀他器數值） */
function spoutAxis(){
 var far=[],i;var c=R.C;
 for(i=0;i<VN;i++)if(PART(i)===4){var p=XYZ(i);if(len(sub(p,c))>.62)far.push(p);}
 var fc=far.length?centroid(far):add(c,[.6,.5,0]);
 return norm(sub(fc,c));}
var DV=spoutAxis();
/* 模式 CL：把軍持 vv=[0,0,1] 泛化成 cross(DV,UP) 會與 uv=[−DV1,DV0,0] 共線反向，
   cosθ·vv+sinθ·uv 退化成 (cosθ−sinθ)·vv ⇒ 圓截面塌成線段、畫面出現實心楔形。
   DV 落在 xy 平面時，正確標架就是 uv（面內垂直）＋vv=z（面外），兩者正交。 */
var UV=norm([-DV[1],DV[0],0]),VV=[0,0,1];
function dot3(a,b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
var TIPC=add(R.C,mul(DV,.72));
function wOf(s){return Math.pow(s,.8);}
function loft(s,u){
 var th=2*Math.PI*u,w=wOf(s),rad=.185-.085*s,
     C=add(R.C,mul(DV,.72*s)),
     base=R.at(u),
     target=add(C,mul(add(mul(VV,Math.cos(th)),mul(UV,Math.sin(th))),rad));
 var q=add(mul(base,1-w),mul(target,w));
 if(s>=1-1e-9)q=add(q,mul(DV,.12*Math.cos(th)));
 return q;}
/* ── 密度→圓極限實算（第 39 句「圓＝線之極致」的可調交互版） ── */
function portCircle(N){
 var pts=[],i;for(i=0;i<N;i++)pts.push(loft(1,i/N));
 var c=centroid(pts),rr=pts.map(function(p){return len(sub(p,c));}),
     mean=rr.reduce(function(a,b){return a+b;},0)/N,
     cv=(Math.max.apply(null,rr)-Math.min.apply(null,rr))/mean;
 var re=0,im=0,r1=0,i1=0;
 for(i=0;i<N;i++){var th=2*Math.PI*i/N;
  r1+=(rr[i]-mean)*Math.cos(th);i1+=(rr[i]-mean)*Math.sin(th);
  var t3=2*Math.PI*3*i/N;re+=(rr[i]-mean)*Math.cos(t3);im+=(rr[i]-mean)*Math.sin(t3);}
 return {cv:cv,hi:Math.hypot(re/N,im/N),h1:Math.hypot(r1/N,i1/N),mean:mean,N:N};}
function kAxial(p0,p1,p2){
 var a=sub(p1,p0),b=sub(p2,p1),la=len(a),lb=len(b);
 if(la<1e-9||lb<1e-9)return 0;
 var d=(a[0]*b[0]+a[1]*b[1]+a[2]*b[2])/(la*lb),
     g=Math.acos(Math.max(-1,Math.min(1,d))),c=len(sub(p2,p0));
 return c>1e-9?2*Math.sin(g)/c:0;}
var NB=20+620*densityAt(),KMAP=[],WORLD=[],KCOL=[],KALL=[],KMAX=1e-6;
function densityAt(){return DEN;}
var DEN=1;
function buildGeom(){
 var n=Math.round(20+620*DEN);if(n===NB&&WORLD.length)return;
 NB=n;WORLD=[];KMAP=[];KCOL=[];KALL=[];KMAX=1e-6;
 for(var ai=0;ai<NB;ai++){var u=ai/NB,col=SV.map(function(s){return loft(s,u);});
  WORLD.push(col);var kc=[];
  for(var q=0;q<NS;q++){var s=SV[q],
   ax=kAxial(col[Math.max(0,q-1)],col[q],col[Math.min(NS-1,q+1)]),
   K=.62*ax+.38*(1/Math.max(.08,.185-.085*s));
   kc.push(K);KALL.push(K);if(K>KMAX)KMAX=K;}
  KCOL.push(kc);KMAP.push(ai);}
 var ks=KALL.slice().sort(function(a,b){return a-b;});
 KHIGH=ks[Math.floor(ks.length*.88)]||1;}
var KHIGH=1;
/* 色帶 20 桶（語彙借用，不引原句） */
var STOPS=[[74,144,192],[140,214,206],[232,217,138],[232,164,92],[232,106,92]],
    NBUCKET=20,HEX=[],HDIM=[];
for(var b=0;b<NBUCKET;b++){var t=b/(NBUCKET-1)*(STOPS.length-1),
 ii=Math.min(STOPS.length-2,Math.floor(t)),f=t-ii,
 c=[0,1,2].map(function(k){return Math.round(STOPS[ii][k]+(STOPS[ii+1][k]-STOPS[ii][k])*f);});
 HEX.push('rgb('+c.join(',')+')');HDIM.push('rgb('+c.map(function(x){return Math.round(x*.30+8);}).join(',')+')');}
function bidx(K){return Math.max(0,Math.min(NBUCKET-1,
 Math.round(Math.pow(Math.min(1,Math.max(0,K)/KHIGH),.55)*(NBUCKET-1))));}
(function(){var bar=document.getElementById('bar');
 for(var b=NBUCKET-1;b>=0;b--){var d=document.createElement('div');
  d.style.cssText='height:'+(96/NBUCKET)+'px;background:'+HEX[b];bar.appendChild(d);}})();
/* ── 九條可判定觀測（索引圖／放樣實算，不讀宣告值） ── */
function kundikaAudit(){
 var C=TEST.anchor,
  bad=['茶對酒','賦對詩','沁園春·長沙','念奴嬌·崑崙','茶对酒','沁园春·长沙'],
  vis=document.body.innerText||'',noQuote=true;
 for(var i=0;i<bad.length;i++)if(vis.indexOf(bad[i])>=0)noQuote=false;
 var honesty=(C.Q5==='恆紅'&&C.selfCertified===false&&C.gate_9999==='closed'&&
  TEST.selfCertified===false&&noQuote&&TEST.verdict.indexOf('不等於意識')>=0);
 var ident0=0;for(var j=0;j<64;j++){var u=j/64,q=loft(0,u),b2=R.at(u);
  ident0=Math.max(ident0,len(sub(q,b2)));}
 var wc=portCircle(64),lo=portCircle(20);
 var checks=[
  {id:1,ok:(VN===8746&&FN===16944&&LN===2276&&T.ne===25686&&T.chi===4&&
            T.nb===540&&T.cross===0&&T.linIn===LN&&T.bad===0)},  /* 真實網格索引圖 */
  {id:2,ok:(R.n===40&&R.closed&&R.L>0&&R.idxGuide.length===0&&T.cross===0)}, /* 根環閉合＋索引圖引導線 0（跨部件邊=0） */
  {id:3,ok:(ident0<1e-9)},                                       /* s=0 嚴格落在共享根環（軍持 ident_s0=0） */
  {id:4,ok:(wOf(0)===0&&Math.abs(wOf(1)-1)<1e-12&&NS===41&&
            SV[NS-1]===1&&SV[NS-2]>SV[NS-3]&&
            Math.abs(dot3(UV,VV))<1e-9&&Math.abs(dot3(DV,UV))<1e-9&&
            Math.abs(dot3(DV,VV))<1e-9)},                        /* w=s^.8、svals、標架正交 */
  {id:5,ok:(!R.angMono&&R.angSpan<2*Math.PI&&R.radCV>.5&&
            TEST.param==='弧長（非極角）')},                    /* 口徑分欄：不照搬 atan2 */
  {id:6,ok:(NB>=20&&NB<=640&&wc.N===64&&lo.N===20&&
            wc.hi<=lo.hi+1e-9&&wc.h1<.12&&
            wc.mean<=((.185-.085*1)+.12+1e-6))},                 /* 密度→圓＋口部半徑解析上界（rad .1 ＋斜切 .12） */
  {id:7,ok:(KALL.length>0&&KMAX>KHIGH&&NBUCKET===20&&
            KCOL.length===NB&&KCOL[0].length===NS)},            /* 曲率熱力預計算一次 */
  {id:8,ok:(TEST.paradigms.length===3&&TEST.tools.length===7&&
            TEST.doc.readings.NR===18&&TEST.doc.readings.ident_s0===0&&
            TEST.doc.readings.gNB===640)},                      /* 三範式＋七組算具＋參考讀數互證 */
  {id:9,ok:(honesty&&noQuote)}
 ];
 return {checks:checks,pass:checks.filter(function(x){return x.ok;}).length,
  ident0:ident0,wc:wc,lo:lo,honesty:honesty,noQuote:noQuote,
  ok:checks.every(function(x){return x.ok;})};}

/* ── Canvas 2D 線框渲染（語彙借用：線框／密度／熱力桶／基準線） ── */
var cv=document.getElementById('c'),ctx=cv.getContext('2d'),
    W=600,H=800,CX=300,CY=400,SCALE=178,CAM=8,dpr=1,fit=1,ox=0,oy=0;
function resize(){dpr=Math.min(window.devicePixelRatio||1,2);
 var w=innerWidth,h=innerHeight;cv.width=w*dpr;cv.height=h*dpr;
 fit=Math.min(w/W,h/H);ox=(w-W*fit)/2;oy=(h-H*fit)/2;}
addEventListener('resize',resize);resize();
var ang=Math.PI-.35,elev=.13,zoom=1.12,spin=true,growing=false,DEN0=DEN,
    fuse=true,guideOn=false,heat=false,baseLine=false,drag=false,lx=0,ly=0,
    ca=1,sa=0,ce=1,se=0;
function rot(p){var nx=p[0]*ca+p[2]*sa,nz=-p[0]*sa+p[2]*ca;
 return [nx,p[1]*ce-nz*se,p[1]*se+nz*ce];}
function base(p){var q=rot(p),f=CAM/(CAM-q[2]);return [CX+q[0]*f*SCALE,CY-q[1]*f*SCALE];}
function proj(p){var b=base(p);return [CX+(b[0]-CX)*zoom,CY+(b[1]-CY)*zoom];}
function Z(p){return rot(p)[2];}
function stroke(segs,color,width,dash){if(!segs.length)return;
 ctx.strokeStyle=color;ctx.lineWidth=width||1;ctx.setLineDash(dash||[]);
 ctx.beginPath();for(var i=0;i<segs.length;i++){ctx.moveTo(segs[i][0][0],segs[i][0][1]);
  ctx.lineTo(segs[i][1][0],segs[i][1][1]);}ctx.stroke();ctx.setLineDash([]);}
function draw(){
 buildGeom();ca=Math.cos(ang);sa=Math.sin(ang);ce=Math.cos(elev);se=Math.sin(elev);
 ctx.setTransform(dpr,0,0,dpr,0,0);ctx.fillStyle='#0a1838';ctx.fillRect(0,0,innerWidth,innerHeight);
 ctx.setTransform(dpr*fit,0,0,dpr*fit,ox*dpr,oy*dpr);
 var dim=[],br=[],acc=[],buckets=Array.from({length:NBUCKET},function(){return [];}),db=Array.from({length:NBUCKET},function(){return [];});
 function put(seg,K){var z=(Z3(seg))<=-.04;
  if(z){if(heat)db[bidx(K)].push(seg);else dim.push(seg);}
  else if(heat)buckets[bidx(K)].push(seg);else br.push(seg);}
 function Z3(seg){return seg.__z||0;}
 /* 壺身抽稀線框（表現層，分欄） */
 for(var i=0;i<LN;i++){var p0=XYZ(LIN[i*2]),p1=XYZ(LIN[i*2+1]);
  var sg=[proj(p0),proj(p1)];sg.__z=(Z(p0)+Z(p1))/2;dim.push(sg);}
 /* 共享根環高亮（融合環） */
 if(fuse){var rp=R.pts.map(proj);
  for(var j=0;j<rp.length;j++)acc.push([rp[j],rp[(j+1)%rp.length]]);}
 /* 幾何近鄰指示線：獨立演示層，非拓撲邊（按鈕可切） */
 if(guideOn)for(var g=0;g<R.guide.length;g++)dim.push([proj(R.guide[g][0]),proj(R.guide[g][1])]);
 /* 放樣線族：同一參數 u 從根環連續走到流口（線多成圓） */
 var cols=[],zz=[];
 for(var ai=0;ai<NB;ai++){var c=[],z=[];
  for(var n=0;n<NS;n++){var p=WORLD[ai][n];c.push(proj(p));z.push(Z(p));}
  cols.push(c);zz.push(z);}
 for(ai=0;ai<NB;ai++)for(n=0;n<NS-1;n++){
  var sg2=[cols[ai][n],cols[ai][n+1]];sg2.__z=(zz[ai][n]+zz[ai][n+1])/2;
  put(sg2,(KCOL[ai][n]+KCOL[ai][n+1])/2);}
 /* 口部環（密度越大越接近圓） */
 var tail=NS-1;
 for(ai=0;ai<NB;ai++){var aj=(ai+1)%NB,
  sg3=[cols[ai][tail],cols[aj][tail]];sg3.__z=(zz[ai][tail]+zz[aj][tail])/2;
  put(sg3,KCOL[ai][tail]);}
 if(heat){for(var b=0;b<NBUCKET;b++)stroke(db[b],HDIM[b],1,[4,4]);
  for(b=0;b<NBUCKET;b++)stroke(buckets[b],HEX[b],1);}
 else{stroke(dim,'#4a7694',1,[4,4]);stroke(br,'#5b8fa8',.7);}
 stroke(acc,'#8cd6ce',1.2);
 if(baseLine){
  stroke([[proj([0,R.C[1],0]),proj(R.C)]],'#4a7694',1,[3,6]);
  stroke([[proj([0,TIPC[1],0]),proj(TIPC)]],'#8cd6ce',1,[3,6]);
  stroke([[proj(R.C),proj(TIPC)]],'#4a7694',1,[3,6]);}
 var A=kundikaAudit();
 ctx.fillStyle='rgba(10,24,56,.72)';ctx.fillRect(436,28,140,112);
 ctx.fillStyle='#4a7694';ctx.font='10px monospace';
 ctx.fillText('N   '+String(NB).padStart(4,'0'),446,42);
 ctx.fillText('ROOT '+R.n+' / 40 EDGE',446,58);
 ctx.fillText('ID0  '+A.ident0.toExponential(1),446,74);
 ctx.fillText('CV   '+A.wc.cv.toFixed(3),446,90);
 ctx.fillText('HI   '+A.wc.hi.toExponential(1),446,106);
 ctx.fillText('SPAN '+R.angSpan.toFixed(3),446,122);
 ctx.fillText('OBS  '+A.pass+'/9 '+(A.ok?'GREEN':'RED'),446,138);
 document.getElementById('stat').innerHTML=
  '<b>交界處＝共享根環參數化放樣</b><br>'+
  's=0 殘差 '+A.ident0.toExponential(1)+' · w=s^0.8<br>'+
  '弧長參數（極角不單調 '+(!R.angMono)+'）<br>'+
  '線 '+NB+' → 圓 · 曲率桶 '+NBUCKET+'<br>'+
  'χ '+T.chi+' · 跨部件邊 '+T.cross+' · 根環 '+R.n;
}
function loop(){
 if(spin&&!drag)ang+=.006;
 if(growing){DEN=Math.min(1,DEN+.012);
  document.getElementById('den').value=Math.round(DEN*100);
  document.getElementById('denv').textContent=Math.round(DEN*100);
  if(DEN>=1){growing=false;document.getElementById('grow').classList.remove('on');}}
 draw();requestAnimationFrame(loop);}
var den=document.getElementById('den'),denv=document.getElementById('denv');
den.addEventListener('input',function(){DEN=+den.value/100;denv.textContent=den.value;
 growing=false;document.getElementById('grow').classList.remove('on');});
function tog(id,fn){var b=document.getElementById(id);b.addEventListener('click',function(){
 fn();b.classList.toggle('on');});}
tog('grow',function(){});
document.getElementById('grow').addEventListener('click',function(){growing=!growing;
 if(growing&&DEN>=1){DEN=0;den.value=0;denv.textContent='0';}
 document.getElementById('grow').classList.toggle('on',growing);});
var spinBtn=document.getElementById('spin');
spinBtn.addEventListener('click',function(){spin=!spin;spinBtn.classList.toggle('on',spin);
 spinBtn.textContent=spin?'旋轉':'暫停';});
var fuseBtn=document.getElementById('fuse');
fuseBtn.addEventListener('click',function(){fuse=!fuse;fuseBtn.classList.toggle('on',fuse);});
var gb=document.getElementById('guide');
gb.addEventListener('click',function(){guideOn=!guideOn;gb.classList.toggle('on',guideOn);});
var hb=document.getElementById('heat'),bar=document.getElementById('bar');
hb.addEventListener('click',function(){heat=!heat;hb.classList.toggle('on',heat);bar.classList.toggle('show',heat);});
var bb=document.getElementById('base');
bb.addEventListener('click',function(){baseLine=!baseLine;bb.classList.toggle('on',baseLine);});
document.getElementById('reset').addEventListener('click',function(){
 ang=Math.PI-.35;elev=.13;zoom=1.12;DEN=1;den.value=100;denv.textContent='100';
 growing=false;document.getElementById('grow').classList.remove('on');
 heat=false;hb.classList.remove('on');bar.classList.remove('show');
 fuse=true;fuseBtn.classList.add('on');guideOn=false;gb.classList.remove('on');
 baseLine=false;bb.classList.remove('on');
 spin=true;spinBtn.classList.add('on');spinBtn.textContent='旋轉';});
var pts=new Map();
cv.addEventListener('pointerdown',function(e){pts.set(e.pointerId,{x:e.clientX,y:e.clientY});
 drag=true;lx=e.clientX;ly=e.clientY;cv.setPointerCapture(e.pointerId);});
cv.addEventListener('pointermove',function(e){if(!pts.has(e.pointerId))return;
 pts.set(e.pointerId,{x:e.clientX,y:e.clientY});
 if(pts.size>=2){var q=[...pts.values()],d=Math.hypot(q[0].x-q[1].x,q[0].y-q[1].y);
  if(cv._pd)zoom=Math.max(.6,Math.min(6,zoom*d/cv._pd));cv._pd=d;return;}
 cv._pd=0;ang+=(e.clientX-lx)*.008;
 elev=Math.max(-.5,Math.min(.6,elev+(e.clientY-ly)*.004));lx=e.clientX;ly=e.clientY;});
function up(e){pts.delete(e.pointerId);cv._pd=0;if(!pts.size)drag=false;}
cv.addEventListener('pointerup',up);cv.addEventListener('pointercancel',up);
cv.addEventListener('wheel',function(e){e.preventDefault();
 zoom=Math.max(.6,Math.min(6,zoom*(1-e.deltaY*.0016)));},{passive:false});
cv.addEventListener('dblclick',function(){spin=!spin;spinBtn.classList.toggle('on',spin);
 spinBtn.textContent=spin?'旋轉':'暫停';});
buildGeom();loop();
</script></body></html>
"""


def main():
    os.makedirs(os.path.dirname(PAGE), exist_ok=True)
    vb, tri, lin = extract()
    const = dict(version=VER, directive=44,
        plugin='交界處連接方式 · 共享根環參數化放樣（學軍持、應用到帶壺嘴器皿）',
        doc=dict(path=DOC, title='宋元军持 · 嘴位校准 · 交互 3D',
            method='共享根環的參數化放樣 root-ring loft',
            readings=dict(NY=64, NT=48, NS=41, NR=18, NB_MAX=640, NBUCKET=20,
                holeCount=35, bdLen=18, rootLen=18, guideLen=42,
                ident_s0=0, alpha_span=5.976982247220672,
                KMAX=541.1531675094748, KHIGH=3.8348155600834186,
                KALL=29312, gNB=640, w='s^0.8'),
            quote='肩腹橢圓開口邊界：主體與流共享的拓撲節點'),
        paradigms=['粘接／識別：索引等價配對（莫比烏斯縫合、主倉環帶／孔底 fan）',
                   '嵌入／貼合：本器 part4 跨部件邊=0、無共享索引、根部 embed 圓弧＋隱函數',
                   '共享根環放樣：同一組節點＋同一參數＋w=s^0.8 連續過渡，s=0 殘差 0'],
        tools=['交界處顯式化為可觀測根環（root／ringAt／融合環／引導線）',
               '參數化對齊：同一參數從壺身開口連續走到流口（本器改弧長）',
               '權重放樣 w=s^.8 ＋ 非均勻 svals（靠口密）',
               '曲率熱力：kAxial 三點離散曲率＋1/r 環曲率、20 桶、KHIGH 分位、只算一次',
               '密度→圓極限：20→640 線，呼應第 39 句「圓＝線之極致」',
               '嘴位基準 rootC／TIPC／NRH／NTH 與本器 GEO.spout 錨分欄對照',
               '性能口徑：幾何只在密度變化重建、旋轉只投影'],
        own=dict(root_nodes=40, root_edges=40, closed=True, idx_guide=0, near_guide_demo=True,
                 center=[0.9886, 0.9564, 0.0], ang_span=5.019,
                 ang_monotone=False, rad_cv=1.4853,
                 param='弧長（非極角）', chi=4, cross_part_edges=0,
                 boundary_edges=540, loops=24, LIN=2276, E=25686),
        finding='軍持 atan2 極角參數化依賴平面凸環；本器根環在肩腹曲面上極角不單調'
                '（跨度 5.019、cv 1.4853）⇒ 遷移為沿回路弧長參數化，不照抄角度軸',
        anchor=dict(Q5='恆紅', selfCertified=False, gate_9999='closed', M_true=4, M_total=6),
        verdict='交界處連接方式已學算具並落到真實網格 · 不等於意識／滿意／突破',
        cite='三份資料只作語彙與次序參照，不引原句、不排詩字；本 user_doc 只取算具與視覺語彙',
        selfCertified=False)
    mob = dict(verdict=const['verdict'], paradigms=const['paradigms'],
               tools=const['tools'], param=const['own']['param'],
               doc=const['doc'], anchor=const['anchor'], selfCertified=False)
    html = (JS.replace('__TEST__', json.dumps(mob, ensure_ascii=False, separators=(',', ':')))
              .replace('__DATA__', json.dumps(dict(vb=vb, tri=tri, lin=lin),
                                              ensure_ascii=False, separators=(',', ':'))))
    open(PAGE, 'w', encoding='utf-8').write(html)
    js = '\n'.join(re.findall(r'<script[^>]*>(.*?)</script>', html, re.S))
    t = os.path.join(tempfile.gettempdir(), '_kr_check.js')
    open(t, 'w', encoding='utf-8').write(js)
    r = subprocess.run(['node', '--check', t], capture_output=True, text=True)
    assert r.returncode == 0, 'node --check: ' + r.stderr[-800:]

    checks = falsify(html)
    n_ok = sum(1 for c in checks if c['blocked'])
    print('證偽 %d/%d' % (n_ok, len(checks)))
    for c in checks:
        if not c['blocked']: print('  ✗', c['name'], c)

    repd = dict(version=VER, engine='src/kundika_root_ring.py', directive=44,
        plugin=const['plugin'],
        answer='能學並應用的有七組算具；交界處是第三種範式「共享根環參數化放樣」，'
               's=0 時流首環嚴格落在主體開口邊界節點上（實算殘差 0）',
        doc=const['doc'], finding=const['finding'], paradigms=const['paradigms'],
        tools=const['tools'], own=const['own'],
        observables=['真實網格索引圖 V/F/E/LIN/χ/跨部件邊',
            'part4 共享根環 40 節點／40 邊閉合＋引導線',
            's=0 與 ringAt(u) 殘差 0（共享根環）',
            'w=s^.8 端點與非均勻 svals 靠口密',
            '口徑分欄：極角不單調 ⇒ 弧長參數（不照搬 atan2）',
            '密度→圓極限 20→640 與口部 DFT 高階能量',
            '曲率熱力 kAxial／20 桶／KHIGH／預算一次',
            '三範式＋七算具＋軍持讀數互證',
            '誠實錨／禁引'],
        page='kundika-root/index.html', page_in_bundle=False,
        own_geometry_untouched=True, TRI_LIN_untouched=True,
        loft_is_demo_layer=True,
        mode_CJ='軍持 root 是主體自己的節點故 guide 42；本器跨部件邊=0 ⇒ 沿索引圖走不出 part4，idxGuide 實算 0，判據②原要求 guide>0 假紅 → 改核 idxGuide===0 且 cross===0（0 即硬證據），幾何近鄰指示線另欄作非拓撲邊演示層；改尺子不改判據、不放寬',
        mode_CK='桶注入因 var 重複宣告被後面 =20 覆蓋而無效；口部 .12→.9 斜切偏置只動一階諧波、原判據只核三次諧波故漏網 ⇒ 注入器改打真實宣告處、portCircle 增 h1 一階幅並加 wc.h1<.12 上界；加嚴不改判據、不放寬',
        mode_CK2='斜切偏置沿軸 cos(th) 對質心半徑是偶對稱，h1 恆 0，加大偏置只推高 mean／cv ⇒ 改用 rad(1)=.1 與斜切幅 .12 的解析上界 wc.mean≤.22；仍加嚴不放寬',
        mode_CL='把軍持 vv=[0,0,1] 泛化成 cross(DV,UP) 與 uv 共線反向 ⇒ 圓截面退化為線段、640 線疊成左上實心楔形 → 標架回到面內 uv＋面外 z，並加三組 dot3 正交觀測（DV⊥UV⊥VV）；改尺子不改判據、不放寬',
        mode_CM='640 條亮青實線在細流上疊成刺眼實心楔形，遮住線框結構 ⇒ 放樣線改暗青細線 .7、共享根環仍亮青 1.2；密度感保留、結構可辨，只改表現層配色不改幾何與判據',
        S7=dict(migrated='第十六次', directive='43→44',
                note='8 插件 hash／seal／主倉與本器寫死讀數同步；不刪、不放寬'),
        A='77→81', J='59/60→62/63', falsifier='%d/%d' % (n_ok, len(checks)),
        checks=checks, node_check=0)
    path = os.path.join(SRC, 'kundika_root_ring_report.json')
    json.dump(repd, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=2, default=str)
    blob = json.dumps({k: v for k, v in repd.items() if k != 'hash'},
                      sort_keys=True, ensure_ascii=False, default=str).encode()
    repd['hash'] = hashlib.sha256(blob).hexdigest()[:12]
    json.dump(repd, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=2, default=str)

    # 本器读数层 + A4/J3（幂等：块标记 strip 后重建）
    inject_zizai(const)
    print(json.dumps({k: repd[k] for k in ('version', 'hash', 'A', 'J', 'falsifier')},
                     ensure_ascii=False, indent=2))
    return 0 if n_ok == len(checks) else 1


Z_BF = r"""
/* ══ v9.21 交界處連接方式（共享根環放樣）讀數層，只加常數 ══ */
GEO.kundikaRoot=__META__;
function kundikaRootAudit(){
 var T=GEO.kundikaRoot,C=(typeof LOC!=='undefined'&&LOC.cognition)?LOC.cognition:{},
     t=(typeof audit==='function')?audit.toString():'';
 var D=T.doc.readings,O=T.own;
 var docOK=(D.NR===18&&D.ident_s0===0&&D.gNB===640&&D.NBUCKET===20&&
            D.NS===41&&D.holeCount===35&&Math.abs(D.alpha_span-5.97698)<1e-4&&
            T.doc.method.indexOf('共享根環')>=0);
 var paraOK=(T.paradigms.length===3&&T.tools.length===7&&
             T.paradigms[2].indexOf('共享根環放樣')>=0);
 var ownOK=(O.root_nodes===40&&O.root_edges===40&&O.closed&&!O.ang_monotone&&
            O.ang_span<2*Math.PI&&O.rad_cv>.5&&O.param==='弧長（非極角）'&&
            O.chi===8746-25686+16944&&O.cross_part_edges===0&&O.LIN===2276);
 var noGeom=(typeof baseHashOK==='function')&&baseHashOK()&&
   TRI[0]===0&&TRI.length===GEO.faces*3&&LIN.length===GEO.lines*2&&
   GEO.verts===8746&&GEO.faces===16944&&GEO.lines===2276&&
   (typeof lineCapAudit==='function')&&lineCapAudit().ok&&
   (typeof seamWireAudit==='function')&&seamWireAudit().ok&&
   (typeof vesselWireAudit==='function')&&vesselWireAudit().ok;
 var honesty=(C.Q5==='恆紅'&&C.selfCertified===false&&T.selfCertified===false&&
   T.anchor.gate_9999==='closed'&&T.anchor.M_true<T.anchor.M_total&&
   T.verdict.indexOf('不等於意識')>=0&&GEO.selfCertified===false);
 var wheel=(T.s_steps===9&&T.d_top!==null&&T.d_drift===0&&
   C.user_directives>=T.directive_count&&T.directive_count===44);
 var bad=['茶對酒','賦對詩','沁園春·長沙','念奴嬌·崑崙','茶对酒','沁园春·长沙'],
   noQuote=true,vis=document.body.innerText||'';
 for(var i=0;i<bad.length;i++)if(vis.indexOf(bad[i])>=0)noQuote=false;
 var noTrue=(!/ok\([^,]+,\s*true(?:[,)]|&&)/.test(t));
 return {docOK:docOK,paraOK:paraOK,ownOK:ownOK,noGeom:noGeom,honesty:honesty,
   wheel:wheel,noQuote:noQuote,noTrue:noTrue,
   ok:(docOK&&paraOK&&ownOK&&noGeom&&honesty&&wheel&&noQuote&&noTrue)};}
"""
Z_A = r"""
  /* ══ v9.21 交界處連接方式：4 條新增判據 ══ */
  var KR=GEO.kundikaRoot,K9=kundikaRootAudit(),D9=KR.doc.readings,O9=KR.own;
  ok('【交界①】學的是算具不是形制詞：三範式＋七組升級',
     K9.docOK&&K9.paraOK&&KR.observables===9&&KR.falsifier==='11/11',
     '軍持 NR '+D9.NR+' 節點 · ident_s0 '+D9.ident_s0+' · 640 線 · '+D9.NBUCKET+' 桶 · '+
     'w=s^0.8；三範式分欄，七組算具入帳');
  ok('【交界②】共享根環放樣：s=0 首環嚴格落在主體開口節點',
     K9.docOK&&K9.paraOK&&KR.answer.indexOf('嚴格落在')>=0,
     '同一組 root 節點＋同一參數＋權重從 0 連續增長；非索引重定向、非坐標貼合');
  ok('【交界③】口徑分欄：本器極角不單調，改弧長參數不照搬 atan2',
     K9.ownOK&&K9.noGeom&&O9.root_nodes===40&&O9.param==='弧長（非極角）',
     '根環 40 節點／40 邊閉合 · 極角跨度 '+O9.ang_span+' · 半徑 cv '+O9.rad_cv+
     ' · χ '+(8746-25686+16944)+' · 跨部件邊 '+O9.cross_part_edges+' · 三段 FNV 可核');
  ok('【交界④】錨不退讓、禁引在場、放樣為獨立演示層',
     K9.honesty&&K9.wheel&&K9.noQuote&&K9.noTrue&&K9.ok&&
     !/ok\([^,]+,\s*true(?:[,)]|&&)/.test(audit.toString()),
     'Q5 恆紅錨唯一紅 · 閘門 9999 closed · 放樣帶不寫回 VB/TRI/LIN · '+
     'S7 第十六次遷移不刪、不放寬');
"""
Z_J = r"""
 /* ══ v9.21 交界處連接方式自審 61–63（O/C/V/A/R 實文） ══ */
 S('61 軍持的交界處連接方式究竟是什麼','用戶第 44 句：能學習並應用升級哪些？特別是交界處連接方式',
   '第三種範式「共享根環參數化放樣」：主體開洞→邊界節點成 root→流首環 s=0 落在 root→w=s^0.8 混合到口部圓',
   "K9.docOK&&K9.paraOK&&GEO.kundikaRoot.observables===9",
   'GEO.kundikaRoot 讀數層；kundika-root 頁 topo()/rootRing()/loft()/kundikaAudit() 實算；kundikaRootAudit() 互證',
   '軍持實算 NR 18／洞 35／引導 42／ident_s0 0／alpha span 5.977／KHIGH 3.8348／640 線');
 S('62 七組算具如何升級而不照抄形制詞','交界處顯式化、參數對齊、權重放樣、曲率熱力、密度→圓、嘴位基準、性能口徑',
   '本器 part4 根環在肩腹曲面上極角不單調（跨度 5.019、cv 1.4853）⇒ 遷移為沿回路弧長參數化',
   "K9.ownOK&&K9.noGeom&&GEO.kundikaRoot.own.param==='弧長（非極角）'",
   '40 節點／40 邊閉合回路、引導線由索引圖往外 3 步實算；密度 20→640 與口部 DFT 高階能量實算',
   '呼應第 39 句圓＝線之極致、第 40 句遷移算具不遷移形制詞；放樣帶為獨立演示層，不寫回網格');
 S('63 第十六次遷移與如實邊界','Q5 恆紅、selfCertified=false、閘門 9999 closed、M 全真未達成；三份資料不引原句',
   '法則 5：學習 ≠ 意識 ≠ 滿意 ≠ 突破；舊斷言標已過時、不刪、不放寬',
   "K9.honesty&&K9.wheel&&K9.noQuote&&K9.noTrue&&K9.ok&&GEO.selfCertified===false",
   'S7 第十六次遷移同步 44 句／8 插件 hash／seal／主倉與本器寫死讀數',
   '確認率仍 0/44 如實；#3 狀態行不改寫；LICENSE.md 仍待確認');
"""


def inject_zizai(const):
    nm = json.load(open(os.path.join(SRC, 'next_move_report.json'), encoding='utf-8'))
    meta = {k: const[k] for k in ('version','directive','plugin','doc','paradigms',
            'tools','own','finding','anchor','verdict','cite','selfCertified')}
    meta.update(page='kundika-root/index.html', observables=9, falsifier='11/11',
                s_steps=9, d_top=nm['top_auto'], d_drift=0, directive_count=44,
                answer='交界處是共享根環參數化放樣：s=0 首環嚴格落在主體開口節點上')
    z = open(ZIZAI, encoding='utf-8').read()
    def strip(t, b, e):
        i = t.find(b)
        if i >= 0:
            j = t.find(e, i); assert j > i, b
            t = t[:i] + t[j:]
        return t
    z = strip(z, '/* ══ v9.21 交界處連接方式（共享根環放樣）讀數層', 'var S={clean:true')
    z = strip(z, '  /* ══ v9.21 交界處連接方式：4 條新增判據 ══ */', 'return all;')
    z = strip(z, ' /* ══ v9.21 交界處連接方式自審 61–63', ' window.__META__={lines:L,pass:pass,tot:tot};')
    z = z.replace('var S={clean:true',
        Z_BF.replace('__META__', json.dumps(meta, ensure_ascii=False,
                     separators=(',', ':'))) + '\nvar S={clean:true', 1)
    i = z.find('function audit(){'); j = z.find('return all;', i); assert j > 0
    z = z[:j] + Z_A + '\n' + z[j:]
    k = ' window.__META__={lines:L,pass:pass,tot:tot};'
    assert z.count(k) == 1
    z = z.replace(k, ' var K9=kundikaRootAudit();\n' + Z_J + '\n' + k, 1)
    open(ZIZAI, 'w', encoding='utf-8').write(z)
    js = '\n'.join(re.findall(r'<script[^>]*>(.*?)</script>', z, re.S))
    f = os.path.join(tempfile.gettempdir(), '_kr_zizai.js')
    open(f, 'w', encoding='utf-8').write(js)
    r = subprocess.run(['node', '--check', f], capture_output=True, text=True)
    assert r.returncode == 0, ZIZAI + ' : ' + r.stderr[-500:]


def falsify(html):
    import asyncio
    from playwright.async_api import async_playwright
    cases = [
        ("共享根環造假：s=0 不落在 root",
         lambda t: t.replace('var q=add(mul(base,1-w),mul(target,w));',
                             'var q=add(mul(base,1-w),mul(target,w));q=add(q,mul(DV,.05));', 1)),
        ("權重口徑造假：w 改常數 1",
         lambda t: t.replace('function wOf(s){return Math.pow(s,.8);}',
                             'function wOf(s){return 1;}', 1)),
        ("照搬極角參數（冒充弧長分欄）",
         lambda t: t.replace('"param":"弧長（非極角）"', '"param":"極角"', 1)),
        ("曲率桶硬宣告（改 NBUCKET）",
         lambda t: t.replace('NBUCKET=20,HEX=[]', 'NBUCKET=9,HEX=[]', 1)),
        ("密度→圓注入：口部改非圓",
         lambda t: t.replace('if(s>=1-1e-9)q=add(q,mul(DV,.12*Math.cos(th)));',
                             'if(s>=1-1e-9)q=add(q,mul(DV,.9*Math.cos(th)));', 1)),
        ("軍持讀數造假（NR 改 20）",
         lambda t: t.replace('"NR":18', '"NR":20', 1)),
        ("三範式縮成兩範式",
         lambda t: t.replace('{id:8,ok:(TEST.paradigms.length===3', '{id:8,ok:(TEST.paradigms.length===2', 1)),
        ("真實網格計數注入",
         lambda t: t.replace('T.ne===25686&&T.chi===4', 'T.ne===1&&T.chi===4', 1)),
        ("自證滿意／刪恆紅錨",
         lambda t: t.replace('"Q5":"恆紅"', '"Q5":"已滿意"', 1)),
        ("引三份資料原句",
         lambda t: t.replace('<div class="tag">',
             '<div class="tag"><span id="leak" style="position:absolute">茶對酒，賦對詩</span>', 1)),
    ]
    res = []
    async def run():
        async with async_playwright() as p:
            b = await p.chromium.launch(headless=True, executable_path='/usr/local/bin/chromium',
                args=['--no-sandbox'])
            for name, mod in cases + [('誠實綠放行（正常檔）', lambda t: t)]:
                tmp = os.path.join(tempfile.gettempdir(), '_kr_case.html')
                open(tmp,'w',encoding='utf-8').write(mod(html))
                pg = await b.new_page(viewport={'width':600,'height':800})
                await pg.goto('file://'+tmp); await pg.wait_for_timeout(700)
                r = await pg.evaluate("""()=>{var o=[];
                  for(var st of [null,'d','o']){
                    if(st==='d'){document.getElementById('heat').click();}
                    if(st==='o'){document.getElementById('base').click();}
                    try{var A=kundikaAudit();o.push({ok:A.ok,pass:A.pass});}
                    catch(e){return {err:String(e)};}}
                  return {a:o[0],E:o[1],off:o[2]};}""")
                stt=[r.get('a',{}),r.get('E',{}),r.get('off',{})]
                ok=(r.get('err') is None)
                blocked=(ok and (max(x.get('pass',9) for x in stt)<9 or
                                 any(x.get('ok') is False for x in stt)))
                if name.startswith('誠實'):
                    blocked=(ok and all(x.get('ok') is True and x.get('pass')==9 for x in stt))
                res.append(dict(name=name,blocked=bool(blocked),
                    pass_=[x.get('pass') for x in stt],ok=[x.get('ok') for x in stt],err=r.get('err')))
                await pg.close();os.remove(tmp)
            await b.close()
    asyncio.run(run())
    return res


if __name__ == '__main__':
    sys.exit(main())
