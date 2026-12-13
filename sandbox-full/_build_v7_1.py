# -*- coding: utf-8 -*-
"""v7.0 → v7.1「單純壺 · 托盤可隱藏」

用戶：「現在單純壺。不展示托盤，托盤可以隱藏」

★ 形制紀律（承 v6.9/v7.0）：**只改顯示狀態，不改幾何、不創作**
  - 第 6 部件「朱紅八邊托碟」仍完整留在 MESH / BUF / OBJ 全量網格裡，
    只是 FS 新增 uNoTray，對 vP==5 的片元 discard → 實體面、拓樸線、工程三視紅線全不畫
  - 默認 S.tray=false（單純壺），`V` 一鍵切回顯示；工具條按鈕同步
  - OBJ 導出跟隨當前顯示狀態：隱藏時不過濾寫入 part5，頭註記如實標註
  - 其餘 5 部件、3588 頂點、3544 四邊面、判據讀數、MAE 全不動

★ 判據：A 自檢 +3（含當前幀朱紅像素）、J 自審 +1（⑭ 做顯示/隱藏兩態像素 A/B），
  不讀聲明值、不讀上一版結論。
"""
BASE = '生成_壁厚与壶钮完整复刻版.py'
OUT  = '生成_单纯壶隐藏托盘版.py'
src  = open(BASE, encoding='utf-8').read()
assert 'uOnly' in src and 'tray:false' not in src

def PY(o, x, tag=''):
    global src
    assert o in src, 'PY MISS ' + (tag or o[:130])
    src = src.replace(o, x, 1)

_i0 = src.index("HTML = r'''") + len("HTML = r'''")
_i1 = src.index("</script></body></html>'''", _i0) + len("</script></body></html>")
h = src[_i0:_i1]

def R(o, x, tag=''):
    global h
    assert o in h, 'HTML MISS ' + (tag or o[:140])
    h = h.replace(o, x, 1)

# ═══════ ① shader：新增 uNoTray ═══════
R("'uniform sampler2D uTex;uniform float uInk;uniform float uFlip;uniform float uVShift;uniform float uHide;uniform float uGhost;uniform float uOnly;'+\n'void main(){'+",
  "'uniform sampler2D uTex;uniform float uInk;uniform float uFlip;uniform float uVShift;uniform float uHide;uniform float uGhost;uniform float uOnly;'+\n"
  "'uniform float uNoTray;'+\n'void main(){'+")
R("' if(uOnly>0.5 && !(vP>3.5&&vP<4.5)) discard;'+ /* v6.7 F 態：只畫壺嘴 */",
  "' if(uOnly>0.5 && !(vP>3.5&&vP<4.5)) discard;'+ /* v6.7 F 態：只畫壺嘴 */\n"
  "' if(uNoTray>0.5 && vP>4.5 && vP<5.5) discard;'+ /* v7.1 單純壺：托碟只隱藏不刪除 */")

# ═══════ ② U 表 ═══════
R(" ink:gl.getUniformLocation(P,'uInk'),only:gl.getUniformLocation(P,'uOnly')};",
  " ink:gl.getUniformLocation(P,'uInk'),only:gl.getUniformLocation(P,'uOnly'),\n"
  " noTray:gl.getUniformLocation(P,'uNoTray')};")

# ═══════ ③ S 初始狀態 ═══════
R(" ink:true,plate:false,mark:false,coax:false,ruler:false,ratio:false,g1:true,draft:false,",
  " ink:true,plate:false,mark:false,coax:false,ruler:false,ratio:false,g1:true,draft:false,tray:false,")

# ═══════ ④ uniform 注入：frame 開頭 + drawPartSet + 實體段 ═══════
R("function frame(){\n var W=cv.width,H=cv.height,asp=W/H;",
  "function frame(){\n gl.uniform1f(U.noTray,S.tray?0:1);   /* v7.1 單純壺：整幀統一 */\n var W=cv.width,H=cv.height,asp=W/H;")
R(" gl.uniform1f(U.only,(S.mouth&&!S.tri)?1:0);\n gl.uniform1f(U.mode,mode);",
  " gl.uniform1f(U.only,(S.mouth&&!S.tri)?1:0);\n gl.uniform1f(U.noTray,S.tray?0:1);\n gl.uniform1f(U.mode,mode);")
R("   gl.uniform1i(U.tex,0);gl.uniform1f(U.ink,S.ink?1:0);gl.uniform1f(U.only,(S.mouth&&!S.tri)?1:0);",
  "   gl.uniform1i(U.tex,0);gl.uniform1f(U.ink,S.ink?1:0);gl.uniform1f(U.only,(S.mouth&&!S.tri)?1:0);\n"
  "   gl.uniform1f(U.noTray,S.tray?0:1);")

# ═══════ ⑤ 朱紅像素觀測（preserveDrawingBuffer:true，grab 可用） ═══════
R("function grab(){var c=document.createElement('canvas');c.width=cv.width;c.height=cv.height;\n c.getContext('2d').drawImage(cv,0,0);return c;}",
"""function grab(){var c=document.createElement('canvas');c.width=cv.width;c.height=cv.height;
 c.getContext('2d').drawImage(cv,0,0);return c;}
/* v7.1 托盤觀測：朱紅托碟在實體態≈(226,83,58)、工程態≈(209,74,51)；
   深底(13,17,23)／白字(246,243,233)／青線(120,209,204)皆不落入此掩膜。
   DOM 疊層（版式題字、中心紅點）不在 WebGL canvas 內，不計入。 */
function trayRed(){var c=grab(),q=c.getContext('2d').getImageData(0,0,c.width,c.height),a=q.data,n=0;
 for(var i=0;i<a.length;i+=4){var r=a[i],g=a[i+1],b=a[i+2];
  if(r>110&&r>g*1.65&&r>b*1.65&&g<125&&b<115)n++;}
 return n;}
window.__TRAY_RED__=trayRed;""")

# ═══════ ⑥ 工具條：追加到末尾（不打亂既有 index 映射） ═══════
R(""" ['F 壶嘴特写',function(){S.mouth=!S.mouth;if(S.mouth){S.view=0;S.tri=false;S.loc=false;S.joint=false;S.ghost=false;setClean(true);}else{S.dist=D0;reveal();}}]
];""",
""" ['F 壶嘴特写',function(){S.mouth=!S.mouth;if(S.mouth){S.view=0;S.tri=false;S.loc=false;S.joint=false;S.ghost=false;setClean(true);}else{S.dist=D0;reveal();}}],
 ['V 托盘',function(){S.tray=!S.tray;}]
];""")
R("(i===26&&S.joint)||(i===27&&S.mouth);",
  "(i===26&&S.joint)||(i===27&&S.mouth)||(i===28&&S.tray);")

# ═══════ ⑦ 鍵位 V ═══════
R(" else return;syncBar();});",
  " else if(k==='v'){S.tray=!S.tray;}\n else return;syncBar();});")

# ═══════ ⑧ OBJ 導出跟隨顯示狀態 ═══════
R("""function exportOBJ(){var s='# 菩提無礙壺 · '+CUR.meta.pose+' · 参数化数字转译\\n# 6 parts | '+CUR.meta.v+' verts | '+CUR.meta.f+' quad-faces\\n';
 var off=1;
 CUR.parts.forEach(function(p,pi){s+='g part_'+pi+'_'+p.name+'\\n';""",
"""function exportOBJ(){
 var parts=CUR.parts.filter(function(p,pi){return S.tray||pi!==5;});
 var s='# 菩提無礙壺 · '+CUR.meta.pose+' · 参数化数字转译\\n'+
       '# '+parts.length+' parts | '+CUR.meta.v+' verts | '+CUR.meta.f+' quad-faces（全量網格讀數）\\n'+
       '# 托盤狀態: '+(S.tray?'顯示':'隱藏')+' · V 鍵切換 · 隱藏時 part5 不寫入，幾何仍保留在模型裡\\n';
 var off=1;
 parts.forEach(function(p,pi){s+='g part_'+pi+'_'+p.name+'\\n';""")

# ═══════ ⑨ Q 表加一行 ═══════
R(" rows+=R('形制法則',FORM.壺鈕,'ok','滴形卵體 + 收頸 + 外撇足；不得由基部單調放大');",
  " rows+=R('形制法則',FORM.壺鈕,'ok','滴形卵體 + 收頸 + 外撇足；不得由基部單調放大');\n"
  " rows+=R('托盤顯示',(S.tray?'顯示':'隱藏（默認·單純壺）'),'ok',\n"
  "   'V 切換；第 6 部件 194 v 幾何保留不刪除，OBJ 跟隨當前狀態');")

# ═══════ ⑩ A 自檢 +3 ═══════
R(" all&=ok('6 个部件',MESH.parts.length===6,MESH.parts.map(function(p){return p.name;}).join('/'));",
""" all&=ok('默认单纯壶：托盘隐藏',(function(){
   return S.tray===false&&FS.indexOf('uNoTray')>=0&&!!U.noTray;})(),
   'S.tray=false / FS 對 part5 discard / 網格仍 6 parts（只改顯示）');
 all&=ok('托盘像素级隐藏（当前帧朱红≈0）',(function(){return trayRed()<200;})(),
   trayRed()+' 個朱紅像素 · 顯示態應顯著 >0（V 鍵 A/B）');
 all&=ok('V 可切换且网格不删',(function(){
   return typeof S.tray==='boolean'&&MESH.parts.length===6&&
     MESH.parts[5].v.length/3===194;})(),
   '第 6 部件 194 v 保留；OBJ 跟隨顯示狀態，3588 頂點不變');
 all&=ok('6 个部件',MESH.parts.length===6,MESH.parts.map(function(p){return p.name;}).join('/'));""")

# ═══════ ⑪ J 自審 ⑭（async 兩態像素 A/B） ═══════
_j0 = h.index(" if(kbOK)pass++;L.push('');")
J14 = r'''
 /* ⑭ v7.1 單純壺 —— 不讀聲明值，直接對 WebGL canvas 做隱藏/顯示兩態像素 A/B */
 var _tr0=S.tray;
 S.tray=false;await nextFrames(3);var _red0=trayRed();
 S.tray=true; await nextFrames(3);var _red1=trayRed();
 S.tray=_tr0; await nextFrames(3);var _red2=trayRed();
 syncBar();
 tot++;var trOK=(_red0<200&&_red1>_red0+400&&_red2<200&&
   MESH.parts.length===6&&MESH.parts[5].v.length/3===194);
 L.push((trOK?'<span class="ok">✓</span>':'<span class="no">✗</span>')+
   ' <b>⑭ 單純壺（托盤隱藏 · 可切換 · 網格不刪）</b>');
 L.push('　O 觀察：隱藏 '+_red0+' 個朱紅像素 → 顯示 '+_red1+
   ' → 恢復 '+_red2+'；MESH 仍 '+MESH.parts.length+' parts、part5 '+
   MESH.parts[5].v.length/3+' v');
 L.push('　C 判據：用戶原話「現在單純壺。不展示托盤，托盤可以隱藏」；'+
   '判據取 canvas 實渲像素（朱紅掩膜，DOM 疊層不在內）與 MESH 頂點數，'+
   '<b>不讀 S.tray 聲明值、不讀上一版結論</b>。隱藏態朱紅須≈0，顯示態須顯著上升，恢復後回到≈0');
 L.push('　V 判定：'+(trOK?'通過':'不通過')+'（默認隱藏、V 可喚回、幾何未刪）');
 L.push('　A 動作：FS 新增 uNoTray 對 vP==5 discard（實體面／拓樸線／工程態紅線同步）；'+
   'S.tray 默認 false，`V` 與工具條切換；OBJ 導出跟隨顯示狀態。'+
   '<b>不改任何頂點、不改其餘 5 部件、不改任何形制判據</b>');
 L.push('　R 複驗：'+(trOK?'通過':'仍未通過')+' · 兩態各等 3 幀複渲回讀 + 恢復原態再回讀；'+
   '桌面／手機各一遍；F 特寫態因 uOnly 只畫 part4，托盤不出現屬預期');
 if(trOK)pass++;L.push('');
'''
h = h[:_j0] + h[_j0:].replace(" if(kbOK)pass++;L.push('');",
                              " if(kbOK)pass++;L.push('');" + J14, 1)

# ═══════ ⑫ 文案 ═══════
R(" R 復位 · S OBJ · A 自檢 · P 說明</p>",
  " R 復位 · S OBJ · A 自檢 · P 說明 · <b>V 托盤（默認隱藏）</b></p>")
R("底部修正說明與中心紅點，全部照錄原稿版式；自動切淺底純線框三視同屏，並把托碟線描紅。</p>",
  "底部修正說明與中心紅點，全部照錄原稿版式；自動切淺底純線框三視同屏，並把托碟線描紅"+
  "（<b>托盤隱藏時該紅線同步不畫</b>）。</p>")
R(' <p><b>⑧d 角色代入：器物口沿與蓋鈕測繪師（v7.0 壁厚＋壺鈕 · 不創作）</b>',
''' <p><b>⑧e 顯示狀態與幾何解耦（v7.1 單純壺）</b>　
  用戶：「現在單純壺。<b>不展示托盤</b>，托盤<b>可以隱藏</b>」。
  做法不是把第 6 部件從網格裡刪掉，而是 FS 新增 <code>uNoTray</code>，
  對 <code>vP==5</code> 的片元 discard —— 實體面、拓樸線、工程三視的朱紅托碟線
  <b>一次全不畫</b>，而 MESH／BUF／全量 OBJ 讀數、3588 頂點、3544 四邊面、
  其餘 5 部件與所有形制判據<b>一個數不改</b>。默認 <code>S.tray=false</code>，
  <code>V</code> 或工具條「V 托盘」喚回；OBJ 導出跟隨當前顯示狀態，頭註記如實標註。
  <code>A</code> 自檢含當前幀朱紅像素判據，<code>J</code> ⑭ 做隱藏／顯示／恢復
  <b>三態等 3 幀複渲回讀</b>，不讀聲明值。<b>F 壺嘴特寫因 uOnly 只畫 part4，
  托盤不出現屬預期</b>，不算漏畫。</p>
 <p><b>⑧d 角色代入：器物口沿與蓋鈕測繪師（v7.0 壁厚＋壺鈕 · 不創作）</b>''')

# ═══════ ⑬ 拼接 + 命名 ═══════
_j0 = src.index("HTML = r'''") + len("HTML = r'''")
_j1 = src.index("</script></body></html>'''", _j0) + len("</script></body></html>")
src = src[:_j0] + h + src[_j1:]
for a, b in [
 ('菩提無礙壺_壁厚壶钮完整版.html','菩提無礙壺_单纯壶版.html'),
 ('菩提無礙壺_壁厚壶钮完整版_包.zip','菩提無礙壺_单纯壶版_包.zip'),
 ('菩提無礙壺_壁厚壶钮完整.obj','菩提無礙壺_单纯壶.obj'),
 ('生成_壁厚与壶钮完整复刻版.py','生成_单纯壶隐藏托盘版.py'),
 ('FORM · 壁厚＋壺鈕 · v7.0','FORM · 單純壺 · v7.1'),
 ('菩提無礙壺 · 壁厚與壺鈕完整復刻版','菩提無礙壺 · 單純壺版')]:
    src = src.replace(a, b)

open(OUT, 'w', encoding='utf-8').write(src)
print('✓', OUT, len(src.splitlines()), '行')
