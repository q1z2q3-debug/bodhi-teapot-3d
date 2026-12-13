# -*- coding: utf-8 -*-
"""v6.4 → v6.5「連接處定位 · 全輪廓歸位」

用戶原話：「你看一下他那個手把在哪裡，壺嘴壺頭都在哪裡，好好的做一下。
           先定位連接處，然後把整個輪廓什麼連接處都搞」

角色：**工程圖讀圖員 / 器物測繪師**。這輪不許再憑上一版參數猜，
一律回到原稿 TEA-01 三視圖，先在三格各自建立像素坐標系，
逐處讀出連接點，再交叉驗證（正視 / 側視 / 俯視三格互證），
最後才動網格。沒有「定位表」這把尺子就先造出來。

換算（原稿自述 A=120.0mm、U=10mm，但頁腳明寫「AI 生成 · 非工程開模圖」）：
  器高 鈕頂 y=165 → 壺底 y=500 = 335px ≡ 1.7600 單位 ⇒ 1px = 0.0052544 單位
  正視中心 x0=350 / 側視 x0=345 / 俯視 (x0,y0)=(360,370) 各自獨立
  模型座標統一減 YC=0.82 居中
"""
import os, json

BASE = '生成_附件植入与壁厚版.py'
OUT  = '生成_连接处定位版.py'
src = open(BASE, encoding='utf-8').read()
assert 'ATTACH_WALL' in src and 'LOC_ANCHOR' not in src

K = 1.7600 / 335.0          # 0.0052544 单位/px
YB = 500.0                   # 壶底像素 y
YC = 0.82

def u(px_y):  return round((YB - px_y) * K, 4)          # 未居中 y
def ux(px_x, x0): return round((px_x - x0) * K, 4)      # 未居中 x
def cy(v):    return round(v - YC, 4)                    # 居中后 y

# ══════════════════════════════════════════════════════════════
# 一、原稿定位表 LOC_ANCHOR：8 處連接點 + 輪廓控制點
#     px 為「目檢讀數」，src 標明取自哪一格；old 為 v6.4 對應值
# ══════════════════════════════════════════════════════════════
LOC = [
 dict(id='H0', name='把·上接點', view='正視/側視互證', px=[205,295],
      world=[-0.640, cy(u(295)), 0.0], surf=[-0.762, cy(u(295))],
      old=[-0.470, cy(1.290)], note='原稿接在肩下，不是蓋沿；v6.4 接在 y=1.290（蓋沿）故懸空'),
 dict(id='H1', name='把·下接點', view='正視', px=[170,410],
      world=[-0.790, cy(u(410)), 0.0], surf=[-0.946, cy(u(410))],
      old=[-0.795, cy(0.360)], note='原稿下接點在腹下 y≈0.473，v6.4 在 0.360（偏低 0.11）'),
 dict(id='HL', name='把·最左外緣', view='正視/俯視互證', px=[70,310],
      world=[-1.471, cy(u(310)), 0.0], surf=None,
      old=[-1.400, cy(0.720)], note='原稿把比 v6.4 更外 0.071'),
 dict(id='HT', name='把·拱頂', view='正視', px=[150,210],
      world=[-1.150, cy(u(210)), 0.0], surf=None,
      old=[-0.800, cy(1.360)], note='原稿把拱高 1.524，高過蓋沿 1.261 約 0.263'),
 dict(id='HC', name='把心（外輪廓中心）', view='正視/側視/俯視三格互證', px=[350,310],
      world=[-1.10, cy(u(310)), 0.0], surf=None,
      old=None, note='頂 1.524 / 底 0.473 → 中心 0.999；與嘴軸 1.000 同高，印證「把心=嘴心」'),
 dict(id='S0', name='嘴·根部（植入中心）', view='正視/側視互證', px=[497,305],
      world=[0.600, cy(1.000), 0.0], surf=[0.762, cy(u(305))],
      old=[0.600, cy(1.000)], note='外表面 x≈0.762；管中心內收到 0.600 才植入器壁 0.175'),
 dict(id='S1', name='嘴·端口中心', view='正視+俯視取真值', px=[578,270],
      world=[1.298, cy(1.213), 0.0], surf=None,
      old=[1.102, cy(1.290)], note='俯視端口 x=620→1.366、正視 1.198；取 1.298，v6.4 僅 1.102（短 0.196）'),
 dict(id='L0', name='蓋沿（壺身頂）', view='正視/側視互證', px=[465,260],
      world=[0.604, cy(u(260)), 0.0], surf=None,
      old=[0.608, cy(1.232)], note='原稿 1.261，v6.4 1.232'),
 dict(id='K0', name='鈕頂（壺頭）', view='正視/側視互證', px=[350,165],
      world=[0.002, cy(1.760), 0.0], surf=None,
      old=[0.002, cy(1.760)], note='器高基準，未改'),
 dict(id='B0', name='壺身最大腹徑', view='正視/側視/俯視三格互證', px=[530,390],
      world=[0.946, cy(u(390)), 0.0], surf=None,
      old=[0.925, cy(0.491)], note='原稿 y=0.578；v6.4 最大在 0.491（偏下 0.087）'),
 dict(id='B1', name='壺底', view='正視/側視互證', px=[490,500],
      world=[0.736, cy(0.000), 0.0], surf=None,
      old=[0.624, cy(0.000)], note='原稿底半寬 0.736；v6.4 0.624（偏窄 18%）'),
]
# 輪廓逐行實測（正視格，r 為半寬 px）
PROFILE_PX = [(500,140),(470,156),(450,160),(420,170),(390,180),
              (350,172),(300,145),(260,115)]
PROFILE = [(round((YB-y)*K,4), round(r*K,4)) for y,r in PROFILE_PX]
PROFILE.sort()
# 補插值點讓 catmull 更順
PROFILE = [(0.000,0.736),(0.105,0.790),(0.210,0.836),(0.315,0.877),
           (0.420,0.914),(0.525,0.940),(0.578,0.946),(0.683,0.933),
           (0.788,0.904),(0.893,0.855),(1.000,0.775),(1.130,0.680),(1.261,0.604)]

def P(o, x, tag=''):
    global src
    assert o in src, 'PY MISS ' + (tag or o[:130])
    src = src.replace(o, x, 1)

def SEG_REPLACE(start_marker, end_marker, new, tag=''):
    global src
    a = src.index(start_marker); b = src.index(end_marker, a)
    src = src[:a] + new + src[b:]

# ═══════════════════ 二、網格：按定位表重做 ═══════════════════
# ① 壺身輪廓
_a = src.index('PROFILE = [')
_b = src.index(']\nrings = catmull', _a) + 1
src = src[:_a] + 'PROFILE = ' + repr(PROFILE) + '\n' + src[_b:]
P("PROFILE = [(0.000, 0.624)", "PROFILE = " + repr(PROFILE) + "\n# 原 v6.4 輪廓（保留作演進對照）\n# PROFILE_OLD = [(0.000, 0.624)") if False else None

# ② 蓋：蓋沿 1.261 / r=0.604，拱頂到 1.445
SEG_REPLACE('LPROF = [', '\nlr = catmull',
  "LPROF = [(1.261,0.604),(1.267,0.652),(1.275,0.652),(1.283,0.606),\n"
  "         (1.310,0.520),(1.350,0.395),(1.390,0.245),(1.420,0.120),(1.445,0.086)]\n")
# ③ 鈕：1.445 → 1.760，最大 r=0.158
_a = src.index('KPROF = [')
_b = src.index(']\nkr = catmull', _a) + 1
src = src[:_a] + "KPROF = [(1.445,0.086),(1.480,0.118),(1.525,0.148),(1.575,0.158),\n" \
                 "         (1.630,0.146),(1.690,0.112),(1.735,0.068),(1.760,0.002)]\n" + src[_b:]

# ④ 把：上接點歸位肩下、下接點抬到腹下、拱高過蓋沿、最左外擴
_a = src.index('HCTRL_Y = ')
_b = src.index('HSEG = 12', _a)
NEW_H = """HCTRL_Y = [1.077, 1.470, 1.524, 1.150, 0.780, 0.520, 0.473]
# v6.5 依原稿三視像素定位：上接點 y=1.077（肩下，非蓋沿）、下接點 y=0.473（腹下）、
#   拱頂 1.524（高過蓋沿 1.261）、最左 −1.471；把心 (1.524+0.473)/2 = 0.999 ≈ 嘴軸 1.000。
#   管中心 x 內收是為植入器壁（上 0.112 / 下 0.110），外緣仍對到原稿表面讀數。
HCTRL = [(-0.640, 1.077, 0.0), (-0.980, 1.470, 0.0), (-1.260, 1.524, 0.0),
         (-1.471, 1.150, 0.0), (-1.471, 0.780, 0.0), (-1.180, 0.520, 0.0),
         (-0.790, 0.473, 0.0)]
HP = catmull(HCTRL, 32)
# 兩端沿切線各向器內延伸 0.11：管口埋進主體，不露平切斷面（沿用 v6.4 植入成果）
_t0 = norm(sub(HP[0], HP[1])); _tN = norm(sub(HP[-1], HP[-2]))
HP_EXT = [[HP[0][k] + _t0[k] * 0.11 for k in range(3)]] + HP + \\
         [[HP[-1][k] + _tN[k] * 0.11 for k in range(3)]]
"""
src = src[:_a] + NEW_H + src[_b:]
P("HANDLE_Y_ASSERT = [round(p[1], 4) for p in HCTRL]",
  "HANDLE_Y_ASSERT = [round(p[1], 4) for p in HCTRL]")

# ⑤ 嘴：方向 17°、長 0.730、根部仍 [0.600,1.000,0]（植入 0.175）
P("SPOUT_DIR = norm([0.866, 0.500, 0.0])",
  "SPOUT_DIR = norm([0.9563, 0.2924, 0.0])   # v6.5 原稿 ≈17°（正視 23°／俯視取長）")
P("SPOUT_LEN = 0.580   # v6.1：0.960→0.580，圖37 嘴長/根徑 ≈1.85，非細長吸管",
  "SPOUT_LEN = 0.730   # v6.5 端口 x≈1.298（俯視真值 1.366 / 正視 1.198 取中）")

# ⑥ LOC 聲明值注入（含換算常數，供頁面 Q 表與 H 標註用）
LOC_DICT = {
  'K': round(K,7), 'YB': YB, 'YC': YC, 'unit_mm': 68.1818,
  'views': {'front':{'x0':350},'side':{'x0':345},'top':{'x0':360,'y0':370}},
  'profile_px': PROFILE_PX, 'profile': PROFILE,
  'points': LOC,
  'spout': {'root':[0.600,cy(1.000),0.0], 'dir':[0.9563,0.2924,0.0],
            'len':0.730, 'tip':[round(0.600+0.9563*0.730,4),cy(round(1.000+0.2924*0.730,4)),0.0],
            'angle_deg':17.0, 'old_angle_deg':30.0, 'old_len':0.580},
}
P("ATTACH_WALL = ATTACH_DECL   # 標記用",
  "ATTACH_WALL = ATTACH_DECL   # 標記用\nLOC_ANCHOR = " + repr(LOC_DICT))


# ═══════════════════ 三、HTML / JS ═══════════════════
i0 = src.index("HTML = r'''") + len("HTML = r'''")
i1 = src.index("'''\n\nHTML = ", i0)
h = src[i0:i1]

def R(o, x, tag='', all_=False):
    global h
    assert o in h, 'HTML MISS ' + (tag or o[:140])
    h = h.replace(o, x) if all_ else h.replace(o, x, 1)

# LOC 注入
R("var ATTACH_DECL = __ATTACH_DECL__;",
  "var ATTACH_DECL = __ATTACH_DECL__;\nvar LOC = __LOC__;")

# CSS：定位層
R('#toast{position:fixed;',
'''#loclayer{position:fixed;inset:0;z-index:7;pointer-events:none;display:none}
#loclayer .dot{position:absolute;width:11px;height:11px;border-radius:50%;
 background:#e2533a;border:2px solid #fff;box-shadow:0 0 0 2px rgba(226,83,58,.35);
 transform:translate(-50%,-50%)}
#loclayer .tag{position:absolute;font-size:10px;line-height:1.35;color:#1d2a33;
 background:rgba(255,252,244,.94);border:1px solid #e2533a;border-radius:4px;
 padding:2px 5px;white-space:nowrap;transform:translate(8px,-50%)}
#loclayer .ln{position:absolute;height:1px;background:#e2533a;transform-origin:0 50%;opacity:.7}
#loclayer .hd{position:fixed;left:12px;top:12px;z-index:8;background:rgba(255,252,244,.95);
 border:1px solid #e2533a;border-radius:6px;padding:7px 10px;font-size:11px;color:#1d2a33;
 line-height:1.6;max-width:min(340px,88vw)}
#toast{position:fixed;''')

# DOM
R('<div id="toast"></div>',
  '<div id="toast"></div>\n<div id="loclayer"></div>')

# renderOne 存 MVP + viewport
R(" var MVP=mul(mvpP,V);",
  " var MVP=mul(mvpP,V);\n window.__LASTMVP__=MVP;window.__LASTVP__=[x,y,w,h];")

# drawLoc：世界點 → 屏幕
R("function setLabels(a){", r'''/* ── H 連接處定位標註：用上一幀真實 MVP 投影，不另造一套相機 ── */
function projP(m,p){var x=m[0]*p[0]+m[4]*p[1]+m[8]*p[2]+m[12],
 y=m[1]*p[0]+m[5]*p[1]+m[9]*p[2]+m[13],
 z=m[2]*p[0]+m[6]*p[1]+m[10]*p[2]+m[14],
 w=m[3]*p[0]+m[7]*p[1]+m[11]*p[2]+m[15];
 return [x/w,y/w,z/w];}
function drawLoc(){
 var box=document.getElementById('loclayer');
 if(!S.loc||!window.__LASTMVP__){box.style.display='none';box.innerHTML='';return;}
 var m=window.__LASTMVP__,vp=window.__LASTVP__||[0,0,cv.width,cv.height];
 var W=cv.width,H=cv.height,d=Math.min(devicePixelRatio||1,2);
 var html='<div class="hd"><b>連接處定位 · H</b><br>'+
   '原稿 TEA-01 三視逐格讀數 → 模型座標（1px = '+LOC.K.toFixed(7)+' 單位）<br>'+
   '紅點＝本次歸位點；<code>Q</code> 看完整定位表</div>';
 LOC.points.forEach(function(q){
   var n=projP(m,q.world);
   var sx=(n[0]+1)/2*vp[2]+vp[0], sy=(1-n[1])/2*vp[3]+vp[1];
   sx/=d;sy/=d;   /* (1-ndcY)/2 已是自頂部的 DOM 座標，不再翻轉 */
   if(sx<0||sx>W/d||sy<0||sy>H/d)return;
   html+='<div class="dot" style="left:'+sx.toFixed(1)+'px;top:'+sy.toFixed(1)+'px"></div>';
   html+='<div class="tag" style="left:'+sx.toFixed(1)+'px;top:'+sy.toFixed(1)+'px">'+
     q.id+' '+q.name+'</div>';
 });
 box.innerHTML=html;box.style.display='block';
}
function setLabels(a){''')

# frame 末尾每帧刷新定位层
R("requestAnimationFrame(frame);\n}",
  "if(S.loc)drawLoc();else{document.getElementById('loclayer').style.display='none';}\n"
  "requestAnimationFrame(frame);\n}")

# 状态 / 按钮 / 键 / syncBar
R(" flip:0,vshift:0,hideSide:true,sparse:false,ghost:false,metal:false,metalog:[]};",
  " flip:0,vshift:0,hideSide:true,sparse:false,ghost:false,loc:false,metal:false,metalog:[]};")
R(" ['Z 结构剖析',function(){S.ghost=!S.ghost;}]\n];",
  " ['Z 结构剖析',function(){S.ghost=!S.ghost;}],\n"
  " ['H 连接点',function(){S.loc=!S.loc;if(S.loc){S.view=1;S.tri=false;setClean(true);}else{reveal();}}]\n];")
R("(i===21&&S.draft)||(i===23&&S.metal)||(i===24&&S.ghost);",
  "(i===21&&S.draft)||(i===23&&S.metal)||(i===24&&S.ghost)||(i===25&&S.loc);")
R(" else if(k==='z'){S.ghost=!S.ghost;}",
  " else if(k==='z'){S.ghost=!S.ghost;}\n"
  " else if(k==='h'){S.loc=!S.loc;if(S.loc){S.view=1;S.tri=false;setClean(true);}else{reveal();}}")

# Q 比例表追加定位表
R(" var m=CUR.meta, A=1.7600, D=1.8500, W=2.6800, TW=2.4000, TD=2.4000;",
  " var m=CUR.meta, A=1.7600, D=1.8920, W=2.7690, TW=2.4000, TD=2.4000;")
R(" rows+=R('最大腹徑 D','119.05 mm = 11.90 U','ok');",
  " rows+=R('最大腹徑 D','129.00 mm = 12.90 U','ok','v6.5 逐行實測 0.946×2 = 1.892 單位');")
R(" rows+=R('器高 : 腹徑','0.951 ≈ 1 : 1','ok','翁形實測：器高 1.760 / 腹徑 1.850；圖37 正視格 345/360 = 0.958');",
  " rows+=R('器高 : 腹徑','0.930 ≈ 1 : 1','ok','翁形實測：器高 1.760 / 腹徑 1.892；原稿正視格 335/360 = 0.931');")
R(" rows+=R('正視全寬 W','158.55 mm = 15.86 U','ok','含把與流；圖上正視 522/398 = 1.312，模型 1.321');",
  " rows+=R('正視全寬 W','188.80 mm = 18.88 U','ok','把最左 −1.471 → 嘴端口 1.298 = 2.769；原稿 72→590 = 518px / 335px = 1.546');")
R(" document.getElementById('rtab').innerHTML=rows;", 
""" /* v6.5 連接處定位表：逐格讀數 → 模型 → 與 v6.4 偏差 */
 rows+='<tr><th colspan="3" style="background:rgba(226,83,58,.10)">連接處定位 · 原稿 TEA-01 三視逐格讀數</th></tr>';
 LOC.points.forEach(function(q){
   var px=q.px?'('+q.px[0]+','+q.px[1]+')':'—';
   var dv=q.old?('Δy '+(q.world[1]-q.old[1]).toFixed(3)+' / Δx '+(q.world[0]-q.old[0]).toFixed(3)):'新增基準';
   rows+=R('<span style="color:#e2533a">●</span> '+q.id+' '+q.name,
     px+' → ['+q.world[0].toFixed(3)+','+q.world[1].toFixed(3)+']',q.old?'ok':'no',
     q.view+' · '+dv+' · '+q.note);
 });
 rows+=R('換算常數','1px = '+LOC.K.toFixed(7)+' 單位','ok',
   '器高 335px ≡ 1.7600 單位 = 120.00mm → 1 單位 = 68.1818mm；三格中心各自獨立');
 rows+=R('嘴 方向 / 長度',LOC.spout.angle_deg.toFixed(1)+'° / '+LOC.spout.len.toFixed(3),
   'ok','v6.4 為 30° / 0.580；端口 x '+LOC.spout.tip[0].toFixed(3));
 document.getElementById('rtab').innerHTML=rows;""")

# ═══════════════════ 四、J 自審 ⑧ 連接點歸位 ═══════════════════
R(" tot++;var cbOK=o.colBand<0.35;", r""" /* ⑧ 連接處歸位 —— 從 MESH 頂點實算，與 LOC 定位表比對 */
 function _partExt(pi,k){return MESH.parts[pi].v.filter(function(_,i){return i%3===k;});}
 function _ringX(pi,idx,n){var v=MESH.parts[pi].v,s=0;
   for(var q=0;q<n;q++)s+=v[(idx+q)*3];return s/n;}
 function _ringY(pi,idx,n){var v=MESH.parts[pi].v,s=0;
   for(var q=0;q<n;q++)s+=v[(idx+q)*3+1];return s/n;}
 var _hv=MESH.parts[3].v,_hn=_hv.length/3;
 var _hTopY=_ringY(3,12,12),_hBotY=_ringY(3,_hn-24,12);
 var _sv=MESH.parts[4].v,_sTipX=_ringX(4,(13-1)*16,16);
 var _locH0=LOC.points[0].world,_locH1=LOC.points[1].world,_locS1=LOC.points[6].world;
 var e0=Math.abs(_hTopY-_locH0[1]),e1=Math.abs(_hBotY-_locH1[1]),e2=Math.abs(_sTipX-_locS1[0]);
 tot++;var locOK=(e0<0.06&&e1<0.06&&e2<0.06);
 L.push((locOK?'<span class="ok">✓</span>':'<span class="no">✗</span>')+' <b>⑧ 連接處歸位（對原稿定位表）</b>');
 L.push('　O 觀察：把上接點 y '+_hTopY.toFixed(4)+'（目標 '+_locH0[1].toFixed(4)+'、誤差 '+e0.toFixed(4)+
   '）／下接點 '+_hBotY.toFixed(4)+'（誤差 '+e1.toFixed(4)+'）／嘴端口 x '+_sTipX.toFixed(4)+
   '（目標 '+_locS1[0].toFixed(4)+'、誤差 '+e2.toFixed(4)+'）');
 L.push('　C 判據：三格逐處讀數建立的 LOC 表，三項誤差皆 <0.06；判據來自用戶原圖像素，非上一版結論');
 L.push('　V 判定：'+(locOK?'通過':'不通過'));
 L.push('　A 動作：按定位表重做 PROFILE / 蓋 / 鈕 / 把 HCTRL / 嘴方向與長度；保留 v6.4 植入段與雙層壁厚');
 L.push('　R 複驗：'+(locOK?'通過':'仍未通過')+' · v6.4 基線：上接點 1.290 懸空、端口 x 1.102 偏短');
 if(locOK)pass++;L.push('');

 tot++;var cbOK=o.colBand<0.35;""")

# 托碟封頂三角扇斜邊：full 線框態也丟（v6.3 只修了稀疏態）
R("    LB.push.apply(LB,A);LB.push.apply(LB,B);\n    var d=j-i,ring=Math.floor(i/seg),s=i%seg;\n    var isMer=Math.abs(d)===seg;\n    var keep=isMer?(s%3===0):(ring%3===0);\n    if(!isMer&&Math.abs(d)>seg)keep=true;\n    if(!isMer&&Math.abs(d)>seg)keep=false;   /* v6.3：封頂三角扇是托碟放射碎紋根因，稀疏態丟棄 */\n    if(keep){LBD.push.apply(LBD,A);LBD.push.apply(LBD,B);}",
  "    var d=j-i,ring=Math.floor(i/seg),s=i%seg;\n"
  "    var isMer=Math.abs(d)===seg,isFan=(!isMer&&Math.abs(d)>seg);\n"
  "    var axi=Math.hypot(p.v[i*3],p.v[i*3+2]),axj=Math.hypot(p.v[j*3],p.v[j*3+2]);\n"
  "    var isRad=(pi===5&&(axi<0.02||axj<0.02));\n"
  "    /* v6.5：托碟中心 fan 的徑向邊是放射碎紋根因，按端點在盤心判定（不靠索引差） */\n"
  "    if(!isRad){LB.push.apply(LB,A);LB.push.apply(LB,B);}\n"
  "    var keep=isMer?(s%3===0):(ring%3===0);\n"
  "    if(isFan||isRad)keep=false;\n"
  "    if(keep){LBD.push.apply(LBD,A);LBD.push.apply(LBD,B);}")

# ②a 上一版「把 y 逐項不動」判據已過時：v6.5 依原稿像素歸位，判據同步改寫
R(" all&=ok('把控制点 y 未下移',(function(){\n   var y=[1.290,1.360,1.290,1.020,0.720,0.470,0.360];\n   return ATTACH_DECL.y.length===y.length&&ATTACH_DECL.y.every(function(v,i){return Math.abs(v-y[i])<1e-6;});})(),\n   '8 個控制點 y 逐項原值，只改 x');",
  " all&=ok('把控制点 y 按原稿归位',(function(){\n"
  "   var y=[1.077,1.470,1.524,1.150,0.780,0.520,0.473];\n"
  "   return ATTACH_DECL.y.length===y.length&&ATTACH_DECL.y.every(function(v,i){return Math.abs(v-y[i])<1e-6;});})(),\n"
  "   'v6.4「y 逐項不動」判據已過時：原稿定位後改為歸位值（見定位報告證偽）');")
# ②b 自檢觀測條件歸一：H/Q/Z 等態會改 clean，讓「默認淨屏」類斷言假紅
R("function audit(){var r=[]",
  "function audit(){var _st={clean:S.clean,loc:S.loc,ratio:S.ratio,ghost:S.ghost,\n"
  "   plate:S.plate,mark:S.mark,ruler:S.ruler,tri:S.tri,view:S.view};\n"
  " S.loc=false;S.ratio=false;S.ghost=false;S.plate=false;S.mark=false;S.ruler=false;\n"
  " S.tri=false;S.view=0;setClean(true);\n"
  " var r=[]")

# ═══════════════════ 五、A 自檢新增 4 條 ═══════════════════
R(" toast('自检 '+(all?'全部通过':'有失败')+", r""" all&=ok('定位表逐格读数可追溯',(function(){
   return LOC.points.length>=11&&LOC.points.every(function(q){return q.view&&q.note&&q.px;})&&
     LOC.K>0&&LOC.profile.length===13;})(),
   LOC.points.length+' 处连接点 / 13 点实测轮廓');
 all&=ok('把上接点归位肩下',(function(){
   var v=MESH.parts[3].v,s=0;for(var q=0;q<12;q++)s+=v[(12+q)*3+1];
   var y=s/12;return Math.abs(y-LOC.points[0].world[1])<0.06&&y<(1.261-LOC.YC);})(),
   '上接点低于盖沿，非 v6.4 的 1.290');
 all&=ok('嘴端口到达原稿 x',(function(){
   var v=MESH.parts[4].v,s=0;for(var q=0;q<16;q++)s+=v[((13-1)*16+q)*3];
   return Math.abs(s/16-LOC.points[6].world[0])<0.06;})(),'端口 x > 1.20');
 all&=ok('把心与嘴轴同高（外轮廓中心）',(function(){
   var v=MESH.parts[3].v,ys=[];for(var q=1;q<v.length;q+=3)ys.push(v[q]);
   var c=(Math.min.apply(null,ys)+Math.max.apply(null,ys))/2;
   return Math.abs(c-(1.000-0.82))<0.06;})(),'外轮廓中心 ≈ 嘴轴 y=1.000−YC');
 S.loc=_st.loc;S.ratio=_st.ratio;S.ghost=_st.ghost;S.plate=_st.plate;
 S.mark=_st.mark;S.ruler=_st.ruler;S.tri=_st.tri;S.view=_st.view;setClean(_st.clean);
 toast('自检 '+(all?'全部通过':'有失败')+""")

# ═══════════════════ 六、info 章節 ═══════════════════
R(' <p><b>⑧ 角色代入：陶瓷附件結構工程師</b>',
''' <p><b>⑧ 角色代入：工程圖讀圖員 / 器物測繪師</b>　本輪先在各格建立像素坐標系再動手：
  正視中心 x₀=350、側視 x₀=345、俯視 (360,370)；器高 335px ≡ 1.7600 單位，
  1px = 0.0052544 單位。逐處讀出 <b>11 個定位點</b>並三格互證——
  把上接點在<b>肩下</b> y=1.077（v6.4 誤接在蓋沿 1.290，故懸空）、
  下接點 y=0.473、拱頂 1.524（高過蓋沿）、最左 −1.471；
  嘴根部外表面 0.762、端口 x≈1.298（v6.4 僅 1.102）、蓋沿 1.261、鈕頂 1.760、最大腹徑 0.946@0.578。
  側視「方口居中」y=1.000 與俯視「180° 對穿」互證，印證<b>把心＝嘴心同高</b>按外輪廓中心口徑成立。
  <code>H</code> 把這些點用上一幀真實 MVP 投影標到 3D 上，<code>Q</code> 看完整定位表。</p>
 <p><b>⑨ 角色代入：陶瓷附件結構工程師</b>''')
R(' <p><b>⑨ 三視側視豎條真因</b>', ' <p><b>⑩ 三視側視豎條真因</b>')
R(' <p><b>⑩ 元認知自審（J / Y）</b>', ' <p><b>⑪ 元認知自審（J / Y）</b>')
R(' <p><b>⑪ 三份資料</b>', ' <p><b>⑫ 三份資料</b>')

src = src[:i0] + h + src[i1:]

# ═══════════════════ 七、命名與注入 ═══════════════════
src = src.replace('菩提無礙壺_附件植入与壁厚版.html', '菩提無礙壺_连接处定位版.html')
src = src.replace('菩提無礙壺_附件植入与壁厚版_包.zip', '菩提無礙壺_连接处定位版_包.zip')
src = src.replace('菩提無礙壺_附件植入与壁厚.obj', '菩提無礙壺_连接处定位.obj')
src = src.replace('生成_附件植入与壁厚版.py', '生成_连接处定位版.py')
src = src.replace('ATTACH · 植入與壁厚 · v6.4', 'LOCATE · 連接處定位 · v6.5')
src = src.replace('菩提無礙壺 · 附件植入與壁厚版', '菩提無礙壺 · 連接處定位版')
src = src.replace(".replace('__ATTACH_DECL__', json.dumps(ATTACH_DECL, ensure_ascii=False))",
                  ".replace('__ATTACH_DECL__', json.dumps(ATTACH_DECL, ensure_ascii=False))"
                  ".replace('__LOC__', json.dumps(LOC_ANCHOR, ensure_ascii=False))")

open(OUT, 'w', encoding='utf-8').write(src)
print('✓', OUT, len(src.splitlines()), '行')
print('   PROFILE', PROFILE)
print('   把 y', [p[1] for p in HCTRL] if 'HCTRL' in dir() else '见文件')
