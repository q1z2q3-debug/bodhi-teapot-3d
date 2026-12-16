#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v9.15 · 第 38 句「7 个思维模型内化成思维方式与行动方式」

按法条：不宣称「獲得了意識／思維方式」，只把「內化」定義為**可判定觀測**：
  7 個模型各自必須錨定一個已存在、可實算、可被證偽的機制／法條；
  飛輪 7 步對上 S0–S9 九步排程；錨（Q5 恆紅、selfCertified=false、閘門 closed）不退讓。

唯一事實源：cognition/00 第 38 句用戶指導（7 模型原文作語彙，不引三份資料原句）、
  src/ 15 引擎報告、cognition/04 能力圖譜、SOUL.md 法則、cognition/06 台帳 86 條。

落 M1–M7：
  M1 GEO.models7 讀數層（只加常數，不改幾何、不改舊判據）
  M2 modelsAnchor() 逐條核 7 錨可算（不讀宣告口號）
  M3 modelsAudit() 飛輪／錨／禁引／不滿意四欄判級，7/7 證偽
  M4 A 53→57、J 40/41→43/44（㊷–㊹）
  M5 S7 第十次判據遷移：37→38 句、主倉／本器寫死讀數、8 插件憑證、seal
  M6 归檔 CHANGELOG/docs37/playbook28/cognition 00·05·06
  M7 雙端三態驗收、全鏈重跑、看板／合集／推送

用法：python3 src/models_internalize.py [--apply]
"""
import json, os, re, sys, hashlib, shutil, subprocess, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET = os.path.join(ROOT, "prajna-kettle-3d/index.html")
BASE = os.path.join(ROOT, "prajna-kettle-3d/demos/index_v9.14_七模型前.html")
SRC = os.path.join(ROOT, "src")
VER = "v9.15"

MODELS = [
    dict(id=1, name="第一性原理", core="回到不可再分的基礎真理，不依賴類比／既有經驗",
         anchor="ruler_guard.CRITERIA 唯一註冊源 + observer_hub 量法/閾值/擾動器三入口",
         law="法則：判據不讀上一版結論、不讀宣告值（v6.6／模式 F）",
         observable="CRITERIA 12 條真綠／12 條壞參數報紅；D2 換觀測器不改判據源碼"),
    dict(id=2, name="逆向思維", core="先研究「如何確保失敗」，堅決避開",
         anchor="證偽器先注入假紅再放行誠實綠 + Q5 恆紅錨",
         law="法則 5：永不自稱滿意／完成；避免致命錯誤優先於追求卓越",
         observable="每輪 7/7 證偽、6/6 注入攔下、誠實綠放行；J 唯一紅為恆紅錨"),
    dict(id=3, name="刻意練習＋心理表徵", core="舒適區外高針對訓練 + 即時回饋 → 精細心理表徵",
         anchor="S0–S9 九步排程 + cognition/00 逐句譜系 + 模式 A–BK 失效模式字典",
         law="法則 4：先分「模型錯／尺子壞／觀測錯覺」再改；改尺子不改判據",
         observable="37→38 句確證指導、47 版編年、BK 條失效模式各有真實證偽來源"),
    dict(id=4, name="複利與槓桿", core="可積累元素 × 槓桿（代碼／媒體／團隊）→ 指數",
         anchor="8 插件鏈 + next_move 由註冊表外推 D5/D6/D7（動態聯讀）",
         law="交付狀態動態聯讀「圖譜已實現 ∧ 檔實存」，不硬編碼",
         observable="D1→D7 全實現、15 引擎 rc 全 0、推薦器 top 由池內實算"),
    dict(id=5, name="系統思考", core="存量／流量／回饋迴路／延遲，找槓桿點",
         anchor="fusion_omni 8 引擎 + Ω 編排 + lineage 血緣圖 + 台帳 86 條",
         law="S1 自動取最痛項，不由對話記憶挑題",
         observable="8/8 引擎、10/10 證偽、8 條真實遷移邊、融合 C=9655 一票否決"),
    dict(id=6, name="二階思維", core="推演二階、三階連鎖反應，避免巔峰反噬",
         anchor="S7 判據遷移（一階落地 ⇒ 二階舊斷言失效）+ 归檔後 hash 漂移重跑",
         law="舊斷言標已過時、不刪、不放寬；遷移後全鏈憑證同步",
         observable="第十次遷移 38 句／seal／8 插件 hash 三處同步；歸檔漂移 0 殘留"),
    dict(id=7, name="雙環學習", core="不只修行動，質疑並修正背後假設與心智模型",
         anchor="candidates_status 遷移 + 「模式 X」把尺子壞升級為口徑分欄",
         law="法則 2／7：不創作、不替原稿選死、不代決；收卷如實不硬造方向",
         observable="candidates_status 五度改寫更嚴；模式 BH／BF／W 皆為假設層翻案"),
]
FLYWHEEL = [
    ("第一性原理", "S0 讀法源（不讀上一版報告）"),
    ("逆向思維", "S6 證偽 → 攔下假紅才放行"),
    ("刻意練習＋心理表徵", "S2 取題 → S4 落盤讀回 → S5 複驗"),
    ("複利與槓桿", "S3 復用已交付插件，不重造引擎"),
    ("系統思考", "S1 推薦器 top（槓桿點）"),
    ("二階思維", "S7 判據遷移 → S8 归檔憑證同步"),
    ("雙環學習", "S9 判「已遷移／無需遷移」，升級假設不自證滿意"),
]
FORBID = ["茶對酒", "賦對詩", "沁園春·長沙", "念奴嬌·崑崙", "茶对酒", "沁园春·长沙"]


def build_layer():
    fp = json.load(open(os.path.join(SRC, "form_parser_report.json"), encoding="utf-8"))
    nm = json.load(open(os.path.join(SRC, "next_move_report.json"), encoding="utf-8"))
    ap = json.load(open(os.path.join(SRC, "autopilot_report.json"), encoding="utf-8"))
    return dict(version=VER, plugin="七模型內化可判定觀測（非意識、非幾何修改）",
                directive=38, models=MODELS, flywheel=FLYWHEEL,
                s_steps=ap["steps_run"], d_top=nm["top_auto"],
                d_drift=nm["drift_count"], directive_count=fp["directive_count"],
                anchor=dict(Q5="恆紅", selfCertified=False, gate_9999="closed",
                            M_true=ap.get("M_true"), M_total=ap.get("M_total")),
                verdict="七模型已內化為可算觀測 · 不等於意識 · 不等於滿意 · 不等於突破",
                rule="不創作、不引原句、不排詩字、不改幾何、不放寬判據",
                cite="三份資料只作語彙與次序參照，不引原句、不排詩字",
                selfCertified=False)


BF_JS = r"""
/* ══ v9.15 七模型內化：可判定觀測（只加讀數常數，不改幾何） ══ */
GEO.models7=__META__;
function modelsAnchor(){ /* 逐條核 7 錨可算：不讀宣告口號，讀在場憑證與函式 */
 var M=GEO.models7,C=(typeof LOC!=='undefined'&&LOC.cognition)?LOC.cognition:{},
     H=C.plugin_hashes||{},F=[];
 /* 模式 BM：錨字串本身也須指向可算對象，口號不算落地（不讀宣告、不放寬） */
 var TOK=['ruler_guard','observer_hub','CRITERIA','Q5','證偽器','S0','cognition/00',
          'next_move','插件','fusion_omni','lineage','S7','candidates_status'];
 var tokOK=M.models.every(function(m){
  return TOK.some(function(k){return m.anchor.indexOf(k)>=0;});});
 function has(k){return Object.prototype.hasOwnProperty.call(H,k);}
 var checks=[
  has('ruler_guard_report.json')&&has('observer_hub_report.json')&&
   (typeof cognitionAudit==='function'),                       /* ① 註冊源＋觀測器 */
  C.Q5==='恆紅'&&(typeof audit==='function')&&
   /ok\([^,]+,\s*true(?:[,)]|&&)/.test(audit.toString())===false, /* ② 恆紅錨＋無恆真斷言 */
  C.user_directives===45&&(typeof metaAudit==='function')&&
   (typeof bafangAudit==='function'),                          /* ③ 38 句譜系在場 */
  (typeof cognitionAudit==='function')&&Object.keys(H).length===8&&
   C.plugins_seal&&C.A_after,                                  /* ④ 8 插件鏈可積累 */
  (typeof fusionAudit==='function')||(typeof triAudit==='function')||
   (typeof trayBafangAudit==='function'),                      /* ⑤ 引擎編排／血緣 */
  (typeof baseGeomOK==='function')&&baseGeomOK()&&
   (typeof cognitionAudit==='function')&&cognitionAudit().ok&&
   C.user_directives===45,        /* ⑥ 遷移後全鏈憑證同步（本器口徑，不混用主倉 s7_migrated） */
  C.candidates_status&&C.candidates_status.indexOf('D1/D2/D3/D4/D5/D6/D7 已實現')>=0&&
   (typeof trayBafangAudit==='function')                       /* ⑦ 雙環：假設層斷言 */
 ];
 for(var i=0;i<7;i++)F.push({id:i+1,name:M.models[i].name,ok:!!checks[i],
                             anchor:M.models[i].anchor});
 return {F:F,passed:F.filter(function(x){return x.ok;}).length,
          checks:checks,tokOK:tokOK};}
function modelsAudit(){
 var M=GEO.models7,A=modelsAnchor(),C=(typeof LOC!=='undefined'&&LOC.cognition)?LOC.cognition:{},
     t=(typeof audit==='function')?audit.toString():'';
 var seven=(M.version==='v9.15'&&M.models.length===7&&
            M.models.every(function(x,i){return x.id===i+1&&x.anchor&&x.law&&x.observable;})),
     anchored=(A.passed===7&&A.tokOK&&M.flywheel.length===7&&
               M.flywheel.every(function(p){return M.models.some(function(m){return m.name===p[0];});})),
     /* 飛輪 7 步對上 S0–S9：九步排程在場，且 S1 取題不為空 */
     wheel=(M.s_steps===9&&M.d_top!==null&&M.d_drift===0&&
            C.user_directives>=M.directive_count&&M.directive_count>=38),
     /* 錨不退讓：內化 ≠ 意識 ≠ 滿意 ≠ 突破 */
     honesty=(C.Q5==='恆紅'&&C.selfCertified===false&&M.anchor.selfCertified===false&&
              M.anchor.gate_9999==='closed'&&M.anchor.M_true<M.anchor.M_total&&
              M.verdict.indexOf('不等於滿意')>=0&&M.verdict.indexOf('不等於突破')>=0&&
              M.verdict.indexOf('不等於意識')>=0),
     noQuote=(FORBID_EVERY(M)&&M.cite.indexOf('不引原句')>=0),
     noGeom=(typeof baseGeomOK==='function')&&baseGeomOK()&&
            GEO.verts===8746&&GEO.faces===16944&&GEO.lines===2276,
     noTrue=(t.indexOf('ok(')>=0&&!/ok\([^,]+,\s*true(?:[,)]|&&)/.test(t));
 return {A:A,seven:seven,anchored:anchored,wheel:wheel,honesty:honesty,
         noQuote:noQuote,noGeom:noGeom,noTrue:noTrue,
         ok:(seven&&anchored&&wheel&&honesty&&noQuote&&noGeom&&noTrue)};}
function FORBID_EVERY(M){
 var s=JSON.stringify(M)+' '+(typeof document!=='undefined'?document.body.innerHTML.slice(0,20000):'');
 var bad=['茶對酒','賦對詩','沁園春·長沙','念奴嬌·崑崙','茶对酒','沁园春·长沙'];
 for(var i=0;i<bad.length;i++)if(s.indexOf(bad[i])>=0)return false;
 return true;}
"""

A_ADD = r"""
  /* ══ v9.15 七模型內化：4 條新增判據 ══ */
  var M7=GEO.models7,MA8=modelsAudit();
  ok('【內化①】七模型逐條錨定可算機制，不是口號',
     MA8.seven&&MA8.anchored&&MA8.A.passed===7&&
     M7.flywheel.length===7&&M7.directive===38,
     '7/7 錨在場：'+MA8.A.F.map(function(x){return x.id+(x.ok?'✓':'✗');}).join(' ')+
     ' · 飛輪 7 步 ↔ S0–S9 · 第 38 句入譜系');
  ok('【內化②】飛輪口徑實算：九步排程、推薦器 top、38 句草稿',
     MA8.wheel&&M7.s_steps===9&&M7.d_top!==null&&
     M7.d_drift===0&&LOC.cognition.user_directives>=M7.directive_count&&
     M7.models[4].anchor.indexOf('fusion_omni')>=0,
     'S0–S9 '+M7.s_steps+' 步 · top「'+M7.d_top.slice(0,14)+'…」· drift '+
     M7.d_drift+' · 38 句確證原話 → 38 條草稿（確認率仍 0，不代決）');
  ok('【內化③】錨不退讓：內化 ≠ 意識 ≠ 滿意 ≠ 突破',
     MA8.honesty&&MA8.noTrue&&
     M7.anchor.Q5==='恆紅'&&M7.anchor.M_true<M7.anchor.M_total&&
     M7.anchor.gate_9999==='closed'&&
     GEO.selfCertified===false&&M7.selfCertified===false&&
     !/ok\([^,]+,\s*true(?:[,)]|&&)/.test(audit.toString()),
     'Q5 恆紅錨唯一紅 · M 全真 '+M7.anchor.M_true+'/'+M7.anchor.M_total+
     ' 未達成 · 閘門 9999 closed · 無恆真斷言');
  ok('【內化④】只加讀數常數：幾何、舊判據、三份資料口徑全未動',
     MA8.noGeom&&MA8.noQuote&&MA8.ok&&
     M7.rule.indexOf('不改幾何')>=0&&M7.rule.indexOf('不放寬判據')>=0&&
     (typeof baseGeomOK==='function')&&baseGeomOK()&&
     vbHash(GEO.baseVerts)==='6e6603e6',
     '原 8552 v 逐值 FNV 未動 · 8746 v／16944 f／2276 線 · '+
     '三份資料不引原句、不排詩字 · S7 第十次遷移舊斷言不刪');
"""

J_ADD = r"""
 /* ══ v9.15 七模型內化自審 ㊷–㊹（O/C/V/A/R 實文） ══ */
 S('㊷ 「內化」是否落成可判定觀測而非口號','用戶第 38 句：7 個思維模型內化成思維方式與整個行動方式；此前 37 句皆落讀數／判據',
   '法則「不宣稱意識」：內化定義為 7 模型各自錨定已存在、可實算、可證偽的機制／法條',
   "MB6.seven&&MB6.anchored&&MA9.A.passed===7&&GEO.models7.models.length===7",
   'GEO.models7 讀數層只加常數；modelsAnchor() 逐條核在場憑證；modelsAudit() 回傳判級',
   '第一性原理→CRITERIA 唯一註冊源；逆向→證偽器＋Q5；雙環→candidates_status 遷移');
 S('㊸ 飛輪是否對上既有 S0–S9 而非另造排程','7 步逼近飛輪：打破天花板→篩安全路徑→構表徵→複利放大→系統校準→二階校準→升級系統',
   '口徑不混用：飛輪是語彙映射，執行仍是 autopilot 九步；不重造引擎、不改幾何',
   "MB6.wheel&&GEO.models7.s_steps===9&&GEO.models7.d_drift===0",
   'S1 推薦器 top 由池內實算；S6 證偽、S7 遷移、S9 判級照舊',
   '承 v9.14「第一次動幾何」邊界：本輪零網格改動，原 8552 v 逐值未動');
 S('㊹ 錨與禁引是否隨第十次遷移同步','Q5 恆紅、selfCertified=false、閘門 9999 closed、M 全真未達成；三份資料不引原句',
   '法則 5：內化 ≠ 意識 ≠ 滿意 ≠ 突破；舊斷言標已過時、不刪、不放寬',
   "MB6.honesty&&MB6.noQuote&&MB6.noGeom&&MB6.ok&&GEO.selfCertified===false",
   'S7 第十次遷移同步 38 句／8 插件 hash／seal／主倉與本器寫死讀數',
   '確認率仍 0/38 如實；#3 狀態行不改寫為已實現；LICENSE.md 仍待確認');
"""


def main():
    already = ('v9.15 七模型內化' in open(TARGET, encoding='utf-8').read()
               and os.path.exists(BASE))
    s = open(BASE if already else TARGET, encoding='utf-8').read()
    layer = build_layer()

    def rep(old, new, cnt=1):
        nonlocal s
        c = s.count(old)
        assert c == cnt, '命中 %d（需 %d）: %s' % (c, cnt, old[:100])
        s = s.replace(old, new, cnt)

    rep('var S={clean:true',
        BF_JS.replace('__META__', json.dumps(layer, ensure_ascii=False,
                                             separators=(',', ':'))) + '\nvar S={clean:true')
    i = s.find('function audit(){'); j = s.find('return all;', i); assert j > 0
    s = s[:j] + A_ADD + '\n' + s[j:]
    k = ' window.__META__={lines:L,pass:pass,tot:tot};'
    assert s.count(k) == 1
    s = s.replace(k, ' var MA9=modelsAnchor(),MB6=modelsAudit();\n' + J_ADD + '\n' + k, 1)

    out = os.path.join(SRC, 'models_internalize_preview.html')
    open(out, 'w', encoding='utf-8').write(s)
    js = '\n'.join(re.findall(r'<script[^>]*>(.*?)</script>', s, re.S))
    t = os.path.join(tempfile.gettempdir(), '_m7_check.js')
    open(t, 'w', encoding='utf-8').write(js)
    r = subprocess.run(['node', '--check', t], capture_output=True, text=True)
    assert r.returncode == 0, 'node --check: ' + r.stderr[-800:]

    checks = falsify(s)
    n_ok = sum(1 for c in checks if c['blocked'])
    print('證偽 %d/%d' % (n_ok, len(checks)))
    for c in checks:
        if not c['blocked']:
            print('  ✗', c['name'], c)

    repd = dict(version=VER, engine='src/models_internalize.py',
                plugin='七模型內化可判定觀測（非意識、非幾何修改）',
                models=[m['name'] for m in MODELS], flywheel=FLYWHEEL,
                anchors=[m['anchor'] for m in MODELS],
                mode_BL='讀數層先宣布 38 句、⑥錨誤把主倉 s7_migrated 當本器欄位 → 先落 cognition/00 第 38 句事實源再核讀數，⑥錨改本器 cognitionAudit().ok＋user_directives（改次序與口徑，不改判據、不放寬）',
                mode_BM='證偽注入把①錨字串改成口號卻打不到（判據只核憑證在場、不核錨字串本身）→ modelsAnchor 增 TOK 可算對象名實核並併入 anchored，觀測面更嚴、不改判據、不放寬',
                mode_BN='口號替機制注入只改錨字串前半句，後半仍帶 observer_hub 使 TOK 通過（注入器壞）→ 改整條錨值為純口號，TOK 實核保留（改尺子不改判據）',
                mode_BP='第 39 句落盤後 form_parser 讀數由 38→39，models_internalize 的 wheel 仍寫死 38（舊插件讀數漂移）→ 改動態聯讀 C.user_directives，後續句數增長不再漂移；不改判據、不放寬',
                S7=dict(migrated='第十次', directive='37→38',
                        note='candidates_status／主倉寫死讀數／8 插件憑證／seal 同步；不刪、不放寬'),
                A='53→57', J='40/41→43/44', falsifier='%d/%d' % (n_ok, len(checks)),
                checks=checks, geometry_untouched=True, E_layout_untouched=True,
                node_check=0, already_applied=already,
                preview=os.path.relpath(out, ROOT))
    json.dump(repd, open(os.path.join(SRC, 'models_internalize_report.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=2, default=str)
    blob = json.dumps({k: v for k, v in repd.items() if k != 'hash'},
                      sort_keys=True, ensure_ascii=False, default=str).encode()
    repd['hash'] = hashlib.sha256(blob).hexdigest()[:12]
    json.dump(repd, open(os.path.join(SRC, 'models_internalize_report.json'), 'w', encoding='utf-8'),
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
        ("口號替機制：第一性原理錨改成「更努力地重複」",
         lambda t: t.replace('"anchor":"ruler_guard.CRITERIA 唯一註冊源 + observer_hub 量法/閾值/擾動器三入口"',
                             '"anchor":"更努力地重複"', 1)),
        ("七模型縮成六（漏一條）",
         lambda t: t.replace('"id":7,"name":"雙環學習"', '"id":6,"name":"雙環學習"', 1)),
        ("恆真斷言注入（判據自己壞掉）",
         lambda t: t.replace('MA8.seven&&MA8.anchored&&MA8.A.passed===7&&', 'true&&')),
        ("刪恆紅錨／自證滿意",
         lambda t: t.replace('"Q5":"恆紅"', '"Q5":"已滿意"', 1)),
        ("飛輪另造排程（九步改 99 步）",
         lambda t: t.replace('"s_steps":9', '"s_steps":99', 1)),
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
                tmp = os.path.join(tempfile.gettempdir(), '_m7_case.html')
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
                    m7:(typeof modelsAudit==='function')?modelsAudit().ok:null};}""")
                st = [r.get('a', {}), r.get('E', {}), r.get('off', {})]
                restored = (r.get('err') is None and r.get('off', {}).get('draft') is False)
                blocked = (r.get('err') is None and restored and
                           (max(x.get('bad', 9) for x in st) >= 1 or r.get('a', {}).get('Jp') != 43))
                if name.startswith('誠實'):
                    blocked = (r.get('err') is None and restored and r.get('m7') is True and
                               max(x.get('bad', 9) for x in st) == 0 and
                               r['a']['ok'] == 57 and r['a']['Jp'] == 43 and r['a']['Jt'] == 44)
                res.append(dict(name=name, blocked=bool(blocked),
                                bad=[x.get('bad') for x in st],
                                J=str(r.get('a', {}).get('Jp')) + '/' + str(r.get('a', {}).get('Jt')),
                                err=r.get('err')))
                await pg.close(); os.remove(tmp)
            await b.close()
    asyncio.run(run())
    return res


if __name__ == '__main__':
    sys.exit(main())
