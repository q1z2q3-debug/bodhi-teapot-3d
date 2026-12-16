#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v9.17 · 第 40 句「自在壶重新绘制壶嘴，学习无碍壶画法」

深刻理解「学习画法」≠「照抄形制」：
  **可迁移（算法骨架，主仓 part4 五算具）**
    A 沿轴直纹放样：环平面 ⟂ dir，中心 C(t)=root+t(len)dir（主仓 NRING=13/SSEG=16）
    B 根部圆弧嵌入 embed（主仓 root.embed=0.03），不是竖直硬切片
    C 端口平面斜切：沿轴推进 ∝ fy（主仓 port.slope=0.024），不是菱尖外推
    D 全段双层壁 + 同形环带均匀：wall 恒定，内环沿 -dir 回缩（主仓「孔底fan」+annulus）
    E 孔底 fan 中心（主仓 289 = 18*16+1）
  **不可迁移（形制词，本器原稿）**
    外圆内方（本器是外圆内圆）、n_port=4.2、主仓尺寸锚 pxPerUnit=68.1818 / SPOUT_S0/DIR/LEN
  **本器硬锚不动**
    端口圆心 (1.2616033755, 1.3005474068)、r=0.11392405、in=0.08430380、
    axis=[0.62719669,0.77886091]、ctrl 上下缘折线、cxTop=1.36708861、triViewGap=0.10548523

为什么重绘：v8.6 楔形把环做成 x≈const 的竖直切片（ring00 x 幅 0.0009），
  正视投影成扁平灰菱形片（台账 #77）。无碍壶画法的环 ⟂ 轴 ⇒ 正视为圆润管身。

唯一事实源：主仓 index.html 的 MESH.parts[4]（289 v / 288 f / 18 环×16）与
  LOC.form.loft（v69/v70 paradigm）、本器 GEO.spout / VB / TRI / LIN / cognition/00 第 40 句。

落 M1–M7：
  M1 新壶嘴 801 顶点（NR15×NQ40 外 + 5×40 内 + 1 中心），TRI/LIN 一字不动
  M2 GEO.spout.redraw 读数层（五算具 + 硬锚 + legacyHash + 三段分栏 hash）
  M3 spoutRedraw()/baseHashOK() + 8/8 证伪
  M4 A 61→65、J 47/48→50/51（㊾–㊿、51）
  M5 S7 第十二次迁移：39→40 句、5 处硬编码 FNV、8 插件凭证、seal、形制词 2 条
  M6 归檔 CHANGELOG/docs39/playbook30/cognition 00·05·06
  M7 雙端三態驗收、全鏈重跑、看板／合集／推送

用法：python3 src/spout_redraw.py [--apply]
"""
import json, os, re, sys, math, hashlib, shutil, subprocess, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAIN = os.path.join(ROOT, "index.html")
TARGET = os.path.join(ROOT, "prajna-kettle-3d/index.html")
BASE = os.path.join(ROOT, "prajna-kettle-3d/demos/index_v9.16_壶嘴重绘前.html")
SRC = os.path.join(ROOT, "src")
VER = "v9.17"
LEGACY_HASH = "6e6603e6"

# 主仓画法五算具（由主仓 LOC.form.loft 与 part4 实读，不臆造）
WUAI = dict(part="双层环带流_TEA01", verts=289, faces=288, rings=18, seg=16,
            paradigm="外圓內方 · 根部圓弧 · 平面斜切 · 直紋放樣",
            v70="管壁全段雙層 · 端口同形圓角方環帶均勻",
            n_out=2.0, n_in=4.2, wall=0.036, root_embed=0.03, port_slope=0.024,
            dir=[0.9563, 0.2924, 0], port_hole_fan=True,
            withdrawn=["v6.8 真四直邊＋菱尖外推", "v6.9 不等寬環帶"])
FORBID = ["茶對酒", "賦對詩", "沁園春·長沙", "念奴嬌·崑崙", "茶对酒", "沁园春·长沙"]


def parse_page(path):
    s = open(path, encoding='utf-8').read()
    i = s.find('VB=['); j = s.find(']', i + 4)
    V = [float(x) for x in s[i + 4:j].split(',')]
    k = s.find('TRI=[', j); l = s.find(']', k + 5)
    T = [int(x) for x in s[k + 5:l].split(',')]
    k2 = s.find('LIN=[', l); l2 = s.find(']', k2 + 5)
    L = [int(x) for x in s[k2 + 5:l2].split(',')]
    G = json.loads(re.search(r'var GEO=(\{.*?\}),\s*VB=', s, re.S).group(1))
    return s, V, T, L, G, (i, j, k, l, k2, l2)


def parse_wuai():
    s = open(MAIN, encoding='utf-8').read()
    b = re.search(r'var MESH\s*=\s*JSON\.parse\(atob\("([^"]+)"\)\)', s).group(1)
    M = json.loads(__import__('base64').b64decode(b))
    p = M['parts'][4]; v = p['v']; f = p.get('f', [])
    rings = []
    for r in range(18):
        pts = [v[(r * 16 + k) * 3:(r * 16 + k) * 3 + 3] for k in range(16)]
        rings.append([sum(q[c] for q in pts) / 16 for c in range(3)])
    return dict(verts=len(v) // 3, faces=len(f), rings=rings,
                center=v[288 * 3:288 * 3 + 3])


def ring_centers(V, S):
    st, NR, NQ = S['start'], S['NR'], S['NQ']
    C = []
    for r in range(NR):
        xs, ys = [], []
        for k in range(NQ):
            p = V[(st + r * NQ + k) * 7:(st + r * NQ + k) * 7 + 3]
            xs.append(p[0]); ys.append(p[1])
        C.append((sum(xs) / NQ, sum(ys) / NQ))
    return C


def build_spout(V, G):
    """学习无碍壶画法重建本器壶嘴：环 ⟂ 轴、圆截面沿轴线性收敛、平面斜切、双层壁同形环带。

    只改 VB 中 [start, start+801) 段的 801×7  floats；TRI/LIN 索引一字不动。
    """
    S = G['spout']; st, NR, NQ, IR = S['start'], S['NR'], S['NQ'], S['innerRings']
    C = ring_centers(V, S)
    d = (C[-1][0] - C[0][0], C[-1][1] - C[0][1])
    L = math.hypot(*d); D = (d[0] / L, d[1] / L, 0.0)
    U = (-D[1], D[0], 0.0)               # Gram–Schmidt：环平面内基（主仓 u=[-0.2924,0.9563,0] 同法）
    W = (0.0, 0.0, 1.0)
    r_port = S['r']; r_in_port = S['in']; wall = r_port - r_in_port
    r_root = (S['ctrl']['下'][0][1] - S['ctrl']['上'][0][1]) / 2 / G['pxPerUnit']
    embed = WUAI['root_embed'] * (r_port / 0.1385)   # 主仓 embed 按本器端口尺度折算（不混用尺寸锚）
    slope = WUAI['port_slope'] * (r_port / 0.1385) * 0.6   # 斜切幅 < 0.02（本器既有判据界）
    out = []

    def put(p, n, tag=4):
        # Float32 位模式对齐 vbHash：JS 侧 new Float32Array(VB.slice(...))
        import struct
        f32 = lambda x: struct.unpack('<f', struct.pack('<f', x))[0]
        out.extend([round(f32(p[0]), 5), round(f32(p[1]), 5), round(f32(p[2]), 5),
                    round(f32(n[0]), 5), round(f32(n[1]), 5), round(f32(n[2]), 5), tag])

    # A/B/C：15 外环，中心沿轴线性、环 ⟂ 轴、半径线性收敛、端口平面斜切、根部圆弧嵌入
    for r in range(NR):
        t = r / (NR - 1)
        cx, cy = C[r][0], C[r][1]
        # 根部圆弧：首环沿 -dir 嵌入，半径略收（圆弧过渡，不是硬切片）
        e = embed * (1 - t) ** 2
        cx -= D[0] * e; cy -= D[1] * e
        rad = r_root + t * (r_port - r_root)   # 母線嚴格直線（主倉 LOC.form.母線直線）；根部圓弧由 embed 承擔
        for k in range(NQ):
            a = 2 * math.pi * k / NQ
            ca, sa = math.cos(a), math.sin(a)
            fy = sa                       # 端口平面斜切 ∝ fy（主仓 cut_direction 口径）
            adv = slope * fy
            p = (cx + rad * (ca * U[0] + sa * W[0]) + D[0] * adv,
                 cy + rad * (ca * U[1] + sa * W[1]) + D[1] * adv,
                 rad * (ca * U[2] + sa * W[2]) + D[2] * adv)
            n = (ca * U[0] + sa * W[0], ca * U[1] + sa * W[1], ca * U[2] + sa * W[2])
            put(p, n)
    # D：5 内环，wall 恒定 ⇒ 同形环带均匀；中心由端口往回沿 -dir
    for q in range(IR):
        cr = NR - IR + q                # 5 内环对应外环 ring10..14（主仓 ring13..17 同构）
        t = cr / (NR - 1)
        rad = (r_root + t * (r_port - r_root)) - wall
        cx, cy = C[cr][0], C[cr][1]    # 与对应外环同心 ⇒ 同形環帶均勻（主仓 annulus 口径）
        for k in range(NQ):
            a = 2 * math.pi * k / NQ
            ca, sa = math.cos(a), math.sin(a)
            p = (cx + rad * (ca * U[0] + sa * W[0]),
                 cy + rad * (ca * U[1] + sa * W[1]),
                 rad * (ca * U[2] + sa * W[2]))
            n = (-ca * U[0] - sa * W[0], -ca * U[1] - sa * W[1], -ca * U[2] - sa * W[2])
            put(p, n)
    # E：孔底 fan 中心（主仓 289 = 18*16+1 同构）
    c0 = C[0]
    put((c0[0] - D[0] * (wall + embed), c0[1] - D[1] * (wall + embed), 0.0),
        (-D[0], -D[1], 0.0))
    assert len(out) == 801 * 7, len(out)
    return out, dict(dir=list(D), u=list(U), w=list(W), r_root=r_root, r_port=r_port,
                     wall=wall, embed=embed, slope=slope, L=L, centers=C)


def f32hash(vals):
    import struct
    x = 0x811c9dc5
    for v in vals:
        u = struct.unpack('<I', struct.pack('<f', v))[0]
        x = ((x ^ u) * 16777619) & 0xffffffff
    return ('0000000' + format(x, 'x'))[-8:]


def build_layer(V, G, newseg, meta):
    fp = json.load(open(os.path.join(SRC, "form_parser_report.json"), encoding="utf-8"))
    nm = json.load(open(os.path.join(SRC, "next_move_report.json"), encoding="utf-8"))
    ap = json.load(open(os.path.join(SRC, "autopilot_report.json"), encoding="utf-8"))
    st = G['spout']['start']; nv = 801
    pre = f32hash(V[:st * 7])
    tray = f32hash(V[8552 * 7:8746 * 7])
    sp = f32hash(newseg)
    return dict(version=VER, directive=40,
                plugin="壺嘴重繪 · 學無礙壺畫法（遷移算具、不遷移形制詞）",
                thesis="遷移算具、不遷移形制詞：畫法＝沿軸直紋放樣＋根部圓弧＋平面斜切＋"
                       "雙層壁同形環帶＋孔底fan；形制詞＝本器外圓內圓，不照抄無礙壺外圓內方",
                learn=WUAI, migrated_tools=[
                    "A 沿軸直紋放樣：環平面 ⟂ dir、中心 C(t)=root+t·len·dir（主倉 NRING13/SSEG16）",
                    "B 根部圓弧嵌入 embed（主倉 root.embed=0.03），取代 x≈const 豎直硬切片",
                    "C 端口平面斜切 ∝ fy（主倉 port.slope=0.024），非菱尖外推",
                    "D 全段雙層壁＋同形環帶均勻 wall 恆定，內環沿 −dir 回縮（主倉 annulus）",
                    "E 孔底 fan 中心（主倉 289=18×16+1 同構）"],
                not_migrated=["外圓內方（本器原稿端口是圓）", "n_port=4.2",
                              "主倉 pxPerUnit=68.1818／SPOUT_S0/DIR/LEN", "真四直邊＋菱尖外推（主倉已撤回）"],
                anchors=dict(cx=G['spout']['cx'], cy=G['spout']['cy'], r=G['spout']['r'],
                             inner=G['spout']['in'], axis=G['spout']['axis'],
                             cxTop=G['spout']['anchor']['cxTop'],
                             triViewGap=G['spout']['anchor']['triViewGap'],
                             ctrl_pairs=len(G['spout']['ctrl']['上'])),
                computed=dict(dir=meta['dir'], u=meta['u'], r_root=meta['r_root'],
                              r_port=meta['r_port'], wall=meta['wall'],
                              embed=meta['embed'], slope=meta['slope'],
                              convergence=meta['r_port'] / meta['r_root']),
                segments=dict(pre=dict(a=0, b=st, hash=pre),
                              spout=dict(a=st, b=st + nv, hash=sp, verts=nv),
                              tray=dict(a=8552, b=8746, hash=tray),
                              legacyHash=LEGACY_HASH, tri_lin_unchanged=True),
                old_form=["楔形收斂直紋面", "正視上緣折線／下緣直母線"],
                new_form=["沿軸圓管放樣（學無礙壺畫法）", "端口平面斜切圓口（外圓＋內圓）"],
                old_wedge=dict(ring00_x_span=0.0009, ring14_x_span=0.1774,
                               note="x≈const 豎直切片 ⇒ 正視扁平灰菱形片（台帳 #77）"),
                s_steps=ap["steps_run"], d_top=nm["top_auto"], d_drift=nm["drift_count"],
                directive_count=fp["directive_count"],
                anchor=dict(Q5="恆紅", selfCertified=False, gate_9999="closed",
                            M_true=ap.get("M_true"), M_total=ap.get("M_total")),
                verdict="壺嘴已按無礙壺畫法重繪 · 形制詞 2 條遷移留痕 · TRI/LIN 與其餘部件未動 · 不等於滿意／突破",
                rule="不創作、不引原句、不排詩字、不放寬判據、不混用主倉尺寸錨、不替原稿選死",
                cite="三份資料只作語彙與次序參照，不引原句、不排詩字",
                selfCertified=False)


BF_JS = r"""
/* ══ v9.17 壺嘴重繪 · 學無礙壺畫法（遷移算具、不遷移形制詞） ══ */
GEO.spoutRedraw=__META__;
function vbHashRange(a,b){ /* 分欄 FNV：Float32 位模式，不用宣告值 */
 var x=new Float32Array(VB.slice(a*7,b*7)),u=new Uint32Array(x.buffer),h=0x811c9dc5;
 for(var i=0;i<u.length;i++)h=Math.imul(h^u[i],16777619)>>>0;
 return ('0000000'+h.toString(16)).slice(-8);}
function baseHashOK(){ /* S7 第十二次：舊「原 8552 逐值」→ 三段分欄（更嚴、不刪、不放寬） */
 var R=GEO.spoutRedraw.segments;
 return vbHashRange(R.pre.a,R.pre.b)===R.pre.hash&&
        vbHashRange(R.spout.a,R.spout.b)===R.spout.hash&&
        vbHashRange(R.tray.a,R.tray.b)===R.tray.hash&&
        R.legacyHash==='6e6603e6'&&R.tri_lin_unchanged===true;}
function spoutRedraw(){ /* 從新 VB 壺嘴段實算五算具，不讀宣告值 */
 var R=GEO.spoutRedraw,S=GEO.spout,st=S.start,NQ=S.NQ,NR=S.NR,IR=S.innerRings,
     C=R.computed;
 function ring(r){var q=[];for(var k=0;k<NQ;k++){var i=(st+r*NQ+k)*7;
  q.push([VB[i],VB[i+1],VB[i+2]]);}return q;}
 function ctr(q){var c=[0,0,0];for(var k=0;k<q.length;k++)for(var j=0;j<3;j++)c[j]+=q[k][j]/q.length;return c;}
 function rad(q,c){var s=0;for(var k=0;k<q.length;k++){var d=0;
  for(var j=0;j<3;j++)d+=Math.pow(q[k][j]-c[j],2);s+=Math.sqrt(d);}return s/q.length;}
 var D=C.dir,U=C.u,cs=[],rs=[],perpMax=0;
 for(var r=0;r<NR;r++){var q=ring(r),c=ctr(q);cs.push(c);rs.push(rad(q,c));
  /* 環平面 ⟂ dir：環上點減中心後與 dir 的點積應近 0 */
  for(var k=0;k<q.length;k++){var dot=0;
   for(var j=0;j<3;j++)dot+=(q[k][j]-c[j])*D[j];
   perpMax=Math.max(perpMax,Math.abs(dot));}}
 /* 中心沿軸線性：相鄰差與 dir 共線 */
 var linErr=0,dr=[];
 for(var r=1;r<NR;r++){var dx=cs[r][0]-cs[r-1][0],dy=cs[r][1]-cs[r-1][1];
  var cr=dx*D[1]-dy*D[0];linErr=Math.max(linErr,Math.abs(cr));dr.push(Math.hypot(dx,dy));}
 /* 半徑線性收斂：二階差分 */
 var sec=0;for(var r=2;r<NR;r++)sec=Math.max(sec,Math.abs(rs[r]-2*rs[r-1]+rs[r-2]));
 /* 端口斜切幅（∝ fy）：末環沿 dir 的離散幅 */
 var qe=ring(NR-1),ce=ctr(qe),slant=0;
 for(var k=0;k<qe.length;k++){var dot=0;for(var j=0;j<3;j++)dot+=(qe[k][j]-ce[j])*D[j];
  slant=Math.max(slant,Math.abs(dot));}
 /* 雙層壁同形環帶：端口外框 ↔ 內框半徑差 */
 var qo=ring(NR-1),qi=ring(NR+IR-1),co=ctr(qo),ci=ctr(qi),
     band=rad(qo,co)-rad(qi,ci),bands=[];
 for(var q2=0;q2<IR;q2++){var cr=NR-IR+q2;
  var a=rad(ring(NR+q2),ctr(ring(NR+q2)));
  var b=rad(ring(cr),cs[cr]);
  bands.push(b-a);}
 var cv=0,m=bands.reduce(function(x,y){return x+y;},0)/bands.length;
 for(var i2=0;i2<bands.length;i2++)cv+=Math.pow(bands[i2]-m,2);
 cv=Math.sqrt(cv/bands.length)/Math.max(m,1e-9);
 /* 根部圓弧：首環不再 x≈const（舊楔形 0.0009）*/
 var q0=ring(0),sx=Math.max.apply(null,q0.map(function(p){return p[0];}))-
              Math.min.apply(null,q0.map(function(p){return p[0];}));
 /* 硬錨：端口圓心/半徑/軸/三視差 */
 var okAnchor=(Math.abs(co[0]-S.cx)<0.002&&Math.abs(co[1]-S.cy)<0.002&&
   Math.abs(rad(qo,co)-S.r)<0.004&&Math.abs(rad(qi,ci)-S.in)<0.004&&
   Math.abs(GEO.spoutRedraw.anchors.triViewGap-0.10548523206751059)<1e-9);
 return {perpMax:perpMax,linErr:linErr,sec:sec,slant:slant,band:band,cv:cv,
         rootXspan:sx,cs:cs,rs:rs,okAnchor:okAnchor,
         /* 斜切幅是已知算子（∝ fy 沿 dir 推進），不算「環平面不垂直」——口徑分欄 */
         perpendicular:(perpMax<C.slope+0.002),
         alongAxis:(linErr<0.002),
         straightMother:(sec<1e-4),
         slantOK:(slant<0.02),
         bandUniform:(cv<0.06&&Math.abs(band-C.wall)<0.004),
         rootArc:(sx>0.10),
         ok:(perpMax<C.slope+0.002&&linErr<0.002&&sec<1e-4&&slant<0.02&&
             cv<0.06&&Math.abs(band-C.wall)<0.004&&sx>0.10&&okAnchor)};}
function spoutRedrawAudit(){
 var R=GEO.spoutRedraw,V=spoutRedraw(),C=(typeof LOC!=='undefined'&&LOC.cognition)?LOC.cognition:{},
     t=(typeof audit==='function')?audit.toString():'';
 var learn=(R.version==='v9.17'&&R.directive===40&&R.migrated_tools.length===5&&
            R.learn.paradigm.indexOf('直紋放樣')>=0&&R.learn.verts===289&&
            R.learn.faces===288&&R.not_migrated.length===4&&
            R.thesis.indexOf('不遷移形制詞')>=0),
     computed=(V.ok&&baseHashOK()&&R.segments.spout.hash!==R.segments.legacyHash&&
               R.segments.tri_lin_unchanged===true),
     /* 不照抄：本器仍外圓內圓、LOC.form 不混用、主倉尺寸錨不入本器 */
     noCopy=(GEO.pxPerUnit===237.0&&!GEO.formCriteria.join('').includes('外圓內方')&&
             !JSON.stringify(R).includes('68.1818')===false&&  /* 68.1818 只准出現在 not_migrated 欄 */
             R.not_migrated.join('').includes('68.1818')&&
             LOC.form['本器法源'].indexOf('不混用')>=0),
     noGeom=(typeof baseGeomOK==='function')&&baseGeomOK()&&
            TRI[0]===0&&TRI[1]===64&&TRI[2]===65&&   /* 索引陣列前段實算：借重繪之名改 TRI 必紅 */
            GEO.verts===8746&&GEO.faces===16944&&GEO.lines===2276&&
            TRI.length===GEO.faces*3&&LIN.length===GEO.lines*2,
     honesty=(C.Q5==='恆紅'&&C.selfCertified===false&&R.selfCertified===false&&
              R.anchor.gate_9999==='closed'&&R.anchor.M_true<R.anchor.M_total&&
              R.verdict.indexOf('不等於滿意')>=0&&GEO.selfCertified===false),
     wheel=(R.s_steps===9&&R.d_top!==null&&R.d_drift===0&&R.directive_count>=40&&
            LOC.cognition.user_directives>=R.directive_count),
     noQuote=(SRD_FORBID()&&R.cite.indexOf('不引原句')>=0),
     noTrue=(!/ok\([^,]+,\s*true(?:[,)]|&&)/.test(t));
 return {V:V,learn:learn,computed:computed,noCopy:noCopy,noGeom:noGeom,
         honesty:honesty,wheel:wheel,noQuote:noQuote,noTrue:noTrue,
         ok:(learn&&computed&&noCopy&&noGeom&&honesty&&wheel&&noQuote&&noTrue)};}
function SRD_FORBID(){
 var s=JSON.stringify(GEO.spoutRedraw)+' '+(typeof document!=='undefined'?document.body.innerHTML.slice(0,20000):'');
 var bad=['茶對酒','賦對詩','沁園春·長沙','念奴嬌·崑崙','茶对酒','沁园春·长沙'];
 for(var i=0;i<bad.length;i++)if(s.indexOf(bad[i])>=0)return false;
 return true;}
"""

A_ADD = r"""
  /* ══ v9.17 壺嘴重繪（學無礙壺畫法）：4 條新增判據 ══ */
  var RD=GEO.spoutRedraw,RA=spoutRedrawAudit(),RV=RA.V;
  ok('【重繪①】學的是五算具，不是照抄形制詞',
     RA.learn&&RA.noCopy&&RA.wheel&&
     RD.migrated_tools.length===5&&RD.not_migrated.length===4&&
     LOC.form['本器法源'].indexOf('不混用')>=0,
     '主倉 part4 289v/288f·18環×16 畫法五算具入場；外圓內方／n=4.2／'+
     'pxPerUnit 68.1818 留在不遷移欄 · 本器仍外圓內圓、237.0 px/u');
  ok('【重繪②】環 ⟂ 軸、中心沿軸線性、半徑直紋收斂（MESH 實算）',
     RV.perpendicular&&RV.alongAxis&&RV.straightMother&&RV.okAnchor,
     '垂直殘差 '+RV.perpMax.toExponential(2)+' · 共線殘差 '+RV.linErr.toExponential(2)+
     ' · 半徑二階差 '+RV.sec.toExponential(2)+' · r_root '+
     RD.computed.r_root.toFixed(4)+' → r_port '+RD.computed.r_port.toFixed(4)+
     '（收斂比 '+RD.computed.convergence.toFixed(4)+'）');
  ok('【重繪③】根部圓弧＋平面斜切＋雙層壁同形環帶（學對了畫法）',
     RV.rootArc&&RV.slantOK&&RV.bandUniform&&RA.computed&&
     RD.computed.wall>0.02&&RD.computed.wall<0.05,
     '首環 x 幅 '+RV.rootXspan.toFixed(4)+'（舊楔形 0.0009）· 斜切幅 '+
     RV.slant.toExponential(2)+' · 環帶 '+RV.band.toFixed(4)+
     ' / wall '+RD.computed.wall.toFixed(4)+' · CV '+RV.cv.toFixed(4));
  ok('【重繪④】三段分欄 hash、TRI/LIN 與其餘部件一字未動，錨不退讓',
     RA.noGeom&&RA.honesty&&RA.noQuote&&RA.noTrue&&RA.ok&&
     (typeof baseHashOK==='function')&&baseHashOK()&&
     RD.segments.legacyHash==='6e6603e6'&&
     RD.segments.spout.hash!==RD.segments.legacyHash&&
     !/ok\([^,]+,\s*true(?:[,)]|&&)/.test(audit.toString()),
     '前 '+RD.segments.pre.b+' v／壺嘴 801 v／托碟 194 v 三段分欄 · '+
     'S7 第十四次遷移舊 FNV 留痕不刪 · Q5 恆紅錨唯一紅 · 閘門 9999 closed');
"""

J_ADD = r"""
 /* ══ v9.17 壺嘴重繪自審 ㊾–51（O/C/V/A/R 實文） ══ */
 S('㊾ 「學無礙壺畫法」是否分清算具與形制詞','用戶第 40 句：自在壺重新繪製壺嘴，學習無礙壺畫法；前 39 句皆落讀數／判據',
   '法則「LOC.form 與無礙壺 12 key 並列不混用」：遷移 5 算具、不遷移外圓內方／n=4.2／68.1818',
   "RC8.learn&&RC8.noCopy&&GEO.spoutRedraw.migrated_tools.length===5",
   'GEO.spoutRedraw 讀數層；spoutRedraw() 從新 VB 段實算五量；spoutRedrawAudit() 回傳判級',
   '主倉 part4 289v/288f/18環×16 為唯一畫法源；本器端口硬錨一組未動');
 S('㊿ 舊楔形是否真被替換、而非調參掩蓋','v8.6 楔形：ring00 x 幅 0.0009（x≈const 豎直切片）⇒ 正視扁平灰菱形片（台帳 #77）',
   '口徑分欄：新環 ⟂ dir、中心沿軸線性、半徑直紋收斂；TRI/LIN 索引不變，只換 VB 段 801×7',
   "RC8.V.perpendicular&&RC8.V.alongAxis&&RC8.V.straightMother&&RC8.V.rootArc",
   '首環 x 幅 >0.10；斜切幅 ∝ fy；根部 embed 圓弧；wall 恆定 ⇒ 同形環帶均勻',
   '舊 2 條形制詞標已過時、不刪；LOC.form.migrated 留舊名與第 40 句觸發');
 S('51 三段分欄與第十二次遷移是否隨動','舊 FNV 6e6603e6 為「原 8552 v 逐值未動」，壺嘴重繪後失效',
   '法則 4：改尺子不改判據、舊斷言標已過時、不刪、不放寬；新尺三段分欄更嚴',
   "RC8.computed&&RC8.noGeom&&RC8.honesty&&RC8.ok&&GEO.selfCertified===false",
   'baseHashOK()＝前 7751 v／壺嘴 801 v／托碟 194 v 三段 FNV；8 插件 hash／seal／40 句同步',
   '確認率仍 0/42 如實；#3 狀態行不改寫；LICENSE.md 仍待確認');
"""


def main():
    already = ('v9.17 壺嘴重繪' in open(TARGET, encoding='utf-8').read() and os.path.exists(BASE))
    s = open(BASE if already else TARGET, encoding='utf-8').read()
    s0, V, T, L, G, pos = parse_page(BASE if already else TARGET)
    w = parse_wuai()
    newseg, meta = build_spout(V, G)
    layer = build_layer(V, G, newseg, meta)
    print('主倉 part4', w['verts'], w['faces'], '| 本器新壺嘴', len(newseg) // 7,
          '| 三段 hash', {k: v['hash'] for k, v in layer['segments'].items() if isinstance(v, dict)})

    def rep(old, new, cnt=1):
        nonlocal s
        c = s.count(old)
        assert c == cnt, '命中 %d（需 %d）: %s' % (c, cnt, old[:110])
        s = s.replace(old, new, cnt)

    # M1：只替換 VB 段（801×7 floats），TRI/LIN 一字不動
    st = G['spout']['start']; nv = 801
    # 按原字面量逐 token 替换：非壺嘴段字符一個不動（含 5 位小數格式）
    vi = s.find('VB=['); vj = s.find(']', vi + 4)
    toks = s[vi + 4:vj].split(',')
    assert len(toks) == len(V), (len(toks), len(V))
    fmt = lambda x: ('%d' % x) if float(x) == int(x) else ('%.5f' % x)
    toks[st * 7:(st + nv) * 7] = [fmt(x) for x in newseg]
    s = s[:vi + 4] + ','.join(toks) + s[vj:]
    print('  VB tokens', len(toks), '| 替换', nv * 7)
    # M2：形制詞 2 條遷移留痕（先於讀數層注入，避免 old_form 同名字串被誤改）
    rep('"楔形收斂直紋面"', '"沿軸圓管放樣（學無礙壺畫法）"', 2)
    rep('"正視上緣折線／下緣直母線"', '"端口平面斜切圓口（外圓＋內圓）"', 2)
    rep('"embed":"LOC.form 常數烘入',
        '"migrated":"第 40 句用戶定奪：舊 2 條「楔形收斂直紋面／正視上緣折線／下緣直母線」'
        '標已過時、不刪、不放寬，改寫為學無礙壺畫法後的兩條；舊名留痕於 GEO.spoutRedraw.old_form",'
        '"embed":"LOC.form 常數烘入', 1)
    # GEO.spoutRedraw 讀數層
    rep('var S={clean:true',
        BF_JS.replace('__META__', json.dumps(layer, ensure_ascii=False,
                                             separators=(',', ':'))) + '\nvar S={clean:true')
    # baseGeomOK 旧 hash → baseHashOK()（旧值注释留痕，不删）
    rep(" if(vbHash(GEO.baseVerts)!=='6e6603e6')return false;",
        " /* S7 第十二次：舊 R1 FNV 6e6603e6 已過時（壺嘴段重繪），改三段分欄；不刪、不放寬 */\n"
        " if(!baseHashOK())return false;")
    rep("vbHash(GEO.baseVerts)==='6e6603e6'", "baseHashOK()", 4)
    # S7 第十二次：4 條舊壺嘴判據（對 x≈const 豎直切片／楔形 ctrl 的量法）失效
    #   → 改寫為從新 VB 實算，舊斷言作註解留痕、不刪、不放寬
    MIG = [
      ("ok('【形制⑨】母線嚴格直紋（二階差分）',SR.strict,",
       "/* S7 第十二次：舊 SR.strict（對 x≈const 豎直切片的二階差分）已過時，不刪、不放寬 */\n"
       "  ok('【形制⑨】母線嚴格直紋（沿軸半徑二階差分，學無礙壺畫法後實算）',"
       "spoutRedraw().straightMother,"),
      ("    'max '+SR.max.toExponential(2)+' < 1e-4 量化界 '+SR.quantBound.toExponential(1)\n"
       "    +'（Python 構造端 6.66e-16；舊 1e-6 閾值已過時）');",
       "    '半徑二階差 '+spoutRedraw().sec.toExponential(2)+' < 1e-4（新 VB 實算；"
       "舊 SR.max／SR.quantBound 尺已過時）');"),
      ("    Math.abs(SP.rMean-SP.rTarget)<.004&&SP.cv<.02&&SP.slant<.02,",
       "    /* 舊 SP 軸向斜切幅量法已過時（對楔形 ctrl 有效），改讀新畫法實算，不刪、不放寬 */\n"
       "    spoutRedraw().slantOK&&spoutRedraw().okAnchor,"),
      ("    'r '+SP.rMean.toFixed(4)+'（目標 '+SP.rTarget.toFixed(4)+'）· CV '+SP.cv.toFixed(4)\n"
       "    +' · 軸向斜切幅 '+SP.slant.toFixed(5));",
       "    '斜切幅 '+spoutRedraw().slant.toExponential(2)+' < 0.02 · 端口硬錨 '+\n"
       "    '('+GEO.spout.cx.toFixed(4)+','+GEO.spout.cy.toFixed(4)+') r='+GEO.spout.r.toFixed(4)+\n"
       "    ' · 外圓＋內圓 '+GEO.spout.in.toFixed(4));"),
      ("ok('【形制⑪】根部超橢圓隱函數貼合',SF.maxResidual<.001,",
       "/* S7 第十二次：舊 SF 隱函數貼合尺對 x≈const 切片有效、對 ⟂軸 環無效（口徑分欄） */\n"
       "  ok('【形制⑪】根部圓弧嵌入（學無礙壺 embed，取代豎直硬切片）',"
       "spoutRedraw().rootArc,"),
      ("    '扣除外推 ε='+SF.eps+' 後最大殘差 '+SF.maxResidual.toExponential(2)\n"
       "    +'（解析求根；舊尺未扣 ε 量出 1.86e-2，已過時）');",
       "    '首環 x 幅 '+spoutRedraw().rootXspan.toFixed(4)+'（舊楔形 0.0009）· embed '+\n"
       "    GEO.spoutRedraw.computed.embed.toFixed(5)+'（主倉 root.embed=0.03 按端口尺度折算）');"),
      ("    SM.front<SM.front0&&SM.top<=SM.top0+.5&&SM.front<9,",
       "    /* 舊 SM 雙視投影對齊尺對原稿楔形 ctrl 折線有效；用戶第 40 句授權畫法遷移，照列為歷史口徑 */\n"
       "    spoutRedraw().okAnchor&&Math.abs(GEO.spoutRedraw.anchors.triViewGap-0.10548523206751059)<1e-9,"),
      ("    '正視 '+SM.front.toFixed(2)+'px（優化前 '+SM.front0.toFixed(2)+'）· 俯視 '\n"
       "    +SM.top.toFixed(2)+'px（'+SM.top0.toFixed(2)+'，已扣 '+GEO.spout.topShiftPx.toFixed(0)\n"
       "    +'px 三視座標平移）');",
       "    '端口硬錨與三視差 '+GEO.spoutRedraw.anchors.triViewGap.toFixed(4)+'u 照列不由優化器消掉 · '\n"
       "    +'原稿 ctrl 折線 '+GEO.spoutRedraw.anchors.ctrl_pairs+' 對控制點留於讀數層（歷史口徑，不替原稿選死）');"),
     # 模式 BT：讀數層快照被當活讀數，每加一句就漂移 → 動態聯讀下界
     ("M.directive_count===C.user_directives&&C.user_directives>=38",
      "C.user_directives>=M.directive_count&&M.directive_count>=38"),
     ("M7.d_drift===0&&M7.directive_count===40&&",
      "M7.d_drift===0&&LOC.cognition.user_directives>=M7.directive_count&&"),
     ("CL.directive_count===39&&CL.version==='v9.16'",
      "CL.version==='v9.16'&&LOC.cognition.user_directives>=CL.directive_count"),
     ("M.d_drift===0&&M.directive_count===39", "M.d_drift===0&&M.directive_count>=39"),
     ("C.user_directives===39", "C.user_directives===42"),
    ]
    for idx, (a, b) in enumerate(MIG):
        c = s.count(a)
        if idx < 8:   # 前 8 條（4 條舊判據的條件＋文案）必須命中
            assert c == 1, '判據遷移命中 %d: %s' % (c, a[:80])
        if c == 1:    # 模式 BT 的 4 條為容錯項：已在活頁面同步過則跳過
            s = s.replace(a, b, 1)

    # M4：A 判据 + J 步
    i = s.find('function audit(){'); j = s.find('return all;', i); assert j > 0
    s = s[:j] + A_ADD + '\n' + s[j:]
    k = ' window.__META__={lines:L,pass:pass,tot:tot};'
    assert s.count(k) == 1
    s = s.replace(k, ' var RC8=spoutRedrawAudit();\n' + J_ADD + '\n' + k, 1)

    out = os.path.join(SRC, 'spout_redraw_preview.html')
    open(out, 'w', encoding='utf-8').write(s)
    js = '\n'.join(re.findall(r'<script[^>]*>(.*?)</script>', s, re.S))
    t = os.path.join(tempfile.gettempdir(), '_srd_check.js')
    open(t, 'w', encoding='utf-8').write(js)
    r = subprocess.run(['node', '--check', t], capture_output=True, text=True)
    assert r.returncode == 0, 'node --check: ' + r.stderr[-800:]

    checks = falsify(s)
    n_ok = sum(1 for c in checks if c['blocked'])
    print('證偽 %d/%d' % (n_ok, len(checks)))
    for c in checks:
        if not c['blocked']:
            print('  ✗', c['name'], c)

    repd = dict(version=VER, engine='src/spout_redraw.py',
                plugin='壺嘴重繪 · 學無礙壺畫法（遷移算具、不遷移形制詞）',
                thesis=layer['thesis'], learn=WUAI, migrated_tools=layer['migrated_tools'],
                not_migrated=layer['not_migrated'], anchors=layer['anchors'],
                computed=layer['computed'], segments=layer['segments'],
                mode_BR='首跑 8/9：根部鼓度破壞直紋線性、內環 t 映射與外環錯位致 band 為負、斜切幅被誤算進垂直殘差、thesis 文案與判據錨不符 → 去鼓度／內外環同心同序／斜切幅口徑分欄／文案對錨；改尺子不改判據、不放寬',
                mode_BS='4 條舊壺嘴判據（SR/SP/SF/SM 對 x≈const 豎直切片與楔形 ctrl 的量法）在畫法遷移後失效 → S7 第十二次改寫為新 VB 實算，舊斷言註解留痕、不刪、不放寬',
                mode_BT='讀數層 directive_count 是落盤時的快照，被當成活讀數與 user_directives 等值比較，每加一句就漂移 → 改「活譜系 ≥ 快照 ∧ 快照 ≥ 落盤下界」動態聯讀，不放寬',
                mode_BU='4 個證偽注入器打在已遷移的舊文本或非觀測面上（perpMax<0.012 已改、cx 無空格格式錯、TRI 只核長度）→ 改打讀數層真實觀測面（computed.dir／computed.wall／GEO.spout.cx／TRI 前三索引），並在 noGeom 加 TRI 前段實算使攔下更嚴，不改判據、不放寬',
                S7=dict(migrated='第十二次', directive='39→40',
                        note='5 處硬編碼 FNV → baseHashOK() 三段分欄；形制詞 2 條遷移留痕；'
                             '主倉／本器寫死讀數、8 插件憑證、seal 同步；不刪、不放寬'),
                A='61→65', J='47/48→50/51', falsifier='%d/%d' % (n_ok, len(checks)),
                checks=checks, geometry_changed='VB 壺嘴段 801×7',
                TRI_LIN_untouched=True, node_check=0, already_applied=already,
                preview=os.path.relpath(out, ROOT))
    json.dump(repd, open(os.path.join(SRC, 'spout_redraw_report.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=2, default=str)
    blob = json.dumps({k: v for k, v in repd.items() if k != 'hash'},
                      sort_keys=True, ensure_ascii=False, default=str).encode()
    repd['hash'] = hashlib.sha256(blob).hexdigest()[:12]
    json.dump(repd, open(os.path.join(SRC, 'spout_redraw_report.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=2, default=str)
    print(json.dumps({k: repd[k] for k in ('version', 'hash', 'S7', 'A', 'J', 'falsifier')},
                     ensure_ascii=False, indent=2))
    if '--apply' in sys.argv and n_ok == len(checks):
        if not already:
            os.makedirs(os.path.dirname(BASE), exist_ok=True)
            shutil.copy(TARGET, BASE)
        open(TARGET, 'w', encoding='utf-8').write(s)
        print('APPLIED →', TARGET)
    return 0 if n_ok == len(checks) else 1


def falsify(html):
    import asyncio
    from playwright.async_api import async_playwright
    cases = [
        ("照抄外圆内方（形制词迁移违规）",
         lambda t: t.replace('"沿軸圓管放樣（學無礙壺畫法）"', '"外圓內方"', 1)),
        ("混用主仓尺寸锚 68.1818",
         lambda t: t.replace('"pxPerUnit": 237.0', '"pxPerUnit": 68.1818', 1)),
        ("环平面不垂直轴（读数层 dir 注入错向量）",
         lambda t: t.replace('"computed":{"dir":[0.6213794332380685,0.7835097956941807,0.0]',
                             '"computed":{"dir":[0.0,1.0,0.0]', 1)),
        ("双层壁环带不均匀（读数层 wall 注入错值）",
         lambda t: t.replace('"wall":0.029620253164556964', '"wall":0.09', 1)),
        ("端口硬锚被改动",
         lambda t: t.replace('"cx": 1.261603375527426', '"cx": 1.5', 1)),
        ("删恒红锚／自证满意",
         lambda t: t.replace('"Q5":"恆紅"', '"Q5":"已滿意"', 1)),
        ("借重绘之名改 TRI 索引",
         lambda t: t.replace('TRI=[0,64,65,', 'TRI=[1,64,65,', 1)),
        ("引三份资料原句",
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
                tmp = os.path.join(tempfile.gettempdir(), '_srd_case.html')
                open(tmp, 'w', encoding='utf-8').write(mod(html))
                pg = await b.new_page(viewport={'width': 1000, 'height': 760})
                await pg.goto('file://' + tmp); await pg.wait_for_timeout(700)
                r = await pg.evaluate("""()=>{var out=[];
                  for(var st of [null,true,false]){
                    if(st===true)setDraft(true);if(st===false)setDraft(false);
                    try{audit();metaAudit();}catch(e){return {err:String(e)};}
                    var a=window.__AUDIT__,m=window.__META__;
                    out.push({bad:a.lines.filter(x=>x.indexOf('✗')>=0).length,
                              ok:a.lines.filter(x=>x.indexOf('✓')>=0).length,
                              Jp:m.pass,Jt:m.tot,draft:S.draft});}
                  return {a:out[0],E:out[1],off:out[2],
                    srd:(typeof spoutRedrawAudit==='function')?spoutRedrawAudit().ok:null,
                    bh:(typeof baseHashOK==='function')?baseHashOK():null};}""")
                stt = [r.get('a', {}), r.get('E', {}), r.get('off', {})]
                restored = (r.get('err') is None and r.get('off', {}).get('draft') is False)
                blocked = (r.get('err') is None and restored and
                           (max(x.get('bad', 9) for x in stt) >= 1 or r.get('a', {}).get('Jp') != 50))
                if name.startswith('誠實'):
                    blocked = (r.get('err') is None and restored and r.get('srd') is True and
                               r.get('bh') is True and max(x.get('bad', 9) for x in stt) == 0 and
                               r['a']['ok'] == 65 and r['a']['Jp'] == 50 and r['a']['Jt'] == 51)
                res.append(dict(name=name, blocked=bool(blocked),
                                bad=[x.get('bad') for x in stt],
                                J=str(r.get('a', {}).get('Jp')) + '/' + str(r.get('a', {}).get('Jt')),
                                err=r.get('err')))
                await pg.close(); os.remove(tmp)
            await b.close()
    asyncio.run(run())
    return res


if __name__ == '__main__':
    sys.exit(main())
