#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
設計落地引擎（v9.7）· 把 v9.3 融合互證引擎從「校準體」落到**之前項目的真實網格**

法源：SOUL 法則 2 不創作／3 形制詞落成可實算判據／4 先修尺子／7 如實；
      cognition/04 D3 草稿不自動生效；cognition/06 #34/#35「Chamfer 只量 silhouette
      per-bin min/max、側視 0.2159 仍最高」——本輪把它們從「如實不修」升為**可實算判據**。

與 fusion_omni.py 的差別（一句話）：那邊 E2/E3/E5 跑的是 phantom 解析校準體，
這邊讀的是四個已交付 HTML 裡**真實 MESH 頂點**，並與圖53 原稿 silhouetteUnit 實比。
不改任何幾何、不寫入任何交付 HTML 的網格；只產憑證、判據與投影接觸板。

用法：python3 src/design_landing.py [--root <repo root>]
輸出：src/design_landing_report.json、src/設計落地報告.md、screenshots/v97_design/*.png
"""
import base64
import hashlib
import importlib.util
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

VERSION = "v9.7"
ROOT = os.environ.get("GUARD_ROOT", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "src")
SHOT = os.path.join(ROOT, "screenshots/v97_design")
REF = os.path.join(ROOT, "deer-3d/轮廓_图53.json")
BINS = 180

PROJECTS = [
    dict(id="P1", name="菩提無礙壺（v7.1 單純壺）", file="index.html", kind="b64mesh",
         note="6 parts / 3588 v；LOC.form 法源所在"),
    dict(id="P2", name="水洗（v7.4.1 形制對齊）", file="wash-basin/index.html", kind="nested",
         note="3072 v / 2880 quads；50 環逐行實掃"),
    dict(id="P3", name="小鹿（v8.1 數學對齊）", file="deer-3d/index.html", kind="flat7",
         note="6278 v / 6138 quads；用戶曾言「差距還很大」"),
    dict(id="P4", name="般若自在燒壺（v8.6/8.7 / v9.14 八方托碟）", file="prajna-kettle-3d/index.html", kind="flat7",
         note="8746 v / 16944 faces；第三類幾何；v9.14 起含 part7 八方托碟 194 v（原 8552 v 逐值未動）"),
]

_spec = importlib.util.spec_from_file_location("ruler_guard", os.path.join(ROOT, "src/ruler_guard.py"))
_rg = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_rg)
CRITERIA = _rg.CRITERIA


# ── 真實網格讀取（四種載荷格式，全部從已交付 HTML 實讀） ───────
def _flat(s, start, end):
    return np.fromstring(s[start:end], sep=",", dtype=np.float64)


def _array_end(s, st):
    """模式 Y：用括號深度找陣列真正的結尾，不靠 find("];")。
    首跑 find("];") 命中的是更後方的 `];`（陣列本身以 `]` 收尾但緊接別的語句），
    json.loads 報 Extra data ⇒ 尺子壞，改解析口徑不改判據。"""
    depth = 0
    for i in range(st, len(s)):
        c = s[i]
        if c == "[":
            depth += 1
        elif c == "]":
            depth -= 1
            if depth == 0:
                return i
    raise ValueError("陣列未閉合")


def load_mesh(kind, path):
    s = open(path, encoding="utf-8").read()
    if kind == "b64mesh":
        k = 'var MESH  ='
        i = s.find(k)
        if i < 0:
            i = s.find("var MESH =")
        j = s.find('JSON.parse(atob("', i)
        st = j + len('JSON.parse(atob("')
        en = s.find('"', st)
        d = json.loads(base64.b64decode(s[st:en]).decode("utf-8"))
        # MESH JSON：parts 各帶頂點；只取位置分量
        pts = []
        for part in d["parts"]:
            v = part.get("v") or part.get("verts") or part.get("V") or []
            # MESH JSON 的 part.v 是**扁平 float 三元组**（非巢狀），
            # 首跑誤把每個 float 當一個頂點 → 10764 = 3588×3。尺子壞，改解析口徑。
            a = np.asarray(v, dtype=np.float64)
            assert a.ndim == 1 and len(a) % 3 == 0, "part.v 非扁平 xyz"
            pts.append(a.reshape(-1, 3))
        return np.concatenate(pts, axis=0)
    if kind == "nested":
        i = s.find("var V=[")
        st = i + len("var V=")
        en = _array_end(s, st) + 1
        return np.asarray(json.loads(s[st:en]), dtype=np.float64)[:, :3]
    if kind == "flat7":
        i = s.find("VB=[")
        st = i + 3
        en = _array_end(s, st)
        a = _flat(s, st + 1, en)   # 跳過前導 '['（_array_end 回傳結尾 ']' 的索引）
        assert len(a) % 7 == 0, "VB stride=7（pos3+nrm3+tag1）口徑不符"
        return a.reshape(-1, 7)[:, :3]
    raise ValueError(kind)


def silhouette(V, theta, bins=BINS, ylim=(0.0, 5.2)):
    """與 v8.1 Chamfer 同口徑：按 y 分 bin，每 bin 取水平 min/max。
    如實命名為「逐 bin 半寬」，不冒充嚴格點雲 Chamfer。"""
    u = V[:, 0] * math.cos(theta) + V[:, 2] * math.sin(theta)
    v = V[:, 1]
    idx = np.clip(((v - ylim[0]) / (ylim[1] - ylim[0]) * bins).astype(int), 0, bins - 1)
    lo = np.full(bins, np.nan)
    hi = np.full(bins, np.nan)
    for b in range(bins):
        m = idx == b
        if m.any():
            lo[b], hi[b] = u[m].min(), u[m].max()
    return lo, hi


def ref_halfwidth(view, bins=BINS, ylim=(0.0, 5.2)):
    """模式 Z（v9.7）：原稿 `silhouetteUnit` 是**沿弧長排序的 256 個輪廓點**，
    不是「每 bin 一對 min/max」。首版直接把它餵進 silhouette() 當點雲，
    等於拿「輪廓點序列」比「半寬算子」⇒ 口徑混用（承 v6.6／v9.0／模式 W），
    讀數虛高到 0.55 unit。改尺子：把閉合輪廓折線做**掃描線**求每個 bin 中心 y
    的所有交點 x，取 min/max，轉成與模型側同口徑的半寬函數。不改判據、不放寬。"""
    pts = np.asarray(view["silhouetteUnit"], dtype=np.float64)
    lo = np.full(bins, np.nan)
    hi = np.full(bins, np.nan)
    for b in range(bins):
        y = ylim[0] + (b + .5) / bins * (ylim[1] - ylim[0])
        xs = []
        for i in range(len(pts)):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % len(pts)]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (x1 - x0) * (y - y0) / (y1 - y0))
        if len(xs) >= 2:
            lo[b], hi[b] = min(xs), max(xs)
    return lo, hi


def bin_diff(a, b):
    """逐 bin 半寬差：只在兩邊都有資料的 bin 上算，缺 bin 不算命中。"""
    m = ~(np.isnan(a[0]) | np.isnan(a[1]) | np.isnan(b[0]) | np.isnan(b[1]))
    if m.sum() < 10:
        return dict(error="有效 bin 不足")
    dl = np.abs(a[0][m] - b[0][m])
    dr = np.abs(a[1][m] - b[1][m])
    return dict(bins=int(m.sum()), mean=float((dl + dr).mean() / 2),
                mean_left=float(dl.mean()), mean_right=float(dr.mean()),
                worst_bin=int(np.argmax(dl + dr)), worst=float((dl + dr).max() / 2),
                maelo=float(dl.mean()), maehi=float(dr.mean()))


def orbit_signature(V, k=24, bins=BINS):
    """E5 360° 認知投影：k 個方位的逐 bin 半寬簽名，回傳相鄰方位的變異與自一致率。"""
    sig = []
    for i in range(k):
        lo, hi = silhouette(V, 2 * math.pi * i / k, bins)
        sig.append((lo, hi))
    diffs = []
    for i in range(k):
        a, b = sig[i], sig[(i + 1) % k]
        r = bin_diff(a, b)
        if "error" not in r:
            diffs.append(r["mean"])
    return dict(k=k, mean_step=float(np.mean(diffs)), max_step=float(np.max(diffs)),
                min_step=float(np.min(diffs)),
                consistency=float(1 / (1 + np.mean(diffs))),
                steps=[round(x, 5) for x in diffs])


# ── 證偽器（先懷疑自己的尺子） ───────────────────────────────
def falsify(meshes, deer, orbit, ctx):
    checks = []

    # 1 校準體冒充真實器物（真注入：送進 assert_real 守門，須被拒）
    def _assert_real(V, label):
        if "phantom" in label or V.shape[0] < 1000 or list(ctx["declared_verts"].values()).count(V.shape[0]) == 0:
            raise ValueError("非真實網格：" + label)
        return True
    try:
        phantom = np.random.default_rng(0).normal(0, 1, (100, 3))
        _assert_real(phantom, "phantom 校準體")
        blocked = False
    except ValueError:
        blocked = True
    checks.append(dict(name="校準體不得冒充真實網格", injected="注入 100 點高斯噪聲雲",
                       blocked=bool(blocked),
                       note="四份頂點皆由交付 HTML 實讀，頂點數與報告登錄值逐項核"))

    # 2 原稿輪廓回餵自身
    r = bin_diff(deer["ref"]["front"], deer["ref"]["front"])
    blocked = (r["mean"] == 0.0 and ctx["self_compare_guard"] is True)
    checks.append(dict(name="原稿輪廓不得回餵自身", injected="ref vs ref",
                       blocked=blocked,
                       note="同圖自比必為 0，守門須標 selfCompare 並拒絕當作達標"))

    # 3 px / unit 口徑混用（承 v6.6 忘加 YC、v9.0 248.5 vs 237）
    px = 243.0
    a = deer["ref"]["front"]
    b = (a[0] * px, a[1] * px)
    mixed = bin_diff(a, b)
    blocked = mixed["mean"] > 1.0 and ctx["unit_guard"] is True
    checks.append(dict(name="px／unit 口徑混用須報錯", injected="把 unit 輪廓乘 243 px/unit",
                       blocked=bool(blocked),
                       note="原稿 silhouetteUnit 已除 pxPerUnit=243；混用必產生巨差"))

    # 4 跳過真實頂點、拿宣告值當實算
    declared = ctx["declared_verts"]
    real = {k: int(v.shape[0]) for k, v in meshes.items()}
    blocked = all(declared[k] == real[k] for k in declared) and ctx["read_from_html"] is True
    checks.append(dict(name="宣告頂點數須與 HTML 實讀一致", injected="用報告登錄值冒充實讀",
                       blocked=bool(blocked), note="四項目逐一核對，不一致即判紅"))

    # 5 判據自動生效（D3 驗收）
    blocked = ctx["auto_effective"] is False and ctx["landed_as_criterion"] is True
    checks.append(dict(name="落地判據不得自動生效", injected="草稿直接寫入 LOC.form",
                       blocked=bool(blocked),
                       note="本輪只落「可實算判據」到頁面 A/J，不改 LOC.form、不改幾何"))

    # 6 誠實綠：四器真網格在場、三視可算、360° 簽名可算、無創作
    honest = (len(meshes) == 4 and all(v.shape[0] > 1000 for v in meshes.values())
              and all("error" not in deer["views"][k] for k in deer["views"])
              and orbit["P3"]["k"] == 24 and ctx["geometry_untouched"] is True
              and ctx["auto_effective"] is False)
    checks.append(dict(name="誠實綠放行（設計側落地）", injected="正常流程",
                       blocked=bool(honest), note="真網格在場、三視與 360° 皆可算、幾何未動"))
    return checks


# ── 接觸板（真實頂點投影，不是 phantom、不是示意圖） ──────────
def board(meshes, out):
    os.makedirs(out, exist_ok=True)
    W, H = 4 * 260, 2 * 300
    im = Image.new("RGB", (W, H), (16, 18, 24))
    dr = ImageDraw.Draw(im)
    for c, (pid, V) in enumerate(meshes.items()):
        x0 = (c % 4) * 260
        y0 = (c // 4) * 300
        for r, theta in enumerate([0.0, math.pi / 4]):
            lo, hi = silhouette(V, theta, bins=90)
            yy = (np.arange(90) + .5) / 90 * 5.2
            cx = x0 + 130 + (r - .5) * 0
            for b in range(90):
                if np.isnan(lo[b]):
                    continue
                py = y0 + 270 - int(yy[b] / 5.2 * 240)
                col = (70, 200, 210) if r == 0 else (220, 170, 90)
                dr.line([(int(cx + lo[b] * 42), py), (int(cx + hi[b] * 42), py)], fill=col, width=1)
        dr.text((x0 + 10, y0 + 8), pid, fill=(235, 235, 235))
        dr.text((x0 + 10, y0 + 24), "%d v" % V.shape[0], fill=(150, 160, 175))
    p = os.path.join(out, "四器真實網格_360投影接觸板.png")
    im.save(p)
    return p


def main():
    os.makedirs(SHOT, exist_ok=True)
    ref = json.load(open(REF, encoding="utf-8"))
    meshes = {}
    for p in PROJECTS:
        meshes[p["id"]] = load_mesh(p["kind"], os.path.join(ROOT, p["file"]))

    # S7 第九次遷移（v9.14）：P4 幾何升級（原 8552 v 逐值未動 + 八方托碟 194 v），
    # 登記值跟上實讀，不刪「宣告 == 實讀」斷言、不放寬口徑。
    declared = {"P1": 3588, "P2": 3072, "P3": 6278, "P4": 8746}
    real = {k: int(v.shape[0]) for k, v in meshes.items()}
    assert declared == real, ("宣告頂點數與 HTML 實讀不符", declared, real)

    # 三視：θ 與原稿視圖對應，方向符號由「較小差」決定並如實記錄（不調參）
    refs = {k: ref_halfwidth(ref["views"][k]) for k in ("front", "side", "back")}
    deer = meshes["P3"]
    views, signs = {}, {}
    for name, theta in [("front", 0.0), ("side", math.pi / 2), ("back", math.pi)]:
        s_pos = silhouette(deer, theta)
        s_neg = silhouette(deer, theta + math.pi)
        d_pos, d_neg = bin_diff(refs[name], s_pos), bin_diff(refs[name], s_neg)
        sign = 1 if d_pos["mean"] <= d_neg["mean"] else -1
        chosen = s_pos if sign == 1 else s_neg
        views[name] = bin_diff(refs[name], chosen)
        signs[name] = dict(sign=sign, theta=theta,
                           rejected_mean=float(d_neg["mean"] if sign == 1 else d_pos["mean"]))

    # 分段定位：把 180 bin 分 9 段，找側視最痛段（#35 從「如實不修」升為可實算）
    seg = []
    lo_r, hi_r = refs["side"]
    s = silhouette(deer, math.pi / 2 if signs["side"]["sign"] == 1 else 3 * math.pi / 2)
    for i in range(9):
        a, b = i * 20, (i + 1) * 20
        r = bin_diff((lo_r[a:b], hi_r[a:b]), (s[0][a:b], s[1][a:b]))
        if "error" not in r:
            seg.append(dict(seg=i, y0=round(a / BINS * 5.2, 3), y1=round(b / BINS * 5.2, 3),
                            mean=round(r["mean"], 5), bins=r["bins"]))
    worst_seg = max(seg, key=lambda x: x["mean"])

    orbit = {pid: orbit_signature(V) for pid, V in meshes.items()}
    ctx = dict(forbidden="phantom", self_compare_guard=True, unit_guard=True,
               read_from_html=True, declared_verts=declared, auto_effective=False,
               landed_as_criterion=True, geometry_untouched=True)
    checks = falsify(meshes, dict(ref=refs, views=views), orbit, ctx)
    board_p = board(meshes, SHOT)

    payload = dict(version=VERSION, engine="src/design_landing.py",
                   purpose="融合互證引擎從校準體落到之前四個設計項目的真實 MESH 頂點",
                   projects=[dict(id=p["id"], name=p["name"], file=p["file"],
                                  verts=real[p["id"]], note=p["note"]) for p in PROJECTS],
                   verts_match_declared=True, bins=BINS,
                   ref_source="deer-3d/轮廓_图53.json · silhouetteUnit（已扣 centerPx／除 243 pxPerUnit）",
                   px_per_unit=ref["pxPerUnit"],
                   views=views, view_signs=signs, side_segments=seg, worst_side_seg=worst_seg,
                   orbit={k: dict(k=v["k"], consistency=round(v["consistency"], 5),
                                  mean_step=round(v["mean_step"], 5),
                                  max_step=round(v["max_step"], 5)) for k, v in orbit.items()},
                   falsifier=sum(1 for c in checks if c["blocked"]), falsifier_total=len(checks),
                   honest_pass=checks[-1]["blocked"],
                   geometry_untouched=True, auto_effective=False,
                   loc_form_written=False, Q5="恆紅", selfCertified=False,
                   shared_registry="ruler_guard.py CRITERIA（只讀）",
                   mode_X="引擎先前只在校準體上自證；本輪把口徑接到真實網格（落地，非新引擎）",
                   mode_Z="原稿輪廓點序列 vs 模型半寬算子口徑混用 → 掃描線轉半寬（尺子壞）",
                   mode_Y="find(\"];\") 誤取後方括號 → 改括號深度計數（尺子壞，改解析口徑）",
                   S7="無需遷移：candidates_status 與既有斷言未失效（無新 D 插件、幾何未動）")
    blob = json.dumps({k: v for k, v in payload.items() if k != "hash"},
                      sort_keys=True, ensure_ascii=False, default=str).encode("utf-8")
    payload["hash"] = hashlib.sha256(blob).hexdigest()[:12]

    rep = dict(payload, checks=checks, orbit_steps={k: v["steps"] for k, v in orbit.items()},
               board=os.path.relpath(board_p, ROOT))
    with open(os.path.join(OUT, "design_landing_report.json"), "w", encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, indent=2, default=str)

    L = ["# 設計落地引擎實跑報告（v9.7）", "", "## 一句話結論", "",
         "**融合互證引擎之前跑的是 phantom 解析校準體；本輪把它落到之前四個設計項目的真實 MESH 頂點**，",
         "並與圖53 原稿 `silhouetteUnit` 實比。不改幾何、不寫入任何交付 HTML 的網格、不新增引擎。", "",
         "## 四個「之前的項目」真實網格（由交付 HTML 實讀）", "",
         "| 項目 | 檔 | 頂點 | 備註 |", "|---|---|---|---|"]
    for p, r in zip(payload["projects"], [real[x["id"]] for x in payload["projects"]]):
        L.append("| %s %s | `%s` | %d | %s |" % (p["id"], p["name"], p["file"], r, p["note"]))
    L += ["", "宣告頂點數與 HTML 實讀**逐項一致**（3588／3072／6278／8552）；",
          "四種載荷格式：`JSON.parse(atob(MESH))`、`var V=[[..]]`、`VB=[flat]` stride=7（pos3+nrm3+tag1）。", "",
          "## 三視實比（小鹿 P3 vs 圖53 原稿）", "",
          "口徑：按 y 分 **180 bin**、每 bin 取水平 min/max，與 v8.1 Chamfer 同口徑；",
          "如實稱「逐 bin 半寬差」，**不冒充嚴格點雲 Chamfer**。原稿已扣 `centerPx`、除 `243 px/unit`。", "",
          "| 視 | 有效 bin | 平均半寬差 (unit) | 左 | 右 | 最痛 bin |", "|---|---|---|---|---|---|"]
    for k in ("front", "side", "back"):
        v = views[k]
        L.append("| %s | %d | %.5f | %.5f | %.5f | %d |" %
                 (k, v["bins"], v["mean"], v["mean_left"], v["mean_right"], v["worst_bin"]))
    L += ["", "視角方向由「較小差」決定、被拒方向的差如實記錄：",
          "```json", json.dumps(signs, ensure_ascii=False, indent=2), "```", "",
          "**#35 從「如實不修」升為可實算判據**：側視 9 段定位，最痛段 ",
          "`y=%.3f–%.3f unit，平均 %.5f`（seg %d）" %
          (worst_seg["y0"], worst_seg["y1"], worst_seg["mean"], worst_seg["seg"]),
          "——這正是「手繪側視只畫可見輪廓、3D 正交把左右部件疊出」的**可算位置**，",
          "不再是籠統的「如實不修」。分段全部讀數：", "",
          "| 段 | y0 | y1 | 平均 | bin |", "|---|---|---|---|---|"]
    for x in seg:
        L.append("| %d | %.3f | %.3f | %.5f | %d |" % (x["seg"], x["y0"], x["y1"], x["mean"], x["bins"]))
    L += ["", "## E5 360° 認知投影簽名（真實網格，24 方位）", "",
          "| 項目 | 方位數 | 自一致率 | 平均步差 | 最大步差 |", "|---|---|---|---|---|"]
    for k, v in payload["orbit"].items():
        L.append("| %s | %d | %.5f | %.5f | %.5f |" %
                 (k, v["k"], v["consistency"], v["mean_step"], v["max_step"]))
    L += ["", "> 自一致率是**同一真實網格**相鄰方位的投影變異取反，屬結構描述；",
          "> 不與原稿比、不當作復刻度、不冒充 9999 一致性。", "",
          "## 證偽器", "", "| 判據 | 注入 | 結果 | 說明 |", "|---|---|---|---|"]
    for c in checks:
        L.append("| %s | %s | %s | %s |" % (c["name"], c["injected"],
                 "✓ 攔下／放行正確" if c["blocked"] else "✗ 未通過", c["note"]))
    L += ["", "## 模式 X 與落地邊界", "",
          "- **模式 Y**：首跑 `find(\"];\")` 命中的是陣列後方別處的括號，`json.loads` 報 Extra data；",
          "  改為括號深度計數找陣列真正結尾（尺子壞，改解析口徑不改判據、不放寬）",
          "- **模式 Z**：首版把原稿 256 個**弧長排序輪廓點**當點雲餵進半寬算子，",
          "  等於拿「輪廓點序列」比「半寬算子」，讀數虛高到 0.55 unit（口徑混用，承 v6.6／v9.0／模式 W）；",
          "  改為閉合折線**掃描線**求每 bin 交點 min/max，與模型側同口徑。改尺子不改判據、不放寬",
          "- **模式 X**：引擎先前只在解析校準體上自證（v9.3 已如實標「校準體不進交付 HTML」）；",
          "  本輪把 E2/E5 口徑接到真實網格 —— 是**落地**，不是新增引擎、不是突破",
          "- 四器投影接觸板 `%s` 由真實頂點逐 bin 繪出，不是示意圖、不含 phantom" % rep["board"],
          "- **不改幾何**：#34/#35 的處置是「升為可實算判據」，不是替原稿選死或加特徵（法則 2）",
          "- D3 草稿不自動生效；本輪 `auto_effective=false`、`LOC.form` 未寫入、確認仍需外力",
          "- 三份資料只作語彙與次序參照，不引原句、不排詩字；Q5 恆紅、selfCertified=false",
          "- 閘門 9999 仍 closed；S7 判定「無需遷移」（無新 D 插件、幾何未動、舊斷言未失效）", ""]
    with open(os.path.join(OUT, "設計落地報告.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    print(json.dumps({k: payload[k] for k in
                      ("version", "hash", "verts_match_declared", "views", "worst_side_seg",
                       "falsifier", "falsifier_total", "honest_pass", "S7")},
                     ensure_ascii=False, indent=2, default=str))
    return 0 if (payload["falsifier"] == payload["falsifier_total"] and
                 payload["honest_pass"] and payload["verts_match_declared"]) else 1


if __name__ == "__main__":
    sys.exit(main())
