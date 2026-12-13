# -*- coding: utf-8 -*-
"""v4 → v5：用户打✓的 AI 稿1 改判为定稿基准。
稿1 的嘴是「直锥上扬 + 根部喇叭饱满融合 + 无掐脖」，最贴原照片；
稿2/稿3 越弯越像鹅颈，是渐进偏离而非渐进优化。
两套口径并存：B 切换，默认稿1；C 共线在各自口径内切换。
"""
import os

src = open('生成_弧形嘴设计定稿版.py', encoding='utf-8').read()

# ── ① 圈把：按稿1 小幅回调（更饱满的 D 环）──
old_h = """HCTRL = [(-0.560, 1.300, 0.0), (-0.735, 1.398, 0.0), (-0.905, 1.392, 0.0),
         (-1.000, 1.235, 0.0), (-1.005, 1.010, 0.0), (-0.915, 0.825, 0.0),
         (-0.760, 0.700, 0.0)]"""
new_h = """# v5：按用戶打✓的 AI 稿1 回調 —— D 環略放寬、下接點略低、管徑略回，
#      與稿1 的圓潤環形一致（v4 收得偏瘦）
HCTRL = [(-0.560, 1.300, 0.0), (-0.775, 1.400, 0.0), (-0.955, 1.392, 0.0),
         (-1.060, 1.225, 0.0), (-1.062, 0.990, 0.0), (-0.960, 0.800, 0.0),
         (-0.790, 0.660, 0.0)]"""
assert old_h in src; src = src.replace(old_h, new_h, 1)
src = src.replace("    rad = 0.071 * (1.0 + 0.10 * math.sin(math.pi * i / (len(HP) - 1)))",
                  "    rad = 0.076 * (1.0 + 0.10 * math.sin(math.pi * i / (len(HP) - 1)))", 1)

# ── ② 流：替换整块为「两套口径」函数 ──
g0 = src.index('# ⑤ 弧形流：')
g1 = src.index('# ⑥ 托碟：')
SPOUT = r'''# ⑤ 壺嘴：兩套口徑（v5 改判）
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

'''
src = src[:g0] + SPOUT + src[g1:]

# ── ③ 网格构建：改成按口径生成 4 套 ──
s0 = src.index('PARTS = [body, lid, knob, handle, spout, tray]')
s1 = src.index("\n# ── 壶腹「菩提壺」毛笔字曲面纹理")
BUILD = r'''# ── 按两套口径各生成「原稿姿态 + TEA-01 共线姿态」，共 4 套网格 ──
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
    MODES[mk]['coax']['meta'].update(_measure(MODES[mk]['coax']))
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
'''
src = src[:s0] + BUILD + src[s1:]

# ── ④ HTML 段 ──
i0 = src.index("HTML = r'''") + len("HTML = r'''")
i1 = src.index("'''\n\nHTML = HTML.replace", i0)
h = src[i0:i1]
def rp(o, n, c=1):
    global h
    assert o in h, 'MISS: ' + o[:110]
    h = h.replace(o, n, c)

rp('<title>菩提無礙壺 · 弧形嘴設計定稿版 · 拓扑三视</title>',
   '<title>菩提無礙壺 · 稿1 直錐流定稿版 · 拓扑三视</title>')
rp('<div id="hd"><h1>菩提無礙壺 · 弧形嘴設計定稿版</h1><p>AI 現刻三稿 → 目檢定稿 22° 弧 → 回灌 3D / TEA-01 比例全保留</p></div>',
   '<div id="hd"><h1>菩提無礙壺 · 稿1 直錐流定稿版</h1><p>用戶打✓的 AI 稿1 為定稿 / 直錐上揚 · 根部喇叭融合 / B 可切 22° 弧版對照</p></div>')
rp('<div id="badge">TOPO · ARC SPOUT · v4</div>', '<div id="badge">TOPO · 稿1 定稿 · v5</div>')
rp('<h2>v4 · AI 現刻 → 弧形嘴設計定稿</h2>', '<h2>v5 · 改判：稿1 才是定稿</h2>')

# info 整块重写（v4 全部说明作废，避免残留「渐进优化」口径）
a = h.index('<div id="info">')
b = h.index('<div id="bar"></div>')
info_new = '''<div id="info">
 <h2>v5 · 改判：稿1 才是定稿</h2>
 <table id="ptable"></table>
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
 <p><b>鍵位</b>：拖拽 · 滾輪 · <b>B 稿1/弧版</b> · C 共線 · U 標尺 · Q 比例表 · T 三視 · W 三態 ·
 1/2/3 正/側/俯 · D 底 · K 字 · L 版式 · M 標註 · R 復位 · S OBJ · A 自檢 · P 說明</p>
 <p style="color:#c8a06a">參考圖為 AI 生成的設計稿；壺腹三字為書法化近似紋理，非原稿筆意逐筆復刻。
 參數化數字轉譯，非考古測繪級復原；非機構參與、不作斷代／鑑定／館藏依據。TEA-01 圖頁腳自述「AI 生成 · 非工程開模圖」。</p>
</div>
'''
h = h[:a] + info_new + h[b:]

# 四套网格 + pick
rp('var MESH = JSON.parse(atob("__DATA__"));\nvar MESH2 = JSON.parse(atob("__DATA2__"));\nvar CUR=MESH;',
'''var MESH  = JSON.parse(atob("__DATA_G1__"));     // 稿1 直錐 · 原稿姿態（默認）
var MESH2 = JSON.parse(atob("__DATA_G1C__"));    // 稿1 直錐 · TEA-01 共線
var MARC  = JSON.parse(atob("__DATA_ARC__"));    // v4 22° 弧版 · 原稿姿態
var MARC2 = JSON.parse(atob("__DATA_ARCC__"));   // v4 22° 弧版 · TEA-01 共線
var CUR;
function pick(){ return S.g1 ? (S.coax?MESH2:MESH) : (S.coax?MARC2:MARC); }''')
rp('var BUF=build(MESH),PARTC=BUF.C;', 'var BUF=build(MESH),PARTC=BUF.C;')  # 顶层 flat 需要 PARTC 立即就绪

# 状态
rp('ink:true,plate:true,mark:true,coax:false,ruler:false,ratio:false,',
   'ink:true,plate:true,mark:true,coax:false,ruler:false,ratio:false,g1:true,')

# 初始化：在 frame() 前先装配 BUF
rp('if(S.plate){S.day=false;document.body.classList.add(\'light\');}\nwindow.addEventListener(\'resize\',resize);resize();frame();',
   "if(S.plate){S.day=false;document.body.classList.add('light');}\n"
   "CUR=pick();BUF=build(CUR);PARTC=BUF.C;refillRatio();\n"
   "window.addEventListener('resize',resize);resize();frame();")

# C 共线（两处：按钮 + keydown）
rp("['C 共线',function(){S.coax=!S.coax;CUR=S.coax?MESH2:MESH;BUF=build(CUR);refillRatio();}],",
   "['C 共线',function(){S.coax=!S.coax;CUR=pick();BUF=build(CUR);PARTC=BUF.C;refillRatio();}],")
rp(" else if(k==='c'){S.coax=!S.coax;CUR=S.coax?MESH2:MESH;BUF=build(CUR);refillRatio();}",
   " else if(k==='c'){S.coax=!S.coax;CUR=pick();BUF=build(CUR);PARTC=BUF.C;refillRatio();}")

# 按钮追加 B
rp(" ['Q 比例表',function(){S.ratio=!S.ratio;refillRatio();}]\n];",
   " ['Q 比例表',function(){S.ratio=!S.ratio;refillRatio();}],\n"
   " ['B 稿1/弧版',function(){S.g1=!S.g1;CUR=pick();BUF=build(CUR);PARTC=BUF.C;refillRatio();}]\n];")
rp('(i===16&&S.coax)||(i===17&&S.ruler)||(i===18&&S.ratio);',
   '(i===16&&S.coax)||(i===17&&S.ruler)||(i===18&&S.ratio)||(i===19&&S.g1);')
rp(" else if(k==='q'){S.ratio=!S.ratio;refillRatio();}\n else if(k==='s'){exportOBJ();}else if(k==='a'){audit();}",
   " else if(k==='q'){S.ratio=!S.ratio;refillRatio();}\n"
   " else if(k==='b'){S.g1=!S.g1;CUR=pick();BUF=build(CUR);PARTC=BUF.C;refillRatio();}\n"
   " else if(k==='s'){exportOBJ();}else if(k==='a'){audit();}")

# 导出文件名四组合
rp("dl(s,(S.coax?'菩提無礙壺_TEA01共线':'菩提無礙壺_原稿姿态')+'.obj','text/plain');toast('OBJ 已导出 · '+CUR.meta.pose+",
   "dl(s,'菩提無礙壺_'+(S.g1?'稿1直锥':'弧版22度')+'_'+(S.coax?'TEA01共线':'原稿姿态')+'.obj','text/plain');toast('OBJ 已导出 · '+CUR.meta.pose+")

# 比例表 note 里的姿态文字
rp("'圖頁腳自述「AI 生成 · 非工程開模圖」：可定設計意圖，不可定測繪尺寸。當前姿態：<b>'+m.pose+'</b>。';",
   "'圖頁腳自述「AI 生成 · 非工程開模圖」：可定設計意圖，不可定測繪尺寸。當前口徑：<b>'+(S.g1?'稿1 直錐定稿':'v4 22° 弧版（對照）')+'</b> · '+m.pose+'。';")

# 自检：替换 v4 三条弧形断言为两套口径硬断言
rp(""" all&=ok('弧形流 13 环',CUR.parts[4].v.length/3===208,'208 顶点 / 16 段截面');
 all&=ok('弧形流曲率 > 0',(function(){var p=CUR.parts[4].v,y=[],n=p.length/3;
   for(var j=0;j<13;j++){var s=0;for(var k=0;k<16;k++)s+=p[(j*16+k)*3+1];y.push(s/16);}
   var d=y[6]-(y[0]+y[12])/2;return d<-0.02;})(),'中段低于根-口连线');
 all&=ok('弧形流三段渐缩',(function(){var p=CUR.parts[4].v;
   function R(j){var cx=0,cy=0,cz=0;for(var k=0;k<16;k++){cx+=p[(j*16+k)*3];cy+=p[(j*16+k)*3+1];cz+=p[(j*16+k)*3+2];}
    var mx=0;for(var k=0;k<16;k++){var dx=p[(j*16+k)*3]-cx/16,dz=p[(j*16+k)*3+2]-cz/16;mx=Math.max(mx,Math.hypot(dx,dz));}return mx;}
   return R(0)>R(6)&&R(6)>R(12);})(),'根 > 中 > 口');""",
""" all&=ok('四套网格同拓扑',[MESH,MESH2,MARC,MARC2].every(function(m){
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
   document.documentElement.outerHTML.indexOf('漸進偏離')>=0,'稿2/3 降为偏离反例');""")

src = src[:i0] + h + src[i1:]
src = src.replace("HTML = HTML.replace('__DATA__', DATA).replace('__DATA2__', DATA2)",
"""HTML = (HTML.replace('__DATA_G1__', DATA_G1).replace('__DATA_G1C__', DATA_G1C)
 .replace('__DATA_ARC__', DATA_ARC).replace('__DATA_ARCC__', DATA_ARCC))""")
src = src.replace('菩提無礙壺_弧形嘴设计定稿版.html', '菩提無礙壺_稿1直锥流定稿版.html')
src = src.replace('菩提無礙壺_弧形嘴设计定稿版_包.zip', '菩提無礙壺_稿1直锥流定稿版_包.zip')
src = src.replace('菩提無礙壺_弧形嘴.obj', '菩提無礙壺_稿1直锥流.obj')
src = src.replace('生成_弧形嘴设计定稿版.py', '生成_稿1直锥流定稿版.py')
src = src.replace('菩提無礙壺 · 弧形嘴設計定稿版 · 拓扑三视（v4）', '菩提無礙壺 · 稿1 直錐流定稿版 · 拓扑三视（v5）', 1)

# 尾部打印改用 JSMESH['meta']（v4 的 allv/allf/alledge/PARTS 已不存在）
_old_tail = """print('✓ OBJ   %d 顶点 / %d 四边面 / %d 拓扑边' % (allv, allf, alledge))
print('  部件  ' + ' · '.join('%s %d v' % (p.name, len(p.v)) for p in PARTS))"""
_new_tail = """print('✓ OBJ   %d 顶点 / %d 四边面 / %d 拓扑边' % (JSMESH['meta']['v'], JSMESH['meta']['f'], JSMESH['meta']['e']))
print('  部件  ' + ' · '.join('%s %d v' % (q['name'], len(q['v']) // 3) for q in JSMESH['parts']))"""
assert _old_tail in src, 'tail miss'
src = src.replace(_old_tail, _new_tail, 1)

# ── 初始化顺序修复 ──
# ① 顶层的 refillRatio() 会在 CUR 赋值前抛错 → 只保留 drawRuler()，比例表由初始化时填
src = src.replace('drawRuler();refillRatio();\n\n/* ── 导出 OBJ ── */',
                  'drawRuler();\n\n/* ── 导出 OBJ ── */', 1)
# ② 全局调试句柄提前到 frame() 之前，避免任何一帧异常导致句柄缺失
_old_init = """CUR=pick();BUF=build(CUR);PARTC=BUF.C;refillRatio();
window.addEventListener('resize',resize);resize();frame();
window.__MESH__=MESH;window.__S__=S;window.__GL__=gl;"""
_new_init = """window.__MESH__=MESH;window.__S__=S;window.__GL__=gl;
CUR=pick();BUF=build(CUR);PARTC=BUF.C;refillRatio();
window.addEventListener('resize',resize);resize();frame();"""
assert _old_init in src, 'init block miss'
src = src.replace(_old_init, _new_init, 1)
# ③ 7路徑断言改成查 v5 info 的实际措辞
src = src.replace("document.getElementById('info').textContent.indexOf('未展开条目')>=0,'待确认');",
                  "document.getElementById('info').textContent.indexOf('不臆測')>=0,'待确认');", 1)
# ④ 部件表在 CUR 赋值之前执行会抛错 → 提前 pick()
_old_pt = "/* ── 部件表 ── */\ndocument.getElementById('ptable').innerHTML=CUR.parts.map"
_new_pt = "/* ── 部件表 ── */\nCUR=pick();\ndocument.getElementById('ptable').innerHTML=CUR.parts.map"
assert _old_pt in src, 'ptable block miss'
src = src.replace(_old_pt, _new_pt, 1)


# ⑤ 共线 meta 补 axis（refillRatio 的 toFixed 依赖），双保险
src = src.replace("    MODES[mk]['coax']['meta'].update(_measure(MODES[mk]['coax']))\n    MODES[mk]['coax']['meta']['mode'] = mk",
"""    _cm = _measure(MODES[mk]['coax'])
    MODES[mk]['coax']['meta'].update(_cm)
    MODES[mk]['coax']['meta']['axis'] = _cm['hmid']
    MODES[mk]['coax']['meta']['mode'] = mk""", 1)
src = src.replace("m.axis.toFixed(4)", "(m.axis!==undefined?m.axis:m.hmid).toFixed(4)", 1)

open('生成_稿1直锥流定稿版.py', 'w', encoding='utf-8').write(src)

# ── v5.1 净屏补丁：派生完成后对生成器二次写入（幂等） ──
import subprocess as _sp, sys as _sys
for _s in ('_apply_clean_ui.py', '_apply_mobile_frame.py'):
    _sp.run([_sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), _s)],
            cwd=os.path.dirname(os.path.abspath(__file__)), check=True)

print('✓ 生成_稿1直锥流定稿版.py', len(src.splitlines()), '行')
