# -*- coding: utf-8 -*-
"""v6.3 → v6.4「附件植入 · 壁厚」版

用戶：「手把的位置，他怎麼出去了？不要往下移，然後那個壺嘴的位置呢，它是有厚度和厚度」

角色代入：**陶瓷附件結構工程師 / 器物拓樸建模師**。
這個身份不問「像不像」，先問三件事：
  ① 附件根部是否植入主體（penetration），還是貼面／懸空；
  ② 端口是否為實體壁厚（outer + inner + annulus），還是單層薄殼；
  ③ 修改是否動了用戶明令不動的量（此處＝把的所有 y）。

設計創造（原本沒有的能力）：
  · 「附件植入度」與「端口壁厚」兩項可證偽判據，從 MESH 頂點複算，不讀常數；
  · `Z` 結構剖析態：主體降亮度、附件保持實體，肉眼能看見根真的插進去了；
  · `J` 自審擴到 6 項，新增 ⑥⑦；`A` 自檢 39 → 41。
"""
import os

BASE = '生成_元认知自审版.py'
OUT  = '生成_附件植入与壁厚版.py'
src = open(BASE, encoding='utf-8').read()
assert 'META_AUDIT' in src, '基準必須是 v6.3'
assert 'ATTACH_WALL' not in src, '已是 v6.4'

def P(o, x, tag=''):
    global src
    assert o in src, 'PY MISS ' + (tag or o[:120])
    src = src.replace(o, x, 1)

# ═══════════════════ ① 把：植入主體，所有 y 原值不動 ═══════════════════
P("""HCTRL = [(-0.615, 1.290, 0.0), (-0.880, 1.360, 0.0), (-1.190, 1.290, 0.0),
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
handle.finish()""",
"""# v6.4 附件植入：y 序列與 v6.3 逐項相同（1.290/1.360/1.290/1.020/0.720/0.470/0.360），
#   用戶明令「不要往下移」，故一個 y 都不改；只把首尾 x 向器壁內收，並各加一段植入段。
#   舊值上接點 x=-0.615 落在 y=1.290 —— 壺身 PROFILE 只到 1.232，該處無主體 → 完全懸空；
#   下接點 x=-0.880 對 y=0.360 器壁 r=0.887，植入僅 0.007 → 一碰即脫。
HCTRL_Y = [1.290, 1.360, 1.290, 1.020, 0.720, 0.470, 0.360]
HCTRL = [(-0.470, 1.290, 0.0), (-0.800, 1.360, 0.0), (-1.150, 1.290, 0.0),
         (-1.350, 1.020, 0.0), (-1.400, 0.720, 0.0), (-1.200, 0.470, 0.0),
         (-0.795, 0.360, 0.0)]
HP = catmull(HCTRL, 32)
# 兩端沿切線各向器內延伸 0.11：管口埋進主體，不再有懸空的平切斷面
_t0 = norm(sub(HP[0], HP[1])); _tN = norm(sub(HP[-1], HP[-2]))
HP_EXT = [[HP[0][k] + _t0[k] * 0.11 for k in range(3)]] + HP + \
         [[HP[-1][k] + _tN[k] * 0.11 for k in range(3)]]
HSEG = 12
for i, p in enumerate(HP_EXT):
    prv = HP_EXT[max(i - 1, 0)]; nxt = HP_EXT[min(i + 1, len(HP_EXT) - 1)]
    tan = norm(sub(nxt, prv))
    u = norm(cross(tan, [0, 0, 1])); w = norm(cross(tan, u))
    rad = 0.082 * (1.0 + 0.10 * math.sin(math.pi * i / (len(HP_EXT) - 1)))
    for s in range(HSEG):
        a = 2 * math.pi * s / HSEG
        handle.add([p[k] + rad * (math.cos(a) * u[k] + math.sin(a) * w[k]) for k in range(3)])
for j in range(len(HP_EXT) - 1):
    for s in range(HSEG):
        s2 = (s + 1) % HSEG
        handle.quad(j * HSEG + s, j * HSEG + s2, (j + 1) * HSEG + s2, (j + 1) * HSEG + s)
handle.finish()
HANDLE_Y_ASSERT = [round(p[1], 4) for p in HCTRL]""")

# ═══════════════════ ② 流：單層薄殼 → 雙層壁厚 ═══════════════════
_a = src.index('def build_spout(mode):')
_b = src.index('# ⑥ 托碟', _a)
NEW_SPOUT = '''def build_spout(mode):
    """v6.4：外壁 + 內壁 + 端口端面環 + 孔底，端口是「有厚度」的實體，不是薄殼敞口。
    外壁 13 環；內壁自 J0=8 起 5 環；兩者由 annulus 在端口縫合；孔底 fan 封閉。
    根部 rad 0.215→0.238，喇叭更飽滿；SPOUT_S0 / 方向 / 長度 / 方口 n 全部不動。"""
    name = '方口直锥流_TEA01' if mode == 'g1' else '圆口直锥流_对照'
    P = Part(name, [0.125, 0.128, 0.138])
    u = norm(cross(SPOUT_DIR, [0, 0, 1])); w = norm(cross(SPOUT_DIR, u))
    cp = []
    for j in range(NRING):
        t = j / (NRING - 1)
        cp.append([SPOUT_S0[k] + SPOUT_DIR[k] * SPOUT_LEN * t for k in range(3)])
    def radf(t):
        return 0.238 - 0.070 * min(t / 0.30, 1.0) - 0.048 * max(0.0, (t - 0.30) / 0.70)
    def wallf(t):
        return 0.028 + 0.010 * t          # 端口壁厚 0.038（約端口半徑 1/3）
    def pt(p, rad, n, ca, sa, cut):
        fx = math.copysign(abs(ca) ** (2.0 / n), ca)
        fz = math.copysign(abs(sa) ** (2.0 / n), sa)
        return [p[k] + SPOUT_DIR[k] * cut + rad * (fx * u[k] + fz * w[k]) for k in range(3)]
    # 外環
    for j in range(NRING):
        t = j / (NRING - 1); p = cp[j]; rad = radf(t)
        n = 2.0 if mode == 'arc' else 2.0 + 2.6 * max(0.0, (t - 0.45) / 0.55)
        for s in range(SSEG):
            a = 2 * math.pi * s / SSEG; ca, sa = math.cos(a), math.sin(a)
            cut = 0.018 * ca * (1 if j == NRING - 1 else 0)
            P.add(pt(p, rad, n, ca, sa, cut))
    # 內環（端口段才有內孔，向內縮一個壁厚）
    IN0 = NRING * SSEG
    for j in range(J0, NRING):
        t = j / (NRING - 1); p = cp[j]; rr = radf(t) - wallf(t)
        n = 2.0 if mode == 'arc' else 2.0 + 2.6 * max(0.0, (t - 0.45) / 0.55)
        for s in range(SSEG):
            a = 2 * math.pi * s / SSEG; ca, sa = math.cos(a), math.sin(a)
            cut = 0.018 * ca * (1 if j == NRING - 1 else 0)
            P.add(pt(p, rr, n, ca, sa, cut))
    # 外壁 quad
    for j in range(NRING - 1):
        for s in range(SSEG):
            s2 = (s + 1) % SSEG
            P.quad(j * SSEG + s, j * SSEG + s2, (j + 1) * SSEG + s2, (j + 1) * SSEG + s)
    # 內壁 quad（繞序反轉 → 法線朝孔內）
    for j in range(J0, NRING - 1):
        i0 = IN0 + (j - J0) * SSEG; i1 = IN0 + (j - J0 + 1) * SSEG
        for s in range(SSEG):
            s2 = (s + 1) % SSEG
            P.quad(i0 + s, i1 + s, i1 + s2, i0 + s2)
    # 端口端面環 annulus：外末環 ↔ 內末環，這圈就是「厚度」本體
    OL = (NRING - 1) * SSEG; IL = IN0 + (NRING - 1 - J0) * SSEG
    for s in range(SSEG):
        s2 = (s + 1) % SSEG
        P.quad(OL + s, OL + s2, IL + s2, IL + s)
    # 孔底封閉（內孔有深度，不是穿透的洞）
    c = P.add(list(cp[J0]))
    for s in range(SSEG):
        s2 = (s + 1) % SSEG
        P.f.append([c, IN0 + s2, IN0 + s])
    P.finish()
    return P

'''
src = src[:_a] + NEW_SPOUT + src[_b:]
P("SSEG = 16; NRING = 13", "SSEG = 16; NRING = 13; J0 = 8   # 內孔起始環；端口段 5 環有壁")

# ═══════════════════ ③ 離線聲明值（供 JS 複算比對，不做為判據本身） ═══════════════════
P("JSMESH, JSMESH2 = MODES['g1']['base'], MODES['g1']['coax']",
"""# 附件結構聲明：只作「被複算的對象」，J 自審的通過與否一律由 MESH 頂點實算決定
def _body_r(v, y0, tol=0.035):
    rs = [math.hypot(v[i], v[i + 2]) for i in range(0, len(v), 3)
          if abs(v[i + 1] - y0) < tol]
    return max(rs) if rs else 0.0
def _ring_cx(v, idx, n=12):
    return sum(v[(idx + s) * 3] for s in range(n)) / n
_hv = MODES['g1']['base']['parts'][3]['v']
_bv = MODES['g1']['base']['parts'][0]['v']
_hN = len(_hv) // 3
_h0x, _h1x = _ring_cx(_hv, 0), _ring_cx(_hv, _hN - 12)
_h0y = sum(_hv[(s * 3) + 1] for s in range(12)) / 12
_h1y = sum(_hv[((_hN - 12 + s) * 3) + 1] for s in range(12)) / 12
ATTACH_DECL = {
    'y': HANDLE_Y_ASSERT,
    'pen0': round(_body_r(_bv, _h0y) - abs(_h0x), 4),
    'pen1': round(_body_r(_bv, _h1y) - abs(_h1x), 4),
    'spout_verts': len(MODES['g1']['base']['parts'][4]['v']) // 3,
    'wall': round(0.028 + 0.010 * 1.0, 4),
    'flat_v': 13 * 16,
}
ATTACH_WALL = ATTACH_DECL   # 標記用

JSMESH, JSMESH2 = MODES['g1']['base'], MODES['g1']['coax']""")

# ═══════════════════ ④ HTML / JS ═══════════════════
i0 = src.index("HTML = r'''") + len("HTML = r'''")
i1 = src.index("'''\n\nHTML = ", i0)
h = src[i0:i1]

def R(o, x, tag='', all_=False):
    global h
    assert o in h, 'HTML MISS ' + (tag or o[:130])
    h = h.replace(o, x) if all_ else h.replace(o, x, 1)

# 宣告值注入
R("var MESH  = JSON.parse", "var ATTACH_DECL = __ATTACH_DECL__;\nvar MESH  = JSON.parse")

# shader：uGhost + 兩處 col 後插入剖析降亮
R("'uniform sampler2D uTex;uniform float uInk;uniform float uFlip;uniform float uVShift;uniform float uHide;'+",
  "'uniform sampler2D uTex;uniform float uInk;uniform float uFlip;uniform float uVShift;uniform float uHide;uniform float uGhost;'+")
R("'   gl_FragColor=vec4(col,1.0);'+",
  "'   if(uGhost>0.5 && !(vP>2.5&&vP<4.5))col=mix(col,vec3(0.085,0.105,0.125),0.82);'+\n"
  "'   gl_FragColor=vec4(col,1.0);'+", all_=True)
R("'   gl_FragColor=vec4(lc,1.0);'+",
  "'   if(uGhost>0.5 && !(vP>2.5&&vP<4.5))lc=mix(lc,vec3(0.085,0.105,0.125),0.82);'+\n"
  "'   gl_FragColor=vec4(lc,1.0);'+")
R("var U={flip:gl.getUniformLocation(P,'uFlip'),",
  "var U={ghost:gl.getUniformLocation(P,'uGhost'),flip:gl.getUniformLocation(P,'uFlip'),")
R(" gl.uniform1f(U.hide,(S.hideSide&&S.tri&&_sideView)?1:0);",
  " gl.uniform1f(U.hide,(S.hideSide&&S.tri&&_sideView)?1:0);\n"
  " gl.uniform1f(U.ghost,S.ghost?1:0);")

# 狀態 / 按鈕 / 鍵位 / syncBar
R(" flip:0,vshift:0,hideSide:true,sparse:false,metal:false,metalog:[]};",
  " flip:0,vshift:0,hideSide:true,sparse:false,ghost:false,metal:false,metalog:[]};")
R(" ['Y 日志',function(){S.metal=!S.metal;document.getElementById('metalog').style.display=S.metal?'block':'none';}]\n];",
  " ['Y 日志',function(){S.metal=!S.metal;document.getElementById('metalog').style.display=S.metal?'block':'none';}],\n"
  " ['Z 结构剖析',function(){S.ghost=!S.ghost;}]\n];")
R("(i===21&&S.draft)||(i===23&&S.metal);",
  "(i===21&&S.draft)||(i===23&&S.metal)||(i===24&&S.ghost);")
R(" else if(k==='y'){S.metal=!S.metal;document.getElementById('metalog').style.display=S.metal?'block':'none';}",
  " else if(k==='y'){S.metal=!S.metal;document.getElementById('metalog').style.display=S.metal?'block':'none';}\n"
  " else if(k==='z'){S.ghost=!S.ghost;}")

# 觀測條件歸一化：Z 剖析態會降亮主體，字區近白像素失真 → J 自審期間暫閉並恢復
R(" var _tri0=S.tri;if(!_tri0)S.tri=true;",
  " var _tri0=S.tri;if(!_tri0)S.tri=true;\n var _ghost0=S.ghost;S.ghost=false;")
R(" S.tri=_tri0;", " S.tri=_tri0;S.ghost=_ghost0;")
R("'「復驗」均在修正後等 3 幀、重新回讀像素完成。</span>');",
  "'「復驗」均在修正後等 3 幀、重新回讀像素完成；Z 剖析態僅在觀測期間暫閉，結束已恢復。</span>');")

# ═══════════════════ ⑤ J 自審新增 ⑥⑦（從 MESH 頂點實算） ═══════════════════
R(" tot++;var cbOK=o.colBand<0.35;", r""" /* ⑥ 附件植入度 —— 角色：陶瓷附件結構工程師。
    判據不讀 ATTACH_DECL，直接從 MESH.parts[3]/[0] 頂點複算：
    把首/末環中心 x 與同 y 處器身最大半徑之差，須 >0.05（真插進去，不是貼面）。 */
 var _hv=MESH.parts[3].v,_bv=MESH.parts[0].v,_hn=_hv.length/3;
 function _rcx(idx,n){var s=0;for(var q=0;q<n;q++)s+=_hv[(idx+q)*3];return s/n;}
 function _rcy(idx,n){var s=0;for(var q=0;q<n;q++)s+=_hv[(idx+q)*3+1];return s/n;}
 function _br(y0){var m=0;for(var q=0;q<_bv.length;q+=3)
   if(Math.abs(_bv[q+1]-y0)<0.035){var rr=Math.hypot(_bv[q],_bv[q+2]);if(rr>m)m=rr;}return m;}
 var _p0=_br(_rcy(0,12))-Math.abs(_rcx(0,12));
 var _p1=_br(_rcy(_hn-12,12))-Math.abs(_rcx(_hn-12,12));
 tot++;var penOK=(_p0>0.05&&_p1>0.05);
 L.push((penOK?'<span class="ok">✓</span>':'<span class="no">✗</span>')+' <b>⑥ 附件植入度（把根部）</b>');
 L.push('　O 觀察：上接點植入 '+_p0.toFixed(4)+' / 下接點植入 '+_p1.toFixed(4)+
   '（從 MESH 頂點實算；v6.3 基線為「上接點懸空、下接點 0.007」）');
 L.push('　C 判據：附件根部須植入主體 >0.05，且<b>所有 y 控制點保持原值不得下移</b>');
 L.push('　V 判定：'+(penOK?'通過':'不通過'));
 L.push('　A 動作：首尾 x 向器壁內收 + 各加 0.11 植入段；y 序列 '+ATTACH_DECL.y.join('/')+' 逐項未改');
 L.push('　R 複驗：'+(penOK?'通過':'仍未通過')+'（聲明值 '+ATTACH_DECL.pen0+'/'+ATTACH_DECL.pen1+' 僅供對照）');
 if(penOK)pass++;L.push('');
 /* ⑦ 端口壁厚 —— 外壁 + 內壁 + annulus + 孔底，四者缺一即為薄殼 */
 var _sv=MESH.parts[4].v,_sn=_sv.length/3;
 var _OL=(13-1)*16,_IL=13*16+(13-1-8)*16;
 function _ctr(idx){var cx=0,cy=0,cz=0;
  for(var q=0;q<16;q++){cx+=_sv[(idx+q)*3];cy+=_sv[(idx+q)*3+1];cz+=_sv[(idx+q)*3+2];}
  return [cx/16,cy/16,cz/16];}
 var _co=_ctr(_OL),_ci=_ctr(_IL),_w=0;
 for(var q=0;q<16;q++){
  var _ro=Math.hypot(_sv[(_OL+q)*3]-_co[0],_sv[(_OL+q)*3+1]-_co[1],_sv[(_OL+q)*3+2]-_co[2]);
  var _ri=Math.hypot(_sv[(_IL+q)*3]-_ci[0],_sv[(_IL+q)*3+1]-_ci[1],_sv[(_IL+q)*3+2]-_ci[2]);
  _w+=Math.max(0,_ro-_ri);}
 _w/=16;
 var wallOK=(_w>0.020&&_sn>13*16+32);
 tot++;L.push((wallOK?'<span class="ok">✓</span>':'<span class="no">✗</span>')+' <b>⑦ 壺嘴端口壁厚</b>');
 L.push('　O 觀察：外末環↔內末環平均徑差 '+_w.toFixed(4)+
   '；流部件頂點 '+_sn+'（薄殼僅 208，雙層壁須 >240）');
 L.push('　C 判據：端口須為「外壁＋內壁＋端面環 annulus＋孔底」的實體，徑差 >0.020');
 L.push('　V 判定：'+(wallOK?'通過（有厚度）':'不通過（仍是薄殼敞口）'));
 L.push('　A 動作：新增 5 環內壁（繞序反轉使法線朝孔內）、16 片端面環、16 片孔底 fan；根部 rad 0.215→0.238');
 L.push('　R 複驗：'+(wallOK?'通過':'仍未通過')+'（聲明壁厚 '+ATTACH_DECL.wall+' 僅供對照）');
 if(wallOK)pass++;L.push('');

 tot++;var cbOK=o.colBand<0.35;""")

# ═══════════════════ ⑥ A 自檢新增 2 條 ═══════════════════
R(" toast('自检 '+(all?'全部通过':'有失败')+", r""" all&=ok('把控制点 y 未下移',(function(){
   var y=[1.290,1.360,1.290,1.020,0.720,0.470,0.360];
   return ATTACH_DECL.y.length===y.length&&ATTACH_DECL.y.every(function(v,i){return Math.abs(v-y[i])<1e-6;});})(),
   '8 個控制點 y 逐項原值，只改 x');
 all&=ok('附件植入与端口壁厚可复算',(function(){
   var _hv=MESH.parts[3].v,_bv=MESH.parts[0].v,_hn=_hv.length/3;
   function cx(i){var s=0;for(var q=0;q<12;q++)s+=_hv[(i+q)*3];return s/12;}
   function cy(i){var s=0;for(var q=0;q<12;q++)s+=_hv[(i+q)*3+1];return s/12;}
   function br(y0){var m=0;for(var q=0;q<_bv.length;q+=3)
     if(Math.abs(_bv[q+1]-y0)<0.035){var r=Math.hypot(_bv[q],_bv[q+2]);if(r>m)m=r;}return m;}
   var p0=br(cy(0))-Math.abs(cx(0)),p1=br(cy(_hn-12))-Math.abs(cx(_hn-12));
   return p0>0.05&&p1>0.05&&MESH.parts[4].v.length/3>240;})(),
   '把兩端植入 >0.05 / 流為雙層壁 '+MESH.parts[4].v.length/3+' v');
 toast('自检 '+(all?'全部通过':'有失败')+""")

# ═══════════════════ ⑦ info 角色卡 ═══════════════════
R(' <p><b>⑧ 三視側視豎條真因</b>',
''' <p><b>⑧ 角色代入：陶瓷附件結構工程師</b>　本輪不問「像不像」，先問三件事：
  附件根部是否<b>植入主體</b>（v6.3 上接點 y=1.290 超出壺身頂 1.232 完全懸空、下接點植入僅 0.007）、
  端口是否為<b>實體壁厚</b>（v6.3 是單層薄殼敞口）、修改是否動了明令不動的量
  （八個把控制點 y 逐項原值，<b>沒有往下移</b>）。<code>Z</code> 結構剖析態把主體降亮、
  附件保持實體，可直接看見根插進去了；<code>J</code> 自審 ⑥⑦ 從 MESH 頂點複算，不讀聲明值。</p>
 <p><b>⑨ 三視側視豎條真因</b>''')
R(' <p><b>⑨ 元認知自審（J / Y）</b>', ' <p><b>⑩ 元認知自審（J / Y）</b>')
R(' <p><b>⑩ 三份資料</b>', ' <p><b>⑪ 三份資料</b>')

src = src[:i0] + h + src[i1:]

# ═══════════════════ ⑧ 命名 / 注入 ═══════════════════
import json
src = src.replace('菩提無礙壺_元认知自审版.html', '菩提無礙壺_附件植入与壁厚版.html')
src = src.replace('菩提無礙壺_元认知自审版_包.zip', '菩提無礙壺_附件植入与壁厚版_包.zip')
src = src.replace('菩提無礙壺_元认知自审.obj', '菩提無礙壺_附件植入与壁厚.obj')
src = src.replace('生成_元认知自审版.py', '生成_附件植入与壁厚版.py')
src = src.replace('META · 自審 · v6.3', 'ATTACH · 植入與壁厚 · v6.4')
src = src.replace('菩提無礙壺 · 元認知自審版', '菩提無礙壺 · 附件植入與壁厚版')
src = src.replace("'__ATTACH_DECL__'", "'__ATTACH_DECL__'")  # 保留佔位
src = src.replace(".replace('__TMPL_OK__', TMPL_OK).replace('__TMPL_MIR__', TMPL_MIR)",
                  ".replace('__TMPL_OK__', TMPL_OK).replace('__TMPL_MIR__', TMPL_MIR)"
                  ".replace('__ATTACH_DECL__', json.dumps(ATTACH_DECL, ensure_ascii=False))")
if 'import json' not in src[:400]:
    src = src.replace('import os\n', 'import os, json\n', 1)
    if 'import json' not in src[:400]:
        src = src.replace('import os,', 'import os, json,', 1)
    if 'import json' not in src[:400]:
        src = 'import json\n' + src

open(OUT, 'w', encoding='utf-8').write(src)
print('✓', OUT, len(src.splitlines()), '行')
