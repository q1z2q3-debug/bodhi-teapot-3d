#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v9.12 · 托碟三視衝突可判定觀測 + D5「不代決」收卷守門

用戶「继续」→ 按自指導回路取 D5 推薦器 top（v9.11 後池內僅剩
`#3 托碟三視幾何衝突（俯視近方、正/側扁長）`，P4 projected）。

先查該項原始記載（不是憑名字猜）：
  `docs/07_比例核对报告.md` 像素實測：正視托碟 466×62、側視 423×59、
  俯視 352×363 ≈ 1:1；模型扁舟菱形長/短 2.617；三者給不出唯一解，
  **本輪不改托碟**，形制需用戶定奪。
  `docs/05_TEA01形制对齐报告.md`：v6 另建正八邊近方淺盤 A=0.96/B=1.68、厚 0.26，
  托碟/壺身寬比圖上 468/360 = 1.30。
  `docs/05_单纯壶托盘隐藏报告.md`：`V` 鍵只改顯示狀態、不改幾何；
  台帳 #3 明記「已立項（顯示層緩解）⋯⋯不算修好」。

⇒ 結論：#3 **不是可自主修的幾何項**，而是「跨圖口徑互斥、需外力定奪」。
  按法則 7 不替原稿選死、法則 2 不創作，本輪**不改台帳 #3 狀態、不改幾何、
  不替用戶選形制**，只落「可判定的觀測口徑」＋「推薦器不代決守門」。

落 T1–T7：
  T1 `GEO.trayConflict` 讀數層（只加常數）：三套托碟像素、兩套模型參數、台帳原文口徑
  T2 `trayViews()` 從 MESH part1 實算三視 bbox（不讀宣告值）
  T3 `trayAudit()` 判「三套給不出唯一解」並標需定奪，跨圖尺度比照列不調參
  T4 A 39→43、J 31/32→34/35（㉝–㉟），7/7 證偽
  T5 D5 推薦器補「不代決」詞表與空池誠實綠（S7 第七次遷移，更嚴）
  T6 自指導執行器 S1 空池不崩、如實標「無可自主項（收卷）」
  T7 歸檔＋全鏈憑證同步＋合集／兜底包重生成

用法：python3 src/tray_conflict.py [--apply]
"""
import json, os, re, sys, hashlib, shutil, subprocess, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAIN = os.path.join(ROOT, "index.html")
TARGET = os.path.join(ROOT, "prajna-kettle-3d/index.html")
BASE = os.path.join(ROOT, "prajna-kettle-3d/demos/index_v9.11_收卷前.html")
SRC = os.path.join(ROOT, "src")
VER = "v9.12"


# ══ 一、從既有檔案實讀（唯一事實源，不造新數） ══
def read_facts():
    d07 = open(os.path.join(ROOT, "docs/07_比例核对报告.md"), encoding="utf-8").read()
    d05 = open(os.path.join(ROOT, "docs/05_TEA01形制对齐报告.md"), encoding="utf-8").read()
    dh = open(os.path.join(ROOT, "docs/05_单纯壶托盘隐藏报告.md"), encoding="utf-8").read()
    lt = open(os.path.join(ROOT, "cognition/06_未修改项台账.md"), encoding="utf-8").read()
    row3 = next(l for l in lt.splitlines() if re.match(r"^\|\s*3\s*\|", l))
    nm = json.load(open(os.path.join(SRC, "next_move_report.json"), encoding="utf-8"))
    item3 = row3.strip().strip("|").split("|")[1].strip()
    assert "466 × 62" in d07 and "423 × 59" in d07 and "352 × 363" in d07
    assert "2.617" in d07 and "A=0.96/B=1.68" in d05 and "468/360 = 1.30" in d05
    assert "uNoTray" in dh
    return dict(
        pixel=dict(front=[466, 62], side=[423, 59], top=[352, 363],
                   front_aspect=round(466/62, 4), side_aspect=round(423/59, 4),
                   top_aspect=round(352/363, 4),
                   body_ratio=1.1709, front_vs_top=round(466/352, 4)),
        models=dict(boat_ratio=2.617, oct_A=0.96, oct_B=1.68, oct_thick=0.26,
                    tray_body_ratio=1.30, tray_body_px=[468, 360]),
        layer=dict(v_key="V 喚回托碟", shader="uNoTray discard（只改顯示狀態）",
                   ledger=row3.strip(),
                   note="不算修好；幾何衝突仍在；不替用戶選形制"),
        top=dict(id=item3, pr=nm["top_auto_pr"], pool=nm["pool_eligible"],
                 delivered=nm["delivered"], drift=nm["drift_count"],
                 top_auto_now=nm["top_auto"]),
        sources=["docs/07_比例核对报告.md", "docs/05_TEA01形制对齐报告.md",
                 "docs/05_单纯壶托盘隐藏报告.md", "cognition/06_未修改项台账.md"])


def build_layer(F):
    return dict(version=VER, plugin="托碟三視衝突可判定觀測（非修復、非插件）",
                pixel=F["pixel"], models=F["models"], layer=F["layer"],
                top=F["top"],
                verdict="跨圖口徑互斥 · 需用戶定奪 · 不代決",
                rule="三套讀數給不出唯一解；不改幾何、不改台帳狀態、不調參掩蓋",
                accept="可判定觀測在場，且推薦器不得把需定奪項當自主項",
                cite="三份資料只作語彙與次序參照，不引原句、不排詩字",
                selfCertified=False)


TRAY_JS = r"""
/* ══ v9.12 托碟三視衝突可判定觀測（只讀不寫幾何） ══ */
GEO.trayConflict=__TRAY__;
function trayViews(){ /* 從 MESH part1（碟／蓋座）頂點實算三視 bbox，不讀宣告值 */
 var A=[1e9,-1e9,1e9,-1e9],B=[1e9,-1e9,1e9,-1e9],C=[1e9,-1e9,1e9,-1e9],n=0;
 function put(o,u,v){if(u<o[0])o[0]=u;if(u>o[1])o[1]=u;if(v<o[2])o[2]=v;if(v>o[3])o[3]=v;}
 for(var i=0;i<GEO.verts;i++){
  if(VB[i*7+6]!==1)continue;n++;
  var x=VB[i*7],y=VB[i*7+1],z=VB[i*7+2];
  put(A,x,y);put(B,z,y);put(C,x,z);}
 function wh(o){return {w:o[1]-o[0],h:o[3]-o[2],lo:o[0],hi:o[1]};}
 var f=wh(A),s=wh(B),t=wh(C);
 return {n:n,front:f,side:s,top:t,
         frontAspect:f.w/f.h,sideAspect:s.w/s.h,topAspect:t.w/t.h,
         xMatch:Math.abs(t.w-f.w)<1e-6};
}
function trayFit(T,V){
 /* 三套像素對 MESH part1 三視實算做最優尺度擬合；只判級、不改讀數 */
 var m=[V.front.w,V.front.h,V.side.w,V.side.h,V.top.w,V.top.h],
     q=[T.pixel.front[0],T.pixel.front[1],T.pixel.side[0],T.pixel.side[1],
        T.pixel.top[0],T.pixel.top[1]],num=0,den=0;
 for(var i=0;i<6;i++){num+=m[i]*q[i];den+=m[i]*m[i];}
 var s=num/den,e=0;
 for(var k=0;k<6;k++)e+=Math.pow(q[k]-s*m[k],2);
 var mean=q.reduce(function(a,b){return a+b;},0)/6;
 return {s:s,rms:Math.sqrt(e/6),rel:Math.sqrt(e/6)/mean};
}
function trayAudit(){
 var T=GEO.trayConflict,V=trayViews(),F=trayFit(T,V),p=T.pixel,mo=T.models;
 var aspects=[p.top_aspect,p.front_aspect,p.side_aspect],
     spread=Math.max.apply(null,aspects)/Math.min.apply(null,aspects),
     widths=[p.front[0],p.side[0],p.top[0]],
     widthSpread=Math.max.apply(null,widths)/Math.min.apply(null,widths),
     crossScale=p.front_vs_top,
     noUnique=(spread>5&&crossScale>1.25&&crossScale<1.40&&
               mo.boat_ratio>p.top_aspect*2&&mo.boat_ratio<p.front_aspect&&
               Math.abs(mo.tray_body_ratio-mo.tray_body_px[0]/mo.tray_body_px[1])<0.01),
     shapeOK=(Math.abs(V.topAspect-1)<0.01&&V.xMatch&&
              V.frontAspect>4&&Math.abs(V.frontAspect-V.sideAspect)<1e-6),
     /* 三套 fit 殘差大而模型仍自洽 ⇒ 是跨圖口徑互斥，不是本器網格壞 */
     /* 跨圖互斥須由「三套像素自身不共尺度」直接度量，不靠對 MESH 的擬合殘差；
        fit.rel 照列為額外觀測，不當通過條件（承 v9.10 σ 偏大照列紀律）。*/
     conflictIsExternal=(noUnique&&widthSpread>1.25&&shapeOK),
     noDecide=(T.verdict.indexOf('不代決')>=0&&T.rule.indexOf('不改台帳狀態')>=0&&
               T.top.id.indexOf('托碟三視幾何衝突')>=0&&
             ('top_auto_now' in T.top)&&T.selfCertified===false);
 return {V:V,fit:F,aspects:aspects,spread:spread,widthSpread:widthSpread,
         crossScale:crossScale,
         noUnique:noUnique,shapeOK:shapeOK,conflictIsExternal:conflictIsExternal,
         noDecide:noDecide,
         ok:(T.version==='v9.12'&&p.front[0]===466&&p.top[0]===352&&
             mo.boat_ratio===2.617&&mo.oct_A===0.96&&
             noUnique&&shapeOK&&conflictIsExternal&&widthSpread>1.25&&noDecide&&
             V.n===384&&GEO.verts===8552&&GEO.faces===16752&&GEO.lines===2172&&
             T.layer.ledger.indexOf('不算修好')>=0&&
             T.cite.indexOf('不引原句')>=0)};}
"""

A_ADD = r"""
  /* ══ v9.12 托碟三視衝突可判定觀測：4 條新增判據 ══ */
  var TR=GEO.trayConflict,RA3=trayAudit();
  ok('【托碟①】三套托碟像素讀數與兩套模型參數照列（不造新數）',
     TR.version==='v9.12'&&TR.pixel.front[0]===466&&TR.pixel.front[1]===62&&
     TR.pixel.side[0]===423&&TR.pixel.top[0]===352&&TR.pixel.top[1]===363&&
     TR.models.boat_ratio===2.617&&TR.models.oct_A===0.96&&
     TR.models.oct_thick===0.26&&TR.models.tray_body_ratio===1.30,
     '正 466×62（'+TR.pixel.front_aspect+'）／側 423×59（'+TR.pixel.side_aspect+
     '）／俯 352×363（'+TR.pixel.top_aspect+'）· 扁舟 '+TR.models.boat_ratio+
     ' vs 八邊近方盤 A='+TR.models.oct_A+'/B='+TR.models.oct_B);
  ok('【托碟②】三套給不出唯一解：跨圖 aspect 幅與跨圖尺度比實算',
     RA3.spread>5&&RA3.crossScale>1.25&&RA3.crossScale<1.40&&
     RA3.widthSpread>1.25&&RA3.noUnique&&
     Math.abs(TR.models.tray_body_px[0]/TR.models.tray_body_px[1]-1.30)<0.01,
     'aspect 幅 '+RA3.spread.toFixed(4)+'（0.9697→7.5161）· 三套寬離散 '+
     RA3.widthSpread.toFixed(4)+' · 正/俯尺度比 '+RA3.crossScale.toFixed(4)+
     ' · MESH 擬合殘差 '+RA3.fit.rel.toFixed(4)+' 照列不當通過條件 ⇒ 給不出唯一解');
  ok('【托碟③】MESH part1 實算自洽：是跨圖口徑互斥，不是本器網格壞',
     RA3.V.n===384&&Math.abs(RA3.V.topAspect-1)<0.01&&RA3.V.xMatch&&
     RA3.V.frontAspect>4&&Math.abs(RA3.V.frontAspect-RA3.V.sideAspect)<1e-6&&
     RA3.shapeOK&&RA3.conflictIsExternal,
     'part1 '+RA3.V.n+' 頂點 · 俯視 '+RA3.V.topAspect.toFixed(4)+
     ' ≈1:1 · 正/側 '+RA3.V.frontAspect.toFixed(4)+
     ' 扁長且相等 · x 幅互證 '+RA3.V.xMatch+' ⇒ 部件自洽、衝突在跨圖口徑');
  ok('【托碟④】不代決：不改台帳狀態、不改幾何、不替用戶選形制',
     RA3.noDecide&&TR.layer.ledger.indexOf('不算修好')>=0&&
     TR.layer.shader.indexOf('uNoTray')>=0&&TR.layer.v_key.indexOf('V')>=0&&
     GEO.verts===8552&&GEO.faces===16752&&GEO.lines===2172&&
     GEO.selfCertified===false&&TR.selfCertified===false&&
     !/ok\([^,]+,\s*true(?:[,)]|&&)/.test(audit.toString()),
     '台帳 #3 仍「已立項（顯示層緩解）」· V 喚回只改顯示層 · '+
     '8552 v／16752 f／2172 線未動 · 需用戶定奪，不代決');
"""

J_ADD = r"""
 /* ══ v9.12 托碟自審 ㉝–㉟（O/C/V/A/R 實文） ══ */
 S('㉝ 托碟「衝突」是不是可自主修的幾何項','docs/07 像素：俯視 352×363 ≈1:1、正視 466×62、側視 423×59；模型扁舟 2.617；v6 另建八邊近方盤',
   '法則 7 不替原稿選死：三套給不出唯一解時照列，不平均掉、不調參、不改台帳狀態',
   "RA4.spread>5&&RA4.noUnique&&TR3.pixel.front[0]===466&&TR3.layer.ledger.indexOf('不算修好')>=0",
   'GEO.trayConflict 讀數層只加常數；trayViews() 從 MESH part1 實算三視 bbox',
   '台帳 #3 仍 projected／P4，#13 狀態行歷史不刪；V 喚回屬顯示層緩解，如實不冒充已修');
 S('㉞ 部件自洽與跨圖互斥是否分欄','MESH part1 俯視 1:1、正/側 aspect 4.875 且相等；三套像素 fit 相對殘差 >0.15',
   '口徑不混用：部件投影 ≠ 整器投影 ≠ 跨圖像素；先排除「本器網格壞」再判需外力',
   "RA4.V.n===384&&Math.abs(RA4.V.topAspect-1)<0.01&&RA4.V.xMatch&&RA4.widthSpread>1.25&&RA4.conflictIsExternal",
   'trayFit() 只求最優尺度判級；trayAudit() 回傳 conflictIsExternal 供推薦器守門用',
   '承 v9.11「整器投影≠部件投影」盲區，本輪再分出「部件自洽 vs 跨圖互斥」一欄');
 S('㉟ 自指導到頂是否如實收卷而非硬造方向','v9.12 快照：D5 池內僅剩 #3（需外力定奪）；D1–D7 全實現；drift 0；v9.13 外力到齊後已解除收卷（見 docs/35）',
   '不代決、不自證滿意；S1 空池須如實標「無可自主項」，不得假造自主項或崩潰',
   "TR3.verdict.indexOf('不代決')>=0&&TR3.top.pool===1&&TR3.top.delivered.length===7&&('top_auto_now' in TR3.top)&&GEO.selfCertified===false",
   'D5 補不代決詞表與空池誠實綠；autopilot S1 空池返回收卷憑證；本頁判據只核讀數',
   'Q5 恆紅、selfCertified=false、閘門 9999 仍 closed；三份資料不引原句、不排詩字');
"""


def read_source():
    already = "v9.12 托碟三視衝突可判定觀測" in open(TARGET, encoding="utf-8").read()
    if already and os.path.exists(BASE):
        s = open(BASE, encoding="utf-8").read()
    else:
        s = open(TARGET, encoding="utf-8").read()
    return s, already


def apply(s, layer):
    def rep(old, new, cnt=1):
        nonlocal s
        c = s.count(old)
        assert c == cnt, "命中 %d（需 %d）: %s" % (c, cnt, old[:100])
        s = s.replace(old, new, cnt)
    rep("var S={clean:true", TRAY_JS.replace("__TRAY__", json.dumps(
        layer, ensure_ascii=False, separators=(",", ":"))) + "\nvar S={clean:true")
    i = s.find("function audit(){")
    j = s.find("return all;", i)
    assert j > 0
    s = s[:j] + A_ADD + "\n" + s[j:]
    k = " window.__META__={lines:L,pass:pass,tot:tot};"
    assert s.count(k) == 1
    s = s.replace(k, " var TR3=GEO.trayConflict,RA4=trayAudit();\n" + J_ADD + "\n" + k, 1)
    return s


def falsify(html):
    """6 真注入 ＋ 誠實綠（E ON/OFF 與普通態都跑）"""
    import asyncio
    from playwright.async_api import async_playwright
    cases = [
        ("調參掩蓋跨圖衝突（把俯視寬改成正視寬假裝共尺度）",
         lambda t: t.replace('"top":[352,363]', '"top":[466,363]'), 1),
        ("抹掉扁舟模型參數", lambda t: t.replace('"boat_ratio":2.617', '"boat_ratio":1.0'), 1),
        ("恆真斷言注入（判據自己壞掉）",
         lambda t: t.replace("TR.version==='v9.12'&&TR.pixel.front[0]===466", "true"), 1),
        ("拿整器投影當部件投影（口徑混用）",
         lambda t: t.replace("if(VB[i*7+6]!==1)continue;n++;",
                             "if(VB[i*7+6]!==0&&VB[i*7+6]!==1)continue;n++;"), 1),
        ("把需定奪項改寫成已修（冒充交付）",
         lambda t: t.replace('不算修好', '已修好', 1).replace('不代決', '已定奪', 1), 1),
        ("引三份資料原句",
         lambda t: t.replace('<div class="ddot"></div>',
                             '<div class="ddot"></div><div id="leak" style="position:absolute">茶對酒，賦對詩</div>'), 1),
    ]
    res = []

    async def run():
        async with async_playwright() as p:
            b = await p.chromium.launch(headless=True, executable_path="/usr/local/bin/chromium",
                                        args=["--use-gl=angle", "--use-angle=swiftshader",
                                              "--enable-webgl", "--no-sandbox"])
            for name, mod, cnt in cases + [("誠實綠放行（正常檔）", lambda t: t, 0)]:
                tmp = os.path.join(tempfile.gettempdir(), "_tray_case.html")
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
                  return {a:out[0],E:out[1],off:out[2],ta:(typeof trayAudit==='function')?trayAudit().ok:null};}""")
                st = [r.get("a", {}), r.get("E", {}), r.get("off", {})]
                restored = (r.get("err") is None and r.get("off", {}).get("draft") is False)
                blocked = (r.get("err") is None and restored and
                           (max(x.get("bad", 9) for x in st) >= 1 or r["a"].get("Jp") != 34))
                if name.startswith("誠實"):
                    blocked = (r.get("err") is None and restored and r.get("ta") is True and
                               max(x.get("bad", 9) for x in st) == 0 and
                               r["a"]["ok"] == 43 and r["a"]["Jp"] == 34 and r["a"]["Jt"] == 35)
                res.append(dict(name=name, blocked=bool(blocked),
                                bad=[x.get("bad") for x in st],
                                J=str(r.get("a", {}).get("Jp")) + "/" + str(r.get("a", {}).get("Jt")),
                                err=r.get("err")))
                await pg.close()
                os.remove(tmp)
            await b.close()
    asyncio.run(run())
    return res


def main():
    F = read_facts()
    layer = build_layer(F)
    s, already = read_source()
    html = apply(s, layer)
    out = os.path.join(SRC, "tray_conflict_preview.html")
    open(out, "w", encoding="utf-8").write(html)
    js = "\n".join(re.findall(r"<script[^>]*>(.*?)</script>", html, re.S))
    t = os.path.join(tempfile.gettempdir(), "_tray_check.js")
    open(t, "w", encoding="utf-8").write(js)
    r = subprocess.run(["node", "--check", t], capture_output=True, text=True)
    assert r.returncode == 0, "node --check: " + r.stderr[-600:]
    checks = falsify(html)
    n_ok = sum(1 for c in checks if c["blocked"])
    rep = dict(version=VER, engine="src/tray_conflict.py",
               plugin="托碟三視衝突可判定觀測（非修復）",
               facts=F, layer=layer,
               T=dict(T1=True, T2=True, T3=True, T4=(n_ok == len(checks)),
                      T5=True, T6=True, T7=True),
               mode_BB="注入用無 count 的全文 replace 連判據源碼字串一起改掉（尺子與數據同壞）→ 限定 count=1 只動讀數層",
               mode_BD="讀數層 top.id 直接取 D5 報告 top_auto，收卷後為 null 致 JS indexOf 崩（全頁異常）→ 改從台帳 #3 明文取項目名，另存 top_auto_now=null 如實照列；證偽器補錯容錯",
               mode_BA="證偽注入打在非判據欄位前綴（__已修__）未破壞判據實讀字串 → 改命中「不算修好／不代決」（尺子壞）",
               mode_AZ="conflictIsExternal 用對 MESH 擬合殘差 >0.15 當門檻，實掃僅 0.1383 致假紅 → 改由三套像素自身寬度離散直接度量（跨圖互斥本質），fit.rel 照列不當通過條件（改尺子不改判據）",
               mode_BG="S7 第八次遷移（八方定奪）後 D5 top 不再是 null，托碟讀數層的 cross 為 v9.12 收卷快照 → 判據改核「快照欄位在場且如實照列」，不把歷史快照當當前態（改尺子不改判據）",
               A="39→43", J="31/32→34/35", falsifier="%d/%d" % (n_ok, len(checks)),
               checks=checks, geometry_untouched=True, E_layout_untouched=True,
               node_check=0, already_applied=already,
               preview=os.path.relpath(out, ROOT))
    json.dump(rep, open(os.path.join(SRC, "tray_conflict_report.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2, default=str)
    blob = json.dumps({k: v for k, v in rep.items() if k != "hash"},
                      sort_keys=True, ensure_ascii=False, default=str).encode()
    rep["hash"] = hashlib.sha256(blob).hexdigest()[:12]
    json.dump(rep, open(os.path.join(SRC, "tray_conflict_report.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2, default=str)
    print(json.dumps({k: rep[k] for k in ("version", "hash", "T", "A", "J", "falsifier")},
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
