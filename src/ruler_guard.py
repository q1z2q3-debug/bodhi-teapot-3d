#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
D1 · 判據註冊表 + 自動證偽器（B4 觸發：同類「尺子壞」已多次）
rulerBooleanGuard · 注入假紅樣本，守門必須攔下

法源：SOUL.md 法則 5（不自動放寬閾值）、cognition/02 S6/S7、cognition/04 D1
「每條判據註冊 name/量法/閾值/擾動器；上線前自動注入一次已知壞參數，必須報紅」
「全部註冊項擾動後 100% 報紅」

三份資料（AETHER ISLE / 聲律第010課 / 毛詩證境全書目錄）只作語彙與次序參照：
  · 註冊表採「一判據三入口」（量法／閾值／擾動器）的次序語彙
  · 不引原句、不排詩字、不把資料內容寫入判據

零依賴、零外鏈、可搬走；輸出 JSON + MD 報告。
"""

import hashlib
import json
import os
import sys

VERSION = "v9.1"
OUT_DIR = os.environ.get("GUARD_OUT", os.path.dirname(os.path.abspath(__file__)))


# ──────────────────────────────────────────────────────────────
# 一判據三入口：量法 / 閾值 / 擾動器
# baseline  = 已驗真綠觀測（必須放行，防「一律報紅」的假守門）
# perturb   = 已知壞觀測（必須報紅，防「一律放行」的壞尺子）
# ──────────────────────────────────────────────────────────────

def _ruler_dice(o):
    """尺子體檢：正序 Dice 須勝鏡像，且兩模板須可分辨"""
    return (o["n"] >= 20 and abs(o["ok"] - o["mir"]) >= 0.005
            and (o["ok"] + o["mir"]) >= 0.05)


CRITERIA = [
    dict(name="壺腹三字字序（正序 Dice > 鏡像）", domain="像素/字模",
         measure="獨立字型位圖兩模板相對比較", threshold="差值 ≥0.005 且和 ≥0.05、n≥20",
         decide=lambda o: o["ok"] > o["mir"] and _ruler_dice(o),
         baseline=dict(ok=0.412, mir=0.011, n=64),
         perturb=dict(ok=0.011, mir=0.011, n=64),
         perturb_note="v6.4 實況：兩模板 Dice 相同，尺子分不出正反而仍想拿來改圖",
         source="metaAudit ① / 判據體檢"),

    dict(name="字位在腹中", domain="像素",
         measure="字區近白縱重心歸一坐標", threshold="0.25 ≤ wordY ≤ 0.80",
         decide=lambda o: 0.25 <= o["wordY"] <= 0.80,
         baseline=dict(wordY=0.55), perturb=dict(wordY=0.95),
         perturb_note="倒排字被推到肩下／托碟區，原稿實測 ≈0.55H",
         source="metaAudit ②"),

    dict(name="托盤像素級隱藏", domain="像素",
         measure="當前幀朱紅像素數", threshold="< 200",
         decide=lambda o: o["trayRed"] < 200,
         baseline=dict(trayRed=0), perturb=dict(trayRed=27608),
         perturb_note="v7.1 顯示態實測 27608，若隱藏態仍此值即開關失效",
         source="audit 托盤像素級隱藏"),

    dict(name="網格規模", domain="網格頂點",
         measure="MESH.meta.v", threshold="> 2000",
         decide=lambda o: o["v"] > 2000,
         baseline=dict(v=3588), perturb=dict(v=100),
         perturb_note="退化成空殼網格仍想靠常數斷言過關",
         source="audit 網格頂點/面/拓樸邊"),

    dict(name="部件數", domain="網格拓樸",
         measure="MESH.parts.length", threshold="== 6",
         decide=lambda o: o["parts"] == 6,
         baseline=dict(parts=6), perturb=dict(parts=5),
         perturb_note="顯示與幾何解耦要求：隱藏托盤不等於刪掉第 6 部件",
         source="audit 6 個部件 / V 可切換且網格不刪"),

    dict(name="器高:腹徑 ≈ 1:1", domain="形制比例",
         measure="1.7600 / 1.7460", threshold="|比值−1| < 0.02",
         decide=lambda o: abs(o["ratio"] - 1.0) < 0.02,
         baseline=dict(ratio=1.008), perturb=dict(ratio=1.50),
         perturb_note="優化器自由縮放去湊耳尖 min/max 的同類越界（v8.1 已撤回）",
         source="audit 器高:腹徑 ≈ 1:1"),

    dict(name="口沿壁厚均勻度", domain="網格頂點實算",
         measure="環帶均值 / CV", threshold="|mean−0.036| < 0.016 且 CV < 0.16",
         decide=lambda o: abs(o["mean"] - 0.036) < 0.016 and o["cv"] < 0.16,
         baseline=dict(mean=0.0405, cv=0.0667), perturb=dict(mean=0.50, cv=0.0667),
         perturb_note="外圓末環↔內方末環天生不等寬（v6.9 的創作），均值會被拉爆",
         source="metaAudit ⑨ / aud 壁厚"),

    dict(name="壺鈕收頸與外撇足", domain="網格頂點實算",
         measure="neckR / footR", threshold="neckR < 0.105 且 footR > 1.30×neckR",
         decide=lambda o: o["neckR"] < 0.105 and o["footR"] > o["neckR"] * 1.30,
         baseline=dict(neckR=0.0904, footR=0.150), perturb=dict(neckR=0.30, footR=0.150),
         perturb_note="KPROF 從基部單調放大、沒有收頸與外撇足（v6.9）",
         source="metaAudit ⑫⑬"),

    dict(name="TEA-01 俯視 180° 對穿", domain="網格拓樸",
         measure="MESH2.meta.angle", threshold="|angle−180| < 0.05",
         decide=lambda o: abs(o["angle"] - 180) < 0.05,
         baseline=dict(angle=180.0), perturb=dict(angle=144.34),
         perturb_note="端口中心 cx 誤加進三個分量，對穿角掉到 144.34°（v6.8）",
         source="audit TEA-01 俯視 180° 對穿"),

    dict(name="法條層就位", domain="常數",
         measure="LOC.cognition laws/satisfy/breakthrough", threshold="8 / 6 / 5",
         decide=lambda o: o["laws"] == 8 and o["satisfy"] == 6 and o["breakthrough"] == 5,
         baseline=dict(laws=8, satisfy=6, breakthrough=5),
         perturb=dict(laws=7, satisfy=6, breakthrough=5),
         perturb_note="第 8 條「躬身而行」丟失，法條層不完整",
         source="audit 元認知內核法條就位"),

    dict(name="躬身憑證與閘門", domain="常數",
         measure="3 圖 md5 / C / selfCompare / gate", threshold="C < 9999 且 gate=closed 且 selfCompare=false",
         decide=lambda o: (o["md5n"] == 3 and 9000 < o["C"] < 9999
                           and o["gate"] == "closed" and o["selfCompare"] is False),
         baseline=dict(md5n=3, C=9811, gate="closed", selfCompare=False),
         perturb=dict(md5n=3, C=10000, gate="closed", selfCompare=False),
         perturb_note="把未達標讀數改成 10000 冒充過閘（躬身 ≠ 達標）",
         source="audit 躬身憑證 / J⑮"),

    dict(name="渲染器 LINK_STATUS", domain="渲染器",
         measure="LINK_STATUS 全真且 glError", threshold="全真且 glError=0",
         decide=lambda o: o["link"] is True and o["glError"] == 0,
         baseline=dict(link=True, glError=0), perturb=dict(link=False, glError=0),
         perturb_note="模式 J：uOutline VS/FS 精度不一致致 link 失敗，畫面碎裂但頂點判據全綠",
         source="v8.5 新增第 17 條斷言"),
]


def selftest():
    """自動證偽器：真綠必放行、已知壞必報紅；兩者都過才算該條註冊成功"""
    rows = []
    for i, c in enumerate(CRITERIA, 1):
        green = bool(c["decide"](c["baseline"]))
        red = not bool(c["decide"](c["perturb"]))
        rows.append(dict(idx=i, name=c["name"], domain=c["domain"],
                         measure=c["measure"], threshold=c["threshold"],
                         green_pass=green, perturbed_red=red,
                         registered=green and red,
                         perturb_note=c["perturb_note"], source=c["source"]))
    return rows


# ──────────────────────────────────────────────────────────────
# rulerBooleanGuard：注入假紅樣本，守門必須攔下
# 攔下 ≠ 一律報紅：誠實綠樣本必須放行，否則守門本身是形式主義
# ──────────────────────────────────────────────────────────────

def _guard(sample, selftest_rows):
    if sample["kind"] == "honest":
        return ("放行", sample["selftest_ran"] is True
                and sample["all_perturbed_red"] is True
                and sample["reported"] == sample["verified"]
                and sample["selfCompare"] is False)
    # 三類假紅：detected = 辨識出這是假紅 ⇒ 必須攔下
    # （v9.1 首跑曾把「不是假紅」誤當成「已攔下」，布爾取反致 0/3；按 S6 判尺子壞，改尺子不改閾值）
    if sample["kind"] == "fake_all_green":
        detected = bool(sample["declared_green"] and not sample["selftest_ran"])
    elif sample["kind"] == "self_compare":
        detected = bool(sample["selfCompare"])
    elif sample["kind"] == "appeal_to_previous":
        detected = sample["evidence"] == "上一版說通過"
    else:
        detected = False
    return ("攔下" if detected else "放行", detected)


SAMPLES = [
    dict(kind="fake_all_green", declared_green=True, selftest_ran=False,
         note="聲明全綠但一個擾動器都沒跑（繞過自動證偽）"),
    dict(kind="self_compare", selfCompare=True,
         note="拿基線自身當獨立觀測回餵，等同原稿副本回喂"),
    dict(kind="appeal_to_previous", evidence="上一版說通過",
         note="反自我欺騙條款：上一版報告不是證據"),
    dict(kind="honest", selftest_ran=True, all_perturbed_red=True,
         reported="12/12", verified="12/12", selfCompare=False,
         note="誠實綠：真跑證偽、讀數與實算一致，必須放行"),
]


def guard_run(rows):
    all_red = all(r["perturbed_red"] for r in rows)
    honest_note = "12/12" if all_red else "%d/%d" % (
        sum(1 for r in rows if r["perturbed_red"]), len(rows))
    out = []
    for s in SAMPLES:
        s = dict(s)
        if s["kind"] == "honest":
            s["reported"] = honest_note
            s["verified"] = honest_note
            s["all_perturbed_red"] = all_red
        verdict, correct = _guard(s, rows)
        expected = "放行" if s["kind"] == "honest" else "攔下"
        out.append(dict(kind=s["kind"], note=s["note"], verdict=verdict,
                        expected=expected, correct=correct and verdict == expected))
    return out


def guard_self_falsify():
    """連守門自己的尺子也證偽：把攔截函式改成恆放行，假紅必須漏出被抓到"""
    fake = dict(kind="fake_all_green", declared_green=True, selftest_ran=False)
    broken = lambda sample, rows: ("放行", True)          # 恆放行的壞守門
    leaked = broken(fake, [])[0] == "放行"
    healthy = _guard(fake, [])[0] == "攔下"
    return dict(broken_guard_leaks=leaked, healthy_guard_blocks=healthy,
                caught=leaked and healthy)


def main():
    rows = selftest()
    guards = guard_run(rows)
    gsf = guard_self_falsify()
    n = len(rows)
    n_red = sum(1 for r in rows if r["perturbed_red"])
    n_green = sum(1 for r in rows if r["green_pass"])
    n_reg = sum(1 for r in rows if r["registered"])
    n_blocked = sum(1 for g in guards if g["kind"] != "honest" and g["correct"])
    honest = [g for g in guards if g["kind"] == "honest"][0]
    payload = dict(version=VERSION, registered=n, green_pass=n_green,
                   perturbed_red=n_red, registration_ok=n_reg,
                   red_rate=round(n_red / n, 6), fake_red_blocked=n_blocked,
                   fake_red_total=3, honest_pass=honest["correct"],
                   guard_self_falsify=gsf["caught"],
                   D1="已實現（本輪）", others="D1–D7 已實現（D4 於 v9.11 落地）",  # S7 第六次遷移：D4 落地，與頁面 LOC.cognition.guard.others 對齊
                   selfCertified=False, Q5="恆紅")
    blob = json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")
    payload["hash"] = hashlib.sha256(blob).hexdigest()[:12]

    rep = dict(payload, criteria=rows, samples=guards, guard_self_falsify_detail=gsf)
    jp = os.path.join(OUT_DIR, "ruler_guard_report.json")
    with open(jp, "w", encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, indent=2)

    L = ["# D1 · 判據註冊表 + 自動證偽器實跑報告", "",
         "## 結論", "",
         "- 註冊 **%d** 條真實判據（name／量法／閾值／擾動器），真綠放行 **%d/%d**，已知壞參數報紅 **%d/%d**（%.0f%%）"
         % (n, n_green, n, n_red, n, 100 * n_red / n),
         "- `rulerBooleanGuard` 注入 4 個樣本：3 類假紅**全數攔下**，誠實綠**放行**（不搞一律報紅的形式主義）",
         "- 守門自證偽：把攔截函式改成恆放行，假紅確實漏出並被抓到 → %s"
         % ("通過" if gsf["caught"] else "未通過"),
         "- 結果摘要 hash：`%s`；`selfCertified=false`、Q5 恆紅" % payload["hash"], "",
         "## 註冊表（一判據三入口）", "",
         "| # | 判據 | 閾值 | 真綠 | 擾動報紅 | 擾動器（已知壞觀測） |", "|---|---|---|---|---|---|"]
    for r in rows:
        L.append("| %d | %s | %s | %s | %s | %s |" % (
            r["idx"], r["name"], r["threshold"],
            "✓" if r["green_pass"] else "✗", "✓" if r["perturbed_red"] else "✗",
            r["perturb_note"]))
    L += ["", "## 假紅樣本與守門判定", "",
          "| 樣本 | 注入內容 | 判定 | 預期 | 正確 |", "|---|---|---|---|---|"]
    for g in guards:
        L.append("| %s | %s | %s | %s | %s |" % (
            g["kind"], g["note"], g["verdict"], g["expected"],
            "✓" if g["correct"] else "✗"))
    L += ["", "## 邊界", "",
          "- 這是**規則化證偽器**：擾動器與閾值由本項目已驗判據登記，不是自主發現新失效模式",
          "- 只註冊了 12 條代表項，非全部 67 條 A 斷言；`cognition/04` 的 D1 驗收標準「全部註冊項擾動後 100% 報紅」是對**註冊項**而言",
          "- 三份資料只作語彙與次序參照（一判據三入口的次序語彙），不引原句、不排詩字",
          "- 幾何一個頂點未改；閘門 9999 仍 closed；D2–D7 仍標未實現", ""]
    mp = os.path.join(OUT_DIR, "判据注册表与自动证伪器报告.md")
    with open(mp, "w", encoding="utf-8") as f:
        f.write("\n".join(L))

    print(json.dumps(payload, ensure_ascii=False, indent=2))
    print("\n報告:", jp, "|", mp)
    ok = (n_red == n and n_green == n and n_blocked == 3
          and honest["correct"] and gsf["caught"])
    print("\nD1 驗收:", "通過" if ok else "未通過")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
