#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
D6 · 判據血緣圖（B4/B5 觸發）
可視化「幾何改動 → 哪些判據失效 → 如何遷移」，標已過時。

共用 `ruler_guard.py` 的 CRITERIA 作**唯一註冊資料源**，不另立一套名冊；
節點分「已註冊」與「血緣補充（未註冊）」兩類，覆蓋率如實報，不美化。

法源：cognition/02 S7（失效判據 = 改寫 + 標已過時，不刪、不放寬）、
      cognition/04 D6 驗收「每次遷移有邊可追」
"""
import hashlib
import importlib.util
import json
import os
import sys

VERSION = "v9.2"
ROOT = os.environ.get("GUARD_ROOT", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "src")
CHRON = os.path.join(ROOT, "cognition/05_迭代编年_翻案与证伪全账.md")
PAGE = os.path.join(ROOT, "index.html")

# 唯一註冊資料源：D1 插件
spec = importlib.util.spec_from_file_location("rg", os.path.join(OUT, "ruler_guard.py"))
rg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rg)
REGISTERED = [c["name"] for c in rg.CRITERIA]

# 真實遷移事件：version / 幾何或系統改動 / 受影響判據 / 遷移動作 / 證據錨
# evidence 必須能在編年或頁面註釋裡檢到，否則該邊「證據缺失」報紅
EDGES = [
    dict(v="v6.6", change="貼合裙由投影補丁升級為根部開口落在壺身曲面",
         affected=["根部圓弧過渡（結合處非方形）"], action="貼合判據改寫標已過時",
         evidence="貼合判據改寫標已過時"),
    dict(v="v6.8", change="換生成範式：旋轉掃掠管 → 四邊形直紋放樣",
         affected=["母線嚴格直線", "端口 x 口徑", "貼合裙前三環"],
         action="三條舊判據改寫並標已過時，不放寬閾值", evidence="模式 K"),
    dict(v="v6.9", change="外圓內方：撤回菱尖外推、外壁回圓截面",
         affected=["無菱尖外推（不創作）", "端口外框與內孔同為圓角方"],
         action="portalOuterRound 遷移為根部圓邊界貼合", evidence="FORM_LAW"),
    dict(v="v7.0", change="端口壁厚均勻化 + 壺鈕剖面重建",
         affected=["口沿壁厚均勻度", "壺鈕收頸與外撇足"],
         action="新增 5 個頂點實算函式，A 56→62", evidence="收頸"),
    dict(v="v7.4", change="水洗改为逐行 50 点实测剖面（圆滑鼓棱）",
         affected=["母線嚴格直線殘差", "銳棱斜率異號", "器高 mm 換算"],
         action="三條 v7.3 判據改寫標已過時", evidence="改寫並標已過時"),
    dict(v="v8.5", change="第三類幾何 HTML 上線，渲染器 link 失敗但頂點判據全綠",
         affected=["渲染器 LINK_STATUS"], action="新增第 17 條 A 斷言",
         evidence="模式 J"),
    dict(v="v8.6", change="壺嘴楔形收斂直紋 + 端口硬錨",
         affected=["端口 x 口徑", "貼合偏差", "TEA-01 俯視 180° 對穿"],
         action="投影換算烘 alignPx、寫死常數改讀 2.000", evidence="判據遷移"),
    dict(v="v9.1", change="D1 插件落地，candidates_status 語義改變",
         affected=["法條層就位", "躬身憑證與閘門"],
         action="改寫為更嚴條件 + guard 憑證在場，標已過時",
         evidence="candidates_status"),  # 首版用「S7 遷移」，編年實寫「S7 迁移」⇒ 簡繁口徑錯（尺子壞），改錨不改邊
]


def evidence_text():
    return (open(CHRON, encoding="utf-8").read() + "\n" +
            open(PAGE, encoding="utf-8").read())


def classify(name):
    """節點是否已在 D1 註冊表；用 substring 雙向匹配容忍繁簡／括號差異。"""
    for r in REGISTERED:
        a = r.split("（")[0].strip()
        b = name.split("（")[0].strip()
        if a and b and (a in name or b in r or a == b):
            return True
    return False


def edge_check(edges, text):
    rows = []
    for i, e in enumerate(edges, 1):
        ok = e["evidence"] in text
        rows.append(dict(idx=i, v=e["v"], change=e["change"],
                         affected=e["affected"], action=e["action"],
                         evidence=e["evidence"], evidence_ok=ok,
                         registered=[classify(x) for x in e["affected"]]))
    return rows


def detect_missing(rows, expected):
    """漏邊檢測：少一條邊、或任一邊證據缺失 ⇒ 報紅（不放寬成「差不多就行」）"""
    return len(rows) != expected or any(not r["evidence_ok"] for r in rows)


def falsify(text):
    checks = []
    # 假紅 1：故意漏掉最後一條邊
    rows = edge_check(EDGES[:-1], text)
    checks.append(dict(name="漏邊必報", injected="刪去 v9.1 遷移邊",
                       blocked=detect_missing(rows, len(EDGES))))
    # 假紅 2：捏造一條沒發生過的遷移（證據錨不存在）
    forged = EDGES + [dict(v="v9.9", change="不存在的改動", affected=["不存在判據"],
                           action="無", evidence="__FORGED_EVIDENCE_XYZ__")]
    rows2 = edge_check(forged, text)
    checks.append(dict(name="偽造遷移邊必報", injected="證據錨 __FORGED_EVIDENCE_XYZ__",
                       blocked=detect_missing(rows2, len(EDGES))))
    # 假紅 3：把註冊表清空，覆蓋率必須掉到 0 且被看見
    global REGISTERED
    keep = REGISTERED
    REGISTERED = []
    cov0 = sum(1 for r in edge_check(EDGES, text) for x in r["registered"] if x)
    REGISTERED = keep
    checks.append(dict(name="註冊表為血緣唯一源", injected="清空 CRITERIA",
                       blocked=cov0 == 0))
    # 誠實綠：完整邊集應 0 缺失
    full = edge_check(EDGES, text)
    checks.append(dict(name="誠實綠放行", injected="完整 %d 條真實邊" % len(EDGES),
                       blocked=not detect_missing(full, len(EDGES))))
    return checks, full


def main():
    text = evidence_text()
    checks, rows = falsify(text)
    n_aff = sum(len(r["affected"]) for r in rows)
    n_reg = sum(sum(1 for x in r["registered"] if x) for r in rows)
    cov = round(n_reg / n_aff, 4)
    nodes = sorted({x for r in rows for x in r["affected"]})
    payload = dict(version=VERSION, edges=len(rows), affected_total=n_aff,
                   affected_registered=n_reg, coverage=cov,
                   nodes=len(nodes), registered_source="ruler_guard.py CRITERIA",
                   registered_count=len(REGISTERED),
                   evidence_ok=sum(1 for r in rows if r["evidence_ok"]),
                   checks=sum(1 for c in checks if c["blocked"]),
                   checks_total=len(checks),
                   coverage_note="註冊表僅 12 條代表項，血緣補充節點如實標未註冊",
                   D6="已實現（本輪）", selfCertified=False, Q5="恆紅")
    blob = json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")
    payload["hash"] = hashlib.sha256(blob).hexdigest()[:12]

    rep = dict(payload, edge_rows=rows, checks_detail=checks, nodes=nodes)
    with open(os.path.join(OUT, "lineage_report.json"), "w", encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, indent=2)

    L = ["# D6 · 判據血緣圖實跑報告", "",
         "## 結論", "",
         "- **%d 條真實遷移邊**，全部證據錨可在 `cognition/05` 或頁面註釋檢到（%d/%d）" %
         (len(rows), payload["evidence_ok"], len(rows)),
         "- 涉及 **%d** 個判據節點，其中 **%d** 個已在 D1 註冊表 → 覆蓋率 **%.1f%%**" %
         (len(nodes), n_reg, 100 * cov),
         "- 註冊表只收 12 條代表項，其餘為**血緣補充節點（未註冊）**，如實標，不美化覆蓋率",
         "- 證偽器 **%d/%d**：漏邊／偽造邊／清空註冊表全攔下，完整邊集放行" %
         (payload["checks"], payload["checks_total"]),
         "- 摘要 hash `%s`｜共用 `ruler_guard.py` 的 `CRITERIA`，不另立名冊" % payload["hash"], "",
         "## 血緣邊（幾何改動 → 失效判據 → 遷移動作）", "",
         "| 版本 | 改動 | 受影響判據 | 動作 | 證據 |", "|---|---|---|---|---|"]
    for r in rows:
        aff = "、".join(("%s%s" % ("〔註冊〕" if ok else "〔未註冊〕", x))
                       for x, ok in zip(r["affected"], r["registered"]))
        L.append("| %s | %s | %s | %s | %s |" %
                 (r["v"], r["change"][:40], aff, r["action"][:40],
                  "✓" if r["evidence_ok"] else "✗ 缺失"))
    L += ["", "## 證偽器", "", "| 判據 | 注入 | 結果 |", "|---|---|---|"]
    for c in checks:
        L.append("| %s | %s | %s |" % (c["name"], c["injected"],
                                      "✓" if c["blocked"] else "✗"))
    L += ["", "## 邊界", "",
          "- 血緣邊由人工從編年／頁面註釋立詞，**不是自動從 diff 發現遷移**；",
          "  自動發現屬 D2 觀測器可插拔／D7 自指導執行器，仍未實現",
          "- 覆蓋率 %.1f%% 是真實缺口：D1 註冊表可據本圖擴充，不改閾值、不刪斷言" % (100 * cov),
          "- S7 鐵律在圖上的體現：每條邊的動作都是「改寫＋標已過時」，無一條是「刪除／放寬」",
          "- 三份資料只作語彙與次序參照，不引原句、不排詩字", ""]
    with open(os.path.join(OUT, "判据血缘图报告.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    print("\n未註冊節點:", [x for x in nodes if not classify(x)])
    return 0 if (payload["checks"] == payload["checks_total"]
                 and payload["evidence_ok"] == len(rows)) else 1


if __name__ == "__main__":
    sys.exit(main())
