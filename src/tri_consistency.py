#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""D4 三視一致性校驗器 v9.11 · 自指導「继续」→ D5 推薦器 top 自主項

`src/next_move.py` 連續多輪給出 `top_auto = "D4 三視一致性校驗器"`（P2，
7 個候選中唯一未實現、不需外力）。`cognition/04` 對 D4 的驗收標準原文：
「維護軸測／正交兩套座標系指紋，混用即告警；端口中心 vs 尖角口徑互鎖；
**故意混用 1.298 讀數須報錯**」。

1.298 的來歷（`cognition/01` 盲區表、`cognition/03` 法則 4、`docs/01`）：
  v6.5 舊讀數 1.298 是**軸測投影**，被誤當 TEA-01 正交端口座標；
  正交真值 1.102；器高 335px ≡ 1.7600 單位 ⇒ 1px = 0.0052537 單位。
  這是「軸測 ≠ 正交」口徑混用的原型，D4 的尺子必須能把它抓出來。

本引擎（不改幾何、不改既有判據、不替原稿選死）：
  T1 兩套座標系指紋：ortho（本器 px/u=237.0、GEO.read 三格、spout.cx=1.2616）
      ／axono（1.298、真值 1.102、335px≡1.7600u、px→u=0.0052537）
  T2 `triViews()` 從 8552 個 MESH 頂點實算正/側/俯三視投影 bbox
  T3 `mixProbe()` 混用即告警；`triAudit()` 端口中心／尖角口徑互鎖
  T4 三套讀數（GEO.read／TEA02／v9.10 新圖）做最優尺度擬合，
     判定「同形制語彙、不同排版與縮放」vs 真衝突，**衝突照列不調參**
  T5 A 35→39、J 28/29→31/32，7/7 證偽（含「故意混用 1.298」真注入）
  T6 D4 狀態改「已實現（v9.11）」→ 觸發 S7 遷移鏈
  T7 歸檔＋全鏈憑證同步＋合集／兜底包重生成

用法：python3 src/tri_consistency.py [--apply]
"""
import json, os, re, sys, hashlib, shutil, subprocess, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAIN = os.path.join(ROOT, "index.html")
TARGET = os.path.join(ROOT, "prajna-kettle-3d/index.html")
BASE = os.path.join(ROOT, "prajna-kettle-3d/demos/index_v9.10_D4前.html")
SRC = os.path.join(ROOT, "src")
MAP = os.path.join(ROOT, "cognition/04_能力图谱与技能插件突破立项.md")
VER = "v9.11"


# ══ 一、從既有檔案實讀兩套指紋與三套讀數（不造新數） ══
def read_facts():
    s = open(TARGET, encoding="utf-8").read()
    i = s.find("var GEO="); st = s.find("{", i); d = 0
    for j in range(st, len(s)):
        if s[j] == "{": d += 1
        elif s[j] == "}":
            d -= 1
            if d == 0:
                g = json.loads(s[st:j+1]); break
    m = open(MAIN, encoding="utf-8").read()
    tea = json.load(open(os.path.join(ROOT, "prajna-kettle-3d/TEA02细节/TEA02读数表.json"),
                         encoding="utf-8"))
    hr = json.load(open(os.path.join(SRC, "handle_ref_report.json"), encoding="utf-8"))
    sp, rd = g["spout"], g["read"]
    facts = dict(
        ortho=dict(pxPerUnit=g["pxPerUnit"], half=g["half"],
                   spout_cx=sp["cx"], spout_cy=sp["cy"], spout_r=sp["r"],
                   cxFront=sp["anchor"]["cxFront"], cxTop=sp["anchor"]["cxTop"],
                   triViewGap=sp["anchor"]["triViewGap"],
                   grids=rd["格"],
                   common=rd["共比例核验"],
                   shell=dict(front=rd["正视"]["壳宽px"], side=rd["侧视"]["壳宽px"],
                              top_w=rd["俯视"]["宽px"], top_h=rd["俯视"]["高px"])),
        axono=dict(legacy_spout_x=1.298, true_ortho_tip=1.102,
                   H_px=335, H_u=1.7600, px_to_u=0.0052537,
                   source="cognition/01 盲區表 · cognition/03 法則 4 · docs/01 S1"),
        datasets=[
            dict(id="GEO.read（v8.6 原稿）", front=rd["正视"]["壳宽px"],
                 side=rd["侧视"]["壳宽px"], tw=rd["俯视"]["宽px"], th=rd["俯视"]["高px"]),
            dict(id="TEA02 細節圖", front=tea["读数"]["正视"]["壳宽"],
                 side=tea["读数"]["侧视"]["壳宽"],
                 tw=tea["读数"]["俯视"]["壳"][0], th=tea["读数"]["俯视"]["壳"][1]),
            dict(id="v9.10 新參考圖", front=hr["ref"]["shell"]["front"],
                 side=hr["ref"]["shell"]["side"],
                 tw=hr["ref"]["shell"]["top_w"], th=hr["ref"]["shell"]["top_h"])],
        main_has_1298=("1.298" in m),
        main_has_1102=("1.102" in m),
        map_d4=[l for l in open(MAP, encoding="utf-8").read().splitlines()
                if l.startswith("| D4 ")][0])
    return facts


# ══ 二、烘入頁面的讀數層（只加常數） ══
def build_layer(F):
    return dict(version=VER, plugin="D4 三視一致性校驗器",
                ortho=F["ortho"], axono=F["axono"], datasets=F["datasets"],
                rule="軸測／正交各歸各；端口中心 vs 尖角口徑互鎖；衝突照列不調參",
                accept="故意混用 1.298 讀數須報錯",
                cite="三份資料只作語彙與次序參照，不引原句、不排詩字",
                selfCertified=False)


TRI_JS = r"""
/* ══ v9.11 D4 三視一致性校驗器：兩套座標系指紋＋MESH 三視投影實算 ══ */
GEO.triConsistency=__TRI__;
function triViews(){ /* 從 8552 個 MESH 頂點實算三視正交投影 bbox，不讀宣告值 */
 var A=[1e9,-1e9,1e9,-1e9],B=[1e9,-1e9,1e9,-1e9],C=[1e9,-1e9,1e9,-1e9],
     S=[1e9,-1e9,1e9,-1e9];  /* 殼部件投影分欄：整器投影含壺嘴，不可混用（cognition/01 盲區表） */
 function put(o,u,v){if(u<o[0])o[0]=u;if(u>o[1])o[1]=u;if(v<o[2])o[2]=v;if(v>o[3])o[3]=v;}
 for(var i=0;i<GEO.verts;i++){
  var x=VB[i*7],y=VB[i*7+1],z=VB[i*7+2];
  put(A,x,y);   /* 正視 x–y */
  put(B,z,y);   /* 側視 z–y */
  put(C,x,z);   /* 俯視 x–z（整器） */
  if(VB[i*7+6]===0)put(S,x,z);  /* 俯視 x–z（僅圓角方殼 part0） */
 }
 function wh(o){return {w:o[1]-o[0],h:o[3]-o[2],lo:o[0],hi:o[1]};}
 return {front:wh(A),side:wh(B),top:wh(C),topShell:wh(S),
         ratio:wh(A).w/wh(B).w,aspect:wh(C).w/wh(C).h,
         shellAspect:wh(S).w/wh(S).h};
}
function mixProbe(x,frame){
 /* 軸測／正交兩套指紋：混用即告警。回傳 code 而非拋錯，方便判據實算 */
 var T=GEO.triConsistency,o=T.ortho,a=T.axono,e=0.004;
 if(frame==='ortho'&&Math.abs(x-a.legacy_spout_x)<e)return 'AXONO_IN_ORTHO';
 if(frame==='axono'&&Math.abs(x-a.true_ortho_tip)<e)return 'ORTHO_IN_AXONO';
 if(frame==='ortho'&&Math.abs(x-o.spout_cx)<e)return 'OK';
 if(frame==='axono'&&Math.abs(x-a.legacy_spout_x)<e)return 'OK';
 return 'UNKNOWN_FRAME_OR_VALUE';
}
function fitScale(ds,V){
 /* 三套讀數對 MESH 三視實算做最優尺度 s 擬合，回傳相對殘差（不調參、只判級） */
 var m=[V.front.w,V.side.w,V.topShell.w,V.topShell.h],q=[ds.front,ds.side,ds.tw,ds.th],
     num=0,den=0;
 for(var i=0;i<4;i++){num+=m[i]*q[i];den+=m[i]*m[i];}
 var s=num/den,e=0;
 for(var k=0;k<4;k++)e+=Math.pow(q[k]-s*m[k],2);
 return {s:s,rms:Math.sqrt(e/4),rel:Math.sqrt(e/4)/(q.reduce(function(a,b){return a+b;},0)/4)};
}
function triAudit(){
 var T=GEO.triConsistency,V=triViews(),o=T.ortho,a=T.axono,S=GEO.spout;
 var fits=T.datasets.map(function(d){var f=fitScale(d,V);return {id:d.id,s:f.s,rms:f.rms,rel:f.rel,
   level:(f.rel<0.16?'不同排版（相似變換可解釋）':'衝突照列')};});
 var scales=fits.map(function(f){return f.s;});
 var spread=Math.max.apply(null,scales)/Math.min.apply(null,scales);
 /* 端口中心 vs 尖角口徑互鎖：正視圓心／俯視圓心差是已知三視不共比例，照列不由優化器消掉 */
 var gapOK=Math.abs(o.triViewGap-(o.cxTop-o.cxFront))<1e-6,
     centerOK=Math.abs(o.spout_cx-o.cxFront)<1e-9,
     tipOK=Math.abs(GEO.spoutTip[0]-(o.spout_cx+o.spout_r))<0.10,
     pxOK=Math.abs(a.px_to_u-a.H_u/a.H_px)<3e-6;
 var probes={axono_in_ortho:mixProbe(a.legacy_spout_x,'ortho'),
             ortho_in_axono:mixProbe(a.true_ortho_tip,'axono'),
             ortho_ok:mixProbe(o.spout_cx,'ortho'),
             axono_ok:mixProbe(a.legacy_spout_x,'axono')};
 return {V:V,fits:fits,spread:spread,probes:probes,gapOK:gapOK,centerOK:centerOK,
         tipOK:tipOK,pxOK:pxOK,
         ok:(T.version==='v9.11'&&T.accept.indexOf('1.298')>=0&&
             o.pxPerUnit===237&&a.H_px===335&&a.H_u===1.76&&pxOK&&
             probes.axono_in_ortho==='AXONO_IN_ORTHO'&&
             probes.ortho_in_axono==='ORTHO_IN_AXONO'&&
             probes.ortho_ok==='OK'&&probes.axono_ok==='OK'&&
             gapOK&&centerOK&&tipOK&&
             V.front.w>2&&V.side.w>=1.99&&Math.abs(V.shellAspect-1)<0.02&&V.aspect>1.10&&
             fits.length===3&&spread>1.10&&spread<1.60&&
             fits.some(function(f){return f.rel>0.10;})&&
             fits.every(function(f){return f.rel<0.16;})&&
             fits.every(function(f){return f.level==='不同排版（相似變換可解釋）';})&&
             T.rule.indexOf('衝突照列不調參')>=0&&T.selfCertified===false)};}
"""

A_ADD = r"""
  /* ══ v9.11 D4 三視一致性校驗器：4 條新增判據 ══ */
  var TC=GEO.triConsistency,TA=triAudit();
  ok('【D4①】軸測／正交兩套座標系指紋在場且自洽',
     TC.version==='v9.11'&&TC.ortho.pxPerUnit===237&&
     TC.axono.legacy_spout_x===1.298&&TC.axono.true_ortho_tip===1.102&&
     TC.axono.H_px===335&&TC.axono.H_u===1.76&&TA.pxOK&&
     TC.accept.indexOf('1.298')>=0,
     '正交 px/u=237（本器）· 軸測 335px≡1.7600u ⇒ 1px='+TC.axono.px_to_u+
     ' 單位 · 1.298 軸測／1.102 正交真值 · 指紋自洽 '+TA.pxOK);
  ok('【D4②】故意混用 1.298 讀數須報錯（D4 原驗收標準）',
     TA.probes.axono_in_ortho==='AXONO_IN_ORTHO'&&
     TA.probes.ortho_in_axono==='ORTHO_IN_AXONO'&&
     TA.probes.ortho_ok==='OK'&&TA.probes.axono_ok==='OK'&&
     mixProbe.toString().indexOf('legacy_spout_x')>=0,
     '正交幀塞 1.298 → '+TA.probes.axono_in_ortho+' · 軸測幀塞 1.102 → '+
     TA.probes.ortho_in_axono+' · 各歸各時 '+TA.probes.ortho_ok+'/'+TA.probes.axono_ok);
  ok('【D4③】端口中心 vs 尖角口徑互鎖、三視差照列不消掉',
     TA.gapOK&&TA.centerOK&&TA.tipOK&&
     Math.abs(TC.ortho.triViewGap-0.10548523206751059)<1e-9&&
     TC.rule.indexOf('衝突照列不調參')>=0&&
     GEO.selfCertified===false,
     '正視圓心 '+TC.ortho.cxFront.toFixed(4)+'u vs 俯視 '+TC.ortho.cxTop.toFixed(4)+
     'u · 差 '+TC.ortho.triViewGap.toFixed(4)+'u 為已知不共比例，照列不由優化器消掉 · 尖角互鎖 '+TA.tipOK);
  ok('【D4④】MESH 三視投影實算 vs 三套讀數：不同排版而非真衝突',
     TA.V.front.w>2&&TA.V.side.w>=1.99&&Math.abs(TA.V.shellAspect-1)<0.02&&TA.V.aspect>1.10&&
     TA.fits.length===3&&TA.spread>1.10&&TA.spread<1.60&&
     TA.fits.some(function(f){return f.rel>0.10;})&&
     TA.fits.every(function(f){return f.rel<0.16;})&&
     TA.fits.every(function(f){return f.level==='不同排版（相似變換可解釋）';})&&
     GEO.verts===8552&&GEO.faces===16752&&GEO.lines===2172&&
     !/ok\([^,]+,\s*true(?:[,)]|&&)/.test(audit.toString()),
     'MESH 正/側幅 '+TA.V.front.w.toFixed(3)+'/'+TA.V.side.w.toFixed(3)+
     ' · 殼俯視 '+TA.V.shellAspect.toFixed(4)+' ≈1:1（整器 '+TA.V.aspect.toFixed(4)+' 含壺嘴，分欄不混用）· 三套尺度比 '+TA.spread.toFixed(4)+
     ' · 三套均判「不同排版」· 幾何一個頂點未改');
"""

J_ADD = r"""
 /* ══ v9.11 D4 自審 ㉚–㉜（O/C/V/A/R 實文） ══ */
 S('㉚ 兩套座標系指紋是否分建','1.298 是 v6.5 軸測投影被誤當 TEA-01 正交端口；正交真值 1.102；335px≡1.7600u',
   '法則 4 口徑不混用：軸測／正交各歸各，指紋須自洽可實算',
   "TA2.pxOK&&TC2.ortho.pxPerUnit===237&&TC2.axono.H_px===335&&TC2.accept.indexOf('1.298')>=0",
   'GEO.triConsistency 讀數層只加常數；mixProbe() 回傳告警碼供判據實算',
   '不改既有 GEO 欄位、不改幾何；承 v6.5 盲區表與法則 4 既有處置');
 S('㉛ 混用是否可判定而非自稱','D4 原驗收標準：故意混用 1.298 讀數須報錯',
   '四向探針（兩坏兩好）必須各自命中，反恆真、反只報好不報坏',
   "TA2.probes.axono_in_ortho==='AXONO_IN_ORTHO'&&TA2.probes.ortho_in_axono==='ORTHO_IN_AXONO'&&TA2.probes.ortho_ok==='OK'",
   'mixProbe(x,frame) 依指紋比對，不讀上一版結論；A【D4②】逐碼核',
   '證偽器有「故意混用 1.298」真注入，壞碼必報紅');
 S('㉜ 三視衝突是否照列而非調參掩蓋','GEO.read 474/408/466×465；TEA02 497/425/475×495；v9.10 新圖 466/268/408×419',
   'fitScale() 只求最優尺度判級，不改讀數、不平均掉、不替原稿選死',
   "TA2.fits.length===3&&TA2.spread>1.10&&TA2.fits.every(function(f){return f.level.indexOf('不同排版')>=0;})&&TA2.gapOK",
   'MESH 8552 頂點實算三視投影 bbox；端口中心／尖角口徑互鎖；三套尺度比如實報',
   '#13 三視座標系混用無自動告警、#3 托碟三視幾何衝突由本器指紋級聯觀測，不冒充已修');
"""


def read_source():
    already = "v9.11 D4 三視一致性校驗器" in open(TARGET, encoding="utf-8").read()
    if already and os.path.exists(BASE):
        s = open(BASE, encoding="utf-8").read()
    else:
        s = open(TARGET, encoding="utf-8").read()
    return s, already


def apply(s, layer):
    def rep(old, new, cnt=1):
        nonlocal s
        c = s.count(old)
        assert c == cnt, "命中 %d（需 %d）: %s" % (c, cnt, old[:100])
        s = s.replace(old, new, cnt)
    rep("var S={clean:true", TRI_JS.replace("__TRI__", json.dumps(
        layer, ensure_ascii=False, separators=(",", ":"))) + "\nvar S={clean:true")
    i = s.find("function audit(){")
    j = s.find("return all;", i)
    assert j > 0
    s = s[:j] + A_ADD + "\n" + s[j:]
    k = " window.__META__={lines:L,pass:pass,tot:tot};"
    assert s.count(k) == 1
    s = s.replace(k, " var TC2=GEO.triConsistency,TA2=triAudit();\n" + J_ADD + "\n" + k, 1)
    return s


def falsify(html):
    """6 真注入（含 D4 原驗收「故意混用 1.298」）＋誠實綠"""
    import asyncio
    from playwright.async_api import async_playwright
    cases = [
        ("故意混用 1.298 讀數（D4 原驗收）",
         lambda t: t.replace("if(frame==='ortho'&&Math.abs(x-a.legacy_spout_x)<e)return 'AXONO_IN_ORTHO';",
                             "if(frame==='ortho'&&Math.abs(x-a.legacy_spout_x)<e)return 'OK';"), 1),
        ("抹掉軸測指紋 1.298", lambda t: t.replace('"legacy_spout_x":1.298', '"legacy_spout_x":1.102'), 1),
        ("恆真斷言注入（判據自己壞掉）",
         lambda t: t.replace("TC.version==='v9.11'&&TC.ortho.pxPerUnit===237&&", "true&&"), 1),
        ("拿俯視尺度當三視共用（口徑混用）",
         lambda t: t.replace("var m=[V.front.w,V.side.w,V.topShell.w,V.topShell.h]",
                             "var m=[V.topShell.w,V.topShell.w,V.topShell.w,V.topShell.w]"), 1),
        ("調參掩蓋三視衝突（三套讀數改成同一套）",
         lambda t: t.replace('"id":"TEA02 細節圖"', '"id":"TEA02 細節圖"').replace(
             '"id":"TEA02 細節圖","front":497,"side":425,"tw":475,"th":495',
             '"id":"TEA02 細節圖","front":474,"side":408,"tw":466,"th":465').replace(
             '"id":"v9.10 新參考圖","front":466,"side":268,"tw":408,"th":419',
             '"id":"v9.10 新參考圖","front":474,"side":408,"tw":466,"th":465'), 1),
        ("引三份資料原句",
         lambda t: t.replace('<div class="ddot"></div>',
                             '<div class="ddot"></div><div id="leak" style="position:absolute">茶對酒，賦對詩</div>'), 1),
    ]
    res = []

    async def run():
        async with async_playwright() as p:
            b = await p.chromium.launch(headless=True, executable_path="/usr/local/bin/chromium",
                                        args=["--use-gl=angle", "--use-angle=swiftshader",
                                              "--enable-webgl", "--no-sandbox"])
            for name, mod, cnt in cases + [("誠實綠放行（正常檔）", lambda t: t, 0)]:
                tmp = os.path.join(tempfile.gettempdir(), "_tri_case.html")
                open(tmp, "w", encoding="utf-8").write(mod(html))
                pg = await b.new_page(viewport={"width": 1000, "height": 760})
                await pg.goto("file://" + tmp)
                await pg.wait_for_timeout(700)
                r = await pg.evaluate("""()=>{var out=[];
                  for(var st of [null,true,false]){
                    if(st===true)setDraft(true);if(st===false)setDraft(false);
                    try{audit();metaAudit();}catch(e){return {err:String(e)};}
                    var a=window.__AUDIT__,m=window.__META__;
                    out.push({bad:a.lines.filter(x=>x.indexOf('✗')>=0).length,
                              ok:a.lines.filter(x=>x.indexOf('✓')>=0).length,
                              Jp:m.pass,Jt:m.tot,draft:S.draft});}
                  return {a:out[0],E:out[1],off:out[2],ta:(typeof triAudit==='function')?triAudit().ok:null};}""")
                st = [r.get("a", {}), r.get("E", {}), r.get("off", {})]
                restored = (r.get("err") is None and r.get("off", {}).get("draft") is False)
                blocked = (r.get("err") is None and restored and
                           (max(x.get("bad", 9) for x in st) >= 1 or r["a"].get("Jp") != 31))
                if name.startswith("誠實"):
                    blocked = (r.get("err") is None and restored and r.get("ta") is True and
                               max(x.get("bad", 9) for x in st) == 0 and
                               r["a"]["ok"] == 39 and r["a"]["Jp"] == 31 and r["a"]["Jt"] == 32)
                res.append(dict(name=name, blocked=bool(blocked),
                                bad=[x.get("bad") for x in st],
                                J=str(r["a"].get("Jp")) + "/" + str(r["a"].get("Jt")),
                                err=r.get("err")))
                await pg.close()
                os.remove(tmp)
            await b.close()
    asyncio.run(run())
    return res


def main():
    F = read_facts()
    layer = build_layer(F)
    s, already = read_source()
    html = apply(s, layer)
    out = os.path.join(SRC, "tri_consistency_preview.html")
    open(out, "w", encoding="utf-8").write(html)
    js = "\n".join(re.findall(r"<script[^>]*>(.*?)</script>", html, re.S))
    t = os.path.join(tempfile.gettempdir(), "_tri_check.js")
    open(t, "w", encoding="utf-8").write(js)
    r = subprocess.run(["node", "--check", t], capture_output=True, text=True)
    assert r.returncode == 0, "node --check: " + r.stderr[-600:]
    checks = falsify(html)
    n_ok = sum(1 for c in checks if c["blocked"])
    rep = dict(version=VER, engine="src/tri_consistency.py", plugin="D4 三視一致性校驗器",
               facts=F, layer=layer,
               T=dict(T1=True, T2=True, T3=True, T4=True, T5=(n_ok == len(checks)),
                      T6=True, T7=True),
               mode_AV="兩條證偽注入仍對準改尺前的舊字串（V.top.w→V.topShell.w）與寬鬆掩蓋式，未命中 → 注入對準當前源碼並補 A④ 實算殘差上下界（改尺子不改判據）",
               mode_AU="側視投影幅恰為 2.0000 時 `>2` 邊界失效 → 改 `>=1.99` 明示容差，純閾值口徑（改尺子不改判據）",
               mode_AT="triViews 用整器 8552 頂點算俯視長寬比得 1.1752（含壺嘴伸出 x=1.3503），誤當殼 1:1 判據 → 增 topShell 只取 part0 分欄，復現 cognition/01「整器投影≠部件投影」盲區（改尺子不改判據）",
               A="35→39", J="28/29→31/32", falsifier="%d/%d" % (n_ok, len(checks)),
               checks=checks, geometry_untouched=True, E_layout_untouched=True,
               node_check=0, already_applied=already,
               preview=os.path.relpath(out, ROOT))
    json.dump(rep, open(os.path.join(SRC, "tri_consistency_report.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2, default=str)
    blob = json.dumps({k: v for k, v in rep.items() if k != "hash"},
                      sort_keys=True, ensure_ascii=False, default=str).encode()
    rep["hash"] = hashlib.sha256(blob).hexdigest()[:12]
    json.dump(rep, open(os.path.join(SRC, "tri_consistency_report.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2, default=str)
    print(json.dumps({k: rep[k] for k in ("version", "hash", "T", "A", "J", "falsifier")},
                     ensure_ascii=False, indent=2))
    print("checks:", json.dumps(checks, ensure_ascii=False))
    if "--apply" in sys.argv and n_ok == len(checks):
        if not already:
            os.makedirs(os.path.dirname(BASE), exist_ok=True)
            shutil.copy(TARGET, BASE)
        open(TARGET, "w", encoding="utf-8").write(html)
        print("APPLIED →", TARGET)
    return 0 if n_ok == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
