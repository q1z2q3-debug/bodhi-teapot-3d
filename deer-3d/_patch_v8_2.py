# -*- coding: utf-8 -*-
"""v8.1 → v8.2：把「生成側 ↔ 設計側」指導回路的吸收結果烘進頁面

前置：python3 生成_指导回路.py（可連跑多輪，round 自動累加）
本補丁只改**表現層**：toon 階躍閾值、Q 畫布底註、R 表預設、R 鍵位、GEO.loop。
不進 VB、不改 GEO.verts、不動 17 條 A 判據／7 條 J 自審、不改幾何鏈 md5 口徑。
"""
import os, json

HERE = os.path.dirname(os.path.abspath(__file__))
SRC  = os.path.join(HERE, '生成_小鹿三视_数学对齐版.py')
s = open(SRC, encoding='utf-8').read()
assert 'v8.2 生成↔設計融合回路' not in s, '已套用過 v8.2，避免重複插入'

def rep(a, b, cnt=1):
    global s
    assert a in s, 'MISS :: ' + a[:150]
    s = s.replace(a, b, cnt)

def ins(mark, text):
    global s
    assert mark in s, 'MISS mark ' + mark[:100]
    s = s.replace(mark, text + mark, 1)

# ══════ ① Python 側：讀回路帳本 ══════
ins("CONT_FILE = os.path.join(HERE,'轮廓_图53.json')", r"""# ── v8.2 生成側 ↔ 設計側 指導回路（前置：生成_指导回路.py） ──────────────
LOOP_FILE = os.path.join(HERE, '指导回路.json')
LOOP = (json.load(open(LOOP_FILE, encoding='utf-8'))
        if os.path.exists(LOOP_FILE) else
        {'round':0,'absorptions':{},'absorbed':[],'refuted':[],'pending':[],
         'proposals':[],'criteria':[],'checks':{},'allChecks':True,
         'prior':{},'history':[],'boundary':'','userWords':''})
LOOP_ABS  = LOOP.get('absorptions', {})
TOON_T1   = float(LOOP_ABS.get('toonT1', 0.16))
QCAP_FULL = ('1 unit = 243 px · 輪廓算子：y 分 180 bin 取 min/max x · 模型由 VB 頂點實算'
             + str(LOOP_ABS.get('qCaptionSuffix', '')))
LOOP_DEF  = 'true' if LOOP_ABS.get('loopPanelDefault', False) else 'false'
LOOP_HINT = str(LOOP_ABS.get('loopHintD', ''))
LOOP_INIT = ("if(S.loop){document.getElementById('looptab').style.display='block';"
             "drawLoop();syncBar();}") if LOOP_ABS.get('loopPanelDefault', False) else ''

""")

# ══════ ② GEO 加 loop ══════
rep(" 'math':MATH,\n 'segRanges':SEG_RANGES,", " 'math':MATH,\n 'loop':LOOP,\n 'segRanges':SEG_RANGES,")
rep(" 'version':'v8.1 數學對齊（球諧／彈性桿／傅里葉／Chamfer）'",
    " 'version':'v8.2 生成↔設計融合回路（球諧／彈性桿／傅里葉／Chamfer／R表）'")
rep("DEER · 數學對齊 · v8.1", "DEER · 生成↔設計 · v8.2")

# ══════ ③ CSS 三處 + 容器 ══════
rep("#qtab,#info,#meta{", "#qtab,#info,#meta,#looptab{")
rep("body.light #qtab,body.light #info,body.light #meta{",
    "body.light #qtab,body.light #info,body.light #meta,body.light #looptab{")
rep("#qtab h2,#info h2,#meta h3{", "#qtab h2,#looptab h2,#info h2,#meta h3{")
rep("#qtab table{", "#qtab table,#looptab table{")
rep("#qtab td,#qtab th{", "#qtab td,#qtab th,#looptab td,#looptab th{")
rep("#qtab th{", "#qtab th,#looptab th{")
rep('<div id="toast"></div><div id="qtab"></div><div id="info"></div><div id="meta"></div>',
    '<div id="toast"></div><div id="qtab"></div><div id="looptab"></div><div id="info"></div><div id="meta"></div>')

# ══════ ④ shader 閾值、Q 底註、S 初值 ══════
rep("float lev = d<0.16?0.82", "float lev = d<__TOON_T1__?0.82")
rep(" g.fillText('1 unit = 243 px · 輪廓算子：y 分 180 bin 取 min/max x · 模型由 VB 頂點實算',8,326);",
    " g.fillText(__QCAP_FULL__,8,326);")
rep(" plate:true,clean:false,q:false,info:false,meta:false,",
    " plate:true,clean:false,q:false,info:false,meta:false,loop:__LOOP_DEF__,")

# ══════ ⑤ togglePanel / keydown / escape / drawInfo ══════
rep(""" ['q','info','meta'].forEach(function(q){
  document.getElementById({q:'qtab',info:'info',meta:'meta'}[q]).style.display=S[q]?'block':'none';});
 if(S.q)drawQ();if(S.info)drawInfo();if(S.meta)metaAudit();syncBar();}""",
""" ['q','info','meta','loop'].forEach(function(q){
  document.getElementById({q:'qtab',info:'info',meta:'meta',loop:'looptab'}[q]).style.display=S[q]?'block':'none';});
 if(S.q)drawQ();if(S.info)drawInfo();if(S.meta)metaAudit();if(S.loop)drawLoop();syncBar();}""")
rep(" else if(k==='q')togglePanel('q','qtab');",
    " else if(k==='q')togglePanel('q','qtab');\n else if(k==='r')togglePanel('loop','looptab');")
rep(""" else if(k==='escape'){['q','info','meta'].forEach(function(q){S[q]=false;
   document.getElementById({q:'qtab',info:'info',meta:'meta'}[q]).style.display='none';});syncBar();}});""",
""" else if(k==='escape'){['q','info','meta','loop'].forEach(function(q){S[q]=false;
   document.getElementById({q:'qtab',info:'info',meta:'meta',loop:'looptab'}[q]).style.display='none';});syncBar();}});""")
rep(" +'<code>A</code> 自檢；<code>J</code> 自審；<code>I</code> 說明；<code>S</code> OBJ；'",
    " +'<code>A</code> 自檢；<code>J</code> 自審；<code>R</code> 生成↔設計回路帳本；<code>I</code> 說明；<code>S</code> OBJ；'")
rep("syncBar();drawInfo();\n</script>", "syncBar();drawInfo();__LOOP_INIT__\n</script>")

# ══════ ⑥ drawInfo 補 v8.2 段（錨點在 drawInfo 鏈式裡，唯一） ══════
V82 = r""" '<p><b>v8.2 生成↔設計融合回路</b>　生成側攜三份資料的<b>語彙先驗</b>'
 +'（AETHER ISLE 手寫 toon shader／描邊／D·O·空格；第010課「由近及遠」次序；'
 +'毛詩附編之八「七卷總圖·境詩年數·長卷·一章三入口」）提出帶設計主張的提案，'
 +'設計側以 C1 幾何凍結／C2 指標口徑／C3 語彙邊界／C4 表現層白名單／C5 反事實實算'
 +'逐條吸收或證偽；被吸收的主張<b>真的改到本頁</b>（toon 階躍閾值、Q 底註、R 表入口）。'
 +'按 <code>R</code> 看兩輪提案帳本、證偽理由與跨輪變化。'
 +'三份資料只作語彙與次序參照，不引原句、不排詩字；「反向殼描邊」是項目自定、不在 AETHER ISLE。'
 +'__LOOP_HINT__</p>'+
"""
rep(" +'按 <code>Q</code> 看係數、能量、扭轉與優化前後距離。</p>'+",
    " +'按 <code>Q</code> 看係數、能量、扭轉與優化前後距離。</p>'+\n" + V82)

rep("""document.getElementById('bj').onclick=function(){S.meta=!S.meta;
 ['q','info','meta'].forEach(function(q){
  document.getElementById({q:'qtab',info:'info',meta:'meta'}[q]).style.display=S[q]?'block':'none';});
 if(S.meta)metaAudit();syncBar();};""",
"""document.getElementById('bj').onclick=function(){S.meta=!S.meta;
 ['q','info','meta','loop'].forEach(function(q){
  document.getElementById({q:'qtab',info:'info',meta:'meta',loop:'looptab'}[q]).style.display=S[q]?'block':'none';});
 if(S.meta)metaAudit();if(S.loop)drawLoop();syncBar();};""")

# ══════ ⑦ drawLoop() ══════
DRAW = r"""
/* ── R 表：生成側 ↔ 設計側 指導回路帳本（資料來自 GEO.loop，非手寫結論） ── */
function drawLoop(){
 var L=GEO.loop||{},A=L.absorptions||{},P=L.proposals||[],
     AB=L.absorbed||[],RF=L.refuted||[],PD=L.pending||[],CK=L.checks||{};
 var esc=function(q){return String(q==null?'':q).replace(/&/g,'&amp;').replace(/</g,'&lt;');};
 var x='<h2>生成側 ↔ 設計側 · 指導回路 R'+(L.round||0)+'</h2>';
 x+='<p style="font-size:11.5px;color:#5b6f90">用戶第 12 句：「'+esc(L.userWords)+'」</p>';
 x+='<p><b>回路</b>　cognition/00 已吸收主張 → 生成側（語彙先驗＋變異算子，帶 rationale）'
   +'→ 設計側五條判據 → 吸收（烘進本頁）／證偽（留痕）→ 回寫譜系 → 下一輪讀到新主張、避開已吸收方向。'
   +'<b>不是把「融合」寫進註釋，是讓生成側的主張真的改到產物、且能被判據證偽。</b></p>';
 x+='<h2>語彙先驗（只取可核對項，不引原句、不排詩字）</h2><table>';
 var PR=L.prior||{};
 for(var k in PR){x+='<tr><th>'+esc(k)+'</th><td>'+esc((PR[k]||[]).join(' ／ '))+'</td></tr>';}
 x+='<tr><th>邊界</th><td>反向殼描邊為項目自定，不在 AETHER ISLE 可核對項；違者由 C3 直接證偽</td></tr>';
 x+='</table><h2>設計側五條判據</h2><table>';
 (L.criteria||[]).forEach(function(c,i){x+='<tr><th>'+esc(c)+'</th><td>'+[
  '本輪不掰網格（台帳 #36：2D TPS 剪切彎管的教訓）',
  '下降不得由非形制參數達成（v8.1 模式 C：指標作弊）',
  '外部資料只作語彙／次序參照；不冒認、不引原句、不排詩字',
  '不進 VB、不改 GEO.verts、不動 A/J；shader 每輪預算 1 條',
  '被否決的提案真的重算一次「若注入會怎樣」，不是空口否'][i]+'</td></tr>';});
 x+='</table><h2>當輪提案帳本（'+P.length+' 條：吸收 '+AB.length+'／證偽 '+RF.length+'／待下輪 '+PD.length+'）</h2><table>';
 x+='<tr><th>提案 · 目標</th><th>生成側主張</th><th>判定 · 判據 · 反事實實算</th></tr>';
 function rows(arr,tag){
  arr.forEach(function(p){
   var cf=p.counterfactual||{},kv=[];
   for(var q in cf)if(q!=='note'&&q!=='error')kv.push(q+'='+cf[q]);
   x+='<tr><td><b>'+tag+'</b> '+esc(p.id)+'<br><code>'+esc(p.target)+'</code><br>'+esc(p.src)+'</td>'
     +'<td>'+esc(p.rationale)+'</td>'
     +'<td>'+esc(p.criterion)+'<br><span style="color:#5b6f90">'+esc(p.reason)+'</span>'
     +(kv.length?'<br><span style="color:#7a5a20">'+esc(kv.join(' · '))+'</span>':'')+'</td></tr>';
  });}
 rows(AB,'<span class="ok">✓ 吸收</span>');rows(RF,'<span class="no">✗ 證偽</span>');rows(PD,'· 待下輪');
 x+='</table><h2>累積吸收 → 本頁落點（真的改了，不是註釋）</h2><table>';
 var SPOT={'toonT1':'FS 階躍閾值 d&lt;0.16 → d&lt;'+A.toonT1,
           'qCaptionSuffix':'Q 表輪廓畫布底註',
           'loopPanelDefault':'R 表為第四個入口、預設可見',
           'loopHintD':'R 表／說明底註',
           'contourBinLabel':'Q 畫布口徑標註',
           'loopRoundBadge':'R 表輪次徽標'};
 var n=0;for(var t in A){n++;x+='<tr><th>'+esc(t)+'</th><td>'+esc(JSON.stringify(A[t]))+' → '+esc(SPOT[t]||'—')+'</td></tr>';}
 if(!n)x+='<tr><td colspan="2">尚無吸收（回路尚未執行）</td></tr>';
 x+='</table><h2>帳本自洽檢查</h2><p>';
 for(var c in CK)x+=(CK[c]?'<span class="ok">✓</span> ':'<span class="no">✗</span> ')+esc(c)+'　';
 x+='</p><h2>跨輪迭代（提案會變，因為生成側讀到已吸收主張）</h2><table>';
 x+='<tr><th>輪次</th><th>提案數／吸收</th></tr>';
 (L.history||[]).forEach(function(h){x+='<tr><td>R'+h.round+'</td><td>'+h.ids.length+' 條 ／ '+esc((h.absorbed||[]).join('、')||'無')+'</td></tr>';});
 x+='</table><div class="lim"><b>如實邊界</b>　'+esc(L.boundary)
   +'<br>本輪只證明「提案被判據吸收並改變產物」；生成側意圖由固定算子＋外部語彙先驗產生，'
   +'不是模型自主湧現的原創，也不證明人類意義上的「完全創造性」。'
   +'候選池 14 條終會枯竭 —— 擴池／讓生成側自提新目標，是下一輪缺口。'
   +'<br>'+esc(L.nextRead||'')+'　·　'+esc(L.loopHint||'')+'</div>';
 document.getElementById('looptab').innerHTML=x;
}

"""
ins("/* ── A 自檢 ── */", DRAW)

# ══════ ⑧ 末尾佔位替換 ══════
rep("""HTML=(HTML.replace('__GEO__',GEO_JS).replace('__VERT__',VERT_JS)
 .replace('__TRI__',TRI_JS).replace('__LIN__',LIN_JS))""",
"""HTML=(HTML.replace('__GEO__',GEO_JS).replace('__VERT__',VERT_JS)
 .replace('__TRI__',TRI_JS).replace('__LIN__',LIN_JS)
 .replace('__TOON_T1__', repr(TOON_T1))
 .replace('__QCAP_FULL__', json.dumps(QCAP_FULL, ensure_ascii=False))
 .replace('__LOOP_DEF__', LOOP_DEF)
 .replace('__LOOP_INIT__', LOOP_INIT)
 .replace('__LOOP_HINT__', LOOP_HINT))""")

open(SRC, 'w', encoding='utf-8').write(s)
print('✓ v8.2 生成器已更新', len(s.splitlines()), '行')
print('  累積吸收', json.load(open(os.path.join(HERE,'指导回路.json'), encoding='utf-8')).get('absorptions', {}))
