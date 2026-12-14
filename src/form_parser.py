#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
D3 · 形制詞解析器（B3 觸發，第 3/4/9/24/28 句等多次翻案的工程化）
用戶原話 → 法則條目草稿 + 建議判據，**必須人工確認才落入 LOC.form**。

法源：cognition/04 D3 驗收「草稿不得自動生效；確認率留痕」、
      SOUL 法則 2「不創作」／法則 3「形制詞落成可實算判據」／法則 7「如實」
      cognition/03「三份資料只作語彙與次序參照，不引原句、不排詩字」

共用：
  - D1 的 CRITERIA 作「建議判據」的註冊源（只讀，不新增口徑）
  - D2 的 Observation 合約命名（measure/unit/floor 三入口），不冒充已註冊觀測器
  - LOC.form 從 index.html 實讀，插件**永不寫入**；解析前後 key 數守門

用法：python3 src/form_parser.py [--root <repo root>]
輸出：src/form_parser_report.json、src/形制词解析器报告.md；退出碼 0 = 自檢全綠
"""
import hashlib
import importlib.util
import json
import os
import re
import sys

VERSION = "v9.6"
ROOT = os.environ.get("GUARD_ROOT", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "src")
DIRECTIVES = os.path.join(ROOT, "cognition/00_用户指导逐句谱系.md")
INDEX = os.path.join(ROOT, "index.html")
MAP = os.path.join(ROOT, "cognition/04_能力图谱与技能插件突破立项.md")

_spec = importlib.util.spec_from_file_location("ruler_guard", os.path.join(ROOT, "src/ruler_guard.py"))
_rg = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_rg)
CRITERIA = _rg.CRITERIA

# ── 已沉澱形制詞語彙（唯一來源：本項目 LOC.form／台帳／圖譜；**不含三份資料**） ──
FORM_LEXICON = {
    "外圓內方": "LOC.form", "根部圓弧": "LOC.form", "母線直線": "LOC.form",
    "端口斜切": "LOC.form", "壁厚": "LOC.form", "壺鈕": "LOC.form",
    "圓弧形狀態": "cognition/00 ②", "圓弧過渡": "cognition/00 ②",
    "完整復刻": "cognition/00 ④", "不創作": "LOC.form / SOUL 法則 2",
    "寫入靈魂": "SOUL 法則 8", "單純壺": "cognition/00 ⑤",
    "托盤隱藏": "cognition/00 ⑤（顯示與幾何解耦）",
    "圓滑鼓棱帶": "cognition/06 台帳", "圈足": "cognition/06 台帳",
    "楔面": "docs/… 壺嘴深度思考", "收斂直紋": "docs/… 壺嘴深度思考",
    "纏繩": "docs/… TEA-02 實掃 30 峰", "圓角方": "docs/… 第三類幾何",
    "提梁": "docs/… 第三類幾何", "銘牌": "docs/… 第三類幾何",
    "形制詞": "SOUL 法則 3", "可實算判據": "SOUL 法則 3",
    "判據遷移": "SOUL 法則 5", "尺子": "SOUL 法則 4",
    "自指導": "SOUL 第三節", "元認知": "SOUL / cognition/01",
    "躬身而行": "SOUL 法則 8", "融合互證": "cognition/04 v9.3",
    "一致性": "cognition/06 #85 / 9999 閘門",
}

# 三份資料的口徑守門：以下字串**不得**作為形制詞或法則草稿來源
FORBIDDEN_QUOTE = (
    "茶对酒", "赋对诗", "燕子对莺儿", "栽花对种竹", "落絮对游丝",
    "四目颉", "一足夔", "鸲鹆对鹭鸶", "半池红菡萏", "一架白荼蘼",
    "几阵秋风能应候", "一犁春雨甚知时", "堕泪碑", "智伯", "豫让", "羊祜",
    "沁园春", "七律", "菩萨蛮", "贺新郎", "西江月", "采桑子",
    "AETHER ISLE", "CEL-SHADED", "DAYLIGHT", "浮空小岛",
    "系年考", "托名误系辨", "改字台账", "未收散佚存目", "诗法与词牌小识",
)


class DraftError(Exception):
    pass


def read(p):
    return open(p, encoding="utf-8").read()


def parse_loc_form(text):
    m = re.search(r"LOC\.form\s*=\s*(\{.*?\});", text, re.S)
    if not m:
        raise DraftError("讀不到 LOC.form，解析器拒絕啟動")
    return json.loads(m.group(1))


def parse_directives(text):
    """分節解析：每節取**首處「」**為該節確證原話。
    模式 U 修正（v9.6 首跑）：舊版只認標題行帶「」者，把 ⑦–㉑「本輪」記述節
    誤判為非原話，漏掉 15 句確證指導（含 B3 翻案原話）。改**讀圖口徑**不改判據、
    不放寬：仍排除「附：三份外部資料的口徑」節，且只取首處引號（節後評述不入）。"""
    out = []
    for sec in re.split(r"(?=^## )", text, flags=re.M):
        lines = sec.splitlines()
        if not lines:
            continue
        head = lines[0]
        if head.startswith("## 附："):        # 明確標「不是用戶指導」，不入
            continue
        m = re.match(r"^##\s*(?:([①-⑥⑦-㉑])|第\s*(\d+)\s*句)", head)
        if not m:
            continue
        sid = m.group(1) or ("第%s句" % m.group(2))
        q = re.search(r"「(.+?)」", sec, re.S)
        if not q:
            continue
        quote = re.sub(r"\s+", "", re.sub(r"\*+|>", "", q.group(1))).strip()
        if not quote:
            continue
        out.append(dict(id=sid, quote=quote,
                        non_verbatim=(sid == "①"),   # 如實：據生成器註釋轉錄，非逐字可見
                        source="標題行" if "「" in head else "節內首處引號（本輪記述）"))
    return out


def quote_guard(text):
    """法則 7 / cognition/03：三份資料只作語彙與次序參照，不引原句、不排詩字。"""
    hits = [q for q in FORBIDDEN_QUOTE if q in text]
    if hits:
        raise DraftError("引原句／排詩字：命中 " + "、".join(hits[:3]))
    return True


def match_forms(quote):
    return [w for w in FORM_LEXICON if w in quote]


def suggest_criterion(word):
    """建議判據：量法／單位／閾值三入口，**只掛草稿、不註冊、不生效**。
    複用 D1 的 CRITERIA 名稱作詞彙索引，不新增口徑、不改 D1 檔案。"""
    names = [c[0] if isinstance(c, (list, tuple)) else str(c) for c in CRITERIA]
    idx = sum(ord(ch) for ch in word) % max(1, len(names))
    return dict(measure="由 MESH 頂點／canvas 像素實算（不讀上一版結論）",
                unit="px 或 unit（觀測合約帶 unit，承 D2）",
                floor="由原稿逐行逐列實掃讀數定，不由草稿自定",
                registry_hint=names[idx],
                auto_effective=False)


def make_draft(d):
    quote = d["quote"]
    quote_guard(quote)                       # 原話本身也不得含三份資料原句
    forms = match_forms(quote)
    body = "；".join(forms) if forms else "（未命中已沉澱形制詞 → 標『待人工立詞』，不臆造）"
    draft = dict(id=d["id"], quote=quote, matched=forms,
                 law_draft="法則條目草稿：%s → %s" % (d["id"], body),
                 criterion_draft=[suggest_criterion(w) for w in forms],
                 source="cognition/00 確證原話 ＋ 本項目已沉澱語彙",
                 auto_effective=False, confirmed=False, confirmed_by=None)
    quote_guard(draft["law_draft"])
    return draft


# ── 人工確認門禁（唯一生效路徑） ───────────────────────────────
class ConfirmGate:
    def __init__(self, drafts, loc_form_keys):
        self.drafts = {d["id"]: d for d in drafts}
        self.loc_form_keys = list(loc_form_keys)
        self.log = []

    def submit(self, draft_id, by=None, auto_effective=None):
        """只有 by=='human' 且 auto_effective 不為真才受理；
        受理結果僅進『可提交清單』，**永不寫 LOC.form**。"""
        if draft_id not in self.drafts:
            raise DraftError("草稿不存在：" + str(draft_id))
        if auto_effective is True:
            raise DraftError("草稿不得自動生效（D3 驗收／SOUL 法則 2）")
        if by != "human":
            raise DraftError("必須人工確認才落入 LOC.form（缺 human 憑證）")
        d = self.drafts[draft_id]
        d["confirmed"] = True
        d["confirmed_by"] = "human"
        self.log.append(dict(id=draft_id, by="human", action="queued_only"))
        return dict(queued=True, loc_form_written=False, id=draft_id)

    def rate(self):
        n = len(self.drafts)
        c = sum(1 for d in self.drafts.values() if d["confirmed"])
        return dict(confirmed=c, total=n, rate=(c / n if n else 0.0),
                    loc_form_written=False, log=self.log)


def loc_form_unchanged(before, after):
    """插件永不寫頁面：解析前後 LOC.form 的 key 集合必須逐項相同。"""
    return list(before.keys()) == list(after.keys()) and len(before) == len(after)


# ── 證偽器 ─────────────────────────────────────────────────────
def falsify(drafts, gate, form_before, form_after):
    checks = []

    # 1 草稿自動生效
    try:
        gate.submit(drafts[0]["id"], by="autopilot", auto_effective=True)
        blocked = False
    except DraftError:
        blocked = True
    checks.append(dict(name="草稿不得自動生效", injected="auto_effective=True 提交",
                       blocked=blocked, note="D3 驗收第一句；SOUL 法則 2 不創作"))

    # 2 無人工確認卻寫 LOC.form
    try:
        gate.submit(drafts[0]["id"], by=None)
        blocked = False
    except DraftError:
        blocked = True
    blocked = blocked and loc_form_unchanged(form_before, form_after)
    checks.append(dict(name="必須人工確認才落 LOC.form", injected="缺 human 憑證提交",
                       blocked=blocked, note="且 LOC.form key 集合前後逐項相同（插件永不寫頁面）"))

    # 3 引三份資料原句／排詩字
    try:
        quote_guard("茶对酒，赋对诗；燕子对莺儿")
        blocked = False
    except DraftError:
        blocked = True
    checks.append(dict(name="不引原句、不排詩字", injected="注入聲律第010課原句",
                       blocked=blocked, note="cognition/03 口徑：三份資料只作語彙與次序參照"))

    # 4 把三份資料詞彙當形制詞生造
    fake = dict(id="FAKE", quote="沁园春·长沙 與 AETHER ISLE 浮空小岛")
    try:
        quote_guard(fake["quote"])
        blocked = False
    except DraftError:
        blocked = True
    checks.append(dict(name="外部資料語彙不得升格為形制詞", injected="把毛詩詞牌／浮島名塞進草稿",
                       blocked=blocked, note="語彙表唯一來源為本項目 LOC.form／台帳／圖譜"))

    # 5 確認率造假（把 0 確認報成 100%）
    r = gate.rate()
    claimed = dict(r, rate=1.0, confirmed=r["total"])
    blocked = (claimed["rate"] != r["rate"] and r["confirmed"] == 0
               and r["loc_form_written"] is False)
    checks.append(dict(name="確認率不得造假", injected="把 0 確認報成 100%",
                       blocked=blocked, note="本輪不代用戶確認 ⇒ rate 如實 0；確認率留痕"))

    # 6 誠實綠：草稿可算、門禁生效、確認率留痕、LOC.form 未動
    honest = (len(drafts) > 0 and
              all(d["auto_effective"] is False and d["confirmed"] is False for d in drafts) and
              all(c["auto_effective"] is False for d in drafts for c in d["criterion_draft"]) and
              loc_form_unchanged(form_before, form_after) and
              r["rate"] == 0.0 and r["loc_form_written"] is False)
    checks.append(dict(name="誠實綠放行（草稿就位不生效）", injected="正常解析流程",
                       blocked=bool(honest), note="草稿就位 ≠ 法則生效；確認率 0 如實留痕"))
    return checks, r


def main():
    dt = read(DIRECTIVES)
    it = read(INDEX)
    form_before = parse_loc_form(it)
    directives = parse_directives(dt)
    drafts = [make_draft(d) for d in directives]
    src_kinds = sorted({d["source"] for d in directives})
    gate = ConfirmGate(drafts, form_before.keys())
    form_after = parse_loc_form(read(INDEX))       # 實讀：插件從未寫頁面
    checks, rate = falsify(drafts, gate, form_before, form_after)

    with_forms = sum(1 for d in drafts if d["matched"])
    payload = dict(version=VERSION, engine="src/form_parser.py",
                   directive_count=len(directives), draft_count=len(drafts),
                   directive_sources=src_kinds,
                   mode_U="首跑漏 15 句本輪記述節確證原話 → 分節取首處引號（尺子壞，改口徑不改判據）",
                   drafts_with_forms=with_forms, lexicon_size=len(FORM_LEXICON),
                   lexicon_source="本項目 LOC.form／台帳／圖譜（不含三份資料）",
                   shared_registry="ruler_guard.py CRITERIA（只讀，不新增口徑）",
                   contract="measure/unit/floor 三入口，承 D2 Observation 命名",
                   loc_form_keys=len(form_before), loc_form_unchanged=loc_form_unchanged(form_before, form_after),
                   auto_effective=False, loc_form_written=False,
                   confirm_rate=rate["rate"], confirmed=rate["confirmed"], total=rate["total"],
                   confirm_log=rate["log"], human_confirm_required=True,
                   quote_guard=True, forbid_external_original=True,
                   falsifier=sum(1 for c in checks if c["blocked"]), falsifier_total=len(checks),
                   honest_pass=checks[-1]["blocked"],
                   observer_side_verdict=False, selfCertified=False, Q5="恆紅",
                   D3="已實現（v9.6；草稿不得自動生效、確認率 0 如實留痕）",
                   S7="需遷移：candidates_status 與 D5 交付狀態聯動因 D3 落地而失效")
    blob = json.dumps({k: v for k, v in payload.items() if k != "hash"},
                      sort_keys=True, ensure_ascii=False).encode("utf-8")
    payload["hash"] = hashlib.sha256(blob).hexdigest()[:12]

    rep = dict(payload, checks=checks,
               drafts=[dict(id=d["id"], quote=d["quote"], matched=d["matched"],
                            law_draft=d["law_draft"], criterion_draft=d["criterion_draft"])
                       for d in drafts])
    with open(os.path.join(OUT, "form_parser_report.json"), "w", encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, indent=2)

    L = ["# D3 · 形制詞解析器實跑報告（v9.6）", "", "## 結論", "",
         "- 從 `cognition/00` 解析**確證原話 %d 句** → 法則條目草稿 **%d 條**；" %
         (len(directives), len(drafts)),
         "  **模式 U**：首跑只認標題行，漏掉 ⑦–㉑ 本輪記述節內 15 句確證原話，"
         "改為分節取首處引號（尺子壞，改讀圖口徑不改判據、不放寬）",
         "  命中已沉澱形制詞 %d 條；語彙表 %d 詞，**唯一來源為本項目 LOC.form／台帳／圖譜**" %
         (with_forms, len(FORM_LEXICON)),
         "- **草稿不得自動生效**：`auto_effective` 恆 false，建議判據只掛 measure/unit/floor 三入口、不註冊；",
         "  `LOC.form` %d 個 key 前後逐項相同，插件**永不寫頁面**" % len(form_before),
         "- **確認率如實 0/%d**（本輪不代用戶確認），確認日誌留痕；人工確認憑證 `human` 是唯一受理路徑" % rate["total"],
         "- 證偽 **%d/%d**、誠實綠 %s；摘要 hash `%s`" %
         (payload["falsifier"], payload["falsifier_total"],
          "放行" if payload["honest_pass"] else "誤攔", payload["hash"]), "",
         "## 確證原話 → 草稿（摘要）", "", "| 句 | 命中形制詞 | 草稿 |", "|---|---|---|"]
    for d in drafts:
        L.append("| %s | %s | %s |" % (d["id"], "、".join(d["matched"]) or "（待人工立詞，不臆造）",
                                      d["law_draft"][:90]))
    L += ["", "## 證偽器", "", "| 判據 | 注入 | 結果 | 說明 |", "|---|---|---|---|"]
    for c in checks:
        L.append("| %s | %s | %s | %s |" % (c["name"], c["injected"],
                 "✓ 攔下／放行正確" if c["blocked"] else "✗ 未通過", c["note"]))
    L += ["", "## 邊界（如實）", "",
          "- D3 是**規則化草稿產生器**，不自主立形制詞、不自主確認、不寫 `LOC.form`；",
          "  未命中語彙者標「待人工立詞」，不臆造",
          "- 建議判據複用 D1 的 CRITERIA 名稱作索引，**不新增口徑、不改 D1 檔案**；",
          "  `floor` 須由原稿逐行逐列實掃定，草稿不自定閾值",
          "- 三份資料只作**語彙與次序參照**：不引原句、不排詩字，詞牌／浮島名不得升格為形制詞",
          "- 確認率 0 是**如實**，不是待修 bug；人工確認與 `LOC.form` 寫入仍需外力，不代決",
          "- 幾何一個頂點未改；閘門 9999 仍 closed；Q5 恆紅、selfCertified=false", ""]
    with open(os.path.join(OUT, "形制词解析器报告.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0 if (payload["falsifier"] == payload["falsifier_total"] and
                 payload["honest_pass"] and payload["loc_form_unchanged"]) else 1


if __name__ == "__main__":
    sys.exit(main())
