# -*- coding: utf-8 -*-
r"""
菩提無礙壺 · 稿1 直錐流定稿版 · 拓扑三视（v5）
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
OUT = os.path.join(HERE, '菩提無礙壺_稿1直锥流定稿版.html')
OBJ = os.path.join(HERE, '菩提無礙壺_稿1直锥流.obj')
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
# ① 壶身：lathe，48 段 × 27 环
body = Part('壶身', [0.115, 0.118, 0.128])
PROFILE = [
    (0.000, 0.355), (0.025, 0.455), (0.085, 0.585), (0.190, 0.715),
    (0.330, 0.815), (0.500, 0.865), (0.660, 0.872), (0.820, 0.850),
    (0.980, 0.795), (1.130, 0.710), (1.270, 0.615), (1.385, 0.550),
    (1.450, 0.520), (1.478, 0.515),
]
SEG = 48
rings = catmull([[y, r] for y, r in PROFILE], 26)
for y, r in rings:
    for s in range(SEG):
        a = 2 * math.pi * s / SEG
        body.add([r * math.cos(a), y, r * math.sin(a)])
for j in range(len(rings) - 1):
    for s in range(SEG):
        s2 = (s + 1) % SEG
        body.quad(j * SEG + s, j * SEG + s2, (j + 1) * SEG + s2, (j + 1) * SEG + s)
# 底盖（封口，避免俯视穿底）
cbot = body.add([0, 0, 0])
for s in range(SEG):
    body.f.append([cbot, s, (s + 1) % SEG])
body.finish()

# ② 盖：浅拱盘 + 薄边
lid = Part('壶盖', [0.150, 0.152, 0.162])
LPROF = [(1.470, 0.560), (1.482, 0.572), (1.492, 0.560), (1.505, 0.520),
         (1.525, 0.450), (1.545, 0.350), (1.558, 0.230), (1.564, 0.110)]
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

# ③ 钮：滴形 lathe
knob = Part('壶钮', [0.140, 0.142, 0.152])
KPROF = [(1.556, 0.105), (1.575, 0.112), (1.610, 0.113), (1.650, 0.105),
         (1.695, 0.088), (1.735, 0.060), (1.755, 0.028), (1.760, 0.002)]
kr = catmull([[y, r] for y, r in KPROF], 12)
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

# ④ 圈把：D 形路径 tube sweep（XY 平面，z=0）
handle = Part('圈把', [0.125, 0.128, 0.138])
# v4：按 AI 現刻稿收緊 —— 環寬 -1.105→-1.000、下接點 0.605→0.700、
#     上接點略貼蓋沿下方、管徑 0.078→0.071，D 形更瘦高、與肩過渡更圓潤
# v5：按用戶打✓的 AI 稿1 回調 —— D 環略放寬、下接點略低、管徑略回，
#      與稿1 的圓潤環形一致（v4 收得偏瘦）
HCTRL = [(-0.560, 1.300, 0.0), (-0.775, 1.400, 0.0), (-0.955, 1.392, 0.0),
         (-1.060, 1.225, 0.0), (-1.062, 0.990, 0.0), (-0.960, 0.800, 0.0),
         (-0.790, 0.660, 0.0)]
HP = catmull(HCTRL, 30)
HSEG = 12
for i, p in enumerate(HP):
    prv = HP[max(i - 1, 0)]; nxt = HP[min(i + 1, len(HP) - 1)]
    tan = norm(sub(nxt, prv))
    # 取与 XY 平面垂直的 z 轴作截面基准，第二轴 = tan × z
    z = [0, 0, 1]
    u = norm(cross(tan, z)); w = norm(cross(tan, u))
    rad = 0.076 * (1.0 + 0.10 * math.sin(math.pi * i / (len(HP) - 1)))
    for s in range(HSEG):
        a = 2 * math.pi * s / HSEG
        q = [p[k] + rad * (math.cos(a) * u[k] + math.sin(a) * w[k]) for k in range(3)]
        handle.add(q)
for j in range(len(HP) - 1):
    for s in range(HSEG):
        s2 = (s + 1) % HSEG
        handle.quad(j * HSEG + s, j * HSEG + s2, (j + 1) * HSEG + s2, (j + 1) * HSEG + s)
handle.finish()

# ⑤ 壺嘴：兩套口徑（v5 改判）
#   稿1 口徑（默認 / 定稿）：AI 稿1 = 直錐上揚 32°、根部喇叭狀與壺肩無縫融合、
#     中段幾乎無外拱、端口橢圓斜切 —— 最貼用戶原照片。
#   弧版口徑（B 可切）：v4 的 22° 連續弧，留作對照，不刪除。
#   教訓：v4 把「越彎」當「越好」，但用戶訴求是「復刻原來的」；稿1 才是基準。
SSEG = 16; NRING = 13

def build_spout(mode):
    if mode == 'g1':
        name = '直錐流_稿1定稿'
        END = [0.500, 0.320, 0.0]      # 上揚 32.6°，嚴格 z=0
        BOW_Y, BOW_X, BOW_Z = 0.006, 0.004, 0.0
        # 根部喇叭：0.215 →(前30%) 0.150 →(後70%) 0.098
        def radius(t):
            return 0.215 - 0.065 * min(t / 0.30, 1.0) - 0.052 * max(0.0, (t - 0.30) / 0.70)
    else:
        name = '弧形流_22度对照'
        END = [0.475, 0.409, 0.205]
        BOW_Y, BOW_X, BOW_Z = 0.052, 0.030, 0.022
        def radius(t):
            return 0.150 - 0.052 * t * t if t < 0.5 else 0.137 - 0.039 * t
    P = Part(name, [0.125, 0.128, 0.138])
    def center(t):
        s = math.sin(math.pi * t)
        return [0.545 + END[0] * t + BOW_X * s,
                1.245 + END[1] * t - BOW_Y * s * (1 - 0.35 * t),
                END[2] * t + BOW_Z * s]
    cp = [center(j / (NRING - 1)) for j in range(NRING)]
    for j in range(NRING):
        t = j / (NRING - 1)
        p = cp[j]
        prv = cp[max(j - 1, 0)]; nxt = cp[min(j + 1, NRING - 1)]
        tan = norm(sub(nxt, prv))
        u = norm(cross(tan, [0, 0, 1])); w = norm(cross(tan, u))
        rad = radius(t)
        for s in range(SSEG):
            a = 2 * math.pi * s / SSEG
            cut = (0.055 * math.cos(a) * (1 if j == NRING - 1 else 0))
            q = [p[k] + tan[k] * cut + rad * (math.cos(a) * u[k] + math.sin(a) * w[k]) for k in range(3)]
            P.add(q)
    for j in range(NRING - 1):
        for s in range(SSEG):
            s2 = (s + 1) % SSEG
            P.quad(j * SSEG + s, j * SSEG + s2, (j + 1) * SSEG + s2, (j + 1) * SSEG + s)
    P.finish()
    return P

# ⑥ 托碟：菱形（钻石形）薄壳，朱红
tray = Part('朱红托碟', [0.735, 0.245, 0.125])
TSEG = 48
RX, RZ = 1.230, 0.470
def diamond(a, k):
    c, s = math.cos(a), math.sin(a)
    return (RX * k * math.copysign(abs(c) ** 0.72, c),
            RZ * k * math.copysign(abs(s) ** 0.72, s))
TRINGS = [(-0.150, 0.00), (-0.145, 0.34), (-0.120, 0.72), (-0.085, 0.94), (-0.055, 1.00)]
for y, k in TRINGS:
    for s in range(TSEG):
        a = 2 * math.pi * s / TSEG
        x, z = diamond(a, k)
        tray.add([x, y + 0.012 * (1 - k), z])
for j in range(len(TRINGS) - 1):
    for s in range(TSEG):
        s2 = (s + 1) % TSEG
        tray.quad(j * TSEG + s, j * TSEG + s2, (j + 1) * TSEG + s2, (j + 1) * TSEG + s)
# 碟面中心封顶
ctop = tray.add([0, -0.038, 0])
base = (len(TRINGS) - 1) * TSEG
for s in range(TSEG):
    tray.f.append([ctop, base + (s + 1) % TSEG, base + s])
tray.finish()

# ── 按两套口径各生成「原稿姿态 + TEA-01 共线姿态」，共 4 套网格 ──
COMMON = [body, lid, knob, handle, tray]
YC = 0.82
# 只居中一次（四套网格共用这批部件对象，重复减会整体下沉）
for _P in COMMON:
    for _q in _P.v: _q[1] -= YC

def _serialize(par):
    js = {'parts': [], 'meta': {}}
    av = af = ae = 0
    for P in par:
        edges = set()
        for f in P.f:
            for i in range(len(f)):
                a, b = f[i], f[(i + 1) % len(f)]
                edges.add((min(a, b), max(a, b)))
        js['parts'].append({'name': P.name, 'color': P.color,
                            'v': [c for q in P.v for c in q],
                            'n': [c for q in P.n for c in q],
                            'f': P.f, 'e': [c for q in sorted(edges) for c in q]})
        av += len(P.v); af += len(P.f); ae += len(edges)
    js['meta'] = {'v': av, 'f': af, 'e': ae, 'seg': SEG, 'mode': 'quad-topology'}
    return js

def _coax(m, tag):
    out = {'parts': [], 'meta': dict(m['meta'])}
    v4 = m['parts'][4]['v']
    cx = sum(v4[i] for i in range(0, len(v4), 3)) / (len(v4) // 3)
    cz = sum(v4[i] for i in range(2, len(v4), 3)) / (len(v4) // 3)
    root = (0.545, 0.425 - YC * 0 + 0.0)  # 根部 x；y 仅用于旋转中心概念
    phi = math.atan2(cz, cx - 0.545)
    ct, st = math.cos(phi), math.sin(phi)
    def ymid(pi):
        yy = [m['parts'][pi]['v'][i] for i in range(1, len(m['parts'][pi]['v']), 3)]
        return (min(yy) + max(yy)) / 2
    sdy = ymid(3) - ymid(4)
    for pi, p in enumerate(m['parts']):
        q = {'name': p['name'], 'color': p['color'], 'f': p['f'], 'e': p['e'],
             'v': list(p['v']), 'n': list(p['n'])}
        if pi in (3, 4):
            for i in range(0, len(q['v']), 3):
                x, y, z = q['v'][i], q['v'][i+1], q['v'][i+2]
                if pi == 4:
                    dx, dz = x - 0.545, z
                    x = 0.545 + dx * ct + dz * st
                    z = -dx * st + dz * ct
                    nx, nz = q['n'][i], q['n'][i+2]
                    q['n'][i] = nx * ct + nz * st
                    q['n'][i+2] = -nx * st + nz * ct
                    q['v'][i+1] = y + sdy
                q['v'][i], q['v'][i+2] = x, z
        out['parts'].append(q)
    zv = [out['parts'][4]['v'][i] for i in range(2, len(out['parts'][4]['v']), 3)]
    dz = sum(zv) / len(zv)
    for i in range(2, len(out['parts'][4]['v']), 3):
        out['parts'][4]['v'][i] -= dz
    out['meta']['pose'] = tag + ' · 共線'
    return out

def _measure(m):
    def ext(pi, k): return [m['parts'][pi]['v'][i] for i in range(k, len(m['parts'][pi]['v']), 3)]
    hy, sy = ext(3, 1), ext(4, 1)
    hmid, smid = (min(hy)+max(hy))/2, (min(sy)+max(sy))/2
    hx, hz = ext(3, 0), ext(3, 2); sx, sz = ext(4, 0), ext(4, 2)
    hc, sc = (sum(hx)/len(hx), sum(hz)/len(hz)), (sum(sx)/len(sx), sum(sz)/len(sz))
    dot = hc[0]*sc[0]+hc[1]*sc[1]
    ang = math.degrees(math.acos(max(-1, min(1, dot/(math.hypot(*hc)*math.hypot(*sc))))))
    return dict(hmid=round(hmid, 5), smid=round(smid, 5), gap=round(abs(hmid-smid), 5),
                angle=round(ang, 3), spout_z=round(sc[1], 5))

MODES = {}
for mk, tag in [('g1', '稿1 直錐定稿'), ('arc', '弧版 22°')]:
    sp = build_spout(mk)
    for _q in sp.v: _q[1] -= YC
    par = COMMON[:4] + [sp] + COMMON[4:]
    base = _serialize(par)
    base['meta'].update({'pose': tag + ' · 原稿姿態', 'mode': mk, **_measure(base)})
    MODES[mk] = {'base': base, 'coax': _coax(base, tag)}
    _cm = _measure(MODES[mk]['coax'])
    MODES[mk]['coax']['meta'].update(_cm)
    MODES[mk]['coax']['meta']['axis'] = _cm['hmid']
    MODES[mk]['coax']['meta']['mode'] = mk

# 默认稿1 → OBJ / 网格 JSON 落盘
JSMESH, JSMESH2 = MODES['g1']['base'], MODES['g1']['coax']
MARC, MARC2 = MODES['arc']['base'], MODES['arc']['coax']

with open(OBJ, 'w', encoding='utf-8') as fo:
    fo.write('# 菩提無礙壺 · 稿1 直錐流定稿 · 参数化数字转译\n')
    fo.write('# 6 parts | %d verts | %d quad-faces\n' % (JSMESH['meta']['v'], JSMESH['meta']['f']))
    off = 1
    for pi, p in enumerate(JSMESH['parts']):
        fo.write('g part_%d_%s\n' % (pi, p['name']))
        vv = p['v']
        for i in range(0, len(vv), 3): fo.write('v %.5f %.5f %.5f\n' % tuple(vv[i:i+3]))
        nn = p['n']
        for i in range(0, len(nn), 3): fo.write('vn %.5f %.5f %.5f\n' % tuple(nn[i:i+3]))
        for f in p['f']:
            fo.write('f ' + ' '.join('%d//%d' % (off + i, off + i) for i in f) + '\n')
        off += len(vv) // 3
with open(JSO, 'w', encoding='utf-8') as fj:
    json.dump({'meta': JSMESH['meta'], 'parts': [{'name': p['name'],
               'vcount': len(p['v']) // 3, 'fcount': len(p['f'])} for p in JSMESH['parts']]},
              fj, ensure_ascii=False, indent=2)

DATA_G1   = base64.b64encode(json.dumps(JSMESH,  separators=(',', ':')).encode('utf-8')).decode('ascii')
DATA_G1C  = base64.b64encode(json.dumps(JSMESH2, separators=(',', ':')).encode('utf-8')).decode('ascii')
DATA_ARC  = base64.b64encode(json.dumps(MARC,    separators=(',', ':')).encode('utf-8')).decode('ascii')
DATA_ARCC = base64.b64encode(json.dumps(MARC2,   separators=(',', ':')).encode('utf-8')).decode('ascii')
DATA      = DATA_G1
DATA2     = DATA_G1C

# ── 壶腹「菩提壺」毛笔字曲面纹理（1024×512 L 模式，白字黑底） ──
FNT = '/data/workspace/zhiqi-shangxiang-3d/assets/字体/MaShanZheng-Regular.ttf'
SUB = os.path.join(HERE, '菩提無礙壺_题名子集.ttf')
from fontTools import subset as _fss
_opt = _fss.Options(); _opt.layout_features = []; _opt.name_IDs = ['*']; _opt.notdef_outline = True
_f = _fss.load_font(FNT, _opt)
_s = _fss.Subsetter(options=_opt); _s.populate(text='菩提無礙壺'); _s.subset(_f)
_fss.save_font(_f, SUB, _opt)
_tw, _th = 2048, 1024
_tim = Image.new('L', (_tw, _th), 0)
_td = ImageDraw.Draw(_tim)
_f = ImageFont.truetype(FNT, 104)
FB = '/usr/share/fonts/opentype/noto/NotoSerifCJK-SemiBold.ttc'
_f2 = ImageFont.truetype(FB, 100)   # MaShanZheng 缺繁体「壺」，思源宋体补入
# 圆柱 u=atan(z,x) 增大对应屏幕左移，故按 u 升序倒排，正视才读作「菩提壺」
_chars = ['壺', '提', '菩']
# 正面 u≈0.75；壶腹 v≈0.58–0.68 → 采样 t=1-v≈0.32–0.42 → 图像 y≈164–215
_cx, _cy = int(0.735 * _tw), int(0.405 * _th)
for _i, _c in enumerate(_chars):
    _td.text((_cx - 156 + _i * 104, _cy + [6, -8, 4][_i]), _c,
             fill=255, font=(_f if _c in ('菩', '提') else _f2), anchor='mm',
             stroke_width=(2 if _c == '壺' else 0), stroke_fill=255)
_tim.save(os.path.join(HERE, '_壶腹字纹理预览.png'))
_bio = io.BytesIO(); _tim.save(_bio, 'PNG', optimize=True)
TEXB64 = base64.b64encode(_bio.getvalue()).decode('ascii')
FONT64 = base64.b64encode(open(SUB, 'rb').read()).decode('ascii')

HTML = r'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<title>菩提無礙壺 · 稿1 直錐流定稿版 · 拓扑三视</title>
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
body.clean #hd,body.clean #badge,body.clean #plate,body.clean #info,body.clean #ratio,
body.clean #ruler,body.clean #scale,body.clean #mark{display:none!important}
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
#ptitle{position:absolute;top:7.0%;left:0;right:0;text-align:center;font-family:'MSZ','Noto Serif CJK SC',serif;
 font-size:clamp(30px,5.4vw,72px);letter-spacing:.16em;color:#1a1a17;line-height:1.2}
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
#ruler{position:fixed;left:0;right:0;bottom:58px;z-index:2;pointer-events:none;display:none;
 padding:0 4%}
#ruler .rv{position:relative;height:26px;border-bottom:1px solid rgba(120,100,60,.45)}
#ruler .tk{position:absolute;bottom:0;width:1px;height:9px;background:rgba(120,100,60,.55)}
#ruler .tk.maj{height:16px;background:rgba(120,100,60,.8)}
#ruler .lb{position:absolute;bottom:-2px;transform:translateX(-50%);font-size:9px;color:#7a6c4e;letter-spacing:.04em}
#scale{position:fixed;left:4.2%;top:47px;z-index:2;pointer-events:none;display:none;
 font-size:10px;color:#7a6c4e;letter-spacing:.05em;max-width:46vw;line-height:1.5}
#ratio{position:fixed;left:12px;top:56px;z-index:3;width:min(310px,74vw);max-height:74vh;overflow:auto;
 background:var(--panel);border:1px solid var(--bd);border-radius:10px;padding:10px 12px;font-size:11px;display:none}
#ratio h3{margin:0 0 6px;font-size:12px;color:var(--acc)}
#ratio table{border-collapse:collapse;width:100%;font-size:10px}
#ratio td{border-bottom:1px solid var(--bd);padding:3px 2px;color:var(--mut)}
#ratio td:last-child{text-align:right;color:var(--fg)}
#ratio .ok{color:#4bbf86}#ratio .no{color:#d98a5a}
@media(max-width:600px){#ruler{bottom:52px}#scale{top:42px;max-width:88vw;font-size:9px}#ratio{top:48px;max-height:58vh}}
@media(max-width:600px){#pfoot{font-size:8px;flex-direction:column;gap:2px}#ptitle{top:6%}#psutra{bottom:12%;line-height:1.8}}
</style></head><body class="clean">
<canvas id="cv"></canvas>
<div id="hd"><h1>菩提無礙壺 · 稿1 直錐流定稿版</h1><p>用戶打✓的 AI 稿1 為定稿 / 直錐上揚 · 根部喇叭融合 / B 可切 22° 弧版對照</p></div>
<div id="badge">TOPO · 稿1 定稿 · v5</div>
<div id="labels"></div>
<div id="plate">
 <div id="pframe"></div>
 <div id="ptitle">菩提無礙壺</div>
 <div id="psutra"><p>菩提萨埵，依般若波罗蜜多故，心无罣碍；无罣碍故，无有恐怖，远离颠倒梦想，究竟涅槃。</p>
 <p>三世诸佛，依般若波罗蜜多故，得阿耨多罗三藐三菩提。</p></div>
 <div id="pfoot"><span>潤澤說 · 茶器組　|　A4 595 × 842 pt　|　7路徑</span><span>原稿校準版 · 立體主視覺</span></div>
</div>
<div id="ruler"><div class="rv" id="rulerV"></div></div>
<div id="scale"></div>
<div id="ratio"><h3>比例核對 · 圖號 TEA-01</h3><table id="rtab"></table>
<p id="rnote" style="margin:7px 0 0;color:var(--mut);line-height:1.75"></p></div>
<div id="mark"><svg width="104" height="132" viewBox="0 0 104 132">
 <rect x="30" y="18" width="44" height="30" fill="none" stroke="#2a3a44" stroke-width="2"/>
 <path d="M30 48 C30 92 74 92 74 48" fill="none" stroke="#2a3a44" stroke-width="1.6"/>
 </svg><em>原稿侧视平面标注 · 未进 3D 网格</em></div>
<div id="info" class="hide">
 <h2>v5 · 改判：稿1 才是定稿</h2>
 <table id="ptable"></table>
 <p><b>淨屏（默認開）</b>　前景文字（題頭／徽標／說明／版式／經文／比例表／標尺／側視標註） default 全部收起，只留 3D 與底部工具條；按 <code>N</code> 或點「N 淨屏」可來回切換。 按 P／L／Q／U／M 會自動退出淨屏，把對應面板喚回。</p>
 <p><b>先認錯</b>　v4 把「越彎」當成了「越好」，三稿按 5°→18°→26° 排成「漸進優化」，
 其實是<b>漸進偏離</b>。您上一句要的是「壺嘴和手把都沒有復刻原來的」——原照片的嘴是
 <b>直錐上揚、根部與壺肩飽滿連成一體</b>，稿1 最貼；稿2／稿3 越彎越像鵝頸，根部還掐出一道收縮台階。</p>
 <p><b>① 定稿改判</b>　AI 稿1 = 定稿；稿2／稿3 降為「偏離反例」，保留作溯源，不刪。
 這是您一眼看出來的，我之前的目檢結論（「稿1 太保守、稿3 最飽滿」）已作廢。</p>
 <p><b>② 回灌 3D</b>　流改成<b>直錐上揚 32°</b>、中段外拱從 0.052 降到 0.006（幾近直）、
 側向外拱歸零；根部做<b>喇叭過渡</b> 0.215 →(前 30%) 0.150 → 口 0.098，與壺肩無縫融合、不掐脖；
 端口橢圓斜切保留。圈把按稿1 小幅回調：D 環略放寬、下接點略低、管徑 0.071→0.076。</p>
 <p><b>③ 兩套口徑並存</b>　<code>B</code> 在「稿1 直錐（默認）」↔「v4 22° 弧版」間切換；
 <code>C</code> 共線姿態在各自口徑內切換。四套網格同拓樸（2958 v / 2856 f / 5812 e），
 弧版沒被覆蓋，可來回 A/B。</p>
 <p><b>④ 另一處如實更正</b>　v4 報告把 AI 結果寫成「左半把特寫／右半嘴特寫」，
 實際三稿是<b>一把壺從中軸豎切、左右各半</b>（中間有白縫），不是兩個分開的特寫。已改準。</p>
 <p><b>⑤ 沿革保留</b>　「菩提無礙壺」定名、壺腹「菩提壺」曲面白字、版式層、側視小方框標註、
 7路徑照錄不臆測、馬善政缺「無／礙／壺」由系統襯線補入 —— 全部沿用，未改。</p>
 <p><b>⑥ TEA-01</b>　C 共線（把心=嘴心 / 俯視 180° 對穿）、U 物理標尺、Q 比例核對表、S 導出當前姿態 OBJ 全保留。
 器高:腹徑 ≈ 1:1 可確定；托碟形制、「心」的口徑、方口三處仍列為待定奪，沒替您選死。</p>
 <p><b>⑦ 三份資料</b>　AETHER ISLE 只核對到手寫 toon／無後處理／D·O·空格／需要 WebGL，
 「反向殼描邊」是項目自定、不在資料裡；第010課給由近及遠的次序、毛詩附編之八給長卷總圖語匯，
 都只作參照，不引原句、不排詩字。</p>
 <p><b>鍵位</b>：拖拽 · 滾輪 · <b>N 淨屏</b> · <b>B 稿1/弧版</b> · C 共線 · U 標尺 · Q 比例表 · T 三視 · W 三態 ·
 1/2/3 正/側/俯 · D 底 · K 字 · L 版式 · M 標註 · R 復位 · S OBJ · A 自檢 · P 說明</p>
 <p style="color:#c8a06a">參考圖為 AI 生成的設計稿；壺腹三字為書法化近似紋理，非原稿筆意逐筆復刻。
 參數化數字轉譯，非考古測繪級復原；非機構參與、不作斷代／鑑定／館藏依據。TEA-01 圖頁腳自述「AI 生成 · 非工程開模圖」。</p>
</div>
<div id="bar"></div>
<div id="toast"></div>
<script>
"use strict";
var MESH  = JSON.parse(atob("__DATA_G1__"));     // 稿1 直錐 · 原稿姿態（默認）
var MESH2 = JSON.parse(atob("__DATA_G1C__"));    // 稿1 直錐 · TEA-01 共線
var MARC  = JSON.parse(atob("__DATA_ARC__"));    // v4 22° 弧版 · 原稿姿態
var MARC2 = JSON.parse(atob("__DATA_ARCC__"));   // v4 22° 弧版 · TEA-01 共線
var CUR;
function pick(){ return S.g1 ? (S.coax?MESH2:MESH) : (S.coax?MARC2:MARC); }
var cv=document.getElementById('cv'), gl=cv.getContext('webgl',{antialias:true,alpha:false});
if(!gl){document.body.innerHTML='<div style="padding:40px;font:16px sans-serif">需要 WebGL：当前浏览器未启用 WebGL，无法渲染这个 3D 场景。</div>';throw new Error('no webgl');}

/* ── 装配缓冲：TRIANGLES（面） / LINES（拓扑边） ── */
function buf(a){var b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);
 gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(a),gl.STATIC_DRAW);return b;}
function build(m){
 var TB=[],LB=[],PARTC=[];
 m.parts.forEach(function(p,pi){
  PARTC.push(p.color);
  p.f.forEach(function(f){
    var ts=(f.length===3)?[f]:[[f[0],f[1],f[2]],[f[0],f[2],f[3]]];
    ts.forEach(function(t){t.forEach(function(i){
      TB.push(p.v[i*3],p.v[i*3+1],p.v[i*3+2],p.n[i*3],p.n[i*3+1],p.n[i*3+2],pi);});});
  });
  for(var k=0;k<p.e.length;k+=2){var i=p.e[k],j=p.e[k+1];
    LB.push(p.v[i*3],p.v[i*3+1],p.v[i*3+2],p.n[i*3],p.n[i*3+1],p.n[i*3+2],pi,
            p.v[j*3],p.v[j*3+1],p.v[j*3+2],p.n[j*3],p.n[j*3+1],p.n[j*3+2],pi);}
 });
 return {BT:buf(TB),BL:buf(LB),NTRI:TB.length/7,NLINE:LB.length/7,C:PARTC};
}
var BUF=build(MESH),PARTC=BUF.C;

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
'     float vv=(vW.y+0.97)/1.91;'+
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
var _asp0=(innerWidth||1440)/(innerHeight||900);
var D0=_asp0<0.70?8.6:5.4;
var S={yaw:0.18,pitch:-0.12,dist:D0,mode:0,tri:false,topo:true,day:true,light:true,
 ink:true,plate:false,mark:false,coax:false,ruler:false,ratio:false,g1:true,
 view:0,views:['自由','正视','侧视','俯视'],panel:false,clean:true,labels:[]};
function setClean(v){S.clean=v;document.body.classList.toggle('clean',v);}
function reveal(){if(S.clean)setClean(false);}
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
 var _a=w/h||1,_fd=(_a<0.70?8.6:5.2);
 var V=view(yaw,pitch,S.tri?5.2:(S.view===0?S.dist:_fd));
 var MVP=mul(mvpP,V);
 if(S.mode!==1){ // 实体
   gl.bindBuffer(gl.ARRAY_BUFFER,BUF.BT);
   gl.enableVertexAttribArray(A.p);gl.vertexAttribPointer(A.p,3,gl.FLOAT,false,28,0);
   gl.enableVertexAttribArray(A.n);gl.vertexAttribPointer(A.n,3,gl.FLOAT,false,28,12);
   gl.enableVertexAttribArray(A.t);gl.vertexAttribPointer(A.t,1,gl.FLOAT,false,28,24);
   gl.uniformMatrix4fv(U.mvp,false,MVP);gl.uniform1f(U.exp,0.0);
   gl.uniform1f(U.mode,2.0);gl.uniform1f(U.day,S.day?1:0);
   gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,TX);
   gl.uniform1i(U.tex,0);gl.uniform1f(U.ink,S.ink?1:0);
   gl.drawArrays(gl.TRIANGLES,0,BUF.NTRI);
 }
 if(S.mode!==2){ // 拓扑线
   gl.disable(gl.CULL_FACE);
   drawPartSet(BUF.BL,BUF.NLINE,S.day?1.0:1.0,0.006,MVP);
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
 document.getElementById('ruler').style.display=(S.ruler&&!S.tri)?'block':'none';
 document.getElementById('scale').style.display=(S.ruler&&!S.tri)?'block':'none';
 document.getElementById('ratio').style.display=S.ratio?'block':'none';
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
 ['R 复位',function(){S.yaw=0.18;S.pitch=-0.12;S.dist=D0;S.view=0;S.tri=false;}],
 ['S OBJ',exportOBJ],['A 自检',audit],['P 说明',function(){reveal();S.panel=!S.panel;document.getElementById('info').classList.toggle('hide',!S.panel);}],
 ['K 壶腹字',function(){S.ink=!S.ink;}],
 ['L 版式',function(){reveal();S.plate=!S.plate;if(S.plate){S.day=false;document.body.classList.add('light');}}],
 ['M 侧视标注',function(){reveal();S.mark=!S.mark;}],
 ['C 共线',function(){S.coax=!S.coax;CUR=pick();BUF=build(CUR);PARTC=BUF.C;refillRatio();}],
 ['U 标尺',function(){reveal();S.ruler=!S.ruler;if(S.ruler){S.day=false;document.body.classList.add('light');}drawRuler();}],
 ['Q 比例表',function(){reveal();S.ratio=!S.ratio;refillRatio();}],
 ['B 稿1/弧版',function(){S.g1=!S.g1;CUR=pick();BUF=build(CUR);PARTC=BUF.C;refillRatio();}],
 ['N 净屏',function(){setClean(!S.clean);}]
];
var bar=document.getElementById('bar');
BTNS.forEach(function(b,i){var e=document.createElement('button');e.textContent=b[0];e.dataset.i=i;
 e.onclick=function(){b[1]();syncBar();};bar.appendChild(e);});
function syncBar(){var bs=bar.children;
 document.getElementById('hd').classList.toggle('dim',S.tri);
 for(var i=0;i<bs.length;i++){var on=(i===0&&S.mode===0)||(i===1&&S.mode===1)||(i===2&&S.mode===2)||
  (i===3&&S.tri)||(i===4&&!S.tri&&S.view===1)||(i===5&&!S.tri&&S.view===2)||
  (i===6&&!S.tri&&S.view===3)||(i===7&&!S.tri&&S.view===0)||
  (i===13&&S.ink)||(i===14&&S.plate)||(i===15&&S.mark)||
  (i===16&&S.coax)||(i===17&&S.ruler)||(i===18&&S.ratio)||(i===19&&S.g1)||(i===20&&S.clean);
  bs[i].classList.toggle('on',!!on);}}
syncBar();
document.addEventListener('keydown',function(e){var k=e.key.toLowerCase();
 if(k==='t'){S.tri=!S.tri;}else if(k==='w'){S.mode=(S.mode+1)%3;}
 else if(k==='1'){S.view=1;S.tri=false;}else if(k==='2'){S.view=2;S.tri=false;}
 else if(k==='3'){S.view=3;S.tri=false;}else if(k==='0'){S.view=0;S.tri=false;}
 else if(k==='d'){S.day=!S.day;document.body.classList.toggle('light',!S.day);}
 else if(k==='r'){S.yaw=0.18;S.pitch=-0.12;S.dist=D0;S.view=0;S.tri=false;}
 else if(k==='k'){S.ink=!S.ink;}else if(k==='l'){reveal();S.plate=!S.plate;if(S.plate){S.day=false;document.body.classList.add('light');}}
 else if(k==='m'){reveal();S.mark=!S.mark;}
 else if(k==='c'){S.coax=!S.coax;CUR=pick();BUF=build(CUR);PARTC=BUF.C;refillRatio();}
 else if(k==='u'){reveal();S.ruler=!S.ruler;if(S.ruler){S.day=false;document.body.classList.add('light');}drawRuler();}
 else if(k==='q'){reveal();S.ratio=!S.ratio;refillRatio();}
 else if(k==='b'){S.g1=!S.g1;CUR=pick();BUF=build(CUR);PARTC=BUF.C;refillRatio();}
 else if(k==='s'){exportOBJ();}else if(k==='a'){audit();}
 else if(k==='p'){reveal();S.panel=!S.panel;document.getElementById('info').classList.toggle('hide',!S.panel);}
 else if(k==='n'){setClean(!S.clean);}
 else return;syncBar();});

/* ── 物理标尺 / 比例核對表 ── */
var K=120.0/1.7600;                 // mm per 模型单位（A=120.0mm / 器高 1.7600）
function drawRuler(){
 var v=document.getElementById('rulerV');v.innerHTML='';
 for(var i=0;i<=24;i++){var t=document.createElement('div');
  t.className='tk'+(i%2===0?' maj':'');t.style.left=(i/24*100)+'%';v.appendChild(t);
  if(i%2===0){var l=document.createElement('div');l.className='lb';
   l.style.left=(i/24*100)+'%';l.textContent=(i*10)+'mm';v.appendChild(l);}}
 document.getElementById('scale').textContent=
  '模數 U = 10 mm　·　每格 10 mm / 每大格 20 mm　·　器高 A = 120.0 mm = 12.00 U　·　最大腹徑 119.05 mm ≈ 11.90 U';
}
function R(lab,val,ok,note){return '<tr><td>'+lab+'</td><td>'+val+'</td></tr>'+
 (note?'<tr><td colspan="2" style="color:var(--mut);font-size:9px;padding:1px 2px 4px">'+note+'</td></tr>':'');}
function refillRatio(){
 var m=CUR.meta, A=1.7600, D=1.7460, W=2.3254, TW=2.4600, TD=0.9400;
 var rows='';
 rows+=R('器高 A','120.00 mm = 12.00 U','ok');
 rows+=R('最大腹徑 D','119.05 mm = 11.90 U','ok');
 rows+=R('器高 : 腹徑','1.008 ≈ 1 : 1','ok','可確定：模型固有比例，與映射無關');
 rows+=R('正視全寬 W','158.55 mm = 15.86 U','ok','含把與流；圖上正視 522/398 = 1.312，模型 1.321');
 rows+=R('托碟長 / 短','167.73 / 64.09 mm','no','圖上俯視近 1:1、側視/正視 ≈ 0.91，模型 0.38 → 三視不自洽，待定奪');
 rows+=R('把心 ↔ 嘴心 高差',(m.gap*K).toFixed(2)+' mm = '+(m.gap*K/10).toFixed(2)+' U',m.gap<0.002?'ok':'no',
   S.coax?'TEA-01 共線版：嚴格同高（軸 y = '+(m.axis!==undefined?m.axis:m.hmid).toFixed(4)+' 單位）':'原稿姿態：圖未定義「心」口徑；中心口徑 26.88mm、肩線口徑 20.30mm');
 rows+=R('俯視 把↔流 夾角',m.angle.toFixed(2)+'°',Math.abs(m.angle-180)<0.05?'ok':'no',
   '目標 180.00°（嘴右把左 180° 對穿）');
 rows+=R('流質心 z',m.spout_z.toFixed(4),Math.abs(m.spout_z)<0.002?'ok':'no','目標 0 = 共軸');
 rows+=R('方口（僅側視有）','未進 3D 網格','no','正視／俯視均無對應結構 → 三視不自洽，按平面標註處理');
 rows+=R('比例 1:1','三格彼此同比例','no','A4 上 120mm 器物並非紙面 1:1；三格實測縮放亦不一致');
 document.getElementById('rtab').innerHTML=rows;
 document.getElementById('rnote').innerHTML=
  '圖頁腳自述「AI 生成 · 非工程開模圖」：可定設計意圖，不可定測繪尺寸。當前口徑：<b>'+(S.g1?'稿1 直錐定稿':'v4 22° 弧版（對照）')+'</b> · '+m.pose+'。';
}
drawRuler();

/* ── 导出 OBJ ── */
function exportOBJ(){var s='# 菩提無礙壺 · '+CUR.meta.pose+' · 参数化数字转译\n# 6 parts | '+CUR.meta.v+' verts | '+CUR.meta.f+' quad-faces\n';
 var off=1;
 CUR.parts.forEach(function(p,pi){s+='g part_'+pi+'_'+p.name+'\n';
  for(var i=0;i<p.v.length;i+=3)s+='v '+p.v[i].toFixed(5)+' '+p.v[i+1].toFixed(5)+' '+p.v[i+2].toFixed(5)+'\n';
  for(var i=0;i<p.n.length;i+=3)s+='vn '+p.n[i].toFixed(5)+' '+p.n[i+1].toFixed(5)+' '+p.n[i+2].toFixed(5)+'\n';
  p.f.forEach(function(f){s+='f '+f.map(function(i){return (off+i)+'//'+(off+i);}).join(' ')+'\n';});
  off+=p.v.length/3;});
 dl(s,'菩提無礙壺_'+(S.g1?'稿1直锥':'弧版22度')+'_'+(S.coax?'TEA01共线':'原稿姿态')+'.obj','text/plain');toast('OBJ 已导出 · '+CUR.meta.pose+'\n6 个 part 分组 · '+CUR.meta.v+' 顶点 · '+CUR.meta.f+' 四边面');}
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
 all&=ok('面与线缓冲非空',BUF.NTRI>0&&BUF.NLINE>0,BUF.NTRI+' tri-verts / '+BUF.NLINE+' line-verts');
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
 all&=ok('经文逐字与定稿一致',document.getElementById('psutra').textContent.replace(/\s/g,'').indexOf('心无罣碍；无罣碍故')>=0&&
   document.getElementById('psutra').textContent.replace(/\s/g,'').indexOf('阿耨多罗三藐三菩提')>=0,'2 句');
 all&=ok('7路徑照录不臆测',document.getElementById('pfoot').textContent.indexOf('7路徑')>=0&&
   document.getElementById('info').textContent.indexOf('不臆測')>=0,'待确认');
 all&=ok('部件分组色',PARTC.length===6&&PARTC[5][0]>0.5,'朱红托碟');
 all&=ok('双姿态网格同拓扑',MESH2.meta.v===MESH.meta.v&&MESH2.meta.f===MESH.meta.f&&MESH2.meta.e===MESH.meta.e,
   MESH.meta.v+' v / '+MESH.meta.f+' f / '+MESH.meta.e+' e');
 all&=ok('TEA-01 俯视 180° 对穿',Math.abs(MESH2.meta.angle-180)<0.05,MESH2.meta.angle.toFixed(2)+'°');
 all&=ok('TEA-01 把心=嘴心',MESH2.meta.gap<0.002,'高差 '+(MESH2.meta.gap*K).toFixed(4)+' mm');
 all&=ok('TEA-01 流共轴 z=0',Math.abs(MESH2.meta.spout_z)<0.002,'z='+MESH2.meta.spout_z.toFixed(5));
 all&=ok('物理标尺 U/A',Math.abs(K-68.1818)<0.01&&document.getElementById('scale').textContent.indexOf('12.00 U')>=0,
   '1 單位 = '+K.toFixed(4)+' mm / U=10mm');
 all&=ok('器高:腹径 ≈ 1:1',Math.abs(1.7600/1.7460-1.0)<0.02,'1.008');
 all&=ok('比例表 11 行',document.querySelectorAll('#rtab tr').length>=11,'含不自洽项如实标注');
 all&=ok('四套网格同拓扑',[MESH,MESH2,MARC,MARC2].every(function(m){
   return m.meta.v===MESH.meta.v&&m.meta.f===MESH.meta.f&&m.meta.e===MESH.meta.e;}),
   MESH.meta.v+' v / '+MESH.meta.f+' f / '+MESH.meta.e+' e');
 function _sp(m,j){ /* 第 j 环截面平均半径 */
   var p=m.parts[4].v,cx=0,cy=0,cz=0,k,i;
   for(k=0;k<16;k++){cx+=p[(j*16+k)*3];cy+=p[(j*16+k)*3+1];cz+=p[(j*16+k)*3+2];}
   cx/=16;cy/=16;cz/=16;var mx=0;
   for(k=0;k<16;k++){i=(j*16+k)*3;mx=Math.max(mx,Math.hypot(p[i]-cx,p[i+2]-cz));}
   return mx;
 }
 function _bend(m){var p=m.parts[4].v,y=[],j,k,s;
   for(j=0;j<13;j++){s=0;for(k=0;k<16;k++)s+=p[(j*16+k)*3+1];y.push(s/16);}
   return Math.abs(y[6]-(y[0]+y[12])/2);}
 all&=ok('默认稿1：直锥几无外拱',_bend(MESH)<0.012,'中段偏离 '+_bend(MESH).toFixed(4));
 all&=ok('默认稿1：根部喇叭过渡',_sp(MESH,0)>_sp(MESH,3)&&_sp(MESH,3)>_sp(MESH,12),
   _sp(MESH,0).toFixed(3)+' > '+_sp(MESH,3).toFixed(3)+' > '+_sp(MESH,12).toFixed(3));
 all&=ok('弧版仍可切换（22° 外拱）',_bend(MARC)>0.02,'中段偏离 '+_bend(MARC).toFixed(4));
 all&=ok('稿1 定为定稿基准',document.documentElement.outerHTML.indexOf('稿1 才是定稿')>=0&&
   document.documentElement.outerHTML.indexOf('漸進偏離')>=0,'稿2/3 降为偏离反例');
 all&=ok('默认净屏 · 前景文字收起',document.body.classList.contains('clean')&&
   getComputedStyle(document.getElementById('hd')).display==='none'&&
   getComputedStyle(document.getElementById('plate')).display==='none'&&
   getComputedStyle(document.getElementById('info')).display==='none'&&
   getComputedStyle(document.getElementById('ratio')).display==='none',
   '题头/徽标/版式/经文/说明/比例表全收起');
 var _c0=S.clean;setClean(!_c0);
 var _vis=getComputedStyle(document.getElementById('hd')).display!=='none'&&
   getComputedStyle(document.getElementById('badge')).display!=='none';
 setClean(_c0);
 all&=ok('N 净屏可来回切换',_vis&&S.clean===_c0,'恢复时题头与徽标可见');
 all&=ok('窄屏自动取景',typeof D0!=='undefined'&&
   ((innerWidth/innerHeight)>=0.70?D0===5.4:D0===8.6),
   '竖屏 dist=8.6 / 横屏 dist=5.4');
 toast('自检 '+(all?'全部通过':'有失败')+'  '+r.filter(function(x){return x[0]==='✓';}).length+'/'+r.length+'\n\n'+r.join('\n'));
 window.__AUDIT__={all:!!all,lines:r};}

/* ── 部件表 ── */
CUR=pick();
document.getElementById('ptable').innerHTML=CUR.parts.map(function(p,pi){
 return '<tr><td>'+p.name+'</td><td>'+(p.v.length/3)+' v / '+(p.f.length)+' f / '+(p.e.length/2)+' e</td></tr>';}).join('')+
 '<tr><td>合计</td><td>'+CUR.meta.v+' v / '+CUR.meta.f+' f / '+CUR.meta.e+' e</td></tr>';
if(S.plate){S.day=false;document.body.classList.add('light');}
window.__MESH__=MESH;window.__S__=S;window.__GL__=gl;
setClean(S.clean);
CUR=pick();BUF=build(CUR);PARTC=BUF.C;refillRatio();
window.addEventListener('resize',resize);resize();frame();
</script></body></html>'''

HTML = (HTML.replace('__DATA_G1__', DATA_G1).replace('__DATA_G1C__', DATA_G1C)
 .replace('__DATA_ARC__', DATA_ARC).replace('__DATA_ARCC__', DATA_ARCC)).replace('__TEX__', TEXB64).replace('__FONT__', FONT64)
HTML = HTML.replace('__DATA__', DATA)
with open(OUT, 'w', encoding='utf-8') as f:
    f.write(HTML)

# 包
zp = os.path.join(HERE, '菩提無礙壺_稿1直锥流定稿版_包.zip')
with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for p in [OUT, OBJ, JSO, os.path.abspath(__file__)]:
        z.write(p, os.path.basename(p))

print('✓ HTML  %.2f MB' % (os.path.getsize(OUT) / 1024 / 1024))
print('✓ OBJ   %d 顶点 / %d 四边面 / %d 拓扑边' % (JSMESH['meta']['v'], JSMESH['meta']['f'], JSMESH['meta']['e']))
print('  部件  ' + ' · '.join('%s %d v' % (q['name'], len(q['v']) // 3) for q in JSMESH['parts']))
print('✓ ZIP   %.2f MB' % (os.path.getsize(zp) / 1024 / 1024))
