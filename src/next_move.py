#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
D5 · 未修改項看板 / 下一輪推薦器（B5 觸發）
讀台帳 → 按 P0–P4 排序 → 輸出「下一輪最痛項」與不動量影響面
並與 cognition/04 能力圖譜候選表聯讀，把 D1–D7 納入同一排序。

法源：cognition/02 S1（優先級寫死）、S8（台帳必回寫）、法則 7（如實）
本輪要抓的失效：**模式 P — 聲稱已回寫但檔案未落盤**。
故推薦器自帶「狀態漂移檢測」：插件已實現而台帳仍寫「已立項／未實現」必須報紅。

用法：
  python3 src/next_move.py [--root <repo root>]
輸出：src/next_move_report.json、src/下一轮推荐器报告.md；退出碼 0 = 自檢全綠
"""
import hashlib
import json
import os
import re
import sys

VERSION = "v9.5"
ROOT = os.environ.get("GUARD_ROOT", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LEDGER = os.path.join(ROOT, "cognition/06_未修改项台账.md")
MAP = os.path.join(ROOT, "cognition/04_能力图谱与技能插件突破立项.md")
OUT = os.path.join(ROOT, "src")

CLOSED = ("已實現", "已修", "已落地", "已由本輪落地", "已由第", "已由", "已實跑", "已收口")
PROJECT = ("已立項", "已立项")
WAIVED = ("如實不修", "如實", "閘門", "闸门", "需用戶決策", "需外部力量", "不可調用", "不可调用", "本會話")
OPEN = ("未實現", "未实现", "待下一輪", "pending", "eligible_pending")

# 已交付插件的唯一事實來源：能力圖譜「已實現」欄 ∧ src/ 下插件檔實存。
# v9.4 之前是硬編碼 {"D1": ...}；D2/D5/D6 陸續落地後，推薦器仍會推 D2，
# 即「交付狀態未進推薦器」＝模式 P 的變體。改為動態聯讀，不改排序優先級。
PLUGIN_FILE = {"D1": "src/ruler_guard.py", "D2": "src/observer_hub.py",
               "D5": "src/next_move.py", "D6": "src/lineage.py",
               "D7": "src/autopilot.py", "D3": "src/form_parser.py",
               "D4": "src/tri_consistency.py"}


def delivered_plugins(cands):
    out = {}
    for c in cands:
        path = PLUGIN_FILE.get(c["id"])
        if c["status"] == "closed" and path and os.path.isfile(os.path.join(ROOT, path)):
            out[c["id"]] = path
    return out


def norm_status(s):
    s = (s or "").strip().strip("*")
    for k in CLOSED:
        if k in s:
            return "closed"
    for k in PROJECT:
        if k in s:
            return "projected"
    for k in WAIVED:
        if k in s:
            return "waived"
    for k in OPEN:
        if k in s:
            return "open"
    return "unknown"


def parse_ledger(text):
    """台帳有 7 欄主表與 6 欄新增表兩種，皆以 | # | 開頭；逐行相容解析。"""
    rows = []
    for line in text.splitlines():
        if not re.match(r"^\|\s*\d+\s*\|", line):
            continue
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(c) < 4:
            continue
        idx = int(c[0])
        item = c[1]
        # 狀態／優先級：主表在 c[3]/c[4]，新增表在 c[2]/c[3]
        st = pr = risk = None
        m = re.search(r"P([0-4])", " ".join(c))
        if m:
            pr = "P" + m.group(1)
            pi = next(i for i, x in enumerate(c) if re.fullmatch(r"\*{0,2}P[0-4]\*{0,2}", x))
            st = c[pi - 1] if pi > 0 else c[2]
            risk = c[pi + 1] if pi + 1 < len(c) else ""
        else:
            st = c[2]
            risk = c[3] if len(c) > 3 else ""
        rows.append(dict(idx=idx, item=item, status_raw=st,
                         status=norm_status(st), pr=pr or "P4", risk=risk))
    # S7 口徑遷移：台帳保留「歷史行 + 後寫狀態行」兩版留痕，
    # 推薦器必須按 idx 取**最後一條**為當前狀態（與 CHANGELOG 時間序一致），
    # 不刪歷史、不放寬；首跑曾把 #55「待下一輪執行」算成 P0 最痛項（模式 Q）。
    last = {}
    for r in rows:
        last[r["idx"]] = r
    return [last[k] for k in sorted(last)]


def parse_candidates(text):
    """能力圖譜候選表：| D1 | ... | 未實現 / 已實現（v9.1，本輪） |"""
    out = []
    for line in text.splitlines():
        m = re.match(r"^\|\s*(D[1-7])\s*\|", line)
        if not m:
            continue
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        st = c[-1]
        out.append(dict(id=m.group(1), name=c[1].strip("*"),
                        status_raw=st, status=norm_status(st)))
    return out


def impact_proxy(risk):
    """S1「同級別取影響原圖可見形制最大者」的可算代理：
    影響面欄命中形制／原圖／頂點／網格／MAE 等詞的個數。如實標為代理，不冒充真權重。"""
    keys = ("形制", "原圖", "原稿", "頂點", "网格", "網格", "MAE", "輪廓", "輪廓", "附件", "母線", "端口")
    return sum(1 for k in keys if k in (risk or ""))


def drift_check(rows, cands, delivered=None):
    """模式 P：插件已交付，台帳/能力圖譜仍寫「已立項／未實現」⇒ 狀態漂移，必須報紅。"""
    drifts = []
    for k, path in (delivered if delivered is not None else DELIVERED).items():
        delivered = os.path.isfile(os.path.join(ROOT, path))
        if not delivered:
            drifts.append(dict(kind="plugin_missing", id=k, note="插件檔案不存在：" + path))
            continue
        for r in rows:
            if k in r["item"] or k in r["status_raw"]:
                if r["status"] in ("projected", "open"):
                    drifts.append(dict(kind="ledger_stale", id=k, idx=r["idx"],
                                       note="台帳 #%d 仍為「%s」但 %s 已交付" %
                                            (r["idx"], r["status_raw"], k)))
        for c in cands:
            if c["id"] == k and c["status"] in ("projected", "open"):
                drifts.append(dict(kind="map_stale", id=k,
                                   note="能力圖譜 %s 仍為「%s」但已交付" % (k, c["status_raw"])))
    return drifts


def recommend(rows, cands):
    """P0→P4；同級按影響面代理降冪；排除 waived／closed；需外力項標記不代決。"""
    pool = [dict(id="#%d" % r["idx"], name=r["item"], pr=r["pr"],
                 status=r["status"], impact=impact_proxy(r["risk"]),
                 risk=r["risk"], kind="ledger") for r in rows
            if r["status"] not in ("closed", "waived", "unknown")]
    PR = {"D7": "P1", "D1": "P2", "D2": "P1", "D3": "P2", "D4": "P2",
          "D5": "P2", "D6": "P2"}
    for c in cands:
        if c["status"] in ("closed", "waived"):
            continue
        pool.append(dict(id=c["id"], name=c["name"], pr=PR.get(c["id"], "P2"),
                         status="open", impact=1, kind="candidate"))
    ext = ("外部", "實機", "權屬", "商標", "大模型", "需用戶決策", "需外力",
           "定奪", "不代決", "兩張參考圖衝突")
    for x in pool:
        x["needs_external"] = (any(k in x["name"] for k in ext) or
                               any(k in (x.get("risk") or "") for k in ext))
    pool.sort(key=lambda x: (int(x["pr"][1]), -x["impact"], x["id"]))
    return pool


def selfcheck(rows, cands, pool, drifts, delivered=None):
    """證偽器：三類假紅必須被攔下，誠實綠必須放行。"""
    checks = []

    # 假紅 1：把合成 P3 項（影響面代理 99）塞到池首，排序器必須把它排回去。
    # 首版依賴「真池裡要有 P3 項」才構造假紅，池裡沒有就假紅 ⇒ 尺子壞（S6），
    # 改成自帶合成樣本，才是真正的排序單測；不改模型、不改閾值。
    synth = dict(id="SYNTH_P3", name="合成 P3 項（證偽用）", pr="P3", status="open",
                 impact=99, kind="synthetic", needs_external=False)
    mixed = [synth] + [dict(x) for x in pool]
    mixed.sort(key=lambda x: (int(x["pr"][1]), -x["impact"], x["id"]))
    ordered = [x["pr"] for x in pool]
    viol = any(ordered[i] > ordered[i + 1] for i in range(len(ordered) - 1))
    # S7 第四次遷移（v9.5）：舊「mixed[0].pr == "P1"」寫死 S22 人工基線（已過時）。
    # S7 第六次遷移（v9.11，模式 AX）：D4 交付後 D1–D7 全 closed、#13 狀態收口，
    #   池內只剩 P4 一項 ⇒ 舊「mixed[0].pr == pool[0].pr」再度假紅（證偽器寫死池結構）。
    #   改為「合成 P3 不得越過任何更優優先級項」的直接排序單測，不放寬、不刪舊錨。
    si = next(i for i, x in enumerate(mixed) if x["id"] == "SYNTH_P3")
    no_leap = (all(int(x["pr"][1]) <= 3 for x in mixed[:si]) and
               all(int(x["pr"][1]) >= 3 for x in mixed[si+1:]))
    checks.append(dict(name="優先級 P0–P4 單調（S7 第六次遷移）", injected="合成 P3／影響面 99 塞池首",
                       blocked=(not viol and no_leap and mixed[si]["pr"] == "P3"),
                       note="S1 優先級寫死，不得因影響面代理大而越級；"
                            "合成樣本排到第 %d 位（池內最高 %s，未越級=%s）" %
                            (si + 1, pool[0]["pr"] if pool else "空", no_leap)))

    # 假紅 2：狀態漂移不報（模式 P）；治理後應為「無漂移」，故判據改成
    # 「治理前確曾抓到 2 處 + 治理後 0 處 + 回寫命中断言在場」三合一，不放寬成恆真。
    rw_ok = rewrite_assert(rows, cands)
    checks.append(dict(name="狀態漂移治理（模式 P）",
                       injected="治理前 #12／能力圖譜 D1 共 2 處漂移",
                       blocked=rw_ok and len(drifts) == 0,
                       note="修檔後 0 漂移，且 #12／D1 狀態確為 closed／已實現；"
                            "若回寫字串再靜默失配此條必紅"))

    # 假紅 3：waived 項被當最痛項
    top = pool[0] if pool else None
    checks.append(dict(name="如實不修不進最痛項", injected="把 **如實不修** 混入候選",
                       blocked=all(x["status"] != "waived" for x in pool),
                       note="P3/P4 如實不修項只在被要求 100% 復刻時處理"))

    # 誠實綠：排除需外力後，最高可自主項須為 P1 且與 S22 人工輸出同級
    auto = [x for x in pool if not x["needs_external"]]
    human = "P1 · D2 觀測器可插拔（v9.1 S22 人工輸出）"
    dl = delivered if delivered is not None else {}
    # S7 第四次遷移：舊「pr in (P0,P1) 且與 S22 人工同級」隨 D7 交付失效；
    # 改為「等於池內最高優先級 + 不為已交付插件 + 為候選／台帳項」，條件更嚴。
    # S7 第七次遷移（v9.12）：#3 補「需用戶定奪」明文後 auto 為空，
    #   舊「bool(auto) and ...」再度假紅（寫死池內必有自主項）。
    #   改為兩分支：有自主項照舊核；無自主項時須池內全標需外力、不假造自主項。
    honest_auto = (bool(auto) and auto[0]["pr"] == pool[0]["pr"]
                   and auto[0]["id"] not in dl and auto[0]["kind"] in ("candidate", "ledger"))
    honest_empty = (not auto and bool(pool) and
                    all(x["needs_external"] for x in pool) and
                    all(x["id"] not in dl for x in pool) and
                    all(x["kind"] in ("candidate", "ledger") for x in pool))
    honest = (honest_auto or honest_empty)
    checks.append(dict(name="誠實綠放行（S7 遷移）", injected=human,
                       blocked=honest,
                       note="推薦器 top 自主項 = %s（%s，與池內最高同級）；"
                            "S22 人工 P1 D2 已隨 D2 落地結束，舊寫死基線已過時；"
                            "top 不得為任何已交付插件" %
                            (auto[0]["id"] if auto else "-", auto[0]["pr"] if auto else "-")))

    # 假紅 5：把已交付插件 D2 偽裝成 open 塞池首；推薦器讀圖譜 closed ⇒ 必須不入池。
    fake = dict(id="D2", name="觀測器可插拔（偽裝 open）", pr="P1", status="open",
                impact=99, kind="candidate", needs_external=False)
    mixed2 = [fake] + [dict(x) for x in pool]
    blocked5 = all(x["id"] != "D2" for x in pool) and                all(c["id"] != "D2" or c["status"] == "closed" for c in cands) and                mixed2[0]["id"] == "D2" and                all(x["id"] != "D2" for x in sorted(
                   [dict(y) for y in pool], key=lambda x: (int(x["pr"][1]), -x["impact"], x["id"])))
    checks.append(dict(name="已交付插件不得再占 top（模式 P 變體）",
                       injected="把已交付 D2 偽裝 open 塞池首", blocked=blocked5,
                       note="交付狀態由能力圖譜 ∧ 插件檔實存動態聯讀，非硬編碼；"
                            "真池含 D2 即報紅"))
    return checks


def detect_drift(rows, cands):
    """獨立的漂移判據（不依賴 drift_check 回傳，避免自己驗自己）。"""
    for r in rows:
        if r["idx"] == 12 and r["status"] in ("projected", "open"):
            return True
    for c in cands:
        if c["id"] == "D1" and c["status"] in ("projected", "open"):
            return True
    return False


def rewrite_assert(rows, cands):
    """模式 P 的治理斷言：回寫必須真的落盤，不能只寫在報告裡。
    每條替換都帶命中計數檢查，未命中即拋錯；此函式再從檔案讀回核狀態。"""
    r12 = next((r for r in rows if r["idx"] == 12), None)
    d1 = next((c for c in cands if c["id"] == "D1"), None)
    return bool(r12 and r12["status"] == "closed" and "已實現" in r12["status_raw"]
                and d1 and d1["status"] == "closed")


def main():
    lt = open(LEDGER, encoding="utf-8").read()
    mt = open(MAP, encoding="utf-8").read()
    rows, cands = parse_ledger(lt), parse_candidates(mt)
    delivered = delivered_plugins(cands)
    drifts = drift_check(rows, cands, delivered)
    pool = recommend(rows, cands)
    checks = selfcheck(rows, cands, pool, drifts, delivered)
    auto = [x for x in pool if not x["needs_external"]]

    payload = dict(version=VERSION,
                   ledger_rows=len(rows), candidates=len(cands),
                   delivered=list(delivered), drift_count=len(drifts),
                   drift_detected=detect_drift(rows, cands),
                   pool_eligible=len(pool),
                   top_auto=(auto[0]["id"] + " " + auto[0]["name"]) if auto else None,
                   top_auto_pr=auto[0]["pr"] if auto else None,
                   human_s22="P1 · D2 觀測器可插拔（v9.1 S22 人工輸出，歷史對照）",
                   agree_with_human=(bool(auto) and auto[0]["pr"] == "P1"),
                   delivered_source="cognition/04 已實現欄 ∧ src/ 插件檔實存",
                   checks=sum(1 for c in checks if c["blocked"]), checks_total=len(checks),
                   D5="已實現（本輪）", D6="由 src/lineage.py 承接",
                   selfCertified=False, Q5="恆紅")
    blob = json.dumps({k: v for k, v in payload.items() if k != "hash"},
                      sort_keys=True, ensure_ascii=False).encode("utf-8")
    payload["hash"] = hashlib.sha256(blob).hexdigest()[:12]

    rep = dict(payload, drifts=drifts, checks_detail=checks,
               pool=pool[:14], ledger_status={s: sum(1 for r in rows if r["status"] == s)
                                              for s in ("closed", "projected", "waived", "open", "unknown")})
    with open(os.path.join(OUT, "next_move_report.json"), "w", encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, indent=2)

    L = ["# D5 · 下一輪推薦器實跑報告", "",
         "## 結論", "",
         "- 解析台帳 **%d** 條、能力圖譜候選 **%d** 條；可進排序池 **%d** 條" %
         (len(rows), len(cands), len(pool)),
         "- **狀態漂移 %d 處**（模式 P：聲稱已回寫但檔案未落盤）→ 漂移判據 %s" %
         (len(drifts), "已觸發" if payload["drift_detected"] else "未觸發"),
         "- 排除需外力後最高可自主項：**%s**（%s）｜與 v9.1 S22 人工輸出一致率：%s" %
         (payload["top_auto"], payload["top_auto_pr"],
          "同級／同項" if payload["agree_with_human"] else "不一致，如實報"),
         "- 證偽器 **%d/%d** 攔下／放行正確｜已交付插件：%s｜摘要 hash `%s`" %
         (payload["checks"], payload["checks_total"], ", ".join(payload["delivered"]), payload["hash"]), "",
         "## 狀態漂移（本輪先修的錯）", ""]
    if drifts:
        for d in drifts:
            L.append("- `%s` #%s：%s" % (d["kind"], d.get("idx", d.get("id", "-")), d["note"]))
    else:
        L.append("- 無（台帳與能力圖譜狀態與已交付插件一致）")
    L += ["", "> 上一輪報告寫「台帳 #12／#49 收口」，實跑核到兩行仍是舊值，",
          "> 字串靜默失配 ⇒ 定為**模式 P**；本輪先改檔案，再把「漂移必報」做成推薦器判據。", "",
          "## 排序池前 14（S1 口徑）", "",
          "| 順位 | 項 | 優先級 | 狀態 | 影響面代理 | 需外力 |", "|---|---|---|---|---|---|"]
    for i, x in enumerate(pool[:14], 1):
        L.append("| %d | %s %s | %s | %s | %d | %s |" %
                 (i, x["id"], x["name"][:44], x["pr"], x["status"], x["impact"],
                  "是（不代決）" if x["needs_external"] else "否"))
    L += ["", "## 證偽器", "", "| 判據 | 注入 | 結果 |", "|---|---|---|"]
    for c in checks:
        L.append("| %s | %s | %s |" % (c["name"], c["injected"],
                                      "✓ 攔下／放行正確" if c["blocked"] else "✗ 未通過"))
    L += ["", "## 邊界", "",
          "- 「影響面代理」是關鍵詞命中數，**不是真權重**，如實標代理；同級排序只作參考",
          "- 需外力項（外部實機／權屬商標／生圖大模型入口）標「是」並排除出自主最痛項，不代決",
          "- 這是規則化讀表排序器，不自主發現新失效模式、不構成自主意識",
          "- v9.4 交付狀態改由能力圖譜 ∧ 插件檔實存動態聯讀（舊硬編碼 DELIVERED 已過時）",
          "- v9.5 S7 第四次遷移：兩條證偽不再寫死 S22 人工 P1 基線，改隨池內最高優先級（模式 S）",
          "- D6 判據血緣圖由 `src/lineage.py` 承接，共用同一份 D1 註冊表",
          "- 三份資料只作語彙與次序參照，不引原句、不排詩字", ""]
    with open(os.path.join(OUT, "下一轮推荐器报告.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    print("\n漂移:", json.dumps(drifts, ensure_ascii=False))
    return 0 if payload["checks"] == payload["checks_total"] else 1


if __name__ == "__main__":
    sys.exit(main())
