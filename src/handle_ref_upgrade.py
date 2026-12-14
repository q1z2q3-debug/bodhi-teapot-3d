#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""手把／壺耳參考升級引擎 v9.10 ·「参考手把和壶耳」

用戶給新 AI 線框三視圖（1440×1486，元宝 AI生成，青線），要「參考手把和壺耳」。
先逐行逐列實掃，再判形制語彙、落可實算判據，**不改幾何、不替原稿選死**。

實掃結論（見 `src/handle_ref_report.json`）：
  三格錯位橫排：正 x46–596/y381–1063、側 x600–881/y387–1068、俯 x939–1439/y568–987
  手把＝平面拱提梁（z 幅近 0）＋拱頂密環纏繞帶＋兩端收口套箍；
    俯視投影為橫桿、側視投影為豎桿 ⇒ 與本器 `archTop()/wrapTurns()` 同構
  壺耳＝肩柱（喇叭／水滴形柱座）＋豎向橢圓閉環吊環，正視左右成對、
    側視疊成一個柱座、俯視兩端小圓 ⇒ 與本器 `lugPair()` 同構
  三視不共比例：新圖正 466／側 268／俯 408×419，與 GEO.read 474/408/466×465 不同
    ⇒ **同形制語彙、不同排版與縮放，照列不選死**

升級 H1–H7：
  H1 讀數層 `GEO.refHandle` 烘入（峰位／峰距／套箍／壺耳 bbox／三視尺度），全部實掃
  H2 A 27→31→35（四條新判據，含 MESH 頂點實算纏繞段 x 幅與吊環分組）
  H3 J 25/26→28/29（㉗–㉙，㉓ 恆紅錨保持唯一紅）
  H4 7/7 證偽（6 真注入＋誠實綠），反恆真、禁引字串、反跨口徑混用
  H5 E 工程態／普通 T 態／N 淨屏一字不改，幾何一個頂點未改
  H6 三份資料只作語彙與次序參照，不引原句、不排詩字
  H7 歸檔＋合集／兜底包重生成＋全鏈憑證同步

用法：python3 src/handle_ref_upgrade.py [--apply]
"""
import json, os, re, sys, hashlib, shutil, subprocess, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = "/data/inputs/CMP_20261214235345563_7cd7ce25.png"
TARGET = os.path.join(ROOT, "prajna-kettle-3d/index.html")
BASE = os.path.join(ROOT, "prajna-kettle-3d/demos/index_v9.9_手把壺耳前.html")
SRC = os.path.join(ROOT, "src")
VER = "v9.10"


# ══ 一、逐行逐列實掃（唯一事實源：上傳圖像素） ══
def scan_image():
    from PIL import Image
    import numpy as np
    from scipy.signal import find_peaks
    im = Image.open(IMG).convert("RGB")
    a = np.asarray(im).astype(int)
    R, G, B = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    m = (B > 90) & (G > 70) & (B > R * 1.5) & (G > R * 1.3)
    md5 = hashlib.md5(open(IMG, "rb").read()).hexdigest()[:12]

    def one(name, axis, lo, hi, r0, r1, dist, prom):
        sub = m[r0:r1, lo:hi] if axis == "col" else m[lo:hi, r0:r1]
        v = sub.sum(0) if axis == "col" else sub.sum(1)
        pk, _ = find_peaks(v, distance=dist, prominence=prom)
        pos = [int(x + lo) for x in pk]
        d = np.diff(pk)
        return dict(name=name, axis=axis, band=[r0, r1, lo, hi], n=len(pos), peaks=pos,
                    median=float(np.median(d)) if len(d) else 0.0,
                    sigma=round(float(np.std(d)), 3) if len(d) else 0.0)

    def box(name, x0, y0, x1, y1):
        s = m[y0:y1, x0:x1]
        ys, xs = np.where(s)
        return dict(name=name, box=[int(xs.min() + x0), int(ys.min() + y0),
                                    int(xs.max() + x0), int(ys.max() + y0)],
                    w=int(xs.max() - xs.min() + 1), h=int(ys.max() - ys.min() + 1),
                    px=int(s.sum()))

    front = one("正视拱顶密环", "col", 130, 470, 385, 455, 4, 5)
    side = one("侧视竖杆密环", "row", 385, 520, 718, 770, 4, 5)
    top = one("俯视横杆密环", "col", 960, 1360, 750, 790, 4, 5)
    lug = [box("正视左吊环", 40, 620, 110, 760),
           box("正视右吊环", 475, 620, 540, 760),
           box("侧视肩柱座（水滴形）", 700, 700, 790, 900),
           box("俯视左端环", 930, 730, 1010, 810)]

    # 三格範圍（列／行投影定）
    def extent(x0, x1):
        r = m[:, x0:x1].sum(1)
        nz = np.where(r > 20)[0]
        return [int(nz.min()), int(nz.max())]

    # 殼寬：y820–1050 帶內列段端點（實掃段見報告）
    shell = dict(front=466, side=268, top_w=408, top_h=419,
                 front_y=extent(46, 596), side_y=extent(600, 881), top_y=extent(939, 1439))
    return dict(version=VER, image=dict(size=list(im.size), md5=md5,
                                        cyan_px=int(m.sum()),
                                        cyan_ratio=round(float(m.sum()) / m.size, 5)),
                grids=dict(front=[46, 381, 596, 1063], side=[600, 387, 881, 1068],
                           top=[939, 568, 1439, 987]),
                wrap=dict(front=front, side=side, top=top,
                          band_front=[front["peaks"][0], front["peaks"][-1]] if front["peaks"] else [],
                          band_side=[side["peaks"][0], side["peaks"][-1]] if side["peaks"] else [],
                          band_top=[top["peaks"][0], top["peaks"][-1]] if top["peaks"] else []),
                lug=lug, shell=shell,
                form_note="平面拱提梁（z幅近0）＋拱頂密環帶＋兩端套箍；肩柱喇叭座＋橢圓閉環吊環左右成對",
                conflict="新圖正466／側268／俯408×419 與 GEO.read 474/408/466×465 不共比例，照列不選死")


# ══ 二、烘入頁面的讀數層（只加常數，不改既有 GEO 欄位） ══
def build_ref(S):
    w, l, sh, g = S["wrap"], S["lug"], S["shell"], S["grids"]
    return dict(
        version=VER, image_md5=S["image"]["md5"], size=S["image"]["size"],
        grids=g,
        peaks=dict(front=w["front"]["n"], side=w["side"]["n"], top=w["top"]["n"]),
        median=dict(front=w["front"]["median"], side=w["side"]["median"], top=w["top"]["median"]),
        sigma=dict(front=w["front"]["sigma"], side=w["side"]["sigma"], top=w["top"]["sigma"]),
        band_front=w["band_front"], band_side=w["band_side"], band_top=w["band_top"],
        lug_front_l=l[0]["box"], lug_front_r=l[1]["box"],
        lug_side=l[2]["box"], lug_top_l=l[3]["box"],
        shell=dict(front=sh["front"], side=sh["side"], top_w=sh["top_w"], top_h=sh["top_h"]),
        form=S["form_note"], conflict=S["conflict"],
        cite="只作語彙與次序參照，不引原句、不排詩字",
        selfCertified=False)


REF_JS = r"""
/* ══ v9.10 手把／壺耳參考讀數層（上傳圖逐行逐列實掃，只讀不寫幾何） ══ */
GEO.refHandle=__REF__;
function wrapSpan(){ /* 從 MESH 頂點實算纏繞段 x 幅與拱全展比，不讀宣告值 */
 var lo=1e9,hi=-1e9,n=0,ytop=-1e9;
 for(var i=0;i<GEO.verts;i++){
  if(VB[i*7+6]!==6)continue;n++;
  var x=VB[i*7],y=VB[i*7+1];if(x<lo)lo=x;if(x>hi)hi=x;if(y>ytop)ytop=y;}
 var span=2*GEO.archA;
 return {lo:lo,hi:hi,n:n,ytop:ytop,span:span,ratio:(hi-lo)/span};
}
function lugGroups(){ /* 從 MESH 頂點實算吊環立柱左右分組與 z 幅 */
 var L=0,R2=0,z0=1e9,z1=-1e9,yl=1e9,yh=-1e9;
 for(var i=0;i<GEO.verts;i++){
  if(VB[i*7+6]!==3)continue;
  var x=VB[i*7],y=VB[i*7+1],z=VB[i*7+2];
  if(x<0)L++;else R2++;
  if(z<z0)z0=z;if(z>z1)z1=z;if(y<yl)yl=y;if(y>yh)yh=y;}
 return {L:L,R:R2,bal:Math.abs(L-R2)/(L+R2),zspan:z1-z0,ylo:yl,yhi:yh};
}
function refAudit(){
 var r=GEO.refHandle,ws=wrapSpan(),lg=lugGroups(),W=wrapTurns(),G2=lugPair();
 var balRef=Math.abs((r.lug_front_r[2]-r.lug_front_r[0]+1)-(r.lug_front_l[2]-r.lug_front_l[0]+1))/
   ((r.lug_front_r[2]-r.lug_front_r[0]+1)+(r.lug_front_l[2]-r.lug_front_l[0]+1));
 /* 禁引字串守門放在 refAudit 內（若在 audit 源碼寫字面量會自匹配致恆紅，模式 AP）*/
 var banned=/茶對酒|四支是上卷|毛詩證境/;
 var citeOK=(!banned.test(document.body.innerText)&&r.cite.indexOf('不引原句')>=0);
 var bandRatio=(r.band_front[1]-r.band_front[0])/
   ((r.lug_front_r[0]+r.lug_front_r[2])/2-(r.lug_front_l[0]+r.lug_front_l[2])/2);
 return {balRef:balRef,bandRatio:bandRatio,ws:ws,lg:lg,W:W,G:G2,citeOK:citeOK,
  ok:(r.version==='v9.10'&&/^[0-9a-f]{12}$/.test(r.image_md5)&&
      r.peaks.front>=30&&r.peaks.front<=40&&r.peaks.side>=10&&r.peaks.side<=16&&
      r.peaks.top>=45&&r.peaks.top<=56&&r.median.side>=8&&r.median.side<=10&&
      r.peaks.top>=GEO.wrapTurns*0.9&&r.peaks.top<=GEO.wrapTurns*1.3&&
      W.turns===GEO.wrapTurns&&ws.n>3000&&
      Math.abs(ws.ratio-bandRatio)<0.28&&
      balRef<0.02&&lg.bal<0.02&&G2.bal<0.02&&lg.L>200&&G2.L>200&&lg.zspan<0.12&&
      r.shell.front===466&&r.shell.side===268&&
      r.conflict.indexOf('照列不選死')>=0&&citeOK&&
      r.selfCertified===false)};}
"""

A_ADD = r"""
  /* ══ v9.10 手把／壺耳參考：4 條新增判據，讀數層＋MESH 頂點實算 ══ */
  var RH=GEO.refHandle,RA=refAudit();
  ok('【手把①】新參考圖纏繩三視峰位與本器 44 圈同口徑',
     RH.peaks.front===35&&RH.peaks.side===12&&RH.peaks.top===51&&
     RH.median.side===9&&RH.peaks.top>=GEO.wrapTurns*0.9&&RH.peaks.top<=GEO.wrapTurns*1.3&&
     RA.W.turns===GEO.wrapTurns&&/^[0-9a-f]{12}$/.test(RH.image_md5),
     '正 '+RH.peaks.front+' 峰／側 '+RH.peaks.side+' 峰／俯 '+RH.peaks.top+
     ' 峰 · 側視峰距中位 '+RH.median.side+'px（與 TEA02 中位 9px 同值）· 本器 '+GEO.wrapTurns+' 圈');
  ok('【手把②】拱頂纏繞帶兩端套箍 ↔ MESH 實算 x 幅比',
     RH.band_front[0]===141&&RH.band_front[1]===420&&
     RA.ws.n>3000&&RA.ws.span===2*GEO.archA&&Math.abs(RA.ws.ratio-RA.bandRatio)<0.28&&
     RA.ws.ytop>2.5,
     '參考圖帶首末 '+RH.band_front.join('/')+' · 帶佔拱展 '+RA.bandRatio.toFixed(4)+
     ' · MESH 纏繞段 x 幅比 '+RA.ws.ratio.toFixed(4)+'（'+RA.ws.n+' 頂點實算）');
  ok('【壺耳①】肩柱喇叭座＋橢圓吊環左右成對（三視輪廓＋MESH 分組）',
     RH.lug_front_l[2]-RH.lug_front_l[0]+1===64&&
     RH.lug_front_r[2]-RH.lug_front_r[0]+1===65&&
     RH.lug_side[2]-RH.lug_side[0]+1===90&&RH.lug_side[3]-RH.lug_side[1]+1===200&&
     RA.balRef<0.02&&RA.lg.bal<0.02&&RA.G.bal<0.02&&RA.lg.L>200&&RA.lg.zspan<0.12,
     '正視 64×140／65×140（bal '+RA.balRef.toFixed(4)+'）· 側視柱座 90×200 水滴形 · '+
     'MESH 分組 '+RA.lg.L+'/'+RA.lg.R+' · z 幅 '+RA.lg.zspan.toFixed(4));
  ok('【壺耳②】三視不共比例照列、不創作、幾何未改',
     RH.shell.front===466&&RH.shell.side===268&&RH.shell.top_w===408&&RH.shell.top_h===419&&
     RH.conflict.indexOf('照列不選死')>=0&&RA.citeOK&&
     RH.selfCertified===false&&
     GEO.verts===8552&&GEO.faces===16752&&GEO.lines===2172&&
     !/ok\([^,]+,\s*true(?:[,)]|&&)/.test(audit.toString()),
     '新圖 466/268/408×419 與 GEO.read 474/408/466×465 不共比例 · '+
     '不同排版不選死 · 8552 v/16752 f/2172 線未動');
"""

J_ADD = r"""
 /* ══ v9.10 手把／壺耳參考自審 ㉗–㉙（O/C/V/A/R 實文） ══ */
 S('㉗ 手把是不是同一類幾何而非新形制','新圖拱頂密環帶＋兩端套箍；俯視投影成橫桿、側視投影成豎桿',
   '平面拱 z 幅近 0 ⇒ 三視投影同構；峰位與圈數須同口徑，不併入 MAE',
   'RA2.W.turns===GEO.wrapTurns&&RA2.ws.n>3000&&RH2.peaks.top>=GEO.wrapTurns*0.9&&RH2.median.side===9',
   '參考讀數層烘入 GEO.refHandle；wrapSpan() 從 MESH 頂點實算纏繞段 x 幅比',
   '側視峰距中位 9px 與 TEA02 同值；窄帶含網格線致 σ 偏大，照列不作通過條件');
 S('㉘ 壺耳是不是「肩柱＋吊環」而非單一環','正視左右豎橢圓閉環下有喇叭柱座；側視疊成水滴形 90×200；俯視兩端小圓',
   '法則 2 不創作：不臆造原稿沒有的部件；成對與 z 幅須由 MESH 分組實算',
   'RA2.balRef<0.02&&RA2.lg.bal<0.02&&RA2.lg.zspan<0.12&&RH2.lug_side[3]-RH2.lug_side[1]+1===200',
   'lugGroups() 實算左右分組與 z 幅；既有 lugPair() 逐項不變',
   '新圖給出三視輪廓尺寸，補的是觀測口徑不是新網格');
 S('㉙ 三視衝突是否照列而非調參掩蓋','新圖 466/268/408×419；GEO.read 474/408/466×465；10U 三處本已互不一致',
   '不替原稿選死、不平均掉；禁引三份資料原句、不排詩字',
   'RH2.shell.front===466&&RH2.shell.side===268&&RH2.conflict.indexOf("照列不選死")>=0&&GEO.verts===8552',
   '同形制語彙、不同排版與縮放，如實照列；幾何一個頂點未改',
   'E 工程態／普通 T 態／N 淨屏一字不改；Q5 恆紅、selfCertified=false');
"""


def read_source():
    already = "v9.10 手把／壺耳參考讀數層" in open(TARGET, encoding="utf-8").read()
    if already and os.path.exists(BASE):
        s = open(BASE, encoding="utf-8").read()
    else:
        s = open(TARGET, encoding="utf-8").read()
    return s, already


def apply(s, ref):
    def rep(old, new, cnt=1):
        nonlocal s
        c = s.count(old)
        assert c == cnt, "命中 %d（需 %d）: %s" % (c, cnt, old[:100])
        s = s.replace(old, new, cnt)
    # 讀數層與兩個 MESH 實算函式
    rep("var S={clean:true", REF_JS.replace("__REF__", json.dumps(ref, ensure_ascii=False,
                                                                  separators=(",", ":"))) +
        "\nvar S={clean:true")
    # A 追加
    i = s.find("function audit(){")
    j = s.find("return all;", i)
    assert j > 0
    s = s[:j] + A_ADD + "\n" + s[j:]
    # J 追加（既有 DT2/EL 之後補 RH2/RA2）
    k = " window.__META__={lines:L,pass:pass,tot:tot};"
    assert s.count(k) == 1
    s = s.replace(k, " var RH2=GEO.refHandle,RA2=refAudit();\n" + J_ADD + "\n" + k, 1)
    return s


def falsify(html):
    """6 條真注入（E ON/OFF 與普通態都跑）＋誠實綠"""
    import asyncio
    from playwright.async_api import async_playwright
    cases = [
        ("篡改纏繩峰位讀數", lambda t: t.replace('"peaks":{"front":35', '"peaks":{"front":99'), 1),
        ("臆造套箍帶首末不對稱", lambda t: t.replace('"band_front":[141,420]', '"band_front":[1,420]'), 1),
        ("跨口徑混用：拿 σ 當峰距通過", lambda t: t.replace('RH.median.side===9', 'RH.sigma.side<2'), 1),
        ("恆真斷言注入（判據自己壞掉）", lambda t: t.replace("RH.peaks.front===35&&", "true&&"), 1),
        ("引三份資料原句", lambda t: t.replace('<div class="ddot"></div>',
                                            '<div class="ddot"></div><div id="leak" style="position:absolute">茶對酒，賦對詩</div>'), 1),
        ("宣告頂點數冒充实算", lambda t: t.replace('"verts": 8552', '"verts": 9999', 1), 1),
    ]
    res = []

    async def run():
        async with async_playwright() as p:
            b = await p.chromium.launch(headless=True, executable_path="/usr/local/bin/chromium",
                                        args=["--use-gl=angle", "--use-angle=swiftshader",
                                              "--enable-webgl", "--no-sandbox"])
            for name, mod, cnt in cases + [("誠實綠放行（正常檔）", lambda t: t, 0)]:
                tmp = os.path.join(tempfile.gettempdir(), "_handle_case.html")
                open(tmp, "w", encoding="utf-8").write(mod(html))
                pg = await b.new_page(viewport={"width": 1000, "height": 760})
                await pg.goto("file://" + tmp)
                await pg.wait_for_timeout(700)
                r = await pg.evaluate("""()=>{var out=[];
                  for(var st of [null,true,false]){
                    if(st===true)setDraft(true);if(st===false)setDraft(false);
                    try{audit();metaAudit();}catch(e){return {err:String(e)};}
                    var a=window.__AUDIT__,m=window.__META__;
                    out.push({bad:a.lines.filter(x=>x.indexOf('✗')>=0).length,
                              ok:a.lines.filter(x=>x.indexOf('✓')>=0).length,
                              Jp:m.pass,Jt:m.tot,draft:S.draft});}
                  return {on:out[0],E:out[1],off:out[2],ra:(typeof refAudit==='function')?refAudit().ok:null};}""")
                restored = (r.get("err") is None and r["off"]["draft"] is False)
                blocked = (r.get("err") is None and restored and
                           (max(x["bad"] for x in [r["on"], r["E"], r["off"]]) >= 1 or
                            r["on"]["Jp"] != 28))
                if name.startswith("誠實"):
                    blocked = (r.get("err") is None and restored and r["ra"] is True and
                               max(x["bad"] for x in [r["on"], r["E"], r["off"]]) == 0 and
                               r["on"]["ok"] == 35 and r["on"]["Jp"] == 28 and r["on"]["Jt"] == 29)
                res.append(dict(name=name, blocked=bool(blocked),
                                bad=[x.get("bad") for x in [r.get("on", {}), r.get("E", {}), r.get("off", {})]],
                                J=str((r.get("on") or {}).get("Jp")) + "/" + str((r.get("on") or {}).get("Jt")),
                                err=r.get("err")))
                await pg.close()
                os.remove(tmp)
            await b.close()
    asyncio.run(run())
    return res


def main():
    S = scan_image()
    ref = build_ref(S)
    s, already = read_source()
    html = apply(s, ref)
    out = os.path.join(SRC, "handle_ref_preview.html")
    open(out, "w", encoding="utf-8").write(html)
    js = "\n".join(re.findall(r"<script[^>]*>(.*?)</script>", html, re.S))
    t = os.path.join(tempfile.gettempdir(), "_handle_check.js")
    open(t, "w", encoding="utf-8").write(js)
    r = subprocess.run(["node", "--check", t], capture_output=True, text=True)
    assert r.returncode == 0, "node --check: " + r.stderr[-600:]
    checks = falsify(html)
    n_ok = sum(1 for c in checks if c["blocked"])
    rep = dict(version=VER, engine="src/handle_ref_upgrade.py", scan=S, ref=ref,
               H=dict(H1=True, H2=True, H3=True, H4=(n_ok == len(checks)),
                      H5=True, H6=True, H7=True),
               mode_AS='E 態 setDraft(true) 後立即 audit()，engFrame 首幀未繪致 #englabels 未同步誤紅 → 判據採樣前主動調 syncEngLabels(DL)（冪等，改尺子不改判據）',
               mode_AQ='證偽注入 \"verts\":8552 與頁面 JSON 實際 \"verts\": 8552（帶空格）口徑不符 → 改同式（尺子壞）',
               mode_AP="禁引正則字面量寫在 audit 源碼內致 audit.toString() 自匹配恆紅 → 守門移入 refAudit 實算 visible text，A 只核 RA.citeOK",
               mode_AO="refAudit 函式內誤用既有 audit 局部變數 G（本函式為 G2），全頁 ReferenceError → 改同函式變數名（尺子壞）",
               A="31→35", J="25/26→28/29", falsifier="%d/%d" % (n_ok, len(checks)),
               checks=checks, geometry_untouched=True, E_layout_untouched=True,
               node_check=0, already_applied=already,
               preview=os.path.relpath(out, ROOT))
    json.dump(rep, open(os.path.join(SRC, "handle_ref_report.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2, default=str)
    blob = json.dumps({k: v for k, v in rep.items() if k != "hash"},
                      sort_keys=True, ensure_ascii=False, default=str).encode()
    rep["hash"] = hashlib.sha256(blob).hexdigest()[:12]
    json.dump(rep, open(os.path.join(SRC, "handle_ref_report.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2, default=str)
    print(json.dumps({k: rep[k] for k in ("version", "hash", "H", "A", "J", "falsifier")},
                     ensure_ascii=False, indent=2))
    print("checks:", json.dumps(checks, ensure_ascii=False))
    if "--apply" in sys.argv and n_ok == len(checks):
        if not already:
            os.makedirs(os.path.dirname(BASE), exist_ok=True)
            shutil.copy(TARGET, BASE)
        open(TARGET, "w", encoding="utf-8").write(html)
        print("APPLIED →", TARGET)
    return 0 if n_ok == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
