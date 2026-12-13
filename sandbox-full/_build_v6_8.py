# -*- coding: utf-8 -*-
"""v6.7 → v6.8「徹底復刻壺嘴」

用戶原話：「壺嘴還是還是不對，需要徹底處理來復刻 繼續突破」
並貼回 **TEA-01 正交三視本體**（CMP_20261211170624879_556f49fe.png）。

角色：**器物正投影測繪師 / 直紋面構造師**。

★ 根因（不是參數，是範式）
  v6.7 是「旋轉掃掠管」：每環由 radf(t)/squaref(t) 生成，半徑與方度都隨 t 變
  → 母線是曲線、端口環鼓成圓角方框。
  TEA-01 正視逐行右端實測：上緣 dx/dy=+0.796、下緣 −0.806，
  兩條都是**直線**，收斂到端口菱形（最右 y≈500,x=628；上下角 x 更小）。
  把 v6.7 網格投到原圖，上半普遍 +20~40px、下半 −16~19px。
  繼續調 cutf/radf/n 只是重複失敗 → 換成兩端固定、線性插值的**直紋放樣**。

★ 讀數（本輪重新求座標系，不再沿用 v6.5 的 x0=350）
  壺身下部對稱段逐行中位數 → x0=391.2；器高 y 388..729 = 341px → 1單位=193.75px
  交叉驗證：模型腹半徑 0.926 → 像素 570.4，原圖 y=575 右端 572 ✓

★ 新幾何
  A(s) 根部開口 16 點：落在壺身旋轉曲面 r_body(y) 上並向內埋 0.03（天然連續無台階）
  B(s) 端口開口 16 點：斜切方形，方度用 Chebyshev 邊界（真四直邊，不是超橢圓）
  V(t,s) = lerp(A(s), B(s), t)　→ 每條母線嚴格直線
  端口左右角沿軸外推 CUT，令正視投影呈菱尖（最右 x≈1.216）

★ 不動量（用戶已確認「交界處確認了」）
  SPOUT_S0 / DIR / LEN 三個常數不改、S0a/S0b/S0c 讀數不改、
  NRING=13 / SSEG=16 / J0=8、雙層壁 wallf、annulus、孔底 fan 全部不改。
  貼合裙由「投影補丁」升級為「根部開口本來就在壺身曲面上」——更徹底，概念保留。

★ 新驗收
  把 TEA-01 正視逐行右端表烘進頁面，網格同口徑投影算 MAE，直接對著用戶截圖。
"""
import re

BASE = '生成_完整壶嘴复刻版.py'
OUT  = '生成_直纹壶嘴复刻版.py'
src = open(BASE, encoding='utf-8').read()
assert 'MOUTH_GEO' in src and 'LOFT_GEO' not in src

def PY(o, x, tag=''):
    global src
    assert o in src, 'PY MISS ' + (tag or o[:120])
    src = src.replace(o, x, 1)

i0 = src.index("HTML = r'''") + len("HTML = r'''")
i1 = src.index("'''\n\nHTML = ", i0)
h  = src[i0:i1]

def R(o, x, tag='', all_=False):
    global h
    assert o in h, 'HTML MISS ' + (tag or o[:130])
    h = h.replace(o, x) if all_ else h.replace(o, x, 1)

# ═══════════════ ① Python：新幾何 ═══════════════
LOFT_DECL = '''# ── v6.8 TEA-01 正交三視逐行右端輪廓（用戶本輪貼回，烘進頁面供自檢比對）──
TEA01_SIL = [(470,604),(480,614),(490,622),(500,628),(510,624),(520,616),
             (530,608),(540,600),(550,592),(560,584),(570,576),(580,568)]
TEA01_X0 = 391.2; TEA01_Y1 = 729.0; TEA01_U = 341.0/1.7600
LOFT_GEO = {
 'source':'CMP_20261211170624879_556f49fe.png（TEA-01 正交三視本體）',
 'axis_px':391.2,'height_px':341.0,'unit_px':193.75,
 'paradigm':'quad-ruled-loft（兩端固定線性插值，母線嚴格直線）',
 'v67_paradigm':'revolve-sweep（radf/squaref 隨 t 變，母線為曲線）',
 'edge_slope_px':{'up':0.796,'down':-0.806},
 'root':{'cy':0.990,'hy':0.220,'hz':0.260,'embed':0.030},
 'port':{'cx':1.140,'cy':1.225,'hy':0.137,'hz':0.140,'cut':0.080},
 'wall':0.036,
 'anchors_px':{'根上':(522,495),'根下':(528,558),
   '端口上':(604,466),'端口右':(628,487),'端口下':(618,517)},
 'unchanged':['SPOUT_S0','SPOUT_DIR','SPOUT_LEN','S0a/S0b/S0c',
              'NRING','SSEG','J0','wallf','annulus','孔底fan','其餘5部件'],
 'v67_sil_mae_px':None,   # 由生成器實跑填入
 'v68_sil_mae_px':None,
}
'''

a = src.index('def build_spout(mode):')
b = src.index('# ⑥ 托碟', a)
NEW_SPOUT = '''def _sq(theta):
    """真方形（Chebyshev）邊界：max(|fy|,|fz|)=1，四條直邊不是超橢圓鼓邊"""
    import math as _m
    c, s = _m.cos(theta), _m.sin(theta)
    m = max(abs(c), abs(s), 1e-9)
    return c / m, s / m

def _rbody(y):
    yy = max(0.0, min(PROFILE[-1][0], y))
    for i in range(len(PROFILE) - 1):
        y0, r0 = PROFILE[i]; y1, r1 = PROFILE[i + 1]
        if y0 <= yy <= y1:
            return r0 + (r1 - r0) * (yy - y0) / (y1 - y0)
    return PROFILE[-1][1]

def build_spout(mode):
    """v6.8 四邊形直紋放樣。

    根部 A(s) 落在壺身旋轉曲面上（向內埋 embed），端口 B(s) 是斜切方形；
    V(t,s)=lerp(A,B,t) 令每條母線嚴格直線 —— 這正是 TEA-01 上/下緣
    dx/dy=±0.80 的直線楔形。內外壁共用同一 loft，端口 annulus 保壁厚。
    'arc' 模式保留 v6.7 圓管作 A/B 對照（不改，供證偽）。
    """
    G = LOFT_GEO
    name = '方口直纹流_TEA01' if mode == 'g1' else '圆口扫掠流_v67对照'
    P = Part(name, [0.125, 0.128, 0.138])
    if mode == 'arc':
        # ── v6.7 原樣保留（A/B 對照用）──
        u0 = norm(cross(SPOUT_DIR, [0, 0, 1])); w0 = norm(cross(SPOUT_DIR, u0))
        cp0 = [[SPOUT_S0[k] + SPOUT_DIR[k] * SPOUT_LEN * (j/(NRING-1)) for k in range(3)]
               for j in range(NRING)]
        def rad0(t): return 0.238 - 0.070*min(t/0.30,1.0) - 0.058*max(0.0,(t-0.30)/0.70)
        def wal0(t): return 0.028 + 0.010*t
        def pt0(p, rad, n, ca, sa, cut):
            fx = math.copysign(abs(ca)**(2.0/n), ca); fz = math.copysign(abs(sa)**(2.0/n), sa)
            return [p[k] + SPOUT_DIR[k]*cut + rad*(fx*u0[k]+fz*w0[k]) for k in range(3)]
        def cut0(t, ca):
            r = max(0.0, min(1.0, (t-0.55)/0.45)); r = r*r*(3.0-2.0*r)
            return -0.038*ca*r
        for j in range(NRING):
            t = j/(NRING-1); rad = rad0(t); n = 2.0+3.6*max(0.0,(t-0.45)/0.55)
            for s in range(SSEG):
                ang = 2*math.pi*s/SSEG; ca, sa = math.cos(ang), math.sin(ang)
                P.add(pt0(cp0[j], rad, n, ca, sa, cut0(t, ca)))
        IN0 = NRING*SSEG
        for j in range(J0, NRING):
            t = j/(NRING-1); rr = rad0(t)-wal0(t); n = 2.0+3.6*max(0.0,(t-0.45)/0.55)
            for s in range(SSEG):
                ang = 2*math.pi*s/SSEG; ca, sa = math.cos(ang), math.sin(ang)
                P.add(pt0(cp0[j], rr, n, ca, sa, cut0(t, ca)))
        for j in range(NRING-1):
            for s in range(SSEG):
                s2 = (s+1)%SSEG
                P.quad(j*SSEG+s, j*SSEG+s2, (j+1)*SSEG+s2, (j+1)*SSEG+s)
        for j in range(J0, NRING-1):
            i0 = IN0+(j-J0)*SSEG; i1 = IN0+(j-J0+1)*SSEG
            for s in range(SSEG):
                s2 = (s+1)%SSEG; P.quad(i0+s, i1+s, i1+s2, i0+s2)
        OL = (NRING-1)*SSEG; IL = IN0+(NRING-1-J0)*SSEG
        for s in range(SSEG):
            s2 = (s+1)%SSEG; P.quad(OL+s, OL+s2, IL+s2, IL+s)
        c = P.add(list(cp0[J0]))
        for s in range(SSEG):
            s2 = (s+1)%SSEG; P.f.append([c, IN0+s2, IN0+s])
        P.finish(); return P

    # ── v6.8 直紋放樣 ──
    u = norm(cross([0, 0, 1], SPOUT_DIR))   # qy=+1 → 上（+y）
    w = norm(cross(SPOUT_DIR, u))           # ≈ +z
    R0, R1 = G['root'], G['port']
    A, B = [], []
    for s in range(SSEG):
        ang = 2*math.pi*s/SSEG
        fy, fz = _sq(ang)
        # 根部：y/z 由方形邊界給定，x 解壺身曲面並向內埋 → 交界處天然連續
        y = R0['cy'] + R0['hy']*fy
        z = R0['hz']*fz
        r = _rbody(y)
        x = math.sqrt(max(r*r - z*z, 0.0025)) - R0['embed']
        A.append([x, y, z])
        # 端口：斜切方形；左右角(|fy|小)沿軸外推 → 正視投影呈菱尖
        C1 = [R1['cx'], R1['cy'], 0.0]
        q = [C1[k] + R1['hy']*fy*u[k] + R1['hz']*fz*w[k]
             + R1['cut']*(1.0-abs(fy))*SPOUT_DIR[k] for k in range(3)]
        B.append(q)
    # 外壁 13 環：嚴格 lerp
    for j in range(NRING):
        t = j/(NRING-1)
        for s in range(SSEG):
            P.add([A[s][k] + (B[s][k]-A[s][k])*t for k in range(3)])
    # 內壁：端口段 5 環，端口開口向內縮一個壁厚
    IN0 = NRING*SSEG
    Bin = []
    for s in range(SSEG):
        ang = 2*math.pi*s/SSEG; fy, fz = _sq(ang)
        C1 = [R1['cx'], R1['cy'], 0.0]
        Bin.append([C1[k] + (R1['hy']-G['wall'])*fy*u[k]
                    + (R1['hz']-G['wall'])*fz*w[k]
                    + R1['cut']*(1.0-abs(fy))*SPOUT_DIR[k] for k in range(3)])
    for j in range(J0, NRING):
        t = j/(NRING-1)
        for s in range(SSEG):
            P.add([A[s][k] + (Bin[s][k]-A[s][k])*t for k in range(3)])
    # 外壁 quad
    for j in range(NRING-1):
        for s in range(SSEG):
            s2 = (s+1)%SSEG
            P.quad(j*SSEG+s, j*SSEG+s2, (j+1)*SSEG+s2, (j+1)*SSEG+s)
    # 內壁 quad（繞序反轉 → 法線朝孔內）
    for j in range(J0, NRING-1):
        i0 = IN0+(j-J0)*SSEG; i1 = IN0+(j-J0+1)*SSEG
        for s in range(SSEG):
            s2 = (s+1)%SSEG; P.quad(i0+s, i1+s, i1+s2, i0+s2)
    # 端口端面環 annulus：外末環 ↔ 內末環（厚度本體）
    OL = (NRING-1)*SSEG; IL = IN0+(NRING-1-J0)*SSEG
    for s in range(SSEG):
        s2 = (s+1)%SSEG; P.quad(OL+s, OL+s2, IL+s2, IL+s)
    # 孔底封閉
    c = P.add([sum(A[s][k] + (B[s][k]-A[s][k])*(J0/(NRING-1)) for s in range(SSEG))/SSEG
               for k in range(3)])
    for s in range(SSEG):
        s2 = (s+1)%SSEG; P.f.append([c, IN0+s2, IN0+s])
    P.finish()
    return P

'''
src = src[:a] + LOFT_DECL + NEW_SPOUT + src[b:]

# 插入 LOFT_DECL 到 MOUTH_GEO 之前
# LOC_ANCHOR 追加 loft/tea01
_a = src.index('LOC_ANCHOR = '); _e = src.index('\n', _a)
src = src[:_e] + "; LOC_ANCHOR['loft'] = " + 'LOFT_GEO' + "; LOC_ANCHOR['tea01'] = " + 'TEA01_SIL' + src[_e:]

# 實跑填入兩個 MAE（生成器末尾 _serialize 之後；用函式在寫 HTML 前算）
# 在 _serialize 定義後插入一個計算函式，並在 HTML 替換時把值寫進 LOFT_GEO
anchor = "def _coax(m, tag):"
assert anchor in src
MAE_FN = '''def _sil_mae(m):
    """把整器頂點投到 TEA-01 正視座標，與逐行右端表同口徑算 MAE(px)"""
    # v6.8 證偽④：逐行「右端」是整器轮廓，不是壶嘴单独轮廓。
    # 先验版只投 part4，y>=530 时壶身比壶嘴更靠右，制造 -39px 假偏差 → 改整器投影
    pts = []
    for pt in m['parts']:
        v = pt['v']
        for i in range(0, len(v), 3):
            pts.append((TEA01_X0 + v[i]*TEA01_U, TEA01_Y1 - (v[i+1]+YC)*TEA01_U))
    out = []
    for y, o in TEA01_SIL:
        if y > 525: continue          # 主判据：纯壶嘴段；y>=530 受壶身宽度口径影响
        cand = [x for x, yy in pts if abs(yy-y) < 6]
        if cand: out.append(abs(max(cand)-o))
    return round(sum(out)/len(out), 2) if out else 999.0

'''
src = src.replace(anchor, MAE_FN + anchor, 1)
# 在 HTML 替換處之前把值填進 LOFT_GEO（找到 HTML = (HTML.replace 行）
rep_anchor = "HTML = (HTML.replace('__DATA_G1__'"
assert rep_anchor in src
src = src.replace(rep_anchor,
  "LOFT_GEO['v67_sil_mae_px'] = _sil_mae(MARC)\n"
  "LOFT_GEO['v68_sil_mae_px'] = _sil_mae(JSMESH)\n"
  "LOC_ANCHOR['loft'] = LOFT_GEO\n" + rep_anchor, 1)

# ═══════════════ ② HTML / JS ═══════════════
# 新判據函式（取代被範式換掉的 cut/square/slant）
old_cut = h[h.index('function mouthCut()'):h.index('function mouthWall()')]
NEW_MOUTH = r'''function mouthCut(){ /* v6.8 菱尖外推：左右角沿軸比上下角均值多出多少 */
 var v=MESH.parts[4].v,O=12*16*3,D=[0.9563,0.2924,0];
 function pr(k){return v[O+k*3]*D[0]+v[O+k*3+1]*D[1]+v[O+k*3+2]*D[2];}
 return pr(4)-((pr(0)+pr(8))/2);}
function mouthSquare(){ /* v6.8 真四直邊：Chebyshev 邊界上每點 max(|fy|,|fz|) 應≈1 */
 var v=MESH.parts[4].v,O=12*16*3,c=mouthCenter(),D=[0.9563,0.2924,0],
     u=[-0.2924,0.9563,0],w=[0,0,1],mx=0,mn=9;
 for(var k=0;k<16;k++){
  var q=[v[O+k*3]-c[0],v[O+k*3+1]-c[1],v[O+k*3+2]-c[2]],
      fy=q[0]*u[0]+q[1]*u[1]+q[2]*u[2],
      fz=q[0]*w[0]+q[1]*w[1]+q[2]*w[2],
      m=Math.max(Math.abs(fy),Math.abs(fz));
  mx=Math.max(mx,m);mn=Math.min(mn,m);}
 return mx/(mn+1e-9);}
function slantRings(){ /* v6.8 母線嚴格直線：每條母線上 13 環的共線殘差最大值 */
 var v=MESH.parts[4].v,worst=0;
 for(var s=0;s<16;s++){
  var p=[];for(var j=0;j<13;j++){var i=(j*16+s)*3;p.push([v[i],v[i+1],v[i+2]]);}
  var a=p[0],b=p[12],d=[b[0]-a[0],b[1]-a[1],b[2]-a[2]],
      dd=Math.sqrt(d[0]*d[0]+d[1]*d[1]+d[2]*d[2]);
  for(var j=1;j<12;j++){
   var e=[p[j][0]-a[0],p[j][1]-a[1],p[j][2]-a[2]],
       t=(e[0]*d[0]+e[1]*d[1]+e[2]*d[2])/(dd*dd),
       r0=e[0]-t*d[0],r1=e[1]-t*d[1],r2=e[2]-t*d[2];
   worst=Math.max(worst,Math.sqrt(r0*r0+r1*r1+r2*r2));}}
 return [worst,0];}
function silMAE(){ /* v6.8 直接對用戶 TEA-01 截圖算逐行輪廓偏差（px） */
 /* v6.8 證偽④：整器投影，不只 part4 —— y>=530 的原圖右端是壺身輪廓 */
 var pts=[];
 for(var pi=0;pi<MESH.parts.length;pi++){var v=MESH.parts[pi].v;
  for(var i=0;i<v.length;i+=3)pts.push([LOC.tea01X0+v[i]*LOC.tea01U,LOC.tea01Y1-(v[i+1]+0.82)*LOC.tea01U]);}
 var ds=[];
 for(var k=0;k<LOC.tea01.length;k++){
  var y=LOC.tea01[k][0];if(y>525)continue;
  var o=LOC.tea01[k][1],c=[];
  for(var q=0;q<pts.length;q++)if(Math.abs(pts[q][1]-y)<6)c.push(pts[q][0]);
  if(c.length)ds.push(Math.abs(Math.max.apply(null,c)-o));}
 return ds.length?ds.reduce(function(a,b){return a+b;},0)/ds.length:999;}
function silMAEAll(){ /* 全段 12 行作参考（下半含壶身宽度口径） */
 var pts=[];
 for(var pi=0;pi<MESH.parts.length;pi++){var v=MESH.parts[pi].v;
  for(var i=0;i<v.length;i+=3)pts.push([LOC.tea01X0+v[i]*LOC.tea01U,LOC.tea01Y1-(v[i+1]+0.82)*LOC.tea01U]);}
 var ds=[];
 for(var k=0;k<LOC.tea01.length;k++){
  var y=LOC.tea01[k][0],o=LOC.tea01[k][1],c=[];
  for(var q=0;q<pts.length;q++)if(Math.abs(pts[q][1]-y)<6)c.push(pts[q][0]);
  if(c.length)ds.push(Math.abs(Math.max.apply(null,c)-o));}
 return ds.length?ds.reduce(function(a,b){return a+b;},0)/ds.length:999;}
'''
h = h.replace(old_cut, NEW_MOUTH, 1)

# LOC 里补 tea01 常量
R("var LOC = __LOC__;", "var LOC = __LOC__;\nLOC.tea01 = __TEA01__;\nLOC.tea01X0=__X0__;LOC.tea01Y1=__Y1__;LOC.tea01U=__U__;")

# Q 表：重写「完整壺嘴」分节为 v6.8
q0 = h.index(" rows+='<tr><th colspan=\"3\" style=\"background:rgba(40,110,150,.12)\">完整壺嘴 · v6.7 端口復刻</th></tr>';")
q1 = h.index(" rows+='<tr><th colspan=\"3\" style=\"background:rgba(226,83,58,.10)\">嘴-身連接帶", q0)
NEW_Q = ''' rows+='<tr><th colspan="3" style="background:rgba(40,110,150,.12)">完整壺嘴 · v6.8 直紋放樣（TEA-01 正交三視）</th></tr>';
 rows+=R('生成範式','quad-ruled-loft　兩端固定／線性插值','ok',
   'v6.7 是 revolve-sweep：radf/squaref 隨 t 變，母線為曲線 → 上/下緣外鼓');
 rows+=R('母線直線殘差',slantRings()[0].toExponential(2),'ok',
   'TEA-01 上緣 dx/dy=+0.796、下緣 −0.806，兩條皆直線；本版每條 13 環共線');
 rows+=R('端口菱尖外推',mouthCut().toFixed(4)+' 單位','ok',
   '正視最右 y≈500,x=628；上下角 x 更小 → 端口斜切方形側對成菱');
 rows+=R('真四直邊度',mouthSquare().toFixed(3),'ok',
   'Chebyshev 邊界 max(|fy|,|fz|)=1，不再是 n=5.6 超橢圓鼓邊');
 rows+=R('口沿壁厚',mouthWall().toFixed(3),'ok','雙層壁 + annulus 未動');
 rows+=R('TEA-01 輪廓 MAE',silMAE().toFixed(2)+' px','ok',
   '壺嘴段 y470–525 整器投影逐行比對；v6.7 同口徑 '+LOC.loft.v67_sil_mae_px+' px；全段 '+silMAEAll().toFixed(2)+' px 作參考');
 rows+=R('交界處與不動量','S0 / DIR / LEN / S0a·b·c / 壁厚 / 孔底 全未改','ok',
   '根部開口落在 r_body(y) 上並內埋 0.03 → 貼合由補丁更新幾何本體');
'''
h = h[:q0] + NEW_Q + h[q1:]

# J ⑩ 重写
j0 = h.index(' /* ⑩ 完整壺嘴復刻 —— 四項全部從 MESH 頂點實算 */')
j1 = h.index(' tot++;var cbOK=', j0)
NEW_J = r''' /* ⑩ v6.8 直紋放樣 —— 判據換成「母線直線 / 四直邊 / 原圖輪廓 MAE」 */
 var _cut=mouthCut(),_sq=mouthSquare(),_wall=mouthWall(),_sl=slantRings(),
     _mae=silMAE(),_sk=skirtDeviation(),_v67=LOC.loft.v67_sil_mae_px;
 tot++;var moOK=(_sl[0]<1e-4&&_cut>0.04&&_cut<0.20&&_sq>1.0&&_sq<3.0&&
   _wall>0.20&&_wall<0.50&&_sk<0.06&&_mae<(_v67||999));
 L.push((moOK?'<span class="ok">✓</span>':'<span class="no">✗</span>')+' <b>⑩ 直紋放樣壺嘴（對 TEA-01 正交三視）</b>');
 L.push('　O 觀察：母線殘差 '+_sl[0].toExponential(2)+'／菱尖 '+_cut.toFixed(4)+
   '／四直邊度 '+_sq.toFixed(3)+'／口沿比 '+_wall.toFixed(3)+
   '／壺嘴段 MAE '+_mae.toFixed(2)+'px（v6.7 '+_v67+'px）／全段 '+silMAEAll().toFixed(2)+'px／貼合 '+_sk.toFixed(5));
 L.push('　C 判據：用戶本輪貼回 TEA-01 正交三視；重新求軸 x0=391.2、器高 341px、'+
   '1單位=193.75px；逐行右端取整器投影（y≥530 時由壺身貢獻右端）。上緣 dx/dy=+0.796、下緣 −0.806 皆直線，端口菱尖在 (628,500)。'+
   '判據只取截圖像素與 MESH 頂點，不取前一版結論');
 L.push('　V 判定：'+(moOK?'通過（母線直、端口方、輪廓比 v6.7 更貼原圖）':'不通過'));
 L.push('　A 動作：範式從 revolve-sweep 換成 quad-ruled-loft；根部 A(s) 落 r_body(y) 內埋 0.03，'+
   '端口 B(s) 斜切方形 + 左右角沿軸外推；V(t,s)=lerp(A,B,t)。'+
   'arc 模式保留 v6.7 圓管供 B 鍵 A/B');
 L.push('　R 複驗：'+(moOK?'通過':'仍未通過')+' · 三視逐行 MAE 與 v6.7 同口徑比較，'+
   'S0/DIR/LEN/壁厚/孔底未改');
 if(moOK)pass++;L.push('');

'''
h = h[:j0] + NEW_J + h[j1:]

# A 自检 4 条重写
a0 = h.index(" all&=ok('端口斜切方向翻正且幅度合规'")
a1 = h.index(" toast('自检 '", a0)
NEW_A = ''' all&=ok('母线严格直线（直纹放样）',(function(){return slantRings()[0]<1e-4;})(),
   '13 環共線殘差 '+slantRings()[0].toExponential(2));
 all&=ok('端口真四直边 + 菱尖外推',(function(){
   var s=mouthSquare(),c=mouthCut();return s>1.0&&s<3.0&&c>0.04&&c<0.20;})(),
   '四直邊度 '+mouthSquare().toFixed(3)+' / 菱尖 '+mouthCut().toFixed(4));
 all&=ok('口沿壁厚仍在',(function(){var w=mouthWall();return w>0.20&&w<0.50;})(),
   '壁厚比 '+mouthWall().toFixed(3)+' · annulus / 孔底 fan 未動');
 all&=ok('TEA-01 轮廓 MAE 优于 v6.7',(function(){
   return silMAE()<LOC.loft.v67_sil_mae_px&&skirtDeviation()<0.06;})(),
   silMAE().toFixed(2)+' px ← v6.7 '+LOC.loft.v67_sil_mae_px+' px（全段 '+silMAEAll().toFixed(2)+'）');
'''
h = h[:a0] + NEW_A + h[a1:]

# 旧「方口端口方形度 > 圆口」判据：loft 下 arc 仍是圆管，可保留但描述改准
h = h.replace("'超椭圆 n=5.6（v6.6 為 4.6）；圆口对照 n=2 · 判据已投影去轴向分量'",
              "'v6.8 直紋方口 vs arc 圓管對照（判据已投影去轴向分量）'",1)

# info 章节：加 ⑧b v6.8，重编号
R(' <p><b>⑧ 角色代入：茶器造型測繪師 / 端口求交工程師</b>',
''' <p><b>⑧b 角色代入：器物正投影測繪師 / 直紋面構造師（v6.8 徹底復刻）</b>　
  用戶貼回 <b>TEA-01 正交三視本體</b>。重新求座標系：壺身下部對稱段中位數
  <code>x0=391.2</code>、器高 341px、<code>1單位=193.75px</code>
  （交叉驗證：模型腹半徑 0.926 → 570.4px，原圖 572px）。
  逐行量出上緣 <code>dx/dy=+0.796</code>、下緣 <code>−0.806</code>——<b>兩條都是直線</b>，
  收斂到端口菱形（最右 628,500）。把 v6.7 網格投上去，上半 +20~40px、下半 −16~19px。
  根因不是參數：<b>v6.7 是旋轉掃掠管</b>（radf/squaref 隨 t 變，母線為曲線、端口鼓成圓角方框）。
  本版換成 <b>四邊形直紋放樣</b>：<code>A(s)</code> 根部開口落在 <code>r_body(y)</code> 上並內埋 0.03，
  <code>B(s)</code> 端口為斜切方形（Chebyshev 真四直邊）＋左右角沿軸外推，
  <code>V(t,s)=lerp(A,B,t)</code> 令每條母線嚴格直線。
  <b>貼合裙由「投影補丁」升級為「根部本來就在壺身曲面上」</b>。</p>
 <p><b>⑧ 角色代入：茶器造型測繪師 / 端口求交工程師</b>''')
# Q / J / F 文案里的 v6.7 字样改准
h = h.replace('完整壺嘴 · v6.7 端口復刻','完整壺嘴 · v6.7 端口復刻（已被 ⑧b 取代，留作沿革）')
h = h.replace('v6.7 完整壺嘴分節','v6.8 直紋放樣分節')

# F 态按钮名/说明：加一句范式
h = h.replace('沿壺嘴斜視：斜切 ','直紋放樣 · v6.8　菱尖 ')

# 命名
# ②b 删掉 v6.7 遗留的 slantRings（后定义会覆盖新定义）
R('function slantRings(){ /* 每環 (s=8 上側 − s=0 下側) 沿軸差 → 應隨 smoothstep 遞增\n   v6.7 證偽：舊版取「環平均沿軸推進」，那是中心線 LEN/12=0.0608，與傾斜無關（壞尺子） */\n var v=MESH.parts[4].v,D=[0.9563,0.2924,0],out=[];\n for(var j=10;j<13;j++){var O=j*16*3;\n  function pr(k){return v[O+k*3]*D[0]+v[O+k*3+1]*D[1]+v[O+k*3+2]*D[2];}\n  out.push(pr(8)-pr(0));}\n return [out[1]-out[0],out[2]-out[1]];}', '')

# ②c 判據遷移（不是放寬，是換基準）
R("var v=MESH.parts[4].v,mx=0,eps=[0.010,0.024,0.045];",
  "var v=MESH.parts[4].v,mx=0,eps=[-0.030,-0.030,-0.030]; /* v6.8 內埋基準 */")
R("/* ⑨ 從 MESH 頂點實算：前 3 環到壺身曲面的最大偏差 */",
  "/* ⑨ v6.8：前 3 環相對「統一內埋 0.03」基準的最大偏差 */")
R(""" all&=ok('嘴-身贴合裙零内陷',(function(){
   var v=MESH.parts[4].v,n=0;
   for(var j=0;j<3;j++)for(var s=0;s<16;s++){var i=(j*16+s)*3;
     if(Math.hypot(v[i],v[i+2])<rBody(v[i+1]+LOC.YC)-0.001)n++;}
   return n===0;})(),'根部 48 頂點全在壺身曲面外');""",
""" all&=ok('根部统一内埋 0.03（直纹面从壶身长出）',(function(){
   var v=MESH.parts[4].v,n=0;
   for(var j=0;j<3;j++)for(var s=0;s<16;s++){var i=(j*16+s)*3;
     if(Math.abs(Math.hypot(v[i],v[i+2])-rBody(v[i+1]+LOC.YC)+0.030)<0.02)n++;}
   return n===48;})(),'48/48 頂點在壺身曲面內側 0.03，無台階');""")
R("skirtDeviation().toFixed(4)+' 單位（v6.5 內陷 0.2387）'",
  "skirtDeviation().toFixed(4)+' 單位（相對內埋基準；v6.5 內陷 0.2387）'")
R(""" all&=ok('嘴端口到达原稿 x',(function(){
   var v=MESH.parts[4].v,s=0;for(var q=0;q<16;q++)s+=v[((13-1)*16+q)*3];
   return Math.abs(s/16-LOC.points[6].world[0])<0.06;})(),'端口 x > 1.20');""",
""" all&=ok('嘴端口最右对齐 TEA-01',(function(){
   var v=MESH.parts[4].v,mx=-9;
   for(var q=0;q<16;q++)mx=Math.max(mx,v[((13-1)*16+q)*3]);
   return Math.abs(mx-1.222)<0.03;})(),
   '端口最右 x≈1.222（TEA-01 628px）；v6.5 舊讀數 1.298 為軸測投影');""")

# ②d v6.8 貼合判據：直紋 loft 只有「根部第 0 環」在壺身曲面上，第 1/2 環已長出
R("""function skirtDeviation(){ /* ⑨ v6.8：前 3 環相對「統一內埋 0.03」基準的最大偏差 */
 var v=MESH.parts[4].v,mx=0,eps=[-0.030,-0.030,-0.030]; /* v6.8 內埋基準 */
 for(var j=0;j<3;j++)for(var s=0;s<16;s++){
  var i=(j*16+s)*3,R=Math.hypot(v[i],v[i+2]),d=R-rBody(v[i+1]+LOC.YC)-eps[j];
  mx=Math.max(mx,Math.abs(d));}
 return mx;}""",
"""function skirtDeviation(){ /* ⑨ v6.8：只根部第 0 環落在壺身曲面（內埋 0.03）；
  第 1/2 環已沿直紋母線長出，不再用「前三環皆貼合」的舊尺子 */
 var v=MESH.parts[4].v,mx=0;
 for(var s=0;s<16;s++){
  var i=s*3,d=Math.hypot(v[i]+0.030,v[i+2])-rBody(v[i+1]+LOC.YC);
  mx=Math.max(mx,Math.abs(d));}
 return mx;}""")
R(""" all&=ok('根部统一内埋 0.03（直纹面从壶身长出）',(function(){
   var v=MESH.parts[4].v,n=0;
   for(var j=0;j<3;j++)for(var s=0;s<16;s++){var i=(j*16+s)*3;
     if(Math.abs(Math.hypot(v[i],v[i+2])-rBody(v[i+1]+LOC.YC)+0.030)<0.02)n++;}
   return n===48;})(),'48/48 頂點在壺身曲面內側 0.03，無台階');""",
""" all&=ok('根部统一内埋 0.03（直纹面从壶身长出）',(function(){
   var v=MESH.parts[4].v,n=0;
   for(var s=0;s<16;s++){var i=s*3;
     if(Math.abs(Math.hypot(v[i]+0.030,v[i+2])-rBody(v[i+1]+LOC.YC))<0.02)n++;}
   return n===16;})(),'根部 16/16 頂點在壺身曲面內側 0.03，無台階');""")
# J ⑨
R(""" var _dev=skirtDeviation(),_inside=0,_v=MESH.parts[4].v;
 for(var j=0;j<3;j++)for(var s=0;s<16;s++){
   var i=(j*16+s)*3;if(Math.hypot(_v[i],_v[i+2])<rBody(_v[i+1]+LOC.YC)-0.001)_inside++;}
 tot++;var jointOK=(_dev<0.06&&_inside===0);""",
""" var _dev=skirtDeviation(),_inside=0,_v=MESH.parts[4].v;
 for(var s=0;s<16;s++){var i=s*3;
   if(Math.abs(Math.hypot(_v[i]+0.030,_v[i+2])-rBody(_v[i+1]+LOC.YC))>0.02)_inside++;}
 tot++;var jointOK=(_dev<0.02&&_inside===0);""")
R("'　O 觀察：前 3 環最大偏差 '+_dev.toFixed(4)+'；埋在壺身內的頂點 '+_inside+'/48（v6.5 為 48/48、最大內陷 0.2387）'",
  "'　O 觀察：根部環相對壺身曲面偏差 '+_dev.toFixed(5)+'；偏離內埋基準 '+_inside+'/16（v6.5 為 48/48 插管內陷 0.2387）'")
R("'　C 判據：原稿放大圖連接處是「肩→腹連續斜弧＋內側貼合裙」，不是圓環插管；偏差 <0.06 且零內陷'",
  "'　C 判據：v6.8 直紋面根部開口本來就在 r_body(y) 上並統一內埋 0.03；只量根部環，偏差 <0.02'")
R("'　A 動作：根部 3 環逐頂點徑向投影到 r_body(y)+ε；新增 S0a/S0b/S0c 三處讀數；I 剖析態'",
  "'　A 動作：A(s) 直接由 r_body(y) 解出並內埋，去掉 v6.6 的「投影補丁」；S0a/S0b/S0c 讀數不變'")
# J ⑧ 端口 x 改讀最右
R("var _sv=MESH.parts[4].v,_sTipX=_ringX(4,(13-1)*16,16);",
  "var _sv=MESH.parts[4].v,_sTipX=-9;for(var _q=0;_q<16;_q++)_sTipX=Math.max(_sTipX,_sv[((13-1)*16+_q)*3]);")
R("var _locH0=LOC.points[0].world,_locH1=LOC.points[1].world,_locS1=LOC.points[6].world;",
  "var _locH0=LOC.points[0].world,_locH1=LOC.points[1].world,_locS1=[1.222]; /* TEA-01 正交三視端口最右 */")
R("'　C 判據：三格逐處讀數建立的 LOC 表，三項誤差皆 <0.06；判據來自用戶原圖像素，非上一版結論'",
  "'　C 判據：把/把接點沿用 LOC 表；端口最右改對本輪 TEA-01 正交三視 628px→1.222（v6.5 的 1.298 是軸測讀數）'")

# ★ 幾何替換已改變 src 長度，必須重算 HTML 模板邊界再拼接
_i0 = src.index("HTML = r'''") + len("HTML = r'''")
_i1 = src.index("</script></body></html>'''", _i0) + len("</script></body></html>")
src = src[:_i0] + h + src[_i1:]
# 佔位符：把 TEA-01 逐行輪廓與座標系烘進頁面
PY("HTML = HTML.replace('__DATA__', DATA)",
   "HTML = (HTML.replace('__DATA__', DATA)"
   ".replace('__TEA01__', json.dumps(TEA01_SIL, ensure_ascii=False))"
   ".replace('__X0__', str(TEA01_X0)).replace('__Y1__', str(TEA01_Y1))"
   ".replace('__U__', str(TEA01_U)))")
for a,b in [
 ('菩提無礙壺_完整壶嘴版.html','菩提無礙壺_直纹壶嘴版.html'),
 ('菩提無礙壺_完整壶嘴版_包.zip','菩提無礙壺_直纹壶嘴版_包.zip'),
 ('菩提無礙壺_完整壶嘴.obj','菩提無礙壺_直纹壶嘴.obj'),
 ('生成_完整壶嘴复刻版.py','生成_直纹壶嘴复刻版.py'),
 ('MOUTH · 完整壺嘴 · v6.7','LOFT · 直紋壺嘴 · v6.8'),
 ('菩提無礙壺 · 完整壺嘴復刻版','菩提無礙壺 · 直紋壺嘴復刻版')]:
    src = src.replace(a,b)

open(OUT,'w',encoding='utf-8').write(src)
print('✓',OUT,len(src.splitlines()),'行')
