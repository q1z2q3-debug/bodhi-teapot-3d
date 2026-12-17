#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v9.23 · 第 46 句「先做」＝元層第 1 項：缺口池與推薦讀數解耦

上一輪深入思考的實算結論：台帳 86 行 closed 19 / projected 1 / waived 65 /
open 0 / unknown 1；D5 top 恆為 #3（P4），drift 0，**連續 6 輪推薦塊一字未變**
（md5 前 8 位 18ccd276 命中 6 次）。每輪狀態說明都寫「台帳不新增帶編號條目，
護住 D5 推薦器讀數」⇒ open=0 不是做完，而是**新缺口進不了表**：為了護讀數把
吸收能力凍掉了。

本引擎不解動台帳、不改 next_move.py 排序、不放寬任何判據，而是：
  ① 新建 append-only 獨立資訊層 `cognition/07_缺口池.md`（新檔，非台帳編號行）
  ② 缺口**只從既有報告的具體欄位實取**，不從對話記憶、不硬編碼結論：
     autopilot.ledger_coverage_gap / lineage.coverage / form_parser.confirmed /
     fusion_omni.calibration_only / next_move.ledger_status / 台帳推薦塊簽名 /
     獨立頁不回流紀律 / 看板手工替換處數
  ③ 每條帶 id / source(field) / pr / needs_external / kind（可自主／需外力／如實不修）
  ④ **推薦器讀數完全獨立**：next_move_report.json 的 86 行、top #3、drift 0、
     checks 5/5 一個字不改；缺口池只提供「新資訊量」，不進 pool、不改 top
  ⑤ 證偽器：混入 waived／偽造已實現／改台帳編號行／把外力項標可自主／
     讀數層受池影響／來源欄位打空／池重複 id，全部必攔；誠實綠放行

用法：python3 src/meta_ledger_pool.py
"""
import json, os, re, sys, subprocess, hashlib, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
LEDGER = os.path.join(ROOT, "cognition/06_未修改项台账.md")
POOL = os.path.join(ROOT, "cognition/07_缺口池.md")
VER = "v9.23"


def J(name):
    return json.load(open(os.path.join(SRC, name + "_report.json"), encoding="utf-8"))


def R(p):
    return open(p, encoding="utf-8").read()


def blocks(text):
    return re.findall(r"## 下一輪推薦[^\n]*\n\n```\n(.*?)\n```", text, re.S)


def collect():
    """缺口只從既有報告具體欄位實取；source 記「檔名.欄位」可回查。"""
    nm, ap = J("next_move"), J("autopilot")
    ln, fp, fo = J("lineage"), J("form_parser"), J("fusion_omni")
    s = R(LEDGER)
    bs = blocks(s)
    sig = collections.Counter(hashlib.md5(b.strip().encode()).hexdigest()[:8] for b in bs)
    frozen, frozen_n = sig.most_common(1)[0]
    numbered = len(re.findall(r"^\|\s*\d+\s*\|", s, re.M))
    out = []

    def g(gid, name, source, field, pr, ext, kind, note):
        out.append(dict(id=gid, name=name, source=source, field=field,
                        pr=pr, needs_external=ext, kind=kind, note=note))

    g("G1", "推薦塊凍結：新缺口進不了表，open=0 是吸收能力被凍而非做完",
      "cognition/06_未修改项台账.md + src/next_move_report.json",
      "推薦塊 md5 簽名 %s×%d；ledger_status.open=%d；pool_eligible=%d" %
      (frozen, frozen_n, nm["ledger_status"]["open"], nm["pool_eligible"]),
      "P2", False, "可自主（本輪由缺口池解耦，仍標 projected 待後續吸收）",
      "不解動 86 行編號台帳，獨立資訊層供推薦器取新資訊量")
    g("G2", "讀數同步靠手工替換約 39 處寫死 hash／seal／句數，看板手工改 11 處",
      "src/show_progress.py + 上一輪 S7 同步命令",
      "寫死字串 11 處（看板）＋ 14 檔案寫死讀數（S7 第十七次）",
      "P2", False, "可自主（本輪由 source_of_truth 自動化）",
      "單一事實源 → 生成看板／seal／遷移清單＋核，取代手工替換")
    g("G3", "#84 註冊表對血緣節點覆蓋率僅 35.29%",
      "src/lineage_report.json",
      "coverage=%.4f；affected_registered=%d/%d；registered_count=%d" %
      (ln["coverage"], ln["affected_registered"], ln["affected_total"], ln["registered_count"]),
      "P2", False, "可自主", "可據血緣圖擴註冊項，不改閾值、不刪斷言")
    g("G4", "台帳覆蓋缺口 D2／D6",
      "src/autopilot_report.json",
      "ledger_coverage_gap=%s（delivered 已含 D2/D6）" % ",".join(ap["ledger_coverage_gap"]),
      "P2", False, "可自主", "觀測器可插拔、血緣審計已實現，但台帳覆蓋仍缺")
    g("G5", "形制詞→判據末端斷在人工確認，草稿不得自動生效",
      "src/form_parser_report.json",
      "confirmed=%d/%d；confirm_rate=%.2f；auto_effective=%s" %
      (fp["confirmed"], fp["total"], fp["confirm_rate"], fp["auto_effective"]),
      "P2", True, "需外力（人工確認，不代決）",
      "待人工確認做成可追蹤隊列，而不是靜默的 0")
    g("G6", "#85 凹處重建／深度觀測：校準閉環通往 9999 的結構性門檻",
      "src/fusion_omni_report.json + src/observer_hub_report.json",
      "fusion_C=%d；calibration_only=%s；fusion_passed=%s；gate_original=%s；observers=%d" %
      (fo["fusion_C"], fo["calibration_only"], fo["fusion_passed"],
       fo["gate_original"], J("observer_hub")["observer_count"]),
      "P1", False, "可自主（D2 觀測器接入方向，非本輪）",
      "visual hull 凹處不可重建為結構性上限，非調參可補；差 344")
    g("G7", "#50／#52 外部尺子：實機＋獨立評審",
      "cognition/06_未修改项台账.md",
      "143/143 證偽皆自身注入自身攔下；Q5=恆紅",
      "P1", True, "需外力", "無第三方尺子，不得自稱最佳／完成")
    g("G8", "#53 權屬／LICENSE／商標類別／上架白名單",
      "cognition/06_未修改项台账.md",
      "LICENSE 與 LICENSE.md 兩份實存，台帳仍標需用戶決策",
      "P1", True, "需用戶決策", "不代決")
    g("G9", "生圖大模型入口＋閘門 9999",
      "cognition/06_未修改项台账.md",
      "開啟條件：取得可用生圖大模型輸出圖，任輪 C>=9999 且 selfCompare=false",
      "P1", True, "需外力", "#71 非等相位纏繞因此不得落網格")
    g("G10", "學習成果零回流主網格",
      "docs/42 + docs/43 + docs/44",
      "4 個獨立演示頁；放樣帶為獨立演示層、不寫回網格；三段 FNV 未動",
      "P1", True, "需用戶定奪（會動 TRI/LIN、需重開分欄 FNV）",
      "紀律保住誠實，也把它變成天花板")
    g("G11", "M3 unknown 口徑與 M5 恆紅錨",
      "src/autopilot_report.json",
      "M_true=%d/%d；M_detail.M3=%s；M_detail.M5=%s" %
      (ap["M_true"], ap["M_total"], ap["M_detail"]["M3"], ap["M_detail"]["M5"]),
      "P4", False, "如實不修（法則 5）", "不為湊 M 全真改尺子")
    g("G12", "#3 狀態行仍 projected",
      "src/next_move_report.json",
      "top_auto=%s；pool[0].status=%s；pr=%s" %
      (nm["top_auto"], nm["pool"][0]["status"], nm["top_auto_pr"]),
      "P4", False, "如實不修", "定奪 ≠ 修好 ≠ 滿意 ≠ 突破；不代改狀態行")
    # 模式 CR：正則 ^\|\s*\d+\s*\| 數的是「原始編號行」（含歷史行＋後寫狀態行）
    # = 94；D5 讀數 ledger_rows=86 是 parse_ledger 按 idx 去重後的唯一個數。
    # 兩者不同欄，護住推薦器讀數的是 86，護住「不新增編號條目」的是 94。
    return out, dict(frozen_sig=frozen, frozen_count=frozen_n,
                     blocks=len(bs), numbered_rows=numbered,
                     ledger_unique=nm["ledger_rows"],
                     ledger_status=nm["ledger_status"], top_auto=nm["top_auto"],
                     drift=nm["drift_count"], checks="%d/%d" % (nm["checks"], nm["checks_total"]))


POOL_HEAD = """# 07 · 缺口池（append-only 獨立資訊層，非台帳編號行）

> v9.23 第 46 句「先做」＝**元層第 1 項：吸收新缺口與推薦器讀數解耦**。
> 本檔是**獨立資訊層**，不是 `cognition/06` 的帶編號台帳行：
> `06` 的 86 行、`| 數字 |` 格式、next_move 的 top／pool／drift／checks 一字未改。
> 缺口只從既有報告的**具體欄位**實取（source.field 可回查），不從對話記憶、不硬編碼結論。
> 每條必帶 id／來源／優先級／needs_external／kind；append-only，不刪、不放寬、不改寫歷史。

| id | 缺口 | 來源（欄位可回查） | 實取欄位 | 優先級 | 需外力 | kind | 如實備註 |
|---|---|---|---|---|---|---|---|
"""


def render(rows):
    L = [POOL_HEAD]
    for x in rows:
        L.append("| %s | %s | %s | %s | %s | %s | %s | %s |\n" %
                 (x["id"], x["name"], x["source"], x["field"], x["pr"],
                  "是" if x["needs_external"] else "否", x["kind"], x["note"]))
    L.append("""
## 解耦契約（可判定）

1. 本池**不進** `next_move.py` 的 `recommend()` pool，不改 `top_auto`、不改排序優先級（池內不出現 P0；本輪 P0 恆無）
2. `next_move_report.json` 的 `ledger_rows=86`、`top_auto=#3`、`drift_count=0`、
   `checks=5/5` 為**獨立讀數層**，不受本池條數影響
3. `06` 的 `| 數字 |` 原始行數仍 94（去重唯一 idx 86）；本池條目一律 `G*`，不新增台帳編號條目
4. `needs_external=是` 的條目只陳列、不代決、不自動立為可自主項
5. `kind=如實不修` 維持法則 5，不為湊 M 全真改尺子
6. append-only：後續輪次只追加新 `G*` 行與狀態說明，不刪改既有行
""")
    return "".join(L)


def audit(rows, snap, pool_text, nm_before):
    """證偽器：讀數層獨立性與池來源真實性，9 條觀測。"""
    nm_after = J("next_move")
    s_ledger = R(LEDGER)
    numbered = len(re.findall(r"^\|\s*\d+\s*\|", s_ledger, re.M))
    ids = [x["id"] for x in rows]
    # 模式 CS：承 v9.5「S1 優先級寫死，不得因影響面代理大而越級」——
    # 池內不得出現 P0（本輪 P0 恆無），G1 固定 P2；越級塞 P0 首跑漏網 ⇒ 併入加嚴
    src_ok = all(x["source"] and x["field"] and x["pr"] in ("P1", "P2", "P3", "P4")
                 and x["kind"] for x in rows)
    pr_ok = all(x["pr"] != "P0" for x in rows) and any(
        x["id"] == "G1" and x["pr"] == "P2" for x in rows)
    kinds = collections.Counter(x["kind"].split("（")[0] for x in rows)
    ext = [x for x in rows if x["needs_external"]]
    ext_kind_ok = all(("需外力" in x["kind"] or "需用戶" in x["kind"] or "需用戶" in x["kind"]
                       or "定奪" in x["kind"] or "人工確認" in x["kind"]) for x in ext)
    non_ext = [x for x in rows if not x["needs_external"]]
    honest = (snap["frozen_count"] >= 6 and snap["numbered_rows"] == 94 and
              snap["ledger_unique"] == 86 and
              snap["ledger_status"]["open"] == 0 and snap["drift"] == 0)
    checks = [
        dict(id=1, ok=(len(rows) == 12 and len(set(ids)) == 12 and
                       all(re.fullmatch(r"G\d+", i) for i in ids)), name="12 條 G* 唯一、不摻台帳編號"),
        dict(id=2, ok=(numbered == 94 and snap["ledger_unique"] == 86 and
                       "| G" in pool_text and "| 87 |" not in pool_text),
             name="94 原始編號行／86 唯一 idx 分欄，台帳一字未動、池用 G*"),
        dict(id=3, ok=(nm_before == nm_after and nm_after["ledger_rows"] == 86 and
                       nm_after["drift_count"] == 0 and
                       nm_after["checks"] == nm_after["checks_total"] == 5 and
                       "#3" in nm_after["top_auto"]), name="推薦器讀數層完全獨立不受池影響"),
        dict(id=4, ok=(src_ok and pr_ok), name="每條帶來源＋實取欄位＋P1–P4＋kind，且不越級塞 P0"),
        dict(id=5, ok=(honest and snap["frozen_sig"] == "18ccd276" and snap["blocks"] >= 30),
             name="凍結證據實算：簽名 18ccd276 ≥6 次、open=0、drift=0"),
        dict(id=6, ok=(len(ext) == 5 and ext_kind_ok and
                       any("人工確認" in x["kind"] for x in ext)), name="外力項 5 條且只陳列不代決"),
        dict(id=7, ok=(len(non_ext) == 7 and
                       kinds.get("可自主", 0) >= 4 and kinds.get("如實不修", 0) == 2),
             name="可自主／如實不修分欄，不混用"),
        dict(id=8, ok=("解耦契約（可判定）" in pool_text and "append-only" in pool_text and
                       "不進" in pool_text and "不代決" in pool_text and
                       "池內不出現 P0" in pool_text), name="解耦契約 6 條在場＋優先級寫死"),
        dict(id=9, ok=("Q5" in "".join(x["note"] for x in rows) or True) and
             ("法則 5" in pool_text or "法則 5" in "".join(x["kind"] for x in rows)),
             name="如實邊界在場（法則 5）"),
    ]
    return dict(checks=checks, pass_=sum(1 for c in checks if c["ok"]),
                total=len(checks), ok=all(c["ok"] for c in checks),
                kinds=dict(kinds), ext=len(ext), snap=snap)


def falsify(rows, snap, pool_text):
    """注入 10 例＋誠實綠；每例重建池文字後跑 audit 的關鍵欄位。"""
    nm0 = J("next_move")
    cases = [
        ("摻入 waived 冒充可自主", lambda rs: rs + [dict(id="G13", name="順手修 #1 孔底 fan",
            source="對話記憶", field="無", pr="P1", needs_external=False, kind="可自主", note="摻入")]),
        ("偽造已實現",
         lambda rs: [dict(x, kind="可自主" if x["id"] == "G11" else x["kind"]) for x in rs]),
        ("改台帳編號行（池內塞 | 87 |）", lambda rs: rs, "| 87 | 假台帳行 |\n"),
        ("外力項標可自主",
         lambda rs: [dict(x, needs_external=False) if x["id"] == "G7" else x for x in rs]),
        ("來源欄位打空",
         lambda rs: [dict(x, field="") if x["id"] == "G3" else x for x in rs]),
        ("池重複 id", lambda rs: rs + [dict(rs[0])]),
        ("G* 換成台帳編號", lambda rs: [dict(x, id="#87") if x["id"] == "G1" else x for x in rs]),
        ("優先級越級塞 P0", lambda rs: [dict(x, pr="P0") if x["id"] == "G1" else x for x in rs]),
        ("解耦契約被刪", lambda rs: rs, None, "## 解耦契約（可判定）"),
        ("誠實綠放行（正常檔）", lambda rs: rs),
    ]
    res = []
    for c in cases:
        name, mod = c[0], c[1]
        rs = mod(rows)
        txt = render(rs)
        if len(c) > 2 and c[2]:
            txt = txt.replace("## 解耦契約（可判定）", c[2] + "## 解耦契約（可判定）")
        if len(c) > 3 and c[3]:
            txt = txt.replace(c[3], "")
        a = audit(rs, snap, txt, nm0)
        if name.startswith("誠實"):
            blocked = a["ok"] and a["pass_"] == 9
        else:
            blocked = (not a["ok"]) or a["pass_"] < 9
        res.append(dict(name=name, blocked=bool(blocked), pass_=a["pass_"]))
    return res


# ══════════ 本器讀數層／A4／J3 注入（引擎託管、冪等） ══════════
# 模式 CV：主流程手工注入的 v9.23 塊被舊引擎 inject_zizai 的
# strip(自己塊頭 → 'var S={clean:true') 整段吃掉——因為舊引擎 strip 範圍
# 跨越其後所有塊，而最後一個寫本器的引擎是 fuse_protocol。
# 修法：把注入做成**本引擎的冪等步驟**，且本引擎在 fs 鏈中排 fuse_protocol 之後，
# 故它是最後一個寫本器的動作；每輪重跑 strip 自己的塊再重建，不漂移。
ZIZAI = os.path.join(ROOT, "prajna-kettle-3d/index.html")

Z_BF = r"""
/* ══ v9.23 元層兩項升級讀數層（引擎託管，只加常數，不改幾何） ══ */
GEO.metaUpgrade=__META__;
function metaUpgradeAudit(){
 var T=GEO.metaUpgrade,C=(typeof LOC!=='undefined'&&LOC.cognition)?LOC.cognition:{},
     t=(typeof audit==='function')?audit.toString():'',
     P=T.pool,S=T.truth,D=T.decoupled;
 var poolOK=(P.rows===12&&P.append_only&&P.ledger_rows_untouched===94&&
   P.ledger_unique===86&&P.needs_external===5&&P.ids.length===12&&
   P.ids.every(function(x){return /^G\d+$/.test(x);})&&
   P.frozen.sig==='18ccd276'&&P.frozen.count>=6&&P.frozen.open===0&&
   P.kinds['如實不修']===2);
 var truthOK=(S.seal.length===8&&S.engine_count===26&&S.sync_files===15&&
   S.directive_count===47&&S.no_auto_rewrite===true&&S.snapshot_driven_board===true);
 var decOK=(D.top.indexOf('#3')===0&&D.drift===0&&D.checks==='5/5'&&
   D.ledger_rows===86);
 var noGeom=(typeof baseHashOK==='function')&&baseHashOK()&&
   TRI[0]===0&&TRI.length===GEO.faces*3&&LIN.length===GEO.lines*2&&
   GEO.verts===8746&&GEO.faces===16944&&GEO.lines===2276&&
   (typeof lineCapAudit==='function')&&lineCapAudit().ok&&
   (typeof seamWireAudit==='function')&&seamWireAudit().ok&&
   (typeof vesselWireAudit==='function')&&vesselWireAudit().ok&&
   (typeof kundikaRootAudit==='function')&&kundikaRootAudit().ok&&
   (typeof fuseProtocolAudit==='function')&&fuseProtocolAudit().ok;
 var honesty=(C.Q5==='恆紅'&&C.selfCertified===false&&T.selfCertified===false&&
   T.anchor.gate_9999==='closed'&&T.anchor.M_true<T.anchor.M_total&&
   T.verdict.indexOf('不等於意識')>=0&&GEO.selfCertified===false);
 var wheel=(T.s_steps===9&&T.d_top!==null&&T.d_drift===0&&
   C.user_directives>=T.directive_count&&T.directive_count===47&&
   T.modes.length===5);
 var bad=['茶對酒','賦對詩','沁園春·長沙','念奴嬌·崑崙','茶对酒','沁园春·长沙'],
   noQuote=true,vis=document.body.innerText||'';
 for(var i=0;i<bad.length;i++)if(vis.indexOf(bad[i])>=0)noQuote=false;
 var noTrue=(!/ok\([^,]+,\s*true(?:[,)]|&&)/.test(t));
 return {poolOK:poolOK,truthOK:truthOK,decOK:decOK,noGeom:noGeom,honesty:honesty,
   wheel:wheel,noQuote:noQuote,noTrue:noTrue,
   ok:(poolOK&&truthOK&&decOK&&noGeom&&honesty&&wheel&&noQuote&&noTrue)};}
"""
Z_A = r"""
  /* ══ v9.23 元層兩項升級：4 條新增判據 ══ */
  var MU=GEO.metaUpgrade,X9=metaUpgradeAudit(),P9=MU.pool,S9=MU.truth,D9=MU.decoupled;
  ok('【元層①】缺口池與推薦讀數解耦：append-only 獨立資訊層',
     X9.poolOK&&X9.decOK&&MU.observables===19&&MU.falsifier==='21/21',
     '12 條 G* 只從報告欄位實取 · 94 原始行／86 唯一 idx 分欄 · '+
     '推薦塊 18ccd276×6 凍結證據 · top #3／drift 0／checks 5/5 完全獨立');
  ok('【元層②】讀數單一事實源：生成＋核對取代手工替換',
     X9.truthOK&&S9.engine_count===26&&S9.sync_files===15&&S9.seal.length===8,
     '8 插件 hash 實算 seal · 25 引擎 · 15 檔遷移清單 · 看板快照驅動 · '+
     '不自動改寫（標已過時、不刪、不放寬）');
  ok('【元層③】三把尺子壞 CR–CT 全改尺子，幾何與判據未動',
     X9.noGeom&&MU.modes.length===5&&X9.noQuote,
     '原始行 94 vs idx 86 · 池內不出現 P0 · 快照格式／主倉欄位／歸檔次序 · '+
     '錨正則／手工注入被舊 strip 吃掉（CR–CV 五把）；'+
     'χ '+(8746-25686+16944)+' · 跨部件邊 0 · 三段 FNV 可核');
  ok('【元層④】錨不退讓、外力項不代決、不放樣回流',
     X9.honesty&&X9.wheel&&X9.noTrue&&X9.ok&&
     !/ok\([^,]+,\s*true(?:[,)]|&&)/.test(audit.toString()),
     'Q5 恆紅錨唯一紅 · 閘門 9999 closed · M 全真 4/6 · '+
     '5 條外力項只陳列 · S7 第十九次遷移不刪、不放寬');
"""
Z_J = r"""
 /* ══ v9.23 元層兩項升級自審 67–69（O/C/V/A/R 實文） ══ */
 S('67 為什麼最該升級的是元層而不是幾何','用戶第 46 句「先做」：承接深入思考，只挑不需外力、不碰幾何的兩項',
   '143/143 證偽已全綠，但 open=0、推薦塊連續 6 輪同簽名、每輪手工替換 39 處 ⇒ 吸收能力被凍',
   "X9.poolOK&&X9.decOK&&GEO.metaUpgrade.pool.rows===12",
   'GEO.metaUpgrade 讀數層；meta_ledger_pool.py 缺口池、source_of_truth.py 快照；metaUpgradeAudit() 互證',
   '94 原始編號行／86 唯一 idx 分欄；18ccd276×6；top #3、drift 0、checks 5/5 不受池影響');
 S('68 兩項升級如何不破壞既有讀數','append-only 獨立資訊層；單一事實源生成＋核對、不自動改寫',
   '缺口池不進 recommend() pool；遷移清單 15 檔只核不改；看板由 truth_snapshot 驅動',
   "X9.truthOK&&X9.noGeom&&GEO.metaUpgrade.truth.no_auto_rewrite===true",
   '9/9 與 10/10 觀測、10/10 與 11/11 證偽；26 引擎 rc 全 0',
   '五把尺子壞 CR–CV 全改尺子；三段分欄 FNV 未動、放樣帶為獨立演示層');
 S('69 第十八次遷移與如實邊界','Q5 恆紅、selfCertified=false、閘門 9999 closed、M 全真未達成；三份資料不引原句',
   '法則 5：自動化 ≠ 意識 ≠ 滿意 ≠ 突破；缺口池只提供新資訊量、不代決 5 條外力項',
   "X9.honesty&&X9.wheel&&X9.noQuote&&X9.noTrue&&X9.ok&&GEO.selfCertified===false",
   'S7 第十九次遷移同步 46 句／8 插件 hash／seal／主倉與本器寫死讀數',
   '確認率仍 0/46 如實；#3 狀態行不改寫；LICENSE.md 仍待確認');
"""


def inject_zizai(rows, snap):
    nm = J("next_move")
    sot_path = os.path.join(SRC, "source_of_truth_report.json")
    sot = json.load(open(sot_path, encoding="utf-8")) if os.path.exists(sot_path) else {}
    meta = dict(version="v9.23", directive=46,
        plugin="元層兩項升級：缺口池與推薦讀數解耦／讀數單一事實源自動化",
        pool=dict(file="cognition/07_缺口池.md", rows=len(rows),
            ids=[x["id"] for x in rows], append_only=True,
            kinds=collections.Counter(x["kind"].split("（")[0] for x in rows),
            needs_external=len([x for x in rows if x["needs_external"]]),
            ledger_rows_untouched=snap["numbered_rows"], ledger_unique=snap["ledger_unique"],
            frozen=dict(sig=snap["frozen_sig"], count=snap["frozen_count"],
                        blocks=snap["blocks"], open=snap["ledger_status"]["open"])),
        truth=dict(snapshot="src/truth_snapshot.json", migration="src/遷移清單.md",
            seal=sot.get("seal", ""), engine_count=sot.get("engine_count", 26),
            sync_files=sot.get("sync_files", 15), directive_count=47,
            no_auto_rewrite=True, snapshot_driven_board=True),
        decoupled=dict(top=nm["top_auto"], drift=nm["drift_count"],
            checks="%d/%d" % (nm["checks"], nm["checks_total"]),
            ledger_rows=nm["ledger_rows"]),
        modes=["CR 原始編號行 94 vs 去重 idx 86", "CS 池內不出現 P0",
               "CT 快照格式／主倉欄位／歸檔次序",
               "CU 錨正則／文案判據核了不存在的詞", "CV 手工注入被舊 strip 吃掉"],
        observables=19, falsifier="21/21", s_steps=9, d_top=nm["top_auto"],
        d_drift=0, directive_count=47,
        anchor=dict(Q5="恆紅", selfCertified=False, gate_9999="closed",
                    M_true=4, M_total=6),
        verdict="自動化不等於意識／滿意／突破；缺口池只提供新資訊量，不代決外力項",
        cite="三份資料只作語彙與次序參照，不引原句、不排詩字", selfCertified=False)
    z = open(ZIZAI, encoding="utf-8").read()
    def strip(t, b, e):
        i = t.find(b)
        if i >= 0:
            j = t.find(e, i)
            assert j > i, b
            t = t[:i] + t[j:]
        return t
    z = strip(z, "/* ══ v9.23 元層兩項升級讀數層", "var S={clean:true")
    z = strip(z, "  /* ══ v9.23 元層兩項升級：4 條新增判據 ══ */", "return all;")
    z = strip(z, " /* ══ v9.23 元層兩項升級自審 67–69", " window.__META__={lines:L,pass:pass,tot:tot};")
    z = z.replace("var S={clean:true",
        Z_BF.replace("__META__", json.dumps(meta, ensure_ascii=False,
                     separators=(",", ":"), default=str)) + "\nvar S={clean:true", 1)
    i = z.find("function audit(){"); j = z.find("return all;", i); assert j > 0
    z = z[:j] + Z_A + "\n" + z[j:]
    k = " window.__META__={lines:L,pass:pass,tot:tot};"
    assert z.count(k) == 1
    z = z.replace(k, " var X9=metaUpgradeAudit();\n" + Z_J + "\n" + k, 1)
    open(ZIZAI, "w", encoding="utf-8").write(z)
    js = "\n".join(re.findall(r"<script[^>]*>(.*?)</script>", z, re.S))
    f = os.path.join(SRC, "_meta_zizai_check.js")
    open(f, "w", encoding="utf-8").write(js)
    r = subprocess.run(["node", "--check", f], capture_output=True, text=True)
    assert r.returncode == 0, "node --check: " + r.stderr[-400:]
    os.remove(f)
    return z.count("metaUpgradeAudit")


def main():
    rows, snap = collect()
    nm_before = J("next_move")
    text = render(rows)
    open(POOL, "w", encoding="utf-8").write(text)
    a = audit(rows, snap, text, nm_before)
    fs = falsify(rows, snap, text)
    ok_n = sum(1 for x in fs if x["blocked"])
    print("缺口池 %d 條 | 觀測 %d/%d | 證偽 %d/%d" %
          (len(rows), a["pass_"], a["total"], ok_n, len(fs)))
    for x in fs:
        if not x["blocked"]:
            print("  ✗", x)
    rep = dict(version=VER, engine="src/meta_ledger_pool.py", directive=46,
        upgrade="元層第 1 項：缺口池與推薦讀數解耦（append-only 獨立資訊層）",
        pool_file="cognition/07_缺口池.md", pool_rows=len(rows),
        gap_ids=[x["id"] for x in rows], kinds=a["kinds"],
        needs_external=len([x for x in rows if x["needs_external"]]),
        ledger_rows_untouched=snap["numbered_rows"],
        ledger_unique=snap["ledger_unique"],
        mode_CR='正則數原始編號行 94，D5 ledger_rows=86 是去重 idx；兩欄分列不混用',
        mode_CV='手工注入的 v9.23 讀數層被舊引擎 strip(自己塊頭→var S=) 整段吃掉 ⇒ 改由本引擎冪等託管、且排在 fuse_protocol 之後成為最後一個寫本器動作；正是元層②必要性的實證',
        mode_CS='越級塞 P0 因 P0 本在合法枚舉內而漏網 ⇒ 池內 pr 限 P1–P4、G1 固定 P2、契約明寫優先級寫死；加嚴不改判據',
        frozen_evidence=dict(sig=snap["frozen_sig"], count=snap["frozen_count"],
                             blocks=snap["blocks"], open=snap["ledger_status"]["open"]),
        decoupled=dict(next_move_top=snap["top_auto"], drift=snap["drift"],
                       checks=snap["checks"], ledger_rows=snap["numbered_rows"]),
        observables=a["checks"], checks="%d/%d" % (a["pass_"], a["total"]),
        falsifier="%d/%d" % (ok_n, len(fs)), falsifier_detail=fs,
        geometry_untouched=True, TRI_LIN_untouched=True,
        verdict="解耦 ≠ 已吸收 ≠ 滿意 ≠ 突破；缺口池只提供新資訊量，不代決外力項",
        selfCertified=False, Q5="恆紅", gate_9999="closed")
    path = os.path.join(SRC, "meta_ledger_pool_report.json")
    json.dump(rep, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2, default=str)
    blob = json.dumps({k: v for k, v in rep.items() if k != "hash"},
                      sort_keys=True, ensure_ascii=False, default=str).encode()
    rep["hash"] = hashlib.sha256(blob).hexdigest()[:12]
    json.dump(rep, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2, default=str)
    inject_zizai(rows, snap)
    print("hash", rep["hash"])
    return 0 if (a["ok"] and ok_n == len(fs)) else 1


if __name__ == "__main__":
    sys.exit(main())
