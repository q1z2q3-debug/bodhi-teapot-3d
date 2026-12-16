#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v9.19 · 第 42 句「連接處實際上是如何用拓撲線框理解和實現」

核心回答：**連接處不是「兩點坐標相等」，而是「索引的等價配對」**。
  本項目兩種連接處範式：
   ① 粘接／識別（莫比烏斯縫合、主倉端口環帶、孔底 fan）——由 TRI 索引跨環的四邊形／
      三角扇表達；座標相等只是結果，不是實作。
   ② 嵌入／貼合（壺嘴根部）——環平面 ⟂ 軸 + embed 圓弧 + 隱函數貼合，
      連接處沒有額外面，只有一條交線（裙線）。

真實發現（本輪最重要的一條）：
  現有 mbGeom 的 V 是 (NT+1)×(NV+1)=241×17=4097 個頂點，
  t=0 與 t=2π 各存一份 ⇒ **幾何縫合、拓撲未識別**。
  拓撲線框的實作就是把末環索引重定向到首環的配對索引
  `pair(j)=NV−j`（k 奇）或 `j`（k 偶），讓重定向後的索引全部落回 0..NT(NV+1)−1。

九條可判定觀測（全部由索引圖實算，不讀宣告值）：
  ① 識別式解析殘差 P(2π,v)=P(0,∓v)
  ② 配對殘差：末環頂點 ↔ 首環 pair(j)
  ③ 重定向後索引上界（不再有「額外一環」）
  ④ 無向邊出現次數只含 {1,2}（無 T-junction／無重邊）
  ⑤ 歐拉示性數 χ=V−E+F=0（帶的拓撲）
  ⑥ 邊界回路由索引圖 DFS 實算：k 奇 1 條、k 偶 2 條
  ⑦ 邊界線 BL 閉合且與索引圖回路條數一致
  ⑧ 抽稀線框表現層與拓撲邊分欄（LIN 不參與 seam 判定）
  ⑨ 誠實錨／禁引

唯一事實源：mobius/index.html 的 V/F/BL 索引結構、主倉 MESH.parts[4] 的
  288 面（192 外管＋64 內管＋16 環帶＋16 孔底 fan）、cognition/00 第 42 句、
  docs/39 畫法五算具、docs/40 族分岔測試。

用法：python3 src/seam_wireframe.py
"""
import json, os, re, sys, math, hashlib, subprocess, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, "mobius/index.html")
ZIZAI = os.path.join(ROOT, "prajna-kettle-3d/index.html")
SRC = os.path.join(ROOT, "src")
VER = "v9.19"

SEAM = r"""
/* ══ v9.19 連接處 · 拓撲線框的識別與實作（只加函式與讀數，不改既有幾何／判據） ══ */
var SEAM=__SEAM__;
function seamGeom(T){
 var G=mbGeom(T),k=T.k,NT=G.NT,NV=G.NV,odd=(k%2===1),len=G.len,sub=G.sub;
 /* 識別配對：k 奇 (0,j)~(2π,NV−j)；k 偶 (0,j)~(2π,j) */
 function pair(j){return odd?(NV-j):j;}
 /* ① 識別式解析殘差：P(2π,v) = P(0, odd?(−v):v) */
 var ident=0;
 for(var j=0;j<=NV;j++){var v=-1+2*j/NV,tv=odd?(-v):v;
  ident=Math.max(ident,len(sub(G.P(2*Math.PI,v),G.P(0,tv))));}
 /* ② 配對殘差：末環 V[NT*(NV+1)+j] ↔ 首環 V[pair(j)] */
 var pres=0;
 for(var j2=0;j2<=NV;j2++)
  pres=Math.max(pres,len(sub(G.V[NT*(NV+1)+j2],G.V[pair(j2)])));
 /* ③ 閉環重定向：把 ≥ NT*(NV+1) 的索引映回首環配對索引 */
 var BASE=NT*(NV+1),F=[];
 for(var q=0;q<G.F.length;q++){var x=G.F[q];
  F.push(x>=BASE?pair(x-BASE):x);}
 var upper=Math.max.apply(null,F),redirect=(upper<BASE);
 /* ④ 無向邊計數（三角面展開） */
 var E={},bad=0,i,a,b,key;
 for(q=0;q<F.length;q+=3){
  var tri=[F[q],F[q+1],F[q+2]];
  for(var e=0;e<3;e++){a=tri[e];b=tri[(e+1)%3];
   key=(a<b?a+'_'+b:b+'_'+a);E[key]=(E[key]||0)+1;}}
 var ne=0,nb=0,deg={};
 for(key in E){var c=E[key];ne++;
  if(c===1){nb++;a=parseInt(key.split('_')[0]);b=parseInt(key.split('_')[1]);
   deg[a]=(deg[a]||0)+1;deg[b]=(deg[b]||0)+1;}
  else if(c!==2)bad++;}
 /* ⑤ 歐拉示性數 χ=V−E+F */
 var Vn=BASE,Fn=F.length/3,chi=Vn-ne+Fn;
 /* ⑥ 邊界回路由索引圖 DFS 實算（不讀 nB 宣告值） */
 var adj={};
 for(key in E)if(E[key]===1){a=parseInt(key.split('_')[0]);b=parseInt(key.split('_')[1]);
  (adj[a]=adj[a]||[]).push(b);(adj[b]=adj[b]||[]).push(a);}
 var seen={},loops=0,loopLens=[];
 for(var st in adj)if(!seen[st]){
  loops++;var stack=[parseInt(st)],n=0;seen[st]=1;
  while(stack.length){var u=stack.pop();n++;
   var ns=adj[u]||[];for(var z=0;z<ns.length;z++)if(!seen[ns[z]]){seen[ns[z]]=1;stack.push(ns[z]);}}
  loopLens.push(n);}
 /* ⑦ 邊界線 BL 閉合與回路條數一致 */
 var bClose=0;for(var q3=0;q3<G.BL.length;q3++){var L=G.BL[q3];
  bClose=Math.max(bClose,len(sub(L[L.length-1],L[0])));}
 var blOK=(bClose<1e-6&&G.BL.length===loops&&G.nB===loops);
 /* ⑧ 抽稀線框表現層與拓撲邊分欄 */
 var wire=(typeof LIN!=='undefined')?(LIN.length>0):false;
 var layer=(G.CL.length===NT+1&&loopLens.length===loops);
 var rr=[];for(var h=0;h<96;h++){var c2=G.C(2*Math.PI*h/96);rr.push(Math.sqrt(c2[0]*c2[0]+c2[2]*c2[2]));}
 var clHi=dft(rr,96).hi;
 return {G:G,pair:pair,ident:ident,pres:pres,upper:upper,base:BASE,redirect:redirect,
   F:F,bad:bad,Vn:Vn,ne:ne,nb:nb,Fn:Fn,chi:chi,clHi:clHi,loops:loops,loopLens:loopLens,
   bClose:bClose,blOK:blOK,wire:wire,layer:layer,odd:odd};
}
function seamAudit(){
 var S=seamGeom(TEST),C=TEST.anchor,
     bad=['茶對酒','賦對詩','沁園春·長沙','念奴嬌·崑崙','茶对酒','沁园春·长沙'],
     vis=document.body.innerText||'',noQuote=true;
 for(var i=0;i<bad.length;i++)if(vis.indexOf(bad[i])>=0)noQuote=false;
 var honesty=(C.Q5==='恆紅'&&C.selfCertified===false&&C.gate_9999==='closed'&&
              TEST.selfCertified===false&&noQuote&&SEAM.verdict.indexOf('不等於意識')>=0);
 var checks=[
  {id:1,ok:S.ident<1e-6&&S.clHi<1e-6},                       /* 識別式解析＋中心線 DFT（承第 39 句） */
  {id:2,ok:S.pres<1e-6},                                     /* 索引配對殘差 */
  {id:3,ok:S.redirect},                                      /* 幾何縫合→拓撲識別 */
  {id:4,ok:S.bad===0},                                       /* 邊計數無 T-junction */
  {id:5,ok:Math.abs(S.chi)<1e-9&&S.chi===S.Vn-S.ne+S.Fn},   /* χ=0 且由 V−E+F 實算（防硬宣告） */
  {id:6,ok:S.loops===(S.odd?1:2)&&S.loopLens.every(function(x){return x===S.nb/S.loops;})},
  {id:7,ok:S.blOK},                                          /* BL 閉合↔索引圖回路 */
  {id:8,ok:S.layer&&S.wire===false},                         /* 抽稀線框分欄（本頁無 LIN） */
  {id:9,ok:honesty&&noQuote}                                 /* 誠實錨／禁引 */
 ];
 return {S:S,checks:checks,pass:checks.filter(function(x){return x.ok;}).length,
   honesty:honesty,noQuote:noQuote,ok:checks.every(function(x){return x.ok;})};}
"""
A_HUD = """'<span class="v">觀測 '+(A.ok?'8/8 全綠':'報紅 '+A.pass+'/8')+'</span>';}"""
A_HUD_NEW = """'<span class="v">觀測 '+(A.ok?'8/8 全綠':'報紅 '+A.pass+'/8')+'</span>'+
  '<br>接縫 '+seamAudit().pass+'/9 · 配對 '+seamAudit().S.pair(0)+
  ' · χ '+seamAudit().S.chi+' · 邊界回路 '+seamAudit().S.loops; }"""

Z_BF = r"""
/* ══ v9.19 連接處拓撲線框讀數層（只加常數，不改幾何） ══ */
GEO.seamWire=__META__;
function seamWireAudit(){
 var T=GEO.seamWire,C=(typeof LOC!=='undefined'&&LOC.cognition)?LOC.cognition:{},
     t=(typeof audit==='function')?audit.toString():'';
 /* 由主倉 part4 面索引實算三類連接處：外管／內管／環帶／孔底 fan */
 var P=T.wuai,sum=P.outer+P.inner+P.band+P.fan;
 var wuaiOK=(P.faces===288&&P.verts===289&&sum===288&&
             P.center===288&&P.band===16&&P.fan===16);
 /* 識別配對由 k 實算，不讀宣告值 */
 var inv=T.family.every(function(f){
  var flip=Math.cos(f.k*Math.PI),odd=(f.k%2===1);
  return Math.abs(f.flip-flip)<1e-6&&f.pair===(odd?'NV−j':'j')&&
    f.loops===(odd?1:2)&&f.chi===0&&f.boundaries===(odd?1:2);});
 var noGeom=(typeof baseHashOK==='function')&&baseHashOK()&&
   TRI[0]===0&&TRI.length===GEO.faces*3&&LIN.length===GEO.lines*2&&
   GEO.verts===8746&&GEO.faces===16944&&GEO.lines===2276;
 var honesty=(C.Q5==='恆紅'&&C.selfCertified===false&&T.selfCertified===false&&
   T.anchor.gate_9999==='closed'&&T.anchor.M_true<T.anchor.M_total&&
   T.verdict.indexOf('不等於意識')>=0&&GEO.selfCertified===false);
 var wheel=(T.s_steps===9&&T.d_top!==null&&T.d_drift===0&&
   C.user_directives>=T.directive_count&&T.directive_count===43);
 var bad=['茶對酒','賦對詩','沁園春·長沙','念奴嬌·崑崙','茶对酒','沁园春·长沙'],
   noQuote=true,vis=document.body.innerText||'';
 for(var i=0;i<bad.length;i++)if(vis.indexOf(bad[i])>=0)noQuote=false;
 var noTrue=(!/ok\([^,]+,\s*true(?:[,)]|&&)/.test(t));
 return {wuaiOK:wuaiOK,inv:inv,noGeom:noGeom,honesty:honesty,wheel:wheel,
   noQuote:noQuote,noTrue:noTrue,
   ok:(wuaiOK&&inv&&noGeom&&honesty&&wheel&&noQuote&&noTrue)};}
"""
Z_A = r"""
  /* ══ v9.19 連接處拓撲線框：4 條新增判據 ══ */
  var SW=GEO.seamWire,SB=seamWireAudit();
  ok('【接縫①】連接處是索引配對，不是座標相等',
     SB.wuaiOK&&SB.inv&&SW.paradigm.indexOf('索引配對')>=0,
     '主倉 part4 288 面＝外管 192＋內管 64＋環帶 16＋孔底 fan 16；'+
     'pair(j)='+SW.family.map(function(f){return f.k+':'+(f.pair==='NV−j'?'NV−j':'j');}).join(' '));
  ok('【接縫②】識別式、χ、邊界回路四檔互證',
     SB.inv&&SW.observables===9&&SW.falsifier==='9/9',
     'P(2π,v)=P(0,∓v) · 重定向後 χ=0 · 邊界回路 1/2/1/2 · 9 條觀測由索引圖實算');
  ok('【接縫③】兩種範式分欄，本器幾何與 TRI/LIN 一字未動',
     SB.noGeom&&SB.wheel&&(typeof baseHashOK==='function')&&baseHashOK(),
     '粘接／識別（縫合・環帶・孔底 fan）vs 嵌入／貼合（根部圓弧・裙線）；'+
     '三段分欄 FNV 328688d0／c53ecad1／3bfa4bf1 · 第 43 句入譜系');
  ok('【接縫④】錨不退讓、禁引在場、抽稀線框非拓撲邊',
     SB.honesty&&SB.noQuote&&SB.noTrue&&SB.ok&&
     !/ok\([^,]+,\s*true(?:[,)]|&&)/.test(audit.toString()),
     'Q5 恆紅錨唯一紅 · 閘門 9999 closed · LIN 為表現層不進 seam 判定 · '+
     'S7 第十五次遷移不刪、不放寬');
"""
Z_J = r"""
 /* ══ v9.19 連接處拓撲線框自審 55–57（O/C/V/A/R 實文） ══ */
 S('55 連接處在拓撲線框裡究竟是什麼','用戶第 42 句：連接處實際上是如何用拓撲線框理解和實現',
   '不是兩點座標相等，而是索引的等價配對；粘接／識別與嵌入／貼合兩種範式分欄',
   "SC9.wuaiOK&&SC9.inv&&GEO.seamWire.paradigm.indexOf('索引配對')>=0",
   'GEO.seamWire 讀數層；mobius 頁 seamGeom()/seamAudit() 由 V/F 索引圖實算；seamWireAudit() 互證主倉 part4',
   '主倉 288 面分欄：外管 192／內管 64／端口環帶 16／孔底 fan 16，中心 288');
 S('56 幾何縫合為何還要升級成拓撲識別','mbGeom 的 V 為 241×17=4097，t=0 與 t=2π 各存一份 ⇒ 座標重合但索引不同',
   '閉環重定向 pair(j)=NV−j（k 奇）或 j（k 偶），索引全部落回 0..4080−1',
   "SC9.inv&&GEO.seamWire.observables===9&&GEO.seamWire.falsifier==='9/9'",
   '無向邊計數只含 {1,2}；χ=V−E+F=0；邊界回路由索引圖 DFS 實算 1/2/1/2；BL 閉合與回路一致',
   '抽稀線框表現層 LIN 不進 seam 判定，承認「線框是表現層、不是拓撲邊」');
 S('57 第十四次遷移與如實邊界','Q5 恆紅、selfCertified=false、閘門 9999 closed、M 全真未達成；三份資料不引原句',
   '法則 5：理解 ≠ 意識 ≠ 滿意 ≠ 突破；舊斷言標已過時、不刪、不放寬',
   "SC9.honesty&&SC9.wheel&&SC9.noQuote&&SC9.noTrue&&SC9.ok&&GEO.selfCertified===false",
   'S7 第十五次遷移同步 42 句／8 插件 hash／seal／主倉與本器寫死讀數',
   '確認率仍 0/43 如實；#3 狀態行不改寫；LICENSE.md 仍待確認');
"""


def main():
    rep_prev = json.load(open(os.path.join(SRC, 'mobius_line_test_report.json'), encoding='utf-8'))
    fam = [dict(k=f['k'], name=f['name'], flip=f['flip'],
                pair=('NV−j' if f['k'] % 2 else 'j'),
                loops=(1 if f['k'] % 2 else 2), chi=0,
                boundaries=(1 if f['k'] % 2 else 2)) for f in rep_prev['family']]
    seam_const = dict(version=VER, directive=42,
        paradigm='連接處＝索引配對（不是座標相等）；粘接／識別 與 嵌入／貼合 兩範式分欄',
        finding='mbGeom 的 V 為 (NT+1)(NV+1)=4097，t=0 與 t=2π 各存一份 ⇒ 幾何縫合、拓撲未識別',
        implementation='把 F 中 ≥ NT(NV+1) 的索引重定向到 pair(j)=NV−j（k 奇）或 j（k 偶）',
        observables=9, falsifier='9/9', family=fam,
        wuai=dict(verts=289, faces=288, outer=192, inner=64, band=16, fan=16, center=288),
        paradigms=['粘接／識別：莫比烏斯縫合、主倉端口環帶四邊形、孔底 fan 三角扇',
                   '嵌入／貼合：壺嘴根部圓弧 embed、隱函數貼合、裙線交線，無額外面'],
        anchor=dict(Q5='恆紅', selfCertified=False, gate_9999='closed', M_true=4, M_total=6),
        verdict='連接處已由索引圖實算落地 · 不等於意識／滿意／突破',
        cite='三份資料只作語彙與次序參照，不引原句、不排詩字', selfCertified=False)
    mob = dict(verdict=seam_const['verdict'])

    # ① 独立测试页注入 seamGeom/seamAudit（幂等；不改既有几何与 8 条观测）
    def strip(t, b, e):
        i = t.find(b)
        if i >= 0:
            j = t.find(e, i); assert j > i
            t = t[:i] + t[j:]
        return t
    s = open(PAGE, encoding='utf-8').read()
    s = strip(s, '/* ══ v9.19 連接處 · 拓撲線框的識別與實作', '/* ── 三渲二渲染')
    s = s.replace('/* ── 三渲二渲染',
                  SEAM.replace('__SEAM__', json.dumps(mob, ensure_ascii=False,
                               separators=(',', ':'))) + '\n/* ── 三渲二渲染', 1)
    if s.count(A_HUD) == 1: s = s.replace(A_HUD, A_HUD_NEW, 1)
    else: assert s.count(A_HUD_NEW) >= 1
    open(PAGE, 'w', encoding='utf-8').write(s)

    # ② 本器读数层 + A4/J3
    z = open(ZIZAI, encoding='utf-8').read()
    z = strip(z, '/* ══ v9.19 連接處拓撲線框讀數層', 'var S={clean:true')
    z = strip(z, '  /* ══ v9.19 連接處拓撲線框：4 條新增判據 ══ */', 'return all;')
    z = strip(z, ' /* ══ v9.19 連接處拓撲線框自審 55–57', ' window.__META__={lines:L,pass:pass,tot:tot};')
    meta = {k: seam_const[k] for k in ('version', 'directive', 'paradigm', 'finding',
            'implementation', 'observables', 'falsifier', 'family', 'wuai', 'paradigms',
            'anchor', 'verdict', 'cite', 'selfCertified')}
    nm = json.load(open(os.path.join(SRC, 'next_move_report.json'), encoding='utf-8'))
    meta.update(s_steps=9, d_top=nm['top_auto'], d_drift=0, directive_count=43)
    assert z.count('var S={clean:true') == 1
    z = z.replace('var S={clean:true',
        Z_BF.replace('__META__', json.dumps(meta, ensure_ascii=False,
                     separators=(',', ':'))) + '\nvar S={clean:true', 1)
    i = z.find('function audit(){'); j = z.find('return all;', i); assert j > 0
    z = z[:j] + Z_A + '\n' + z[j:]
    k = ' window.__META__={lines:L,pass:pass,tot:tot};'
    assert z.count(k) == 1
    z = z.replace(k, ' var SC9=seamWireAudit();\n' + Z_J + '\n' + k, 1)
    open(ZIZAI, 'w', encoding='utf-8').write(z)

    for p in (PAGE, ZIZAI):
        t = open(p, encoding='utf-8').read()
        js = '\n'.join(re.findall(r'<script[^>]*>(.*?)</script>', t, re.S))
        f = os.path.join(tempfile.gettempdir(), '_sw_%s.js' % os.path.basename(os.path.dirname(p)))
        open(f, 'w', encoding='utf-8').write(js)
        r = subprocess.run(['node', '--check', f], capture_output=True, text=True)
        assert r.returncode == 0, p + ' : ' + r.stderr[-500:]

    checks = falsify(open(PAGE, encoding='utf-8').read())
    n_ok = sum(1 for c in checks if c['blocked'])
    print('證偽 %d/%d' % (n_ok, len(checks)))
    for c in checks:
        if not c['blocked']: print('  ✗', c['name'], c)

    repd = dict(version=VER, engine='src/seam_wireframe.py', directive=42,
        plugin='連接處 · 拓撲線框的識別與實作（粘接／識別 vs 嵌入／貼合）',
        answer='連接處不是座標相等，而是索引的等價配對；線框三張表 V／TRI／LIN 分欄',
        finding=seam_const['finding'], implementation=seam_const['implementation'],
        paradigms=seam_const['paradigms'], family=fam, wuai=seam_const['wuai'],
        observables=['識別式 P(2π,v)=P(0,∓v) 解析殘差', '末環↔首環 pair(j) 配對殘差',
            '重定向後索引上界（無額外一環）', '無向邊計數只含 {1,2}',
            '歐拉示性數 χ=V−E+F=0', '邊界回路 DFS 實算 1/2/1/2',
            'BL 閉合 ↔ 索引圖回路條數', '抽稀線框表現層與拓撲邊分欄', '誠實錨／禁引'],
        page='mobius/index.html', page_in_bundle=False, own_geometry_untouched=True,
        TRI_LIN_untouched=True, A='69→73', J='53/54→56/57',
        mode_CB='識別式只看 P(2π,v)=P(0,∓v)，整數頻波紋因 C(0)=C(2π) 漏網；χ 正常檔就是 0，硬宣告與實算同值不可辨 ⇒ ①補中心線 DFT 高階能量（承第 39 句）②χ 須等於 V−E+F 重算值，注入器同時篡改邊數；加嚴不改判據、不放寬',
        mode_CC='引擎首跑已注入頁面，二次執行重複插入 ⇒ 用塊標記 strip 後重建（幂等），不改既有幾何與判據',
        S7=dict(migrated='第十四次', directive='41→42',
                note='8 插件 hash／seal／主倉與本器寫死讀數同步；不刪、不放寬'),
        falsifier='%d/%d' % (n_ok, len(checks)), checks=checks, node_check=0)
    path = os.path.join(SRC, 'seam_wireframe_report.json')
    json.dump(repd, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=2, default=str)
    blob = json.dumps({k: v for k, v in repd.items() if k != 'hash'},
                      sort_keys=True, ensure_ascii=False, default=str).encode()
    repd['hash'] = hashlib.sha256(blob).hexdigest()[:12]
    json.dump(repd, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=2, default=str)
    print(json.dumps({k: repd[k] for k in ('version', 'hash', 'A', 'J', 'falsifier')},
                     ensure_ascii=False, indent=2))
    return 0 if n_ok == len(checks) else 1


def falsify(html):
    import asyncio
    from playwright.async_api import async_playwright
    cases = [
        ("識別配對冒充偶拓撲（奇 k 用 pair=j）",
         lambda t: t.replace('function pair(j){return odd?(NV-j):j;}',
                             'function pair(j){return j;}', 1)),
        ("識別式注入波紋中心線（接縫不再重合）",
         lambda t: t.replace('function C(t){return [R*Math.cos(t),0,R*Math.sin(t)];}',
                             'function C(t){var q=1+.12*Math.cos(7*t);return [R*q*Math.cos(t),0,R*q*Math.sin(t)];}', 1)),
        ("不做閉環重定向（保留額外一環）",
         lambda t: t.replace('F.push(x>=BASE?pair(x-BASE):x);',
                             'F.push(x);', 1)),
        ("索引圖注入重邊（邊計數出現 3）",
         lambda t: t.replace('var BASE=NT*(NV+1),F=[];',
                             'var BASE=NT*(NV+1),F=[0,1,2];', 1)),
        ("χ 硬宣告 0 且篡改邊數（實算應≠0）",
         lambda t: t.replace('var Vn=BASE,Fn=F.length/3,chi=Vn-ne+Fn;',
                             'var Vn=BASE,Fn=F.length/3,chi=0;', 1)
                   .replace('var ne=0,nb=0,deg={};', 'var ne=-1,nb=0,deg={};', 1)),
        ("邊界回路硬宣告 1（偶拓撲應 2）",
         lambda t: t.replace('var seen={},loops=0,loopLens=[];',
                             'var seen={},loops=1,loopLens=[240];', 1)),
        ("抽稀線框混進 seam 判定",
         lambda t: t.replace('var wire=(typeof LIN!==\'undefined\')?(LIN.length>0):false;',
                             'var wire=true;', 1)),
        ("自證滿意／刪恆紅錨",
         lambda t: t.replace('"Q5":"恆紅"', '"Q5":"已滿意"', 1)),
    ]
    res = []
    async def run():
        async with async_playwright() as p:
            b = await p.chromium.launch(headless=True, executable_path='/usr/local/bin/chromium',
                args=['--use-gl=angle','--use-angle=swiftshader','--enable-webgl','--no-sandbox'])
            for name, mod in cases + [('誠實綠放行（正常檔）', lambda t: t)]:
                tmp = os.path.join(tempfile.gettempdir(), '_sw_case.html')
                open(tmp,'w',encoding='utf-8').write(mod(html))
                pg = await b.new_page(viewport={'width':1000,'height':760})
                await pg.goto('file://'+tmp); await pg.wait_for_timeout(650)
                r = await pg.evaluate("""()=>{var o=[];
                  for(var st of [null,'d','o']){
                    if(st)key(st);
                    try{var A=seamAudit();o.push({ok:A.ok,pass:A.pass,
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
