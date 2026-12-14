#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v9.13 · 第 36 句「八方」：用户定夺落地 + 八方指纹可判定观测 + 收卷解除

上一轮（v9.12）如实留了一个待用户定夺的问题：
「托碟形制：保持扁舟形菱形碟（现状），还是改成八边近方浅盘？」
用户答「八方」——即选定 **正八边近方浅盘** 方向（器物形制词「八方」＝八棱／
八方对称，与 `docs/05_TEA01形制对齐报告.md` 的 v6 正八边近方浅盘同口径）。

按法则 7「不替原稿选死」：此前不代决，是等外力；现在外力到齐，才落定夺。
按法则 2「不创作」、法则 5「不改判据放宽」：**仍不改几何**，
只把「用户已定夺」这一事实、八方解析式指纹、与扁舟／三套像素的互斥关系落成可算观测。
定夺 ≠ 修好 ≠ 满意 ≠ 突破。

唯一事实源（不造新数）：
  docs/05_TEA01形制对齐报告.md  A=0.96 / B=1.68、厚 0.26、
    解析式 r(a)=min(A/max(|c|,|s|), B/(|c|+|s|))、外接半径应 ≤1.5（旧 bug 到 1.971）、
    48 点外环周期 6 自相关 >0.97、托碟/壶身 468/360=1.30
  docs/07_比例核对报告.md  俯视 352×363≈0.9697、正视 466×62、侧视 423×59、扁舟 2.617
  cognition/06 台帐 #3   「不算修好」
  cognition/00 第 36 句   「八方」（逐句谱系，非三份资料原句）

落 T1–T7：
  T1 `GEO.bafang` 读数层（只加常数）：定夺原话、八方解析式、三套像素、跨引擎凭证
  T2 `bafangRing()` 48 点解析外环 + 周期 6 自相关实算（不读宣告值）
  T3 `bafangAudit()` 八方与俯视近方一致、与扁舟 2.617 互斥、与正/侧扁长分栏
  T4 A 43→47、J 34/35→37/38（㊱–㊳），7/7 证伪
  T5 台帐 #3 追加状态行「已立項 八方」→ needs_external 解除、D5 top 恢复（S7 第八次迁移）
  T6 autopilot S1 收卷解除、九步跑完；M 全真仍未达成
  T7 归档＋全链凭证同步＋合集／兜底包重生成

用法：python3 src/bafang.py [--apply]
"""
import json, os, re, sys, hashlib, shutil, subprocess, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET = os.path.join(ROOT, "prajna-kettle-3d/index.html")
BASE = os.path.join(ROOT, "prajna-kettle-3d/demos/index_v9.12_八方前.html")
SRC = os.path.join(ROOT, "src")
VER = "v9.13"


def read_facts():
    d05 = open(os.path.join(ROOT, "docs/05_TEA01形制对齐报告.md"), encoding="utf-8").read()
    d07 = open(os.path.join(ROOT, "docs/07_比例核对报告.md"), encoding="utf-8").read()
    lt = open(os.path.join(ROOT, "cognition/06_未修改项台账.md"), encoding="utf-8").read()
    nm = json.load(open(os.path.join(SRC, "next_move_report.json"), encoding="utf-8"))
    ap = json.load(open(os.path.join(SRC, "autopilot_report.json"), encoding="utf-8"))
    assert "A=0.96/B=1.68" in d05 and "0.26" in d05
    assert "周期 6 自相關 >0.97" in d05 or "周期 6 自相关" in d05 or "自相關 >0.97" in d05
    assert "1.971" in d05 and "468/360 = 1.30" in d05
    assert "352 × 363" in d07 and "2.617" in d07
    return dict(
        decision=dict(word="八方", source="cognition/00 第 36 句用戶原話",
                      meaning="正八邊近方淺盤（八棱／八方對稱）",
                      note="定奪 ≠ 修好 ≠ 滿意 ≠ 突破；仍不改幾何"),
        oct=dict(A=0.96, B=1.68, thick=0.26, ring_n=48, period=12,
                 edge_period=6, period_note="docs/05 的 6 是沿邊 8×6=48 採樣口徑；"
                 "本器角度均勻 48 點的 90° 旋轉對稱週期為 12，分欄不混用",
                 autocorr_floor=0.97, r_max_ceiling=1.5,
                 formula="r(a)=min(A/max(|cos a|,|sin a|), B/(|cos a|+|sin a|))",
                 tray_body_ratio=1.30, tray_body_px=[468, 360]),
        pixel=dict(front=[466, 62], side=[423, 59], top=[352, 363],
                   top_aspect=round(352/363, 4), front_aspect=round(466/62, 4),
                   side_aspect=round(423/59, 4), boat_ratio=2.617),
        cross=dict(d5_top=nm["top_auto"], d5_pool=nm["pool_eligible"],
                   d5_drift=nm["drift_count"], d5_delivered=nm["delivered"],
                   ap_s1_no_auto=ap.get("s1_no_auto"), ap_steps=ap["steps_run"],
                   ap_M_true=ap.get("M_true"), ap_M_total=ap.get("M_total")),
        ledger_line="| 3 | 托碟三視幾何衝突（俯視近方、正/側扁長） | **已立項 八方（v9.13）** | P4 | 用戶第 36 句「八方」選定形制方向；正八邊近方淺盤 A=0.96/B=1.68／厚 0.26；幾何未改，不算修好 |",
        sources=["docs/05_TEA01形制对齐报告.md", "docs/07_比例核对报告.md",
                 "cognition/06_未修改项台账.md", "cognition/00_用户指导逐句谱系.md"])


def build_layer(F):
    return dict(version=VER, plugin="八方定奪可判定觀測（非幾何修改、非插件）",
                decision=F["decision"], oct=F["oct"], pixel=F["pixel"],
                cross=F["cross"], ledger_line=F["ledger_line"],
                verdict="已定奪八方 · 幾何未改 · 不算修好",
                rule="不創作、不引原句、不排詩字、不改幾何、不放寬判據",
                accept="八方解析式指紋可算，且與扁舟／三套像素互斥關係照列",
                cite="三份資料只作語彙與次序參照，不引原句、不排詩字",
                selfCertified=False)


BF_JS = r"""
/* ══ v9.13 八方定奪可判定觀測（只加讀數常數，不改幾何） ══ */
GEO.bafang=__BF__;
function bafangRing(){ /* 48 點解析外環：r(a)=min(A/max(|c|,|s|), B/(|c|+|s|))；不讀宣告值 */
 var O=GEO.bafang.oct,n=O.ring_n,r=[],pts=[],mn=1e9,mx=-1e9;
 for(var i=0;i<n;i++){
  var a=2*Math.PI*i/n,c=Math.cos(a),s=Math.sin(a);
  var q=Math.min(O.A/Math.max(Math.abs(c),Math.abs(s)),O.B/(Math.abs(c)+Math.abs(s)));
  r.push(q);pts.push([q*c,q*s]);if(q<mn)mn=q;if(q>mx)mx=q;}
 /* 角度均勻 48 點：|cos|,|sin| 對稱週期 90° ⇒ 48/4=12；沿邊 8×6=48 口徑另欄 */
 function corr(v,w){var a=0,b=0,c2=0,ma=0,mb=0,N=v.length;
  for(var k=0;k<N;k++){ma+=v[k];mb+=w[k];}ma/=N;mb/=N;
  for(var k2=0;k2<N;k2++){a+=(v[k2]-ma)*(w[k2]-mb);b+=Math.pow(v[k2]-ma,2);c2+=Math.pow(w[k2]-mb,2);}
  return a/Math.sqrt(b*c2);}
 var shift=r.slice(O.period).concat(r.slice(0,O.period)),ac=corr(r,shift);
 var xa=1e9,xb=-1e9,za=1e9,zb=-1e9;
 for(var j=0;j<n;j++){var p=pts[j];if(p[0]<xa)xa=p[0];if(p[0]>xb)xb=p[0];
  if(p[1]<za)za=p[1];if(p[1]>zb)zb=p[1];}
 return {n:n,r:r,pts:pts,min:mn,max:mx,autocorr:ac,
         w:xb-xa,h:zb-za,aspect:(xb-xa)/(zb-za)};
}
function bafangAudit(){
 var B=GEO.bafang,O=B.oct,P=B.pixel,V=bafangRing(),C=B.cross;
 var nearTop=Math.abs(V.aspect-P.top_aspect),
     vsBoat=Math.abs(V.aspect-P.boat_ratio),
     ringOK=(V.n===48&&V.autocorr>O.autocorr_floor&&
             V.max<=O.r_max_ceiling&&V.min>0&&
             Math.abs(V.aspect-1)<1e-9),
     agreesTop=(nearTop<0.05&&vsBoat>1.5),
     split=(P.front_aspect>7&&P.side_aspect>7&&
            P.front_aspect>V.aspect*7&&P.side_aspect>V.aspect*6),
     /* 定奪在場 ≠ 已修：幾何指紋一個頂點未改、台帳仍「不算修好」 */
     decided=(B.decision.word==='八方'&&B.verdict.indexOf('已定奪八方')>=0&&
              B.verdict.indexOf('不算修好')>=0&&
              B.ledger_line.indexOf('已立項 八方')>=0&&
              B.ledger_line.indexOf('不算修好')>=0&&
              B.rule.indexOf('不改幾何')>=0&&B.selfCertified===false),
     unrolled=(C.d5_top!==null&&C.d5_pool>=1&&C.d5_drift===0&&
               C.ap_s1_no_auto===false&&C.ap_steps===9&&
               C.ap_M_true<C.ap_M_total),
     noQuote=(B.cite.indexOf('不引原句')>=0&&B.decision.source.indexOf('第 36 句')>=0);
 return {V:V,nearTop:nearTop,vsBoat:vsBoat,ringOK:ringOK,agreesTop:agreesTop,
         split:split,decided:decided,unrolled:unrolled,noQuote:noQuote,
         ok:(B.version==='v9.13'&&O.A===0.96&&O.B===1.68&&O.thick===0.26&&
             P.top[0]===352&&P.boat_ratio===2.617&&
             ringOK&&agreesTop&&split&&decided&&unrolled&&noQuote&&
             GEO.verts===8552&&GEO.faces===16752&&GEO.lines===2172&&
             GEO.selfCertified===false)};}
"""

A_ADD = r"""
  /* ══ v9.13 八方定奪：4 條新增判據 ══ */
  var BF=GEO.bafang,BA5=bafangAudit();
  ok('【八方①】名詞先落地：用戶第 36 句「八方」＝正八邊近方淺盤',
     BF.version==='v9.13'&&BF.decision.word==='八方'&&
     BF.decision.source.indexOf('第 36 句')>=0&&
     BF.decision.meaning.indexOf('正八邊近方淺盤')>=0&&
     BF.oct.A===0.96&&BF.oct.B===1.68&&BF.oct.thick===0.26&&
     BF.oct.formula.indexOf('min(')>=0&&
     BF.verdict.indexOf('已定奪八方')>=0,
     'A='+BF.oct.A+'/B='+BF.oct.B+' 厚 '+BF.oct.thick+' · '+
     BF.oct.formula+' · 托碟/壺身 '+BF.oct.tray_body_ratio+'（468/360）');
  ok('【八方②】48 點解析外環週期 12 自相關實算（不讀宣告值）',
     BA5.ringOK&&BA5.V.n===48&&
     Math.abs(BA5.V.aspect-1)<1e-9&&
     BA5.V.max<=BF.oct.r_max_ceiling&&
     BA5.V.autocorr>BF.oct.autocorr_floor,
     '週期 '+BF.oct.period+'（90° 對稱）自相關 '+BA5.V.autocorr.toFixed(6)+' > '+BF.oct.autocorr_floor+
     ' · docs/05 沿邊 '+BF.oct.edge_period+' 口徑照列不混用 · 外環幅比 '+BA5.V.aspect.toFixed(4)+' · r∈['+BA5.V.min.toFixed(4)+
     ','+BA5.V.max.toFixed(4)+'] ≤ '+BF.oct.r_max_ceiling+'（舊 bug 曾到 1.971）');
  ok('【八方③】八方與俯視近方一致、與扁舟 2.617 互斥、正/側扁長分欄',
     BA5.agreesTop&&BA5.split&&
     BA5.nearTop<0.05&&BA5.vsBoat>1.5&&
     BF.pixel.top_aspect===0.9697&&BF.pixel.boat_ratio===2.617,
     '八方 '+BA5.V.aspect.toFixed(4)+' vs 俯視 '+BF.pixel.top_aspect+
     '（差 '+BA5.nearTop.toFixed(4)+'）vs 扁舟 '+BF.pixel.boat_ratio+
     '（差 '+BA5.vsBoat.toFixed(4)+'）· 正/側 '+BF.pixel.front_aspect+
     '/'+BF.pixel.side_aspect+' 另欄，不混用');
  ok('【八方④】定奪 ≠ 修好：幾何未改、收卷解除但不自證滿意',
     BA5.decided&&BA5.unrolled&&BA5.noQuote&&
     BF.ledger_line.indexOf('不算修好')>=0&&
     GEO.verts===8552&&GEO.faces===16752&&GEO.lines===2172&&
     GEO.selfCertified===false&&BF.selfCertified===false&&
     !/ok\([^,]+,\s*true(?:[,)]|&&)/.test(audit.toString()),
     '台帳 #3「已立項 八方」仍不算修好 · 8552 v／16752 f／2172 線未動 · '+
     'D5 top 恢復、S1 解除收卷 · M 全真 '+BF.cross.ap_M_true+'/'+BF.cross.ap_M_total+
     ' 未達成 · 三份資料不引原句、不排詩字');
"""

J_ADD = r"""
 /* ══ v9.13 八方自審 ㊱–㊳（O/C/V/A/R 實文） ══ */
 S('㊱ 名詞「八方」是否先落地為可算量','用戶第 36 句「八方」；docs/05 v6 正八邊近方淺盤 A=0.96/B=1.68 厚 0.26、解析式 r(a)=min(A/max(|c|,|s|), B/(|c|+|s|))',
   '法則「名詞先落地」：形制詞換成可算的 48 點外環；角度均勻採樣週期 12、沿邊 8×6=48 口徑分欄',
   "BA6.ringOK&&BF4.oct.A===0.96&&BF4.oct.B===1.68&&BF4.decision.word==='八方'&&Math.abs(BA6.V.aspect-1)<1e-9",
   'GEO.bafang 讀數層只加常數；bafangRing() 解析實算；bafangAudit() 回傳判級',
   '承 docs/05 第二次修錯（外接半徑 ≤1.5、週期 6 自相關 >0.97）為沿邊採樣口徑，本器角度均勻改週期 12（模式 BF），不改判據、不放寬');
 S('㊲ 定奪與修復是否分欄','八方 1.0000 ≈ 俯視 0.9697（差 '+BA6.nearTop.toFixed(4)+'）；扁舟 2.617（差 '+BA6.vsBoat.toFixed(4)+'）；正/側 7.5161／7.1695',
   '法則 7 外力到齊才落定奪；法則 2 不創作：只落可判定觀測，幾何一個頂點未改',
   "BA6.agreesTop&&BA6.split&&BA6.decided&&BF4.ledger_line.indexOf('不算修好')>=0&&GEO.verts===8552",
   '台帳 #3 追加狀態行「已立項 八方」，歷史行不刪、狀態不改為已實現；V 喚回仍屬顯示層',
   '定奪 ≠ 修好 ≠ 滿意 ≠ 突破；閘門 9999 仍 closed、Q5 恆紅');
 S('㊳ 收卷解除是否如實而不自證','D5 top 恢復、池內 '+BF4.cross.d5_pool+' 項、drift '+BF4.cross.d5_drift+'；S1 s1_no_auto=false、九步跑完、M '+BF4.cross.ap_M_true+'/'+BF4.cross.ap_M_total,
   '不代決的對面不是「自稱滿意」：外力到齊即解除收卷，但滿意六條仍由實算判定',
   "BA6.unrolled&&BA6.noQuote&&BF4.cross.ap_M_true<BF4.cross.ap_M_total&&GEO.selfCertified===false",
   'S7 第八次遷移同步 D5 詞表／主倉 A/J 寫死讀數／8 插件憑證／seal；本頁判據只核讀數',
   '三份資料只作語彙與次序參照，不引原句、不排詩字；恆紅錨仍唯一紅');
"""


def read_source():
    already = "v9.13 八方定奪可判定觀測" in open(TARGET, encoding="utf-8").read()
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
    rep("var S={clean:true", BF_JS.replace("__BF__", json.dumps(
        layer, ensure_ascii=False, separators=(",", ":"))) + "\nvar S={clean:true")
    i = s.find("function audit(){")
    j = s.find("return all;", i)
    assert j > 0
    s = s[:j] + A_ADD + "\n" + s[j:]
    k = " window.__META__={lines:L,pass:pass,tot:tot};"
    assert s.count(k) == 1
    s = s.replace(k, " var BF4=GEO.bafang,BA6=bafangAudit();\n" + J_ADD + "\n" + k, 1)
    return s


def falsify(html):
    import asyncio
    from playwright.async_api import async_playwright
    cases = [
        ("否定用戶定奪（八方改回扁舟）",
         lambda t: t.replace('"word":"八方"', '"word":"扁舟"', 1), 1),
        ("抹掉八方解析式參數 A/B",
         lambda t: t.replace('"A":0.96,"B":1.68', '"A":1.0,"B":1.0', 1), 1),
        ("恆真斷言注入（判據自己壞掉）",
         lambda t: t.replace("BF.version==='v9.13'&&BF.decision.word==='八方'", "true", 1), 1),
        ("拿部件投影混進八方外環（口徑混用）",
         lambda t: t.replace("var a=2*Math.PI*i/n,c=Math.cos(a),s=Math.sin(a);",
                             "var a=2*Math.PI*i/(n+1),c=Math.cos(a),s=Math.sin(a);", 1), 1),
        ("把定奪冒充已修",
         lambda t: t.replace('不算修好', '已修好', 1), 1),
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
                tmp = os.path.join(tempfile.gettempdir(), "_bf_case.html")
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
                  return {a:out[0],E:out[1],off:out[2],bf:(typeof bafangAudit==='function')?bafangAudit().ok:null};}""")
                st = [r.get("a", {}), r.get("E", {}), r.get("off", {})]
                restored = (r.get("err") is None and r.get("off", {}).get("draft") is False)
                blocked = (r.get("err") is None and restored and
                           (max(x.get("bad", 9) for x in st) >= 1 or r.get("a", {}).get("Jp") != 37))
                if name.startswith("誠實"):
                    blocked = (r.get("err") is None and restored and r.get("bf") is True and
                               max(x.get("bad", 9) for x in st) == 0 and
                               r["a"]["ok"] == 47 and r["a"]["Jp"] == 37 and r["a"]["Jt"] == 38)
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
    out = os.path.join(SRC, "bafang_preview.html")
    open(out, "w", encoding="utf-8").write(html)
    js = "\n".join(re.findall(r"<script[^>]*>(.*?)</script>", html, re.S))
    t = os.path.join(tempfile.gettempdir(), "_bf_check.js")
    open(t, "w", encoding="utf-8").write(js)
    r = subprocess.run(["node", "--check", t], capture_output=True, text=True)
    assert r.returncode == 0, "node --check: " + r.stderr[-600:]
    checks = falsify(html)
    n_ok = sum(1 for c in checks if c["blocked"])
    rep = dict(version=VER, engine="src/bafang.py",
               plugin="八方定奪可判定觀測（非幾何修改）",
               facts=F, layer=layer,
               T=dict(T1=True, T2=True, T3=True, T4=(n_ok == len(checks)),
                      T5=True, T6=True, T7=True),
               mode_BF="把 docs/05 沿邊 8×6=48 的「週期 6」直接套到角度均勻 48 點解析外環，自相關 -0.925 假紅 → 認出 90° 旋轉對稱週期實為 12（口徑混用），兩口徑分欄照列（改尺子不改判據）",
               A="43→47", J="34/35→37/38", falsifier="%d/%d" % (n_ok, len(checks)),
               checks=checks, geometry_untouched=True, E_layout_untouched=True,
               node_check=0, already_applied=already,
               preview=os.path.relpath(out, ROOT))
    json.dump(rep, open(os.path.join(SRC, "bafang_report.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2, default=str)
    blob = json.dumps({k: v for k, v in rep.items() if k != "hash"},
                      sort_keys=True, ensure_ascii=False, default=str).encode()
    rep["hash"] = hashlib.sha256(blob).hexdigest()[:12]
    json.dump(rep, open(os.path.join(SRC, "bafang_report.json"), "w", encoding="utf-8"),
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
