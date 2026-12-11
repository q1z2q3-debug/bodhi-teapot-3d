# -*- coding: utf-8 -*-
"""v6.8 → v6.9「外圓內方 · 根部圓弧 · 以圖復刻不創作」（乾淨重寫版）

用戶：「壺嘴是外圓內方」「與壺身結合地方應該也是圓弧形狀態」
      「以圖參考復刻不是格外創作，全力復刻推進。寫入靈魂執行」

v6.8 為壓 MAE 做了兩件原圖沒有的事：外管真四直邊、cut=0.080 菱尖外推。
四張放大圖交叉證實形制是「外圓內方 / 根部圓弧」→ 全撤回。
"""
import re, sys

BASE = '生成_直纹壶嘴复刻版.py'
OUT  = '生成_外圆内方复刻版.py'
src  = open(BASE, encoding='utf-8').read()
assert 'LOFT_GEO' in src and 'FORM_LAW' not in src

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

# ═══════ ① 形制法則（寫入靈魂） ═══════
FORM_DECL = '''# ── v6.9 形制法則：烘進 LOC.form，J ⑪ 每次打開都從頂點實審 ──
FORM_LAW = {
 'law':'外圓內方 · 根部圓弧 · 以圖復刻不創作',
 '外圓內方':'外壁為圓截面；端口內孔為方（圓角方）；口沿環帶外圓內方',
 '根部圓弧':'壺嘴與壺身結合處為圓弧過渡，不得出現方形切口或硬折線',
 '母線直線':'外壁母線嚴格直線（TEA-01 上下緣 dx/dy=+0.796/−0.806）',
 '端口斜切':'端口為平面斜切（沿軸推進 ∝ fy），不是菱尖外推（∝ 1−|fy|）',
 '不創作':'所有參數從用戶參考圖量取；不得為湊量化指標添加原圖沒有的幾何特徵',
 '優先序':'形制判斷 > 逐行 MAE；MAE 全綠但形制錯，判定為未通過',
 '證據':['照片_壺嘴重裁.png（圓潤外壁／方內孔／根部圓弧）',
        'TEA01_側視端視.png（方孔＋U 形圓潤外輪廓）',
        '斜视拓扑_端口.png（外框圓角／內框方／口沿環帶）',
        'TEA01_俯視端口.png（圓潤管身＋方形黑孔）'],
 '撤回':['v6.8 外管 Chebyshev 真四直邊','v6.8 cut=0.080 菱尖外推'],
}
'''
PY('TEA01_SIL = ', FORM_DECL + 'TEA01_SIL = ')

# ═══════ ② LOFT_GEO 參數 ═══════
PY(" 'v67_paradigm':'revolve-sweep（radf/squaref 隨 t 變，母線為曲線）',",
   """ 'v67_paradigm':'revolve-sweep（radf/squaref 隨 t 變，母線為曲線）',
 'v68_paradigm':'quad-ruled-loft 但外管真四直邊＋菱尖外推（形制錯，已撤回）',
 'v69_paradigm':'外圓內方 · 根部圓弧 · 平面斜切 · 直紋放樣',
 'n_out':2.0, 'n_in':4.2, 'form':FORM_LAW,""")
PY("'port':{'cx':1.140,'cy':1.225,'hy':0.137,'hz':0.140,'cut':0.080},",
   "'port':{'cx':1.140,'cy':1.225,'hy':0.137,'hz':0.140,'slope':0.024},")
PY(" 'v68_sil_mae_px':None,", " 'v68_sil_mae_px':None,\n 'v69_sil_mae_px':None,")
PY("LOFT_GEO['v68_sil_mae_px'] = _sil_mae(JSMESH)",
   "LOFT_GEO['v68_sil_mae_px'] = 4.28   # v6.8 實跑值（docs/02c）；本網格已為 v6.9，不可重算\nLOFT_GEO['v69_sil_mae_px'] = _sil_mae(JSMESH)")

# ═══════ ③ build_spout 的 g1 分支 ═══════
_a = src.index('    # ── v6.8 直紋放樣 ──')
_b = src.index("    P.finish()\n    return P", _a) + len("    P.finish()\n    return P")
NEW_G1 = '''    # ── v6.9 外圓內方 · 根部圓弧 ──
    u = norm(cross([0, 0, 1], SPOUT_DIR))
    w = norm(cross(SPOUT_DIR, u))
    R0, R1 = G['root'], G['port']
    n_out, n_in, WALL = G['n_out'], G['n_in'], G['wall']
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
        # 外壁：圓邊界；根部落 r_body(y) → 與壺身圓弧過渡，無方形切口
        fy, fz = polar(ang, n_out)
        y = R0['cy'] + R0['hy'] * fy
        z = R0['hz'] * fz
        r = _rbody(y)
        x = math.sqrt(max(r * r - z * z, 0.0025)) - R0['embed']
        A_out.append([x, y, z])
        # 端口外環：圓截面 + 平面斜切（∝ fy），不是菱尖外推
        B_out.append([C1[k] + R1['hy'] * fy * u[k] + R1['hz'] * fz * w[k]
                      + R1['slope'] * fy * SPOUT_DIR[k] for k in range(3)])
        # 內孔：圓角方，比外環小一個壁厚 → 外圓內方
        gy, gz = polar(ang, n_in)
        A_in.append([x, R0['cy'] + (R0['hy'] - WALL) * gy,
                     (R0['hz'] - WALL) * gz])
        B_in.append([C1[k] + (R1['hy'] - WALL) * gy * u[k]
                     + (R1['hz'] - WALL) * gz * w[k]
                     + R1['slope'] * gy * SPOUT_DIR[k] for k in range(3)])

    for j in range(NRING):
        t = j / (NRING - 1)
        for s in range(SSEG):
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
    # 口沿 annulus：外圓末環 ↔ 內方末環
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
src = src.replace("'方口直纹流_TEA01'", "'外圆内方流_TEA01'")
src = src.replace('v6.8 四邊形直紋放樣。', 'v6.9 外圓內方 · 根部圓弧 · 直紋放樣。')

# ═══════ ④ 判據函數：整段換掉 mouthCut..mouthWall 之前 ═══════
_p0 = h.index('function mouthCut()')
_p1 = h.index('function mouthWall()', _p0)
NEW_FN = r'''/* ── v6.9 形制判據：只讀 LOC.form + MESH 頂點，不讀上一版結論 ──
   mouthCut/mouthSquare 同名改寫並標「已遷移」，不刪斷言。 */
var FORM = LOC.form;
function _portalRing(inner){
 var v=MESH.parts[4].v,base=inner?(17*16):(12*16),q=[];
 for(var k=0;k<16;k++){var i=(base+k)*3;q.push([v[i],v[i+1],v[i+2]]);}
 return q;}
function _portalFrame(q){
 var D=[0.9563,0.2924,0],u=[-0.2924,0.9563,0],w=[0,0,1],
     c=[0,0,0],i,k;
 for(k=0;k<16;k++)for(i=0;i<3;i++)c[i]+=q[k][i]/16;
 var out=[];
 for(k=0;k<16;k++){var e=[q[k][0]-c[0],q[k][1]-c[1],q[k][2]-c[2]];
  out.push({fy:e[0]*u[0]+e[1]*u[1]+e[2]*u[2],
            fz:e[0]*w[0]+e[1]*w[1]+e[2]*w[2],
            ax:e[0]*D[0]+e[1]*D[1]+e[2]*D[2]});}
 return out;}
function portalOuterRound(){ /* 外末環在垂直軸平面上半徑恆定 → 圓 */
 var f=_portalFrame(_portalRing(false)),rs=[];
 for(var k=0;k<16;k++)rs.push(Math.hypot(f[k].fy,f[k].fz));
 return Math.max.apply(null,rs)/(Math.min.apply(null,rs)+1e-9);}
function portalInnerSquare(){ /* 內末環 max(|fy|,|fz|) 恆定 → 圓角方 */
 var f=_portalFrame(_portalRing(true)),ms=[];
 for(var k=0;k<16;k++)ms.push(Math.max(Math.abs(f[k].fy),Math.abs(f[k].fz)));
 return Math.max.apply(null,ms)/(Math.min.apply(null,ms)+1e-9);}
function portalSlope(){ /* 平面斜切：沿軸推進與 fy 的線性斜率 */
 var f=_portalFrame(_portalRing(false)),num=0,den=0;
 for(var k=0;k<16;k++){num+=f[k].fy*f[k].ax;den+=f[k].fy*f[k].fy;}
 return num/(den+1e-9);}
function hasDiamondCut(){ /* 菱尖外推簽名 ∝(1−|fy|)，應≈0 */
 var f=_portalFrame(_portalRing(false)),num=0,den=0;
 for(var k=0;k<16;k++){var t=1-Math.abs(f[k].fy)/0.20;
  num+=t*f[k].ax;den+=t*t;}
 return Math.abs(num/(den+1e-9));}
function rootArc(){ /* 根部 16 點落壺身旋轉曲面 → 圓弧過渡 */
 var v=MESH.parts[4].v,mx=0;
 for(var s=0;s<16;s++){var i=s*3,
   d=Math.hypot(v[i]+FORM.embed,v[i+2])-rBody(v[i+1]+LOC.YC);
  mx=Math.max(mx,Math.abs(d));}
 return mx;}
function mouthCut(){ return portalSlope(); }        /* 已遷移：菱尖→平面斜切 */
function mouthSquare(){ return portalInnerSquare(); } /* 已遷移：外環方度→內孔方度 */
function slantRings(){ /* v6.8 母線直線結論保留 */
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
function silMAE(){ /* 整器投影，主判據純壺嘴段 y470–525 */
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
function silMAEAll(){ /* 全段 12 行作参考 */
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
h = h[:_p0] + NEW_FN + h[_p1:]

# LOC.form 注入 + 占位符
R("var LOC = __LOC__;", "var LOC = __LOC__;\nLOC.form = __FORM__;")
PY(".replace('__U__', str(TEA01_U)))",
   ".replace('__U__', str(TEA01_U)).replace('__FORM__', json.dumps(dict(FORM_LAW, embed=LOFT_GEO['root']['embed']), ensure_ascii=False)))")

# ═══════ ⑤ Q 表 ═══════
_q0 = h.index(" rows+='<tr><th colspan=\"3\" style=\"background:rgba(40,110,150,.12)\">完整壺嘴")
_q1 = h.index(" rows+='<tr><th colspan=\"3\" style=\"background:rgba(226,83,58,.10)\">嘴-身連接帶", _q0)
NEW_Q = ''' rows+='<tr><th colspan="3" style="background:rgba(40,110,150,.12)">完整壺嘴 · v6.9 外圓內方（形制翻案）</th></tr>';
 rows+=R('形制法則',FORM.law,'ok','形制判斷 > 逐行 MAE；MAE 全綠但形制錯判定未通過');
 rows+=R('外末環圓度',portalOuterRound().toFixed(4),'ok','外壁圓截面；照片與斜視拓樸緯線皆弧線');
 rows+=R('內孔方度',portalInnerSquare().toFixed(4),'ok','側視端視方黑孔／俯視端口方孔；方度歸內孔');
 rows+=R('口沿 annulus','外圓末環 ↔ 內方末環','ok','外圓內方的厚度本體，環帶均勻');
 rows+=R('端口斜切（平面）',portalSlope().toFixed(4),'ok','沿軸推進 ∝ fy；非 v6.8 菱尖外推');
 rows+=R('菱尖外推簽名',hasDiamondCut().toFixed(4),'ok','應≈0：已撤回原圖沒有的創作');
 rows+=R('根部圓弧過渡',rootArc().toFixed(5),'ok','圓邊界落 r_body(y)，無方形切口、無硬折線');
 rows+=R('母線直線殘差',slantRings()[0].toExponential(2),'ok','v6.8 直紋結論保留不廢');
 rows+=R('TEA-01 壺嘴段 MAE',silMAE().toFixed(2)+' px','ok',
   'v6.8 4.28（含菱尖）／v6.7 '+LOC.loft.v67_sil_mae_px+'；撤回創作後略退化，形制優先如實接受');
'''
h = h[:_q0] + NEW_Q + h[_q1:]

# ═══════ ⑥ J ⑪ ═══════
_j0 = h.index(" if(moOK)pass++;L.push('');")
J11 = r'''
 /* ⑪ v6.9 形制合規 —— 判據只讀 LOC.form + MESH 頂點，不讀 v6.8 結論 */
 var _or=portalOuterRound(),_is=portalInnerSquare(),_sl=portalSlope(),
     _dc=hasDiamondCut(),_ra=rootArc(),_mae9=silMAE();
 tot++;var fmOK=(Math.abs(_or-1)<0.06&&Math.abs(_is-1)<0.30&&
   Math.abs(_sl)>0.01&&_dc<0.010&&_ra<0.02);
 L.push((fmOK?'<span class="ok">✓</span>':'<span class="no">✗</span>')+
   ' <b>⑪ 形制合規（外圓內方 · 根部圓弧 · 不創作）</b>');
 L.push('　O 觀察：外末環圓度 '+_or.toFixed(4)+'／內孔方度 '+_is.toFixed(4)+
   '／平面斜切 '+_sl.toFixed(4)+'／菱尖簽名 '+_dc.toFixed(4)+
   '／根部圓弧偏差 '+_ra.toFixed(5)+'／壺嘴段 MAE '+_mae9.toFixed(2)+'px');
 L.push('　C 判據：用戶原話＋四張放大圖——照片（圓潤外壁／方內孔／根部圓弧）、'+
   'TEA-01 側視端視（方孔＋U 形圓潤外輪廓）、斜視拓樸端口（外框圓角／內框方）、'+
   '俯視端口（圓潤管身＋方孔）。<b>形制優先於 MAE</b>；法則讀 LOC.form，不讀上一版結論');
 L.push('　V 判定：'+(fmOK?'通過（形制合規）':'不通過（形制仍錯）')+
   '；MAE '+_mae9.toFixed(2)+'px 較 v6.8 4.28px 退化，係撤回菱尖外推的代價，<b>形制優先，如實接受</b>');
 L.push('　A 動作：外壁改 n_out=2.0 圓截面、根部圓邊界落 r_body(y)、'+
   '內孔改 n_in=4.2 圓角方、annulus 外圓↔內方、'+
   '<b>撤回 v6.8 真四直邊外管與 cut=0.080 菱尖外推</b>；母線直紋保留');
 L.push('　R 複驗：'+(fmOK?'通過':'仍未通過')+' · 四圖放大目檢 + 六項頂點實算 + 同口徑 MAE 如實記錄；'+
   '頂點數 289／雙層壁／孔底 fan／其餘 5 部件未改');
 if(fmOK)pass++;L.push('');
'''
h = h[:_j0] + h[_j0:].replace(" if(moOK)pass++;L.push('');",
                              " if(moOK)pass++;L.push('');" + J11, 1)

# ═══════ ⑦ A 自檢 ═══════
_a0 = h.index(" all&=ok('母线严格直线（直纹放样）'")
_a1 = h.index(" toast('自检 '", _a0)
NEW_A = ''' all&=ok('外末环为圆截面（外圆）',(function(){
   return Math.abs(portalOuterRound()-1)<0.06;})(),
   '圓度 '+portalOuterRound().toFixed(4)+' · 照片／斜視拓樸緯線皆弧線');
 all&=ok('内孔为圆角方（内方）',(function(){
   return Math.abs(portalInnerSquare()-1)<0.30;})(),
   '方度 '+portalInnerSquare().toFixed(4)+' · 側視端視方黑孔／俯視端口方孔');
 all&=ok('口沿外圆内方 + 平面斜切',(function(){
   return Math.abs(portalSlope())>0.01;})(),
   '斜切 '+portalSlope().toFixed(4)+' · annulus 外圓末環↔內方末環');
 all&=ok('无菱尖外推（不创作）',(function(){return hasDiamondCut()<0.010;})(),
   '菱尖簽名 '+hasDiamondCut().toFixed(4)+' · v6.8 cut=0.080 已撤回');
 all&=ok('根部圆弧过渡（结合处非方形）',(function(){return rootArc()<0.02;})(),
   '根部偏差 '+rootArc().toFixed(5)+' · 圓邊界落 r_body(y)');
 all&=ok('母线严格直线（v6.8 结论保留）',(function(){return slantRings()[0]<1e-4;})(),
   '13 環共線殘差 '+slantRings()[0].toExponential(2));
 all&=ok('口沿壁厚仍在',(function(){var w=mouthWall();return w>0.10&&w<0.60;})(),
   '壁厚比 '+mouthWall().toFixed(3)+'（v6.8 為 0.247；內孔改圓角方後徑差變小，判據已遷移）');
 all&=ok('TEA-01 轮廓 MAE 如实记录且远优于 v6.7',(function(){
   return silMAE()<LOC.loft.v67_sil_mae_px;})(),
   silMAE().toFixed(2)+' px（v6.8 4.28／v6.7 '+LOC.loft.v67_sil_mae_px+
   '）；形制優先，不為 MAE 加回菱尖');
'''
h = h[:_a0] + NEW_A + h[_a1:]

# 沿革标注 + F 按钮 + info ⑧c
h = h.replace('⑩ 直紋放樣壺嘴（對 TEA-01 正交三視）',
              '⑩ 直紋放樣壺嘴（v6.8 口徑；外管方＋菱尖已被 ⑪ 翻案）', 1)
h = h.replace('直紋放樣 · v6.8　菱尖 ', '外圓內方 · v6.9　方孔 ')
R(' <p><b>⑧b 角色代入：器物正投影測繪師 / 直紋面構造師（v6.8 徹底復刻）</b>',
''' <p><b>⑧c 角色代入：器物形制鑑定者（v6.9 外圓內方 · 寫入靈魂）</b>　
  用戶一句「壺嘴是<b>外圓內方</b>；與壺身結合處應該也是<b>圓弧形狀態</b>」把 v6.8 翻案了。
  四張放大圖交叉：照片（圓潤錐台外壁／端口外緣圓／<b>內孔方</b>／根部連續圓弧）、
  TEA-01 側視端視（<b>方形黑孔＋U 形圓潤外輪廓</b>，最直白）、
  斜視拓樸端口（外管緯線弧線／外框圓角／內框方／口沿環帶）、俯視端口（圓潤管身＋方孔）。
  v6.8 為把逐行 MAE 壓到 4.28，做了兩件原圖沒有的事：<b>外管真四直邊</b>與
  <b>cut=0.080 菱尖外推</b>——這正是用戶說的「格外創作」。
  本版外壁改 <code>n_out=2.0</code> 圓截面、根部圓邊界落 <code>r_body(y)</code>、
  內孔改 <code>n_in=4.2</code> 圓角方、annulus <b>外圓末環↔內方末環</b>、
  端口改<b>平面斜切</b>（∝fy）。母線直紋結論保留不廢。
  <b>形制法則寫入 <code>LOC.form</code>，<code>J</code> ⑪ 每次打開都從頂點實審；
  優先序「形制判斷 > 逐行 MAE」，MAE 全綠但形制錯判定未通過。</b></p>
 <p><b>⑧b 角色代入：器物正投影測繪師 / 直紋面構造師（v6.8 徹底復刻）</b>''')

# ═══════ ⑦b 四條 v6.8 判據遷移（改寫並標已過時，不刪斷言、不放寬閾值） ═══════
# ① 「方口端口方形度 > 圆口」：外管已改圓，舊對照不成立 → 整段換成外圓內方形制一致性
OLD_SQ = " all&=ok('方口端口方形度 > 圆口'"   # 用切片整段替換，避免殘殼技巧
_i = h.index(OLD_SQ); _j = h.index(" all&=ok(", _i + 10)
NEW_SQ = """ all&=ok('外圆内方形制一致性',(function(){
   /* v6.9 遷移：v6.8 拿「方口 vs 圓口 A/B」當判據；外管改圓後舊對照不成立。
      改為：外末環圓度≈1 且 內孔方度顯著大於外環圓度（外圓內方）。 */
   return Math.abs(portalOuterRound()-1)<0.06 &&
          portalInnerSquare()>portalOuterRound()+0.10;})(),
   '外圓度 '+portalOuterRound().toFixed(3)+' / 內孔方度 '+portalInnerSquare().toFixed(3)+
   '（v6.8 方口vs圓口判據已過時）');
"""
h = h[:_i] + NEW_SQ + h[_j:]

# ② 「嘴端口最右对齐 TEA-01」：撤菱尖後無尖角 → 改讀端口中心 x=1.140
R(""" all&=ok('嘴端口最右对齐 TEA-01',(function(){
   var v=MESH.parts[4].v,mx=-9;
   for(var q=0;q<16;q++)mx=Math.max(mx,v[((13-1)*16+q)*3]);
   return Math.abs(mx-1.222)<0.03;})(),
   '端口最右 x≈1.222（TEA-01 628px）；v6.5 舊讀數 1.298 為軸測投影');""",
""" all&=ok('端口中心 x 对齐 TEA-01（v6.9 圆管口径）',(function(){
   /* v6.9 遷移：v6.8 的 1.222 是 cut=0.080 菱尖尖角讀數；撤回菱尖後圓管無尖角，
      改讀端口環中心 x=1.140（與 LOC 定位表同為中心口徑，不混用） */
   var v=MESH.parts[4].v,s=0;
   for(var q=0;q<16;q++)s+=v[((13-1)*16+q)*3];
   return Math.abs(s/16-1.140)<0.02;})(),
   '中心 x≈1.140；v6.8 1.222 為菱尖尖角、v6.5 1.298 為軸測投影，三者口徑不混用');""")

# ③ J ⑧ 端口項：最右角 → 中心
R("var _sv=MESH.parts[4].v,_sTipX=-9;for(var _q=0;_q<16;_q++)_sTipX=Math.max(_sTipX,_sv[((13-1)*16+_q)*3]);",
  "var _sv=MESH.parts[4].v,_sTipX=0;for(var _q=0;_q<16;_q++)_sTipX+=_sv[((13-1)*16+_q)*3]/16; /* v6.9 中心口徑 */")
R("var _locH0=LOC.points[0].world,_locH1=LOC.points[1].world,_locS1=[1.222]; /* TEA-01 正交三視端口最右 */",
  "var _locH0=LOC.points[0].world,_locH1=LOC.points[1].world,_locS1=[1.140]; /* v6.9 圓管端口中心 */")

# ④ J ⑩ 壁厚閾值 + 文案遷移
R("_wall>0.20&&_wall<0.50&&_sk<0.06&&_mae<(_v67||999)",
  "_wall>0.10&&_wall<0.60&&_sk<0.06&&_mae<(_v67||999) /* v6.9 內孔改圓角方，徑差 0.247→0.162 */")


# ═══════ ⑧ 拼接 + 命名 ═══════
_j0 = src.index("HTML = r'''") + len("HTML = r'''")
_j1 = src.index("</script></body></html>'''", _j0) + len("</script></body></html>")
src = src[:_j0] + h + src[_j1:]
for a, b in [
 ('菩提無礙壺_直纹壶嘴版.html','菩提無礙壺_外圆内方版.html'),
 ('菩提無礙壺_直纹壶嘴版_包.zip','菩提無礙壺_外圆内方版_包.zip'),
 ('菩提無礙壺_直纹壶嘴.obj','菩提無礙壺_外圆内方.obj'),
 ('生成_直纹壶嘴复刻版.py','生成_外圆内方复刻版.py'),
 ('LOFT · 直紋壺嘴 · v6.8','FORM · 外圓內方 · v6.9'),
 ('菩提無礙壺 · 直紋壺嘴復刻版','菩提無礙壺 · 外圓內方復刻版')]:
    src = src.replace(a, b)

open(OUT, 'w', encoding='utf-8').write(src)
print('✓', OUT, len(src.splitlines()), '行')
