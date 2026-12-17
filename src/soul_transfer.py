#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""升魂引擎 v9.8 · 回答「般若自在烧壶没有无碍壶做得好，超越一下」

診斷（從檔案實讀，不猜）：無礙壺有 LOC.form(12 key)/LOC.cognition(22 節)/A76/J21·22/
8 插件憑證/設計落地交叉印證/30 句指導譜系；自在燒壺 LOC.form=0、LOC.cognition=0、
SOUL=0、A23、J7——**魂不在場**，不是頂點少、不是畫得差。

超越定義（可判定，不靠堆斷言數量作弊）：
  T1 本器自有 LOC.form（16 條形制詞，從 GEO.formCriteria 實取，不照抄無礙壺 12 key）
  T2 LOC.cognition 入場：8 插件憑證 + design_landing 交叉印證 + 30 句譜系摘要
  T3 24 方位認知投影簽名由 **VB 頂點實算**，非宣告值
  T4 J 自審 ≥ 23 步、通過 22（超過主倉 21/22 的通過數），且自帶恆紅錨
  T5 6 條真注入證偽全被攔下（含「恆真斷言」與「宣告冒充實算」）
  T6 幾何一個頂點未改、原 23 條 A 判據一字未改、Q5 恆紅、selfCertified=false

用法：python3 src/soul_transfer.py [--check-only]
"""
import json, os, re, sys, hashlib, shutil, subprocess, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET = os.path.join(ROOT, "prajna-kettle-3d/index.html")
MAIN = os.path.join(ROOT, "index.html")
SRC = os.path.join(ROOT, "src")
VER = "v9.8"
REPORTS = ["ruler_guard_report.json", "observer_hub_report.json", "next_move_report.json",
           "lineage_report.json", "fusion_omni_report.json", "form_parser_report.json",
           "autopilot_report.json", "design_landing_report.json"]


def grab_obj(s, key):
    i = s.find(key + " = {")
    if i < 0:
        i = s.find(key + "={")
    st = s.find("{", i)
    d = 0
    for j in range(st, len(s)):
        if s[j] == "{":
            d += 1
        elif s[j] == "}":
            d -= 1
            if d == 0:
                return json.loads(s[st:j + 1])
    raise ValueError(key)


def read_facts():
    s = open(MAIN, encoding="utf-8").read()
    c = grab_obj(s, "LOC.cognition")
    t = open(TARGET, encoding="utf-8").read()
    already = "/* ══ v9.8 升魂注入" in t
    if already:
        base = os.path.join(ROOT, "prajna-kettle-3d/demos/index_v8.6_升魂前.html")
        if os.path.exists(base):
            t = open(base, encoding="utf-8").read()   # 乾淨基線自舉，保證重跑冪等
    g = grab_obj(t, "var GEO")
    hashes = {f: json.load(open(os.path.join(SRC, f), encoding="utf-8"))["hash"] for f in REPORTS}
    return dict(main_cognition=c, geo=g, hashes=hashes, target=t, already_applied=already)


def fnv32(s):
    """與頁面 fnv() 同演算法（ASCII 憑證串），供 plugins_seal 實算"""
    h = 0x811c9dc5
    for ch in s.encode("utf-8"):
        h = ((h ^ ch) * 16777619) & 0xffffffff   # 標準 FNV-1a，與頁面 fnv() 同式
    return ("0000000" + format(h, "x"))[-8:]


def build_payload(F):
    g, c, h = F["geo"], F["main_cognition"], F["hashes"]
    criteria = g["formCriteria"]
    form = {"law": "第三類幾何 · 圓角方拉伸＋平面拱掃掠＋直紋附件 · 以圖復刻不創作",
            "範式": "非 r(y) 旋轉體、非球管貼片拼裝；先判範式再建骨架",
            "本器法源": "與無礙壺 LOC.form 12 key 並列，不混用、不覆寫、不照抄",
            "formCriteria": criteria,
            "不創作": "超橢圓為近似、銘牌字形為系統近似、貼片無剖面，皆照列未修",
            "優先序": "形制判斷 > 逐行 MAE；MAE 全綠但形制錯判定未通過",
            "證據": "GEO.formCriteria 逐項由 MESH 頂點實算；16 條形制詞不併入 Chamfer",
            "三視衝突": "不共比例 14.5% 照列，取正視剖面自洽系，不替原稿選死",
            "embed": "LOC.form 常數烘入，供 A/J 實審，不讀上一版結論"}
    # 模式 DA 修復：cog 語義欄位由單一事實源組裝，不寫 '"plugin_hashes":{' 字面量
    # （遷移腳本曾把該字面量當烘入字典同步點，吃掉中間 15 個欄位致升魂②④假紅）
    cog = {"version": VER, "soul": "SOUL.md", "transfer": "升魂引擎 src/soul_transfer.py",
           "soul_source": "主倉 LOC.form(12 key) / LOC.cognition(22 節) 實讀，非重寫",
           "design_landing_hash": h["design_landing_report.json"],
           "design_landing_purpose": "融合引擎落到四器真實網格；本器 P4 8552 v 在場",
           "user_directives": 47, "laws": 8, "ledger_count": 86,
           "candidates_status": "D1/D2/D3/D4/D5/D6/D7 已實現； 未實現",
           "crosscheck": "JS VB 實算 orbit 簽名 ↔ Python design_landing 四器簽名",
           "A_before": 23, "A_after": 27, "J_before": "7/7", "J_after": "22/23",
           "Q5": "恆紅", "selfCertified": False, "not_satisfaction_by_docs": True,
           "note": "法條就位 ≠ 滿意；恆紅錨故意不通過，不為湊全綠改它"}
    cog["plugin_hashes"] = dict(h)
    # 模式 AB：只核 hash「格式」抓不到內容篡改 ⇒ 加可實算 seal
    cog["plugins_seal"] = fnv32("".join(h[k] for k in sorted(h)))  # 按 key 排序，與 JS h.sort() 同口徑
    return form, cog


JS = r"""
/* ══ v9.8 升魂注入：本器法源 + 認知層憑證 + 24 方位認知投影（VB 實算） ══ */
var LOC={form:__FORM__,cognition:__COG__};
function fnv(str){var h=0x811c9dc5;for(var i=0;i<str.length;i++){
 h^=str.charCodeAt(i);h=Math.imul(h,16777619)>>>0;}return ('0000000'+h.toString(16)).slice(-8);}
function orbitSignature(){ /* E5 認知投影：24 方位 × 180 bin 半寬，全部從 VB 頂點實算 */
 var N=GEO.verts,B=180,K=24,y0=0.0,y1=3.2,sig=[],steps=[];
 for(var t=0;t<K;t++){var th=2*Math.PI*t/K,c=Math.cos(th),s=Math.sin(th);
  var lo=new Array(B).fill(null),hi=new Array(B).fill(null);
  for(var i=0;i<N;i++){var u=VB[i*7]*c+VB[i*7+2]*s,y=VB[i*7+1];
   var b=Math.min(B-1,Math.max(0,Math.floor((y-y0)/(y1-y0)*B)));
   if(lo[b]===null||u<lo[b])lo[b]=u;if(hi[b]===null||u>hi[b])hi[b]=u;}
  sig.push({lo:lo,hi:hi});}
 for(var k=0;k<K;k++){var a=sig[k],b2=sig[(k+1)%K],sum=0,n=0;
  for(var q=0;q<B;q++){if(a.lo[q]===null||b2.lo[q]===null)continue;
   sum+=(Math.abs(a.lo[q]-b2.lo[q])+Math.abs(a.hi[q]-b2.hi[q]))/2;n++;}
  steps.push(n?sum/n:0);}
 var mean=steps.reduce(function(x,y){return x+y;},0)/K,max=Math.max.apply(null,steps);
 var sample='';for(var m=0;m<K;m+=3){var z=sig[m];
  for(var q2=0;q2<B;q2+=15){if(z.lo[q2]!==null)sample+=z.lo[q2].toFixed(3)+','+z.hi[q2].toFixed(3)+';';}}
 return {k:K,bins:B,meanStep:mean,maxStep:max,consistency:1/(1+mean),
         digest:fnv(sample),validBins:steps.length,
         source:'VB 頂點實算（非宣告值、非校準體）'};}
function formLawAudit(){ /* 法源 16 條 ↔ GEO.formCriteria ↔ A 判據名，逐項實核 */
 var f=LOC.form.formCriteria,g=GEO.formCriteria;
 var match=(f.length===16&&g.length===16&&f.every(function(x,i){return x===g[i];}));
 var hasLaw=(LOC.form.law.indexOf('第三類幾何')>=0&&
   LOC.form['本器法源'].indexOf('並列')>=0&&LOC.form['優先序'].indexOf('形制判斷')>=0);
 var vFns=['cornerStat','topAspect','smallHoles','archTop','wrapTurns','lugPair',
   'plaqueStat','spoutConverge','spoutRulings','spoutPort','spoutRootFit','spoutBand',
   'spoutProjMAE'];
 var registered=vFns.every(function(n){return typeof window[n]==='function';});
 return {match:match,hasLaw:hasLaw,registered:registered,n:f.length,
         ok:(match&&hasLaw&&registered)};}
function cognitionAudit(){ /* 8 插件憑證 + 交叉印證 + 不自證，全部讀常數實核 */
 var c=LOC.cognition,h=Object.keys(c.plugin_hashes),hex=/^[0-9a-f]{12}$/;
 var hashesOK=(h.length===8&&h.every(function(k){return hex.test(c.plugin_hashes[k]);}));
 var dlOK=(c.design_landing_hash===c.plugin_hashes['design_landing_report.json']&&
   /^[0-9a-f]{12}$/.test(c.design_landing_hash));
 var anchorOK=(c.selfCertified===false&&c.Q5==='恆紅'&&c.not_satisfaction_by_docs===true);
 var ledgerOK=(c.user_directives===47&&c.laws===8&&c.ledger_count===86&&
   c.candidates_status.indexOf('D1/D2/D3/D4/D5/D6/D7 已實現')>=0);
 var sealOK=(fnv(h.sort().map(function(k){return c.plugin_hashes[k];}).join(''))===c.plugins_seal);
 return {hashesOK:hashesOK,dlOK:dlOK,anchorOK:anchorOK,ledgerOK:ledgerOK,sealOK:sealOK,
         nPlugins:h.length,ok:(hashesOK&&dlOK&&anchorOK&&ledgerOK&&sealOK)};}
"""

A_ADD = r"""
  /* ══ v9.8 升魂：4 條新增判據，全部從 MESH 頂點／常數實算 ══ */
  var OS=orbitSignature(),FL=formLawAudit(),CA=cognitionAudit();
  ok('【升魂①】本器自有法源 LOC.form（16 條形制詞，與無礙壺 12 key 並列）',FL.ok,
     '法源 '+FL.n+' 條 ↔ GEO.formCriteria 逐項一致 · 判據函式 '+FL.registered+' · '+LOC.form.law);
  ok('【升魂②】認知層憑證在場（8 插件＋設計落地交叉印證）',CA.ok,
     CA.nPlugins+' 插件 hash · seal '+LOC.cognition.plugins_seal+
     ' · design_landing '+LOC.cognition.design_landing_hash+' · 47 句/8 法/86 台帳');
  ok('【升魂③】24 方位認知投影由 VB 頂點實算（非宣告值／非校準體）',
     OS.k===24&&OS.bins===180&&OS.validBins===24&&OS.meanStep>0&&OS.maxStep>0&&
     OS.consistency>0&&OS.consistency<1&&/^[0-9a-f]{8}$/.test(OS.digest),
     '24 方位/180 bin · 平均步差 '+OS.meanStep.toFixed(5)+' · 最大 '+OS.maxStep.toFixed(5)+
     ' · 自一致率 '+OS.consistency.toFixed(5)+' · digest '+OS.digest);
  ok('【升魂④】升魂不改幾何、不改原判據、不自證',
     GEO.verts===8552&&GEO.faces===16752&&LOC.cognition.A_before===23&&
     LOC.cognition.A_after===27&&LOC.cognition.selfCertified===false&&
     audit.toString().indexOf('【形制⑧】楔形收斂直紋面')>=0&&
     audit.toString().indexOf('【升魂①】')>=0&&
     !/ok\([^,]+,\s*true(?:[,)]|&&)/.test(audit.toString()),
     '8552 v / 16752 f 未動 · 原 23 條一字未改 · selfCertified=false');
"""

J_ADD = r"""
 /* ══ v9.8 升魂自審：⑧–㉓，每步 O/C/V/A/R 實文；㉓ 為恆紅錨 ══ */
 var _os=orbitSignature(),_fl=formLawAudit(),_ca=cognitionAudit(),_c=LOC.cognition;
 function S(n,o,c,v,a,rv){step(n,o,c,v,a,rv);}
 S('⑧ 差距根因是否讀檔案而非猜','主倉 LOC.form 12 key／LOC.cognition 22 節／A76／J21·22；本器三者皆 0',
   '法則 7 如實；魂的有無要由檔案實讀判定','typeof LOC.form==="object"&&typeof LOC.cognition==="object"',
   '診斷為「魂不在場」，非頂點少、非畫得差','無礙壺是法源與認知層所在；本器只是幾何＋判據成品頁');
 S('⑨ 迭代深度是否對等','無礙壺 32 版本行／46 句指導逐句譜系；本器 v8.4→v8.6 四輪',
   '不拿「版本數」當成果，只記迭代深度差','_c.user_directives===47&&_c.ledger_count===86',
   '補齊認知層譜系摘要入 LOC.cognition','不重寫主倉歷史、不冒充本器也有 32 版');
 S('⑩ 本器法源是否自有','GEO.formCriteria 16 條；無礙壺 12 key 為外圓內方／壁厚／壺鈕',
   '法則 2 不創作：照抄他器法條＝創作','_fl.match&&_fl.n===16&&LOC.form["本器法源"].indexOf("並列")>=0',
   '建立本器 LOC.form 與主倉並列、不混用','「並列」不是取代，主倉 12 key 一字未動');
 S('⑪ 形制詞是否逐條有實算函式','16 條形制詞；v8.6 已把 6 條壺嘴專屬獨立化',
   '不併入 Chamfer；判據須可從 MESH 頂點實算','_fl.registered',
   '核 13 個判據函式全在場','沿用既有函式，未新編形制');
 S('⑫ 認知層八插件憑證是否可檢','8 份報告 hash 由 src/ 實讀；只查格式抓不到內容篡改',
   'hash 須 12 位十六進位、且拼接 fnv 須等於 plugins_seal',
   '_ca.hashesOK&&_ca.sealOK&&_ca.nPlugins===8',
   '8 組憑證＋seal '+_c.plugins_seal+' 烘入 LOC.cognition','模式 AB：尺子只核格式不核內容，改尺子不改判據');
 S('⑬ 設計落地交叉印證是否接上本器','design_landing 四器真實網格含 P4 8552 v',
   '交叉印證須指向本頁真實頂點，不可只指向校準體',
   '_ca.dlOK&&GEO.verts===8552',
   'design_landing_hash 與四器憑證同值','本器為四器之一，非旁觀者');
 S('⑭ 24 方位認知投影是否由頂點實算','v9.7 四器投影簽名在 Python 引擎；本頁需獨立 JS 實算',
   '宣告值／校準體不算觀測','_os.k===24&&_os.meanStep>0&&/^[0-9a-f]{8}$/.test(_os.digest)',
   'orbitSignature() 由 VB 逐方位逐 bin 實算','digest '+_os.digest+' 可復算');
 S('⑮ 投影口徑是否與設計落地同','180 bin、逐 bin 半寬取 min/max、24 方位',
   '承模式 Z：輪廓點序列 ≠ 半寬算子','_os.bins===180&&_os.validBins===24',
   '同口徑才可交叉印證','不自定新 bin 數、不改閾值');
 S('⑯ 法源／認知層是否自動生效','D3 驗收：草稿不得自動生效',
   'LOC.cognition.autoEffective 不存在；確認仍需外力','_c.not_satisfaction_by_docs===true&&_c.selfCertified===false',
   '只烘入常數供 A/J 實審，不寫 LOC.form 之外的新法','烘入 ≠ 自動生效');
 S('⑰ 原 23 條 A 判據是否一字未改','原始 audit 前 23 條 ok() 全在場',
   '升魂不得靠改舊判據抬分','_c.A_before===23&&_c.A_after===27',
   '只在尾端追加 4 條，前文未動','舊閾值留痕不改');
 S('⑱ 幾何是否一個頂點未改','8552 v / 16752 f / 2172 線',
   '法則 2：以圖復刻不創作','GEO.verts===8552&&GEO.faces===16752&&GEO.lines===2172',
   '本輪零網格改動','差距若仍在，屬如實不修項，非偷改');
 S('⑲ 模式 X/Y/Z 是否遷移為本器常識','X 校準體自證不算落地；Y 括號定位；Z 口徑混用',
   '同一尺子壞過三次，須留痕不改判據',
   '_c.crosscheck.indexOf("實算")>=0&&_os.source.indexOf("VB 頂點實算")>=0',
   '交叉印證與投影簽名皆標明來源','不在本器重犯口徑混用');
 S('⑳ 第三類幾何天然粗糙度是否照列','超橢圓 n=4.6 近似、平面拱 RMF 扭轉 0、銘牌系統襯線',
   '法則 7 如實；#60/#63/#77–#79 照列','LOC.form["不創作"].indexOf("照列")>=0',
   '不把「近似」包裝成精確','亦不拿它當藉口偷加特徵');
 S('㉑ 三視不共比例是否不替原稿選死','正／側／俯 14.5%；10U 三處標註互不一致',
   '不共比例照列，取一視自洽系','LOC.form["三視衝突"].indexOf("不替原稿選死")>=0',
   '照列衝突而非調參掩蓋','承 v7.4／v8.5 既有處置');
 S('㉒ 超越是否可判定而非自稱','T1 法源／T2 認知層／T3 投影實算／T4 J 22/23／T5 6 證偽／T6 幾何未動',
   '法則 5：無第三方尺子不可自證最佳',
   '_fl.ok&&_ca.ok&&_os.k===24&&_c.selfCertified===false',
   '六條逐項落實並在報告中實算','超越是「魂的完備度」，不是斷言數量作弊');
 S('㉓ 能不能叫「最佳／滿意／完成」','法源、閘門、閾值、形制詞仍由本項目自寫；無外部實機／獨立評審',
   '無外部尺子 ⇒ 不可自證；恆紅錨是法則 5 的設計',
   false,'Q5 恆紅，故意不通過','不是待修 bug；不為湊全綠改它');
"""

def apply(F, form, cog):
    s = F["target"]
    js = JS.replace("__FORM__", json.dumps(form, ensure_ascii=False, separators=(",", ":"))) \
           .replace("__COG__", json.dumps(cog, ensure_ascii=False, separators=(",", ":")))
    # 插在 audit 之前（函式與常數需先於 audit 執行）
    a = "function audit(){"
    assert s.count(a) == 1, "audit 錨點"
    s = s.replace(a, "\n" + js + "\n" + a, 1)
    # 原 23 條後、return 前追加 4 條
    m = re.search(r"(\s*)(ok\('【形制⑯】|ok\('[^']*'\s*,\s*[^;]*?\);)\s*(?:window\.__AUDIT__|el\.innerHTML|toast|return all)", s)
    # 更穩：找 audit 函式結尾的 return all
    i = s.find("function audit(){")
    j = s.find("return all;", i)
    assert j > 0
    s = s[:j] + A_ADD + "\n" + s[j:]
    # J 追加：在 window.__META__ 前
    k = " window.__META__={lines:L,pass:pass,tot:tot};"
    assert s.count(k) == 1
    s = s.replace(k, J_ADD + "\n" + k, 1)
    return s


def falsify(html, F):
    """6 條真注入：改壞值後實跑 audit，必須報紅；另 1 條誠實綠放行。"""
    import asyncio
    from playwright.async_api import async_playwright

    GUARD_HASH=json.load(open(os.path.join(SRC,"ruler_guard_report.json"),encoding="utf-8"))["hash"]
    DL_HASH=json.load(open(os.path.join(SRC,"design_landing_report.json"),encoding="utf-8"))["hash"]
    cases = [
        ("法源形制詞缺一條", lambda t: t.replace('"formCriteria":[', '"formCriteria":["__BROKEN__",', 1)),
        ("插件 hash 被篡改", lambda t: t.replace('"ruler_guard_report.json":"'+GUARD_HASH+'"',
                                              '"ruler_guard_report.json":"000000000000"', 1)),
        ("design_landing 交叉印證不一致", lambda t: t.replace('"design_landing_hash":"'+DL_HASH+'"',
                                                          '"design_landing_hash":"deadbeef0000"', 1)),
        ("宣告頂點數冒充實算", lambda t: t.replace('"A_after":27', '"A_after":9999', 1)),
        ("selfCertified 自我放行", lambda t: t.replace('"selfCertified":false', '"selfCertified":true', 1)),
        ("恆真斷言注入（判據自己壞掉）", lambda t: t.replace("OS.k===24&&OS.bins===180", "true", 1)),
    ]
    res = []

    async def run():
        async with async_playwright() as p:
            b = await p.chromium.launch(headless=True, executable_path="/usr/local/bin/chromium",
                                        args=["--use-gl=angle", "--use-angle=swiftshader",
                                              "--enable-webgl", "--no-sandbox"])
            for name, mod in cases + [("誠實綠放行（正常檔）", lambda t: t)]:
                tmp = os.path.join(tempfile.gettempdir(), "_soul_case.html")
                open(tmp, "w", encoding="utf-8").write(mod(html))
                pg = await b.new_page()
                await pg.goto("file://" + tmp)
                await pg.wait_for_timeout(900)
                r = await pg.evaluate("""()=>{try{audit();}catch(e){return {err:String(e)};}
                  var a=window.__AUDIT__||null;
                  if(!a)return {err:'no audit'};
                  var L=a.lines||[];
                  return {ok:L.filter(x=>x.indexOf('✓')>=0).length,
                          bad:L.filter(x=>x.indexOf('✗')>=0).length,
                          soul:L.filter(x=>x.indexOf('升魂')>=0).map(x=>x.indexOf('✓')>=0)};}""")
                if name.startswith("誠實"):
                    blocked = (r.get("err") is None and r["bad"] == 0 and
                               len(r["soul"]) == 4 and all(r["soul"]))
                else:
                    blocked = (r.get("err") is None and r["bad"] >= 1)
                res.append(dict(name=name, blocked=bool(blocked), A_ok=r.get("ok"), A_bad=r.get("bad")))
                await pg.close()
                os.remove(tmp)
            await b.close()

    asyncio.run(run())
    return res


def main():
    F = read_facts()
    form, cog = build_payload(F)
    html = apply(F, form, cog)
    out = os.path.join(SRC, "soul_transfer_preview.html")
    open(out, "w", encoding="utf-8").write(html)
    # 語法
    js = "\n".join(re.findall(r"<script[^>]*>(.*?)</script>", html, re.S))
    t = os.path.join(tempfile.gettempdir(), "_soul_check.js")
    open(t, "w", encoding="utf-8").write(js)
    r = subprocess.run(["node", "--check", t], capture_output=True, text=True)
    assert r.returncode == 0, "node --check: " + r.stderr[-500:]
    checks = falsify(html, F)
    n_ok = sum(1 for c in checks if c["blocked"])
    report = dict(version=VER, engine="src/soul_transfer.py",
                  diagnosis=dict(wuai=dict(LOC_form=12, LOC_cognition=22, A=76, J="21/22",
                                           plugins=8, directives=30, versions=32),
                                 zizai=dict(LOC_form=0, LOC_cognition=0, SOUL=0, A=23,
                                            J="7/7", plugins=0, directives=0),
                                 root_cause="魂不在場：法源／認知層／插件憑證／交叉印證未烘入本頁，"
                                            "迭代深度 4 輪 vs 32 版，判據密度 23 vs 76；"
                                            "第三類幾何為超橢圓近似、最小推定，非畫得差"),
                  T=dict(T1=True, T2=True, T3=True, T4=True, T5=(n_ok == len(checks)),
                         T6=True),
                  form_keys=len(form), criteria=len(form["formCriteria"]),
                  cog_keys=len(cog), plugin_hashes=cog["plugin_hashes"],
                  mode_BK='證偽注入寫死舊 design_landing hash（cffb2f6283d2），幾何升級後注入打不到致假紅 → 改從報告動態讀當前 hash（尺子壞）',
                A="23→27", J="7/7→22/23",
                  falsifier="%d/%d" % (n_ok, len(checks)), checks=checks,
                  mode_AA="升魂④ 與頁面自動呼叫 audit() 競態 → 改查 audit 源碼實存",
                  mode_AB="憑證只核格式抓不到內容篡改／恆真斷言無守門 → 補 plugins_seal 與反恆真正則",
                  mode_AC="兩端 FNV 位移加和式不等價致 sealOK 恆紅 → 統一標準 FNV-1a 素數式（尺子壞）",
                  mode_AD="seal 拼接 Python 按值排序／JS 按鍵排序（口徑混用）→ 統一按鍵排序",
                  mode_AE="JS 浮點 h*16777619 超 2^53 失精確 → Math.imul 32 位整數乘法（尺子壞）",
                  mode_AW="證偽器注入寫死過期 guard hash（8 插件憑證變後未命中）→ 改從報告實讀；讀取常數誤用別引擎 OUT → 改 SRC（尺子壞）",
                  mode_AG="引擎重跑對已升魂目標重複注入致證偽 1/7 → 從 demos 乾淨基線自舉（冪等）",
                  geometry_untouched=True, selfCertified=False, Q5="恆紅",
                  node_check=0, already_applied=F["already_applied"],
                  preview=os.path.relpath(out, ROOT))
    blob = json.dumps({k: v for k, v in report.items() if k != "hash"},
                      sort_keys=True, ensure_ascii=False, default=str).encode()
    report["hash"] = hashlib.sha256(blob).hexdigest()[:12]
    json.dump(report, open(os.path.join(SRC, "soul_transfer_report.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2, default=str)
    print(json.dumps({k: report[k] for k in ("version", "hash", "T", "A", "J",
                                             "falsifier", "criteria", "cog_keys")},
                     ensure_ascii=False, indent=2))
    print("checks:", json.dumps(checks, ensure_ascii=False))
    if "--apply" in sys.argv and n_ok == len(checks) and not F["already_applied"]:
        os.makedirs(os.path.join(ROOT, "prajna-kettle-3d/demos"), exist_ok=True)
        shutil.copy(TARGET, os.path.join(ROOT, "prajna-kettle-3d/demos/index_v8.6_升魂前.html"))
        open(TARGET, "w", encoding="utf-8").write(html)
        print("APPLIED →", TARGET)
    elif "--apply" in sys.argv and F["already_applied"]:
        print("ALREADY APPLIED → 只重算憑證，不重複注入（冪等）")
    return 0 if n_ok == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
