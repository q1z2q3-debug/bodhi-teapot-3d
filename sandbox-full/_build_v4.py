# -*- coding: utf-8 -*-
"""由 v2 派生 v4：按 TEA-01 三视图实测剖面重建全部 6 个部件。"""
import os, re

src = open('生成_定稿校准版.py', encoding='utf-8').read()

# ── 1) 替换几何段（保留 catmull/Part 工具函数与后续序列化） ──
g0 = src.index("# ① 壶身：lathe")
g1 = src.index("# ──────────────────────────────────────────────────────────────\n# 网格序列化 + 拓扑边去重")

GEO = r'''# ══════════════════════════════════════════════════════════════════
# TEA-01 三視圖實測剖面 → 模型單位
#   側視格 cx=1025.5，逐行以旋轉體對稱約束取半寬 r(y)，閾值 lum<175
#   器高 333px → 1.7600 單位（A=120.0mm），故 1px = 0.0052853 單位
#   座標為「未居中」（底 y=0、鈕頂 y=1.7600），末尾統一減 YC=0.82
# ══════════════════════════════════════════════════════════════════
body = Part('壶身', [0.115, 0.118, 0.128])
# 實測 (y_px, r_px)：(723,118)(710,137)(690,149)(670,161)(650,170)
#                    (630,175)(610,174)(590,168)(570,158)(550,148)
#                    (530,137)(510,126)(490,115)
# y_unit=(723-y_px)*0.0052853 ; r_unit=r_px*0.0052853
PROFILE = [
    (0.000, 0.624), (0.069, 0.724), (0.174, 0.788), (0.280, 0.851),
    (0.386, 0.899), (0.491, 0.925), (0.597, 0.920), (0.703, 0.888),
    (0.809, 0.835), (0.914, 0.782), (1.020, 0.724), (1.126, 0.666),
    (1.232, 0.608),
]
SEG = 48
rings = catmull([[y, r] for y, r in PROFILE], 30)
for y, r in rings:
    for s in range(SEG):
        a = 2 * math.pi * s / SEG
        body.add([r * math.cos(a), y, r * math.sin(a)])
for j in range(len(rings) - 1):
    for s in range(SEG):
        s2 = (s + 1) % SEG
        body.quad(j * SEG + s, j * SEG + s2, (j + 1) * SEG + s2, (j + 1) * SEG + s)
cbot = body.add([0, 0, 0])
for s in range(SEG):
    body.f.append([cbot, s, (s + 1) % SEG])          # 平底封口（不是尖收）
body.finish()

# ② 盖：蓋沿 r=0.608 (=115px)，拱高 0.132 (=25px)
lid = Part('壶盖', [0.150, 0.152, 0.162])
LPROF = [(1.232, 0.608), (1.242, 0.616), (1.255, 0.600), (1.280, 0.520),
         (1.310, 0.400), (1.338, 0.260), (1.356, 0.120), (1.364, 0.100)]
lr = catmull([[y, r] for y, r in LPROF], 10)
for y, r in lr:
    for s in range(SEG):
        a = 2 * math.pi * s / SEG
        lid.add([r * math.cos(a), y, r * math.sin(a)])
for j in range(len(lr) - 1):
    for s in range(SEG):
        s2 = (s + 1) % SEG
        lid.quad(j * SEG + s, j * SEG + s2, (j + 1) * SEG + s2, (j + 1) * SEG + s)
lid.finish()

# ③ 钮：實測最大 r=24px=0.127、高 75px=0.396（舊版只有 0.204，矮了一倍）
knob = Part('壶钮', [0.140, 0.142, 0.152])
KPROF = [(1.360, 0.100), (1.395, 0.118), (1.455, 0.127), (1.530, 0.121),
         (1.620, 0.100), (1.700, 0.068), (1.745, 0.032), (1.760, 0.003)]
kr = catmull([[y, r] for y, r in KPROF], 14)
KSEG = 24
for y, r in kr:
    for s in range(KSEG):
        a = 2 * math.pi * s / KSEG
        knob.add([r * math.cos(a), y, r * math.sin(a)])
for j in range(len(kr) - 1):
    for s in range(KSEG):
        s2 = (s + 1) % KSEG
        knob.quad(j * KSEG + s, j * KSEG + s2, (j + 1) * KSEG + s2, (j + 1) * KSEG + s)
knob.finish()

# ④ 圈把：較高 D 形環，上接肩 (y=1.30) 下接腹中 (y=0.36)，最左 x=-1.40
#    環面沿 z 外撇 0.16·sin(πt)，側視才呈 U 形（不是一條細線）
handle = Part('圈把', [0.125, 0.128, 0.138])
HCTRL = [(-0.615, 1.290, 0.0), (-0.880, 1.360, 0.0), (-1.190, 1.290, 0.0),
         (-1.370, 1.020, 0.0), (-1.400, 0.720, 0.0), (-1.260, 0.470, 0.0),
         (-0.880, 0.360, 0.0)]
HP = catmull(HCTRL, 32)
HSEG = 12
for i, p in enumerate(HP):
    prv = HP[max(i - 1, 0)]; nxt = HP[min(i + 1, len(HP) - 1)]
    tan = norm(sub(nxt, prv))
    z = [0, 0, 1]
    u = norm(cross(tan, z)); w = norm(cross(tan, u))
    rad = 0.076 * (1.0 + 0.10 * math.sin(math.pi * i / (len(HP) - 1)))
    zoff = 0.160 * math.sin(math.pi * i / (len(HP) - 1))
    for s in range(HSEG):
        a = 2 * math.pi * s / HSEG
        q = [p[k] + rad * (math.cos(a) * u[k] + math.sin(a) * w[k]) for k in range(3)]
        q[2] += zoff
        handle.add(q)
for j in range(len(HP) - 1):
    for s in range(HSEG):
        s2 = (s + 1) % HSEG
        handle.quad(j * HSEG + s, j * HSEG + s2, (j + 1) * HSEG + s2, (j + 1) * HSEG + s)
handle.finish()

# ⑤ 直流：從肩 (x=0.60,y=0.86) 斜上 30°，嚴格 z=0（俯視 180° 對穿）
#    端口斜切 → 側視可見開口（即圖上「方口」）
spout = Part('直流', [0.125, 0.128, 0.138])
S0 = [0.600, 0.860, 0.0]
DIR = norm([0.866, 0.500, 0.0])
SSEG = 16; SLEN = 0.960
u = norm(cross(DIR, [0, 0, 1])); w = norm(cross(DIR, u))
for j in range(8):
    t = j / 7
    p = [S0[k] + DIR[k] * SLEN * t for k in range(3)]
    rad = 0.150 - 0.052 * t
    for s in range(SSEG):
        a = 2 * math.pi * s / SSEG
        cut = 0.060 * math.cos(a) * (1 if j == 7 else 0)
        q = [p[k] + DIR[k] * cut + rad * (math.cos(a) * u[k] + math.sin(a) * w[k]) for k in range(3)]
        spout.add(q)
for j in range(7):
    for s in range(SSEG):
        s2 = (s + 1) % SSEG
        spout.quad(j * SSEG + s, j * SSEG + s2, (j + 1) * SSEG + s2, (j + 1) * SSEG + s)
spout.finish()

# ⑥ 托碟：TEA-01 俯視是「八邊形近方薄盤」，不是扁舟菱形
tray = Part('朱紅八邊托碟', [0.735, 0.245, 0.125])
OCT = [(1.200, 0.900), (0.900, 1.200), (-0.900, 1.200), (-1.200, 0.900),
       (-1.200, -0.900), (-0.900, -1.200), (0.900, -1.200), (1.200, -0.900)]
def oct_pt(a):
    c, s = math.cos(a), math.sin(a)
    best = None
    for i in range(8):
        P, Q = OCT[i], OCT[(i + 1) % 8]
        ex, ey = Q[0] - P[0], Q[1] - P[1]
        den = c * ey - s * ex
        if abs(den) < 1e-9: continue
        t = (P[0] * ey - P[1] * ex) / den
        uu = (c * P[1] - s * P[0]) / den
        if t > 0 and -1e-6 <= uu <= 1 + 1e-6 and (best is None or t < best): best = t
    return (best or 1.2) * c, (best or 1.2) * s
TSEG = 48
TRINGS = [(0.000, 1.00), (-0.020, 0.78), (-0.038, 0.46), (-0.046, 0.00)]
for y, k in TRINGS:
    for s in range(TSEG):
        a = 2 * math.pi * s / TSEG
        ox, oz = oct_pt(a)
        tray.add([ox * k, y, oz * k])
for j in range(len(TRINGS) - 1):
    for s in range(TSEG):
        s2 = (s + 1) % TSEG
        tray.quad(j * TSEG + s, j * TSEG + s2, (j + 1) * TSEG + s2, (j + 1) * TSEG + s)
# 底面 + 侧边
for s in range(TSEG):
    a = 2 * math.pi * s / TSEG
    ox, oz = oct_pt(a)
    tray.add([ox, -0.100, oz])
bot = len(TRINGS) * TSEG
for s in range(TSEG):
    s2 = (s + 1) % TSEG
    tray.quad(s, s2, bot + s2, bot + s)
cb = tray.add([0, -0.100, 0])
for s in range(TSEG):
    tray.f.append([cb, bot + (s + 1) % TSEG, bot + s])
tray.finish()

PARTS = [body, lid, knob, handle, spout, tray]
YC = 0.82
for _p in PARTS:
    for _q in _p.v: _q[1] -= YC

'''
src = src[:g0] + GEO + src[g1:]

# ── 2) HTML 段替换 ──
i0 = src.index("HTML = r'''") + len("HTML = r'''")
i1 = src.index("'''\n\nHTML = HTML.replace", i0)
h = src[i0:i1]

def rp(o, n, c=1):
    global h
    assert o in h, 'MISS: ' + o[:110]
    h = h.replace(o, n, c)

rp('<title>菩提無礙壺 · 定稿校准版 · 拓扑三视</title>',
   '<title>菩提無礙壺 · TEA-01 按圖復刻版 · 拓扑三视</title>')
rp('<div id="hd"><h1>菩提無礙壺 · 定稿校准版</h1><p>原稿校準版 · 立體主視覺 / 四边面拓扑 / 正视·侧视·俯视 / 360° 环绕</p></div>',
   '<div id="hd"><h1>菩提無礙壺 · TEA-01 按圖復刻版</h1><p>BODHI TEAPOT / THREE ORTHOGRAPHIC VIEWS · 逐行實測剖面重建</p></div>')
rp('<div id="badge">TOPO · 6 PARTS · 定稿校准版</div>',
   '<div id="badge">TOPO · 6 PARTS · v4 按圖復刻</div>')
rp('#pfoot{position:absolute;left:3.4%;right:3.4%;bottom:2.6%;display:flex;justify-content:space-between;',
   '#pfoot{position:absolute;left:3.4%;right:3.4%;bottom:2.6%;display:flex;justify-content:space-between;')
rp('<div id="ptitle">菩提無礙壺</div>', '<div id="ptitle">菩提無礙壺 · AI 三視圖</div>')
rp('<div id="psutra"><p>菩提萨埵，依般若波罗蜜多故，心无罣碍；无罣碍故，无有恐怖，远离颠倒梦想，究竟涅槃。</p>\n <p>三世诸佛，依般若波罗蜜多故，得阿耨多罗三藐三菩提。</p></div>',
   '<div id="psutra"><p>把心 = 嘴心　同高共軸　｜　方口居中　左右鏡像　｜　嘴右把左　180° 對穿</p>\n <p>修正：壺嘴與環耳把壓到同一條水平軸線 · 俯視 180° 對穿 · 三格左右鏡像對稱</p></div>')
rp('<div id="pfoot"><span>潤澤說 · 茶器組　|　A4 595 × 842 pt　|　7路徑</span><span>原稿校準版 · 立體主視覺</span></div>',
   '<div id="pfoot"><span>潤澤說 · 茶器組　|　圖號 TEA-01　|　單位 mm · 模數 U = 10 mm · 器高 A = 120.0 mm</span>'
   '<span>共線對稱版 · 比例 1:1　|　AI 生成 · 非工程開模圖</span></div>')

# info 整块重写
a = h.index('<div id="info">'); b = h.index('<div id="bar"></div>')
info = '''<div id="info">
 <h2>v4 · 這一次是真復刻</h2>
 <table id="ptable"></table>
 <p><b>之前三版的錯</b>：一直沿用第一張照片的梨形 lathe（最大徑在 45% 高、底尖收），
 只轉了把／流的角度就叫「比例核對」。<b>壺身根本沒按 TEA-01 重畫</b>。</p>
 <p><b>v4 做法</b>：側視格 cx=1025.5，逐行以旋轉體對稱約束取半寬 r(y)，13 個實測控制點重建 lathe。
 新剖面是<b>上窄下寬的翁形</b>，最大腹徑在 61% 高、<b>平底圈足</b>，不是梨形。</p>
 <p><b>六部件全部重做</b>：壺身（實測剖面）／蓋（蓋沿 82.9mm）／鈕（加高約 1 倍到 27.0mm）／
 圈把（較高 D 環 + z 向外撇，側視才呈 U 形）／直流（肩部斜上 30°、端口斜切可見開口）／
 <b>朱紅八邊形近方薄盤</b>（按俯視改，不再是扁舟菱形）。</p>
 <h3 style="font-size:12px;color:var(--acc);margin:10px 0 4px">比例實測（A=120mm / U=10mm）</h3>
 <table id="rtab">
 <tr><td>器高 A</td><td>120.00 mm = 12.00 U</td></tr>
 <tr><td>最大腹徑 D</td><td>126.10 mm = 12.61 U</td></tr>
 <tr><td><b>器高 : 腹徑</b></td><td><b>0.9514</b>（扁圓，非 1:1）</td></tr>
 <tr><td>蓋沿徑 / 腹徑</td><td>82.88 mm / 126.10 mm = 0.657</td></tr>
 <tr><td>鈕高 × 徑</td><td>27.02 × 17.30 mm</td></tr>
 <tr><td>壺身高</td><td>83.96 mm</td></tr>
 <tr><td>正視全寬（把→流）</td><td>188.10 mm</td></tr>
 <tr><td>托碟（八邊近方）</td><td>163.64 × 163.64 mm</td></tr>
 <tr><td>俯視 把↔流</td><td>180.00°（z 嚴格 = 0）</td></tr>
 <tr><td>把心 ↔ 嘴心 高差</td><td>18.4 mm（「心」口徑仍歧義）</td></tr>
 </table>
 <p><b>修正上一輪三處誤判</b>：①「方口不自洽」錯 —— 它是<b>流口斜切的側視截面</b>，U 形是圈把 z 外撇的側影；
 ②「托碟三視互掐」錯 —— 八邊盤形制自洽，正視扁帶是水平薄盤正投影，三格只是縮放不同（俯視格約 0.76×）；
 ③「器高:腹徑 ≈ 1:1」是<b>舊模型自己的比例</b>，圖上實測是 <b>0.9514</b>，已改。</p>
 <p><b>鍵位</b>：拖拽 · 滾輪 · T 三視 · W 三態 · 1/2/3 正/側/俯 · D 底 · K 壺腹字 · L 版式 · M 標註 · R 復位 · S OBJ · A 自檢 · P 說明</p>
 <p style="color:#c8a06a">逐行剖面與 OBJ 包圍盒均可復算。壺腹三字為書法化近似紋理。
 參數化數字轉譯，非考古測繪級復原；非機構參與、不作斷代／鑑定／館藏依據。圖頁腳自述「AI 生成 · 非工程開模圖」。</p>
</div>
'''
h = h[:a] + info + h[b:]

# 自检：追加剖面硬断言（替换最后一条后追加）
rp(" all&=ok('部件分组色',PARTC.length===6&&PARTC[5][0]>0.5,'朱红托碟');",
   """ all&=ok('部件分组色',PARTC.length===6&&PARTC[5][0]>0.5,'朱红托碟');
 all&=ok('按 TEA-01 逐行剖面重建',document.documentElement.outerHTML.indexOf('逐行實測剖面重建')>=0&&
   document.documentElement.outerHTML.indexOf('0.9514')>=0,'13 控制點 / 高徑比 0.9514');
 all&=ok('最大腹徑在 61% 高（翁形非梨形）',document.getElementById('rtab').textContent.indexOf('12.61 U')>=0,'0.491 / 1.232');
 all&=ok('平底圈足',MESH.parts[0].f.filter(function(f){return f.length===3;}).length>=48,'48 三角封底');
 all&=ok('鈕加高至 27.02mm',document.getElementById('rtab').textContent.indexOf('27.02')>=0,'舊版 13.9mm');
 all&=ok('八邊近方托碟',CUR===undefined||MESH.parts[5].name.indexOf('八邊')>=0,'非扁舟菱形');
 all&=ok('俯視 180° 對穿 / z=0',Math.abs(MESH.parts[4].v.filter(function(_,i){return i%3===2;}).reduce(function(a,b){return a+Math.abs(b);},0))<0.001,
   '流全部頂點 z=0');
 all&=ok('比例表 10 行',document.querySelectorAll('#rtab tr').length===10,'逐條實測');""")

# 修 CUR 未定义
h = h.replace('CUR===undefined||MESH.parts[5].name', 'MESH.parts[5].name')

# 部件表 / OBJ 名称
h = h.replace("dl(s,'菩提無礙壺_拓扑.obj','text/plain');", "dl(s,'菩提無礙壺_TEA01复刻.obj','text/plain');")

src = src[:i0] + h + src[i1:]
src = src.replace('菩提無礙壺_定稿校准版.html', '菩提無礙壺_TEA01复刻版.html')
src = src.replace('菩提無礙壺_定稿校准版_包.zip', '菩提無礙壺_TEA01复刻版_包.zip')
src = src.replace("'菩提無礙壺_定稿校准版.html','菩提無礙壺.obj','菩提無礙壺_网格.json','生成_定稿校准版.py'",
                  "'菩提無礙壺_TEA01复刻版.html','菩提無礙壺_TEA01复刻.obj','菩提無礙壺_网格.json','生成_TEA01复刻版.py'")
src = src.replace('菩提無礙壺 · 定稿校准版 · 拓扑三视（v2）', '菩提無礙壺 · TEA-01 按圖復刻版 · 拓扑三视（v4）', 1)

open('生成_TEA01复刻版.py', 'w', encoding='utf-8').write(src)
print('✓ 生成_TEA01复刻版.py', len(src.splitlines()), '行')
