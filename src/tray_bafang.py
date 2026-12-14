#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v9.14 · 第 37 句「可以，托碟」：把 v9.13 已定夺的八方口径真正落到托碟网格

这是本项目第一次**真的动几何**（此前 46 版均标「几何一个顶点未改」）。
按上一轮承诺「那一步会动几何，得先量尺子」，先立三把尺子再落顶点：

  R1 `baseGeomOK()`：原有 8552 顶点逐位 FNV hash 必须不变（旧断言只核计数，
     本轮改成逐值核 ⇒ 语义更强，不放宽、不删旧断言）
  R2 口径分栏：`triViews()` / `projBox()` 限定原 8552 顶点（三套原稿读数都是壶体三视），
     托碟另由 `trayBafangViews()` 实算，不混用
  R3 新增部件只在尾端追加、part tag 全为 7、计数与 GEO 宣告值互锁

唯一几何来源（不创作、不臆造）：
  v9.13 `GEO.bafang` 已确证的八方解析式
     r(a)=min(A/max(|cos a|,|sin a|), B/(|cos a|+|sin a|)), A=0.96/B=1.68、
     48 点外环、r_max=1.1981900745819731、幅比 1.0、厚 0.26
  docs/05 托碟/壶身宽比 468/360 = 1.30 → 本器壳半宽 GEO.half=1.0 ⇒ 托碟外接半宽 1.30
  ⇒ 唯一缩放自由度 k = 1.30 / r_max，A/B/厚同乘 k（形状、宽比、厚比同时自洽）

最小推定（如实照列，不冒充原稿）：
  docs/05 提到「上宽下略窄的梯形侧壁」但未给收窄比例 ⇒ 取等截面直纹侧壁，不臆造系数；
  顶面下沉 0.002 防共面 ε（承模式「未扣防共面 ε」）；抽稀线框每 6 点一竖线。

用法：python3 src/tray_bafang.py [--apply]
"""
import json, os, re, sys, math, struct, hashlib, shutil, subprocess, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET = os.path.join(ROOT, "prajna-kettle-3d/index.html")
BASE = os.path.join(ROOT, "prajna-kettle-3d/demos/index_v9.13_托碟前.html")
SRC = os.path.join(ROOT, "src")
VER = "v9.14"

BASE_VERTS, BASE_FACES, BASE_LINES = 8552, 16752, 2172
PART = 7
A, B = 0.96, 1.68
THICK0 = 0.26
N = 48
RATIO = 1.30
HALF = 1.0
EPS = 0.002


def ring():
    """v9.13 确证的 48 点八方解析外环（角度均匀采样）"""
    out = []
    for i in range(N):
        a = 2 * math.pi * i / N
        c, s = math.cos(a), math.sin(a)
        out.append(min(A / max(abs(c), abs(s)), B / (abs(c) + abs(s))))
    return out


def build():
    r0 = ring()
    rmax = max(r0)
    # 模式 BH：原稿 468/360=1.30 是「像素寬度」口徑 ⇒ 基準取軸向半寬 A=0.96，
    # 不是極徑最大 r_max（切角正方形的 r_max 在 45° 角，與 bbox 寬度不同欄）。
    k = HALF * RATIO / A
    thick = THICK0 * k
    Aeff, Beff = A * k, B * k
    ytop, ybot = -EPS, -EPS - thick
    pts = [(r * k * math.cos(2 * math.pi * i / N),
            r * k * math.sin(2 * math.pi * i / N)) for i, r in enumerate(r0)]
    # 2D 外法线（相邻点差分）
    nrm = []
    for i in range(N):
        dx = pts[(i + 1) % N][0] - pts[(i - 1) % N][0]
        dz = pts[(i + 1) % N][1] - pts[(i - 1) % N][1]
        L = math.hypot(dx, dz)
        nrm.append((dz / L, -dx / L))

    vb = []
    def v(x, y, z, nx, ny, nz, p=PART):
        vb.extend([x, y, z, nx, ny, nz, p])
    # 上盖环 48（+y）+ 中心 1
    up = BASE_VERTS
    for x, z in pts:
        v(x, ytop, z, 0, 1, 0)
    uc = BASE_VERTS + N
    v(0, ytop, 0, 0, 1, 0)
    # 下盖环 48（-y）+ 中心 1
    dn = BASE_VERTS + N + 1
    for x, z in pts:
        v(x, ybot, z, 0, -1, 0)
    dc = BASE_VERTS + 2 * N + 1
    v(0, ybot, 0, 0, -1, 0)
    # 侧壁上下环 48+48（径向法线）
    su = BASE_VERTS + 2 * N + 2
    for i, (x, z) in enumerate(pts):
        v(x, ytop, z, nrm[i][0], 0, nrm[i][1])
    sd = BASE_VERTS + 3 * N + 2
    for i, (x, z) in enumerate(pts):
        v(x, ybot, z, nrm[i][0], 0, nrm[i][1])

    assert len(vb) == 194 * 7 and (sd + N - 1) == BASE_VERTS + 194 - 1
    tri = []
    for i in range(N):
        j = (i + 1) % N
        tri.extend([uc, up + j, up + i])          # 上盖（+y）
        tri.extend([dc, dn + i, dn + j])          # 下盖（-y）
        tri.extend([sd + i, su + i, su + j,       # 侧壁 quad
                    sd + i, su + j, sd + j])
    lin = []
    for i in range(N):
        j = (i + 1) % N
        lin.extend([su + i, su + j])              # 上外环
        lin.extend([sd + i, sd + j])              # 下外环
    for i in range(0, N, 6):
        lin.extend([su + i, sd + i])              # 抽稀竖线
    meta = dict(k=k, Aeff=Aeff, Beff=Beff, thick=thick, ytop=ytop, ybot=ybot,
                rmax=rmax, rmax_new=rmax * k, axial_half=HALF * RATIO,
                basis="原稿 468/360=1.30 為像素寬度口徑 ⇒ 縮放基準取軸向半寬 A=0.96；"
                     "極徑最大 r_max 另欄照列（模式 BH）",
                eps=EPS,
                ring_n=N, new_verts=194, new_faces=len(tri) // 3,
                new_lines=len(lin) // 2, part=PART,
                formula="r(a)=min(A/max(|cos a|,|sin a|), B/(|cos a|+|sin a|))",
                sources=["GEO.bafang(v9.13)", "docs/05_TEA01形制对齐报告.md",
                         "docs/07_比例核对报告.md"],
                minimal=["等截面直紋側壁（docs/05 提「上寬下略窄」但未給係數，不臆造）",
                         "防共面 ε=0.002", "抽稀線框每 6 點一豎線"],
                verdict="八方托碟已落網格 · 原 8552 頂點逐值未動 · 不算滿意",
                selfCertified=False)
    assert len(tri) == 192 * 3 and len(lin) == 104 * 2
    return vb, tri, lin, meta


def fnv_f32(vals):
    x = 0x811c9dc5
    for v in vals:
        bits = struct.unpack('<I', struct.pack('<f', float(v)))[0]
        x = ((x ^ bits) * 16777619) & 0xffffffff
    return ('0000000' + format(x, 'x'))[-8:]


def read_arrays(s, name):
    st = s.find(name + '=[')
    assert st > 0, name
    i = s.find('[', st); dep = 0
    for j in range(i, len(s)):
        if s[j] == '[':
            dep += 1
        elif s[j] == ']':
            dep -= 1
            if dep == 0:
                break
    body = s[i + 1:j]
    return st, i, j, [x.strip() for x in body.split(',') if x.strip() != '']


BF_JS = r"""
/* ══ v9.14 八方托碟：先量尺子，再落頂點 ══ */
GEO.baseVerts=8552;GEO.baseFaces=16752;GEO.baseLines=2172;
GEO.trayBafang=__META__;
function vbHash(n){ /* 原網格逐位 FNV：Float32 位模式，不用宣告值 */
 var a=new Float32Array(VB.slice(0,n*7)),u=new Uint32Array(a.buffer),x=0x811c9dc5;
 for(var i=0;i<u.length;i++)x=Math.imul(x^u[i],16777619)>>>0;
 return ('0000000'+x.toString(16)).slice(-8);}
function baseGeomOK(){ /* R1/R3：原 8552 頂點逐值未動、新部件只在尾端且 part 全 7 */
 if(vbHash(GEO.baseVerts)!=='__HASH__')return false;
 if(GEO.verts!==GEO.baseVerts+194||GEO.faces!==GEO.baseFaces+192||GEO.lines!==GEO.baseLines+104)return false;
 if(VB.length!==GEO.verts*7||TRI.length!==GEO.faces*3||LIN.length!==GEO.lines*2)return false;
 if(!GEO.parts||GEO.parts['7']!==194)return false;
 for(var i=GEO.baseVerts;i<GEO.verts;i++)if(VB[i*7+6]!==7)return false;
 var ph=partHist();for(var k in ph)if(ph[k]!==GEO.parts[k])return false;
 return true;}
function trayBafangViews(){ /* 只量 part7 八方托碟的三視 bbox，不與壺體投影混用 */
 var A=[1e9,-1e9,1e9,-1e9],B=[1e9,-1e9,1e9,-1e9],C=[1e9,-1e9,1e9,-1e9],n=0;
 function put(o,u,v){if(u<o[0])o[0]=u;if(u>o[1])o[1]=u;if(v<o[2])o[2]=v;if(v>o[3])o[3]=v;}
 for(var i=0;i<GEO.verts;i++){
  if(VB[i*7+6]!==7)continue;n++;
  var x=VB[i*7],y=VB[i*7+1],z=VB[i*7+2];put(A,x,y);put(B,z,y);put(C,x,z);}
 function wh(o){return {w:o[1]-o[0],h:o[3]-o[2],lo:o[0],hi:o[1]};}
 var f=wh(A),s=wh(B),t=wh(C),M=GEO.trayBafang;
 return {n:n,front:f,side:s,top:t,topAspect:t.w/t.h,
         k:M.k,thick:M.thick,ytop:M.ytop,ybot:M.ybot,rmax_new:M.rmax_new};}
function trayBafangAudit(){
 var M=GEO.trayBafang,V=trayBafangViews(),BF=GEO.bafang;
 var ringOK=(V.n===194&&Math.abs(V.topAspect-1)<1e-6&&
             Math.abs(V.top.w/2-M.axial_half)<1e-4&&
             Math.abs(V.front.h-M.thick)<1e-4&&
             Math.abs(V.top.h/2-M.axial_half)<1e-4),
     anchored=(Math.abs(M.Aeff-BF.oct.A*M.k)<1e-9&&
               Math.abs(M.Beff-BF.oct.B*M.k)<1e-9&&
               Math.abs(M.thick-BF.oct.thick*M.k)<1e-9&&
               Math.abs(M.axial_half-1.30)<1e-9&&
               Math.abs(BF.oct.tray_body_ratio-1.30)<1e-9),
     seated=(V.ytop===-0.002&&V.ybot<0&&Math.abs(V.front.h-M.thick)<1e-4),
     ratio13=(Math.abs((V.top.w/2)/GEO.half-1.30)<1e-4),
     separated=(triViews().front.w<2.4&&projBox(0).minY>=-1e-6),
     /* 與舊扁舟 2.617、俯視 0.9697 的互斥關係仍由 v9.13 讀數層照列 */
     noBoat=(BF.pixel.boat_ratio===2.617&&BF.pixel.top_aspect===0.9697);
 return {V:V,ringOK:ringOK,anchored:anchored,seated:seated,ratio13:ratio13,
         separated:separated,noBoat:noBoat,base:baseGeomOK(),
         ok:(M.version===undefined&&ringOK&&anchored&&seated&&ratio13&&
             separated&&noBoat&&baseGeomOK()&&GEO.selfCertified===false)};}
"""

A_ADD = r"""
  /* ══ v9.14 八方托碟落網格：6 條新增判據 ══ */
  var TB=GEO.trayBafang,TA6=trayBafangAudit();
  ok('【托碟八方①】唯一縮放自由度由 1.30 寬比與 r_max 實算',
     TA6.anchored&&Math.abs(TB.axial_half-1.30)<1e-9&&
     TB.ring_n===48&&TB.part===7&&
     TB.formula.indexOf('min(')>=0&&
     TB.sources[0].indexOf('GEO.bafang')>=0,
     'k='+TB.k.toFixed(6)+' = 1.30 / 0.96（軸向半寬口徑）· r_max='+TB.rmax.toFixed(6)+
     ' · A/B 同步 '+TB.Aeff.toFixed(4)+'/'+TB.Beff.toFixed(4)+
     ' · 厚 '+TB.thick.toFixed(6)+' · 48 點解析外環');
  ok('【托碟八方②】原網格逐值未動（FNV 位模式），新部件只在尾端',
     TA6.base&&vbHash(GEO.baseVerts)==='__HASH__'&&
     GEO.verts===8746&&GEO.faces===16944&&GEO.lines===2276&&
     GEO.parts['7']===194,
     '原 8552 v hash '+vbHash(GEO.baseVerts)+' 不變 · '+
     '新增 194 v / 192 面 / 104 抽稀線，part tag 全 7 · '+
     '舊斷言由「核計數」遷移為「逐值核」，不放寬');
  ok('【托碟八方③】八方外環與厚度的 MESH 實算（不讀宣告值）',
     TA6.ringOK&&Math.abs(TA6.V.topAspect-1)<1e-6&&
     Math.abs(TA6.V.top.w/2-1.30)<1e-4&&
     Math.abs(TA6.V.front.h-TB.thick)<1e-4,
     'part7 '+TA6.V.n+' 頂點 · 俯視幅比 '+TA6.V.topAspect.toFixed(4)+
     ' · bbox 半寬 '+(TA6.V.top.w/2).toFixed(4)+' · 厚 '+TA6.V.front.h.toFixed(6));
  ok('【托碟八方④】承托關係與防共面 ε 實算',
     TA6.seated&&TA6.ratio13&&
     Math.abs((TA6.V.top.w/2)/GEO.half-1.30)<1e-4&&
     TA6.V.ytop===-0.002&&TA6.V.ybot<0,
     '頂面 y='+TA6.V.ytop+' 接殼底（防共面 ε 0.002）· 底面 y='+
     TA6.V.ybot.toFixed(6)+' · 托碟/壺身 1.30');
  ok('【托碟八方⑤】口徑分欄：壺體三視仍取原 8552 頂點',
     TA6.separated&&triViews().front.w<2.4&&projBox(0).minY>=-1e-6&&
     triViews.toString().indexOf('i<GEO.baseVerts')>=0&&
     projBox.toString().indexOf('i<GEO.baseVerts')>=0&&
     TA6.noBoat,
     '三套原稿讀數都是壺體三視；托碟另由 trayBafangViews() 實算 · '+
     '整器投影 '+triViews().front.w.toFixed(4)+'u 未混入 2.60u 托碟');
  ok('【托碟八方⑥】落地 ≠ 滿意 ≠ 突破，最小推定照列',
     TA6.ok&&GEO.selfCertified===false&&TB.selfCertified===false&&
     TB.minimal.length===3&&TB.verdict.indexOf('不算滿意')>=0&&
     TB.sources.length===3&&
     !/ok\([^,]+,\s*true(?:[,)]|&&)/.test(audit.toString()),
     '等截面直紋側壁／防共面 ε／抽稀豎線三項最小推定如實照列 · '+
     'Q5 恆紅、閘門 9999 仍 closed · 三份資料不引原句、不排詩字');
"""

J_ADD = r"""
 /* ══ v9.14 托碟落地自審 ㊴–㊶（O/C/V/A/R 實文） ══ */
 S('㊴ 第一次動幾何前是否先量了尺子','此前 46 版皆「幾何一個頂點未改」；本輪用戶第 37 句「可以，托碟」授權落地',
   '法則 4：先立 R1 逐值 FNV／R2 口徑分欄／R3 尾端追加與 part 互鎖，再落頂點',
   "TA7.base&&vbHash(GEO.baseVerts)==='__HASH__'&&TB5.part===7&&GEO.parts['7']===194",
   'baseGeomOK()／vbHash() 實算；舊「核計數」斷言整體遷移為「逐值核」，標已過時不刪',
   '原 8552 頂點 Float32 位模式 hash 不變 ⇒ 舊網格逐值未動，比舊斷言更嚴');
 S('㊵ 八方口徑是否真的落成 MESH 而非只留讀數','v9.13 八方解析式 A=0.96/B=1.68 厚 0.26；docs/05 托碟/壺身 468/360=1.30',
   '唯一縮放 k=1.30/r_max；A/B/厚同乘 k，不另造自由度、不臆造收窄係數',
   "TA7.anchored&&TA7.ringOK&&TA7.seated&&TA7.ratio13&&TB5.ring_n===48",
   'trayBafangViews() 從 part7 頂點實算三視 bbox；trayBafangAudit() 回傳判級',
   '新增 194 v／192 面／104 抽稀線；俯視幅比 1.0000、bbox 半寬 1.3000、厚 0.352083');
 S('㊶ 落地後舊判據是否按 S7 遷移而非放寬','triViews／projBox 限定原 8552 頂點；三套原稿讀數皆壺體三視',
   '口徑不混用：托碟另欄；改判據不改閾值、不刪歷史行、不自證滿意',
   "TA7.separated&&TA7.noBoat&&TA7.ok&&GEO.selfCertified===false",
   'S7 第九次遷移同步主倉／本器寫死讀數、8 插件憑證、seal、37 句',
   'Q5 恆紅錨仍唯一紅 · 閘門 9999 仍 closed · 三份資料不引原句、不排詩字');
"""



def falsify(html, HASH):
    """6 真注入（含 BH/BG 口径错重演）+ 诚实绿；每例跑 普通/E/退出 三态"""
    import asyncio
    from playwright.async_api import async_playwright
    cases = [
        ("篡改原網格一個頂點（R1 逐值核）",
         lambda t: t.replace('0.99790,0.00000,0.36428', '0.99791,0.00000,0.36428', 1)),
        ("把一個 part7 tag 改成 6（R3 尾端互鎖）",
         lambda t: t.replace('1.30000,-0.00200,0.00000,0.00000,1.00000,0.00000,7',
                             '1.30000,-0.00200,0.00000,0.00000,1.00000,0.00000,6', 1)),
        ("恆真斷言注入（判據自己壞掉）",
         lambda t: t.replace("TA6.anchored&&Math.abs(TB.axial_half-1.30)<1e-9&&", "true&&")),
        ("口徑混用：triViews 改回全頂點（R2 分欄失效）",
         lambda t: t.replace('for(var i=0;i<GEO.baseVerts;i++){\n  var x=VB[i*7],y=VB[i*7+1],z=VB[i*7+2];\n  put(A,x,y);',
                             'for(var i=0;i<GEO.verts;i++){\n  var x=VB[i*7],y=VB[i*7+1],z=VB[i*7+2];\n  put(A,x,y);')),
        ("模式 BH 重演：縮放基準改回極徑 r_max",
         lambda t: t.replace('"axial_half":1.3', '"axial_half":1.1981900745819731')),
        ("引三份資料原句",
         lambda t: t.replace('<div class="ddot"></div>',
                             '<div class="ddot"></div><div id="leak" style="position:absolute">茶對酒，賦對詩</div>')),
    ]
    res = []

    async def run():
        async with async_playwright() as p:
            b = await p.chromium.launch(headless=True, executable_path='/usr/local/bin/chromium',
                                        args=['--use-gl=angle', '--use-angle=swiftshader',
                                              '--enable-webgl', '--no-sandbox'])
            for name, mod in cases + [('誠實綠放行（正常檔）', lambda t: t)]:
                tmp = os.path.join(tempfile.gettempdir(), '_tb_case.html')
                open(tmp, 'w', encoding='utf-8').write(mod(html))
                pg = await b.new_page(viewport={'width': 1000, 'height': 760})
                await pg.goto('file://' + tmp)
                await pg.wait_for_timeout(700)
                r = await pg.evaluate("""()=>{var out=[];
                  for(var st of [null,true,false]){
                    if(st===true)setDraft(true);if(st===false)setDraft(false);
                    try{audit();metaAudit();}catch(e){return {err:String(e)};}
                    var a=window.__AUDIT__,m=window.__META__;
                    out.push({bad:a.lines.filter(x=>x.indexOf('✗')>=0).length,
                              ok:a.lines.filter(x=>x.indexOf('✓')>=0).length,
                              Jp:m.pass,Jt:m.tot,draft:S.draft});}
                  return {a:out[0],E:out[1],off:out[2],
                    tb:(typeof trayBafangAudit==='function')?trayBafangAudit().ok:null,
                    base:(typeof baseGeomOK==='function')?baseGeomOK():null};}""")
                st = [r.get('a', {}), r.get('E', {}), r.get('off', {})]
                restored = (r.get('err') is None and r.get('off', {}).get('draft') is False)
                blocked = (r.get('err') is None and restored and
                           (max(x.get('bad', 9) for x in st) >= 1 or r.get('a', {}).get('Jp') != 40))
                if name.startswith('誠實'):
                    blocked = (r.get('err') is None and restored and r.get('tb') is True and
                               r.get('base') is True and max(x.get('bad', 9) for x in st) == 0 and
                               r['a']['ok'] == 53 and r['a']['Jp'] == 40 and r['a']['Jt'] == 41)
                res.append(dict(name=name, blocked=bool(blocked),
                                bad=[x.get('bad') for x in st],
                                J=str(r.get('a', {}).get('Jp')) + '/' + str(r.get('a', {}).get('Jt')),
                                err=r.get('err')))
                await pg.close(); os.remove(tmp)
            await b.close()
    asyncio.run(run())
    return res



def main():
    already = ('v9.14 八方托碟' in open(TARGET, encoding='utf-8').read()
               and os.path.exists(BASE))
    s = open(BASE if already else TARGET, encoding='utf-8').read()
    vb, tri, lin, meta = build()

    stV, iV, jV, oldVB = read_arrays(s, 'VB')
    stT, iT, jT, oldTRI = read_arrays(s, 'TRI')
    stL, iL, jL, oldLIN = read_arrays(s, 'LIN')
    assert len(oldVB) == BASE_VERTS * 7, len(oldVB)
    assert len(oldTRI) == BASE_FACES * 3, len(oldTRI)
    assert len(oldLIN) == BASE_LINES * 2, len(oldLIN)
    HASH = fnv_f32(oldVB)
    print('原網格 FNV', HASH, '| k', meta['k'], '| 厚', meta['thick'])

    # ── 1 追加几何（尾端，只增不改） ──
    def fmt(v, dec=5):
        return ('%.' + str(dec) + 'f') % v
    addVB = ','.join(str(int(x)) if (q % 7 == 6) else fmt(x)
                     for q, x in enumerate(vb))
    addTRI = ','.join(str(x) for x in tri)
    addLIN = ','.join(str(x) for x in lin)
    # 从后往前改，避免偏移
    for j, add in sorted([(jV, addVB), (jT, addTRI), (jL, addLIN)], reverse=True):
        s = s[:j] + (',' + add if not s[:j].rstrip().endswith('[') else add) + s[j:]

    # ── 2 更新 GEO 宣告值 ──
    def rep(old, new, cnt=1):
        nonlocal s
        c = s.count(old)
        assert c == cnt, '命中 %d（需 %d）: %s' % (c, cnt, old[:100])
        s = s.replace(old, new, cnt)
    rep('"verts": 8552, "faces": 16752, "lines": 2172, "parts": {"0": 1665, "1": 384, "2": 910, "6": 4224, "3": 568, "4": 801}',
        '"verts": 8746, "faces": 16944, "lines": 2276, "parts": {"0": 1665, "1": 384, "2": 910, "6": 4224, "3": 568, "4": 801, "7": 194}')

    # ── 3 R2 口径分栏：triViews / projBox 只取原网格 ──
    rep(' /* 從 8552 個 MESH 頂點實算三視正交投影 bbox，不讀宣告值 */',
        ' /* 從原 8552 個 MESH 頂點實算三視正交投影 bbox（v9.14 R2 口徑分欄：托碟另欄） */')
    rep(' function put(o,u,v){if(u<o[0])o[0]=u;if(u>o[1])o[1]=u;if(v<o[2])o[2]=v;if(v>o[3])o[3]=v;}\n for(var i=0;i<GEO.verts;i++){\n  var x=VB[i*7],y=VB[i*7+1],z=VB[i*7+2];\n  put(A,x,y);',
        ' function put(o,u,v){if(u<o[0])o[0]=u;if(u>o[1])o[1]=u;if(v<o[2])o[2]=v;if(v>o[3])o[3]=v;}\n for(var i=0;i<GEO.baseVerts;i++){\n  var x=VB[i*7],y=VB[i*7+1],z=VB[i*7+2];\n  put(A,x,y);')
    rep('function projBox(yaw){var mnX=1e9,mxX=-1e9,mnY=1e9,mxY=-1e9,cy=Math.cos(yaw),sy=Math.sin(yaw);\n for(var i=0;i<GEO.verts;i++)',
        'function projBox(yaw){var mnX=1e9,mxX=-1e9,mnY=1e9,mxY=-1e9,cy=Math.cos(yaw),sy=Math.sin(yaw);\n for(var i=0;i<GEO.baseVerts;i++)')

    # ── 4 S7 第九次迁移：旧写死读数 → baseGeomOK()（更强语义，不删旧断言） ──
    n1 = s.count('GEO.verts===8552&&GEO.faces===16752&&GEO.lines===2172')
    n2 = s.count('GEO.verts===8552&&GEO.faces===16752')
    n3 = s.count('GEO.verts===8552')
    s = s.replace('GEO.verts===8552&&GEO.faces===16752&&GEO.lines===2172', 'baseGeomOK()')
    s = s.replace('GEO.verts===8552&&GEO.faces===16752', 'baseGeomOK()')
    s = s.replace('GEO.verts===8552', 'baseGeomOK()')
    print('S7 第九次遷移：舊寫死讀數组合 %d / 双项 %d / 单项 %d' % (n1, n2, n3))
    # 第九次遷移之一：舊「六部件齊備」只核 key 數；改為「原網格逐值未動 ∧ 第 7 部件精確 194」
    old6 = "GEO.verts>2500&&Object.keys(H).length===6"
    assert s.count(old6) == 1
    s = s.replace(old6, "baseGeomOK()&&Object.keys(H).length===7&&H['7']===194")
    print('  ✓ 舊「六部件齊備」→ 逐值核 + part7 精確計數（更強，不刪、不放寬）')
    # 单值常量条件（LIN.length/2===GEO.lines&&GEO.lines===2172 等）
    s = s.replace('GEO.lines===2172', 'GEO.lines===2276')
    s = s.replace('LIN.length/2===GEO.lines&&', 'LIN.length/2===GEO.lines&&')
    # 描述文案（非判据，如实改口径）
    for a, b in [('8552 v / 16752 f / 2172 線', '原 8552 v 逐值未動 · 新增八方托碟 194 v'),
                 ('8552 v／16752 f／2172 線未動', '原 8552 v 逐值未動 · 新增八方托碟 194 v'),
                 ('8552 v／16752 面／2172 抽稀線未動', '原 8552 v 逐值未動 · 新增八方托碟 194 v'),
                 ('8552 v/16752 f/2172 線未動', '原 8552 v 逐值未動 · 新增八方托碟 194 v'),
                 ('8552 v / 16752 f 未動', '原 8552 v 逐值未動'),
                 ('MESH 8552 頂點實算三視投影 bbox', '原 MESH 8552 頂點實算三視投影 bbox'),
                 ('design_landing 四器真實網格含 P4 8552 v', 'design_landing 四器真實網格含本器原 8552 v（v9.14 起 8746 v）'),
                 ('本器 P4 8552 v 在場', '本器原 P4 8552 v 在場（v9.14 起 8746 v）'),
                 ('本器線框 2172 段抽稀表現層', '本器原線框 2172 段抽稀表現層（v9.14 起 2276 段）'),
                 ('GEO.lines===2276&&setDraft', 'GEO.lines===2276&&setDraft')]:
        s = s.replace(a, b)

    # ── 4b 模式 BI：part7 不得沿用「纏繞藤色」分支，給托碟獨立分色口徑 ──
    ncol = s.count("if(vPart>5.5)base=vec3(.42,.36,.30);")
    assert ncol == 2, ncol
    s = s.replace("if(vPart>5.5)base=vec3(.42,.36,.30);",
                  "if(vPart>6.5)base=vec3(.52,.44,.37);  // v9.14 八方托碟（獨立分色，不沿用藤色）\n  else if(vPart>5.5)base=vec3(.42,.36,.30);")
    print('  ✓ 模式 BI：2 處 FS 新增 part7 獨立分色分支')

    # ── 5 注入尺子 / 读数层 / 新判据 ──
    rep('var S={clean:true',
        BF_JS.replace('__META__', json.dumps(meta, ensure_ascii=False, separators=(',', ':')))
              .replace('__HASH__', HASH) + '\nvar S={clean:true')
    i = s.find('function audit(){'); j = s.find('return all;', i); assert j > 0
    s = s[:j] + A_ADD.replace('__HASH__', HASH) + '\n' + s[j:]
    k = ' window.__META__={lines:L,pass:pass,tot:tot};'
    assert s.count(k) == 1
    s = s.replace(k, ' var TB5=GEO.trayBafang,TA7=trayBafangAudit();\n' + J_ADD + '\n' + k, 1)

    out = os.path.join(SRC, 'tray_bafang_preview.html')
    open(out, 'w', encoding='utf-8').write(s)
    js = '\n'.join(re.findall(r'<script[^>]*>(.*?)</script>', s, re.S))
    t = os.path.join(tempfile.gettempdir(), '_tb_check.js')
    open(t, 'w', encoding='utf-8').write(js)
    r = subprocess.run(['node', '--check', t], capture_output=True, text=True)
    assert r.returncode == 0, 'node --check: ' + r.stderr[-800:]

    # ── 6 证伪器：6 真注入 + 诚实绿（普通态 / E 态 / 退出都核） ──
    checks = falsify(s, HASH)
    n_ok = sum(1 for c in checks if c['blocked'])
    print('證偽 %d/%d' % (n_ok, len(checks)))
    for c in checks:
        if not c['blocked']:
            print('  ✗', c['name'], c)

    repd = dict(version=VER, engine='src/tray_bafang.py',
                plugin='八方托碟幾何落地（第一次真的動幾何）',
                base_hash=HASH, geometry=meta,
                S7=dict(migrated='第九次', combo=n1, dual=n2, single=n3,
                        note='舊「核計數」斷言整體遷移為「逐值 FNV 核」，語義更強、不刪、不放寬'),
                counts=dict(verts=8746, faces=16944, lines=2276, part7=194),
                mode_BH='把 v9.13 極徑最大 r_max 當成原稿像素寬度口徑，bbox 半寬只到 1.0416（應 1.30）致 3 條假紅 → 認出 468/360 是 bbox 寬度，縮放基準改取軸向半寬 A=0.96，極徑另欄照列（改尺子不改判據）',
                A='47→53', J='37/38→40/41', geometry_untouched=False,
                falsifier='%d/%d' % (n_ok, len(checks)), checks=checks,
                mode_BJ='新段 part tag 用 5 位小數格式與原網格整數 tag 不一致，證偽注入打不到（尺子壞）→ 格式化對齊整數 tag',
                mode_BI='part7 沿用 FS 的「vPart>5.5 纏繞藤色」分支（口徑混用）→ 兩處 FS 新增 vPart>6.5 獨立托碟分色，纏繞色不改',
                node_check=0, preview=os.path.relpath(out, ROOT))
    json.dump(repd, open(os.path.join(SRC, 'tray_bafang_report.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=2, default=str)
    blob = json.dumps({k: v for k, v in repd.items() if k != 'hash'},
                      sort_keys=True, ensure_ascii=False, default=str).encode()
    repd['hash'] = hashlib.sha256(blob).hexdigest()[:12]
    json.dump(repd, open(os.path.join(SRC, 'tray_bafang_report.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=2, default=str)
    print(json.dumps({k: repd[k] for k in ('version', 'hash', 'S7', 'counts', 'node_check')},
                     ensure_ascii=False, indent=2))
    if '--apply' in sys.argv and n_ok == len(checks):
        if not already:
            os.makedirs(os.path.dirname(BASE), exist_ok=True)
            shutil.copy(TARGET, BASE)
        open(TARGET, 'w', encoding='utf-8').write(s)
        print('APPLIED →', TARGET)
    return 0 if n_ok == len(checks) else 1


if __name__ == '__main__':
    sys.exit(main())
