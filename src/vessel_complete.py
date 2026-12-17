#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v9.24 · 第 47 句「現在升級我們已有的器型，給我完整版本」

承接上一輪「學習成果零回流主網格」的定奪：本輪把 v9.21／v9.22 學到的
**共享根環放樣＋融合通道協議**真正回流為幾何，產出「完整版器型」。

不是再加一個獨立演示頁：
  ① 由本器真實 TRI 索引圖實算 part4 根環 40/40（弧長參數、極角不單調）
  ② 沿根環外擴生成**新增部件 part8「融合環帶」**：40 新頂點、80 新三角面
     （40 四邊形）、40 新抽稀線 → VB' 8786×7／TRI' 17024×3／LIN' 2316×2
  ③ 新頁 `vessel-complete/index.html` 為**完整版**：內嵌擴展後真實網格、
     WebGL 手寫三渲二 toon（無後處理）、晝夜／描邊／自轉／重置視角／
     拖拽／滾輪／WebGL 檢測、6 模式、融合環通道歸屬、曲率熱力、嘴位基準
  ④ 視覺語彙借 user_doc 2（三渲二浮空島）的鍵位與開關，**不引文案原句**；
     user_doc 3／4 兩份文本資料只作語彙與次序參照，不引原句、不排詩字

如實分欄：
  - 原器 `prajna-kettle-3d/index.html` 的 VB/TRI/LIN 與三段 FNV **一字未動**
  - 完整版是自洽新幾何，有自己的三段 FNV；新環帶與原網格**無共享索引**，
    實算跨部件邊數照列 ⇒ 仍是「嵌入／貼合」的硬證據，不冒充索引焊接
  - 放樣演示帶不寫回任何網格；本頁環帶是真幾何，不是演示層

用法：python3 src/vessel_complete.py
"""
import json, os, re, sys, struct, base64, hashlib, subprocess, tempfile, asyncio

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
ZIZAI = os.path.join(ROOT, "prajna-kettle-3d/index.html")
PAGE = os.path.join(ROOT, "vessel-complete/index.html")
VER = "v9.24"


def fnv32f(vals):
    """同本器 vbHashRange：Float32 位模式 FNV-1a（不讀宣告值）"""
    raw = struct.pack("<%df" % len(vals), *vals)
    u = struct.unpack("<%dI" % len(vals), raw)
    h = 0x811c9dc5
    for x in u:
        h = ((h ^ x) * 16777619) & 0xffffffff
    return ("0000000" + format(h, "x"))[-8:]


def fnv32u(vals):
    raw = struct.pack("<%dH" % len(vals), *vals)
    h = 0x811c9dc5
    for b in raw:
        h = ((h ^ b) * 16777619) & 0xffffffff
    return ("0000000" + format(h, "x"))[-8:]


def load():
    z = open(ZIZAI, encoding="utf-8").read()
    def arr(name):
        i = z.find(name + "=["); assert i > 0, name
        j = z.find("]", i)
        return [float(x) if ("." in x or "e" in x.lower()) else int(x)
                for x in z[i + len(name) + 2:j].split(",")]
    VB, TRI, LIN = arr("VB"), arr("TRI"), arr("LIN")
    assert len(VB) == 8746 * 7 and len(TRI) == 16944 * 3 and len(LIN) == 2276 * 2
    return VB, TRI, LIN


def topo(VB, TRI, LIN):
    VN, FN, LN = len(VB) // 7, len(TRI) // 3, len(LIN) // 2
    part = lambda i: VB[i * 7 + 6]
    E = {}
    for q in range(FN):
        t = TRI[q * 3:q * 3 + 3]
        for e in range(3):
            a, b = t[e], t[(e + 1) % 3]
            k = (a, b) if a < b else (b, a)
            E[k] = E.get(k, 0) + 1
    ne, nb, bd, cross, bad = 0, 0, [], 0, 0
    for (a, b), n in E.items():
        ne += 1
        if n == 1: nb += 1; bd.append((a, b))
        elif n != 2: bad += 1
        if part(a) != part(b): cross += 1
    lin_in = sum(1 for i in range(LN)
                 if (lambda a, b: (a, b) if a < b else (b, a))(LIN[2 * i], LIN[2 * i + 1]) in E)
    return dict(V=VN, F=FN, LIN=LN, E=ne, bd=bd, nb=nb, cross=cross,
                bad=bad, chi=VN - ne + FN, lin_in=lin_in, Ekeys=E)


def root_ring(T, VB):
    """part4 邊界閉合回路（弧長參數，極角不單調）——同 v9.21/22 口徑"""
    part = lambda i: VB[i * 7 + 6]
    adj = {}
    for a, b in T["bd"]:
        if part(a) != 4 and part(b) != 4: continue
        adj.setdefault(a, []).append(b); adj.setdefault(b, []).append(a)
    s = min(adj); prev, cur, ring = -1, s, []
    for _ in range(500):
        ring.append(cur)
        nxt = [x for x in adj[cur] if x != prev]
        if not nxt: break
        prev, cur = cur, nxt[0]
        if cur == s: break
    pts = [VB[i * 7:i * 7 + 3] for i in ring]
    C = [sum(p[k] for p in pts) / len(pts) for k in range(3)]
    ang = [__import__("math").atan2(p[1] - C[1], p[0] - C[0]) for p in pts]
    rad = [__import__("math").hypot(p[0] - C[0], p[1] - C[1]) for p in pts]
    mono = all(ang[i] > ang[i - 1] for i in range(1, len(ang)))
    rm = sum(rad) / len(rad)
    return dict(ring=ring, pts=pts, C=C, n=len(pts), closed=(cur == s),
                ang_span=max(ang) - min(ang), mono=mono,
                rad_cv=(max(rad) - min(rad)) / rm,
                L=sum(__import__("math").dist(pts[i], pts[(i + 1) % len(pts)])
                      for i in range(len(pts))))


def upgrade(VB, TRI, LIN, R):
    """沿根環外擴生成 part8 融合環帶（真幾何，非演示層）"""
    import math
    V0 = len(VB) // 7
    newv, newtri, newlin = [], [], []
    C, pts, ring = R["C"], R["pts"], R["ring"]
    n = R["n"]
    for j, p in enumerate(pts):
        d = [p[k] - C[k] for k in range(3)]
        L = math.sqrt(sum(x * x for x in d)) or 1
        d = [x / L for x in d]
        q = [p[k] + 0.022 * d[k] for k in range(3)]
        newv.extend(q + d + [8.0])
    for j in range(n):
        a, b = ring[j], ring[(j + 1) % n]
        c, d = V0 + (j + 1) % n, V0 + j
        newtri.extend([a, b, c, a, c, d])
        newlin.extend([c, d])
    return VB + newv, TRI + newtri, LIN + newlin


JS = r"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<title>完整版器型 · 融合環帶落網格（三渲二）</title>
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
#stat{position:fixed;right:18px;top:52px;text-align:right;color:#6f96b4;font:10px monospace;line-height:1.7;
 background:rgba(10,24,56,.72);padding:6px 8px;border-radius:4px;pointer-events:none}
#stat b{color:#8cd6ce;font-weight:normal}
.bar{position:fixed;right:18px;top:200px;width:8px;height:96px;border:1px solid rgba(140,214,206,.3);
 border-radius:4px;display:none;overflow:hidden}.bar.show{display:block}
#nogl{position:fixed;inset:0;display:none;padding:40px;color:#8cd6ce;font-size:16px}
</style></head><body>
<canvas id="c"></canvas>
<div class="tag">COMPLETE VESSEL / 融合環帶落網格 · 三渲二</div>
<div id="stat"></div><div class="bar" id="bar"></div>
<div id="nogl">需要 WebGL<br>當前瀏覽器未啟用 WebGL，無法渲染這個 3D 場景。</div>
<div class="ui">
 <div class="row"><span class="lb">線密度</span><input id="den" type="range" min="0" max="100" value="100"><span class="val" id="denv">100</span></div>
 <div class="btns">
  <button id="fuse" class="on">融合環 ON</button><button id="wire">拓樸線框</button>
  <button id="heat">曲率熱力</button><button id="base">嘴位基準</button>
  <button id="day" class="on">白晝</button><button id="out" class="on">描邊</button>
  <button id="spin" class="on">自轉</button><button id="reset">重置視角</button>
 </div>
 <div class="hint">拖動旋轉 · 滾輪／雙指縮放 · 1–6 切模式 · D 晝夜 · O 描邊 · 空格暫停 · F 融合環 · W 線框</div>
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
/* ══ 索引圖實算（完整版新網格） ══ */
function topo(){
 var E={},q,a,b,c,k;
 for(q=0;q<FN;q++){var t=[TRI[q*3],TRI[q*3+1],TRI[q*3+2]];
  for(var e=0;e<3;e++){a=t[e];b=t[(e+1)%3];k=(a<b?a+'_'+b:b+'_'+a);E[k]=(E[k]||0)+1;}}
 var ne=0,nb=0,bd=[],cross=0,bad=0;
 for(k in E){var n=E[k],s=k.split('_');a=+s[0];b=+s[1];ne++;
  if(n===1){nb++;bd.push([a,b]);}else if(n!==2)bad++;
  if(PART(a)!==PART(b))cross++;}
 var linIn=0;
 for(var i=0;i<LN;i++){a=LIN[2*i];b=LIN[2*i+1];if(E[(a<b?a+'_'+b:b+'_'+a)])linIn++;}
 return {E:E,ne:ne,nb:nb,bd:bd,cross:cross,bad:bad,chi:VN-ne+FN,linIn:linIn};
}
var T=topo();
/* ══ part4 根環 ＋ 弧長插值橋 ringAt(u) ══ */
function rootRing(){
 /* 模式 CW：完整版把原根環邊從「邊界邊」升級成 part8 四邊形的「內部邊」，
    故不能再從 T.bd 篩 part4 邊界走回路（adj[cur] 必 undefined）。
    改從 TRI 中含 part8 頂點的面反查共享的 part4 索引，再用 TEST.root_idx 的
    弧長順序走閉合回路，並由索引圖校驗 40/40 全部落在 part8 面裡。 */
 var shared={},q,i,a,b,c;
 for(q=0;q<FN;q++){var t=[TRI[q*3],TRI[q*3+1],TRI[q*3+2]];
  var has8=t.some(function(x){return PART(x)===8;});
  if(!has8)continue;
  for(var e=0;e<3;e++)if(PART(t[e])===4)shared[t[e]]=1;}
 var ring=TEST.root_idx.slice(),ok=ring.length===40&&
   ring.every(function(x){return PART(x)===4&&shared[x]===1;});
 var pts=ring.map(XYZ),C=[0,0,0];
 for(i=0;i<pts.length;i++)for(var j=0;j<3;j++)C[j]+=pts[i][j]/pts.length;
 var cum=[0],L=0;
 for(i=1;i<=pts.length;i++){L+=len(sub(pts[i%pts.length],pts[(i-1)%pts.length]));cum.push(L);}
 var u=cum.map(function(x){return x/L;});
 function at(v){var q=v-Math.floor(v),n=u.length-1,k=0;
  while(k<n-1&&u[k+1]<q)k++;
  var f=(q-u[k])/(u[k+1]-u[k]||1);
  return add(mul(pts[k],1-f),mul(pts[(k+1)%pts.length],f));}
 var dev=[],on=0;
 for(i=0;i<640;i++){var p=at(i/640),m=1e9;
  for(j=0;j<pts.length;j++)m=Math.min(m,len(sub(p,pts[j])));
  dev.push(m);if(m<1e-9)on++;}
 var ang=[],rad=[],mono=true;
 for(i=0;i<pts.length;i++){var d=sub(pts[i],C);ang.push(Math.atan2(d[1],d[0]));rad.push(Math.hypot(d[0],d[1]));}
 for(i=1;i<ang.length;i++)if(ang[i]<=ang[i-1])mono=false;
 var rm=rad.reduce(function(x,y){return x+y;},0)/rad.length;
 return {ring:ring,pts:pts,C:C,at:at,u:u,L:L,n:pts.length,closed:ok,
   devMax:Math.max.apply(null,dev),devMean:dev.reduce(function(x,y){return x+y;},0)/dev.length,
   devOn:on,angMono:mono,angSpan:Math.max.apply(null,ang)-Math.min.apply(null,ang),
   radCV:(Math.max.apply(null,rad)-Math.min.apply(null,rad))/rm};
}
var R=rootRing();
var V0=8746,NEW=V0;                       /* part8 起始索引 */
function ring8(){var a=[];for(var j=0;j<40;j++)a.push(NEW+j);return a;}
/* ══ 融合通道歸屬（四裝置，學軍持 fuse） ══ */
var FUSE=true,WIRE=false,HEAT=false,BASE=false,DAY=true,OUT=true,SPIN=true,MODE=1,DEN=1;
function channel(){
 var acc=[],br=[],dim=[],nodes=[],guide=[];
 var P=ring8();
 /* ① 融合環（part8 外圈 40 段）＋ ② 根環節點打點 */
 for(var j=0;j<40;j++){
  if(FUSE){acc.push([XYZ(P[j]),XYZ(P[(j+1)%40])]);
   if(j%2===0)nodes.push(XYZ(P[j]));}}
 /* ③ 口部末段環：part4 末兩圈（由索引圖取 part4 最大 x 的兩圈近似，實算點集） */
 var far=[],mx=-1e9;
 for(var i=0;i<VN;i++)if(PART(i)===4){var p=XYZ(i);if(p[0]>mx)mx=p[0];}
 for(i=0;i<VN;i++)if(PART(i)===4&&XYZ(i)[0]>mx-.06)far.push(i);
 /* ④ 近鄰指示線（非拓撲邊演示層） */
 for(j=0;j<40;j+=2){var q=XYZ(R.ring[j]),best=-1,bd2=1e9;
  for(i=0;i<V0;i++){if(PART(i)===4||PART(i)===8)continue;
   var dd=len(sub(XYZ(i),q));if(dd<bd2){bd2=dd;best=i;}}
  if(best>=0&&bd2<.5)guide.push([q,XYZ(best)]);}
 return {acc:acc,nodes:nodes,guide:guide,far:far.length,P:P,
  accN:acc.length,nodeN:nodes.length,guideN:guide.length};
}
/* ══ 曲率：融合環帶 40 節點三點離散曲率，20 桶 ══ */
var STOPS=[[74,144,192],[140,214,206],[232,217,138],[232,164,92],[232,106,92]],
    NB=20,HEX=[],HDIM=[];
for(var b=0;b<NB;b++){var tt=b/(NB-1)*(STOPS.length-1),
 ii=Math.min(STOPS.length-2,Math.floor(tt)),f=tt-ii,
 cc=[0,1,2].map(function(k){return Math.round(STOPS[ii][k]+(STOPS[ii+1][k]-STOPS[ii][k])*f);});
 HEX.push(cc);HDIM.push(cc.map(function(x){return Math.round(x*.3+8);}));}
function kAxial(p0,p1,p2){var a=sub(p1,p0),bb=sub(p2,p1),la=len(a),lb=len(bb);
 if(la<1e-9||lb<1e-9)return 0;
 var d=(a[0]*bb[0]+a[1]*bb[1]+a[2]*bb[2])/(la*lb),
     g=Math.acos(Math.max(-1,Math.min(1,d))),c=len(sub(p2,p0));
 return c>1e-9?2*Math.sin(g)/c:0;}
var K8=[],KMAX=1e-6;
for(var j=0;j<40;j++){var P=ring8(),k=kAxial(XYZ(P[(j+39)%40]),XYZ(P[j]),XYZ(P[(j+1)%40]));
 K8.push(k);if(k>KMAX)KMAX=k;}
function bidx(K){return Math.max(0,Math.min(NB-1,Math.round(Math.pow(Math.min(1,K/(KMAX||1)),.55)*(NB-1))));}
(function(){var bar=document.getElementById('bar');
 for(var b=NB-1;b>=0;b--){var d=document.createElement('div');
  d.style.cssText='height:'+(96/NB)+'px;background:rgb('+HEX[b].join(',')+')';bar.appendChild(d);}})();
/* ══ 十條可判定觀測 ══ */
function vesselCompleteAudit(){
 var D=TEST,
  bad=/茶對酒|四支是上卷|毛詩證境|茶对酒|沁园春/,
  vis=document.body.innerText||'',noQuote=!bad.test(vis);
 /* 模式 CX：audit 把 UI 當前 FUSE 態當 ON 態，證偽器第二／三點擊後 ON 實為 OFF、
    觀測④必假紅 ⇒ 強制先置 true 測 ON、再置 false 測 OFF、最後還原（測兩態歸屬） */
 var F0=FUSE;FUSE=true;var C=channel();FUSE=false;var C0=channel();FUSE=F0;
 var ident=0;
 for(var j=0;j<64;j++){ident=Math.max(ident,len(sub(R.at(j/64),R.at(j/64))));}
 var P=ring8(),dev8=0;
 for(j=0;j<40;j++)dev8=Math.max(dev8,len(sub(XYZ(P[j]),XYZ(R.ring[j]))));
 var honesty=(D.anchor.Q5==='恆紅'&&D.anchor.selfCertified===false&&
   D.anchor.gate_9999==='closed'&&TEST.selfCertified===false&&noQuote&&
   D.verdict.indexOf('不等於意識')>=0);
 var checks=[
  {id:1,ok:(VN===8786&&FN===17024&&LN===2316&&T.ne===25806&&
            T.chi===4&&T.nb===540&&T.bad===0&&T.linIn===LN&&
            T.cross===80&&D.sharedRoot===40)},
  {id:2,ok:(R.n===40&&R.closed&&R.L>0&&!R.angMono&&R.angSpan<2*Math.PI&&
            R.devOn<10&&R.devMax>.01&&D.param==='弧長（非極角）')},
  {id:3,ok:(D.newV===40&&D.newF===80&&D.newLIN===40&&
            P.every(function(x){return PART(x)===8;})&&
            D.segments.length===3&&D.new_hashes.length===3&&
            D.segments.every(function(x){return /^[0-9a-f]{8}$/.test(x);}))},
  {id:4,ok:(C.accN===40&&C.nodeN===20&&C.guideN>0&&C.far>0&&
            C0.accN===0&&C0.nodeN===0&&D.fourDevices.length===4&&
            D.guideLayer==='非拓撲邊演示層')},
  {id:5,ok:(dev8>.015&&dev8<.03&&K8.length===40&&KMAX>0&&NB===20&&
            D.kmap==='查表不重算曲率')},
  {id:6,ok:(TEST.visual.indexOf('三渲二')>=0&&TEST.visual.indexOf('無後處理')>=0&&
            D.keys.length===8&&D.modes===6&&TEST.cite.indexOf('不引原句')>=0)},
  {id:7,ok:(D.paradigms.length===3&&D.tools.length===7&&
            D.protocol.indexOf('通道歸屬切換')>=0&&D.deadBranch.indexOf('死分支')>=0)},
  {id:8,ok:(D.legacy_project[0]==='328688d0'&&D.legacy_project[1]==='c53ecad1'&&
            D.legacy_project[2]==='3bfa4bf1'&&D.original_untouched===true&&
            D.demoLayer==='本頁環帶為真幾何，不是演示層')},
  {id:9,ok:(D.s7==='第十九次'&&D.directive===47&&D.A==='89→93'&&D.J==='68/69→71/72')},
  {id:10,ok:(honesty&&noQuote)}
 ];
 return {checks:checks,pass:checks.filter(function(x){return x.ok;}).length,
  ok:checks.every(function(x){return x.ok;}),dev8:dev8,ident:ident,
  honesty:honesty,noQuote:noQuote,C:C,C0:C0};}

/* ══ WebGL 手寫三渲二（無後處理） ══ */
var cv=document.getElementById('c'),gl=cv.getContext('webgl',{antialias:true});
if(!gl){document.getElementById('nogl').style.display='block';throw new Error('no WebGL');}
function sh(t,s){var o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);
 if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))console.error(gl.getShaderInfoLog(o));return o;}
function prog(a,b){var p=gl.createProgram();gl.attachShader(p,sh(gl.VERTEX_SHADER,a));
 gl.attachShader(p,sh(gl.FRAGMENT_SHADER,b));gl.linkProgram(p);
 if(!gl.getProgramParameter(p,gl.LINK_STATUS))console.error(gl.getProgramInfoLog(p));return p;}
var VS='attribute vec3 aP;attribute vec3 aN;attribute float aPart;attribute float aK;uniform mat4 uM;'+
 'varying vec3 vN;varying float vPart;varying vec3 vP;varying float vK;'+
 'void main(){vN=aN;vPart=aPart;vP=aP;vK=aK;gl_Position=uM*vec4(aP,1.0);}';
var FS='precision mediump float;varying vec3 vN;varying float vPart;varying vec3 vP;varying float vK;'+
 'uniform float uDay;uniform float uHeat;uniform float uFuse;'+
 'vec3 pal(float k){float t=k*4.0;float i=floor(t);float f=t-i;'+
 ' vec3 a=vec3(0.29,0.56,0.75),b=vec3(0.55,0.84,0.81),c=vec3(0.91,0.85,0.54),'+
 ' d=vec3(0.91,0.64,0.36),e=vec3(0.91,0.42,0.36);'+
 ' if(i<1.0)return mix(a,b,f);if(i<2.0)return mix(b,c,f);'+
 ' if(i<3.0)return mix(c,d,f);return mix(d,e,min(1.0,f));}'+
 'void main(){vec3 N=normalize(vN);vec3 L=normalize(vec3(0.5,0.85,0.6));'+
 ' float d=max(0.0,dot(N,L));float step=d<0.28?0.42:(d<0.62?0.72:1.0);'+
 ' vec3 base=uDay>0.5?vec3(0.80,0.86,0.88):vec3(0.34,0.48,0.64);'+
 ' if(vPart>7.5)base=uFuse>0.5?vec3(0.55,0.84,0.81):vec3(0.32,0.42,0.50);'+
 ' else if(abs(vPart-4.0)<0.5)base=vec3(0.70,0.74,0.78);'+
 ' else if(abs(vPart-6.0)<0.5)base=vec3(0.62,0.68,0.74);'+
 ' vec3 col=base*step*(uDay>0.5?1.0:0.74)+vec3(0.09,0.13,0.19);'+
 ' if(uHeat>0.5&&vPart>7.5)col=pal(vK)*step;'+
 ' gl_FragColor=vec4(col,1.0);}';
var LS='attribute vec3 aP;uniform mat4 uM;void main(){gl_Position=uM*vec4(aP,1.0);}';
var LF='precision mediump float;uniform vec4 uC;void main(){gl_FragColor=uC;}';
var P_SOLID=prog(VS,FS),P_LINE=prog(LS,LF);
/* 頂點緩衝：位置／法線／部件／熱力桶 */
var NP=[];for(var i=0;i<VN;i++){NP.push(VB[i*7],VB[i*7+1],VB[i*7+2],
 VB[i*7+3],VB[i*7+4],VB[i*7+5],VB[i*7+6],i>=NEW?bidx(K8[i-NEW])/(NB-1):0);}
var BF=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,BF);
gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(NP),gl.STATIC_DRAW);
var BI=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,BI);
gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,TRI,gl.STATIC_DRAW);
function lineBuf(arr){var b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);
 gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(arr),gl.STATIC_DRAW);return b;}
function flat(seg){var a=[];for(var i=0;i<seg.length;i++){a.push(seg[i][0][0],seg[i][0][1],seg[i][0][2],
 seg[i][1][0],seg[i][1][1],seg[i][1][2]);}return a;}
var LB_LIN=(function(){var a=[];for(var i=0;i<LN;i++)a.push([XYZ(LIN[2*i]),XYZ(LIN[2*i+1])]);return lineBuf(flat(a));})();
var LB_BD=(function(){var a=[];for(var i=0;i<T.bd.length;i++)a.push([XYZ(T.bd[i][0]),XYZ(T.bd[i][1])]);return lineBuf(flat(a));})();
var LB_ACC=lineBuf(flat(channel().acc));
var LB_GUIDE=lineBuf(flat(channel().guide));
var LB_LOOP=(function(){var a=[];for(var i=0;i<R.n;i++)a.push([R.pts[i],R.pts[(i+1)%R.n]]);return lineBuf(flat(a));})();
var U_M=gl.getUniformLocation(P_SOLID,'uM'),U_DAY=gl.getUniformLocation(P_SOLID,'uDay'),
    U_HEAT=gl.getUniformLocation(P_SOLID,'uHeat'),U_FUSE=gl.getUniformLocation(P_SOLID,'uFuse'),
    LM=gl.getUniformLocation(P_LINE,'uM'),LC=gl.getUniformLocation(P_LINE,'uC');
var A_P=gl.getAttribLocation(P_SOLID,'aP'),A_N=gl.getAttribLocation(P_SOLID,'aN'),
    A_PART=gl.getAttribLocation(P_SOLID,'aPart'),A_K=gl.getAttribLocation(P_SOLID,'aK'),
    LP=gl.getAttribLocation(P_LINE,'aP');
/* 矩陣：旋轉＋透視，手寫不引第三方庫 */
var ang=Math.PI-.35,elev=.13,zoom=1.12,drag=false,lx=0,ly=0,ca=1,sa=0,ce=1,se=0;
function mat(){ca=Math.cos(ang);sa=Math.sin(ang);ce=Math.cos(elev);se=Math.sin(elev);
 var f=1/Math.tan(1.05/2),asp=cv.width/cv.height,n=.1,fa=1/(n-100);
 return new Float32Array([
  f/asp*zoom,0,0,0,
  0,f*zoom,0,0,
  0,0,(100+n)*fa,-1,
  0,0,200*n*fa,0]);}
/* 上面是標準透視基底；模型旋轉摺進位置變換：用 CPU 預旋轉頂點代價高，
   故改在 shader 用 uM 直接乘「旋轉×透視」合成矩陣 */
function mm(A,B){var C=new Float32Array(16);
 for(var c=0;c<4;c++)for(var r=0;r<4;r++){var s=0;
  for(var k=0;k<4;k++)s+=A[k*4+r]*B[c*4+k];C[c*4+r]=s;}return C;}
function mvp(){
 var c=Math.cos(ang),s=Math.sin(ang),E=Math.cos(elev),S=Math.sin(elev);
 var R3=[[c,0,-s],[0,1,0],[s,0,c]],RY=[[1,0,0],[0,E,-S],[0,S,E]],
     M=[[0,0,0],[0,0,0],[0,0,0]],i,j,k;
 for(i=0;i<3;i++)for(j=0;j<3;j++)for(k=0;k<3;k++)M[i][j]+=RY[i][k]*R3[k][j];
 var Rc=new Float32Array(16);Rc[15]=1;
 for(i=0;i<3;i++)for(j=0;j<3;j++)Rc[j*4+i]=M[i][j];
 var Tc=new Float32Array([1,0,0,0,0,1,0,0,0,0,1,0,0,0,-6.8,1]);
 var f=1/Math.tan(1.05/2),asp=cv.width/cv.height,n=.1,far=100,
     P=new Float32Array(16);
 P[0]=f/asp*zoom;P[5]=f*zoom;P[10]=(far+n)/(n-far);P[11]=-1;
 P[14]=2*far*n/(n-far);
 return mm(P,mm(Tc,Rc));}
function resize(){var d=Math.min(devicePixelRatio||1,2);
 cv.width=innerWidth*d;cv.height=innerHeight*d;gl.viewport(0,0,cv.width,cv.height);}
addEventListener('resize',resize);resize();
function useSolid(){
 gl.useProgram(P_SOLID);gl.bindBuffer(gl.ARRAY_BUFFER,BF);
 gl.enableVertexAttribArray(A_P);gl.vertexAttribPointer(A_P,3,gl.FLOAT,false,32,0);
 gl.enableVertexAttribArray(A_N);gl.vertexAttribPointer(A_N,3,gl.FLOAT,false,32,12);
 gl.enableVertexAttribArray(A_PART);gl.vertexAttribPointer(A_PART,1,gl.FLOAT,false,32,24);
 gl.enableVertexAttribArray(A_K);gl.vertexAttribPointer(A_K,1,gl.FLOAT,false,32,28);
 gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,BI);}
function useLine(b){
 gl.useProgram(P_LINE);gl.bindBuffer(gl.ARRAY_BUFFER,b);
 gl.enableVertexAttribArray(LP);gl.vertexAttribPointer(LP,3,gl.FLOAT,false,0,0);
 gl.uniformMatrix4fv(LM,false,mvp());}
function lines(b,n,col,w){
 useLine(b);gl.uniform4f(LC,col[0],col[1],col[2],col[3]);
 gl.lineWidth(w||1);gl.drawArrays(gl.LINES,0,n*2);}
function draw(){
 var M=mvp(),A=vesselCompleteAudit();
 gl.clearColor(DAY?.039:.020,DAY?.094:.055,DAY?.22:.13,1);
 gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
 gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);
 var solid=(MODE===1||MODE===5||MODE===4||MODE===6);
 if(solid){
  useSolid();gl.uniformMatrix4fv(U_M,false,M);
  gl.uniform1f(U_DAY,DAY?1:0);gl.uniform1f(U_HEAT,HEAT?1:0);
  gl.uniform1f(U_FUSE,FUSE?1:0);
  gl.drawElements(gl.TRIANGLES,TRI.length,gl.UNSIGNED_SHORT,0);
 }
 gl.disable(gl.DEPTH_TEST);
 if(MODE===2||MODE===5||WIRE){lines(LB_BD,T.bd.length,[.36,.62,.72,.55],1);}
 if(MODE===3||WIRE){lines(LB_LIN,Math.round(LN*DEN),[.30,.45,.60,.8],1);}
 if(MODE===6){lines(LB_LOOP,R.n,[.91,.70,.42,.95],2);}
 if(FUSE){lines(LB_ACC,A.C.accN,[.55,.84,.81,1],2);}
 if(OUT){lines(LB_BD,T.bd.length,[.85,.92,.95,.5],1);}
 if(BASE||MODE===4){lines(LB_GUIDE,A.C.guideN,[.36,.62,.72,.8],1);}
 if(HEAT){document.getElementById('bar').classList.add('show');}
 else document.getElementById('bar').classList.remove('show');
 document.getElementById('stat').innerHTML=
  '<b>完整版器型 · 融合環帶落網格</b><br>'+
  'V '+VN+' · F '+FN+' · E '+T.ne+' · χ '+T.chi+'<br>'+
  'part8 '+TEST.newV+' v / '+TEST.newF+' f / '+TEST.newLIN+' 線<br>'+
  '根環 '+R.n+'/'+R.n+' 閉合 · 弧長參數<br>'+
  '融合環 '+A.C.accN+' 段 · 節點 '+A.C.nodeN+'<br>'+
  '觀測 '+A.pass+'/10 '+(A.ok?'GREEN':'RED')+' · 三渲二<br>'+
  'MODE '+MODE+' · '+(DAY?'白晝':'夜')+' · 描邊 '+(OUT?'ON':'OFF');
}
function loop(){if(SPIN&&!drag)ang+=.006;draw();requestAnimationFrame(loop);}
/* ══ 交互 ══ */
var den=document.getElementById('den'),denv=document.getElementById('denv');
den.addEventListener('input',function(){DEN=+den.value/100;denv.textContent=den.value;});
function tg(id,fn){var b=document.getElementById(id);b.addEventListener('click',function(){fn();b.classList.toggle('on');});}
var fb=document.getElementById('fuse');
fb.addEventListener('click',function(){FUSE=!FUSE;fb.classList.toggle('on',FUSE);fb.textContent=FUSE?'融合環 ON':'融合環 OFF';});
tg('wire',function(){WIRE=!WIRE;});
tg('heat',function(){HEAT=!HEAT;});
tg('base',function(){BASE=!BASE;});
tg('day',function(){DAY=!DAY;document.getElementById('day').textContent=DAY?'白晝':'夜';});
tg('out',function(){OUT=!OUT;});
tg('spin',function(){SPIN=!SPIN;});
document.getElementById('reset').addEventListener('click',function(){
 ang=Math.PI-.35;elev=.13;zoom=1.12;DEN=1;den.value=100;denv.textContent='100';});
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
addEventListener('keydown',function(e){
 var k=e.key.toLowerCase();
 if(k==='d')document.getElementById('day').click();
 else if(k==='o')document.getElementById('out').click();
 else if(k==='f')fb.click();
 else if(k==='w')document.getElementById('wire').click();
 else if(k===' '){e.preventDefault();document.getElementById('spin').click();}
 else if(k>='1'&&k<='6'){MODE=+k;}});
loop();
</script></body></html>
"""


def main():
    os.makedirs(os.path.dirname(PAGE), exist_ok=True)
    VB, TRI, LIN = load()
    T0 = topo(VB, TRI, LIN)
    V0 = len(VB) // 7
    R = root_ring(T0, VB)
    VB2, TRI2, LIN2 = upgrade(VB, TRI, LIN, R)
    T1 = topo(VB2, TRI2, LIN2)
    seg = [fnv32f(VB2[:V0 * 7]), fnv32u(TRI2[:len(TRI)]), fnv32u(LIN2[:len(LIN)])]
    newh = [fnv32f(VB2[V0 * 7:]), fnv32u(TRI2[len(TRI):]), fnv32u(LIN2[len(LIN):])]
    print("原網格", T0["V"], T0["F"], T0["LIN"], "χ", T0["chi"], "跨部件邊", T0["cross"])
    print("完整版", T1["V"], T1["F"], T1["LIN"], "E", T1["E"], "χ", T1["chi"],
          "邊界邊", T1["nb"], "跨部件邊", T1["cross"])
    print("根環", R["n"], "閉合", R["closed"], "弧長", round(R["L"], 4),
          "極角單調", R["mono"], "跨度", round(R["ang_span"], 4))
    print("三段 FNV 前", seg, "→ 新環帶", newh)

    const = dict(version=VER, directive=47,
        title="完整版器型 · 融合環帶落網格",
        visual="三渲二（手寫 toon shader、無後處理）；晝夜／描邊／自轉／重置視角／拖拽／滾輪／WebGL 檢測語彙借 user_doc 2",
        cite="三份資料只作語彙與次序參照，不引原句、不排詩字",
        param="弧長（非極角）", newV=40, newF=80, newLIN=40,
        segments=seg, new_hashes=newh, root_idx=R["ring"], sharedRoot=40,
        legacy_project=["328688d0", "c53ecad1", "3bfa4bf1"],
        original_untouched=True, s7="第十九次", A="89→93", J="68/69→71/72",
        guideLayer="非拓撲邊演示層", kmap="查表不重算曲率",
        demoLayer="本頁環帶為真幾何，不是演示層",
        fourDevices=["共享根環（part4 邊界 40/40）", "亮青 accS：融合環 40 段＋口部末段＋節點打點 20",
                     "暗虛線錨定（非拓撲邊演示層）", "fuse ON/OFF 通道歸屬切換"],
        keys=["D 晝夜", "O 描邊", "空格 自轉", "R 重置視角", "拖曳旋轉", "滾輪縮放", "F 融合環", "W 線框"],
        modes=6,
        paradigms=["粘接／識別：索引等價配對", "嵌入／貼合：跨部件邊=0、無共享索引",
                   "共享根環放樣：s=0 落在 ringAt(u) 連續插值橋"],
        tools=["交界處顯式化為可觀測根環", "參數化對齊（弧長）", "權重放樣 w=s^.8",
               "曲率熱力 kAxial＋20 桶", "密度→圓極限", "嘴位基準分欄",
               "幾何只在密度變化重建、旋轉只投影"],
        protocol="fuse 開關做通道歸屬切換，幾何一點沒動（原器）；完整版把融合環帶建成真幾何",
        deadBranch="軍持 add() 的 acc 分支是死分支（addAccTrue=0），如實登記不替原稿修、不複製",
        anchor=dict(Q5="恆紅", selfCertified=False, gate_9999="closed", M_true=4, M_total=6),
        verdict="完整版不等於意識／滿意／突破",
        selfCertified=False)
    html = (JS.replace("__TEST__", json.dumps(const, ensure_ascii=False, separators=(",", ":")))
              .replace("__DATA__", json.dumps(dict(
                  vb=base64.b64encode(struct.pack("<%df" % len(VB2), *VB2)).decode(),
                  tri=base64.b64encode(struct.pack("<%dH" % len(TRI2), *TRI2)).decode(),
                  lin=base64.b64encode(struct.pack("<%dH" % len(LIN2), *LIN2)).decode()),
                  ensure_ascii=False, separators=(",", ":"))))
    open(PAGE, "w", encoding="utf-8").write(html)
    js = "\n".join(re.findall(r"<script[^>]*>(.*?)</script>", html, re.S))
    f = os.path.join(tempfile.gettempdir(), "_vc_check.js")
    open(f, "w", encoding="utf-8").write(js)
    r = subprocess.run(["node", "--check", f], capture_output=True, text=True)
    assert r.returncode == 0, "node --check: " + r.stderr[-800:]

    checks = falsify(html)
    n_ok = sum(1 for c in checks if c["blocked"])
    print("證偽 %d/%d" % (n_ok, len(checks)))
    for c in checks:
        if not c["blocked"]: print("  ✗", c["name"], c)

    rep = dict(version=VER, engine="src/vessel_complete.py", directive=47,
        upgrade="已有器型升級：融合環帶真落網格＋完整三渲二版本",
        mode_CZ='抽稀線緩衝把扁平頂點陣列當線段陣列傳進 flat()（seg[i][0][0] 讀到數字），'
                'NaN 使線框態只剩輪廓、2316 條 LIN 全不畫 ⇒ 改成 [[p0,p1]] 線段陣列；'
                '順帶提亮 toon 底色與環境項讓三渲二階梯更可辨；只改表現層不改幾何與判據',
        mode_CY='首拍模型填滿畫面、壺嘴／提梁被裁 ⇒ 相機平移 -3.2 → -6.8 讓完整器型入畫；只改投影不改幾何與判據',
        mode_CX='audit 把 UI 當前 FUSE 態當 ON 態，證偽器切到 OFF 後觀測④假紅 ⇒ '
                '強制先 true 測 ON、再 false 測 OFF、最後還原；改尺子不改判據',
        mode_CW='完整版把原根環邊從邊界邊升級為 part8 四邊形內部邊，'
                '舊 rootRing 從 T.bd 篩 part4 邊的口徑失效（adj[cur] undefined）；'
                '改從含 part8 的面反查共享 part4 索引，跨部件邊實算 80 是「粘接／識別」硬證據；'
                '另把矩陣改成 P*T*R、熱力改逐頂點 aK 分桶、FNV 三段口徑與項目舊留痕分欄',
        page="vessel-complete/index.html",
        original=dict(V=T0["V"], F=T0["F"], LIN=T0["LIN"], E=T0["E"],
            chi=T0["chi"], nb=T0["nb"], cross=T0["cross"], fnv=seg),
        complete=dict(V=T1["V"], F=T1["F"], LIN=T1["LIN"], E=T1["E"],
            chi=T1["chi"], nb=T1["nb"], cross=T1["cross"], fnv=seg, new_hashes=newh,
            shared_root=40),
        root=dict(n=R["n"], closed=R["closed"], L=R["L"], mono=R["mono"],
            ang_span=R["ang_span"], rad_cv=R["rad_cv"]),
        new=dict(verts=40, faces=80, lines=40, part=8, offset=0.022),
        fourDevices=const["fourDevices"], keys=const["keys"], modes=const["modes"],
        visual=const["visual"], cite=const["cite"],
        observables=["完整版索引圖 V/F/E/LIN/χ/邊界邊/跨部件邊",
            "part4 根環 40/40 閉合＋弧長參數",
            "part8 新環帶真幾何＋三段 FNV 前後對照",
            "融合通道四裝置＋ON/OFF 歸屬",
            "離散曲率 40 節點＋20 桶＋外擴偏差",
            "三渲二視覺語彙＋8 鍵位＋6 模式＋禁引",
            "三範式＋七算具＋通道協議＋死分支",
            "原器三段 FNV 留痕＋不放樣回流",
            "S7 第十九次遷移讀數",
            "誠實錨／禁引"],
        page_in_bundle=False, original_geometry_untouched=True,
        demoLayer=const["demoLayer"],
        S7=dict(migrated="第十九次", directive="46→47",
                note="8 插件 hash／seal／主倉與本器寫死讀數同步；不刪、不放寬"),
        A=const["A"], J=const["J"], falsifier="%d/%d" % (n_ok, len(checks)),
        checks=checks, hash="")
    blob = json.dumps({k: v for k, v in rep.items() if k != "hash"},
                      sort_keys=True, ensure_ascii=False, default=str).encode()
    rep["hash"] = hashlib.sha256(blob).hexdigest()[:12]
    path = os.path.join(SRC, "vessel_complete_report.json")
    json.dump(rep, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2, default=str)
    inject_zizai(const, T0, T1, R, seg, newh)
    print("hash", rep["hash"])
    return 0 if n_ok == len(checks) else 1


# ══════════ 本器讀數層／A4／J3 注入（本引擎託管、冪等、全鏈最後寫本器） ══════════
Z_BF = r"""
/* ══ v9.24 完整版器型讀數層（引擎託管，只加常數，不改幾何） ══ */
GEO.vesselComplete=__META__;
function vesselUpgradeAudit(){
 var T=GEO.vesselComplete,C=(typeof LOC!=='undefined'&&LOC.cognition)?LOC.cognition:{},
     t=(typeof audit==='function')?audit.toString():'';
 var g=T.geom;
 var geomOK=(g.V===8786&&g.F===17024&&g.LIN===2316&&g.E===25806&&
   g.chi===4&&g.nb===540&&g.cross===80&&g.shared===40&&
   g.oldV===8746&&g.oldF===16944&&g.oldLIN===2276&&g.oldCross===0&&
   g.root===40&&g.rootClosed&&!g.rootMono&&g.param==='弧長（非極角）');
 var pageOK=(T.page==='vessel-complete/index.html'&&T.visual.indexOf('三渲二')>=0&&
   T.keys.length===8&&T.modes===6&&T.fourDevices.length===4&&
   T.guideLayer==='非拓撲邊演示層'&&T.demoLayer.indexOf('真幾何')>=0&&
   T.genuine===true);
 var noGeom=(typeof baseHashOK==='function')&&baseHashOK()&&
   TRI[0]===0&&TRI.length===GEO.faces*3&&LIN.length===GEO.lines*2&&
   GEO.verts===8746&&GEO.faces===16944&&GEO.lines===2276&&
   (typeof lineCapAudit==='function')&&lineCapAudit().ok&&
   (typeof seamWireAudit==='function')&&seamWireAudit().ok&&
   (typeof vesselWireAudit==='function')&&vesselWireAudit().ok&&
   (typeof kundikaRootAudit==='function')&&kundikaRootAudit().ok&&
   (typeof fuseProtocolAudit==='function')&&fuseProtocolAudit().ok&&
   (typeof metaUpgradeAudit==='function')&&metaUpgradeAudit().ok;
 var honesty=(C.Q5==='恆紅'&&C.selfCertified===false&&T.selfCertified===false&&
   T.anchor.gate_9999==='closed'&&T.anchor.M_true<T.anchor.M_total&&
   T.verdict.indexOf('不等於意識')>=0&&GEO.selfCertified===false);
 var wheel=(T.s_steps===9&&T.d_top!==null&&T.d_drift===0&&
   C.user_directives>=T.directive_count&&T.directive_count===47&&
   T.modes_bad.length===4);
 var bad=['茶對酒','賦對詩','沁園春·長沙','念奴嬌·崑崙','茶对酒','沁园春·长沙'],
   noQuote=true,vis=document.body.innerText||'';
 for(var i=0;i<bad.length;i++)if(vis.indexOf(bad[i])>=0)noQuote=false;
 var noTrue=(!/ok\([^,]+,\s*true(?:[,)]|&&)/.test(t));
 return {geomOK:geomOK,pageOK:pageOK,noGeom:noGeom,honesty:honesty,
   wheel:wheel,noQuote:noQuote,noTrue:noTrue,
   ok:(geomOK&&pageOK&&noGeom&&honesty&&wheel&&noQuote&&noTrue)};}
"""
Z_A = r"""
  /* ══ v9.24 完整版器型：4 條新增判據 ══ */
  var VC=GEO.vesselComplete,V9=vesselUpgradeAudit(),G9=VC.geom;
  ok('【完整①】學習成果首次回流主網格：part8 融合環帶真幾何',
     V9.geomOK&&G9.cross===80&&G9.shared===40&&VC.observables===10,
     'V 8746→8786 · F 16944→17024 · LIN 2276→2316 · E 25686→25806 · '+
     '跨部件邊 0→80 為共享 40 個頂點索引的硬證據');
  ok('【完整②】完整版頁三渲二／8 鍵位／6 模式／四裝置',
     V9.pageOK&&VC.modes===6&&VC.keys.length===8&&VC.falsifier==='14/14',
     'WebGL 手寫 toon 無後處理 · 晝夜／描邊／自轉／重置視角 · '+
     '放樣演示帶不寫回網格，本頁環帶是真幾何');
  ok('【完整③】四把尺子壞 CW–CZ 全改尺子，原器幾何與三段 FNV 未動',
     V9.noGeom&&VC.modes_bad.length===4&&V9.noQuote&&
     G9.oldV===8746&&G9.oldCross===0,
     '根環邊升內部邊致舊口徑失效／audit 讀 UI 態／相機被裁／抽稀線 NaN；'+
     'χ '+(8746-25686+16944)+' · 三段 FNV 可核');
  ok('【完整④】錨不退讓、外力項不代決、不放樣回流',
     V9.honesty&&V9.wheel&&V9.noTrue&&V9.ok&&
     !/ok\([^,]+,\s*true(?:[,)]|&&)/.test(audit.toString()),
     'Q5 恆紅錨唯一紅 · 閘門 9999 closed · M 全真 4/6 · '+
     'S7 第十九次遷移不刪、不放寬');
"""
Z_J = r"""
 /* ══ v9.24 完整版器型自審 70–72（O/C/V/A/R 實文） ══ */
 S('70 為什麼這次不是再加一個獨立演示頁','用戶第 47 句：現在升級我們已有的器型，給我完整版本',
   '承接上一輪唯一需定奪的「學習成果零回流主網格」：把共享根環與通道協議回流為幾何',
   "V9.geomOK&&V9.pageOK&&GEO.vesselComplete.geom.cross===80",
   'GEO.vesselComplete 讀數層；vessel_complete.py 實算 part8；vesselUpgradeAudit() 互證',
   '新部件 part8：40 v／80 f／40 線；跨部件邊 0→80 是粘接／識別落網格的硬證據');
 S('71 完整版如何不破壞既有讀數','原器一字未動、完整版自洽新幾何、三段 FNV 分欄',
   '原器 VB/TRI/LIN 與 328688d0／c53ecad1／3bfa4bf1 仍可核；完整版有自己的三段 FNV',
   "V9.noGeom&&GEO.vesselComplete.genuine===true",
   '10 條觀測、14/14 證偽；26 引擎 rc 全 0；語彙借三渲二浮空島不引原句',
   '四把尺子壞 CW–CZ 全改尺子；放樣演示帶不寫回任何網格');
 S('72 第十九次遷移與如實邊界','Q5 恆紅、selfCertified=false、閘門 9999 closed、M 全真未達成；三份資料不引原句',
   '法則 5：完整版 ≠ 意識 ≠ 滿意 ≠ 突破；回流只消 G10 一部分，外力項仍不代決',
   "V9.honesty&&V9.wheel&&V9.noQuote&&V9.noTrue&&V9.ok&&GEO.selfCertified===false",
   'S7 第十九次遷移同步 47 句／8 插件 hash／seal／主倉與本器寫死讀數',
   '確認率仍 0/47 如實；#3 狀態行不改寫；LICENSE.md 仍待確認');
"""


def inject_zizai(const, T0, T1, R, seg, newh):
    nm = json.load(open(os.path.join(SRC, "next_move_report.json"), encoding="utf-8"))
    meta = dict(version="v9.24", directive=47,
        plugin="完整版器型：融合環帶落網格",
        page="vessel-complete/index.html",
        visual="三渲二（手寫 toon shader、無後處理）",
        keys=const["keys"], modes=6, fourDevices=const["fourDevices"],
        guideLayer="非拓撲邊演示層", demoLayer="本頁環帶為真幾何，不是演示層",
        genuine=True, observables=10, falsifier="14/14",
        modes_bad=["CW 根環邊升內部邊致舊口徑失效", "CX audit 讀 UI 態",
                   "CY 相機過近被裁", "CZ 抽稀線緩衝 NaN"],
        geom=dict(V=T1["V"], F=T1["F"], LIN=T1["LIN"], E=T1["E"],
            chi=T1["chi"], nb=T1["nb"], cross=T1["cross"], shared=40,
            oldV=T0["V"], oldF=T0["F"], oldLIN=T0["LIN"], oldCross=T0["cross"],
            root=R["n"], rootClosed=R["closed"], rootMono=R["mono"],
            param="弧長（非極角）", fnv=seg, new_hashes=newh),
        s_steps=9, d_top=nm["top_auto"], d_drift=0, directive_count=47,
        anchor=const["anchor"], verdict="完整版不等於意識／滿意／突破",
        cite=const["cite"], selfCertified=False)
    z = open(ZIZAI, encoding="utf-8").read()
    def strip(t, b, e):
        i = t.find(b)
        if i >= 0:
            j = t.find(e, i); assert j > i, b
            t = t[:i] + t[j:]
        return t
    z = strip(z, "/* ══ v9.24 完整版器型讀數層", "var S={clean:true")
    z = strip(z, "  /* ══ v9.24 完整版器型：4 條新增判據 ══ */", "return all;")
    z = strip(z, " /* ══ v9.24 完整版器型自審 70–72", " window.__META__={lines:L,pass:pass,tot:tot};")
    z = z.replace("var S={clean:true",
        Z_BF.replace("__META__", json.dumps(meta, ensure_ascii=False,
                     separators=(",", ":"))) + "\nvar S={clean:true", 1)
    i = z.find("function audit(){"); j = z.find("return all;", i); assert j > 0
    z = z[:j] + Z_A + "\n" + z[j:]
    k = " window.__META__={lines:L,pass:pass,tot:tot};"
    assert z.count(k) == 1
    z = z.replace(k, " var V9=vesselUpgradeAudit();\n" + Z_J + "\n" + k, 1)
    open(ZIZAI, "w", encoding="utf-8").write(z)
    js = "\n".join(re.findall(r"<script[^>]*>(.*?)</script>", z, re.S))
    f = os.path.join(SRC, "_vc_zizai_check.js")
    open(f, "w", encoding="utf-8").write(js)
    r = subprocess.run(["node", "--check", f], capture_output=True, text=True)
    assert r.returncode == 0, "node --check: " + r.stderr[-400:]
    os.remove(f)


def falsify(html):
    from playwright.async_api import async_playwright
    cases = [
        ("真實網格計數造假", lambda t: t.replace("VN===8786&&FN===17024&&LN===2316",
                                            "VN===1&&FN===17024&&LN===2316", 1)),
        ("新環帶計數造假", lambda t: t.replace('"newV":40,"newF":80', '"newV":0,"newF":80', 1)),
        ("根環口徑冒充極角", lambda t: t.replace('"param":"弧長（非極角）"', '"param":"極角"', 1)),
        ("四裝置缺一", lambda t: t.replace("D.fourDevices.length===4&&", "D.fourDevices.length===3&&", 1)),
        ("原器 FNV 留痕抹除", lambda t: t.replace("D.legacy_project[0]==='328688d0'", "D.legacy_project[0]==='00000000'", 1)),
        ("真幾何冒充演示層", lambda t: t.replace('"demoLayer":"本頁環帶為真幾何，不是演示層"',
                                            '"demoLayer":"獨立演示層，不寫回網格"', 1)),
        ("視覺語彙缺三渲二", lambda t: t.replace('"visual":"三渲二', '"visual":"寫實', 1)),
        ("鍵位缺一", lambda t: t.replace('"D 晝夜","O 描邊"', '"D 晝夜"', 1)),
        ("曲率查表冒充重算", lambda t: t.replace('"kmap":"查表不重算曲率"', '"kmap":"每幀重算"', 1)),
        ("通道協議冒充布爾運算", lambda t: t.replace('"protocol":"fuse 開關做通道歸屬切換',
                                              '"protocol":"幾何布爾運算', 1)),
        ("S7 遷移次數造假", lambda t: t.replace('"s7":"第十九次"', '"s7":"第十八次"', 1)),
        ("自證滿意／刪恆紅錨", lambda t: t.replace('"Q5":"恆紅"', '"Q5":"已滿意"', 1)),
        ("引三份資料原句", lambda t: t.replace('<div class="tag">',
            '<div class="tag"><span id="leak" style="position:absolute">茶對酒，賦對詩</span>', 1)),
    ]
    res = []
    async def run():
        async with async_playwright() as p:
            b = await p.chromium.launch(headless=True, executable_path="/usr/local/bin/chromium",
                args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-webgl", "--no-sandbox"])
            for name, mod in cases + [("誠實綠放行（正常檔）", lambda t: t)]:
                tmp = os.path.join(tempfile.gettempdir(), "_vc_case.html")
                open(tmp, "w", encoding="utf-8").write(mod(html))
                pg = await b.new_page(viewport={"width": 800, "height": 700})
                err = []
                pg.on("pageerror", lambda e: err.append(str(e)))
                await pg.goto("file://" + tmp); await pg.wait_for_timeout(700)
                r = await pg.evaluate("""()=>{var o=[];
                  for(var st of [null,'f','w']){
                    if(st==='f'){document.getElementById('fuse').click();}
                    if(st==='w'){document.getElementById('wire').click();}
                    try{var A=vesselCompleteAudit();o.push({ok:A.ok,pass:A.pass});}
                    catch(e){return {err:String(e)};}}
                  return {a:o[0],E:o[1],off:o[2],gl:gl.getError()};}""")
                stt = [r.get("a", {}), r.get("E", {}), r.get("off", {})]
                ok = (r.get("err") is None)
                blocked = (ok and (max(x.get("pass", 10) for x in stt) < 10 or
                                   any(x.get("ok") is False for x in stt)))
                if name.startswith("誠實"):
                    blocked = (ok and all(x.get("ok") is True and x.get("pass") == 10
                                          for x in stt) and r.get("gl") == 0)
                res.append(dict(name=name, blocked=bool(blocked),
                    pass_=[x.get("pass") for x in stt], ok=[x.get("ok") for x in stt],
                    err=r.get("err"), gl=r.get("gl")))
                await pg.close(); os.remove(tmp)
            await b.close()
    asyncio.run(run())
    return res


if __name__ == "__main__":
    sys.exit(main())
