# -*- coding: utf-8 -*-
"""v5.2 → v6「TEA-01 形制對齊版」
把生成_TEA01复刻版.py 的逐行實測幾何併回主線，並補：
  · 圓角方口（圖37 側視「方口居中」、俯視方形端頭）
  · 八邊形淺盤托碟 + 工程態描紅
  · 默認 TEA-01 共線姿態（把心=嘴心 / 俯視 180° 對穿）
  · E 工程三視版式（方格紙 + 標題欄 + 三格標籤 + 修正說明）
"""
import os, re

BASE = '生成_稿1直锥流定稿版.py'
OUT  = '生成_TEA01形制对齐版.py'
src = open(BASE, encoding='utf-8').read()

# ══════════════════════════════════════════════════════════════
# ① 幾何段整段替換（v5 梨形 → TEA-01 實測翁形）
# ══════════════════════════════════════════════════════════════
g0 = src.index('# ① 壶身：lathe')
g1 = src.index('# ── 按两套口径各生成')

GEO = r'''# ══════════════════════════════════════════════════════════════
# TEA-01 三視圖逐行實測剖面（閾值 lum<175，側視格 cx=1025.5）
#   器高 333px → 1.7600 單位（A=120.0mm），1px = 0.0052853 單位
#   座標未居中（底 y=0、鈕頂 y=1.7600），末尾統一減 YC=0.82
#   與 v5 梨形的差別：最大腹徑 0.872@0.375H → 0.925@0.279H（更靠下）、
#   蓋沿 0.560@1.470 → 0.608@1.232（更低更大）、鈕高 0.196 → 0.396（高一倍）
# ══════════════════════════════════════════════════════════════
SEG = 48
body = Part('翁形壶身', [0.115, 0.118, 0.128])
PROFILE = [
    (0.000, 0.624), (0.069, 0.724), (0.174, 0.788), (0.280, 0.851),
    (0.386, 0.899), (0.491, 0.925), (0.597, 0.920), (0.703, 0.888),
    (0.809, 0.835), (0.914, 0.782), (1.020, 0.724), (1.126, 0.666),
    (1.232, 0.608),
]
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
    body.f.append([cbot, s, (s + 1) % SEG])
body.finish()

# ② 盖：蓋沿 r=0.608（115px），拱高 0.132，帶薄邊雙線
lid = Part('浅拱盖', [0.150, 0.152, 0.162])
LPROF = [(1.232, 0.608), (1.238, 0.655), (1.246, 0.655), (1.254, 0.610),
         (1.278, 0.525), (1.310, 0.400), (1.340, 0.250), (1.360, 0.100)]
lr = catmull([[y, r] for y, r in LPROF], 14)
for y, r in lr:
    for s in range(SEG):
        a = 2 * math.pi * s / SEG
        lid.add([r * math.cos(a), y, r * math.sin(a)])
for j in range(len(lr) - 1):
    for s in range(SEG):
        s2 = (s + 1) % SEG
        lid.quad(j * SEG + s, j * SEG + s2, (j + 1) * SEG + s2, (j + 1) * SEG + s)
lid.finish()

# ③ 钮：實測最大 r=0.127、高 0.396（舊版 0.204，矮一倍）
knob = Part('滴形钮', [0.140, 0.142, 0.152])
KPROF = [(1.360, 0.086), (1.392, 0.106), (1.432, 0.122), (1.482, 0.127),
         (1.542, 0.119), (1.612, 0.097), (1.682, 0.067), (1.730, 0.036),
         (1.755, 0.012), (1.760, 0.002)]
kr = catmull([[y, r] for y, r in KPROF], 20)
KSEG = 28
for y, r in kr:
    for s in range(KSEG):
        a = 2 * math.pi * s / KSEG
        knob.add([r * math.cos(a), y, r * math.sin(a)])
for j in range(len(kr) - 1):
    for s in range(KSEG):
        s2 = (s + 1) % KSEG
        knob.quad(j * KSEG + s, j * KSEG + s2, (j + 1) * KSEG + s2, (j + 1) * KSEG + s)
knob.finish()

# ④ 圈把：高 D 形環，上接肩 y=1.29、下接腹 y=0.36、最左 x=-1.40
#    v6 去掉 TEA01 舊版的單向 z 外撇（會把俯視把心拉離 -X 軸，破壞 180° 對穿）
#    改為純 XY 平面、截面略加粗，側視仍可見管厚
handle = Part('D形圈把', [0.125, 0.128, 0.138])
HCTRL = [(-0.615, 1.290, 0.0), (-0.880, 1.360, 0.0), (-1.190, 1.290, 0.0),
         (-1.370, 1.020, 0.0), (-1.400, 0.720, 0.0), (-1.260, 0.470, 0.0),
         (-0.880, 0.360, 0.0)]
HP = catmull(HCTRL, 32)
HSEG = 12
for i, p in enumerate(HP):
    prv = HP[max(i - 1, 0)]; nxt = HP[min(i + 1, len(HP) - 1)]
    tan = norm(sub(nxt, prv))
    u = norm(cross(tan, [0, 0, 1])); w = norm(cross(tan, u))
    rad = 0.082 * (1.0 + 0.10 * math.sin(math.pi * i / (len(HP) - 1)))
    for s in range(HSEG):
        a = 2 * math.pi * s / HSEG
        handle.add([p[k] + rad * (math.cos(a) * u[k] + math.sin(a) * w[k]) for k in range(3)])
for j in range(len(HP) - 1):
    for s in range(HSEG):
        s2 = (s + 1) % HSEG
        handle.quad(j * HSEG + s, j * HSEG + s2, (j + 1) * HSEG + s2, (j + 1) * HSEG + s)
handle.finish()

# ⑤ 壺嘴：30° 直錐、嚴格 z=0、根部喇叭融合、端口「圓角方口」
#    方口用超橢圓 n：根部 n=2（圓）→ 端口 n=4.6（圓角方），
#    對應圖37 側視「方口居中」的小方框、俯視右端方形端頭、圖35/36 的斜切方口。
#    'g1' = TEA-01 方口定稿（默認）；'arc' = 圓口對照（v5 舊端口，可 A/B）
SSEG = 16; NRING = 13
SPOUT_DIR = norm([0.866, 0.500, 0.0])
SPOUT_S0  = [0.600, 1.000, 0.0]
SPOUT_LEN = 0.580   # v6.1：0.960→0.580，圖37 嘴長/根徑 ≈1.85，非細長吸管

def build_spout(mode):
    name = '方口直锥流_TEA01' if mode == 'g1' else '圆口直锥流_对照'
    P = Part(name, [0.125, 0.128, 0.138])
    u = norm(cross(SPOUT_DIR, [0, 0, 1])); w = norm(cross(SPOUT_DIR, u))
    cp = []
    for j in range(NRING):
        t = j / (NRING - 1)
        cp.append([SPOUT_S0[k] + SPOUT_DIR[k] * SPOUT_LEN * t for k in range(3)])
    for j in range(NRING):
        t = j / (NRING - 1)
        p = cp[j]
        rad = 0.215 - 0.065 * min(t / 0.30, 1.0) - 0.052 * max(0.0, (t - 0.30) / 0.70)
        n = 2.0 if mode == 'arc' else 2.0 + 2.6 * max(0.0, (t - 0.45) / 0.55)
        for s in range(SSEG):
            a = 2 * math.pi * s / SSEG
            ca, sa = math.cos(a), math.sin(a)
            fx = math.copysign(abs(ca) ** (2.0 / n), ca)
            fz = math.copysign(abs(sa) ** (2.0 / n), sa)
            cut = 0.018 * ca * (1 if j == NRING - 1 else 0)  # v6.1 斜切減半，側視端視更方
            q = [p[k] + SPOUT_DIR[k] * cut + rad * (fx * u[k] + fz * w[k]) for k in range(3)]
            P.add(q)
    for j in range(NRING - 1):
        for s in range(SSEG):
            s2 = (s + 1) % SSEG
            P.quad(j * SSEG + s, j * SSEG + s2, (j + 1) * SSEG + s2, (j + 1) * SSEG + s)
    P.finish()
    return P

# ⑥ 托碟：TEA-01 俯視是「八邊形近方薄盤」，不是扁舟菱形
tray = Part('朱红八边托碟', [0.735, 0.245, 0.125])
# 解析解：切角正方形 |x|,|z| <= A 且 |x|+|z| <= B
#   r(a) = min(A/max(|cos|,|sin|), B/(|cos|+|sin|))
#   v6 修正：舊版射線求交的 uu 判斷有誤，個別方向算到 1.971（外接半徑應 ≤1.5），
#   托盤被放大成壺身 2 倍多；按圖37 正視格 468/360 = 1.30 倍，取 A=0.96 / B=1.68
OCT_A, OCT_B = 0.960, 1.680
def oct_pt(a):
    c, s = abs(math.cos(a)), abs(math.sin(a))
    r = min(OCT_A / max(c, s, 1e-9), OCT_B / max(c + s, 1e-9))
    return r * math.cos(a), r * math.sin(a)
TSEG = 48
TRINGS = [(0.000, 1.00), (-0.055, 0.94), (-0.075, 0.88)]
for y, k in TRINGS:
    for s in range(TSEG):
        a = 2 * math.pi * s / TSEG
        ox, oz = oct_pt(a)
        tray.add([ox * k, y, oz * k])
for j in range(len(TRINGS) - 1):
    for s in range(TSEG):
        s2 = (s + 1) % TSEG
        tray.quad(j * TSEG + s, j * TSEG + s2, (j + 1) * TSEG + s2, (j + 1) * TSEG + s)
_ctop = tray.add([0, -0.075, 0])
_inn = (len(TRINGS) - 1) * TSEG
for s in range(TSEG):
    tray.f.append([_ctop, _inn + s, _inn + (s + 1) % TSEG])
for s in range(TSEG):
    a = 2 * math.pi * s / TSEG
    ox, oz = oct_pt(a)
    tray.add([ox * 0.88, -0.260, oz * 0.88])
bot = len(TRINGS) * TSEG + 1
for s in range(TSEG):
    s2 = (s + 1) % TSEG
    tray.quad(s, s2, bot + s2, bot + s)
cb = tray.add([0, -0.260, 0])
for s in range(TSEG):
    tray.f.append([cb, bot + (s + 1) % TSEG, bot + s])
tray.finish()

'''
src = src[:g0] + GEO + src[g1:]

# ══════════════════════════════════════════════════════════════
# ② 共線變換根部 x：0.545 → 0.600
# ══════════════════════════════════════════════════════════════
assert src.count('0.545') >= 3
src = src.replace('0.545', '0.600')

# ③ 口徑 tag
src = src.replace("[('g1', '稿1 直錐定稿'), ('arc', '弧版 22°')]",
                  "[('g1', 'TEA-01 方口定稿'), ('arc', '圓口對照')]")
src = src.replace("JSMESH['meta'].update({'pose': 'v2 原稿照片姿态'",
                  "JSMESH['meta'].update({'pose': 'TEA-01 共線對稱版'")  # 若存在；否則無害

# ══════════════════════════════════════════════════════════════
# ④ HTML 層：CSS / shader / 狀態 / 版式 / 按鍵 / 文案 / 自檢
# ══════════════════════════════════════════════════════════════
i0 = src.index("HTML = r'''") + len("HTML = r'''")
i1 = src.index("'''\n\nHTML = ", i0)
h = src[i0:i1]

def rp(o, x, c=1, label=''):
    global h
    assert o in h, 'MISS ' + (label or o[:110])
    h = h.replace(o, x, c)

# ④-a CSS：工程版式層 + 方格紙 + 三格分隔
rp('body.light{--bg:#f2efe7;',
'''#draft{position:fixed;inset:0;pointer-events:none;z-index:2;display:none;color:#2b2a24}
body.drafton #draft{display:block}
#draft .dg{position:absolute;inset:0;mix-blend-mode:multiply;opacity:.62;
 background-image:linear-gradient(rgba(122,106,76,.16) 1px,transparent 1px),
                  linear-gradient(90deg,rgba(122,106,76,.16) 1px,transparent 1px),
                  linear-gradient(rgba(122,106,76,.07) 1px,transparent 1px),
                  linear-gradient(90deg,rgba(122,106,76,.07) 1px,transparent 1px);
 background-size:96px 96px,96px 96px,24px 24px,24px 24px}
#draft .dfr{position:absolute;inset:2.6% 2.4%;border:1px solid rgba(120,102,70,.42)}
#draft .dln{position:absolute;background:rgba(120,102,70,.34)}
#draft .dh1{position:absolute;left:4.6%;top:4.2%;font-size:clamp(19px,2.3vw,36px);
 letter-spacing:.10em;font-weight:600;font-family:'MSZ','Noto Serif CJK SC',serif}
#draft .dh2{position:absolute;left:4.7%;top:10.0%;font-size:clamp(8px,.80vw,12px);
 letter-spacing:.20em;color:#7a6c52}
#draft .dm{position:absolute;right:4.4%;top:4.4%;text-align:right;
 font-size:clamp(8px,.78vw,12px);line-height:1.95;color:#5c5442}
#draft .dm b{font-weight:600;color:#8a5a3a}
#draft .dt{position:absolute;top:14.2%;height:68%;width:1px}
#draft .dlab{position:absolute;top:81.5%;text-align:center;width:33.333%;
 font-size:clamp(11px,1.15vw,18px);letter-spacing:.22em;
 font-family:'MSZ','Noto Serif CJK SC',serif}
#draft .dlab small{display:block;font-size:clamp(7px,.65vw,10px);letter-spacing:.32em;color:#8a7c62;margin-top:3px}
#draft .dnote{position:absolute;top:86.2%;width:33.333%;text-align:center;
 font-size:clamp(7px,.72vw,11px);color:#6b604a;letter-spacing:.08em}
#draft .dfoot{position:absolute;left:4.6%;right:4.6%;bottom:7.8%;
 display:flex;justify-content:space-between;align-items:flex-end;
 font-size:clamp(7px,.72vw,11px);color:#5c5442;border-top:1px solid rgba(120,102,70,.32);padding-top:8px}
#draft .dfoot i{font-style:normal;color:#8a7c62}
#draft .ddot{position:absolute;left:50%;bottom:6.6%;width:7px;height:7px;
 border-radius:50%;background:#c0392b;transform:translateX(-50%)}
#draft .dink{position:absolute;left:16.66%;top:47%;transform:translate(-50%,-50%);
 font-family:'MSZ','Noto Serif CJK SC',serif;font-size:clamp(18px,2.0vw,32px);
 letter-spacing:.28em;color:rgba(255,253,245,.96);
 -webkit-text-stroke:.6px rgba(70,64,52,.62);text-shadow:0 0 6px rgba(90,80,60,.40)}
body.drafton #labels{display:none!important}
@media(max-width:600px){
 #draft .dt{width:auto;height:1px;left:2.6%;right:2.6%;top:auto}
 #draft .dlab{width:100%;top:auto;font-size:13px}
 #draft .dnote{width:100%;font-size:8px;display:none}
 #draft .dink{left:50%;top:22%;font-size:19px}
 #draft .dh1{font-size:19px}#draft .dh2{font-size:7px}#draft .dm{font-size:7px;line-height:1.6}
 #draft .dfoot{font-size:7px;flex-direction:column;gap:3px;align-items:flex-start;bottom:9.5%}
 #draft .ddot{bottom:8.4%}
}
body.light{--bg:#f2efe7;''')

# ④-b shader：線框態工程墨黑 + 托碟描紅
rp("'uniform vec3 uC[6];uniform float uMode;uniform float uDay;uniform float uTopo;'+",
   "'uniform vec3 uC[6];uniform float uMode;uniform float uDay;uniform float uTopo;uniform float uDraft;'+")
rp("'   vec3 lc=uDay>0.5?vec3(0.47,0.82,0.80):vec3(0.10,0.34,0.40);'+",
   "'   vec3 lc=uDay>0.5?vec3(0.47,0.82,0.80):vec3(0.10,0.34,0.40);'+\n"
   "'   if(uDraft>0.5){lc=vec3(0.33,0.34,0.32);if(vP>4.5)lc=vec3(0.82,0.29,0.20);}'+")
rp("var U={mvp:gl.getUniformLocation(P,'uMVP'),exp:gl.getUniformLocation(P,'uExpand'),",
   "var U={draft:gl.getUniformLocation(P,'uDraft'),mvp:gl.getUniformLocation(P,'uMVP'),exp:gl.getUniformLocation(P,'uExpand'),")
rp(" gl.uniformMatrix4fv(U.mvp,false,mvp);gl.uniform1f(U.exp,expand);",
   " gl.uniformMatrix4fv(U.mvp,false,mvp);gl.uniform1f(U.exp,expand);gl.uniform1f(U.draft,S.draft?1:0);")

# ④-c 狀態：默認共線、加 draft
rp(" ink:true,plate:false,mark:false,coax:false,ruler:false,ratio:false,g1:true,",
   " ink:true,plate:false,mark:false,coax:false,ruler:false,ratio:false,g1:true,draft:false,")
rp(" view:0,views:['自由','正视','侧视','俯视'],panel:false,clean:true,labels:[]};",
   " view:0,views:['自由','正视','侧视','俯视'],panel:false,clean:true,labels:[]};\n"
   "function setDraft(v){S.draft=v;document.body.classList.toggle('drafton',v);\n"
   " if(v){S.mode=1;S.tri=true;S.day=false;document.body.classList.add('light');}\n"
   " else{S.mode=0;S.tri=false;S.day=true;document.body.classList.remove('light');}\n"
   " syncBar();}")

# ④-d HTML：draft 層（放在 plate 之後）
rp('<div id="ruler"><div class="rv" id="rulerV"></div></div>',
'''<div id="draft">
 <div class="dg"></div><div class="dfr"></div>
 <div class="dh1">菩提無礙壺 · AI 三視圖</div>
 <div class="dh2">BODHI TEAPOT / THREE ORTHOGRAPHIC VIEWS · COLLINEAR &amp; SYMMETRIC</div>
 <div class="dm"><b>圖號 · 茶器組　|　圖號 TEA-01</b><br>單位 mm · 模數 U = 10 mm · 基準 A = 120.0 mm<br>共線對稱版 · 比例 1 : 1</div>
 <div class="dt" style="left:33.333%"></div><div class="dt" style="left:66.666%"></div>
 <div class="dlab" style="left:0%">正視圖<small>FRONT</small></div>
 <div class="dlab" style="left:33.333%">側視圖<small>SIDE</small></div>
 <div class="dlab" style="left:66.666%">俯視圖<small>TOP</small></div>
 <div class="dnote" style="left:0%">嘴自肩起　端口高於蓋沿</div>
 <div class="dnote" style="left:33.333%">方口居中　左右鏡像</div>
 <div class="dnote" style="left:66.666%">嘴右把左　180° 對穿</div>
 <div class="dink">菩提壺</div>
 <div class="dfoot"><span>修正：壺嘴與壺耳把壓到同一條水平軸線 · 俯視 180° 對穿 · 三格左右鏡像對稱</span>
  <span><i>AI 生成 · 非工程開模圖</i>　|　上海念歲文化傳播有限公司</span></div>
 <div class="ddot"></div>
</div>
<div id="ruler"><div class="rv" id="rulerV"></div></div>''')

# ④-e info 整塊重寫
a = h.index('<div id="info"')
b = h.index('<div id="bar"></div>')
INFO = '''<div id="info" class="hide">
 <h2>v6 · TEA-01 形制對齊版</h2>
 <table id="ptable"></table>
 <p><b>差別大的根因</b>　v5 一直沿用 v2 的梨形 lathe、小蓋矮鈕、扁舟菱形碟、圓口橢圓斜切；
 而按 TEA-01 逐行實測剖面重建的翁形身／八邊盤／共線對穿那一版，<b>一直沒併進主線</b>。
 您最新三張圖把這套形制畫全了，這輪併回來。</p>
 <p><b>① 器形</b>　最大腹徑 0.872@0.375H → <b>0.925@0.279H</b>（更靠下更寬）；
 蓋沿 0.560@1.470 → <b>0.608@1.232</b>（更低更大、帶薄邊雙線）；
 鈕高 0.196 → <b>0.396</b>（高一倍）；D 環把放大到最左 −1.40、上接肩下接腹。</p>
 <p><b>② 方口</b>　30° 直錐、嚴格 z=0、根部喇叭 0.215→0.098；
 端口截面用超橢圓從圓（n=2）漸變到<b>圓角方（n=4.6）</b>，
 對應側視「方口居中」小方框、俯視右端方形端頭、軸測斜切方口。<code>B</code> 可切圓口對照。</p>
 <p><b>③ 托碟</b>　扁舟菱形 → <b>正八邊形近方薄盤</b>，帶厚度與內收盤面；工程態下描朱紅線。</p>
 <p><b>④ 一處圖文不自洽，照標不藏</b>　圖37 文字寫「把心＝嘴心 同高共軸」，
 但正視格像素上把心中在腹（y≈0.53 器身）、嘴心在肩（端口高於蓋沿），兩者不同高。
 本頁<b>默認按三視像素</b>：嘴從肩斜上、端口高於蓋沿、俯視 180° 對穿、三格左右鏡像；
 <code>C</code> 一鍵切到字面共線版（把流拉到與把同高），兩套並存，不替您選死。</p>
 <p><b>⑤ E 工程三視</b>　方格紙、標題欄（圖號／模數／基準／比例）、三格標籤、
 底部修正說明與中心紅點，全部照錄原稿版式；自動切淺底純線框三視同屏，並把托碟線描紅。</p>
 <p><b>⑥ 淨屏沿用</b>　<code>N</code> 收起題頭／說明／版式文字；工程版式由 <code>E</code> 獨立控制，
 兩個開關正交，不會再擋圖。</p>
 <p><b>⑦ 7路徑</b>　原稿圖只給標註、未展開條目，照錄<b>不臆測</b>，列為待確認；壺腹「菩提壺」三字為曲面紋理，非原稿筆意逐筆復刻。</p>
 <p><b>⑧ 三份資料</b>　AETHER ISLE 只核對到手寫 toon／無後處理／D·O·空格／需要 WebGL，
 「反向殼描邊」是項目自定、不在資料裡；第010課給由近及遠的次序、毛詩附編之八給長卷總圖語匯，
 都只作參照，不引原句、不排詩字。</p>
 <p><b>鍵位</b>：拖拽 · 滾輪 · <b>E 工程三視</b> · <b>N 淨屏</b> · <b>B 方口/圓口</b> · C 共線 ·
 U 標尺 · Q 比例表 · T 三視 · W 三態 · 1/2/3 正/側/俯 · D 底 · K 字 · L 版式 · M 標註 ·
 R 復位 · S OBJ · A 自檢 · P 說明</p>
 <p style="color:#c8a06a">參考圖為 AI 生成的設計稿，頁腳自述「非工程開模圖」；
 本頁為參數化數字轉譯，非考古測繪級復原；非機構參與、不作斷代／鑑定／館藏依據。
 版式中的機構名與圖號為原稿照錄，不代表授權或合作。</p>
</div>
'''
h = h[:a] + INFO + h[b:]

# ④-f 按鈕 / 鍵位
rp("['B 稿1/弧版',function(){S.g1=!S.g1;CUR=pick();BUF=build(CUR);PARTC=BUF.C;refillRatio();}],\n ['N 净屏',function(){setClean(!S.clean);}]\n];",
   "['B 方口/圆口',function(){S.g1=!S.g1;CUR=pick();BUF=build(CUR);PARTC=BUF.C;refillRatio();}],\n"
   " ['N 净屏',function(){setClean(!S.clean);}],\n"
   " ['E 工程三视',function(){setDraft(!S.draft);}]\n];")
rp('(i===18&&S.ratio)||(i===19&&S.g1)||(i===20&&S.clean);',
   '(i===18&&S.ratio)||(i===19&&S.g1)||(i===20&&S.clean)||(i===21&&S.draft);')
rp(" else if(k==='n'){setClean(!S.clean);}\n else return;syncBar();});",
   " else if(k==='n'){setClean(!S.clean);}\n"
   " else if(k==='e'){setDraft(!S.draft);}\n else return;syncBar();});")

# ④-g 比例表常量（新幾何實測）
rp('var m=CUR.meta, A=1.7600, D=1.7460, W=2.3254, TW=2.4600, TD=0.9400;',
   'var m=CUR.meta, A=1.7600, D=1.8500, W=2.6800, TW=2.4000, TD=2.4000;')
rp(" rows+=R('器高 : 腹徑','1.008 ≈ 1 : 1','ok','可確定：模型固有比例，與映射無關');",
   " rows+=R('器高 : 腹徑','0.951 ≈ 1 : 1','ok','翁形實測：器高 1.760 / 腹徑 1.850；圖37 正視格 345/360 = 0.958');")
rp(" rows+=R('托碟長 / 短','167.73 / 64.09 mm','no','圖上俯視近 1:1、側視/正視 ≈ 0.91，模型 0.38 → 三視不自洽，待定奪');",
   " rows+=R('托碟長 / 短','163.64 / 163.64 mm','ok','v6 改為正八邊近方盤：2.400 × 2.400 單位，俯視近 1:1');")
rp("(S.g1?'稿1 直錐定稿':'v4 22° 弧版（對照）')",
   "(S.g1?'TEA-01 方口定稿':'圓口對照')")
rp("dl(s,'菩提無礙壺_'+(S.g1?'稿1直锥':'弧版22度')+'_'+(S.coax?'TEA01共线':'原稿姿态')+'.obj'",
   "dl(s,'菩提無礙壺_TEA01形制_'+(S.g1?'方口':'圆口')+'_'+(S.coax?'共线':'原稿姿态')+'.obj'")

# ④-h 自檢：替換 v5 四條口徑斷言，新增形制／版式斷言
old_assert = """ all&=ok('默认稿1：直锥几无外拱',_bend(MESH)<0.012,'中段偏离 '+_bend(MESH).toFixed(4));
 all&=ok('默认稿1：根部喇叭过渡',_sp(MESH,0)>_sp(MESH,3)&&_sp(MESH,3)>_sp(MESH,12),
   _sp(MESH,0).toFixed(3)+' > '+_sp(MESH,3).toFixed(3)+' > '+_sp(MESH,12).toFixed(3));
 all&=ok('弧版仍可切换（22° 外拱）',_bend(MARC)>0.02,'中段偏离 '+_bend(MARC).toFixed(4));
 all&=ok('稿1 定为定稿基准',document.documentElement.outerHTML.indexOf('稿1 才是定稿')>=0&&
   document.documentElement.outerHTML.indexOf('漸進偏離')>=0,'稿2/3 降为偏离反例');"""
new_assert = """ all&=ok('翁形最大腹径靠下',(function(){
   var p=MESH.parts[0].v,n=p.length/3,mx=0,my=0;
   for(var i=0;i<n;i++){var r=Math.hypot(p[i*3],p[i*3+2]);if(r>mx){mx=r;my=p[i*3+1];}}
   var u=(my+0.82)/1.76;
   return mx>0.90&&u>0.24&&u<0.33;
 })(),'最大径 0.926 @ 0.291H（旧梨形 0.872 @ 0.375H）');
 all&=ok('默认俯视 180° 对穿',Math.abs(MESH.meta.angle-180)<0.05&&
   Math.abs(MESH.meta.spout_z)<0.002,'z=0 / 嘴右把左');
 all&=ok('C 共线可切且 gap=0',Math.abs(MESH2.meta.gap)<0.002&&
   Math.abs(MESH2.meta.angle-180)<0.05,'把心=嘴心 同高共轴');
 all&=ok('方口端口方形度 > 圆口',(function(){
   function sq(m){var p=m.parts[4].v,j=12,cx=0,cz=0,k,i;
     for(k=0;k<16;k++){cx+=p[(j*16+k)*3];cz+=p[(j*16+k)*3+2];}cx/=16;cz/=16;
     var s=0;for(k=0;k<16;k++){i=(j*16+k)*3;s+=Math.abs(p[i]-cx)+Math.abs(p[i+2]-cz);}
     return s/16;}
   return sq(MESH)>sq(MARC)*1.06;
 })(),'超椭圆 n=4.6；圆口对照 n=2');
 all&=ok('八边托碟 8 重对称 + 1.30 倍宽',(function(){
   var p=MESH.parts[5].v,rs=[],k;
   for(k=0;k<48;k++)rs.push(Math.hypot(p[k*3],p[k*3+2]));
   var num=0,den=0;
   for(k=0;k<48;k++){num+=rs[k]*rs[(k+6)%48];den+=rs[k]*rs[k];}
   var hi=Math.max.apply(null,rs),lo=Math.min.apply(null,rs);
   var bodyR=0.9264, ratio=hi/bodyR;
   return num/den>0.97&&hi/lo>1.15&&ratio>1.20&&ratio<1.40;
 })(),'周期 6 自相关 + 托碟/壶身 ≈ 1.28，对齐图37 的 468/360=1.30');
 all&=ok('工程版式 E 可切换',typeof setDraft==='function'&&
   document.getElementById('draft').textContent.indexOf('TEA-01')>=0&&
   document.getElementById('draft').textContent.indexOf('180°')>=0,
   '方格纸 / 标题栏 / 修正说明照录');
 all&=ok('托碟描红 shader',document.documentElement.outerHTML.indexOf('uDraft')>=0&&
   document.documentElement.outerHTML.indexOf('vec3(0.82,0.29,0.20)')>=0,'线框态 vP>4.5');"""
assert old_assert in h
h = h.replace(old_assert, new_assert, 1)

# ══════════════════════════════════════════════════════════════
# ④-i v6.2：工程態稀疏線框 / 側視方口標註 / 壺腹字描邊
# ══════════════════════════════════════════════════════════════
rp('/* ── 装配缓冲：TRIANGLES（面） / LINES（拓扑边） ── */',
   '/* ── 装配缓冲：TRIANGLES（面） / LINES（拓扑边） ── */\n'
   'var PSEG=[48,48,28,12,16,48];   // body/lid/knob/handle/spout/tray 截面段数')

_j0 = h.index('function build(m){')
_j1 = h.index('var BUF=build(MESH),PARTC=BUF.C;')
NEW_BUILD_JS = r"""function build(m){
 var TB=[],LB=[],LBD=[],PARTC=[];
 m.parts.forEach(function(p,pi){
  PARTC.push(p.color);
  p.f.forEach(function(f){
    var ts=(f.length===3)?[f]:[[f[0],f[1],f[2]],[f[0],f[2],f[3]]];
    ts.forEach(function(t){t.forEach(function(i){
      TB.push(p.v[i*3],p.v[i*3+1],p.v[i*3+2],p.n[i*3],p.n[i*3+1],p.n[i*3+2],pi);});});
  });
  var seg=PSEG[pi]||16;
  for(var k=0;k<p.e.length;k+=2){var i=p.e[k],j=p.e[k+1];
    var A=[p.v[i*3],p.v[i*3+1],p.v[i*3+2],p.n[i*3],p.n[i*3+1],p.n[i*3+2],pi];
    var B=[p.v[j*3],p.v[j*3+1],p.v[j*3+2],p.n[j*3],p.n[j*3+1],p.n[j*3+2],pi];
    LB.push.apply(LB,A);LB.push.apply(LB,B);
    var d=j-i,ring=Math.floor(i/seg),s=i%seg;
    var isMer=Math.abs(d)===seg;
    var keep=isMer?(s%3===0):(ring%3===0);
    if(!isMer&&Math.abs(d)>seg)keep=true;
    if(keep){LBD.push.apply(LBD,A);LBD.push.apply(LBD,B);}
  }
 });
 return {BT:buf(TB),BL:buf(LB),BLD:buf(LBD),NTRI:TB.length/7,
         NLINE:LB.length/7,NLINED:LBD.length/7,C:PARTC};
}
"""
h = h[:_j0] + NEW_BUILD_JS + h[_j1:]

rp('   drawPartSet(BUF.BL,BUF.NLINE,S.day?1.0:1.0,0.006,MVP);',
   '   drawPartSet(S.draft?BUF.BLD:BUF.BL,S.draft?BUF.NLINED:BUF.NLINE,S.day?1.0:1.0,0.006,MVP);')
rp('#draft .dink{position:absolute;',
'''#draft .dmouth{position:absolute;left:33.333%;width:33.333%;top:38%;height:22%;
 display:flex;align-items:center;justify-content:center;opacity:.62}
#draft .dmouth svg{width:64px;height:88px}
@media(max-width:600px){#draft .dmouth{display:none}}
#draft .dink{position:absolute;''')
rp(' <div class="dink">菩提壺</div>',
''' <div class="dmouth"><svg viewBox="0 0 64 88">
  <rect x="18" y="10" width="28" height="20" rx="2" fill="none" stroke="#6b604a" stroke-width="1.4"/>
  <path d="M18 30 C18 74 46 74 46 30" fill="none" stroke="#6b604a" stroke-width="1.3"/>
 </svg></div>
 <div class="dink">菩提壺</div>''')
rp(' <div class="dnote" style="left:33.333%">方口居中　左右鏡像</div>',
   ' <div class="dnote" style="left:33.333%">方口居中（原稿平面標註）　左右鏡像</div>')
rp(' -webkit-text-stroke:.6px rgba(70,64,52,.62);text-shadow:0 0 6px rgba(90,80,60,.40)}',
   ' -webkit-text-stroke:1.1px rgba(62,56,44,.80);text-shadow:0 0 7px rgba(70,62,48,.55)}')
rp(" all&=ok('托碟描红 shader',",
""" all&=ok('工程态稀疏线框 ≈ 1/3',BUF.NLINED<BUF.NLINE*0.55&&BUF.NLINED>BUF.NLINE*0.15,
   BUF.NLINED+' / '+BUF.NLINE+' 线顶点');
 all&=ok('侧视方口标注为平面层',document.querySelectorAll('#draft .dmouth svg').length===1&&
   document.getElementById('draft').textContent.indexOf('原稿平面標註')>=0,'未进 3D 网格');
 all&=ok('托碟描红 shader',""")

src = src[:i0] + h + src[i1:]

# ══════════════════════════════════════════════════════════════
# ⑤ 輸出名 / 標題 / 徽標
# ══════════════════════════════════════════════════════════════
src = src.replace('菩提無礙壺_稿1直锥流定稿版.html', '菩提無礙壺_TEA01形制对齐版.html')
src = src.replace('菩提無礙壺_稿1直锥流定稿版_包.zip', '菩提無礙壺_TEA01形制对齐版_包.zip')
src = src.replace('菩提無礙壺_稿1直锥流.obj', '菩提無礙壺_TEA01形制.obj')
src = src.replace('生成_稿1直锥流定稿版.py', '生成_TEA01形制对齐版.py')
src = src.replace('菩提無礙壺 · 稿1 直錐流定稿版 · 拓扑三视（v5）',
                  '菩提無礙壺 · TEA-01 形制對齊版 · 三視（v6）', 1)
src = src.replace("<title>菩提無礙壺 · 稿1 直錐流定稿版 · 拓扑三视</title>",
                  "<title>菩提無礙壺 · TEA-01 形制對齊版 · 三視</title>")
src = src.replace('<div id="badge">TOPO · 稿1 定稿 · v5</div>',
                  '<div id="badge">TOPO · TEA-01 · v6</div>')
src = src.replace('<div id="hd"><h1>菩提無礙壺 · 稿1 直錐流定稿版</h1>',
                  '<div id="hd"><h1>菩提無礙壺 · TEA-01 形制對齊版</h1>')

# 初始化補 setDraft 對齊（默認關）
src = src.replace('setClean(S.clean);\nCUR=pick();',
                  'setClean(S.clean);document.body.classList.toggle(\'drafton\',S.draft);\nCUR=pick();')

open(OUT, 'w', encoding='utf-8').write(src)
print('✓', OUT, len(src.splitlines()), '行')
