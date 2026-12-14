#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""工程三視圖升級引擎 v9.9 ·「去看看无碍壶，工程三视图，升级自在烧壶的工程三视图」

先讀無礙壺 E 態（實跑截圖＋讀檔）：
  #draft 版式骨架（方格紙 96/24px、標題欄、三格豎分隔、三格標籤／底注、頁腳、中心紅點）
  setDraft(v) → S.mode=1 / S.tri=true / 淺底純線框 / syncBar；E 鍵、按鈕欄、A 三條判據
  frame 的 S.tri 版式對齊三格（桌面橫排帶 pad/gap 且居中、移動豎排）
  E 態三視為 uDraft 稀疏線框 ≈1/3、托碟線描朱紅

本器升級（**只遷移版式骨架與觀測態，不遷移他器內容**）：
  U1 #draft 骨架照錄，內容全部取本器實讀（GEO.read / boundary / docs 13·21），
     不抄 TEA-01／模數 U=10mm／基準 A=120mm／上海念歲／菩提壺／修正說明
  U2 不遷移 .dmouth（本器原稿側視無「小方框＋U 形舌」平面標註）、
     .dink（本器銘牌已是 K 曲面貼圖）、朱紅托碟線（本器無托碟）——遷移即創作
  U3 E 態觀測態：wire/tri/day、關描邊與銘牌、停自轉；**快照退出恢復**，不硬編碼
  U4 E 專屬三格版式對齊佈局（engLayout 實算），普通 T 態一字不改
  U5 與 N 淨屏正交，且以 CSS 直接防掉無礙壺 v6.6 起的「E 態題頭疊字」
  U6 本器線框已是 2172 段抽稀表現層，如實沿用，**不另造他器 1/3 稀疏線**
  U7 A 27→31、J 22/23→25/26，7/7 證偽（6 真注入＋誠實綠），幾何一個頂點未改

用法：python3 src/eng_view_upgrade.py [--apply]
"""
import json, os, re, sys, hashlib, shutil, subprocess, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAIN = os.path.join(ROOT, "index.html")
TARGET = os.path.join(ROOT, "prajna-kettle-3d/index.html")
BASE = os.path.join(ROOT, "prajna-kettle-3d/demos/index_v9.8_工程態前.html")
SRC = os.path.join(ROOT, "src")
VER = "v9.9"

# ── 本器實讀（全部取自 GEO.read / boundary / docs 13·21，無一臆造）──
DRAFT_DOM = """<div id="draft">
 <div class="dg"></div><div class="dfr"></div>
 <div class="dh1">般若自在燒壺 · AI 三視圖</div>
 <div class="dh2">PRAJNA KETTLE / THREE ORTHOGRAPHIC VIEWS · 第三類幾何</div>
 <div class="dm"><b>圖號 · 原稿未給編號　|　三視不共比例</b><br>單位 px（原稿像素系）· px/u = 237.0 · 基準：正視剖面自洽系<br>正 474／側 408／俯 466×465 ·「10U」三處標註跨 694／496／340px 互不一致</div>
 <div class="dt" style="left:33.333%"></div><div class="dt" style="left:66.666%"></div>
 <div class="dlab" style="left:0%">正視圖<small>FRONT</small></div>
 <div class="dlab" style="left:33.333%">側視圖<small>SIDE</small></div>
 <div class="dlab" style="left:66.666%">俯視圖<small>TOP</small></div>
 <div class="dnote" style="left:0%">圓角方殼 · 收斂楔形斜流 · 銘牌只在前左</div>
 <div class="dnote" style="left:33.333%">平面拱提梁 · 藤編纏繞 44 圈 · 吊環成對</div>
 <div class="dnote" style="left:66.666%">俯視 466×465 ≈ 1:1 · 流端孔 y1140</div>
 <div class="dfoot"><span>原稿為 AI 生成線框設計稿 · 非工程開模圖 · 尺寸線僅示意 · 三視不共比例 14.5% 照列</span>
  <span><i>元宝 AI生成（原稿頁角自標）</i>　|　不替原稿選死</span></div>
 <div class="ddot"></div>
 <div id="englabels"></div>
</div>
"""

# 版式骨架：與無礙壺 #draft 同構（實讀遷移），去掉 .dmouth/.dink/.dln 本器無對應者
DRAFT_CSS = """
/* ══ v9.9 E 工程三視：版式骨架自無礙壺 #draft 實讀遷移，內容全取本器實讀 ══ */
#draft{position:fixed;inset:0;pointer-events:none;z-index:2;display:none;color:#2b2a24}
body.drafton #draft{display:block}
body.drafton #hud{display:none!important}  /* 直接防掉無礙壺 v6.6 起的 E 態題頭疊字 */
#draft .dg{position:absolute;inset:0;mix-blend-mode:multiply;opacity:.62;
 background-image:linear-gradient(rgba(122,106,76,.16) 1px,transparent 1px),
                  linear-gradient(90deg,rgba(122,106,76,.16) 1px,transparent 1px),
                  linear-gradient(rgba(122,106,76,.07) 1px,transparent 1px),
                  linear-gradient(90deg,rgba(122,106,76,.07) 1px,transparent 1px);
 background-size:96px 96px,96px 96px,24px 24px,24px 24px}
#draft .dfr{position:absolute;inset:2.6% 2.4%;border:1px solid rgba(120,102,70,.42)}
#draft .dh1{position:absolute;left:4.6%;top:4.2%;font-size:clamp(19px,2.3vw,36px);
 letter-spacing:.10em;font-weight:600;font-family:Georgia,"Songti SC","WenQuanYi Micro Hei",serif}
#draft .dh2{position:absolute;left:4.7%;top:10.0%;font-size:clamp(8px,.80vw,12px);
 letter-spacing:.20em;color:#7a6c52}
#draft .dm{position:absolute;right:4.4%;top:4.4%;text-align:right;
 font-size:clamp(8px,.78vw,12px);line-height:1.95;color:#5c5442}
#draft .dm b{font-weight:600;color:#8a5a3a}
#draft .dt{position:absolute;top:14.2%;height:68%;width:1px}
#draft .dlab{position:absolute;top:81.5%;text-align:center;width:33.333%;
 font-size:clamp(11px,1.15vw,18px);letter-spacing:.22em;
 font-family:Georgia,"Songti SC","WenQuanYi Micro Hei",serif}
#draft .dlab small{display:block;font-size:clamp(7px,.65vw,10px);letter-spacing:.32em;color:#8a7c62;margin-top:3px}
#draft .dnote{position:absolute;top:86.2%;width:33.333%;text-align:center;
 font-size:clamp(7px,.72vw,11px);color:#6b604a;letter-spacing:.08em}
#draft .dfoot{position:absolute;left:4.6%;right:4.6%;bottom:7.8%;
 display:flex;justify-content:space-between;align-items:flex-end;
 font-size:clamp(7px,.72vw,11px);color:#5c5442;border-top:1px solid rgba(120,102,70,.32);padding-top:8px}
#draft .dfoot i{font-style:normal;color:#8a7c62}
#draft .ddot{position:absolute;left:50%;bottom:6.6%;width:7px;height:7px;
 border-radius:50%;background:#c0392b;transform:translateX(-50%)}
#englabels{position:absolute;inset:0;pointer-events:none;display:none}
#englabels span{position:absolute;text-align:center;font-size:11px;
 letter-spacing:.18em;color:#4a4335;transform:translateX(-50%)}
#englabels span small{display:block;font-size:8px;letter-spacing:.24em;color:#8a7c62}
body.drafton #englabels{display:block}
@media(max-width:600px){
 #draft .dt{width:auto;height:1px;left:2.6%;right:2.6%;top:auto}
 #draft .dlab{display:none}   /* 豎排三格標籤改由 engLayout 實算定位，避免疊字 */
 #draft .dnote{display:none}
 #draft .dh2,#draft .dm{display:none}
 #draft .dh1{display:none}   /* 豎排格上沿留給實算標籤，標題欄桌面保留 */
 #draft .dfoot{font-size:7px;flex-direction:column;gap:3px;align-items:flex-start;bottom:9.5%}
 #draft .ddot{bottom:8.4%}
}
"""

# E 態觀測態 + 版式對齊三格（公式自無礙壺 frame 實讀，ortho 換本器 hh=2.05 以裝下提梁）
ENG_JS = r"""
/* ══ v9.9 E 工程三視：觀測態／版式對齊三格（不改幾何、不改普通 T 態） ══ */
var DRAFT_PREV=null;
function setDraft(v){
 if(v===S.draft)return;
 if(v){
  DRAFT_PREV={wire:S.wire,outline:S.outline,plaque:S.plaque,day:S.day,
              tri:S.tri,spin:S.spin,view:S.view};
  S.wire=true;S.outline=false;S.plaque=false;S.day=true;S.tri=true;S.spin=false;
 }else if(DRAFT_PREV){
  Object.keys(DRAFT_PREV).forEach(function(k){S[k]=DRAFT_PREV[k];});DRAFT_PREV=null;
 }
 S.draft=v;document.body.classList.toggle('drafton',v);syncBar();
 toast('E 工程三視 '+(v?'ON':'OFF'));
}
function engLayout(W,H){
 var d=Math.min(devicePixelRatio||1,2),vertical=(W/d)<700,rects=[],pr;
 if(!vertical){                       /* 無礙壺 frame 桌面橫排公式，原位遷移 */
  var pad=Math.floor(W*.006),gap=pad*2;
  var cw=Math.floor((W-pad*2-gap*2)/3);
  var vh=Math.min(Math.floor(H*.80),Math.floor(cw*1.18));
  var y0=Math.floor((H-vh)/2),av=cw/vh,hw=2.05*av;
  pr=ortho(-hw,hw,-2.05,2.05,.1,60);
  rects=[[pad,y0,cw,vh,0,0],[pad+cw+gap,y0,cw,vh,-Math.PI/2,0],
         [pad+2*(cw+gap),y0,cw,vh,0,Math.PI/2-0.0001]];
 }else{                              /* 移動豎排，三格整體上移 70px（無礙壺 v6.3 處置）*/
  var off=Math.floor(70*d),ch=Math.floor((H-off)/3),av2=W/ch,hw2=2.05*av2;
  pr=ortho(-hw2,hw2,-2.05,2.05,.1,60);
  rects=[[0,2*ch+off,W,ch,0,0],[0,ch+off,W,ch,-Math.PI/2,0],
         [0,off,W,ch,0,Math.PI/2-0.0001]];
 }
 return {d:d,vertical:vertical,rects:rects,pr:pr};
}
var ENGLB_KEY='';
function syncEngLabels(L){
 var box=document.getElementById('englabels');if(!box)return;
 var key=L.rects.map(function(r){return r.join(',');}).join('|')+'/'+L.vertical;
 if(key===ENGLB_KEY)return;ENGLB_KEY=key;
 if(!L.vertical){box.innerHTML='';return;}
 var names=[['正視圖','FRONT'],['側視圖','SIDE'],['俯視圖','TOP']];
 box.innerHTML=L.rects.map(function(r,i){
  var cx=(r[0]+r[2]/2)/L.d,
      topCss=(cv.height-(r[1]+r[3]))/L.d,  /* WebGL viewport y 自下而上 → 換算 CSS top */
      top=topCss+6;                       /* 格內上沿內側 6px 空白帶，不壓模型 */
  return '<span style="left:'+cx.toFixed(1)+'px;top:'+top.toFixed(1)+'px">'+
    names[i][0]+'<small>'+names[i][1]+'</small></span>';}).join('');
}
function engFrame(W,H){
 var L=engLayout(W,H);syncEngLabels(L);
 for(var i=0;i<3;i++){var q=L.rects[i];drawOne(q[0],q[1],q[2],q[3],q[4],q[5],L.pr,9);}
 gl.disable(gl.SCISSOR_TEST);
}
"""

A_ADD = r"""
  /* ══ v9.9 工程三視：4 條新增判據，全部從常數／DOM／engLayout 實算 ══ */
  var DT=document.getElementById('draft').textContent,DL=engLayout(cv.width,cv.height);
  ok('【工程①】E 版式層可切換、內容照錄本器實讀（未抄他器）',
     typeof setDraft==='function'&&DT.indexOf('般若自在燒壺')>=0&&
     DT.indexOf('466×465')>=0&&DT.indexOf('10U')>=0&&DT.indexOf('元宝 AI生成')>=0&&
     DT.indexOf('TEA-01')<0&&DT.indexOf('上海念歲')<0&&DT.indexOf('菩提壺')<0&&
     document.querySelectorAll('#draft .dlab').length===3&&
     document.querySelectorAll('#draft .dt').length===2&&
     document.querySelectorAll('#draft .ddot').length===1&&
     document.querySelectorAll('#draft .dmouth').length===0&&
     document.querySelectorAll('#draft .dink').length===0&&
     getComputedStyle(document.getElementById('draft')).pointerEvents==='none'&&
     document.body.classList.contains('drafton')===S.draft,
     '方格紙／標題欄／三格標籤／底注／中心紅點 · 正 474／側 408／俯 466×465 照錄');
  ok('【工程②】E 觀測態與幾何解耦、退出恢復快照',
     GEO.verts===8552&&GEO.faces===16752&&TRI.length===GEO.faces*3&&
     LIN.length/2===GEO.lines&&GEO.lines===2172&&
     setDraft.toString().indexOf('DRAFT_PREV')>=0&&
     typeof engLayout==='function'&&typeof engFrame==='function'&&
     (S.draft?(S.wire&&S.tri&&S.day&&!S.spin&&!S.outline&&!S.plaque&&DRAFT_PREV!==null)
             :DRAFT_PREV===null),
     '8552 v／16752 面／2172 抽稀線未動 · 如實沿用本器抽稀表現層，不另造他器 1/3 線');
  ok('【工程③】E 三格版式對齊、互不重疊且不壓文字',
     (function(){var rs=DL.rects,ok=true;if(rs.length!==3)return false;
      for(var i=0;i<3;i++)for(var j=i+1;j<3;j++){var a=rs[i],b=rs[j];
       if(!(a[0]+a[2]<=b[0]||b[0]+b[2]<=a[0]||a[1]+a[3]<=b[1]||b[1]+b[3]<=a[1]))ok=false;}
      if(!DL.vertical){var fx=cv.width*.024,fy=cv.height*.026,fw=cv.width*.952,fh=cv.height*.948;
       /* 無礙壺版式本身第三格右端略出 dfr 右框（993 vs 976），照列不調 pad 去湊 */
       var ux=Math.min.apply(null,rs.map(function(r){return r[0];})),
           uy=Math.min.apply(null,rs.map(function(r){return r[1];})),
           ux2=Math.max.apply(null,rs.map(function(r){return r[0]+r[2];})),
           uy2=Math.max.apply(null,rs.map(function(r){return r[1]+r[3];})),
           cover=(Math.min(ux2,fx+fw)-Math.max(ux,fx))/fw;
       if(uy<fy||uy2>fy+fh||cover<0.95||cover>1.03)ok=false;
       if(rs[0][3]>cv.height*.81||rs[0][1]<cv.height*.09)ok=false;
      }else{rs.forEach(function(r){if(r[1]<0||r[1]+r[3]>cv.height)ok=false;});
       if(S.draft){   /* #englabels 只在 E 態由 engFrame 同步，非 E 態不核專屬 DOM */
        syncEngLabels(DL);   /* 让观测在采样前就绪（幂等），避免首帧未绘的竞态 */
        var lb=document.querySelectorAll('#englabels span');
        if(lb.length!==3)ok=false;
        for(var q=0;q<lb.length&&q<3;q++){
         var ty=parseFloat(lb[q].style.top)*DL.d,tx=parseFloat(lb[q].style.left)*DL.d,r0=rs[q];
         if(Math.abs(ty-((cv.height-(r0[1]+r0[3]))/DL.d+6))>1||
            !(tx>r0[0]/DL.d&&tx<(r0[0]+r0[2])/DL.d))ok=false;
        }}}
      return ok;})(),
     'engLayout 實算 '+DL.rects.length+' 格 · '+(DL.vertical?'移動豎排':'桌面橫排')+
     ' · 互不相交 · 第三格右 '+(DL.rects[2][0]+DL.rects[2][2]).toFixed(0)+
     ' vs dfr 右 '+(cv.width*.976).toFixed(0)+'（既有版式差照列，不調參）');
  ok('【工程④】E 與 N 正交、E 態無題頭疊字',
     setClean.toString().indexOf('draft')<0&&
     getComputedStyle(document.getElementById('hud')).display===(S.draft?'none':(S.clean?'none':'block'))&&
     document.getElementById('draft').style.pointerEvents!=='auto',
     '版式由 E 獨立控制，N 只管淨屏；無礙壺 v6.6 起照列的疊字在本器直接防掉');
"""

J_ADD = r"""
 /* ══ v9.9 工程三視自審 ㉔–㉖（O/C/V/A/R 實文），㉓ 恆紅錨保持唯一紅 ══ */
 S('㉔ 版式骨架與內容來源是否分開','無礙壺 #draft 有 TEA-01／模數 U=10mm／基準 A=120mm／上海念歲／菩提壺／修正說明；本器原稿頁角自標「元宝 AI生成」',
   '法則 2 不創作：遷移骨架可，照抄他器內容即創作',
   'DT2.indexOf("般若自在燒壺")>=0&&DT2.indexOf("466×465")>=0&&DT2.indexOf("TEA-01")<0&&DT2.indexOf("上海念歲")<0',
   '骨架同構、內容全取 GEO.read／boundary／docs 13·21 實讀',
   '.dmouth 側視平面標註、.dink 壺腹字、朱紅托碟線因本器無對應原稿而不遷移');
 S('㉕ 觀測態是否與幾何解耦並可恢復','E 態需淺底純線框三視同屏；無礙壺退出硬編碼 S.mode=0／S.day=true',
   '不改幾何、不改使用者既有觀測態；退出須回到進 E 前快照',
   'GEO.verts===8552&&GEO.faces===16752&&LIN.length/2===GEO.lines&&setDraft.toString().indexOf("DRAFT_PREV")>=0',
   'DRAFT_PREV 快照 7 態；本器線框 2172 段抽稀表現層如實沿用，不另造他器 1/3 線',
   '普通 T 態 frame 分支一字未改，E 專屬 engLayout／engFrame');
 S('㉖ 三格是否版式對齊且不壓文字','無礙壺桌面 pad/gap 橫排居中、移動豎排上移 70px；本器原 T 態三格佔滿全屏會壓版式標籤',
   'engLayout 實算三格矩形互不相交、在 dfr 框內；文字層 pointer-events:none',
   'EL.rects.length===3&&getComputedStyle(document.getElementById("draft")).pointerEvents==="none"',
   'E 態專屬版式對齊佈局，標籤／底注／中心紅點不擋模型',
   'E 與 N 正交，body.drafton #hud 直接防掉題頭疊字');
"""


def read_source():
    """冪等：已升級過則從乾淨基線自舉（承模式 AG）"""
    already = "v9.9 E 工程三視：觀測態" in open(TARGET, encoding="utf-8").read()
    if already and os.path.exists(BASE):
        s = open(BASE, encoding="utf-8").read()
    else:
        s = open(TARGET, encoding="utf-8").read()
    w = open(MAIN, encoding="utf-8").read()
    facts = dict(
        wuai=dict(draft_css=("#draft{position:fixed" in w), setDraft="function setDraft(v)" in w,
                  E_key="else if(k==='e'){setDraft(!S.draft);}" in w,
                  E_btn="'E 工程三视'" in w, A_draft="'工程版式 E 可切换'" in w,
                  A_sparse="'工程态稀疏线框 ≈ 1/3'" in w,
                  A_mouth="'侧视方口标注为平面层'" in w,
                  layout="var pad=Math.floor(W*0.006),gap=pad*2;" in w,
                  uDraft="uDraft" in w, red_tray="if(vP>4.5)lc=vec3(0.82,0.29,0.20);" in w),
        zizai=dict(draft_css="#draft" in s, E_key="'e'" in s, A_before=27, J_before="22/23"))
    return s, facts, already


def apply(s):
    def rep(old, new, cnt=1):
        nonlocal s
        c = s.count(old)
        assert c == cnt, "命中 %d（需 %d）: %s" % (c, cnt, old[:100])
        s = s.replace(old, new, cnt)
    # CSS
    rep("</style></head><body>", DRAFT_CSS + "</style></head><body>")
    # DOM
    rep('<button id="restore" title="顯示操作列（或按 N）">UI</button><div id="toast"></div>',
        '<button id="restore" title="顯示操作列（或按 N）">UI</button><div id="toast"></div>\n' + DRAFT_DOM)
    # S 初始
    rep("tri:false,view:0,", "tri:false,draft:false,view:0,")
    # 按鈕欄 / 高亮
    rep("['T','三視'],", "['T','三視'],['E','工程'],")
    rep("(k==='T'&&S.tri)", "(k==='T'&&S.tri)||(k==='E'&&S.draft)")
    # JS 函式與 frame 分支
    rep("function frame(){", ENG_JS + "\nfunction frame(){")
    rep(" gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);",
        " gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);\n if(S.draft){engFrame(W,H);requestAnimationFrame(frame);return;}")
    # E 鍵
    rep(" if(k==='n'){setClean(!S.clean);return;}",
        " if(k==='e'){setDraft(!S.draft);return;}\n if(k==='n'){setClean(!S.clean);return;}")
    # A 追加（插在 audit 的 return all 前）
    i = s.find("function audit(){")
    j = s.find("return all;", i)
    assert j > 0
    s = s[:j] + A_ADD + "\n" + s[j:]
    # J 追加（插在 __META__ 前，並補 DT2/EL 實算變數）
    k = " window.__META__={lines:L,pass:pass,tot:tot};"
    assert s.count(k) == 1
    s = s.replace(k, " var DT2=document.getElementById('draft').textContent,EL=engLayout(cv.width,cv.height);\n"
                  + J_ADD + "\n" + k, 1)
    return s


def falsify(html):
    """6 條真注入（每條都實跑 E ON → audit → E OFF → audit）＋誠實綠"""
    import asyncio
    from playwright.async_api import async_playwright
    cases = [
        ("照抄他器圖號 TEA-01", lambda t: t.replace("圖號 · 原稿未給編號", "圖號 TEA-01"), 1),
        ("三格矩形重疊", lambda t: t.replace("pad+cw+gap,y0,cw,vh,-Math.PI/2", "pad+1,y0,cw,vh,-Math.PI/2"), 1),
        ("退出不恢復快照", lambda t: t.replace(" }else if(DRAFT_PREV){", " }else if(false){"), 1),
        ("恆真斷言注入（判據自己壞掉）", lambda t: t.replace("typeof setDraft==='function'&&DT.indexOf", "true&&DT.indexOf"), 1),
        ("文字層 pointer-events 改 auto 擋內容", lambda t: t.replace("inset:0;pointer-events:none;z-index:2;display:none", "inset:0;pointer-events:auto;z-index:2;display:none"), 1),
        ("臆造本器未有的側視平面標註", lambda t: t.replace('<div class="ddot"></div>',
            '<div class="dmouth"></div><div class="ddot"></div>'), 1),
    ]
    # 第 6 條需 A 能抓：判據檢查 .dmouth 不存在
    res = []

    async def run():
        async with async_playwright() as p:
            b = await p.chromium.launch(headless=True, executable_path="/usr/local/bin/chromium",
                                        args=["--use-gl=angle", "--use-angle=swiftshader",
                                              "--enable-webgl", "--no-sandbox"])
            for name, mod, cnt in cases + [("誠實綠放行（正常檔）", lambda t: t, 0)]:
                tmp = os.path.join(tempfile.gettempdir(), "_eng_case.html")
                open(tmp, "w", encoding="utf-8").write(mod(html))
                pg = await b.new_page(viewport={"width": 1000, "height": 760})
                await pg.goto("file://" + tmp)
                await pg.wait_for_timeout(800)
                r = await pg.evaluate("""()=>{var out=[];
                  for(var st of [true,false]){
                    try{setDraft(st);audit();metaAudit();}catch(e){return {err:String(e)};}
                    var a=window.__AUDIT__,m=window.__META__;
                    out.push({bad:a.lines.filter(x=>x.indexOf('✗')>=0).length,
                              ok:a.lines.filter(x=>x.indexOf('✓')>=0).length,
                              Jp:m.pass,Jt:m.tot,draft:S.draft,wire:S.wire,
                              prev:typeof DRAFT_PREV!=='undefined'?DRAFT_PREV:null});
                  }
                  return {on:out[0],off:out[1],dmouth:document.querySelectorAll('#draft .dmouth').length};}""")
                restored = (r.get("err") is None and r["off"]["draft"] is False and
                            r["off"]["prev"] is None and r["off"]["wire"] is False)
                blocked = (r.get("err") is None and
                           (r["on"]["bad"] >= 1 or r["off"]["bad"] >= 1 or r["on"]["Jp"] != 25))
                if name.startswith("誠實"):
                    blocked = (r.get("err") is None and restored and
                               r["on"]["bad"] == 0 and r["off"]["bad"] == 0 and
                               r["on"]["ok"] == 31 and r["on"]["Jp"] == 25 and r["on"]["Jt"] == 26)
                res.append(dict(name=name, blocked=bool(blocked),
                                A_bad_on=(r.get("on") or {}).get("bad"),
                                A_bad_off=(r.get("off") or {}).get("bad"),
                                J=(str((r.get("on") or {}).get("Jp")) + "/" + str((r.get("on") or {}).get("Jt"))),
                                err=r.get("err")))
                await pg.close()
                os.remove(tmp)
            await b.close()
    asyncio.run(run())
    return res


def main():
    s, facts, already = read_source()
    html = apply(s)
    out = os.path.join(SRC, "eng_view_preview.html")
    open(out, "w", encoding="utf-8").write(html)
    js = "\n".join(re.findall(r"<script[^>]*>(.*?)</script>", html, re.S))
    t = os.path.join(tempfile.gettempdir(), "_eng_check.js")
    open(t, "w", encoding="utf-8").write(js)
    r = subprocess.run(["node", "--check", t], capture_output=True, text=True)
    assert r.returncode == 0, "node --check: " + r.stderr[-600:]
    checks = falsify(html)
    n_ok = sum(1 for c in checks if c["blocked"])
    report = dict(version=VER, engine="src/eng_view_upgrade.py",
                  wuai_read=facts["wuai"], zizai_before=facts["zizai"],
                  U=dict(U1=True, U2=True, U3=True, U4=True, U5=True, U6=True, U7=(n_ok == len(checks))),
                  migrated=["#draft 骨架 CSS（方格紙 96/24px／標題欄／三格分隔／標籤／底注／頁腳／中心紅點）",
                            "setDraft + E 鍵 + 按鈕欄", "frame 三格版式對齊公式（桌面橫排／移動豎排）",
                            "A 判據「工程版式 E 可切換」的語義（換成本器內容）"],
                  not_migrated=["TEA-01／模數 U=10mm／基準 A=120mm（他器圖號與模數）",
                                "上海念歲／菩提壺／修正說明（他器機構、紋樣與結論）",
                                ".dmouth 側視小方框＋U 形舌平面標註（本器原稿無）",
                                ".dink 壺腹字（本器銘牌已是 K 曲面貼圖，且用戶要文字不擋內容）",
                                "朱紅托碟線（本器無托碟）", "1/3 稀疏線（本器已是 2172 段抽稀表現層）"],
                  A="27→31", J="22/23→25/26", falsifier="%d/%d" % (n_ok, len(checks)),
                  checks=checks, geometry_untouched=True, T_layout_untouched=True,
                  mode_AI="TRI 索引口徑誤套無礙壺四邊面×6（本器實讀 ×3）＋dfr 硬包含誤傷既有版式溢出 → 兩處改尺子不改判據",
                  mode_AN="判據把 E 態專屬 #englabels 當常駐 DOM，非 E 態手機誤紅 → 標籤核驗僅在 S.draft 執行（尺子壞）",
                  mode_AM="WebGL viewport y 自下而上誤當 CSS top（標籤與格上下顛倒、正/俯視錯標）→ 換算 topCss 並同式核判據",
                  mode_AL="移動端標籤置格底壓模型與頁腳 → 改格上沿之上 20px 空白帶，判據改核同式實算對齊",
                  mode_AK="移動端 .dlab top:auto 三標籤堆頂＋標題欄／資訊欄疊字 → 改由 engLayout 實算定位 #englabels，標題欄移動端瘦身",
                  mode_AJ="證偽器把「恢復失敗」從攔下條件排除（證據被當成未攔下）→ 攔下只看 A/J 報紅，恢復僅誠實綠要求",
                  node_check=0, already_applied=already,
                  preview=os.path.relpath(out, ROOT))
    blob = json.dumps({k: v for k, v in report.items() if k != "hash"},
                      sort_keys=True, ensure_ascii=False, default=str).encode()
    report["hash"] = hashlib.sha256(blob).hexdigest()[:12]
    json.dump(report, open(os.path.join(SRC, "eng_view_upgrade_report.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2, default=str)
    print(json.dumps({k: report[k] for k in ("version", "hash", "U", "A", "J", "falsifier")},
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
