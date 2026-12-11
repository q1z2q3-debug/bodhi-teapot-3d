# -*- coding: utf-8 -*-
"""v6.5 → v6.6「嘴-身曲面貼合 · 連接點升級 + GitHub 化」

用戶原話：「壺嘴和壺身的連接點也要升級一下再安排github」

角色：**曲面求交工程師 / 陶瓷附件結構工程師**。
實測診斷（v6.5）：根部環 16 個頂點 **全部埋在壺身內部**，最大內陷 0.2387；
也就是嘴是「從球裡硬鑽出來」的，前 3 環根本看不見，只剩一條硬交線。
原稿放大圖（430~610 / 230~370）顯示：連接處是一條從肩 (470,275)
滑到腹 (520,360) 的**連續斜弧**，還有一條淺灰內緣線（貼合裙），
嘴上網格與壺身網格在交線處方向連續 —— 不是插管，是「長出來」。

本輪：
  ① 根部 3 環逐頂點徑向投影到壺身旋轉曲面 r_body(y)，形成貼合裙；
  ② 連接點從 1 個（S0 管中心）升級為 3 個讀數（上緣 / 下緣 / 端口外緣）；
  ③ `I` 連接點剖析態；`J` ⑨ 貼合度從 MESH 頂點實算；`A` 48/48；
  ④ 組一個可直推的獨立 GitHub 倉庫（README/LICENSE/CI/docs/src/demos…）。
"""
import os, json

BASE = '生成_连接处定位版.py'
OUT  = '生成_曲面贴合与GitHub版.py'
src = open(BASE, encoding='utf-8').read()
assert 'LOC_ANCHOR' in src and 'JOINT_SKIRT' not in src

K = 1.7600 / 335.0
YB, YC = 500.0, 0.82
def u(px_y): return round((YB - px_y) * K, 4)
def ux(px_x, x0): return round((px_x - x0) * K, 4)
def cy(v): return round(v - YC, 4)

# 原稿連接區逐格讀數（放大圖 loc_嘴身连接区放大.png）
JOINT = [
 dict(id='S0a', name='嘴根·上緣（肩切點）', view='正視放大 470,275', px=[470,275],
      world=[ux(470,350), cy(u(275)), 0.0], surf=[0.631, cy(u(275))], old=None,
      note='原稿：嘴上邊界與壺肩輪廓在此相切接續，不是圓環套在球上'),
 dict(id='S0b', name='嘴根·下緣（腹滑點）', view='正視放大 520,360', px=[520,360],
      world=[ux(520,350), cy(u(360)), 0.0], surf=[0.894, cy(u(360))], old=None,
      note='原稿：下邊界沿壺身曲面滑到腹部，形成斜弧交線；內側另有一條淺灰貼合裙線'),
 dict(id='S0c', name='嘴·端口外緣', view='正視放大 578,270', px=[578,270],
      world=[ux(578,350), cy(u(270)), 0.0], surf=None, old=[1.298, cy(1.213)],
      note='端口中心 1.298；外緣含壁厚，仍是雙層壁'),
]

def P(o, x, tag=''):
    global src
    assert o in src, 'PY MISS ' + (tag or o[:130])
    src = src.replace(o, x, 1)

# ═══════════════════ ① Python：曲面貼合裙 ═══════════════════
P("""    # 外環
    for j in range(NRING):
        t = j / (NRING - 1); p = cp[j]; rad = radf(t)
        n = 2.0 if mode == 'arc' else 2.0 + 2.6 * max(0.0, (t - 0.45) / 0.55)
        for s in range(SSEG):
            a = 2 * math.pi * s / SSEG; ca, sa = math.cos(a), math.sin(a)
            cut = 0.018 * ca * (1 if j == NRING - 1 else 0)
            P.add(pt(p, rad, n, ca, sa, cut))""",
"""    # ── v6.6 嘴-身曲面貼合裙 ──
    # r_body(y)：壺身旋轉曲面，由逐行實測 PROFILE 線性插值（與 JS 端 LOC.profile 同源）
    def r_body(y):
        yy = max(0.0, min(PROFILE[-1][0], y))
        for i in range(len(PROFILE) - 1):
            y0, r0 = PROFILE[i]; y1, r1 = PROFILE[i + 1]
            if y0 <= yy <= y1:
                return r0 + (r1 - r0) * (yy - y0) / (y1 - y0)
        return PROFILE[-1][1]
    SKIRT_EPS = [0.010, 0.024, 0.045]   # 三環逐層外移：貼壺身 → 過渡 → 接管壁
    # 外環
    for j in range(NRING):
        t = j / (NRING - 1); p = cp[j]; rad = radf(t)
        n = 2.0 if mode == 'arc' else 2.0 + 2.6 * max(0.0, (t - 0.45) / 0.55)
        for s in range(SSEG):
            a = 2 * math.pi * s / SSEG; ca, sa = math.cos(a), math.sin(a)
            cut = 0.018 * ca * (1 if j == NRING - 1 else 0)
            q = pt(p, rad, n, ca, sa, cut)
            if j < 3:
                R = math.hypot(q[0], q[2])
                target = r_body(q[1]) + SKIRT_EPS[j]
                if R > 1e-6 and R < target:
                    k = target / R
                    q[0] *= k; q[2] *= k
            P.add(q)""")

# 聲明值
P("ATTACH_WALL = ATTACH_DECL   # 標記用",
  "ATTACH_WALL = ATTACH_DECL   # 標記用\nJOINT_SKIRT = " +
  repr({'eps':[0.010,0.024,0.045],'rings':3,'inside_max_v64':0.2387,'joint':JOINT}))

# LOC_ANCHOR 注入 joint（字面量已求值，需在 LOC_DICT 构造后追加）
# joint 三處讀數直接序列化追加到 LOC_ANCHOR 字面量行尾（基礎生成器無 JOINT 變數）
_a = src.index('LOC_ANCHOR = ')
_e = src.index('\n', _a)
src = src[:_e] + "; LOC_ANCHOR['joint'] = " + repr(JOINT) + src[_e:]

# ═══════════════════ ② HTML / JS ═══════════════════
i0 = src.index("HTML = r'''") + len("HTML = r'''")
i1 = src.index("'''\n\nHTML = ", i0)
h = src[i0:i1]

def R(o, x, tag='', all_=False):
    global h
    assert o in h, 'HTML MISS ' + (tag or o[:140])
    h = h.replace(o, x) if all_ else h.replace(o, x, 1)

# JS 端 r_body 与贴合度实算
R("var LOC = __LOC__;",
r'''var LOC = __LOC__;
function rBody(y){var p=LOC.profile,yy=Math.max(0,Math.min(p[p.length-1][0],y));
 for(var i=0;i<p.length-1;i++){if(yy>=p[i][0]&&yy<=p[i+1][0]){
  var t=(yy-p[i][0])/(p[i+1][0]-p[i][0]);return p[i][1]+(p[i+1][1]-p[i][1])*t;}}
 return p[p.length-1][1];}
function skirtDeviation(){ /* ⑨ 從 MESH 頂點實算：前 3 環到壺身曲面的最大偏差 */
 var v=MESH.parts[4].v,mx=0,eps=[0.010,0.024,0.045];
 for(var j=0;j<3;j++)for(var s=0;s<16;s++){
  var i=(j*16+s)*3,R=Math.hypot(v[i],v[i+2]),d=R-rBody(v[i+1]+LOC.YC)-eps[j];
  mx=Math.max(mx,Math.abs(d));}
 return mx;}''')

# H 定位层：I 態只顯示連接帶 3 點，H 態顯示全部
R(" LOC.points.forEach(function(q){",
  " var _pts=(S.joint&&!S.loc)?(LOC.joint||[]):LOC.points.concat(LOC.joint||[]);\n"
  " _pts.forEach(function(q){")

# I 连接点剖析态
R(" ['H 连接点',function(){S.loc=!S.loc;if(S.loc){S.view=1;S.tri=false;setClean(true);}else{reveal();}}]\n];",
  " ['H 连接点',function(){S.loc=!S.loc;if(S.loc){S.view=1;S.tri=false;setClean(true);}else{reveal();}}],\n"
  " ['I 连接剖析',function(){S.joint=!S.joint;if(S.joint){S.view=1;S.tri=false;S.ghost=true;"
  "S.dist=Math.min(S.dist,3.6);setClean(true);}else{S.ghost=false;S.dist=D0;reveal();}}]\n];")
R(" flip:0,vshift:0,hideSide:true,sparse:false,ghost:false,loc:false,metal:false,metalog:[]};",
  " flip:0,vshift:0,hideSide:true,sparse:false,ghost:false,loc:false,joint:false,metal:false,metalog:[]};")
R("(i===24&&S.ghost)||(i===25&&S.loc);",
  "(i===24&&S.ghost)||(i===25&&S.loc)||(i===26&&S.joint);")
R(" else if(k==='h'){S.loc=!S.loc;if(S.loc){S.view=1;S.tri=false;setClean(true);}else{reveal();}}",
  " else if(k==='h'){S.loc=!S.loc;if(S.loc){S.view=1;S.tri=false;setClean(true);}else{reveal();}}\n"
  " else if(k==='i'){S.joint=!S.joint;if(S.joint){S.view=1;S.tri=false;S.ghost=true;"
  "S.dist=Math.min(S.dist,3.6);setClean(true);}else{S.ghost=false;S.dist=D0;reveal();}}")

# I 态 DOM 说明卡
R(" if(!S.loc||!window.__LASTMVP__){box.style.display='none';box.innerHTML='';return;}",
  " if(!S.loc&&!S.joint||!window.__LASTMVP__){box.style.display='none';box.innerHTML='';return;}")
R("'<div class=\"hd\"><b>連接處定位 · H</b><br>'+",
  "'<div class=\"hd\">'+(S.joint&&!S.loc?'<b>連接剖析 · I</b><br>':'<b>連接處定位 · H</b><br>')+")
R("   '紅點＝本次歸位點；<code>Q</code> 看完整定位表</div>';",
  "   '紅點＝本次歸位點；<code>Q</code> 看完整定位表'+\n"
  "   (S.joint?'<br><b style=\"color:#e2533a\">I 連接剖析</b>：貼合裙前 3 環最大偏差 '+\n"
  "    skirtDeviation().toFixed(4)+' 單位（目標 <0.06）':'')+'</div>';")
R("if(S.loc)drawLoc();else{document.getElementById('loclayer').style.display='none';}",
  "if(S.loc||S.joint)drawLoc();else{document.getElementById('loclayer').style.display='none';}")

# Q 比例表：连接带
R(" rows+=R('嘴 方向 / 長度',LOC.spout.angle_deg.toFixed(1)+'° / '+LOC.spout.len.toFixed(3),",
""" rows+='<tr><th colspan="3" style="background:rgba(226,83,58,.10)">嘴-身連接帶 · v6.6 曲面貼合</th></tr>';
 (LOC.joint||[]).forEach(function(q){
   rows+=R('<span style="color:#e2533a">●</span> '+q.id+' '+q.name,
     '('+q.px[0]+','+q.px[1]+') → ['+q.world[0].toFixed(3)+','+q.world[1].toFixed(3)+']','ok',q.note);
 });
 rows+=R('貼合裙 前 3 環最大偏差',skirtDeviation().toFixed(4)+' 單位','ok',
   'v6.5 根部環 16 點全埋壺身內、最大內陷 0.2387；v6.6 逐頂點徑向投影到 r_body(y)+ε（0.010/0.024/0.045）');
 rows+=R('嘴 方向 / 長度',LOC.spout.angle_deg.toFixed(1)+'° / '+LOC.spout.len.toFixed(3),""")

# J 自审 ⑨
R(" tot++;var cbOK=o.colBand<0.35;", r""" /* ⑨ 嘴-身曲面貼合度 —— 從 MESH 頂點實算，不讀聲明值 */
 var _dev=skirtDeviation(),_inside=0,_v=MESH.parts[4].v;
 for(var j=0;j<3;j++)for(var s=0;s<16;s++){
   var i=(j*16+s)*3;if(Math.hypot(_v[i],_v[i+2])<rBody(_v[i+1]+LOC.YC)-0.001)_inside++;}
 tot++;var jointOK=(_dev<0.06&&_inside===0);
 L.push((jointOK?'<span class="ok">✓</span>':'<span class="no">✗</span>')+' <b>⑨ 嘴-身曲面貼合（連接點升級）</b>');
 L.push('　O 觀察：前 3 環最大偏差 '+_dev.toFixed(4)+'；埋在壺身內的頂點 '+_inside+'/48（v6.5 為 48/48、最大內陷 0.2387）');
 L.push('　C 判據：原稿放大圖連接處是「肩→腹連續斜弧＋內側貼合裙」，不是圓環插管；偏差 <0.06 且零內陷');
 L.push('　V 判定：'+(jointOK?'通過（長出來，不是插進去）':'不通過'));
 L.push('　A 動作：根部 3 環逐頂點徑向投影到 r_body(y)+ε；新增 S0a/S0b/S0c 三處讀數；I 剖析態');
 L.push('　R 複驗：'+(jointOK?'通過':'仍未通過')+' · 端口雙層壁厚與 v6.4 植入段未改');
 if(jointOK)pass++;L.push('');

 tot++;var cbOK=o.colBand<0.35;""")

# A 自检 3 条
R(" toast('自检 '+(all?'全部通过':'有失败')+", r""" all&=ok('嘴-身贴合裙零内陷',(function(){
   var v=MESH.parts[4].v,n=0;
   for(var j=0;j<3;j++)for(var s=0;s<16;s++){var i=(j*16+s)*3;
     if(Math.hypot(v[i],v[i+2])<rBody(v[i+1]+LOC.YC)-0.001)n++;}
   return n===0;})(),'根部 48 頂點全在壺身曲面外');
 all&=ok('贴合裙偏差 <0.06',(function(){return skirtDeviation()<0.06;})(),
   skirtDeviation().toFixed(4)+' 單位（v6.5 內陷 0.2387）');
 all&=ok('连接点升级为三处读数',(function(){
   return (LOC.joint||[]).length===3&&LOC.joint.every(function(q){return q.px&&q.note&&q.view;});})(),
   'S0a 肩切點 / S0b 腹滑點 / S0c 端口外緣');
 toast('自检 '+(all?'全部通过':'有失败')+""")

# audit 状态归一补 joint
R("var _st={clean:S.clean,loc:S.loc,ratio:S.ratio,ghost:S.ghost,",
  "var _st={clean:S.clean,loc:S.loc,joint:S.joint,ratio:S.ratio,ghost:S.ghost,")
R(" S.loc=false;S.ratio=false;S.ghost=false;S.plate=false;S.mark=false;S.ruler=false;",
  " S.loc=false;S.joint=false;S.ratio=false;S.ghost=false;S.plate=false;S.mark=false;S.ruler=false;")
R(" S.loc=_st.loc;S.ratio=_st.ratio;S.ghost=_st.ghost;S.plate=_st.plate;",
  " S.loc=_st.loc;S.joint=_st.joint;S.ratio=_st.ratio;S.ghost=_st.ghost;S.plate=_st.plate;")

# info 章节
R(' <p><b>⑧ 角色代入：工程圖讀圖員 / 器物測繪師</b>',
''' <p><b>⑧ 角色代入：曲面求交工程師</b>　v6.5 實測根部環 16 個頂點<b>全部埋在壺身內部</b>
  （最大內陷 0.2387）——嘴是「從球裡硬鑽出來」，只剩一條硬交線。
  原稿放大圖（430~610 / 230~370）顯示連接處是從肩 (470,275) 滑到腹 (520,360) 的
  <b>連續斜弧</b>，內側另有一條淺灰貼合裙線，嘴上網格與壺身網格在交線處方向連續。
  v6.6 把根部 3 環<b>逐頂點徑向投影到壺身旋轉曲面 r_body(y)+ε</b>（0.010／0.024／0.045），
  形成貼合裙；連接點由 1 個管中心升級為 <b>S0a 肩切點／S0b 腹滑點／S0c 端口外緣</b> 三處讀數。
  <code>I</code> 連接剖析態（正視＋主體降亮＋拉近），<code>Q</code> 看連接帶表。</p>
 <p><b>⑨ 角色代入：工程圖讀圖員 / 器物測繪師</b>''')
R(' <p><b>⑨ 角色代入：陶瓷附件結構工程師</b>', ' <p><b>⑩ 角色代入：陶瓷附件結構工程師</b>')
R(' <p><b>⑩ 三視側視豎條真因</b>', ' <p><b>⑪ 三視側視豎條真因</b>')
R(' <p><b>⑪ 元認知自審（J / Y）</b>', ' <p><b>⑫ 元認知自審（J / Y）</b>')
R(' <p><b>⑫ 三份資料</b>', ' <p><b>⑬ 三份資料</b>')

src = src[:i0] + h + src[i1:]

# ═══════════════════ ③ 命名 ═══════════════════
for a,b in [
 ('菩提無礙壺_连接处定位版.html','菩提無礙壺_曲面贴合版.html'),
 ('菩提無礙壺_连接处定位版_包.zip','菩提無礙壺_曲面贴合版_包.zip'),
 ('菩提無礙壺_连接处定位.obj','菩提無礙壺_曲面贴合.obj'),
 ('生成_连接处定位版.py','生成_曲面贴合与GitHub版.py'),
 ('LOCATE · 連接處定位 · v6.5','JOINT · 曲面貼合 · v6.6'),
 ('菩提無礙壺 · 連接處定位版','菩提無礙壺 · 曲面貼合版')]:
    src = src.replace(a,b)

open(OUT,'w',encoding='utf-8').write(src)
print('✓',OUT,len(src.splitlines()),'行')
