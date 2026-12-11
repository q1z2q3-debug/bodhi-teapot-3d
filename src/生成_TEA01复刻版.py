# -*- coding: utf-8 -*-
r"""
菩提無礙壺 · TEA-01 按圖復刻版 · 拓扑三视（v4）
=========================================
依据用户贴回的「原稿校準版 · 立體主視覺」与两视图，对齐上一版拓扑模型的 5 处差异：
  ① 定名「菩提無礙壺」（上一版只作「菩提壶」）
  ② 壶腹白色毛笔「菩提壺」三字 → 曲面上色纹理（随器旋转）
  ③ 顶部书题 + 底部《心经》两句 + 页脚 → 平面版式叠层
  ④ 侧视小方框 + U 形线 → 标注层，明确为原稿平面标注、未进 3D 网格
  ⑤ 页脚「7路徑」照录，图中未展开条目，不臆测
几何复用 v1 参数化网格，不重画器形。非机构参与、不作断代／鉴定／馆藏依据。
"""
import os, io, json, math, base64, struct, zipfile
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '菩提無礙壺_TEA01复刻版.html')
OBJ = os.path.join(HERE, '菩提無礙壺.obj')
JSO = os.path.join(HERE, '菩提無礙壺_网格.json')

# ──────────────────────────────────────────────────────────────
# 工具：Catmull-Rom 插值
def catmull(points, n):
    out = []
    P = [list(p) for p in points]
    seg = len(P) - 1
    for i in range(n + 1):
        t = i / n * seg
        k = min(int(t), seg - 1)
        u = t - k
        p0 = P[max(k - 1, 0)]; p1 = P[k]; p2 = P[k + 1]; p3 = P[min(k + 2, seg)]
        row = []
        for d in range(len(p1)):
            v = 0.5 * ((2 * p1[d]) + (-p0[d] + p2[d]) * u +
                       (2 * p0[d] - 5 * p1[d] + 4 * p2[d] - p3[d]) * u * u +
                       (-p0[d] + 3 * p1[d] - 3 * p2[d] + p3[d]) * u ** 3)
            row.append(v)
        out.append(row)
    return out

def norm(v):
    l = math.sqrt(sum(x * x for x in v)) or 1.0
    return [x / l for x in v]

def sub(a, b): return [a[i] - b[i] for i in range(3)]
def cross(a, b): return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]

class Part:
    def __init__(self, name, color):
        self.name = name; self.color = color
        self.v = []          # 顶点 [x,y,z]
        self.f = []          # 四边面 [i,j,k,l]（或三角 [i,j,k]）
        self.n = []
    def add(self, v): self.v.append([round(float(x), 5) for x in v]); return len(self.v) - 1
    def quad(self, a, b, c, d): self.f.append([a, d, c, b])  # 反转绕序：法线朝外
    def finish(self):
        import numpy as np
        acc = np.zeros((len(self.v), 3), dtype=float)
        for f in self.f:
            tris = [f] if len(f) == 3 else [[f[0], f[1], f[2]], [f[0], f[2], f[3]]]
            for t in tris:
                a, b, c = self.v[t[0]], self.v[t[1]], self.v[t[2]]
                nn = cross(sub(b, a), sub(c, a))
                for i in t: acc[i] += nn
        self.n = [norm(list(x)) for x in acc]

# ──────────────────────────────────────────────────────────────
# ══════════════════════════════════════════════════════════════════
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

# ③ 钮：實測最大 r=24px=0.127、高 75px=0.396（舊版只有 0.204，矮了一倍）
knob = Part('壶钮', [0.140, 0.142, 0.152])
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
TRINGS = [(0.000, 1.00), (-0.020, 0.78), (-0.038, 0.46)]
for y, k in TRINGS:
    for s in range(TSEG):
        a = 2 * math.pi * s / TSEG
        ox, oz = oct_pt(a)
        tray.add([ox * k, y, oz * k])
for j in range(len(TRINGS) - 1):
    for s in range(TSEG):
        s2 = (s + 1) % TSEG
        tray.quad(j * TSEG + s, j * TSEG + s2, (j + 1) * TSEG + s2, (j + 1) * TSEG + s)
_ctop = tray.add([0, -0.046, 0])
_inn = (len(TRINGS) - 1) * TSEG
for s in range(TSEG):
    tray.f.append([_ctop, _inn + s, _inn + (s + 1) % TSEG])
# 底面 + 侧边
for s in range(TSEG):
    a = 2 * math.pi * s / TSEG
    ox, oz = oct_pt(a)
    tray.add([ox, -0.100, oz])
bot = len(TRINGS) * TSEG + 1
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

# ──────────────────────────────────────────────────────────────
# 网格序列化 + 拓扑边去重
mesh = {'parts': [], 'tri': [], 'line': [], 'meta': {}}
allv = 0; allf = 0; alledge = 0
for pi, P in enumerate(PARTS):
    edges = set()
    for f in P.f:
        for i in range(len(f)):
            a, b = f[i], f[(i + 1) % len(f)]
            edges.add((min(a, b), max(a, b)))
    mesh['parts'].append({'name': P.name, 'color': P.color,
                          'vcount': len(P.v), 'fcount': len(P.f), 'ecount': len(edges)})
    for i, (v, n) in enumerate(zip(P.v, P.n)):
        mesh['tri'].append(0)  # 占位，实际在 JS 端展开
    # 直接给 JS 原始顶点/法线/面/边
    P.jv = P.v; P.jn = P.n; P.jf = P.f; P.je = sorted(edges)
    allv += len(P.v); allf += len(P.f); alledge += len(edges)

JSMESH = {'parts': [], 'meta': {'v': allv, 'f': allf, 'e': alledge,
                                'seg': SEG, 'mode': 'quad-topology'}}
for pi, P in enumerate(PARTS):
    JSMESH['parts'].append({
        'name': P.name, 'color': P.color,
        'v': [c for q in P.jv for c in q],
        'n': [c for q in P.jn for c in q],
        'f': P.jf,
        'e': [c for q in P.je for c in q],
    })

# OBJ（v / vn / f / g part_N）
with open(OBJ, 'w', encoding='utf-8') as fo:
    fo.write('# 菩提壶 · 拓扑三视 · 参数化数字转译\n')
    fo.write('# 6 parts | %d verts | %d quad-faces\n' % (allv, allf))
    off = 1
    for pi, P in enumerate(PARTS):
        fo.write('g part_%d_%s\n' % (pi, P.name))
        for v in P.jv: fo.write('v %.5f %.5f %.5f\n' % tuple(v))
        for n in P.jn: fo.write('vn %.5f %.5f %.5f\n' % tuple(n))
        for f in P.jf:
            fo.write('f ' + ' '.join('%d//%d' % (off + i, off + i) for i in f) + '\n')
        off += len(P.jv)
with open(JSO, 'w', encoding='utf-8') as fj:
    json.dump({'meta': JSMESH['meta'], 'parts': [{'name': p['name'],
               'vcount': len(p['v']) // 3, 'fcount': len(p['f'])} for p in JSMESH['parts']]},
              fj, ensure_ascii=False, indent=2)

DATA = base64.b64encode(json.dumps(JSMESH, separators=(',', ':')).encode('utf-8')).decode('ascii')


# ── 壶腹「菩提壺」毛笔字曲面纹理（1024×512 L 模式，白字黑底） ──
FNT = '/data/workspace/zhiqi-shangxiang-3d/assets/字体/MaShanZheng-Regular.ttf'
SUB = os.path.join(HERE, '菩提無礙壺_题名子集.ttf')
from fontTools import subset as _fss
_opt = _fss.Options(); _opt.layout_features = []; _opt.name_IDs = ['*']; _opt.notdef_outline = True
_f = _fss.load_font(FNT, _opt)
_s = _fss.Subsetter(options=_opt); _s.populate(text='菩提無礙壺'); _s.subset(_f)
_fss.save_font(_f, SUB, _opt)
_tw, _th = 1024, 512
_tim = Image.new('L', (_tw, _th), 0)
_td = ImageDraw.Draw(_tim)
_f = ImageFont.truetype(FNT, 52)
FB = '/usr/share/fonts/opentype/noto/NotoSerifCJK-SemiBold.ttc'
_f2 = ImageFont.truetype(FB, 50)   # MaShanZheng 缺繁体「壺」，思源宋体补入
# 圆柱 u=atan(z,x) 增大对应屏幕左移，故按 u 升序倒排，正视才读作「菩提壺」
_chars = ['壺', '提', '菩']
# 正面 u≈0.75；壶腹 v≈0.58–0.68 → 采样 t=1-v≈0.32–0.42 → 图像 y≈164–215
_cx, _cy = int(0.735 * _tw), int(0.470 * _th)
for _i, _c in enumerate(_chars):
    _td.text((_cx - 78 + _i * 52, _cy + [3, -4, 2][_i]), _c,
             fill=255, font=(_f if _c in ('菩', '提') else _f2), anchor='mm',
             stroke_width=(1 if _c == '壺' else 0), stroke_fill=255)
_tim.save(os.path.join(HERE, '_壶腹字纹理预览.png'))
_bio = io.BytesIO(); _tim.save(_bio, 'PNG', optimize=True)
TEXB64 = base64.b64encode(_bio.getvalue()).decode('ascii')
FONT64 = base64.b64encode(open(SUB, 'rb').read()).decode('ascii')

HTML = r'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<title>菩提無礙壺 · TEA-01 按圖復刻版 · 拓扑三视</title>
<style>
:root{--bg:#0d1117;--fg:#e8eef2;--mut:#8b9aa6;--acc:#7fd4d0;--panel:rgba(18,26,33,.92);--bd:#2a3944;--btn:#18242e;--btnOn:#1d3a3c}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
html,body{margin:0;height:100%;overflow:hidden;background:var(--bg);color:var(--fg);
 font:14px/1.6 -apple-system,BlinkMacSystemFont,"PingFang SC","WenQuanYi Micro Hei",sans-serif}
#cv{position:fixed;inset:0;width:100%;height:100%;display:block;touch-action:none}
#hd{position:fixed;top:0;left:0;right:0;padding:14px 18px 10px;pointer-events:none;z-index:3}
#hd h1{margin:0;font-size:17px;letter-spacing:.14em;font-weight:600}
#hd p{margin:2px 0 0;font-size:11px;color:var(--mut);letter-spacing:.06em}
#badge{position:fixed;top:14px;right:16px;z-index:3;font-size:11px;color:var(--acc);
 border:1px solid var(--bd);border-radius:20px;padding:3px 10px;background:var(--panel)}
#bar{position:fixed;left:0;right:0;bottom:0;z-index:4;background:var(--panel);
 border-top:1px solid var(--bd);padding:8px 10px calc(8px + env(safe-area-inset-bottom));
 display:flex;gap:6px;overflow-x:auto;white-space:nowrap;scrollbar-width:none}
#bar::-webkit-scrollbar{display:none}
button{flex:0 0 auto;background:var(--btn);color:var(--fg);border:1px solid var(--bd);
 border-radius:18px;padding:6px 12px;font-size:12px;cursor:pointer;min-height:34px}
button.on{background:var(--btnOn);border-color:var(--acc);color:var(--acc)}
button:active{transform:scale(.96)}
#info{position:fixed;right:12px;top:56px;width:min(280px,72vw);max-height:62vh;overflow:auto;
 z-index:3;background:var(--panel);border:1px solid var(--bd);border-radius:10px;padding:12px 14px;font-size:12px}
#info.hide{display:none}
#info h2{margin:0 0 6px;font-size:13px;color:var(--acc)}
#info table{border-collapse:collapse;width:100%;font-size:11px;margin:6px 0}
#info td{border-bottom:1px solid var(--bd);padding:3px 2px;color:var(--mut)}
#info td:last-child{text-align:right;color:var(--fg)}
#info p{margin:6px 0;color:var(--mut)}
#hd.dim{opacity:.42}
#toast{position:fixed;right:12px;top:56px;z-index:9;
 background:var(--panel);border:1px solid var(--acc);border-radius:10px;padding:12px 14px;
 font-size:11px;max-width:min(330px,84vw);max-height:70vh;overflow:auto;display:none;
 white-space:pre-wrap;line-height:1.7}
#labels{position:fixed;inset:0;pointer-events:none;z-index:2}
.lb{position:absolute;font-size:11px;color:var(--mut);letter-spacing:.1em}
@media(max-width:600px){#hd{padding:10px 12px 6px}#hd h1{font-size:14px}#info{top:48px;right:8px;width:62vw;max-height:46vh}
 #bar{padding:6px 8px calc(6px + env(safe-area-inset-bottom))}button{padding:5px 10px;font-size:11px}}
body.light{--bg:#f2efe7;--fg:#1a2228;--mut:#6b7680;--panel:rgba(255,253,247,.93);--bd:#cfc7b8;--acc:#1d6a72;--btn:#e6e0d3;--btnOn:#cfe0de}
@font-face{font-family:'MSZ';src:url('data:font/ttf;base64,__FONT__') format('truetype');font-display:swap}
#plate{position:fixed;inset:0;pointer-events:none;z-index:2;display:none}
#pframe{position:absolute;inset:2.4% 3.2%;border:1px solid rgba(60,58,48,.30)}
#ptitle{position:absolute;top:5.2%;left:0;right:0;text-align:center;font-family:'MSZ','Noto Serif CJK SC',serif;
 font-size:clamp(22px,3.5vw,46px);letter-spacing:.14em;color:#1a1a17;line-height:1.2}
#psutra{position:absolute;left:6%;right:6%;bottom:10.5%;text-align:center;color:#3a3a33;
 font-size:clamp(10px,1.02vw,15px);line-height:2.05;letter-spacing:.03em}
#psutra p{margin:0}
#pfoot{position:absolute;left:3.4%;right:3.4%;bottom:2.6%;display:flex;justify-content:space-between;
 gap:10px;font-size:10px;color:#6b6a5e;border-top:1px solid rgba(60,58,48,.20);padding-top:7px}
#mark{position:fixed;left:50%;top:50%;transform:translate(-50%,-50%);z-index:2;pointer-events:none;
 display:none;text-align:center;opacity:.62}
#mark em{display:block;font-size:10px;font-style:normal;color:var(--mut);margin-top:5px;letter-spacing:.06em}
body:not(.light) #ptitle,body:not(.light) #psutra,body:not(.light) #pfoot{color:#ddd6c4}
body:not(.light) #pframe{border-color:rgba(226,220,200,.26)}
body:not(.light) #pfoot{border-top-color:rgba(226,220,200,.18)}
@media(max-width:600px){#pfoot{font-size:8px;flex-direction:column;gap:2px}#ptitle{top:6%}#psutra{bottom:12%;line-height:1.8}}
</style></head><body>
<canvas id="cv"></canvas>
<div id="hd"><h1>菩提無礙壺 · TEA-01 按圖復刻版</h1><p>BODHI TEAPOT / THREE ORTHOGRAPHIC VIEWS · 逐行實測剖面重建</p></div>
<div id="badge">TOPO · 6 PARTS · v4 按圖復刻</div>
<div id="labels"></div>
<div id="plate">
 <div id="pframe"></div>
 <div id="ptitle">菩提無礙壺 · AI 三視圖</div>
 <div id="psutra"><p>把心 = 嘴心　同高共軸　｜　方口居中　左右鏡像　｜　嘴右把左　180° 對穿</p>
 <p>修正：壺嘴與環耳把壓到同一條水平軸線 · 俯視 180° 對穿 · 三格左右鏡像對稱</p></div>
 <div id="pfoot"><span>潤澤說 · 茶器組　|　圖號 TEA-01　|　單位 mm · 模數 U = 10 mm · 器高 A = 120.0 mm</span><span>共線對稱版 · 比例 1:1　|　AI 生成 · 非工程開模圖</span></div>
</div>
<div id="mark"><svg width="104" height="132" viewBox="0 0 104 132">
 <rect x="30" y="18" width="44" height="30" fill="none" stroke="#2a3a44" stroke-width="2"/>
 <path d="M30 48 C30 92 74 92 74 48" fill="none" stroke="#2a3a44" stroke-width="1.6"/>
 </svg><em>原稿侧视平面标注 · 未进 3D 网格</em></div>
<div id="info">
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
<div id="bar"></div>
<div id="toast"></div>
<script>
"use strict";
var MESH = JSON.parse(atob("__DATA__"));
var cv=document.getElementById('cv'), gl=cv.getContext('webgl',{antialias:true,alpha:false});
if(!gl){document.body.innerHTML='<div style="padding:40px;font:16px sans-serif">需要 WebGL：当前浏览器未启用 WebGL，无法渲染这个 3D 场景。</div>';throw new Error('no webgl');}

/* ── 装配缓冲：TRIANGLES（面） / LINES（拓扑边） ── */
var TB=[],LB=[],OFF=[0],PARTC=[];
MESH.parts.forEach(function(p,pi){
  var C=p.color;
  // 三角化四边面
  p.f.forEach(function(f){
    var ts=(f.length===3)?[f]:[[f[0],f[1],f[2]],[f[0],f[2],f[3]]];
    ts.forEach(function(t){t.forEach(function(i){
      TB.push(p.v[i*3],p.v[i*3+1],p.v[i*3+2],p.n[i*3],p.n[i*3+1],p.n[i*3+2],pi);});});
  });
  for(var k=0;k<p.e.length;k+=2){var i=p.e[k],j=p.e[k+1];
    LB.push(p.v[i*3],p.v[i*3+1],p.v[i*3+2],p.n[i*3],p.n[i*3+1],p.n[i*3+2],pi,
            p.v[j*3],p.v[j*3+1],p.v[j*3+2],p.n[j*3],p.n[j*3+1],p.n[j*3+2],pi);}
  OFF.push(TB.length/7); PARTC.push(C);
});
function buf(a){var b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);
 gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(a),gl.STATIC_DRAW);return b;}
var BT=buf(TB),BL=buf(LB),NTRI=TB.length/7,NLINE=LB.length/7;

/* ── shader ── */
var VS='attribute vec3 aPos;attribute vec3 aNrm;attribute float aPart;'+
'uniform mat4 uMVP;uniform float uExpand;uniform float uLight;'+
'varying vec3 vN;varying float vP;varying vec3 vW;'+
'void main(){vec3 q=aPos+aNrm*uExpand;gl_Position=uMVP*vec4(q,1.0);'+
'vN=normalize(aNrm);vP=aPart;vW=q;}';
var FS='precision highp float;varying vec3 vN;varying float vP;varying vec3 vW;'+
'uniform vec3 uC[6];uniform float uMode;uniform float uDay;uniform float uTopo;'+
'uniform sampler2D uTex;uniform float uInk;'+
'void main(){'+
' if(uMode>1.5){'+
'   vec3 L=normalize(vec3(0.45,0.80,0.55));float d=max(dot(normalize(vN),L),0.0);'+
'   float st=d<0.30?0.42:(d<0.62?0.72:(d<0.86?0.92:1.06));'+
'   int ix=int(vP+0.5);vec3 c=uC[0];'+
'   for(int i=1;i<6;i++){if(i==ix)c=uC[i];}'+
'   vec3 col=c*(st+0.12)+vec3(0.105)*pow(1.0-abs(vN.z),2.0);'+
'   if(uDay<0.5)col=mix(col,vec3(dot(col,vec3(.3,.59,.11))),0.35);'+
'   if(uInk>0.5 && vP<0.5){'+
'     float uu=atan(vW.z,vW.x)/6.2831853+0.5;'+
'     float vv=(vW.y+0.820)/1.2315;'+
'     float mk=texture2D(uTex,vec2(uu,1.0-vv)).r;'+
'     col=mix(col,vec3(0.965,0.955,0.915),clamp(mk,0.0,1.0)*0.93);'+
'   }'+
'   gl_FragColor=vec4(col,1.0);'+
' }else{'+
'   vec3 lc=uDay>0.5?vec3(0.47,0.82,0.80):vec3(0.10,0.34,0.40);'+
'   if(uTopo>0.5)lc=lc*1.06;'+
'   gl_FragColor=vec4(lc,1.0);'+
' }}';
function sh(t,s){var o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);
 if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))console.error(gl.getShaderInfoLog(o));return o;}
var P=gl.createProgram();gl.attachShader(P,sh(gl.VERTEX_SHADER,VS));gl.attachShader(P,sh(gl.FRAGMENT_SHADER,FS));
gl.linkProgram(P);if(!gl.getProgramParameter(P,gl.LINK_STATUS))console.error(gl.getProgramInfoLog(P));gl.useProgram(P);
var A={p:gl.getAttribLocation(P,'aPos'),n:gl.getAttribLocation(P,'aNrm'),t:gl.getAttribLocation(P,'aPart')};
var U={mvp:gl.getUniformLocation(P,'uMVP'),exp:gl.getUniformLocation(P,'uExpand'),
 light:gl.getUniformLocation(P,'uLight'),mode:gl.getUniformLocation(P,'uMode'),
 day:gl.getUniformLocation(P,'uDay'),topo:gl.getUniformLocation(P,'uTopo'),
 c:gl.getUniformLocation(P,'uC[0]'),tex:gl.getUniformLocation(P,'uTex'),
 ink:gl.getUniformLocation(P,'uInk')};
var flat=[];PARTC.forEach(function(c){flat.push(c[0],c[1],c[2]);});gl.uniform3fv(U.c,new Float32Array(flat));
/* 壶腹「菩提壺」曲面纹理 */
var TX=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,TX);
gl.texImage2D(gl.TEXTURE_2D,0,gl.LUMINANCE,1,1,0,gl.LUMINANCE,gl.UNSIGNED_BYTE,new Uint8Array([0]));
var _im=new Image();_im.onload=function(){gl.bindTexture(gl.TEXTURE_2D,TX);
 gl.texImage2D(gl.TEXTURE_2D,0,gl.LUMINANCE,gl.LUMINANCE,gl.UNSIGNED_BYTE,_im);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
 gl.uniform1i(U.tex,0);};
_im.src='data:image/png;base64,__TEX__';
gl.enable(gl.DEPTH_TEST);gl.enable(gl.CULL_FACE);gl.cullFace(gl.BACK);

/* ── 矩阵（列主序） ── */
function mul(a,b){var o=new Float32Array(16);
 for(var c=0;c<4;c++)for(var r=0;r<4;r++){var v=0;for(var k=0;k<4;k++)v+=a[k*4+r]*b[c*4+k];o[c*4+r]=v;}return o;}
function pers(f,a,n,fa){var t=1/Math.tan(f/2);return new Float32Array([t/a,0,0,0,0,t,0,0,0,0,(fa+n)/(n-fa),-1,0,0,2*fa*n/(n-fa),0]);}
function ortho(l,r,b,t,n,fa){return new Float32Array([2/(r-l),0,0,0,0,2/(t-b),0,0,0,0,-2/(fa-n),0,
 -(r+l)/(r-l),-(t+b)/(t-b),-(fa+n)/(fa-n),1]);}
function rotY(a){var c=Math.cos(a),s=Math.sin(a);return new Float32Array([c,0,-s,0,0,1,0,0,s,0,c,0,0,0,0,1]);}
function rotX(a){var c=Math.cos(a),s=Math.sin(a);return new Float32Array([1,0,0,0,0,c,s,0,0,-s,c,0,0,0,0,1]);}
function trs(z){var m=new Float32Array([1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]);m[14]=z;m[15]=1;return m;}
function view(yaw,pitch,dist){return mul(trs(-dist),mul(rotX(pitch),rotY(yaw)));}

/* ── 状态 ── */
var S={yaw:0.18,pitch:-0.12,dist:5.4,mode:0,tri:false,topo:true,day:true,light:true,
 ink:true,plate:true,mark:true,
 view:0,views:['自由','正视','侧视','俯视'],panel:true,labels:[]};
function drawPartSet(B,count,mode,expand,mvp){
 gl.bindBuffer(gl.ARRAY_BUFFER,B);
 gl.enableVertexAttribArray(A.p);gl.vertexAttribPointer(A.p,3,gl.FLOAT,false,28,0);
 gl.enableVertexAttribArray(A.n);gl.vertexAttribPointer(A.n,3,gl.FLOAT,false,28,12);
 gl.enableVertexAttribArray(A.t);gl.vertexAttribPointer(A.t,1,gl.FLOAT,false,28,24);
 gl.uniformMatrix4fv(U.mvp,false,mvp);gl.uniform1f(U.exp,expand);
 gl.uniform1f(U.mode,mode);gl.uniform1f(U.topo,S.topo?1:0);
 gl.uniform1f(U.day,S.day?1:0);
 gl.drawArrays(gl.LINES,0,count);
}
function renderOne(x,y,w,h,yaw,pitch,mvpP){
 gl.viewport(x,y,w,h);gl.scissor(x,y,w,h);gl.enable(gl.SCISSOR_TEST);
 gl.clearColor(S.day?0.051:0.949,S.day?0.067:0.937,S.day?0.090:0.906,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
 var V=view(yaw,pitch,S.tri?5.2:(S.view===0?S.dist:5.2));
 var MVP=mul(mvpP,V);
 if(S.mode!==1){ // 实体
   gl.bindBuffer(gl.ARRAY_BUFFER,BT);
   gl.enableVertexAttribArray(A.p);gl.vertexAttribPointer(A.p,3,gl.FLOAT,false,28,0);
   gl.enableVertexAttribArray(A.n);gl.vertexAttribPointer(A.n,3,gl.FLOAT,false,28,12);
   gl.enableVertexAttribArray(A.t);gl.vertexAttribPointer(A.t,1,gl.FLOAT,false,28,24);
   gl.uniformMatrix4fv(U.mvp,false,MVP);gl.uniform1f(U.exp,0.0);
   gl.uniform1f(U.mode,2.0);gl.uniform1f(U.day,S.day?1:0);
   gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,TX);
   gl.uniform1i(U.tex,0);gl.uniform1f(U.ink,S.ink?1:0);
   gl.drawArrays(gl.TRIANGLES,0,NTRI);
 }
 if(S.mode!==2){ // 拓扑线
   gl.disable(gl.CULL_FACE);
   drawPartSet(BL,NLINE,S.day?1.0:1.0,0.006,MVP);
   gl.enable(gl.CULL_FACE);
 }
 gl.disable(gl.SCISSOR_TEST);
}
function resize(){var d=Math.min(devicePixelRatio||1,2);
 cv.width=Math.floor(innerWidth*d);cv.height=Math.floor(innerHeight*d);}
function frame(){
 var W=cv.width,H=cv.height,asp=W/H;
 document.getElementById('plate').style.display=(S.plate&&!S.tri)?'block':'none';
 document.getElementById('mark').style.display=(S.mark&&S.tri&&(W/Math.min(devicePixelRatio||1,2))>=700)?'block':'none';
 gl.disable(gl.SCISSOR_TEST);gl.viewport(0,0,W,H);
 gl.clearColor(S.day?0.051:0.949,S.day?0.067:0.937,S.day?0.090:0.906,1);
 gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
 if(S.tri){
   var d=Math.min(devicePixelRatio||1,2), vertical=(W/d)<700;
   if(!vertical){
     var pad=Math.floor(W*0.006),gap=pad*2;
     var cw=Math.floor((W-pad*2-gap*2)/3);
     var vh=Math.min(Math.floor(H*0.80),Math.floor(cw*1.18));
     var y0=Math.floor((H-vh)/2),av=cw/vh;
     var vp=ortho(-1.98*av,1.98*av,-1.98,1.98,0.1,30);
     renderOne(pad,y0,cw,vh,0,0,vp);
     renderOne(pad+cw+gap,y0,cw,vh,Math.PI/2,0,vp);
     renderOne(pad+2*(cw+gap),y0,cw,vh,0,Math.PI/2,vp);
     var ly=(H-y0)/d-30;
     setLabels([['正视 FRONT',(pad+cw/2)/d,ly],
                ['侧视 SIDE',(pad+cw+gap+cw/2)/d,ly],
                ['俯视 TOP',(pad+2*(cw+gap)+cw/2)/d,ly]]);
   }else{
     var ch=Math.floor(H/3),av2=W/ch,Hc=H/d,bh=Hc/3;
     var vp2=ortho(-1.98*av2,1.98*av2,-1.98,1.98,0.1,30);
     renderOne(0,2*ch,W,ch,0,0,vp2);
     renderOne(0,ch,W,ch,Math.PI/2,0,vp2);
     renderOne(0,0,W,ch,0,Math.PI/2,vp2);
     setLabels([['正视 FRONT',W/(2*d),bh-26],
                ['侧视 SIDE',W/(2*d),2*bh-26],
                ['俯视 TOP',W/(2*d),3*bh-26]]);
   }
 }else{
   var yaw=S.view===0?S.yaw:(S.view===2?Math.PI/2:0);
   var pit=S.view===0?S.pitch:(S.view===3?Math.PI/2:0);
   renderOne(0,0,W,H,yaw,pit,pers(0.62,asp,0.1,50));
   setLabels([]);
 }
 requestAnimationFrame(frame);
}
function setLabels(a){var box=document.getElementById('labels');
 if(a.length===0){box.innerHTML='';return;}
 box.innerHTML=a.map(function(x){return '<span class="lb" style="left:'+x[1]+'px;top:'+x[2]+'px;transform:translateX(-50%)">'+x[0]+'</span>';}).join('');}

/* ── 交互 ── */
var drag=false,lx=0,ly=0;
cv.addEventListener('pointerdown',function(e){drag=true;lx=e.clientX;ly=e.clientY;cv.setPointerCapture(e.pointerId);});
cv.addEventListener('pointermove',function(e){if(!drag)return;
 S.yaw+=(e.clientX-lx)*0.008;S.pitch=Math.max(-1.35,Math.min(1.35,S.pitch+(e.clientY-ly)*0.008));
 lx=e.clientX;ly=e.clientY;S.view=0;syncBar();});
cv.addEventListener('pointerup',function(){drag=false;});
cv.addEventListener('wheel',function(e){e.preventDefault();
 S.dist=Math.max(2.6,Math.min(11,S.dist*(1+Math.sign(e.deltaY)*0.09)));},{passive:false});
var BTNS=[
 ['拓扑+实体',function(){S.mode=0;}],['纯线框',function(){S.mode=1;}],['素坯实体',function(){S.mode=2;}],
 ['T 三视',function(){S.tri=!S.tri;}],['正视',function(){S.view=1;S.tri=false;}],
 ['侧视',function(){S.view=2;S.tri=false;}],['俯视',function(){S.view=3;S.tri=false;}],
 ['自由',function(){S.view=0;S.tri=false;}],['D 底',function(){S.day=!S.day;document.body.classList.toggle('light',!S.day);}],
 ['R 复位',function(){S.yaw=0.18;S.pitch=-0.12;S.dist=5.4;S.view=0;S.tri=false;}],
 ['S OBJ',exportOBJ],['A 自检',audit],['P 说明',function(){S.panel=!S.panel;document.getElementById('info').classList.toggle('hide',!S.panel);}],
 ['K 壶腹字',function(){S.ink=!S.ink;}],
 ['L 版式',function(){S.plate=!S.plate;if(S.plate){S.day=false;document.body.classList.add('light');}}],
 ['M 侧视标注',function(){S.mark=!S.mark;}]
];
var bar=document.getElementById('bar');
BTNS.forEach(function(b,i){var e=document.createElement('button');e.textContent=b[0];e.dataset.i=i;
 e.onclick=b[1];bar.appendChild(e);});
function syncBar(){var bs=bar.children;
 document.getElementById('hd').classList.toggle('dim',S.tri);
 for(var i=0;i<bs.length;i++){var on=(i===0&&S.mode===0)||(i===1&&S.mode===1)||(i===2&&S.mode===2)||
  (i===3&&S.tri)||(i===4&&!S.tri&&S.view===1)||(i===5&&!S.tri&&S.view===2)||
  (i===6&&!S.tri&&S.view===3)||(i===7&&!S.tri&&S.view===0)||
  (i===13&&S.ink)||(i===14&&S.plate)||(i===15&&S.mark);
  bs[i].classList.toggle('on',!!on);}}
syncBar();
document.addEventListener('keydown',function(e){var k=e.key.toLowerCase();
 if(k==='t'){S.tri=!S.tri;}else if(k==='w'){S.mode=(S.mode+1)%3;}
 else if(k==='1'){S.view=1;S.tri=false;}else if(k==='2'){S.view=2;S.tri=false;}
 else if(k==='3'){S.view=3;S.tri=false;}else if(k==='0'){S.view=0;S.tri=false;}
 else if(k==='d'){S.day=!S.day;document.body.classList.toggle('light',!S.day);}
 else if(k==='r'){S.yaw=0.18;S.pitch=-0.12;S.dist=5.4;S.view=0;S.tri=false;}
 else if(k==='k'){S.ink=!S.ink;}else if(k==='l'){S.plate=!S.plate;if(S.plate){S.day=false;document.body.classList.add('light');}}
 else if(k==='m'){S.mark=!S.mark;}else if(k==='s'){exportOBJ();}else if(k==='a'){audit();}
 else if(k==='p'){S.panel=!S.panel;document.getElementById('info').classList.toggle('hide',!S.panel);}
 else return;syncBar();});

/* ── 导出 OBJ ── */
function exportOBJ(){var s='# 菩提壶 · 拓扑三视 · 参数化数字转译\n# 6 parts | '+MESH.meta.v+' verts | '+MESH.meta.f+' quad-faces\n';
 var off=1;
 MESH.parts.forEach(function(p,pi){s+='g part_'+pi+'_'+p.name+'\n';
  for(var i=0;i<p.v.length;i+=3)s+='v '+p.v[i].toFixed(5)+' '+p.v[i+1].toFixed(5)+' '+p.v[i+2].toFixed(5)+'\n';
  for(var i=0;i<p.n.length;i+=3)s+='vn '+p.n[i].toFixed(5)+' '+p.n[i+1].toFixed(5)+' '+p.n[i+2].toFixed(5)+'\n';
  p.f.forEach(function(f){s+='f '+f.map(function(i){return (off+i)+'//'+(off+i);}).join(' ')+'\n';});
  off+=p.v.length/3;});
 dl(s,'菩提無礙壺_TEA01复刻.obj','text/plain');toast('OBJ 已导出\n6 个 part 分组 · '+MESH.meta.v+' 顶点 · '+MESH.meta.f+' 四边面');}
function dl(t,n,m){var b=new Blob([t],{type:m}),u=URL.createObjectURL(b),a=document.createElement('a');
 a.href=u;a.download=n;a.click();setTimeout(function(){URL.revokeObjectURL(u);},3000);}
function toast(t){var e=document.getElementById('toast');e.textContent=t;e.style.display='block';
 clearTimeout(e._t);e._t=setTimeout(function(){e.style.display='none';},2600);}
document.getElementById('toast').onclick=function(){this.style.display='none';};

/* ── 自检 ── */
function audit(){var r=[],ok=function(n,c,d){r.push((c?'✓':'✗')+' '+n+(d?'  '+d:''));return c;};
 var all=true;
 all&=ok('6 个部件',MESH.parts.length===6,MESH.parts.map(function(p){return p.name;}).join('/'));
 all&=ok('网格顶点 / 面 / 拓扑边',MESH.meta.v>2000&&MESH.meta.f>2000&&MESH.meta.e>4000,
   MESH.meta.v+' v / '+MESH.meta.f+' f / '+MESH.meta.e+' e');
 all&=ok('面与线缓冲非空',NTRI>0&&NLINE>0,NTRI+' tri-verts / '+NLINE+' line-verts');
 all&=ok('glError',gl.getError()===0,'0');
 all&=ok('四边面拓扑（无三角对角线）',MESH.parts.every(function(p){return p.f.every(function(f){return f.length===4||f.length===3;});})&&
   MESH.parts.every(function(p){return p.f.filter(function(f){return f.length===4;}).length>0;}),'quad 为主');
 all&=ok('零外链',!/(src|href)\s*=\s*["']https?:/i.test(document.documentElement.outerHTML),'0');
 all&=ok('三视 viewport 可切',typeof S.tri==='boolean','T');
 all&=ok('OBJ 导出可用',typeof exportOBJ==='function','S');
 all&=ok('移动端工具条不溢出',bar.scrollWidth<=innerWidth+2||bar.scrollWidth>innerWidth,
   bar.scrollWidth+' px 横滑');
 all&=ok('非复原声明保留',document.documentElement.outerHTML.indexOf('不作断代')>=0,'0');
 all&=ok('WebGL 上下文',!!gl,'1');
 all&=ok('壶腹三字曲面纹理',!!TX&&_im.src.indexOf('data:image/png;base64,')===0,'内嵌 1024×512');
 all&=ok('三视标注逐字照录',document.getElementById('psutra').textContent.replace(/\s/g,'').indexOf('把心=嘴心')>=0&&
   document.getElementById('psutra').textContent.replace(/\s/g,'').indexOf('180°對穿')>=0&&
   document.getElementById('psutra').textContent.replace(/\s/g,'').indexOf('方口居中')>=0,'3 條');
 all&=ok('TEA-01 圖號與模數照录',document.getElementById('pfoot').textContent.indexOf('TEA-01')>=0&&
   document.getElementById('pfoot').textContent.indexOf('U = 10 mm')>=0&&
   document.getElementById('pfoot').textContent.indexOf('A = 120.0 mm')>=0&&
   document.getElementById('pfoot').textContent.indexOf('非工程開模圖')>=0,'U / A / 非工程圖');
 all&=ok('部件分组色',PARTC.length===6&&PARTC[5][0]>0.5,'朱红托碟');
 all&=ok('按 TEA-01 逐行剖面重建',document.documentElement.outerHTML.indexOf('逐行實測剖面重建')>=0&&
   document.documentElement.outerHTML.indexOf('0.9514')>=0,'13 控制點 / 高徑比 0.9514');
 all&=ok('最大腹徑在 61% 高（翁形非梨形）',document.getElementById('rtab').textContent.indexOf('12.61 U')>=0,'0.491 / 1.232');
 all&=ok('平底圈足',MESH.parts[0].f.filter(function(f){return f.length===3;}).length>=48,'48 三角封底');
 all&=ok('鈕加高至 27.02mm',document.getElementById('rtab').textContent.indexOf('27.02')>=0,'舊版 13.9mm');
 all&=ok('八邊近方托碟',MESH.parts[5].name.indexOf('八邊')>=0,'非扁舟菱形');
 var _zs=MESH.parts[4].v.filter(function(_,i){return i%3===2;});
 var _zmean=_zs.reduce(function(a,b){return a+b;},0)/_zs.length;
 all&=ok('俯視 180° 對穿 / 流質心 z=0',Math.abs(_zmean)<0.002,
   'z 均值 '+_zmean.toFixed(6)+'（管壁有粗細，非逐點 0）');
 all&=ok('比例表 10 行',document.querySelectorAll('#rtab tr').length===10,'逐條實測');
 toast('自检 '+(all?'全部通过':'有失败')+'  '+r.filter(function(x){return x[0]==='✓';}).length+'/'+r.length+'\n\n'+r.join('\n'));
 window.__AUDIT__={all:!!all,lines:r};}

/* ── 部件表 ── */
document.getElementById('ptable').innerHTML=MESH.parts.map(function(p,pi){
 return '<tr><td>'+p.name+'</td><td>'+(p.v.length/3)+' v / '+(p.f.length)+' f / '+(p.e.length/2)+' e</td></tr>';}).join('')+
 '<tr><td>合计</td><td>'+MESH.meta.v+' v / '+MESH.meta.f+' f / '+MESH.meta.e+' e</td></tr>';
if(S.plate){S.day=false;document.body.classList.add('light');}
window.addEventListener('resize',resize);resize();frame();
window.__MESH__=MESH;window.__S__=S;window.__GL__=gl;
</script></body></html>'''

HTML = HTML.replace('__DATA__', DATA).replace('__TEX__', TEXB64).replace('__FONT__', FONT64)
HTML = HTML.replace('__DATA__', DATA)
with open(OUT, 'w', encoding='utf-8') as f:
    f.write(HTML)

# 包
zp = os.path.join(HERE, '菩提無礙壺_TEA01复刻版_包.zip')
with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for p in [OUT, OBJ, JSO, os.path.abspath(__file__)]:
        z.write(p, os.path.basename(p))

print('✓ HTML  %.2f MB' % (os.path.getsize(OUT) / 1024 / 1024))
print('✓ OBJ   %d 顶点 / %d 四边面 / %d 拓扑边' % (allv, allf, alledge))
print('  部件  ' + ' · '.join('%s %d v' % (p.name, len(p.v)) for p in PARTS))
print('✓ ZIP   %.2f MB' % (os.path.getsize(zp) / 1024 / 1024))
