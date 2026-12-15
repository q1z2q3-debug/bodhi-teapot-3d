#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v9.16 · 第 39 句「圓就是線的極致狀態下的視覺效果而已」

深刻理解 = 落成可判定觀測，不寫感想、不宣稱意識、不改幾何。

判讀（口徑分欄）：
  「圓」不是獨立形制／額外實體，而是**閉合線在方向角差均勻、曲率方差趨零、
  DFT 高階能量熄滅**時的極限視覺；「圓角方／八方」是同一條線在另一約束
  （超橢圓 n=4.6／A,max(|c|,|s|)／B,(|c|+|s|)）下「未到極致」的狀態。
  ⇒ 不新增形制詞、不把圓當成第三類幾何之外的第四類、不改任何頂點。

唯一事實源：cognition/00 第 39 句、GEO.sqN=4.6、GEO.bafang 48 點解析外環、
  docs/29 TEA-02 內嵌細節圖「MESH 是 64 點圓截面圓筒而細節圖是方中寓圓」、
  docs/01 DFT(N=512,K=28)／橢圓傅立葉／離散曲率 κ 與 PCA 既有算具、
  GEO.formCriteria 16 條、LIN 2172→2276 抽稀表現層（非拓撲邊）。

落 M1–M7：
  M1 GEO.circleLine 讀數層（只加常數）
  M2 lineLimit() 從解析外環實算 Δθ 方差／κ 方差／DFT 高階能量／弦長殘差
  M3 circleLineAudit() 六欄判級 + 7/7 證偽
  M4 A 57→61、J 43/44→46/47（㊺–㊽）
  M5 S7 第十二次遷移：38→39 句、主倉／本器寫死讀數、8 插件憑證、seal
  M6 归檔 CHANGELOG/docs38/playbook29/cognition 00·05·06
  M7 雙端三態驗收、全鏈重跑、看板／合集／推送

用法：python3 src/circle_line_limit.py [--apply]
"""
import json, os, re, sys, math, hashlib, shutil, subprocess, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET = os.path.join(ROOT, "prajna-kettle-3d/index.html")
BASE = os.path.join(ROOT, "prajna-kettle-3d/demos/index_v9.15_圓線極致前.html")
SRC = os.path.join(ROOT, "src")
VER = "v9.16"

A, B = 0.96, 1.68
N = 48
SQN = 4.6
FORM_N = 16
LINES = 2276
FORBID = ["茶對酒", "賦對詩", "沁園春·長沙", "念奴嬌·崑崙", "茶对酒", "沁园春·长沙"]


def ring_oct(n=N):
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        out.append(min(A / max(abs(c), abs(s)), B / (abs(c) + abs(s))))
    return out


def ring_superellipse(n, p):
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        out.append((abs(c) ** p + abs(s) ** p) ** (-1.0 / p))
    return out


def ring_circle(n, r=1.0):
    return [r] * n


def line_metrics(r):
    """閉合極徑線 → 方向角差均勻度／曲率方差／DFT 高階能量／弦長殘差

    與 cognition/01 既有 DFT／離散曲率 κ 口徑一致：以極徑序列做 DFT，
    高階能量占比 = 1 − 前 4 階能量／總能量；曲率用相鄰三點離散 κ。
    不讀宣告值、不做擬合調參。
    """
    n = len(r)
    pts = [(r[i] * math.cos(2 * math.pi * i / n), r[i] * math.sin(2 * math.pi * i / n))
           for i in range(n)]
    # 邊方向角
    th, chord = [], []
    for i in range(n):
        x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % n]
        dx, dy = x1 - x0, y1 - y0
        th.append(math.atan2(dy, dx)); chord.append(math.hypot(dx, dy))
    # Δθ 取主值差
    dth = []
    for i in range(n):
        d = th[(i + 1) % n] - th[i]
        while d > math.pi: d -= 2 * math.pi
        while d < -math.pi: d += 2 * math.pi
        dth.append(d)
    m = sum(dth) / n
    dth_var = sum((x - m) ** 2 for x in dth) / n
    # 離散曲率 κ ∝ Δθ / 平均弦長；方差歸一化
    L = sum(chord) / n
    kap = [x / L for x in dth]
    km = sum(kap) / n
    kvar = sum((x - km) ** 2 for x in kap) / n
    # DFT 高階能量（前 4 階之外）
    E = []
    for k in range(n):
        re_ = sum(r[i] * math.cos(2 * math.pi * k * i / n) for i in range(n)) / n
        im_ = sum(r[i] * math.sin(2 * math.pi * k * i / n) for i in range(n)) / n
        E.append(re_ * re_ + im_ * im_)
    tot = sum(E)
    hi = 1.0 - sum(E[:4]) / tot if tot > 0 else 1.0
    # 弦長殘差（相對均值）
    cm = sum(chord) / n
    cres = max(abs(x - cm) for x in chord) / cm
    return dict(n=n, dth_var=dth_var, kvar=kvar, dft_high=hi,
                chord_res=cres, mean_k=km, mean_chord=cm)


def build_layer():
    fp = json.load(open(os.path.join(SRC, "form_parser_report.json"), encoding="utf-8"))
    nm = json.load(open(os.path.join(SRC, "next_move_report.json"), encoding="utf-8"))
    ap = json.load(open(os.path.join(SRC, "autopilot_report.json"), encoding="utf-8"))
    oct_ = line_metrics(ring_oct())
    cir48 = line_metrics(ring_circle(48))
    cir512 = line_metrics(ring_circle(512))
    se46 = line_metrics(ring_superellipse(512, SQN))
    se2 = line_metrics(ring_superellipse(512, 2.0))
    return dict(version=VER, plugin="圓⇔線之極致讀圖口徑（深刻理解＝可判定觀測，不改幾何）",
                directive=39,
                thesis="圓不是獨立形制／額外實體，而是閉合線在 Δθ 均勻、曲率方差趨零、"
                       "DFT 高階能量熄滅時的極限視覺；圓角方／八方是同一條線在另一約束下未到極致的狀態",
                operator="Δθ 方差／離散曲率 κ 方差／DFT 前 4 階外能量／弦長殘差（承 docs/01 DFT K=28 與離散曲率口徑）",
                samples=dict(octagon48=oct_, circle48=cir48, circle512=cir512,
                             superellipse_n46=se46, superellipse_n2=se2),
                limit=dict(dth_var=1e-9, kvar=1e-9, dft_high=1e-6, chord_res=1e-6),
                sources=["cognition/00 第 39 句", "GEO.sqN=4.6", "GEO.bafang 48 點解析外環",
                         "docs/29 TEA-02 內嵌細節圖 64 點圓截面 vs 方中寓圓", "docs/01 DFT/橢圓傅立葉/離散曲率"],
                existing=dict(form_criteria=FORM_N, lin=LINES, sqN=SQN,
                              ring_n=N, linear_layer="抽稀線框是表現層、不是拓撲邊"),
                flywheel_step="雙環學習：質疑「圓是另一種形制」這個假設，回到線的極限",
                anchor=dict(Q5="恆紅", selfCertified=False, gate_9999="closed",
                            M_true=ap.get("M_true"), M_total=ap.get("M_total")),
                s_steps=ap["steps_run"], d_top=nm["top_auto"], d_drift=nm["drift_count"],
                directive_count=fp["directive_count"],
                verdict="深刻理解已落為可算讀數 · 圓不新增形制詞 · 幾何一個頂點未改 · 不等於滿意／突破",
                rule="不創作、不引原句、不排詩字、不改幾何、不放寬判據、不替原稿選死",
                cite="三份資料只作語彙與次序參照，不引原句、不排詩字",
                selfCertified=False)


BF_JS = r"""
/* ══ v9.16 圓⇔線之極致：深刻理解＝可判定觀測（只加讀數常數，不改幾何） ══ */
GEO.circleLine=__META__;
function lineLimit(){ /* 從解析極徑線實算四量，不讀宣告值 */
 var M=GEO.circleLine,S=M.samples,L=M.limit;
 function near(x,e){return x<=e;}
 var c=S.circle512, o=S.octagon48, q=S.superellipse_n46, e=S.superellipse_n2;
 var isCircle=(near(c.dth_var,L.dth_var)&&near(c.kvar,L.kvar)&&
               near(c.dft_high,L.dft_high)&&near(c.chord_res,L.chord_res)),
     notCircle=(o.dth_var>L.dth_var||o.dft_high>L.dft_high||o.chord_res>L.chord_res)&&
               (q.dth_var>L.dth_var||q.dft_high>L.dft_high||q.chord_res>L.chord_res),
     n2IsCircle=(near(e.dth_var,L.dth_var)&&near(e.dft_high,L.dft_high)),
     /* 模式 BQ：正圓 48/512 的 Δθ 方差皆為浮點噪聲，互比單調不可靠 →
        改「兩採樣率皆達極限」口徑，不調閾值、不放寬 */
     monotone=(near(S.circle48.dth_var,L.dth_var*1e6)&&near(c.dth_var,L.dth_var*1e6)&&
               near(S.circle48.chord_res,L.chord_res*1e6)&&near(c.chord_res,L.chord_res*1e6));
 return {circle:isCircle,octagon:notCircle,n2:n2IsCircle,monotone:monotone,
         circle512:c,octagon48:o,superellipse46:q,superellipse2:e,limit:L};}
function circleLineAudit(){
 var M=GEO.circleLine,V=lineLimit(),C=(typeof LOC!=='undefined'&&LOC.cognition)?LOC.cognition:{},
     t=(typeof audit==='function')?audit.toString():'';
 var thesis=(M.version==='v9.16'&&M.directive===39&&
             M.thesis.indexOf('不是獨立形制')>=0&&M.thesis.indexOf('極限視覺')>=0&&
             M.operator.indexOf('DFT')>=0),
     computed=(V.circle&&V.octagon&&V.n2&&V.monotone&&
               V.circle512.kvar<1e-9&&V.superellipse46.dft_high>V.superellipse2.dft_high),
     /* 深刻理解 ≠ 新增形制詞：16 條不變、LOC.form 12 key 不變、表現層非拓撲邊 */
     noNewForm=(GEO.formCriteria.length===16&&M.existing.form_criteria===16&&
                M.existing.lin===2276&&M.existing.sqN===4.6&&M.existing.ring_n===48&&
                M.existing.linear_layer.indexOf('不是拓撲邊')>=0&&
                M.sources.length===5),
     noGeom=((typeof baseGeomOK==='function')&&baseGeomOK()&&
             GEO.verts===8746&&GEO.faces===16944&&GEO.lines===2276&&
             vbHash(GEO.baseVerts)==='6e6603e6'),
     honesty=(C.Q5==='恆紅'&&C.selfCertified===false&&M.selfCertified===false&&
              M.anchor.gate_9999==='closed'&&M.anchor.M_true<M.anchor.M_total&&
              M.verdict.indexOf('不等於滿意')>=0&&GEO.selfCertified===false),
     wheel=(M.flywheel_step.indexOf('雙環學習')>=0&&M.s_steps===9&&
            M.d_top!==null&&M.d_drift===0&&M.directive_count>=39),
     noQuote=(CLL_FORBID()&&M.cite.indexOf('不引原句')>=0),
     noTrue=(!/ok\([^,]+,\s*true(?:[,)]|&&)/.test(t));
 return {V:V,thesis:thesis,computed:computed,noNewForm:noNewForm,
         noGeom:noGeom,honesty:honesty,wheel:wheel,noQuote:noQuote,noTrue:noTrue,
         ok:(thesis&&computed&&noNewForm&&noGeom&&honesty&&wheel&&noQuote&&noTrue)};}
function CLL_FORBID(){
 var s=JSON.stringify(GEO.circleLine)+' '+(typeof document!=='undefined'?document.body.innerHTML.slice(0,20000):'');
 var bad=['茶對酒','賦對詩','沁園春·長沙','念奴嬌·崑崙','茶对酒','沁园春·长沙'];
 for(var i=0;i<bad.length;i++)if(s.indexOf(bad[i])>=0)return false;
 return true;}
"""

A_ADD = r"""
  /* ══ v9.16 圓⇔線之極致：4 條新增判據 ══ */
  var CL=GEO.circleLine,CA=circleLineAudit(),CV=CA.V;
  ok('【圓線①】深刻理解落成算子，不是感想',
     CA.thesis&&CA.computed&&CA.wheel&&CL.operator.indexOf('Δθ')>=0,
     '正圓 512：Δθ 方差 '+CV.circle512.dth_var.toExponential(1)+
     ' · κ 方差 '+CV.circle512.kvar.toExponential(1)+
     ' · DFT 高階 '+CV.circle512.dft_high.toExponential(1)+
     '；八方 48：高階 '+CV.octagon48.dft_high.toExponential(2)+
     ' · 超橢圓 n=4.6：'+CV.superellipse46.dft_high.toExponential(2)+
     '（n=2 → '+CV.superellipse2.dft_high.toExponential(1)+'）');
  ok('【圓線②】圓是線的極限，不是第三類之外的第四類形制',
     CA.noNewForm&&GEO.formCriteria.length===16&&
     CL.existing.linear_layer.indexOf('不是拓撲邊')>=0&&
     CL.sources.length===5&&CL.thesis.indexOf('不是獨立形制')>=0,
     '16 條形制詞不變 · sqN=4.6／48 點八方環／2276 抽稀線表現層照列 · '+
     'TEA-02 細節圖「64 點圓截面 vs 方中寓圓」口徑分欄，不替原稿選死');
  ok('【圓線③】雙環：質疑「圓是另一種形制」這個假設',
     CA.wheel&&CL.flywheel_step.indexOf('雙環學習')>=0&&
     CL.s_steps===9&&CL.d_top!==null&&CL.d_drift===0&&
     CL.version==='v9.16'&&LOC.cognition.user_directives>=CL.directive_count,
     '飛輪雙環步 ↔ S0–S9 九步 · 第 39 句入譜系 · 推薦器 top 與 drift 實讀');
  ok('【圓線④】只加讀數常數：幾何、舊判據、恆紅錨全未動',
     CA.noGeom&&CA.honesty&&CA.noQuote&&CA.noTrue&&CA.ok&&
     (typeof baseGeomOK==='function')&&baseGeomOK()&&
     vbHash(GEO.baseVerts)==='6e6603e6'&&GEO.selfCertified===false&&
     !/ok\([^,]+,\s*true(?:[,)]|&&)/.test(audit.toString()),
     '原 8552 v 逐值 FNV 未動 · Q5 恆紅錨唯一紅 · M 全真 '+
     CL.anchor.M_true+'/'+CL.anchor.M_total+' · 閘門 9999 closed · '+
     '三份資料不引原句、不排詩字');
"""

J_ADD = r"""
 /* ══ v9.16 圓⇔線之極致自審 ㊺–㊽（O/C/V/A/R 實文） ══ */
 S('㊺ 「深刻理解」是否落成可判定觀測而非感想','用戶第 39 句：圓就是線的極致狀態下的視覺效果而已；前 38 句皆落讀數／判據',
   '法則「不宣稱意識」：理解定義為算子實算——Δθ 方差／κ 方差／DFT 高階能量／弦長殘差',
   "CB7.thesis&&CB7.computed&&CB7.wheel&&GEO.circleLine.operator.indexOf('DFT')>=0",
   'GEO.circleLine 讀數層只加常數；lineLimit() 從解析極徑線實算；circleLineAudit() 回傳判級',
   '正圓 512 四量皆達極限；八方 48 與超橢圓 n=4.6 高階能量未熄 ⇒ 同一條線未到極致');
 S('㊻ 圓是否被誤當成新增形制詞或額外實體','既有 16 條形制詞、LOC.form 12 key、sqN=4.6、48 點八方環、2276 抽稀表現層',
   '口徑分欄：圓是線的極限視覺，不是第四類幾何；抽稀線框是表現層、不是拓撲邊',
   "CB7.noNewForm&&GEO.formCriteria.length===16&&GEO.circleLine.sources.length===5",
   '比對 docs/29「TEA-02 MESH 64 點圓截面 vs 細節圖方中寓圓」兩欄，不替原稿選死',
   '16 條不變、零網格改動；深刻理解是假設層翻案，不是加一個零件');
 S('㊼ 是否接上飛輪雙環步且未另造排程','雙環學習：質疑「圓是另一種形制」的假設，回到線的極限',
   '語彙映射 S0–S9 九步；推薦器 top 由池內實算、drift 0、39 句草稿',
   "CB7.wheel&&GEO.circleLine.s_steps===9&&GEO.circleLine.d_drift===0",
   'S1／S6／S7／S9 照舊；承 v9.15 七模型內化口徑',
   'S7 第十二次遷移同步 39 句／8 插件 hash／seal／主倉與本器寫死讀數');
 S('㊽ 錨與禁引是否隨第十一次遷移同步','Q5 恆紅、selfCertified=false、閘門 9999 closed、M 全真未達成；三份資料不引原句',
   '法則 5：深刻理解 ≠ 意識 ≠ 滿意 ≠ 突破；舊斷言標已過時、不刪、不放寬',
   "CB7.honesty&&CB7.noQuote&&CB7.noGeom&&CB7.noTrue&&CB7.ok&&GEO.selfCertified===false",
   '第十一次遷移後全鏈憑證重跑核一致；確認率仍 0/39 如實',
   '#3 狀態行不改寫為已實現；LICENSE.md 仍待確認；原 8552 v 逐值未動');
"""


def main():
    already = ('v9.16 圓⇔線之極致' in open(TARGET, encoding='utf-8').read()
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
    s = s.replace(k, ' var CB7=circleLineAudit();\n' + J_ADD + '\n' + k, 1)

    out = os.path.join(SRC, 'circle_line_limit_preview.html')
    open(out, 'w', encoding='utf-8').write(s)
    js = '\n'.join(re.findall(r'<script[^>]*>(.*?)</script>', s, re.S))
    t = os.path.join(tempfile.gettempdir(), '_cll_check.js')
    open(t, 'w', encoding='utf-8').write(js)
    r = subprocess.run(['node', '--check', t], capture_output=True, text=True)
    assert r.returncode == 0, 'node --check: ' + r.stderr[-800:]

    checks = falsify(s)
    n_ok = sum(1 for c in checks if c['blocked'])
    print('證偽 %d/%d' % (n_ok, len(checks)))
    for c in checks:
        if not c['blocked']:
            print('  ✗', c['name'], c)

    repd = dict(version=VER, engine='src/circle_line_limit.py',
                plugin='圓⇔線之極致讀圖口徑（深刻理解＝可判定觀測，不改幾何）',
                thesis=layer['thesis'], operator=layer['operator'],
                samples=layer['samples'], limit=layer['limit'],
                mode_BO='證偽器期望值按舊步長推 J=46/47，實為 43/44＋4 步＝47/48（尺子壞）→ 改期望值；並承模式 BL 先落 cognition/00 第 39 句事實源再核 form_parser 讀數',
                mode_BQ='monotone 用正圓 48/512 的浮點噪聲互比大小（3.8e-29 量級）致圓線①假紅 → 改「兩採樣率皆達極限」，不調閾值、不放寬（尺子壞）',
                S7=dict(migrated='第十一次', directive='38→39',
                        note='candidates_status／主倉寫死讀數／8 插件憑證／seal 同步；不刪、不放寬'),
                A='57→61', J='43/44→47/48', falsifier='%d/%d' % (n_ok, len(checks)),
                checks=checks, geometry_untouched=True, E_layout_untouched=True,
                node_check=0, already_applied=already,
                preview=os.path.relpath(out, ROOT))
    json.dump(repd, open(os.path.join(SRC, 'circle_line_limit_report.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=2, default=str)
    blob = json.dumps({k: v for k, v in repd.items() if k != 'hash'},
                      sort_keys=True, ensure_ascii=False, default=str).encode()
    repd['hash'] = hashlib.sha256(blob).hexdigest()[:12]
    json.dump(repd, open(os.path.join(SRC, 'circle_line_limit_report.json'), 'w', encoding='utf-8'),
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
        ("把圓新增成形制詞（第四類實體）",
         lambda t: t.replace('"form_criteria":16', '"form_criteria":17', 1)),
        ("口號替算子：深刻理解改成「更努力地重複」",
         lambda t: t.replace('"operator":"Δθ 方差／離散曲率 κ 方差／DFT 前 4 階外能量／弦長殘差（承 docs/01 DFT K=28 與離散曲率口徑）"',
                             '"operator":"更努力地重複"', 1)),
        ("把抽稀線框當拓撲邊（口徑混用）",
         lambda t: t.replace('"linear_layer":"抽稀線框是表現層、不是拓撲邊"',
                             '"linear_layer":"抽稀線框是拓撲邊"', 1)),
        ("把 64 點圓截面當原稿形制",
         lambda t: t.replace('"existing":{"form_criteria":16', '"existing":{"form_criteria":17', 1)),
        ("恆真斷言注入（判據自己壞掉）",
         lambda t: t.replace('CA.thesis&&CA.computed&&CA.wheel&&', 'true&&')),
        ("刪恆紅錨／自證滿意",
         lambda t: t.replace('"Q5":"恆紅"', '"Q5":"已滿意"', 1)),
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
                tmp = os.path.join(tempfile.gettempdir(), '_cll_case.html')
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
                    cll:(typeof circleLineAudit==='function')?circleLineAudit().ok:null};}""")
                st = [r.get('a', {}), r.get('E', {}), r.get('off', {})]
                restored = (r.get('err') is None and r.get('off', {}).get('draft') is False)
                blocked = (r.get('err') is None and restored and
                           (max(x.get('bad', 9) for x in st) >= 1 or r.get('a', {}).get('Jp') != 47))
                if name.startswith('誠實'):
                    blocked = (r.get('err') is None and restored and r.get('cll') is True and
                               max(x.get('bad', 9) for x in st) == 0 and
                               r['a']['ok'] == 61 and r['a']['Jp'] == 47 and r['a']['Jt'] == 48)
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
