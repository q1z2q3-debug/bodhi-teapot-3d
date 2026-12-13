# -*- coding: utf-8 -*-
"""v8.2c：用戶第 13 句「讓我看到可旋轉的圖，而且文字擋到了內容」

抓到：v8.2 把生成側提案 `loopPanelDefault=True` 烘成 R 表**預設可見**，
一大片文字面板蓋住中央 3D 模型（桌面佔 top8%–92%、手機幾乎滿屏）。
這正是「指標／提案吸收了，但擋住使用者要看的東西」—— 用戶指導優先於生成側提案。

動作（全部在表現層，不進 VB）：
  ① 撤銷 `loopPanelDefault` 吸收 → R 表改「按 R 才開」，並在回路帳本留覆寫痕
  ② 預設淨屏：hud／bar／plate 全隱藏，右下角留一個 30px 的「UI」恢復點
  ③ 預設自轉：打開頁面就看到它在轉（不是靜態截圖）
  ④ `N` 或「UI」點可切回完整文字層；WebGL 失敗時仍會顯示例外提示
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC  = os.path.join(HERE, '生成_小鹿三视_数学对齐版.py')
s = open(SRC, encoding='utf-8').read()
assert 'v8.2c 已修' not in s, '已套用過'

def rep(a, b, cnt=1):
    global s
    assert a in s, 'MISS :: ' + a[:170]
    s = s.replace(a, b, cnt)

def ins(mark, text):
    global s
    assert mark in s, 'MISS mark ' + mark[:100]
    s = s.replace(mark, text + mark, 1)

# ══════ ① 撤銷「R 表預設可見」（用戶指導優先，寫死不讀 JSON） ══════
rep("""LOOP_DEF  = 'true' if LOOP_ABS.get('loopPanelDefault', False) else 'false'
LOOP_HINT = str(LOOP_ABS.get('loopHintD', ''))
LOOP_INIT = ("if(S.loop){document.getElementById('looptab').style.display='block';"
             "drawLoop();syncBar();}") if LOOP_ABS.get('loopPanelDefault', False) else ''""",
"""# v8.2c 已修：用戶第 13 句「文字擋到了內容」→ 覆寫生成側的 loopPanelDefault 吸收
# R 表改為「按 R 才開」，回路帳本保留覆寫痕（不抹掉歷史，如實照列）
LOOP_DEF  = 'false'
LOOP_HINT = str(LOOP_ABS.get('loopHintD', ''))
LOOP_INIT = ''
USER_OVERRIDE = ('v8.2c 用戶指導覆寫：撤銷 loopPanelDefault=True；'
                 'R 表／Q 表／說明／自審一律預設不開，畫面優先')""")

rep(" 'loop':LOOP,\n 'segRanges':SEG_RANGES,",
    " 'loop':LOOP,\n 'userOverride':USER_OVERRIDE,\n 'segRanges':SEG_RANGES,")

# ══════ ② CSS：角落恢復點 ══════
ins("#toast{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);",
r"""#restore{position:absolute;right:12px;bottom:12px;width:30px;height:30px;border-radius:50%;
 border:1px solid rgba(90,110,140,.55);background:rgba(255,255,255,.62);color:#33455f;
 font:11px/1 inherit;cursor:pointer;opacity:.55;z-index:7;padding:0}
body.light #restore{background:rgba(20,26,38,.72);color:#c8d3e6;border-color:#4b5b75}
#restore:hover{opacity:1}
""")

# ══════ ③ DOM：三塊文字層初始隱藏 + 恢復點 ══════
rep('<div id="hud"><b>小鹿三視 · 3D 可旋轉</b><br>',
    '<div id="hud" style="display:none"><b>小鹿三視 · 3D 可旋轉</b><br>')
rep('<div id="bar">\n<button id="b0"', '<div id="bar" style="display:none">\n<button id="b0"')
rep('<div id="plate"><span class="ln">正</span>', '<div id="plate" style="display:none"><span class="ln">正</span>')
rep('<div id="toast"></div><div id="qtab"></div>',
    '<button id="restore" title="顯示操作列（或按 N）">UI</button>\n'
    '<div id="toast"></div><div id="qtab"></div>')

# WebGL 失敗時仍要看得見提示
rep("if(!gl){document.getElementById('hud').innerHTML='需要 WebGL<br>當前瀏覽器未啟用 WebGL，無法渲染這個 3D 場景。';throw new Error('no webgl');}",
    "if(!gl){var _h=document.getElementById('hud');_h.style.display='block';"
    "_h.innerHTML='需要 WebGL<br>當前瀏覽器未啟用 WebGL，無法渲染這個 3D 場景。';"
    "throw new Error('no webgl');}")

# ══════ ④ 狀態：淨屏 + 自轉 ══════
rep(" plate:true,clean:false,q:false,info:false,meta:false,loop:__LOOP_DEF__,",
    " plate:true,clean:true,q:false,info:false,meta:false,loop:false,")
rep("var S={view:0,tri:false,wire:true,outline:true,day:true,spin:false,badge:true,",
    "var S={view:0,tri:false,wire:true,outline:true,day:true,spin:true,badge:true,")

rep(""" document.getElementById('plate').style.display=v?'none':'block';
 syncBar();}""",
""" document.getElementById('plate').style.display=v?'none':'block';
 document.getElementById('restore').style.display=v?'block':'none';
 syncBar();}""")
ins("document.getElementById('b0').onclick=function(){setView(0);};",
"""document.getElementById('restore').onclick=function(){setClean(false);};
""")
rep("syncBar();drawInfo();__LOOP_INIT__\n</script>",
    "setClean(S.clean);syncBar();drawInfo();__LOOP_INIT__\n</script>")

# ══════ ⑤ 文案：R 表落點改為「按 R 才開」、說明補淨屏提示 ══════
rep("'loopPanelDefault':'R 表為第四個入口、預設可見'",
    "'loopPanelDefault':'R 表為第四入口（v8.2c 用戶覆寫：預設不開，按 R）'")
rep(" +'__LOOP_HINT__</p>'+",
    " +'<br><b>v8.2c</b>　預設淨屏＋自轉：打開就看到可旋轉的圖，文字層一律收起；'\n"
    " +'按 <code>R/Q/I/J</code> 開對應面板、<code>N</code> 或右下 <code>UI</code> 點切回操作列。'\n"
    " +'__LOOP_HINT__</p>'+")

# ══════ ⑥ R 表：覆寫痕 + C6 判據 ══════
ins(" var x='<h2>生成側 ↔ 設計側 · 指導回路 R'+(L.round||0)+'</h2>';",
r""" var OV=(GEO.userOverride||'');
""")
rep(""" x+='<p><b>回路</b>　cognition/00 已吸收主張""",
""" x+='<div class="lim"><b>用戶指導覆寫（優先於生成側提案）</b>　'+esc(OV)
   +'<br>生成側 R 表提案 `loopPanelDefault=True` 讓文字面板預設蓋住 3D 畫面，'
   +'用戶第 13 句「文字擋到了內容」直接否決；吸收痕留在本表，不抹歷史。</div>';
 x+='<p><b>回路</b>　cognition/00 已吸收主張""")
rep("""  '被否決的提案真的重算一次「若注入會怎樣」，不是空口否'][i]+'</td></tr>';});""",
"""  '被否決的提案真的重算一次「若注入會怎樣」，不是空口否',
  '文字面板預設不得覆蓋畫布中央：使用者要看的是可旋轉的圖，不是帳本'][i]+'</td></tr>';});""")

open(SRC, 'w', encoding='utf-8').write(s)
print('✓ v8.2c：R 表預設關閉／淨屏＋自轉／角落 UI 恢復點')
