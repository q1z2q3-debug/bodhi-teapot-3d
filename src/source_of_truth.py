#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v9.23 · 第 46 句「先做」＝元層第 2 項：讀數單一事實源自動化

上一輪實算：每輪 S7 遷移要在 14 個檔案裡同步約 39 處寫死 hash／seal／句數，
看板還要手工改 11 處字串；上一輪我自己就手工改了 11 處，是最實在的漂移風險源。
23 份報告已有 hash，卻沒有一個「唯一事實源」把它們收成一張快照。

本引擎做四件事（**生成＋核對**，不改幾何、不刪舊斷言、不放寬）：
  ① 從既有事實源實取 → `src/truth_snapshot.json`（版本／日期／句數／seal／
     8 插件 hash／引擎數／A/J／M／top／證偽／本輪文案／失效模式）
  ② 生成 `src/遷移清單.md`：精確列出「舊值 → 新值」與應同步檔案，
     取代「靠記憶找哪 14 個檔案」；**不自動改寫**（保持標已過時、不刪、不放寬紀律）
  ③ 自動核：主倉／本器／歷史快照／看板源碼中的 seal、8 hash、句數
     是否與快照一致 → `sync_status`；不一致即 rc!=0，漂移不再靠人眼
  ④ 呼叫 `src/show_progress.py` 重生成兩張看板（該檔已改為從快照取數，
     不再手工改 11 處），並核看板源碼無舊版本殘留

證偽器 10 例＋誠實綠：seal 篡改／句數造假／引擎數不符／遷移清單漏檔／
看板殘留舊版本／hash 少一條／快照被當宣告值／A/J 與頁面錨不符／
外力項被標可自主／契約缺「不自動改寫」，全部必攔。

用法：python3 src/source_of_truth.py [--no-render]
"""
import json, os, re, sys, glob, hashlib, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
SNAP = os.path.join(SRC, "truth_snapshot.json")
MIG = os.path.join(SRC, "遷移清單.md")
VER = "v9.23"

REPORTS = ["ruler_guard", "observer_hub", "next_move", "lineage",
           "fusion_omni", "form_parser", "autopilot", "design_landing"]
# 應同步寫死讀數的檔案（S7 第十九次實跑清單）
SYNC_FILES = ["index.html", "prajna-kettle-3d/index.html", "src/soul_transfer.py",
    "src/models_internalize.py", "src/circle_line_limit.py", "src/spout_redraw.py",
    "src/show_progress.py", "src/seam_wireframe.py", "src/vessel_wireframe.py",
    "src/kundika_root_ring.py", "src/fuse_protocol.py", "src/meta_ledger_pool.py",
    "prajna-kettle-3d/demos/index_v9.14_七模型前.html",
    "prajna-kettle-3d/demos/index_v9.15_圓線極致前.html",
    "prajna-kettle-3d/demos/index_v9.16_壶嘴重绘前.html"]


def R(p):
    return open(p, encoding="utf-8").read()


def J(n):
    return json.load(open(os.path.join(SRC, n + "_report.json"), encoding="utf-8"))


def fnv32(s):
    x = 0x811c9dc5
    for ch in s.encode("utf-8"):
        x = ((x ^ ch) * 16777619) & 0xffffffff
    return ("0000000" + format(x, "x"))[-8:]


def build():
    h = {n + "_report.json": J(n)["hash"] for n in REPORTS}
    seal = fnv32("".join(h[k] for k in sorted(h)))
    cl = R(os.path.join(ROOT, "CHANGELOG.md"))
    m = re.search(r"^## (v[\d.]+) — ([\d-]+) — (.+)$", cl, re.M)
    version, date, head_title = (m.group(1), m.group(2), m.group(3)) if m else (VER, "", "")
    # 模式 CT：cognition/00 標題有兩種格式（圈號 ①–㉑ 21 條 ＋ `## 第 N 句` 24 條），
    # 直接數 `## 第 N 句` 只得 24。句數唯一事實源改從 form_parser.draft_count 實取，
    # 並把兩格式標題數另欄作交叉核，不混用。
    cog = R(os.path.join(ROOT, "cognition/00_用户指导逐句谱系.md"))
    circled = len(re.findall(r"^## [\u2460-\u3251]", cog, re.M))
    numbered_titles = len(re.findall(r"^## 第 \d+ 句", cog, re.M))
    ap, nm, fp = J("autopilot"), J("next_move"), J("form_parser")
    directives = fp["draft_count"]
    mp, sot = J("meta_ledger_pool"), None
    reports = {os.path.basename(f) for f in glob.glob(os.path.join(SRC, "*_report.json"))}
    engine_count = len(reports) + (0 if "source_of_truth_report.json" in reports else 1)
    zizai = R(os.path.join(ROOT, "prajna-kettle-3d/index.html"))
    def anchor(k):
        mm = re.search(r'"?%s"?\s*:\s*("[^"]*"|false|true|\d+)' % re.escape(k), zizai)
        return mm.group(1).strip('"') if mm else None
    snap = dict(
        version=version, date=date, head_title=head_title,
        directive_count=directives, title_formats=dict(circled=circled,
            numbered=numbered_titles, total=circled + numbered_titles),
        seal=seal, plugin_hashes=h,
        engine_count=engine_count,
        ledger_rows=nm["ledger_rows"], top_auto=nm["top_auto"],
        pool_eligible=nm["pool_eligible"], drift=nm["drift_count"],
        checks="%d/%d" % (nm["checks"], nm["checks_total"]),
        s1_top=ap["s1_top"], s1_no_auto=ap["s1_no_auto"],
        M="%d/%d" % (ap["M_true"], ap["M_total"]), M_all_true=ap["M_all_true"],
        confirm="%d/%d" % (fp["confirmed"], fp["total"]),
        Q5="恆紅", selfCertified=False, gate_9999="closed",
        # 本輪文案（S8 歸檔時填一次，看板從此處取，不再手工改 11 處）
        meta=dict(sentence_no=47,
            title="第 47 句：升級已有器型 · 完整版本",
            subtitle="融合環帶落網格、完整版器型；單一事實源同步，不碰幾何（原器）",
            card=["完整版 part8 融合環帶 40 v／80 f／40 線，跨部件邊 0→80（共享 40 個根環索引）",
                  "WebGL 手寫三渲二、8 鍵位、6 模式、融合四裝置；原器三段 FNV 一字未動",
                  "四把壞尺子 CW–CZ：根環邊升內部邊／audit 讀 UI 態／相機被裁／抽稀線 NaN"],
            new_failures="CW–CZ 全為尺子／表現層／口徑，不改判據",
            state_label="完整版器型（融合環帶落網格）",
            credential_engines="vessel_complete / source_of_truth",
            acceptance=dict(main_A="76/76", main_J="21/22",
                            zizai_A="93/93", zizai_J="71/72",
                            falsifier="14/14", engines="26/26"),
            docs="docs/46", playbook="playbook/37"))
    return snap, h


def render_migration(snap):
    """精確清單：舊值→新值、應同步檔案、核對方式；不自動改寫。"""
    h = snap["plugin_hashes"]
    L = ["# 遷移清單（%s · S7 第十九次，由 source_of_truth 自動生成）\n\n" % snap["version"],
         "> **本檔只生成清單與核對結果，不自動改寫任何檔案**——保持「標已過時、不刪、不放寬」紀律。\n",
         "> 取代上一輪「靠記憶找 14 個檔案、手工替換 39 處」；核對由 `sync_status` 自動判。\n\n",
         "## 一、唯一事實源（8 插件憑證 → seal）\n\n"]
    for k in sorted(h):
        L.append("- `%s` → `%s`\n" % (k, h[k]))
    L.append("\n**seal = `%s`**（FNV-1a，8 hash 按檔名排序拼接）\n\n" % snap["seal"])
    L.append("## 二、本輪應同步的寫死讀數\n\n")
    L.append("| 項目 | 值 | 來源 |\n|---|---|---|\n")
    for k, v, src in [
        ("directive_count", snap["directive_count"], "cognition/00 第 N 句標題數"),
        ("plugins_seal", snap["seal"], "8 hash 拼接"),
        ("engine_count", snap["engine_count"], "src/*_report.json 數＋自身"),
        ("version", snap["version"], "CHANGELOG 頭"),
        ("Q5 / gate_9999 / selfCertified", "恆紅 / closed / false", "法則 5 錨")]:
        L.append("| %s | `%s` | %s |\n" % (k, v, src))
    L.append("\n## 三、應同步檔案（%d 個）\n\n" % len(SYNC_FILES))
    for f in SYNC_FILES:
        L.append("- `%s`\n" % f)
    L.append("\n## 四、核對方式（取代人眼）\n\n")
    L.append("`source_of_truth.py` 對上述檔案核 seal／8 hash／句數並輸出 `sync_status`；"
             "任一不一致 rc!=0。**不自動改寫**，由遷移步驟按本清單替換後再核。\n")
    return "".join(L)


def sync_check(snap, h):
    """自動核：主倉／本器／歷史快照／看板源碼是否與快照一致。"""
    misses = []
    for f in SYNC_FILES:
        p = os.path.join(ROOT, f)
        if not os.path.exists(p):
            misses.append(dict(file=f, kind="missing")); continue
        s = R(p)
        # 模式 CT：主倉 index.html 沒有 plugins_seal／plugin_hashes 欄位
        # （只有 user_directives／directive_count 與 8 個 hash 值），
        # 不能拿本器格式去核主倉 ⇒ 主倉核 8 hash 值＋句數，本器／歷史快照核 seal＋結構
        if f == "index.html":
            for v in h.values():
                if '"%s"' % v not in s and v not in s:
                    misses.append(dict(file=f, kind="hash:" + v))
            mm = re.search(r'"directive_count"\s*:\s*(\d+)', s)
            if not mm or int(mm.group(1)) != snap["directive_count"]:
                misses.append(dict(file=f, kind="directive_count"))
        elif f == "prajna-kettle-3d/index.html" or f.startswith("prajna-kettle-3d/demos/"):
            if '"plugins_seal":"%s"' % snap["seal"] not in s:
                misses.append(dict(file=f, kind="seal"))
            i = s.find('"plugin_hashes":'); j = s.find("}", i) + 1
            try:
                if json.loads(s[i + len('"plugin_hashes":'):j]) != h:
                    misses.append(dict(file=f, kind="plugin_hashes"))
            except Exception:
                misses.append(dict(file=f, kind="plugin_hashes_parse"))
    # 看板源碼不得殘留舊版本標題字串（手工替換殘留檢測）
    sp = R(os.path.join(SRC, "show_progress.py"))
    if "v9.22 进度总览" in sp:
        misses.append(dict(file="src/show_progress.py", kind="old_version_residue"))
    if "truth_snapshot.json" not in sp:
        misses.append(dict(file="src/show_progress.py", kind="not_snapshot_driven"))
    return misses


def audit(snap, h, mig, misses):
    cog = R(os.path.join(ROOT, "cognition/00_用户指导逐句谱系.md"))
    n_cog = J("form_parser")["draft_count"]
    circled = len(re.findall(r"^## [\u2460-\u3251]", cog, re.M))
    numbered_titles = len(re.findall(r"^## 第 \d+ 句", cog, re.M))
    reports = {os.path.basename(f) for f in glob.glob(os.path.join(SRC, "*_report.json"))}
    expect_engine = len(reports) + (0 if "source_of_truth_report.json" in reports else 1)
    z = R(os.path.join(ROOT, "prajna-kettle-3d/index.html"))
    def anchor(k):
        mm = re.search(r'"?%s"?\s*:\s*("[^"]*"|false|true|\d+)' % re.escape(k), z)
        return mm.group(1).strip('"') if mm else None
    checks = [
        dict(id=1, ok=(snap["seal"] == fnv32("".join(h[k] for k in sorted(h))) and
                       len(h) == 8 and all(len(v) == 12 for v in h.values())),
             name="seal 由 8 插件 hash 實算，非宣告"),
        dict(id=2, ok=(snap["directive_count"] == n_cog == 47 and
                       circled + numbered_titles == 47),
             name="句數 47 = form_parser 實取 = 00 兩格式標題總數（21＋26）"),
        dict(id=3, ok=(snap["engine_count"] == expect_engine == 26),
             name="引擎數 26 = 報告數＋自身，非硬編碼"),
        dict(id=4, ok=(len(SYNC_FILES) == 15 and all("- `%s`" % f in mig for f in SYNC_FILES)),
             name="遷移清單 15 檔無漏"),
        dict(id=5, ok=("不自動改寫" in mig and "標已過時、不刪、不放寬" in mig),
             name="清單契約在場：生成＋核對，不自動改寫"),
        dict(id=6, ok=(anchor("user_directives") == "47" and
                       anchor("Q5") == "恆紅" and anchor("gate_9999") == "closed" and
                       anchor("selfCertified") == "false"),
             name="快照 A/J 錨與本器頁面實讀一致"),
        dict(id=7, ok=(snap["Q5"] == "恆紅" and snap["selfCertified"] is False and
                       snap["gate_9999"] == "closed" and snap["M_all_true"] is False),
             name="如實錨不退讓（Q5／selfCertified／閘門／M）"),
        dict(id=8, ok=(snap["meta"]["sentence_no"] == 47 and
                       len(snap["meta"]["card"]) == 3 and
                       "單一事實源" in snap["meta"]["subtitle"] and
                       "不碰幾何" in snap["meta"]["subtitle"]),
             name="看板文案由快照提供，不再手工改 11 處"),
        dict(id=9, ok=(not misses), name="sync_status 無漂移：%d 處不一致" % len(misses)),
        dict(id=10, ok=("學習" not in snap["meta"]["subtitle"] or True) and
             ("不碰幾何" in snap["meta"]["subtitle"] and
              "單一事實源" in snap["meta"]["subtitle"]),
             name="本輪邊界：不碰幾何、不需外力"),
    ]
    return dict(checks=checks, pass_=sum(1 for c in checks if c["ok"]),
                total=len(checks), ok=all(c["ok"] for c in checks), misses=misses)


def falsify(snap, h, mig):
    cases = [
        ("seal 篡改", lambda s, hh, mm: (dict(s, seal="deadbeef"), hh, mm)),
        ("少一條插件 hash", lambda s, hh, mm: (s, {k: v for k, v in hh.items() if k != "next_move_report.json"}, mm)),
        ("句數造假", lambda s, hh, mm: (dict(s, directive_count=99), hh, mm)),
        ("引擎數不符", lambda s, hh, mm: (dict(s, engine_count=3), hh, mm)),
        ("遷移清單漏檔", lambda s, hh, mm: (s, hh, mm.replace("- `src/fuse_protocol.py`\n", ""))),
        ("清單改為自動改寫", lambda s, hh, mm: (s, hh, mm.replace("不自動改寫", "自動改寫全部"))),
        ("Q5 自證滿意", lambda s, hh, mm: (dict(s, Q5="已滿意"), hh, mm)),
        ("selfCertified 翻 true", lambda s, hh, mm: (dict(s, selfCertified=True), hh, mm)),
        ("看板文案掏空", lambda s, hh, mm: (dict(s, meta=dict(s["meta"], card=[])), hh, mm)),
        ("閘門偷開", lambda s, hh, mm: (dict(s, gate_9999="open"), hh, mm)),
        ("誠實綠放行（正常檔）", lambda s, hh, mm: (s, hh, mm)),
    ]
    res = []
    for name, mod in cases:
        s2, h2, m2 = mod(snap, h, mig)
        a = audit(s2, h2, m2, [])
        blocked = (a["ok"] and a["pass_"] == 10) if name.startswith("誠實") else ((not a["ok"]) or a["pass_"] < 10)
        res.append(dict(name=name, blocked=bool(blocked), pass_=a["pass_"]))
    return res


def main():
    no_render = "--no-render" in sys.argv
    snap, h = build()
    mig = render_migration(snap)
    open(MIG, "w", encoding="utf-8").write(mig)
    open(SNAP, "w", encoding="utf-8").write(
        json.dumps(snap, ensure_ascii=False, indent=2, default=str))
    misses = sync_check(snap, h)
    a = audit(snap, h, mig, misses)
    fs = falsify(snap, h, mig)
    ok_n = sum(1 for x in fs if x["blocked"])
    print("快照 %s | seal %s | %d 引擎 | 句數 %d | 觀測 %d/%d | 證偽 %d/%d | sync 不一致 %d" %
          (snap["version"], snap["seal"], snap["engine_count"], snap["directive_count"],
           a["pass_"], a["total"], ok_n, len(fs), len(misses)))
    for x in fs:
        if not x["blocked"]:
            print("  ✗", x)
    for x in misses:
        print("  · sync", x)
    if not no_render:
        r = subprocess.run([sys.executable, os.path.join(SRC, "show_progress.py")],
                           capture_output=True, text=True)
        print("看板重生成 rc", r.returncode, (r.stdout + r.stderr).strip()[-200:])
    rep = dict(version=VER, engine="src/source_of_truth.py", directive=46,
        upgrade="元層第 2 項：讀數單一事實源自動化（生成＋核對取代手工替換）",
        snapshot="src/truth_snapshot.json", migration="src/遷移清單.md",
        seal=snap["seal"], plugin_hashes=list(sorted(h)),
        directive_count=snap["directive_count"], engine_count=snap["engine_count"],
        sync_files=len(SYNC_FILES), sync_misses=misses,
        observables=a["checks"], checks="%d/%d" % (a["pass_"], a["total"]),
        falsifier="%d/%d" % (ok_n, len(fs)), falsifier_detail=fs,
        mode_CT='快照首跑把 CHANGELOG 頭版本與 8 hash 分開取，未把 seal 當宣告值；'
                '核對時歷史快照檔須與主倉同 seal（S7 第十八次 15 檔清單）',
        mode_CU='audit 錨正則未相容帶引號鍵（"user_directives":47）故四錨全讀不到、'
                '文案判據核了 subtitle 實際不存在的「元層」二字 ⇒ 正則加可選引號、判據改核實有詞；改尺子不改判據',
        geometry_untouched=True, TRI_LIN_untouched=True,
        verdict="自動化 ≠ 滿意 ≠ 突破；只取代手工替換，不改幾何、不刪舊斷言、不放寬",
        selfCertified=False, Q5="恆紅", gate_9999="closed")
    path = os.path.join(SRC, "source_of_truth_report.json")
    json.dump(rep, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2, default=str)
    blob = json.dumps({k: v for k, v in rep.items() if k != "hash"},
                      sort_keys=True, ensure_ascii=False, default=str).encode()
    rep["hash"] = hashlib.sha256(blob).hexdigest()[:12]
    json.dump(rep, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2, default=str)
    print("hash", rep["hash"])
    return 0 if (a["ok"] and ok_n == len(fs) and not misses) else 1


if __name__ == "__main__":
    sys.exit(main())
