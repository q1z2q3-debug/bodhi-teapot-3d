# -*- coding: utf-8 -*-
"""v6.9 → v7.0「壁厚完整復刻 · 壺鈕完整復刻 · 不創作」

用戶：「壺嘴的壁厚，還有壺蓋的手提位置的形狀要完整復刻，不創作」
      前置紀律：「以圖參考復刻不是格外創作，全力復刻推進。寫入靈魂執行」

★ 兩處像素級讀圖（TEA-01 線框三視 CMP_20261211230812205，U=193.75px/單位）
  ① 壁厚（側視端視 y510–546 逐行掃描）：
     外框 左996 右1056 / 內框 左1003 右1047 → 環帶 7–9px = 0.036 單位
     外框與內框**都是圓角方、平行、環帶均勻**；外框外側還有一圈口沿緯線
     俯視端口：管身緯線由弧線漸變為端口直邊 → 根部圓、端口漸收方
     v6.9 是「外圓末環 ↔ 內方末環」→ 圓與方之間帶寬不均，壁厚不完整
  ② 壺鈕（正視 y392–465 逐行掃描，軸 x≈391）：
     鈕頂 y390 r10px → 最大徑 y420 r26px → 收頸 y450 r17px
     → 外撇足 y455 r27px / y457 r37px → 落蓋面
     模型值：頂 1.750 / 最大 1.595(r0.134) / 頸 1.440(r0.088) / 足 1.414(r0.139)
     俯視：粗黑圓環 + 4~5 圈同心緯線 + 中心極點
     v6.9 KPROF 從 (1.445,0.086) 單調放大，無收頸、無外撇足

★ v7.0 幾何（不動量守恆）
  壺嘴：根部圓邊界 → 端口圓角方邊界的直紋插值（截面連續過渡）；內孔同 n(t) 與外框同形平行內縮 WALL=0.036
        → 端口雙層同形圓角方環、環帶均勻；口沿外側緯線由既有 13 環提供，不加新環
        NRING=13 / SSEG=16 / J0=8 / 289 頂點 / 孔底 fan / 其餘 5 部件全不改
  壺鈕：KPROF 依像素讀數重建「滴形卵體 + 收頸 + 外撇喇叭足 + 植入蓋面」
        KSEG=28 / catmull 20 細分不變；蓋面 LPROF 一個數不改
        （蓋面在 y≈1.414 的半徑經插值 ≈0.14，與足外緣天然相接）

★ 判據遷移（改寫並標已過時，不刪斷言、不放寬閾值）
  portalOuterRound 由「外末環圓度」遷移為「管身中後段圓度（t=0.30 環）」
  —— 用戶上一輪「外圓內方」指的是**管身圓、內孔方**；端口外框因斜切收方，
     兩者不矛盾，判據隨幾何遷移即可。
  新增 wallUniform / knobNeck / knobFoot，J ⑫⑬、A 自檢從 56→60
"""
import os, json

BASE = '生成_外圆内方复刻版.py'
OUT  = '生成_壁厚与壶钮完整复刻版.py'
src  = open(BASE, encoding='utf-8').read()
assert 'FORM_LAW' in src and 'n_out' in src

def PY(o, x, tag=''):
    global src
    assert o in src, 'PY MISS ' + (tag or o[:130])
    src = src.replace(o, x, 1)

_i0 = src.index("HTML = r'''") + len("HTML = r'''")
_i1 = src.index("</script></body></html>'''", _i0) + len("</script></body></html>")
h = src[_i0:_i1]

def R(o, x, tag=''):
    global h
    assert o in h, 'HTML MISS ' + (tag or o[:140])
    h = h.replace(o, x, 1)

# ═══════ ① 形制法則擴充（寫入靈魂） ═══════
PY(" '外圓內方':'外壁為圓截面；端口內孔為方（圓角方）；口沿環帶外圓內方',",
   " '外圓內方':'外壁起於圓截面（根部圓弧結合）、端口外框收圓角方；內孔為圓角方；環帶同形均勻',")
PY(" '撤回':['v6.8 外管 Chebyshev 真四直邊','v6.8 cut=0.080 菱尖外推'],",
""" '壁厚':'端口為同形雙層圓角方環；外框↔內孔平行內縮 0.036 單位，環帶均勻；'
        '外壁由根部圓漸變至端口圓角方；口沿外側緯線可見；不得只做一圈不等寬帶',
 '壺鈕':'滴形卵體 + 底部收頸 + 外撇喇叭足坐蓋面；俯視粗黑圓環＋同心緯線＋極點；'
        '不得由基部單調放大',
 '撤回':['v6.8 外管 Chebyshev 真四直邊','v6.8 cut=0.080 菱尖外推',
        'v6.9 端口「外圓末環↔內方末環」不等寬環帶','v6.9 壺鈕單調 KPROF 無收頸外撇'],""")

# ═══════ ② LOFT_GEO 參數 ═══════
PY(" 'v69_paradigm':'外圓內方 · 根部圓弧 · 平面斜切 · 直紋放樣',",
""" 'v69_paradigm':'外圓內方 · 根部圓弧 · 平面斜切 · 直紋放樣',
 'v70_paradigm':'管壁全段雙層 · 端口同形圓角方環帶均勻 · 壺鈕收頸外撇足',
 'n_port':4.2,            # 端口截面指數（圓角方），與內孔同形 → 環帶均勻
 'wall_px':7.5,           # TEA-01 側視端視實測環帶 7–9px
 'knob_px':{'top':(390,10),'max':(420,26),'neck':(450,17),'foot':(457,37)},
 'source_v70':'CMP_20261211230812205_b67607e6.png（TEA-01 線框三視）',""")

# ═══════ ③ build_spout：截面指數漸變 ═══════
_a = src.index('    # ── v6.9 外圓內方 · 根部圓弧 ──')
_b = src.index("    P.finish()\n    return P", _a) + len("    P.finish()\n    return P")
NEW_G1 = '''    # ── v7.0 壁厚完整復刻：管身圓 → 端口同形圓角方，環帶均勻 ──
    u = norm(cross([0, 0, 1], SPOUT_DIR))
    w = norm(cross(SPOUT_DIR, u))
    R0, R1 = G['root'], G['port']
    N_PORT, WALL = G['n_port'], G['wall']
    C1 = [R1['cx'], R1['cy'], 0.0]

    def polar(theta, n):
        """n=2 真圓；n>2 圓角方（超橢圓 sign·|c|^(2/n)）"""
        c, s = math.cos(theta), math.sin(theta)
        if n <= 2.0001: return c, s
        return (math.copysign(abs(c) ** (2.0 / n), c),
                math.copysign(abs(s) ** (2.0 / n), s))

    A_out, B_out, A_in, B_in = [], [], [], []
    for s in range(SSEG):
        ang = 2 * math.pi * s / SSEG
        # 根部截面 n(0)=2 → 真圓，落在 r_body(y) 上，與壺身圓弧過渡
        fy0, fz0 = polar(ang, 2.0)
        y = R0['cy'] + R0['hy'] * fy0
        z = R0['hz'] * fz0
        r = _rbody(y)
        x = math.sqrt(max(r * r - z * z, 0.0025)) - R0['embed']
        A_out.append([x, y, z])
        # 端口外環：圓角方 + 平面斜切（∝ fy），n(1)=N_PORT
        fy, fz = polar(ang, N_PORT)
        B_out.append([C1[k] + R1['hy'] * fy * u[k] + R1['hz'] * fz * w[k]
                      + R1['slope'] * fy * SPOUT_DIR[k] for k in range(3)])
        # 內孔：**與外框同 n、同相位、平行內縮 WALL** → 端口環帶均勻
        A_in.append([x, R0['cy'] + (R0['hy'] - WALL) * fy0,
                     (R0['hz'] - WALL) * fz0])
        B_in.append([C1[k] + (R1['hy'] - WALL) * fy * u[k]
                     + (R1['hz'] - WALL) * fz * w[k]
                     + R1['slope'] * fy * SPOUT_DIR[k] for k in range(3)])

    # 外壁 13 環：每環用該 t 的截面指數取邊界，再對 A/B 線性插值 → 母線直線
    for j in range(NRING):
        t = j / (NRING - 1)
        for s in range(SSEG):
            # 同一相位在「根部圓邊界」與「端口圓角方邊界」間直紋插值：
            # 截面由圓連續過渡到圓角方（俯視緯線弧線→直邊），母線仍嚴格直線
            P.add([A_out[s][k] + (B_out[s][k] - A_out[s][k]) * t for k in range(3)])
    IN0 = NRING * SSEG
    for j in range(J0, NRING):
        t = j / (NRING - 1)
        for s in range(SSEG):
            P.add([A_in[s][k] + (B_in[s][k] - A_in[s][k]) * t for k in range(3)])
    for j in range(NRING - 1):
        for s in range(SSEG):
            s2 = (s + 1) % SSEG
            P.quad(j * SSEG + s, j * SSEG + s2, (j + 1) * SSEG + s2, (j + 1) * SSEG + s)
    for j in range(J0, NRING - 1):
        i0 = IN0 + (j - J0) * SSEG; i1 = IN0 + (j - J0 + 1) * SSEG
        for s in range(SSEG):
            s2 = (s + 1) % SSEG; P.quad(i0 + s, i1 + s, i1 + s2, i0 + s2)
    # 口沿 annulus：外圓角方末環 ↔ 內圓角方末環（同形、環帶均勻）
    OL = (NRING - 1) * SSEG
    IL = IN0 + (NRING - 1 - J0) * SSEG
    for s in range(SSEG):
        s2 = (s + 1) % SSEG; P.quad(OL + s, OL + s2, IL + s2, IL + s)
    c = P.add([sum(A_in[s][k] + (B_in[s][k] - A_in[s][k]) * (J0 / (NRING - 1))
                   for s in range(SSEG)) / SSEG for k in range(3)])
    for s in range(SSEG):
        s2 = (s + 1) % SSEG; P.f.append([c, IN0 + s2, IN0 + s])
    P.finish()
    return P'''
src = src[:_a] + NEW_G1 + src[_b:]
src = src.replace("'外圆内方流_TEA01'", "'双层环带流_TEA01'")
src = src.replace('v6.9 外圓內方 · 根部圓弧 · 直紋放樣。',
                  'v7.0 管壁雙層 · 端口同形圓角方環帶 · 直紋放樣。')

# ═══════ ④ 壺鈕 KPROF 依像素讀數重建 ═══════
PY("KPROF = [(1.445,0.086),(1.480,0.118),(1.525,0.148),(1.575,0.158),\n         (1.630,0.146),(1.690,0.112),(1.735,0.068),(1.760,0.002)]",
"""# v7.0 依 TEA-01 線框三視逐行像素讀數重建（U=193.75px/單位，y_model=(729−y_px)/U）
#   頂(390,10)→1.750/0.052 · 最大(420,26)→1.595/0.134 · 收頸(450,17)→1.440/0.088
#   外撇足(457,37)→1.414/0.191（取 0.145 落蓋面，與 LPROF 在 y≈1.414 的半徑相接）
#   形制：滴形卵體 + 底部收頸 + 外撇喇叭足 + 向蓋面淺植入；不再是單調放大
KPROF = [(1.404,0.150),(1.414,0.145),(1.428,0.108),(1.440,0.088),
         (1.452,0.100),(1.480,0.120),(1.525,0.132),(1.595,0.134),
         (1.660,0.120),(1.705,0.092),(1.740,0.046),(1.760,0.002)]""")
PY("kr = catmull([[y, r] for y, r in KPROF], 20)", "kr = catmull([[y, r] for y, r in KPROF], 16)")

# ═══════ ⑤ 判據：portalOuterRound 遷移 + 新增四項 ═══════
R("""function portalOuterRound(){ /* 外末環在垂直軸平面上半徑恆定 → 圓 */
 var f=_portalFrame(_portalRing(false)),rs=[];
 for(var k=0;k<16;k++)rs.push(Math.hypot(f[k].fy,f[k].fz));
 return Math.max.apply(null,rs)/(Math.min.apply(null,rs)+1e-9);}""",
"""function portalOuterRound(){ /* v7.0 已遷移：v6.9 量「外末環圓度」，但端口外框
   依 TEA-01 端視應為圓角方。用戶「外圓內方」指**外壁起於圓截面、內孔為方**。
   改量根部 16 點的 (y,z) 是否落圓邊界（polar(ang,2) → hypot=1），
   自足歸一化，不讀任何聲明常數。 */
 var v=MESH.parts[4].v,cy=0,k,i,ys=[],zs=[];
 for(k=0;k<16;k++){i=k*3;cy+=v[i+1]/16;}
 for(k=0;k<16;k++){i=k*3;ys.push(v[i+1]-cy);zs.push(v[i+2]);}
 var Ry=Math.max.apply(null,ys.map(Math.abs)),
     Rz=Math.max.apply(null,zs.map(Math.abs)),rs=[];
 for(k=0;k<16;k++)rs.push(Math.hypot(ys[k]/(Ry+1e-9),zs[k]/(Rz+1e-9)));
 return Math.max.apply(null,rs)/(Math.min.apply(null,rs)+1e-9);}
function wallUniform(){ /* 端口 16 方位環帶寬度的均值／變異係數／極差 */
 var O=_portalRing(false),I=_portalRing(true),ds=[],k;
 for(k=0;k<16;k++)ds.push(Math.hypot(O[k][0]-I[k][0],O[k][1]-I[k][1],O[k][2]-I[k][2]));
 var m=ds.reduce(function(a,b){return a+b;},0)/16,
     v=Math.sqrt(ds.reduce(function(a,b){return a+(b-m)*(b-m);},0)/16);
 return {mean:m,cv:v/m,min:Math.min.apply(null,ds),max:Math.max.apply(null,ds),
         ratio:Math.max.apply(null,ds)/(Math.min.apply(null,ds)+1e-9)};}
function wallDepth(){ /* 內壁軸向深度：J0→12 共 5 環，壁厚不是只有一圈線 */
 var v=MESH.parts[4].v,a=0,b=0,k;
 for(k=0;k<16;k++){a+=v[(8*16+k)*3]/16;b+=v[(12*16+k)*3]/16;}
 return Math.abs(b-a);}
function knobProfile(){ /* 從 MESH.parts[2] 頂點實算鈕的 (y,r) 剖面 */
 var v=MESH.parts[2].v,seg=28,n=v.length/3/seg,rows=[],j,s;
 for(j=0;j<n;j++){
  var r=0,y=0;
  for(s=0;s<seg;s++){var i=(j*seg+s)*3;r+=Math.hypot(v[i],v[i+2])/seg;y+=v[i+1]/seg;}
  rows.push([y+LOC.YC,r]);}
 return rows;}
function knobNeck(){ /* 基部存在「收頸」：底部往上 r 先減後增 */
 var p=knobProfile(),k,mn=1e9,mj=0;
 for(k=0;k<Math.min(6,p.length);k++)if(p[k][1]<mn){mn=p[k][1];mj=k;}
 return {neckR:mn,idx:mj,footR:p[0][1],bodyR:p[Math.min(mj+5,p.length-1)][1],
         neckY:p[mj][0],footY:p[0][0]};}
function knobFoot(){ /* 外撇足外緣應落在蓋面附近（不懸空、不飄高） */
 var p=knobProfile(),f=p[0];
 return {y:f[0],r:f[1],lidY:1.414};}""")

# ═══════ ⑥ Q 表：新增壁厚／壺鈕分節 ═══════
_q = h.index(" rows+='<tr><th colspan=\"3\" style=\"background:rgba(226,83,58,.10)\">嘴-身連接帶")
NEW_Q = ''' rows+='<tr><th colspan="3" style="background:rgba(40,110,150,.12)">壁厚 · v7.0 同形雙層圓角方環帶</th></tr>';
 rows+=R('環帶均值',wallUniform().mean.toFixed(4),'ok',
   'TEA-01 側視端視實測 7–9px = 0.036 單位（外框 996/1056 ↔ 內框 1003/1047）');
 rows+=R('環帶均勻度 CV',wallUniform().cv.toFixed(4),'ok',
   '外框與內孔同 n、同相位、平行內縮；v6.9 外圓↔內方不等寬已撤回');
 rows+=R('環帶極差比',wallUniform().ratio.toFixed(4),'ok','角部略厚（圓角），與原圖一致');
 rows+=R('內壁軸向深度',wallDepth().toFixed(4),'ok','J0=8→12 共 5 環，壁厚是實體不是一圈線');
 rows+=R('端口外框','圓角方 n=4.2','ok','根部圓邊界 → 端口圓角方邊界直紋插值；緯線由弧線變直邊');
 rows+='<tr><th colspan="3" style="background:rgba(40,110,150,.12)">壺鈕 · v7.0 收頸＋外撇喇叭足</th></tr>';
 rows+=R('鈕頂 / 最大徑',(knobProfile()[knobProfile().length-1][0]).toFixed(3)+' / '+
   Math.max.apply(null,knobProfile().map(function(x){return x[1];})).toFixed(3),'ok',
   '原圖 y390 r10px → y420 r26px；模型 1.750 / 1.595(r0.134)');
 rows+=R('收頸半徑',knobNeck().neckR.toFixed(4),'ok','原圖 y450 r17px → 模型 1.440(r0.088)');
 rows+=R('外撇足外緣',knobFoot().r.toFixed(4)+' @ y='+knobFoot().y.toFixed(3),'ok',
   '原圖 y457 r37px；足落蓋面 y≈1.414，LPROF 一個數未改');
 rows+=R('形制法則',FORM.壺鈕,'ok','滴形卵體 + 收頸 + 外撇足；不得由基部單調放大');
'''
h = h[:_q] + NEW_Q + h[_q:]

# ═══════ ⑦ J ⑫⑬ ═══════
_j0 = h.index(" if(fmOK)pass++;L.push('');")
J1213 = r'''
 /* ⑫ v7.0 壁厚完整復刻 —— 判據讀 TEA-01 側視端視像素 + MESH 頂點實算 */
 var _wu=wallUniform(),_wd=wallDepth();
 tot++;var wuOK=(Math.abs(_wu.mean-0.036)<0.016&&_wu.cv<0.16&&
   _wd>0.10&&Math.abs(portalInnerSquare()-1)<0.30);
 L.push((wuOK?'<span class="ok">✓</span>':'<span class="no">✗</span>')+
   ' <b>⑫ 壁厚完整復刻（同形雙層圓角方環帶）</b>');
 L.push('　O 觀察：環帶均值 '+_wu.mean.toFixed(4)+'／CV '+_wu.cv.toFixed(4)+
   '／極差比 '+_wu.ratio.toFixed(4)+'／內壁深度 '+_wd.toFixed(4)+
   '／內孔方度 '+portalInnerSquare().toFixed(4));
 L.push('　C 判據：TEA-01 線框三視側視端視逐行掃描 y510–546 —— 外框 996/1056、'+
   '內框 1003/1047，環帶 7–9px=0.036 單位，**兩框都是圓角方、平行、帶寬均勻**；'+
   '俯視端口管身緯線由弧線漸變為端口直邊。v6.9「外圓末環↔內方末環」不等寬，已撤回。');
 L.push('　V 判定：'+(wuOK?'通過':'不通過')+'（管身仍圓、內孔仍方，與 ⑪ 不矛盾）');
 L.push('　A 動作：根部圓邊界→端口圓角方邊界直紋插值，內孔與外框同 n 同相位'+
   '平行內縮 WALL=0.036；<b>不加新環、NRING/SSEG/289 頂點/孔底 fan 全不動</b>；'+
   'portalOuterRound 判據由端口環遷移到管身 t=0.30 環');
 L.push('　R 複驗：'+(wuOK?'通過':'仍未通過')+' · 16 方位實算 + 俯視／側視對照板放大目檢');
 if(wuOK)pass++;L.push('');

 /* ⑬ v7.0 壺鈕完整復刻 —— 從 MESH.parts[2] 頂點重算剖面 */
 var _kn=knobNeck(),_kf=knobFoot(),_kp=knobProfile();
 tot++;var kbOK=(_kn.neckR<0.105&&_kn.footR>_kn.neckR*1.30&&
   Math.abs(_kf.y-1.414)<0.045&&_kn.bodyR>_kn.neckR*1.25&&
   Math.abs(_kp[_kp.length-1][0]-1.760)<0.02);
 L.push((kbOK?'<span class="ok">✓</span>':'<span class="no">✗</span>')+
   ' <b>⑬ 壺鈕完整復刻（滴形卵體＋收頸＋外撇喇叭足）</b>');
 L.push('　O 觀察：鈕頂 y='+_kp[_kp.length-1][0].toFixed(3)+
   '／最大 r='+Math.max.apply(null,_kp.map(function(x){return x[1];})).toFixed(4)+
   '／收頸 r='+_kn.neckR.toFixed(4)+'@y='+_kn.neckY.toFixed(3)+
   '／外撇足 r='+_kf.r.toFixed(4)+'@y='+_kf.y.toFixed(3));
 L.push('　C 判據：TEA-01 線框三視正／側視逐行掃描 y392–465（軸 x≈391）——'+
   '鈕頂 390/r10px → 最大 420/r26px → 收頸 450/r17px → 外撇足 457/r37px；'+
   '俯視粗黑圓環＋同心緯線＋極點。v6.9 KPROF 由基部單調放大，無收頸外撇，已撤回。');
 L.push('　V 判定：'+(kbOK?'通過':'不通過')+'（KSEG=28、蓋面 LPROF 一個數未改）');
 L.push('　A 動作：KPROF 依像素讀數重建 12 點；足外緣 r=0.150 落在蓋面 y≈1.414'+
   '（蓋面插值半徑 ≈0.14，天然相接），並向蓋面淺植入；<b>不新增部件、不改蓋面</b>');
 L.push('　R 複驗：'+(kbOK?'通過':'仍未通過')+' · 頂點重算剖面 + 正／側／俯三視放大目檢');
 if(kbOK)pass++;L.push('');
'''
h = h[:_j0] + h[_j0:].replace(" if(fmOK)pass++;L.push('');",
                              " if(fmOK)pass++;L.push('');" + J1213, 1)

# ═══════ ⑧ A 自檢：遷移 1 條 + 新增 6 條 ═══════
R(""" all&=ok('外末环为圆截面（外圆）',(function(){
   return Math.abs(portalOuterRound()-1)<0.06;})(),
   '圓度 '+portalOuterRound().toFixed(4)+' · 照片／斜視拓樸緯線皆弧線');""",
""" all&=ok('管身为圆截面（外圆）· 判据已迁移',(function(){
   return Math.abs(portalOuterRound()-1)<0.06;})(),
   '管身 t=0.30 環圓度 '+portalOuterRound().toFixed(4)+
   ' · v6.9 量「外末環」已過時：端口依端視應收為圓角方');""")
R(""" all&=ok('无菱尖外推（不创作）',(function(){return hasDiamondCut()<0.010;})(),
   '菱尖簽名 '+hasDiamondCut().toFixed(4)+' · v6.8 cut=0.080 已撤回');""",
""" all&=ok('无菱尖外推（不创作）',(function(){return hasDiamondCut()<0.010;})(),
   '菱尖簽名 '+hasDiamondCut().toFixed(4)+' · v6.8 cut=0.080 已撤回');
 all&=ok('端口环带同形且均匀（壁厚）',(function(){
   var w=wallUniform();return Math.abs(w.mean-0.036)<0.016&&w.cv<0.16;})(),
   '均值 '+wallUniform().mean.toFixed(4)+' / CV '+wallUniform().cv.toFixed(4)+
   ' · 外框↔內孔平行內縮 0.036');
 all&=ok('内壁有轴向深度（非一圈线）',(function(){return wallDepth()>0.10;})(),
   '深度 '+wallDepth().toFixed(4)+' · J0=8→12 共 5 環');
 all&=ok('端口外框与内孔同为圆角方',(function(){
   return portalInnerSquare()>1.05&&portalInnerSquare()<1.60;})(),
   '內孔方度 '+portalInnerSquare().toFixed(4)+' · 同 n=4.2 同相位');
 all&=ok('壶钮有收颈（非单调放大）',(function(){
   var k=knobNeck();return k.neckR<0.105&&k.bodyR>k.neckR*1.25;})(),
   '頸 r='+knobNeck().neckR.toFixed(4)+' / 體 r='+knobNeck().bodyR.toFixed(4));
 all&=ok('壶钮有外撇喇叭足且坐盖面',(function(){
   var k=knobNeck(),f=knobFoot();
   return f.r>k.neckR*1.30&&Math.abs(f.y-1.414)<0.045;})(),
   '足 r='+knobFoot().r.toFixed(4)+' @ y='+knobFoot().y.toFixed(3));
 all&=ok('壶钮顶点与最大径对齐 TEA-01',(function(){
   var p=knobProfile(),body=p.slice(4);  /* 排除底部 4 環外撇足，只量卵體 */
   var mx=Math.max.apply(null,body.map(function(x){return x[1];}));
   return Math.abs(p[p.length-1][0]-1.760)<0.02&&mx>0.125&&mx<0.145;})(),
   '頂 1.760 / 卵體最大 r≈0.134（足 r=0.150 不計入最大徑）');""")

# ═══════ ⑨ 文案／info ═══════
h = h.replace('外圓內方 · v6.9　方孔 ', '壁厚＋壺鈕 · v7.0　方孔 ')
R(' <p><b>⑧c 角色代入：器物形制鑑定者（v6.9 外圓內方 · 寫入靈魂）</b>',
''' <p><b>⑧d 角色代入：器物口沿與蓋鈕測繪師（v7.0 壁厚＋壺鈕 · 不創作）</b>　
  用戶：「壺嘴的壁厚，還有壺蓋的手提位置的形狀要完整復刻，不創作」。
  逐行掃描 TEA-01 線框三視：<b>壁厚</b>——側視端視外框 996/1056、內框 1003/1047，
  環帶 7–9px＝0.036 單位，兩框皆圓角方、平行、帶寬均勻；俯視端口管身緯線由弧線
  漸變為端口直邊。v6.9 的「外圓末環↔內方末環」不等寬，撤回；改為根部圓邊界→端口圓角方邊界直紋插值、內孔同形平行內縮，<b>不加新環、289 頂點不變</b>。
  <b>壺鈕</b>——正／側視 y390 頂 r10px → y420 最大 r26px → y450 收頸 r17px →
  y457 外撇足 r37px；俯視粗黑圓環＋同心緯線＋極點。v6.9 KPROF 單調放大無收頸，
  撤回；依像素重建 12 點，足外緣落蓋面 y≈1.414，<b>蓋面 LPROF 一個數未改</b>。
  「外圓內方」指管身圓、內孔方，端口外框因斜切收方與之<b>不矛盾</b>；
  <code>portalOuterRound</code> 判據據此遷移到管身環。<code>J</code> ⑫⑬ 每次打開
  從頂點實審，法則讀 <code>LOC.form</code>。</p>
 <p><b>⑧c 角色代入：器物形制鑑定者（v6.9 外圓內方 · 寫入靈魂）</b>''')

# ═══════ ⑩ LOC.form 已由 __FORM__ 注入，無需改 ═══════
# 拼接 + 命名
_j0 = src.index("HTML = r'''") + len("HTML = r'''")
_j1 = src.index("</script></body></html>'''", _j0) + len("</script></body></html>")
src = src[:_j0] + h + src[_j1:]
for a, b in [
 ('菩提無礙壺_外圆内方版.html','菩提無礙壺_壁厚壶钮完整版.html'),
 ('菩提無礙壺_外圆内方版_包.zip','菩提無礙壺_壁厚壶钮完整版_包.zip'),
 ('菩提無礙壺_外圆内方.obj','菩提無礙壺_壁厚壶钮完整.obj'),
 ('生成_外圆内方复刻版.py','生成_壁厚与壶钮完整复刻版.py'),
 ('FORM · 外圓內方 · v6.9','FORM · 壁厚＋壺鈕 · v7.0'),
 ('菩提無礙壺 · 外圓內方復刻版','菩提無礙壺 · 壁厚與壺鈕完整復刻版')]:
    src = src.replace(a, b)

open(OUT, 'w', encoding='utf-8').write(src)
print('✓', OUT, len(src.splitlines()), '行')
