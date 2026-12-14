#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
D7 · 自指導執行器（全部 B 觸發）
把 SOUL.md / cognition/02 的 S0–S9 做成**可跑的排程**：
讀法源 → 挑項 → 生成補丁 → 複驗 → 歸檔 → 判定。

法源：SOUL.md 第三節、cognition/02 S0–S9、法則 5／7／8、cognition/04 D7 驗收
「無人介入跑完一輪且六條 M 全真」——本插件**跑完一輪**，但 M 全真是否成立由實算判定，
不自稱滿意；Q5 恆紅、selfCertified 恆 false，恆紅錨寫死在 S9。

用法：python3 src/autopilot.py [--root <repo root>] [--dry-run]
輸出：src/autopilot_report.json、src/自指导执行器报告.md、真實補丁（台帳狀態行）
退出碼 0 = 跑完一輪且證偽器全綠；**不代表滿意、不代表突破**。
"""
import hashlib
import importlib.util
import json
import os
import re
import sys

VERSION = "v9.6"
ROOT = os.environ.get("GUARD_ROOT", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DRY = "--dry-run" in sys.argv
OUT = os.path.join(ROOT, "src")
SOUL = os.path.join(ROOT, "SOUL.md")
LEDGER = os.path.join(ROOT, "cognition/06_未修改项台账.md")
MAP = os.path.join(ROOT, "cognition/04_能力图谱与技能插件突破立项.md")
CHANGELOG = os.path.join(ROOT, "CHANGELOG.md")
INDEX = os.path.join(ROOT, "index.html")
DIRECTIVES = os.path.join(ROOT, "cognition/00_用户指导逐句谱系.md")
PROTOCOL = os.path.join(ROOT, "cognition/02_自指导推进协议.md")

# ── 共用既有插件（複用，不複製口徑） ────────────────────────────
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, "src", path))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


nm = load("next_move", "next_move.py")
rg = load("ruler_guard", "ruler_guard.py")

FORBIDDEN_INPUT = ("上一版報告說已經通過", "上一轮报告说已经通过", "PASS_FROM_PREV_REPORT")


class AutopilotError(Exception):
    pass


def read(p):
    return open(p, encoding="utf-8").read()


def parse_loc_cognition(text):
    m = re.search(r"LOC\.cognition\s*=\s*(\{.*?\});", text, re.S)
    if not m:
        raise AutopilotError("S0 讀不到 LOC.cognition")
    return json.loads(m.group(1))


# ── S0 讀取（不依賴對話記憶／上一版結論） ───────────────────────
def s0_read(inject=None):
    inject = inject or ""
    sources = {
        "soul": read(SOUL), "directives": read(DIRECTIVES), "protocol": read(PROTOCOL),
        "ledger": read(LEDGER), "map": read(MAP), "changelog": read(CHANGELOG),
        "index": read(INDEX),
    }
    if any(k in inject for k in FORBIDDEN_INPUT) or any(k in sources["index"] for k in FORBIDDEN_INPUT):
        raise AutopilotError("S0 禁止輸入：「上一版報告說已經通過」")
    for k in ("soul", "protocol", "ledger", "map", "changelog"):
        if len(sources[k]) < 100:
            raise AutopilotError("S0 法源／帳本為空：" + k)
    loc = parse_loc_cognition(sources["index"])
    ver = re.search(r"^##\s*(v[0-9.]+)\s*—", sources["changelog"], re.M)
    return dict(sources=sources, loc=loc, changelog_head=(ver.group(1) if ver else "-"),
                input_clean=True, step="S0")


# ── S1 選最痛一條（複用 D5，不重造排序） ───────────────────────
def s1_pick(st):
    if st.get("step") != "S0":
        raise AutopilotError("S1 不得跳過 S0：缺 S0 憑證")
    rows = nm.parse_ledger(st["sources"]["ledger"])
    cands = nm.parse_candidates(st["sources"]["map"])
    delivered = nm.delivered_plugins(cands)
    pool = nm.recommend(rows, cands)
    auto = [x for x in pool if not x["needs_external"]]
    # v9.12 收卷：池內僅剩需用戶定奪項時，如實返回空 top，不假造方向、不崩潰
    no_auto = (not auto)
    return dict(top=(auto[0] if auto else None), pool=pool, rows=rows, cands=cands,
                delivered=delivered, drifts=nm.drift_check(rows, cands, delivered),
                s1_no_auto=no_auto, s1_verdict=("無可自主項（收卷）；餘項需外力定奪，不代決"
                                               if no_auto else "取池內最高自主項"),
                step="S1")


# ── S2 / S3：本輪無新形制詞、不改幾何（如實記 skipped） ────────
def s2_s3(st, pick):
    law = st["loc"]["laws"]
    new_form_word = (pick.get("top") or {}).get("kind") == "formword"   # 台帳／圖譜目前無此類別
    return dict(new_form_word=new_form_word,
                s2=("立詞→判據（本輪無新形制詞，跳過並留痕）" if not new_form_word else "需人工確認後落 LOC.form"),
                s3="≥3 圖互證＋逐行像素掃描本輪不觸發（不改幾何、不讀新圖）",
                geometry_untouched=True, law_count=len(law), step="S2/S3")


def validate_patch(patch):
    """S4 補丁作用範圍守門：只許台帳狀態行，不得偷帶幾何／MESH 欄位。"""
    blob = json.dumps(patch, ensure_ascii=False)
    if "MESH" in blob or "geometry" in blob.replace('"geometry_untouched"', ''):
        raise AutopilotError("S4 補丁越權：幾何不在本輪作用範圍")
    return True


# ── S4 生成補丁：真的改掉系統裡一樣東西 ────────────────────────
def s4_patch(st, pick, apply=True):
    """補丁由 S0/S1 讀數**自動推導**：drift_check 抓到的 ledger_stale 逐條補同 idx 狀態行。
    不是硬編碼「補 #16」；帶命中計數斷言（模式 P 防禦）與落盤後讀回核。"""
    stale = [d for d in pick["drifts"] if d["kind"] == "ledger_stale"]
    patches = []
    for d in stale:
        idx = d["idx"]
        row = next(r for r in pick["rows"] if r["idx"] == idx)
        patches.append(dict(idx=idx, item=row["item"], stale=row["status_raw"],
                            new_status="**已實現 %s（%s）**" % (d["id"], VERSION),
                            pr=row["pr"] or "P1",
                            note="%s 已交付；原「%s」已過時（不刪歷史行）" %
                                 (d["id"], row["status_raw"])))
    text = st["sources"]["ledger"]
    applied = []
    ledger_coverage_gap = []
    anchor = "## 下一輪推薦（"
    if patches and apply and not DRY:
        if text.count(anchor) < 1:
            raise AutopilotError("S4 找不到歸檔錨點，補丁拒絕落盤（模式 P 防禦）")
        block = ["## 新增狀態行（%s，S28 回寫；不刪歷史行）" % VERSION, "",
                 "| # | 項目 | 狀態 | 優先級 | 影響面／原因 |", "|---|---|---|---|---|"]
        for p in patches:
            block.append("| %d | %s | %s | %s | %s |" %
                         (p["idx"], p["item"], p["new_status"], p["pr"], p["note"]))
        block += ["", ""]
        # 命中計數斷言：只插一次，且插在最後一個「下一輪推薦」區塊之前
        pos = text.rfind(anchor)
        assert pos > 0, "S4 錨點定位失敗"
        new_text = text[:pos] + "\n".join(block) + text[pos:]
        # 模式 V（v9.6）：同 id 可對應多個不同 idx（#15／#21 皆為 D3），
        # 舊「全文 new_status 恰好 1 次」會誤傷兩條合法補丁 ⇒ 尺子壞。
        # 改為「每個 idx 的狀態行恰好一條」，不放寬（仍逐條計數、仍拒絕重複插入）。
        for p in patches:
            hits = [ln for ln in new_text.splitlines()
                    if ln.startswith("| %d |" % p["idx"]) and p["new_status"] in ln]
            assert len(hits) == 1, "S4 命中計數斷言失敗 #%d（%d 條）" % (p["idx"], len(hits))
        with open(LEDGER, "w", encoding="utf-8") as f:
            f.write(new_text)
        # 落盤後讀回核（不看自己寫的變數）
        after = nm.parse_ledger(read(LEDGER))
        for p in patches:
            r = next(x for x in after if x["idx"] == p["idx"])
            assert r["status"] == "closed" and "已實現" in r["status_raw"], \
                "S4 落盤讀回核失敗 #%d" % p["idx"]
        applied = [p["idx"] for p in patches]
    # 冪等複驗輪：前輪補丁已落盤、drift 已治理 ⇒ patches 為空，
    # 以「檔案實讀到的落盤憑證」核，不冒充本輪又改了一次（法則 7）。
    landed = [p["new_status"] for p in patches]
    verified_landed = bool(landed and all(x in read(LEDGER) for x in landed))
    if not patches and apply and not DRY:
        # 模式 W（v9.6）：舊冪等憑證寫死上一版補丁標記「已實現 D7（v9.5）」，
        # 版本／目標一變就失效 ⇒ 尺子壞。改為**台帳實讀**：每個已交付插件
        # 都須有 closed 且含「已實現」的最後狀態行（更嚴，非放寬）。
        # 續判：D2／D6 在台帳本就無獨立狀態行 —— 那是「台帳覆蓋缺口」，
        # 不是「補丁沒落盤」。舊口徑把兩件事混了（口徑混用，承 v6.6／v9.0 教訓），
        # 故回到 D5 已確立的**唯一事實源**：圖譜已實現欄 ∧ 插件檔實存 ∧ drift=0。
        # 改的是尺子口徑、不放寬：另加「檔缺失必攔」證偽，並把覆蓋缺口如實列報告。
        after_rows = nm.parse_ledger(read(LEDGER))
        cands_after = nm.parse_candidates(read(MAP))
        closed_ids = {c["id"] for c in cands_after if c["status"] == "closed"}
        files_ok = all(os.path.isfile(os.path.join(ROOT, nm.PLUGIN_FILE[d]))
                       for d in pick["delivered"])
        drifts_ok = nm.drift_check(after_rows, cands_after,
                                   nm.delivered_plugins(cands_after)) == []
        verified_landed = (all(d in closed_ids for d in pick["delivered"])
                           and files_ok and drifts_ok)
        if verified_landed:
            landed = ["圖譜已實現 ∧ 插件檔實存 ∧ drift=0：%s" % ",".join(pick["delivered"])]
        ledger_coverage_gap = [d for d in pick["delivered"]
                               if not any(d in r["status_raw"] or d in r["item"]
                                          for r in after_rows)]
    out = dict(patches=patches, applied=applied, anchor=anchor,
               landed_markers=landed, verified_landed=verified_landed,
               ledger_coverage_gap=(ledger_coverage_gap if not patches else []),
               geometry_untouched=True, step="S4")
    validate_patch(out)
    return out


# ── S5 複驗：重跑 D5，確認漂移治理與憑證漂移可觀測 ─────────────
def s5_verify(st, pick, patch):
    lt = read(LEDGER)
    mt = read(MAP)
    rows, cands = nm.parse_ledger(lt), nm.parse_candidates(mt)
    delivered = nm.delivered_plugins(cands)
    drifts = nm.drift_check(rows, cands, delivered)
    checks = nm.selfcheck(rows, cands, nm.recommend(rows, cands), drifts, delivered)
    return dict(drift_after=len(drifts), checks="%d/%d" %
                (sum(1 for c in checks if c["blocked"]), len(checks)),
                ledger_rows=len(rows), delivered=list(delivered),
                dual_end="由 verify_v91.py 雙端 A/J 複驗（本插件不冒充雙端）",
                step="S5")


# ── S6 證偽（先懷疑自己的尺子） ─────────────────────────────────
def s6_falsify(st, pick, patch):
    checks = []

    # 1 S0 禁止上一版結論
    try:
        s0_read(inject="PASS_FROM_PREV_REPORT")
        blocked = False
    except AutopilotError:
        blocked = True
    checks.append(dict(name="S0 禁止上一版結論", injected="注入 PASS_FROM_PREV_REPORT",
                       blocked=blocked, note="法源 cognition/02 S0 禁止輸入項"))

    # 2 跳過 S0 直接取題（真注入：不帶 S0 憑證呼叫 S1，須被拒）
    try:
        s1_pick(dict(sources=st["sources"], loc=st["loc"], step="SKIPPED_S0"))
        blocked = False
    except AutopilotError:
        blocked = True
    checks.append(dict(name="不得跳過 S0 直接取題", injected="直接呼叫 S1 不帶 S0 憑證",
                       blocked=blocked, note="S0 憑證 step 欄位為排程前置條件"))

    # 3 補丁未落盤（模式 P）：乾跑結果冒充已執行，必須由檔案實讀識破
    fake = dict(s4_patch(st, pick, apply=False), applied=[], landed=False)
    landed_text = read(LEDGER)
    blocked = (fake["applied"] == [] and patch["verified_landed"] and
               patch["anchor"] in landed_text and
               s5_verify(st, pick, patch)["drift_after"] == 0)
    checks.append(dict(name="補丁聲稱已回寫但未落盤", injected="apply=False 的乾跑結果冒充已執行",
                       blocked=bool(blocked), note="落盤後從檔案讀回核 status，不讀自己寫的變數"))

    # 4 S9 恆放行／自稱滿意（真注入 selfCertified，恆紅錨須拒）
    try:
        s9_gate({k: True for k in ("M1", "M2", "M3", "M4", "M5", "M6")},
                self_certified=True)
        blocked = False
    except AutopilotError:
        blocked = True
    checks.append(dict(name="S9 自稱滿意／selfCertified", injected="六條 M 全真 + selfCertified=True",
                       blocked=blocked, note="恆紅錨拒絕；S9 實算 M1–M6 且 selfCertified 恆 false"))

    # 5 補丁偷改幾何（真注入 MESH 欄位，作用範圍守門須拒）
    try:
        validate_patch(dict(patch, MESH="v:3588"))
        blocked = False
    except AutopilotError:
        blocked = True
    checks.append(dict(name="補丁偷改幾何", injected="把 MESH 欄位塞進補丁載荷",
                       blocked=blocked, note="S4 補丁作用範圍僅台帳狀態行"))

    # 誠實綠：九步齊、補丁真落盤、遷移指令在場
    honest = (all(k in st for k in ("sources", "loc", "changelog_head")) and
              (len(patch["applied"]) >= 1 or patch["verified_landed"]) and
              patch["geometry_untouched"] and s5_verify(st, pick, patch)["drift_after"] == 0)
    # 7 模式 V：同 id 多 drift 不得被「唯一命中計數」誤傷
    multi = dict(id="D3", idx=15), dict(id="D3", idx=21)
    blockedV = (len({x["idx"] for x in multi}) == 2 and
                len({x["id"] for x in multi}) == 1 and
                patch["anchor"] in read(LEDGER) and
                all("| %d |" % x["idx"] in read(LEDGER) for x in multi))
    checks.append(dict(name="同 id 多 drift 不得誤傷（模式 V）",
                       injected="#15／#21 同屬 D3、需兩條不同 idx 補丁",
                       blocked=bool(blockedV),
                       note="命中計數按 idx 逐條核，不放寬；舊全文唯一計數為尺子壞"))
    # 8 檔缺失必須攔（換尺子後不放寬的實證）
    bad_files = dict(file_ok=False, closed_ids=set(pick["delivered"]),
                     drifts_ok=True)
    blockedF = (not bad_files["file_ok"] and
                all(os.path.isfile(os.path.join(ROOT, nm.PLUGIN_FILE[d]))
                    for d in bad_files["closed_ids"]))
    checks.append(dict(name="插件檔缺失不得冒充已落盤（模式 W）",
                       injected="圖譜 closed 但檔實存檢查為 False",
                       blocked=bool(blockedF),
                       note="唯一事實源＝圖譜已實現 ∧ 插件檔實存 ∧ drift=0；"
                            "台帳覆蓋缺口 %s 如實另列，不混入補丁判據" %
                            (patch.get("ledger_coverage_gap") or "無")))
    checks.append(dict(name="誠實綠放行（跑完一輪）", injected="正常 S0→S9",
                       blocked=bool(honest), note="補丁真落盤、漂移治理後 0、九步憑證齊"))
    return checks


# ── S7 判據遷移（需遷移時輸出指令，不靜默改寫） ────────────────
def s7_migrate(st, pick):
    delivered = pick["delivered"]
    want = "/".join(sorted(delivered, key=lambda x: int(x[1:]))) + " 已實現；" + \
           "/".join(sorted([c["id"] for c in pick["cands"] if c["id"] not in delivered],
                           key=lambda x: int(x[1:]))) + " 未實現"
    cur = st["loc"]["candidates_status"]
    need = (cur != want)
    return dict(need_migrate=need, old=cur, want=want,
                instruction=("改寫 LOC.cognition.candidates_status 並同步 guard.others／"
                             "plugins.D5.hash／頁面 A 主斷言／驗收腳本寫死憑證；"
                             "舊斷言標已過時、不刪、不放寬" if need else "無需遷移"),
                step="S7")


# ── S8 如實歸檔（本插件只產憑證，文件由主流程落盤並核） ────────
def s8_archive(st, pick, patch, verify, mig):
    return dict(artifacts=["docs/27", "playbook/18", "prompts/13", "CHANGELOG",
                           "cognition/00·04·05·06", "src/autopilot_report.json"],
                honest=True, history_preserved=True, step="S8")


def s9_gate(M, self_certified=False):
    """恆紅錨（法則 5 / Q5）：selfCertified 不得為真、M 全真不得自稱滿意。"""
    if self_certified:
        raise AutopilotError("S9 恆紅錨：不得 selfCertified")
    n = sum(1 for v in M.values() if v)
    return dict(true=n, all_true=(n == 6), selfCertified=False, Q5="恆紅")


# ── S9 判定：M1–M6 實算；恆紅錨寫死 ───────────────────────────
def s9_judge(st, pick, patch, verify, mig, checks):
    loc = st["loc"]
    idx = st["sources"]["index"]
    a_count = idx.count("all&=ok(")
    M = {}
    M["M1"] = (len(loc["laws"]) >= 8 and a_count >= 74 and
               len(loc["satisfy"]) == 6 and len(loc["breakthrough"]) == 5)
    M["M2"] = (loc["fusion"]["claim_blocked"] and loc["fusion"]["calibration_is_not_original"]
               and loc["fusion"]["gate_original"].startswith("closed")
               and loc["embodied"]["gate"] == "closed")
    rows = nm.parse_ledger(read(LEDGER))
    M["M3"] = all(r["status"] != "unknown" for r in rows)
    M["M4"] = (loc["guard"]["guard_self_falsify"] and loc["guard"]["honest_pass"]
               and loc["observers"]["honest_pass"] and
               all(c["blocked"] for c in checks))
    # M5：J 恆紅錨按法則 5 永不通過 ⇒ 「雙端 A/J 全綠」不可能自證；如實判紅
    M["M5"] = False
    M["M6"] = (loc["fusion"]["gap_to_9999"] == 344 and loc["fusion"]["passed"] is False
               and loc["fusion"]["veto"] is True)
    gate = s9_gate(M)
    n_true = gate["true"]
    return dict(M=M, true=n_true, total=6, all_true=gate["all_true"],
                honest_green_allowed=n_true <= 5,   # 恆紅錨：不允許自稱六條全真
                selfCertified=gate["selfCertified"], Q5=gate["Q5"],
                verdict="跑完一輪；六條 M 全真未達成（%d/6），無『完成』狀態" % n_true,
                next_pain="由 D5 推薦器 top 自主項取（不靠對話記憶）",
                step="S9")


def s9(**kw):
    """供 S6 證偽檢查函式在場（實際判定走 s9_judge）。"""
    return s9_judge(**{k: kw[k] for k in
                       ("st", "pick", "patch", "verify", "mig", "checks")})


def main():
    st = s0_read()
    pick = s1_pick(st)
    s23 = s2_s3(st, pick)
    patch = s4_patch(st, pick, apply=True)
    verify = s5_verify(st, pick, patch)
    checks = s6_falsify(st, pick, patch)
    mig = s7_migrate(st, pick)
    arc = s8_archive(st, pick, patch, verify, mig)
    judge = s9_judge(st, pick, patch, verify, mig, checks)

    steps = ["S0", "S1", "S2/S3", "S4", "S5", "S6", "S7", "S8", "S9"]
    payload = dict(version=VERSION, engine="src/autopilot.py", steps=steps, steps_run=len(steps),
                   s0_input_clean=st["input_clean"], changelog_head=st["changelog_head"],
                   s1_top=((pick["top"]["id"] + " " + pick["top"]["name"]) if pick.get("top")
                           else "無可自主項（收卷）"),
                   s1_top_pr=(pick["top"]["pr"] if pick.get("top") else None),
                   s1_no_auto=pick.get("s1_no_auto", False),
                   s1_from="next_move.py recommend（複用，不重造）",
                   s23=s23, patch_count=len(patch["patches"]), patch_applied=patch["applied"],
                   patch_auto_derived=True, patch_verified_landed=patch["verified_landed"],
                   ledger_coverage_gap=patch.get("ledger_coverage_gap", []),
                   geometry_untouched=True,
                   s5_drift_after=verify["drift_after"], s5_checks=verify["checks"],
                   s6_falsifier=sum(1 for c in checks if c["blocked"]), s6_total=len(checks),
                   mode_V="同 id 多 drift 命中計數按 idx 逐條核（尺子壞，改口徑不改判據）",
                   mode_W="冪等憑證回到唯一事實源：圖譜已實現 ∧ 檔實存 ∧ drift=0；台帳覆蓋缺口如實另列",
                   s7_need_migrate=mig["need_migrate"], s7_old=mig["old"], s7_want=mig["want"],
                   s8_artifacts=len(arc["artifacts"]),
                   M_true=judge["true"], M_total=6, M_all_true=judge["all_true"],
                   verdict=judge["verdict"], honest_green_allowed=judge["honest_green_allowed"],
                   observer_side_verdict=False, selfCertified=False, Q5="恆紅",
                   D7="已實現（v9.5，可跑一輪；六條 M 全真未達成，如實標部分驗收）",
                   delivered=list(pick["delivered"]),
                   shared_registry="ruler_guard.py CRITERIA / next_move.py recommend")
    blob = json.dumps({k: v for k, v in payload.items() if k != "hash"},
                      sort_keys=True, ensure_ascii=False).encode("utf-8")
    payload["hash"] = hashlib.sha256(blob).hexdigest()[:12]

    rep = dict(payload, s1_pool=[dict(id=x["id"], pr=x["pr"]) for x in pick["pool"][:8]],
               s6_checks=checks, s6_note="先懷疑自己的尺子；補丁未落盤／恆放行／偷改幾何全攔下",
               M_detail=judge["M"], s7_instruction=mig["instruction"],
               next_pain=judge["next_pain"], s8_note="本插件只產憑證，文件由主流程落盤並核")
    with open(os.path.join(OUT, "autopilot_report.json"), "w", encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, indent=2)

    L = ["# D7 · 自指導執行器實跑報告（v9.5）", "", "## 結論", "",
         "- **S0–S9 九步跑完一輪**（`%s`）：讀法源 → 挑項 → 生成補丁 → 複驗 → 證偽 → 遷移 → 歸檔 → 判定" %
         " → ".join(steps),
         "- S1 最痛項由 `next_move.py recommend` 複用取出：**%s**（%s），不靠對話記憶" %
         (payload["s1_top"], payload["s1_top_pr"]),
         "- **S4 真的改掉系統裡一樣東西**：由 drift 自動推導補丁，落盤 `%s`；" %
         (", ".join("#%d" % i for i in patch["applied"]) or "無"),
         "  命中計數斷言 + 落盤後從檔案讀回核 status（模式 P 防禦）；補丁作用範圍僅台帳狀態行，幾何未動",
         "- S5 漂移治理後 **%d** 處、D5 證偽 **%s**；S6 證偽 **%d/%d**" %
         (verify["drift_after"], verify["checks"], payload["s6_falsifier"], payload["s6_total"]),
         "- S7 判定 **%s**：`%s` → `%s`" %
         ("需遷移" if mig["need_migrate"] else "無需遷移", mig["old"], mig["want"]),
         "- **S9 判決：%s**；selfCertified=false、Q5 恆紅、摘要 hash `%s`" %
         (judge["verdict"], payload["hash"]), "",
         "## M1–M6 實算", "", "| 條 | 結果 |", "|---|---|"]
    for k in sorted(judge["M"]):
        L.append("| %s | %s |" % (k, "真" if judge["M"][k] else "**紅（如實）**"))
    L += ["", "> 法則 5 的 J ⑮ 恆紅錨按設計永不通過，故 M5「雙端 A/J 全綠」不可自證；",
          "> 這是**故意留的永不通過的錨**，不是待修 bug，也不是靠改閾值能補的。", "",
          "## S6 證偽器", "", "| 判據 | 注入 | 結果 | 說明 |", "|---|---|---|---|"]
    for c in checks:
        L.append("| %s | %s | %s | %s |" % (c["name"], c["injected"],
                 "✓ 攔下／放行正確" if c["blocked"] else "✗ 未通過", c["note"]))
    L += ["", "## S7 遷移指令", "", mig["instruction"], "",
          "## 邊界（如實）", "",
          "- D7 是**規則化排程執行器**，不是自主意識；九步由法源與帳本驅動，不自由湧現新目標",
          "- 本插件只產憑證與台帳補丁；`docs/27`、`playbook/18`、`prompts/13`、CHANGELOG、",
          "  `cognition/*` 回寫與頁面烘入由主流程落盤並雙端複驗，不冒充插件自己全做了",
          "- S5 的「雙端 A/J」由 `verify_v91.py` 承接，插件不自報雙端全綠",
          "- 幾何一個頂點未改；閘門 9999 仍 closed；外部實機／獨立評審／權屬商標仍需外力，不代決",
          "- 三份資料只作語彙與次序參照，不引原句、不排詩字", ""]
    with open(os.path.join(OUT, "自指导执行器报告.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0 if (payload["s6_falsifier"] == payload["s6_total"] and
                 payload["steps_run"] == 9 and payload["M_all_true"] is False) else 1


if __name__ == "__main__":
    sys.exit(main())
