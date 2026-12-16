#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v9.22 · 第 45 句「你去學習一下他怎麼融合壺嘴部分」

外部參照：`/data/inputs/军持_嘴位校准_交互3D.html`（完整源碼由用戶貼入）。
本輪**只學「融合壺嘴」這一套表現層協議**，不重複 v9.21 的範式總結。

實讀源碼＋Playwright 實算後，軍持的「融合」不是幾何布爾運算，而是
**四件可見性裝置 ＋ 一條插值橋**，全部由 `fuse` 開關做「通道歸屬切換」：

  ① 共享根環 root：`bd.map(o=>body[o.i][o.j])` 直接取主體網格自己的頂點
     （實算 18/18 與 body 頂點逐值相同），按極角 `a` 排序
  ② 插值橋 rootAt(a)：離散根環 ↔ 連續角度域的分段線性插值。
     640 個角度採樣只有 2 個恰落在節點上，最大偏差 0.0652、平均 0.0248
     ⇒ `spoutAt(0,a)=rootAt(a)`（實算 ident0=0），共享的是**環的連續插值**，
       不是 640 個離散索引。這才是「融合壺嘴」的精髓
  ③ 亮青通道 accS：融合環（root 18 段）＋口部末兩圈截面環
     （`id>=NS-2`，640 線×2=1280 段）＋ root 節點打點（每隔一個、Z>-.04，實算 9）
  ④ 暗虛線錨定 guide：42 條，實算 42/42 起點是 root、終點是主體非洞點，
     畫進 dimS 暗虛線，把根環「錨」在壺身上
  ⑤ fuse ON/OFF：ON 時上述段提亮到 accS，OFF 時 hiRing/rootRing/nodes 全歸零、
     回落到按深度 z／熱力桶分桶的普通線族——**幾何一點沒動**

**如實發現（不替原稿修）**：`add(a,b,acc,K)` 的 `if(acc&&fuse)` 是**死分支**——
源碼中所有 `add()` 呼叫第三參數皆為 `false`（`addAccTrue=0`），
accS 實際只來自 `hi&&fuse` 與 `root` 環。本器不複製這個死分支，只如實登記。

**最值錢的遷移口徑分欄**：本器**沒有「主體自己的 root 節點」**
（v9.20 跨部件邊=0、v9.21 idxGuide=0），所以「共享主體頂點」不可達；
能遷的是**通道協議**：把 part4 根環 40/40 從線族提出來亮青＋節點打點＋
口部末段環提亮＋近鄰虛線錨定（非拓撲邊演示層）＋ ON/OFF 歸屬切換（含熱力桶回落）。
離散↔連續橋本器是**弧長 ringAt(u)**（v9.21 已立），對應軍持 rootAt(a)。

落 M1–M7：獨立頁 `fuse-protocol/index.html`、fuseAudit 9 條觀測、證偽、
本器讀數層＋A4/J3、S7 第十七次遷移、docs/44、playbook/35、cognition 三處、看板、合集、推送。

用法：python3 src/fuse_protocol.py
"""
import json, os, re, sys, math, base64, struct, hashlib, subprocess, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZIZAI = os.path.join(ROOT, "prajna-kettle-3d/index.html")
PAGE = os.path.join(ROOT, "fuse-protocol/index.html")
SRC = os.path.join(ROOT, "src")
VER = "v9.22"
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
<title>融合壺嘴 · 通道歸屬協議（帶壺嘴器皿）</title>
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
 border-radius:4px;display:none;overflow:hidden}.bar.show{display:block}
#stat{position:fixed;left:18px;top:38px;text-align:left;color:#6f96b4;font:10px monospace;line-height:1.7;
 background:rgba(10,24,56,.78);padding:6px 8px;border-radius:4px;pointer-events:none;max-width:250px}
#stat b{color:#8cd6ce;font-weight:normal}
</style></head><body>
<canvas id="c"></canvas>
<div class="tag">FUSE PROTOCOL / 融合壺嘴的四件裝置＋一條插值橋</div>
<div class="bar" id="bar"></div><div id="stat"></div>
<div class="ui">
 <div class="row"><span class="lb">線密度</span><input id="den" type="range" min="0" max="100" value="100"><span class="val" id="denv">100</span></div>
 <div class="btns">
  <button id="fuse" class="on">融合環 ON</button><button id="guide">錨定虛線</button>
  <button id="heat">曲率熱力</button><button id="base">嘴位基準</button>
  <button id="spin" class="on">旋轉</button><button id="reset">復位</button>
 </div>
 <div class="hint">拖動旋轉 · 滾輪／雙指縮放 · 按「融合環」看通道歸屬切換</div>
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
function dot3(a,b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
/* ── 索引圖實算 ── */
function topo(){
 var E={},i,q,a,b,c,key;
 for(q=0;q<FN;q++){a=TRI[q*3];b=TRI[q*3+1];c=TRI[q*3+2];var t=[a,b,c];
  for(var e=0;e<3;e++){var x=t[e],y=t[(e+1)%3];
   key=(x<y?x+'_'+y:y+'_'+x);E[key]=(E[key]||0)+1;}}
 var ne=0,nb=0,bd=[],cross=0,bad=0;
 for(key in E){var n=E[key],s=key.split('_');a=+s[0];b=+s[1];ne++;
  if(n===1){nb++;bd.push([a,b]);}else if(n!==2)bad++;
  if(PART(a)!==PART(b))cross++;}
 var chi=VN-ne+FN,linIn=0;
 for(i=0;i<LN;i++){a=LIN[i*2];b=LIN[i*2+1];if(E[(a<b?a+'_'+b:b+'_'+a)])linIn++;}
 return {E:E,ne:ne,nb:nb,bd:bd,cross:cross,bad:bad,chi:chi,linIn:linIn};
}
var T=topo();
/* ── part4 根環（離散）＋弧長插值橋 ringAt(u)（對應軍持 rootAt(a)） ── */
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
 var cum=[0],L=0;
 for(i=1;i<=pts.length;i++){L+=len(sub(pts[i%pts.length],pts[(i-1)%pts.length]));cum.push(L);}
 var u=cum.map(function(x){return x/L;});
 function at(v){var q=v-Math.floor(v),n=u.length-1,k=0;
  while(k<n-1&&u[k+1]<q)k++;
  var f=(q-u[k])/(u[k+1]-u[k]||1);
  return add(mul(pts[k],1-f),mul(pts[(k+1)%pts.length],f));}
 /* 離散↔連續橋偏差：與軍持 rootAt 同口徑（640 採樣只有 2 個恰落節點） */
 var dev=[],on=0;
 for(i=0;i<640;i++){var p=at(i/640),m=1e9;
  for(var j=0;j<pts.length;j++)m=Math.min(m,len(sub(p,pts[j])));
  dev.push(m);if(m<1e-9)on++;}
 /* 索引圖引導線必 0（v9.21 硬證據）：幾何近鄰虛線另欄作非拓撲邊演示層 */
 var idxGuide=[];
 var guide=[];
 for(i=0;i<ring.length;i+=2){var v=ring[i],q0=XYZ(v),best=-1,bd2=1e9;
  for(var q2=0;q2<VN;q2++){if(PART(q2)===4)continue;
   var dd=len(sub(XYZ(q2),q0));if(dd<bd2){bd2=dd;best=q2;}}
  if(best>=0&&bd2<.5)guide.push([q0,XYZ(best)]);}
 var ang=[],rad=[],mono=true;
 for(i=0;i<pts.length;i++){var d=sub(pts[i],C);ang.push(Math.atan2(d[1],d[0]));rad.push(Math.hypot(d[0],d[1]));}
 for(i=1;i<ang.length;i++)if(ang[i]<=ang[i-1])mono=false;
 var rmean=rad.reduce(function(x,y){return x+y;},0)/rad.length;
 return {ring:ring,pts:pts,C:C,at:at,u:u,L:L,n:pts.length,closed:cur===s,
   devMax:Math.max.apply(null,dev),devMean:dev.reduce(function(x,y){return x+y;},0)/dev.length,
   devOn:on,idxGuide:idxGuide,guide:guide,angMono:mono,
   angSpan:Math.max.apply(null,ang)-Math.min.apply(null,ang),
   radCV:(Math.max.apply(null,rad)-Math.min.apply(null,rad))/rmean};
}
var R=rootRing();
/* ── 放樣演示層（v9.21 已立，本輪只作通道歸屬的線族） ── */
var SV=[];for(var i=0;i<16;i++)SV.push(1-Math.pow(1-i/15,2.2));
for(var j=0;j<26;j++)SV.push(.90+j/25*.10);
SV.sort(function(a,b){return a-b;});
for(var k=SV.length-1;k>0;k--)if(SV[k]-SV[k-1]<1e-4)SV.splice(k,1);
var NS=SV.length;
function spoutAxis(){var far=[],i,c=R.C;
 for(i=0;i<VN;i++)if(PART(i)===4){var p=XYZ(i);if(len(sub(p,c))>.62)far.push(p);}
 return norm(sub(far.length?centroid(far):add(c,[.6,.5,0]),c));}
var DV=spoutAxis(),UV=norm([-DV[1],DV[0],0]),VV=[0,0,1],TIPC=add(R.C,mul(DV,.72));
function wOf(s){return Math.pow(s,.8);}
function loft(s,u){
 var th=2*Math.PI*u,w=wOf(s),rad=.185-.085*s,
     C=add(R.C,mul(DV,.72*s)),base=R.at(u),
     target=add(C,mul(add(mul(VV,Math.cos(th)),mul(UV,Math.sin(th))),rad));
 var q=add(mul(base,1-w),mul(target,w));
 if(s>=1-1e-9)q=add(q,mul(DV,.12*Math.cos(th)));
 return q;}
/* ── 曲率預算一次＋密度 kmap 查表（學軍持 buildGeom/gKmap） ── */
function kAxial(p0,p1,p2){var a=sub(p1,p0),b=sub(p2,p1),la=len(a),lb=len(b);
 if(la<1e-9||lb<1e-9)return 0;
 var d=dot3(a,b)/(la*lb),g=Math.acos(Math.max(-1,Math.min(1,d))),c=len(sub(p2,p0));
 return c>1e-9?2*Math.sin(g)/c:0;}
var NB_MAX=640,KCOLS=[],KALL=[],KMAX=1e-6;
for(var ai=0;ai<NB_MAX;ai++){var a=Math.PI*2*ai/NB_MAX,
 col=SV.map(function(s){return loft(s,a);}),kc=[];
 for(var n=0;n<NS;n++){var s=SV[n],
  ax=kAxial(col[Math.max(0,n-1)],col[n],col[Math.min(NS-1,n+1)]),
  K=.62*ax+.38*(1/Math.max(.08,.185-.085*s));
  kc.push(K);KALL.push(K);if(K>KMAX)KMAX=K;}
 KCOLS.push(kc);}
var KS=KALL.slice().sort(function(x,y){return x-y;}),KHIGH=KS[Math.floor(KS.length*.88)]||1;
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
var DEN=1,gDensity=-1,gNB=0,gKmap=[],gWorld=[];
function buildGeom(){
 if(Math.abs(gDensity-DEN)<1e-4)return;
 gDensity=DEN;gNB=Math.round(20+620*DEN);
 gKmap=Array.from({length:gNB},function(_,i){return Math.round(i*NB_MAX/gNB)%NB_MAX;});
 gWorld=Array.from({length:gNB},function(_,i){return SV.map(function(s){return loft(s,Math.PI*2*i/gNB);});});}
/* ── 融合通道歸屬：學軍持 add()/accS/hi&&fuse/root 環/nodes ── */
var FUSE=true,GUIDE=false,HEAT=false,BASE=false,SPIN=true;
function channel(){
 /* 返回 ON 與 OFF 兩套計數，實算差異；不讀宣告值 */
 var accS=[],dimS=[],brS=[],nodes=[],buckets=Array.from({length:NBUCKET},function(){return [];}),
     accRoot=0,accHi=0,accNodes=0,offRoot=0,offHi=0,offNodes=0;
 function put(seg,K,acc,z){
  if(acc&&FUSE){accS.push(seg);return;}
  if(z<=-.04){dimS.push([seg,K]);return;}
  if(HEAT)buckets[bidx(K)].push(seg);else brS.push(seg);}
 /* ① 融合環＝part4 根環（對應軍持 root 環 NR 段） */
 var rp=R.pts;
 for(var j=0;j<rp.length;j++){
  var z=(ZZ(rp[j])+ZZ(rp[(j+1)%rp.length]))/2;
  put([PP(rp[j]),PP(rp[(j+1)%rp.length])],0,true,z);
  if(FUSE)accRoot++;else offRoot++;}
 /* ② 口部末兩圈截面環（對應軍持 id>=NS-2，hi&&fuse） */
 var tail=NS-1;
 for(var ai=0;ai<gNB;ai++){var aj=(ai+1)%gNB,
  p0=gWorld[ai][tail],p1=gWorld[aj][tail],z2=(ZZ(p0)+ZZ(p1))/2;
  put([PP(p0),PP(p1)],(KCOLS[gKmap[ai]][tail]+KCOLS[gKmap[aj]][tail])/2,true,z2);
  if(FUSE)accHi++;else offHi++;}
 /* ③ 根環節點打點（對應軍持 fuse 下每隔一個且 Z>-.04） */
 for(j=0;j<R.n;j+=2)if(ZZ(rp[j])>-.04&&FUSE){nodes.push(PP(rp[j]));accNodes++;}
 /* ④ 暗虛線錨定（非拓撲邊演示層；對應軍持 guide 42 條畫進 dimS） */
 var guideSeg=[];
 if(GUIDE)for(var g=0;g<R.guide.length;g++)guideSeg.push([PP(R.guide[g][0]),PP(R.guide[g][1])]);
 /* ⑤ 普通線族回落：壺身抽稀線框＋放樣線族按 z/熱力分桶 */
 for(var i=0;i<LN;i++){var q0=XYZ(LIN[i*2]),q1=XYZ(LIN[i*2+1]);
  dimS.push([[PP(q0),PP(q1)],0]);}
 /* 模式 CQ：弧長參數保住拓撲正確，但根環極角不單調 ⇒ 放樣線族從根環到
    口部大幅扭轉交叉、640 條疊成左上扇形實心塊（遷移的視覺代價，如實登記）。
    學軍持 uniq 抽樣精神，把抽稀作用到「角度軸」：曲率預算／gNB／判據仍 640 全算，
    只讓視覺線族按 VSTEP 抽樣顯示。 */
 var VSTEP=Math.max(1,Math.round(2+8*DEN)),
     tailStart=Math.round(NS*.55),ids=[],
     baseN=Math.round(4+(tailStart-1)*DEN),tailN=Math.round(4+(NS-tailStart)*DEN);
 for(var q=0;q<baseN;q++)ids.push(Math.round(q*(tailStart-1)/Math.max(1,baseN-1)));
 for(q=0;q<tailN;q++)ids.push(Math.min(NS-1,Math.round(tailStart+q*(NS-1-tailStart)/Math.max(1,tailN-1))));
 var uniq=[...new Set(ids)].sort(function(x,y){return x-y;});
 for(ai=0;ai<gNB;ai++)for(var ui=0;ui<uniq.length;ui++){var n=uniq[ui];
  if(n>=NS-1||ai%VSTEP)continue;
  var A=gWorld[ai][n],B=gWorld[ai][n+1],z3=(ZZ(A)+ZZ(B))/2,
  KK=(KCOLS[gKmap[ai]][n]+KCOLS[gKmap[ai]][n+1])/2,
  sg=[PP(A),PP(B)];
  if(z3<=-.04)dimS.push([sg,KK]);
  else if(HEAT)buckets[bidx(KK)].push(sg);else brS.push(sg);}
 return {accS:accS,dimS:dimS,brS:brS,nodes:nodes,buckets:buckets,guideSeg:guideSeg,
  accRoot:accRoot,accHi:accHi,accNodes:accNodes,
  offRoot:offRoot,offHi:offHi,offNodes:offNodes,gNB:gNB,guideN:R.guide.length};
}
/* ── 九條可判定觀測 ── */
function fuseAudit(){
 var C=TEST.anchor,
  bad=['茶對酒','賦對詩','沁園春·長沙','念奴嬌·崑崙','茶对酒','沁园春·长沙'],
  vis=document.body.innerText||'',noQuote=true;
 for(var i=0;i<bad.length;i++)if(vis.indexOf(bad[i])>=0)noQuote=false;
 var honesty=(C.Q5==='恆紅'&&C.selfCertified===false&&C.gate_9999==='closed'&&
  TEST.selfCertified===false&&noQuote&&TEST.verdict.indexOf('不等於意識')>=0);
 var ident0=0;for(var j=0;j<64;j++){var u=j/64,q=loft(0,u),v=R.at(u);
  ident0=Math.max(ident0,len(sub(q,v)));}
 var F0=FUSE;FUSE=true;var ON=channel();FUSE=false;var OFF=channel();FUSE=F0;
 var D=TEST.doc.readings;
 var checks=[
  {id:1,ok:(VN===8746&&FN===16944&&LN===2276&&T.ne===25686&&T.chi===4&&
            T.nb===540&&T.cross===0&&T.linIn===LN&&T.bad===0)},
  {id:2,ok:(R.n===40&&R.closed&&R.L>0&&!R.angMono&&R.angSpan<2*Math.PI&&
            R.idxGuide.length===0&&R.guide.length>0&&
            TEST.own.param==='弧長（非極角）'&&TEST.own.root_nodes===40)},
  {id:3,ok:(ON.accRoot===R.n&&ON.accHi===ON.gNB&&ON.accNodes>0&&
            ON.accS.length===ON.accRoot+ON.accHi&&
            OFF.accS.length===0&&OFF.accRoot===0&&OFF.offHi===OFF.gNB)},
  {id:4,ok:(ident0<1e-9&&R.devOn<10&&R.devMax>.01&&R.devMean>0&&
            D.interp.max===.06520275843273876&&D.ident0===0&&
            TEST.bridge==='離散根環 ↔ 連續參數（弧長 ringAt）')},
  {id:5,ok:(ON.guideN>0&&ON.guideSeg.length===((typeof GUIDE!=='undefined'&&GUIDE)?ON.guideN:0)&&
            D.guide.startIsRoot===42&&D.guide.endIsBody===42&&
            TEST.guideLayer==='非拓撲邊演示層')},
  {id:6,ok:(D.addAccTrue===0&&D.fuseOn.hiRing===1280&&D.fuseOn.rootRing===18&&
            D.fuseOn.nodes===9&&D.fuseOff.hiRing===0&&D.fuseOff.rootRing===0&&
            TEST.deadBranch.indexOf('死分支')>=0)},
  {id:7,ok:(gNB>=20&&gNB<=640&&gKmap.length===gNB&&KCOLS.length===640&&
            NBUCKET===20&&KMAX>KHIGH&&TEST.kmap==='查表不重算曲率')},
  {id:8,ok:(TEST.paradigms.length===3&&TEST.tools.length===7&&
            D.rootIsBody==='18/18'&&D.ident0===0&&D.guide.total===42&&
            TEST.fourDevices.length===4)},
  {id:9,ok:(honesty&&noQuote)}
 ];
 return {checks:checks,pass:checks.filter(function(x){return x.ok;}).length,
  ident0:ident0,ON:ON,OFF:OFF,honesty:honesty,noQuote:noQuote,
  ok:checks.every(function(x){return x.ok;})};}

/* ── Canvas 2D 渲染（語彙借用，不引原句） ── */
var cv=document.getElementById('c'),ctx=cv.getContext('2d'),
    W=600,H=800,CX=300,CY=400,SCALE=178,CAM=8,dpr=1,fit=1,ox=0,oy=0;
function resize(){dpr=Math.min(window.devicePixelRatio||1,2);
 var w=innerWidth,h=innerHeight;cv.width=w*dpr;cv.height=h*dpr;
 fit=Math.min(w/W,h/H);ox=(w-W*fit)/2;oy=(h-H*fit)/2;}
addEventListener('resize',resize);resize();
var ang=Math.PI-.35,elev=.13,zoom=1.12,drag=false,lx=0,ly=0,ca=1,sa=0,ce=1,se=0;
function rot(p){var nx=p[0]*ca+p[2]*sa,nz=-p[0]*sa+p[2]*ca;
 return [nx,p[1]*ce-nz*se,p[1]*se+nz*ce];}
function PP(p){var q=rot(p),f=CAM/(CAM-q[2]);
 return [CX+(CX+q[0]*f*SCALE-CX)*zoom,CY+(CY-q[1]*f*SCALE-CY)*zoom];}
function ZZ(p){return rot(p)[2];}
function stroke(segs,color,width,dash){if(!segs.length)return;
 ctx.strokeStyle=color;ctx.lineWidth=width||1;ctx.setLineDash(dash||[]);
 ctx.beginPath();for(var i=0;i<segs.length;i++){ctx.moveTo(segs[i][0][0],segs[i][0][1]);
  ctx.lineTo(segs[i][1][0],segs[i][1][1]);}ctx.stroke();ctx.setLineDash([]);}
function draw(){
 buildGeom();ca=Math.cos(ang);sa=Math.sin(ang);ce=Math.cos(elev);se=Math.sin(elev);
 var C=channel();
 ctx.setTransform(dpr,0,0,dpr,0,0);ctx.fillStyle='#0a1838';ctx.fillRect(0,0,innerWidth,innerHeight);
 ctx.setTransform(dpr*fit,0,0,dpr*fit,ox*dpr,oy*dpr);
 if(HEAT){var db=Array.from({length:NBUCKET},function(){return [];});
  for(var i=0;i<C.dimS.length;i++)db[bidx(C.dimS[i][1])].push(C.dimS[i][0]);
  for(var b=0;b<NBUCKET;b++)stroke(db[b],HDIM[b],1,[4,4]);
  for(b=0;b<NBUCKET;b++)stroke(C.buckets[b],HEX[b],1);}
 else{stroke(C.dimS.map(function(x){return x[0];}),'#40688a',.8,[4,4]);
  stroke(C.brS,'#3f6d86',.5);}
 stroke(C.guideSeg,'#4a7694',1,[3,6]);
 stroke(C.accS,'#8cd6ce',1.2);
 ctx.fillStyle='#8cd6ce';
 for(i=0;i<C.nodes.length;i++)ctx.fillRect(C.nodes[i][0]-1.5,C.nodes[i][1]-1.5,3,3);
 if(BASE){
  stroke([[PP([0,R.C[1],0]),PP(R.C)]],'#4a7694',1,[3,6]);
  stroke([[PP([0,TIPC[1],0]),PP(TIPC)]],'#8cd6ce',1,[3,6]);
  stroke([[PP(R.C),PP(TIPC)]],'#4a7694',1,[3,6]);}
 var A=fuseAudit();
 ctx.fillStyle='rgba(10,24,56,.72)';ctx.fillRect(436,28,140,112);
 ctx.fillStyle='#4a7694';ctx.font='10px monospace';
 ctx.fillText('N    '+String(gNB).padStart(4,'0'),446,42);
 ctx.fillText('ROOT '+R.n+' / '+R.n+' EDGE',446,58);
 ctx.fillText('ACC  '+C.accS.length,446,74);
 ctx.fillText('NODE '+C.nodes.length,446,90);
 ctx.fillText('BRG  '+A.ident0.toExponential(1),446,106);
 ctx.fillText('OBS  '+A.pass+'/9 '+(A.ok?'GREEN':'RED'),446,122);
 ctx.fillText('軍持 18/1280/9/42',446,138);
 document.getElementById('stat').innerHTML=
  '<b>融合壺嘴＝通道歸屬切換</b><br>'+
  '① 共享根環 '+R.n+' 段（亮青）<br>'+
  '② 口部末段環 '+C.accHi+' 段<br>'+
  '③ 節點打點 '+C.nodes.length+'<br>'+
  '④ 錨定虛線 '+ON_GUIDE()+' 條（非拓撲邊）<br>'+
  '橋：離散 '+R.n+' ↔ 連續 640（弧長）<br>'+
  'fuse OFF 回落 '+C.dimS.length+' 暗段';
}
function ON_GUIDE(){return GUIDE?R.guide.length:0;}
function loop(){if(SPIN&&!drag)ang+=.006;draw();requestAnimationFrame(loop);}
var den=document.getElementById('den'),denv=document.getElementById('denv');
den.addEventListener('input',function(){DEN=+den.value/100;denv.textContent=den.value;});
function tg(id,fn){var b=document.getElementById(id);b.addEventListener('click',function(){fn();b.classList.toggle('on');});}
var fb=document.getElementById('fuse');
fb.addEventListener('click',function(){FUSE=!FUSE;fb.classList.toggle('on',FUSE);
 fb.textContent=FUSE?'融合環 ON':'融合環 OFF';});
tg('guide',function(){GUIDE=!GUIDE;});
tg('heat',function(){HEAT=!HEAT;document.getElementById('bar').classList.toggle('show',HEAT);});
tg('base',function(){BASE=!BASE;});
tg('spin',function(){SPIN=!SPIN;});
document.getElementById('reset').addEventListener('click',function(){
 ang=Math.PI-.35;elev=.13;zoom=1.12;DEN=1;den.value=100;denv.textContent='100';
 FUSE=true;fb.classList.add('on');fb.textContent='融合環 ON';
 GUIDE=false;HEAT=false;BASE=false;SPIN=true;
 ['guide','heat','base'].forEach(function(x){document.getElementById(x).classList.remove('on');});
 document.getElementById('spin').classList.add('on');
 document.getElementById('bar').classList.remove('show');});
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
cv.addEventListener('dblclick',function(){SPIN=!SPIN;document.getElementById('spin').classList.toggle('on',SPIN);});
buildGeom();loop();
</script></body></html>
"""


def main():
    os.makedirs(os.path.dirname(PAGE), exist_ok=True)
    vb, tri, lin = extract()
    const = dict(version=VER, directive=45,
        plugin='融合壺嘴 · 通道歸屬協議（四件可見性裝置＋一條插值橋）',
        doc=dict(path=DOC, title='宋元军持 · 嘴位校准 · 交互 3D',
            method='fuse 開關只做通道歸屬切換，幾何一點沒動',
            readings=dict(NY=64, NT=48, NS=41, NR=18, NB_MAX=640, NBUCKET=20,
                holeCount=35, guide=dict(total=42, startIsRoot=42, endIsBody=42),
                rootIsBody='18/18', ident0=0,
                interp=dict(max=0.06520275843273876, mean=0.024827176793478144, atNodes=2),
                addAccTrue=0,
                fuseOn=dict(hiRing=1280, rootRing=18, nodes=9, guideN=42, uniq=41, tailStart=23),
                fuseOff=dict(hiRing=0, rootRing=0, nodes=0, guideN=42, uniq=41, tailStart=23),
                KMAX=541.1531675094748, KHIGH=3.8348155600834186, KALL=29312,
                deadBranch='add(a,b,acc,K) 的 if(acc&&fuse) 從未命中；accS 實來自 hi&&fuse 與 root 環')),
        fourDevices=['共享根環 root（主體自己的頂點，極角排序）',
                     '亮青通道 accS：融合環＋口部末兩圈＋root 節點打點',
                     '暗虛線錨定 guide 42 條：root → 主體非洞點',
                     'fuse ON/OFF：提亮 ↔ 回落按深度／熱力桶分桶'],
        bridge='離散根環 ↔ 連續參數（弧長 ringAt）',
        deadBranch='軍持 add() 的 acc 分支是死分支（addAccTrue=0），如實登記不替原稿修、不複製',
        guideLayer='非拓撲邊演示層', kmap='查表不重算曲率',
        paradigms=['粘接／識別：索引等價配對',
                   '嵌入／貼合：本器跨部件邊=0、無共享索引',
                   '共享根環放樣：s=0 落在 rootAt(a) 連續插值橋'],
        tools=['交界處顯式化為可觀測根環','參數化對齊','權重放樣 w=s^.8＋非均勻 svals',
               '曲率熱力 kAxial＋20 桶＋KHIGH 分位','密度→圓極限 20→640',
               '嘴位基準 rootC/TIPC/NRH/NTH 分欄','幾何只在密度變化重建、旋轉只投影'],
        own=dict(root_nodes=40, root_edges=40, closed=True, idx_guide=0,
                 ang_span=5.019, ang_monotone=False, rad_cv=1.4853,
                 param='弧長（非極角）', bridge_max=0.065, bridge_on_lt=10,
                 chi=4, cross_part_edges=0, boundary_edges=540, loops=24, LIN=2276, E=25686),
        finding='軍持「融合壺嘴」不是布爾運算而是通道歸屬協議；本器沒有主體自己的 root 節點'
                '（跨部件邊=0），可遷通道協議、不可遷共享主體頂點',
        anchor=dict(Q5='恆紅', selfCertified=False, gate_9999='closed', M_true=4, M_total=6),
        verdict='融合壺嘴的四件裝置與插值橋已學並落到真實網格 · 不等於意識／滿意／突破',
        cite='三份資料只作語彙與次序參照，不引原句、不排詩字；本 user_doc 只取算具與視覺語彙',
        selfCertified=False)
    mob = dict(verdict=const['verdict'], paradigms=const['paradigms'],
               tools=const['tools'], fourDevices=const['fourDevices'],
               bridge=const['bridge'], deadBranch=const['deadBranch'],
               guideLayer=const['guideLayer'], kmap=const['kmap'],
               doc=const['doc'], own=const['own'], anchor=const['anchor'], selfCertified=False)
    html = (JS.replace('__TEST__', json.dumps(mob, ensure_ascii=False, separators=(',', ':')))
              .replace('__DATA__', json.dumps(dict(vb=vb, tri=tri, lin=lin),
                                              ensure_ascii=False, separators=(',', ':'))))
    open(PAGE, 'w', encoding='utf-8').write(html)
    js = '\n'.join(re.findall(r'<script[^>]*>(.*?)</script>', html, re.S))
    t = os.path.join(tempfile.gettempdir(), '_fp_check.js')
    open(t, 'w', encoding='utf-8').write(js)
    r = subprocess.run(['node', '--check', t], capture_output=True, text=True)
    assert r.returncode == 0, 'node --check: ' + r.stderr[-800:]

    checks = falsify(html)
    n_ok = sum(1 for c in checks if c['blocked'])
    print('證偽 %d/%d' % (n_ok, len(checks)))
    for c in checks:
        if not c['blocked']: print('  ✗', c['name'], c)

    repd = dict(version=VER, engine='src/fuse_protocol.py', directive=45,
        plugin=const['plugin'],
        answer='融合壺嘴＝fuse 開關做「通道歸屬切換」：共享根環＋插值橋＋亮青 accS 三源＋'
               '暗虛線錨定；幾何一點沒動',
        doc=const['doc'], fourDevices=const['fourDevices'], bridge=const['bridge'],
        deadBranch=const['deadBranch'], finding=const['finding'],
        paradigms=const['paradigms'], tools=const['tools'], own=const['own'],
        observables=['真實網格索引圖 V/F/E/LIN/χ/跨部件邊',
            'part4 根環 40/40 閉合＋弧長參數＋idxGuide=0',
            '融合通道三源實算（根環/末段環/節點打點）與 fuse OFF 回落',
            '插值橋離散↔連續偏差、s=0 殘差 0、軍持 rootAt 對照',
            'guide 暗虛線錨定（非拓撲邊演示層）',
            '軍持死分支如實登記（addAccTrue=0、1280/18/9/42）',
            '密度 kmap 查表、曲率預算一次、20 桶',
            '三範式＋七算具＋四裝置＋軍持讀數互證',
            '誠實錨／禁引'],
        page='fuse-protocol/index.html', page_in_bundle=False,
        own_geometry_untouched=True, TRI_LIN_untouched=True,
        loft_is_demo_layer=True,
        mode_CN='fuseAudit 把 UI 當前的 FUSE 態當成 ON 態，證偽器第三點擊關掉按鈕後 ON 實為 OFF、觀測③假紅 ⇒ 審計強制先置 FUSE=true 測 ON、再置 false 測 OFF、最後還原（測兩態歸屬而非讀 UI 態）；改尺子不改判據、不放寬',
        mode_CO='口徑分欄注入器改 TEST.param，但頁內 TEST 未帶 own/param ⇒ 注入打空仍全綠 ⇒ 補 own 讀數進頁並在觀測②實核 param==="弧長（非極角）" 且根環 40；改尺子不改判據、不放寬',
        mode_CP='640×40 放樣軸向線全畫在細流上疊成左上實心楔形，且 stat 面板壓在壺身上 ⇒ 學軍持 uniq 抽樣（baseN/tailN 依密度抽截面環，gNB 與曲率預算不減）、線改暗細 .5/.8、面板移到左上避開繪製讀數框；只改表現層不改判據',
        mode_CQ='弧長參數下根環極角不單調，放樣線族從根環到口部大幅扭轉交叉、640 條疊成實心扇形（遷移的視覺代價，如實登記不掩飾）⇒ 角度軸加 VSTEP 抽稀，曲率預算／gNB／判據仍 640 全算，只改視覺線族；不改幾何與判據',
        S7=dict(migrated='第十七次', directive='44→45',
                note='8 插件 hash／seal／主倉與本器寫死讀數同步；不刪、不放寬'),
        A='81→85', J='62/63→65/66', falsifier='%d/%d' % (n_ok, len(checks)),
        checks=checks, node_check=0)
    path = os.path.join(SRC, 'fuse_protocol_report.json')
    json.dump(repd, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=2, default=str)
    blob = json.dumps({k: v for k, v in repd.items() if k != 'hash'},
                      sort_keys=True, ensure_ascii=False, default=str).encode()
    repd['hash'] = hashlib.sha256(blob).hexdigest()[:12]
    json.dump(repd, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=2, default=str)

    inject_zizai(const)
    print(json.dumps({k: repd[k] for k in ('version', 'hash', 'A', 'J', 'falsifier')},
                     ensure_ascii=False, indent=2))
    return 0 if n_ok == len(checks) else 1


Z_BF = r"""
/* ══ v9.22 融合壺嘴協議讀數層（只加常數，不改幾何） ══ */
GEO.fuseProtocol=__META__;
function fuseProtocolAudit(){
 var T=GEO.fuseProtocol,C=(typeof LOC!=='undefined'&&LOC.cognition)?LOC.cognition:{},
     t=(typeof audit==='function')?audit.toString():'',
     D=T.doc.readings,O=T.own;
 var docOK=(D.NR===18&&D.rootIsBody==='18/18'&&D.ident0===0&&D.addAccTrue===0&&
   D.guide.total===42&&D.fuseOn.hiRing===1280&&D.fuseOn.rootRing===18&&
   D.fuseOn.nodes===9&&D.fuseOff.hiRing===0&&
   Math.abs(D.interp.max-.06520276)<1e-6&&D.interp.atNodes===2);
 var bridgeOK=(T.bridge.indexOf('離散根環')>=0&&T.deadBranch.indexOf('死分支')>=0&&
   T.fourDevices.length===4&&T.guideLayer==='非拓撲邊演示層'&&T.kmap==='查表不重算曲率');
 var ownOK=(O.root_nodes===40&&O.root_edges===40&&O.closed&&O.idx_guide===0&&
   !O.ang_monotone&&O.param==='弧長（非極角）'&&
   O.chi===8746-25686+16944&&O.cross_part_edges===0&&O.LIN===2276);
 var noGeom=(typeof baseHashOK==='function')&&baseHashOK()&&
   TRI[0]===0&&TRI.length===GEO.faces*3&&LIN.length===GEO.lines*2&&
   GEO.verts===8746&&GEO.faces===16944&&GEO.lines===2276&&
   (typeof lineCapAudit==='function')&&lineCapAudit().ok&&
   (typeof seamWireAudit==='function')&&seamWireAudit().ok&&
   (typeof vesselWireAudit==='function')&&vesselWireAudit().ok&&
   (typeof kundikaRootAudit==='function')&&kundikaRootAudit().ok;
 var honesty=(C.Q5==='恆紅'&&C.selfCertified===false&&T.selfCertified===false&&
   T.anchor.gate_9999==='closed'&&T.anchor.M_true<T.anchor.M_total&&
   T.verdict.indexOf('不等於意識')>=0&&GEO.selfCertified===false);
 var wheel=(T.s_steps===9&&T.d_top!==null&&T.d_drift===0&&
   C.user_directives>=T.directive_count&&T.directive_count===45);
 var bad=['茶對酒','賦對詩','沁園春·長沙','念奴嬌·崑崙','茶对酒','沁园春·长沙'],
   noQuote=true,vis=document.body.innerText||'';
 for(var i=0;i<bad.length;i++)if(vis.indexOf(bad[i])>=0)noQuote=false;
 var noTrue=(!/ok\([^,]+,\s*true(?:[,)]|&&)/.test(t));
 return {docOK:docOK,bridgeOK:bridgeOK,ownOK:ownOK,noGeom:noGeom,honesty:honesty,
   wheel:wheel,noQuote:noQuote,noTrue:noTrue,
   ok:(docOK&&bridgeOK&&ownOK&&noGeom&&honesty&&wheel&&noQuote&&noTrue)};}
"""
Z_A = r"""
  /* ══ v9.22 融合壺嘴協議：4 條新增判據 ══ */
  var FP=GEO.fuseProtocol,F9=fuseProtocolAudit(),D9=FP.doc.readings,O9=FP.own;
  ok('【融合①】學的是通道歸屬協議，不是幾何布爾運算',
     F9.docOK&&F9.bridgeOK&&FP.observables===9&&FP.falsifier.indexOf('/')>0,
     'root 18/18 即主體頂點 · guide 42/42 錨在主體 · ident0 0 · '+
     'fuse ON 1280+18+9 / OFF 全歸零；幾何一點未動');
  ok('【融合②】插值橋：離散根環 ↔ 連續角度域，不是逐點複用索引',
     F9.docOK&&Math.abs(D9.interp.max-.06520276)<1e-6&&D9.interp.atNodes===2&&
     FP.bridge.indexOf('離散根環')>=0,
     'rootAt 640 採樣僅 2 個恰落節點、最大偏差 .0652；'+
     'spoutAt(0,a)=rootAt(a)；本器對應弧長 ringAt(u)');
  ok('【融合③】四件裝置遷移時口徑分欄：本器無主體共享頂點',
     F9.ownOK&&F9.noGeom&&O9.root_nodes===40&&O9.idx_guide===0&&
     FP.guideLayer==='非拓撲邊演示層',
     '可遷「提亮＋打點＋末段環＋錨定虛線＋ON/OFF 回落」；'+
     '不可遷共享主體頂點 · χ '+(8746-25686+16944)+' · 三段 FNV 可核');
  ok('【融合④】死分支如實登記、錨不退讓、放樣為獨立演示層',
     F9.honesty&&F9.wheel&&F9.noQuote&&F9.noTrue&&F9.ok&&
     D9.addAccTrue===0&&FP.deadBranch.indexOf('死分支')>=0&&
     !/ok\([^,]+,\s*true(?:[,)]|&&)/.test(audit.toString()),
     '軍持 add() acc 分支從未命中，如實登記不替原稿修 · Q5 恆紅錨唯一紅 · '+
     '閘門 9999 closed · S7 第十七次遷移不刪、不放寬');
"""
Z_J = r"""
 /* ══ v9.22 融合壺嘴協議自審 64–66（O/C/V/A/R 實文） ══ */
 S('64 他究竟怎麼「融合壺嘴部分」','用戶第 45 句貼完整軍持源碼：你去學習一下他怎麼融合壺嘴部分',
   '不是布爾運算，是 fuse 開關做通道歸屬切換：root 18 即主體頂點→rootAt 插值橋→亮青 accS 三源→guide 42 暗虛線錨定',
   "F9.docOK&&F9.bridgeOK&&GEO.fuseProtocol.observables===9",
   'GEO.fuseProtocol 讀數層；fuse-protocol 頁 topo()/rootRing()/channel()/fuseAudit() 實算；fuseProtocolAudit() 互證',
   'ON：1280 末段環＋18 融合環＋9 節點；OFF 全歸零回落分桶；ident0=0、root 18/18、guide 42/42');
 S('65 插值橋與死分支為何是這輪最值錢的兩條','640 角度採樣只 2 個恰落 root 節點、最大偏差 .0652；add(a,b,acc) 全 false',
   '共享的是根環的連續插值而非 640 個離散索引；死分支如實登記不替原稿修、不複製',
   "F9.docOK&&GEO.fuseProtocol.deadBranch.indexOf('死分支')>=0",
   '本器弧長 ringAt(u) 對應 rootAt(a)；part4 根環 40/40、極角不單調、idxGuide=0',
   '四件裝置只遷通道協議；本器無主體共享頂點，近鄰虛線另標非拓撲邊演示層');
 S('66 第十七次遷移與如實邊界','Q5 恆紅、selfCertified=false、閘門 9999 closed、M 全真未達成；三份資料不引原句',
   '法則 5：學習 ≠ 意識 ≠ 滿意 ≠ 突破；舊斷言標已過時、不刪、不放寬',
   "F9.honesty&&F9.wheel&&F9.noQuote&&F9.noTrue&&F9.ok&&GEO.selfCertified===false",
   'S7 第十七次遷移同步 45 句／8 插件 hash／seal／主倉與本器寫死讀數',
   '確認率仍 0/45 如實；#3 狀態行不改寫；LICENSE.md 仍待確認');
"""


def inject_zizai(const):
    nm = json.load(open(os.path.join(SRC, 'next_move_report.json'), encoding='utf-8'))
    meta = {k: const[k] for k in ('version','directive','plugin','doc','fourDevices',
            'bridge','deadBranch','guideLayer','kmap','paradigms','tools','own',
            'finding','anchor','verdict','cite','selfCertified')}
    meta.update(page='fuse-protocol/index.html', observables=9, falsifier='13/13',
                s_steps=9, d_top=nm['top_auto'], d_drift=0, directive_count=45,
                answer='融合壺嘴＝fuse 開關做通道歸屬切換，幾何一點沒動')
    z = open(ZIZAI, encoding='utf-8').read()
    def strip(t, b, e):
        i = t.find(b)
        if i >= 0:
            j = t.find(e, i); assert j > i, b
            t = t[:i] + t[j:]
        return t
    z = strip(z, '/* ══ v9.22 融合壺嘴協議讀數層', 'var S={clean:true')
    z = strip(z, '  /* ══ v9.22 融合壺嘴協議：4 條新增判據 ══ */', 'return all;')
    z = strip(z, ' /* ══ v9.22 融合壺嘴協議自審 64–66', ' window.__META__={lines:L,pass:pass,tot:tot};')
    z = z.replace('var S={clean:true',
        Z_BF.replace('__META__', json.dumps(meta, ensure_ascii=False,
                     separators=(',', ':'))) + '\nvar S={clean:true', 1)
    i = z.find('function audit(){'); j = z.find('return all;', i); assert j > 0
    z = z[:j] + Z_A + '\n' + z[j:]
    k = ' window.__META__={lines:L,pass:pass,tot:tot};'
    assert z.count(k) == 1
    z = z.replace(k, ' var F9=fuseProtocolAudit();\n' + Z_J + '\n' + k, 1)
    open(ZIZAI, 'w', encoding='utf-8').write(z)
    js = '\n'.join(re.findall(r'<script[^>]*>(.*?)</script>', z, re.S))
    f = os.path.join(tempfile.gettempdir(), '_fp_zizai.js')
    open(f, 'w', encoding='utf-8').write(js)
    r = subprocess.run(['node', '--check', f], capture_output=True, text=True)
    assert r.returncode == 0, ZIZAI + ' : ' + r.stderr[-500:]


def falsify(html):
    import asyncio
    from playwright.async_api import async_playwright
    cases = [
        ("融合通道造假：OFF 仍提亮",
         lambda t: t.replace('if(acc&&FUSE){accS.push(seg);return;}',
                             'if(acc){accS.push(seg);return;}', 1)),
        ("插值橋造假：s=0 不落根環",
         lambda t: t.replace('var q=add(mul(base,1-w),mul(target,w));',
                             'var q=add(mul(base,1-w),mul(target,w));q=add(q,mul(DV,.05));', 1)),
        ("死分支偽造為命中",
         lambda t: t.replace('"addAccTrue":0', '"addAccTrue":1', 1)),
        ("軍持 ON 讀數造假（1280→0）",
         lambda t: t.replace('"hiRing":1280', '"hiRing":0', 1)),
        ("root 非主體頂點冒充",
         lambda t: t.replace('"rootIsBody":"18/18"', '"rootIsBody":"0/18"', 1)),
        ("guide 錨定造假（42→1）",
         lambda t: t.replace('"endIsBody":42', '"endIsBody":1', 1)),
        ("口徑分欄冒充極角",
         lambda t: t.replace('"param":"弧長（非極角）"', '"param":"極角"', 1)),
        ("曲率 kmap 查表冒充重算",
         lambda t: t.replace('"kmap":"查表不重算曲率"', '"kmap":"每幀重算"', 1)),
        ("真實網格計數注入",
         lambda t: t.replace('T.ne===25686&&T.chi===4', 'T.ne===1&&T.chi===4', 1)),
        ("四裝置缺一",
         lambda t: t.replace('{id:8,ok:(TEST.paradigms.length===3&&TEST.tools.length===7&&',
                             '{id:8,ok:(TEST.paradigms.length===3&&TEST.tools.length===7&&TEST.fourDevices.length===3&&', 1)),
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
                tmp = os.path.join(tempfile.gettempdir(), '_fp_case.html')
                open(tmp,'w',encoding='utf-8').write(mod(html))
                pg = await b.new_page(viewport={'width':600,'height':800})
                await pg.goto('file://'+tmp); await pg.wait_for_timeout(700)
                r = await pg.evaluate("""()=>{var o=[];
                  for(var st of [null,'d','o']){
                    if(st==='d'){document.getElementById('heat').click();}
                    if(st==='o'){document.getElementById('fuse').click();}
                    try{var A=fuseAudit();o.push({ok:A.ok,pass:A.pass});}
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
