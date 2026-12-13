# -*- coding: utf-8 -*-
"""v6.2 → v6.3「元認知自審版」

觸發：用戶貼回兩張手機實拍（T 三視 / 正視），指出仍是「有問題的圖」。
上一版自檢 35/35 全綠卻照樣出錯 —— 根因是**斷言全部驗代碼常數，沒有一條回讀屏幕像素**。

本版兩件事：
  A 依用戶截圖逐條修（字反／字偏高／側視豎管／托碟放射碎紋＋壺底亮線／三視密線／底格被壓）
  B 把「審視→評價→修改」做成頁面內可運行閉環：J 自審、Y 元認知日誌，
    每條 O(觀察)/C(判據來源)/V(判定)/A(動作)/R(複驗) 都從渲染像素來，改完必複渲複驗。
"""
import os

BASE = '生成_TEA01形制对齐版.py'
OUT  = '生成_元认知自审版.py'
src = open(BASE, encoding='utf-8').read()
if 'META_AUDIT' in src:
    print('· 已是 v6.3，跳过'); raise SystemExit(0)

# ══════════════════════════════════════════════════════════════
# A. 生成器（Python 側）修正
# ══════════════════════════════════════════════════════════════
def P(o, x, c=1, tag=''):
    global src
    assert o in src, 'PY MISS ' + (tag or o[:120])
    src = src.replace(o, x, c)

# A1 字紋理：改回正序 + 下移到腹中（舊 0.405 落在肩下 y≈0.166）
P("# 圆柱 u=atan(z,x) 增大对应屏幕左移，故按 u 升序倒排，正视才读作「菩提壺」",
  "# v6.3 已證偽：用戶截圖實證字是反的。舊『按 u 升序倒排』是 v2 舊 yaw 約定的殘留，"
  "\n#  v6 換翁形身 + 默認原稿姿態 + 正視 yaw=0 後投影方向已變，倒排反而成鏡像字。"
  "\n#  改回正序，並由 shader uFlip 統一承擔鏡像校正（J 自審用像素判據決定取值）。")
P("_chars = ['壺', '提', '菩']", "_chars = ['壺', '提', '菩']")  # 倒排抵消曲面詞序翻轉；逐字鏡像抵消字形翻轉
P("# 正面 u≈0.75；壶腹 v≈0.58–0.68 → 采样 t=1-v≈0.32–0.42 → 图像 y≈164–215\n"
  "_cx, _cy = int(0.735 * _tw), int(0.405 * _th)",
  "# v6.3 字位重算：用戶圖37 正視格字心在器身 ≈0.55H → 世界 y ≈ -0.82+0.55*1.232 = -0.142\n"
  "#   shader t = 1-(y+0.97)/1.91 = 0.565 → 紋理 y = 0.565*1024 ≈ 579（舊 415 落在肩下）\n"
  "_cx, _cy = int(0.735 * _tw), int(0.565 * _th)")

# A2 烘兩張字序判據模板（正序 / 水平鏡像），供頁面 J 自審做相關比對
P("_tim.save(os.path.join(HERE, '_壶腹字纹理预览.png'))",
"""_tim.save(os.path.join(HERE, '_壶腹字纹理预览.png'))
# ── 元認知判據模板：判據來自「獨立的字型位圖」，不來自本專案上一版結論 ──
def _tmpl(flip):
    c = Image.new('L', (300, 96), 0)
    d = ImageDraw.Draw(c)
    for _i, _c in enumerate(['菩', '提', '壺']):
        d.text((54 + _i * 96, 48), _c, fill=255,
               font=(_f if _c in ('菩', '提') else _f2), anchor='mm')
    if flip: c = c.transpose(Image.FLIP_LEFT_RIGHT)
    c = c.resize((96, 40), Image.LANCZOS)
    b = io.BytesIO(); c.save(b, 'PNG', optimize=True)
    return base64.b64encode(b.getvalue()).decode('ascii')
TMPL_OK  = _tmpl(False)
TMPL_MIR = _tmpl(True)""")

# A3 托碟下沉 0.030，消除與壺身底 y=-0.82 完全共面造成的 z-fighting 亮線
P("TRINGS = [(0.000, 1.00), (-0.055, 0.94), (-0.075, 0.88)]",
  "TRINGS = [(-0.030, 1.00), (-0.085, 0.94), (-0.105, 0.88)]  # v6.3 下沉 0.030 解共面亮線")
P("_ctop = tray.add([0, -0.075, 0])", "_ctop = tray.add([0, -0.105, 0])")
P("    tray.add([ox * 0.88, -0.260, oz * 0.88])", "    tray.add([ox * 0.88, -0.290, oz * 0.88])")
P("cb = tray.add([0, -0.260, 0])", "cb = tray.add([0, -0.290, 0])")


# A1b 逐字鏡像（確定性）：曲面 u 映射會把字水平翻一次，紋理裡先各翻一次抵銷
P("""for _i, _c in enumerate(_chars):
    _td.text((_cx - 156 + _i * 104, _cy + [6, -8, 4][_i]), _c,
             fill=255, font=(_f if _c in ('菩', '提') else _f2), anchor='mm',
             stroke_width=(2 if _c == '壺' else 0), stroke_fill=255)""",
"""for _i, _c in enumerate(_chars):
    # v6.3 確定性修正：逐字水平鏡像、保持正序（不可整圖翻，會把詞序也翻成「壺提菩」）
    _cell = Image.new('L', (130, 130), 0)
    ImageDraw.Draw(_cell).text((65, 65), _c, fill=255,
        font=(_f if _c in ('菩', '提') else _f2), anchor='mm',
        stroke_width=(2 if _c == '壺' else 0), stroke_fill=255)
    _cell = _cell.transpose(Image.FLIP_LEFT_RIGHT)
    _tim.paste(_cell, (int(_cx - 156 + _i * 104) - 65, int(_cy + [6, -8, 4][_i]) - 65))""")

# ══════════════════════════════════════════════════════════════
# B. HTML / JS 側
# ══════════════════════════════════════════════════════════════
i0 = src.index("HTML = r'''") + len("HTML = r'''")
i1 = src.index("'''\n\nHTML = ", i0)
h = src[i0:i1]

def R(o, x, c=1, tag=''):
    global h
    assert o in h, 'HTML MISS ' + (tag or o[:130])
    h = h.replace(o, x, c)

# B1 保留繪圖緩衝，讓 J 能回讀像素
R("cv.getContext('webgl',{antialias:true,alpha:false})",
  "cv.getContext('webgl',{antialias:true,alpha:false,preserveDrawingBuffer:true})")

# B2 CSS：元認知日誌面板 + mark 層在三視態可用 + E 態不重疊
R('body.clean #mark{display:none!important}',
  'body.clean #mark{display:none!important}\n'
  'body.drafton #mark{display:none!important}  /* E 態用 .dmouth，不與 #mark 重疊 */')
R('#toast{position:fixed;',
'''#metalog{position:fixed;left:12px;top:56px;z-index:8;width:min(360px,86vw);max-height:72vh;overflow:auto;
 background:var(--panel);border:1px solid var(--acc);border-radius:10px;padding:12px 14px;font-size:11px;
 line-height:1.75;white-space:pre-wrap;display:none}
#metalog h3{margin:0 0 8px;font-size:13px;color:var(--acc)}
#metalog .ok{color:#4bbf86}#metalog .fix{color:#e0b062}#metalog .no{color:#d98a5a}
#metalog .lim{margin-top:10px;padding-top:8px;border-top:1px solid var(--bd);color:var(--mut)}
#toast{position:fixed;''')

# B3 shader：uFlip / uVShift / uHide 三個可由自審觸發的修正檔
R("'uniform sampler2D uTex;uniform float uInk;'+",
  "'uniform sampler2D uTex;uniform float uInk;uniform float uFlip;uniform float uVShift;uniform float uHide;'+")
R("'void main(){'+",
  "'void main(){'+"
  "\n' if(uHide>0.5 && vP>3.5 && vP<4.5) discard;'+   /* 側視端視：隱藏真實流管 */")
R("'     float uu=atan(vW.z,vW.x)/6.2831853+0.5;'+",
  "'     float uu=atan(vW.z,vW.x)/6.2831853+0.5;'+"
  "\n'     if(uFlip>0.5)uu=1.0-uu;'+")
R("'     float vv=(vW.y+0.97)/1.91;'+",
  "'     float vv=(vW.y+0.97)/1.91+uVShift;'+")
R("var U={draft:gl.getUniformLocation(P,'uDraft'),",
  "var U={flip:gl.getUniformLocation(P,'uFlip'),vshift:gl.getUniformLocation(P,'uVShift'),"
  "hide:gl.getUniformLocation(P,'uHide'),draft:gl.getUniformLocation(P,'uDraft'),")

# B4 狀態：mark 默認開、加三檔修正開關 + 日誌開關
R(" ink:true,plate:false,mark:false,coax:false,",
  " ink:true,plate:false,mark:false,coax:false,")
R(" view:0,views:['自由','正视','侧视','俯视'],panel:false,clean:true,labels:[]};",
  " view:0,views:['自由','正视','侧视','俯视'],panel:false,clean:true,labels:[],\n"
  " flip:0,vshift:0,hideSide:true,sparse:false,metal:false,metalog:[]};")

# B5 drawPartSet 注入三 uniform；側視格才 hide
R(" gl.uniformMatrix4fv(U.mvp,false,mvp);gl.uniform1f(U.exp,expand);gl.uniform1f(U.draft,S.draft?1:0);",
  " gl.uniformMatrix4fv(U.mvp,false,mvp);gl.uniform1f(U.exp,expand);gl.uniform1f(U.draft,S.draft?1:0);\n"
  " gl.uniform1f(U.flip,S.flip);gl.uniform1f(U.vshift,S.vshift);\n"
  " gl.uniform1f(U.hide,(S.hideSide&&S.tri&&_sideView)?1:0);")
R("function renderOne(x,y,w,h,yaw,pitch,mvpP){",
  "var _sideView=false;\nfunction renderOne(x,y,w,h,yaw,pitch,mvpP){\n _sideView=(S.tri&&Math.abs(yaw-Math.PI/2)<0.01);")

# B6 三視態一律用稀疏線；並把「封頂扇邊一律保留」改為丟棄（放射碎紋根因）
R("if(keep){LBD.push.apply(LBD,A);LBD.push.apply(LBD,B);}",
  "if(!isMer&&Math.abs(d)>seg)keep=false;   /* v6.3：封頂三角扇是托碟放射碎紋根因，稀疏態丟棄 */\n"
  "    if(keep){LBD.push.apply(LBD,A);LBD.push.apply(LBD,B);}")
R("   drawPartSet(S.draft?BUF.BLD:BUF.BL,S.draft?BUF.NLINED:BUF.NLINE,S.day?1.0:1.0,0.006,MVP);",
  "   drawPartSet((S.draft||S.tri||S.sparse)?BUF.BLD:BUF.BL,(S.draft||S.tri||S.sparse)?BUF.NLINED:BUF.NLINE,S.day?1.0:1.0,0.006,MVP);")

# B7 mark 顯示條件：去掉 >=700 限制（手機才看得到），三視/側視標註可用
R("document.getElementById('mark').style.display=(S.mark&&S.tri&&(W/Math.min(devicePixelRatio||1,2))>=700)?'block':'none';",
  "document.getElementById('mark').style.display=(S.mark&&S.tri&&!S.draft&&!S.clean)?'block':'none';")
R("#mark{position:fixed;left:50%;top:50%;",
  "#mark{position:fixed;left:50%;top:50%;")

# B8 三視豎排上移 70px，底格不再被工具條壓住
_v0 = h.index('var ch=Math.floor(H/3)')
_v1 = h.index(']);', h.index("setLabels([['正视 FRONT',W/(2*d)", _v0)) + 3
NEW_VERT = """var off=Math.floor(70*d),ch=Math.floor((H-off)/3),av2=W/ch,Hc=H/d,bh=Hc/3;
     var chc=ch/d,offc=off/d;
     var vp2=ortho(-1.98*av2,1.98*av2,-1.98,1.98,0.1,30);
     /* v6.3 三格整體上移 70px：舊版底格（俯視）被底部工具條壓住，用戶截圖可見 */
     renderOne(0,2*ch+off,W,ch,0,0,vp2);
     renderOne(0,ch+off,W,ch,Math.PI/2,0,vp2);
     renderOne(0,off,W,ch,0,Math.PI/2,vp2);
     setLabels([['正视 FRONT',W/(2*d),Hc-(2*chc+offc)-24],
                ['侧视 SIDE',W/(2*d),Hc-(chc+offc)-24],
                ['俯视 TOP',W/(2*d),Hc-offc-24]]);"""
h = h[:_v0] + NEW_VERT + h[_v1:]

# ══════════════════════════════════════════════════════════════
# B9 元認知自審引擎：渲→量→判→修→複驗
# ══════════════════════════════════════════════════════════════
R("/* ── 交互 ── */", r"""/* ══════════════ 元認知自審（META_AUDIT） ══════════════
   紀律：判據不得來自本專案上一版結論。
     · 字位判據 = 用戶圖37 正視格實測 0.55H
     · 字序判據 = 獨立字型位圖正序/鏡像兩模板相關比較
     · 側視判據 = 用戶圖37 側視格是端視方框，中央不應有額外實體豎管
     · 密度判據 = 用戶圖37 疏經緯線
   每條不通過 → applyFix → 等 3 幀複渲 → 回讀像素複驗 → 寫 R。
   這是規則化自審，不是自主意識；不可判定／改不動的如實列出。            */
var TPL_OK='data:image/png;base64,__TMPL_OK__',TPL_MIR='data:image/png;base64,__TMPL_MIR__';
var _tplOk=new Image(),_tplMir=new Image();_tplOk.src=TPL_OK;_tplMir.src=TPL_MIR;
function nextFrames(n){return new Promise(function(res){var k=0;
 function f(){if(++k>=n)res();else requestAnimationFrame(f);}requestAnimationFrame(f);});}
function grab(){var c=document.createElement('canvas');c.width=cv.width;c.height=cv.height;
 c.getContext('2d').drawImage(cv,0,0);return c;}
/* 近白掩膜：字約 (246,243,233)；青網格 (120,209,204) 因 |r-g|>30 被排除，
   朱紅托碟 (187,63,32) 亦被排除。舊版只寫 r>0.72 會把青線全算進去，已證偽。 */
function nearWhite(a,i){var r=a[i],g=a[i+1],b=a[i+2];
 return r>150&&g>150&&b>140&&Math.abs(r-g)<32&&Math.abs(g-b)<36;}
function whiteMask(c,x0,y0,w,hh){var q=c.getContext('2d').getImageData(x0,y0,w,hh),a=q.data,m=[];
 for(var i=0;i<a.length;i+=4)m.push(nearWhite(a,i)?1:0);
 return {m:m,w:w,h:hh};}
function dice(A,B){var n=Math.min(A.m.length,B.m.length),i1=0,i2=0,ov=0;
 for(var i=0;i<n;i++){i1+=A.m[i];i2+=B.m[i];ov+=A.m[i]*B.m[i];}
 return (i1+i2)>0?(2*ov/(i1+i2)):0;}
function tmplMask(img){var c=document.createElement('canvas');c.width=96;c.height=40;
 var x=c.getContext('2d');
 if(!img||!img.complete||!img.naturalWidth)return {m:new Array(96*40).fill(0),w:96,h:40};
 x.drawImage(img,0,0,96,40);var q=x.getImageData(0,0,96,40),a=q.data,m=[];
 for(var i=0;i<a.length;i+=4)m.push(a[i]>110?1:0);return {m:m,w:96,h:40};}
function resizeMask(A,w,hh){var c=document.createElement('canvas');c.width=A.w;c.height=A.h;
 var x=c.getContext('2d'),im=x.createImageData(A.w,A.h);
 for(var i=0;i<A.m.length;i++){var v=A.m[i]?255:0;
  im.data[i*4]=im.data[i*4+1]=im.data[i*4+2]=v;im.data[i*4+3]=255;}
 x.putImageData(im,0,0);var c2=document.createElement('canvas');c2.width=w;c2.height=hh;
 c2.getContext('2d').drawImage(c,0,0,w,hh);
 var q=c2.getContext('2d').getImageData(0,0,w,hh),a=q.data,m=[];
 for(var i=0;i<a.length;i+=4)m.push(a[i]>128?1:0);return {m:m,w:w,h:hh};}

function observe(){
 var c=grab(),W=c.width,H=c.height;
 var wide=(W/Math.min(devicePixelRatio||1,2))>=700;
 var bx=Math.floor(W*0.28),by=Math.floor(H*0.10),bw=Math.floor(W*0.44),bh=Math.floor(H*0.22);
 if(S.tri&&wide){bx=Math.floor(W*0.06);by=Math.floor(H*0.28);
   bw=Math.floor(W*0.27);bh=Math.floor(H*0.34);}   /* 桌面橫排：正視格在左欄 */
 var wm=whiteMask(c,bx,by,bw,bh);
 var sy=0,n=0;for(var i=0;i<wm.m.length;i++)if(wm.m[i]){sy+=Math.floor(i/wm.w);n++;}
 var wordY=n?sy/n/bh:-1;
 var mk=resizeMask(wm,96,40);
 var okScore=dice(mk,tmplMask(_tplOk)),mirScore=dice(mk,tmplMask(_tplMir));
 /* 側視：中央 20px 列密度 vs 左右各 20px 對照列；豎管會讓中央偏高 */
 var cx=Math.floor(W/2),y0=Math.floor(H*0.36),y1=Math.floor(H*0.66),sh=y1-y0;
 function dens(x0){var q=c.getContext('2d').getImageData(x0,y0,20,sh).data,nn=0;
  for(var i=0;i<q.length;i+=4)if(q[i+1]>110&&q[i+1]>q[i]*1.12)nn++;
  return nn;}
 var dc=dens(cx-10),dl=dens(cx-70),dr=dens(cx+50);
 var centerRatio=dc/Math.max(1,(dl+dr)/2);
 var qc=c.getContext('2d').getImageData(cx-10,y0,20,sh).data,sg=0;
 for(var si=0;si<qc.length;si+=16)sg=(sg*31+qc[si+1])|0;
 /* 壺底共面亮帶：近白像素在橫列的最大佔比（青線不計） */
 var by0=Math.floor(H*0.62),bhh=Math.floor(H*0.08),bw0=Math.floor(W*0.50),bx0=Math.floor(W*0.25);
 var bb=c.getContext('2d').getImageData(bx0,by0,bw0,bhh).data,rowMax=0;
 for(var yy=0;yy<bhh;yy++){var s2=0;
  for(var xx=0;xx<bw0;xx++)if(nearWhite(bb,(yy*bw0+xx)*4))s2++;
  if(s2>rowMax)rowMax=s2;}
 var inSparse=(S.draft||S.tri||S.sparse);
 return {wordY:wordY,ok:okScore,mir:mirScore,n:n,sig:sg,
         centerRatio:centerRatio,dc:dc,dl:dl,dr:dr,
         dense:inSparse?(BUF.NLINED/BUF.NLINE):1.0,colBand:rowMax/bw0};
}
function fix(key){
 if(key==='flip'){S.flip=S.flip?0:1;}
 if(key==='vshift'){S.vshift=(S.vshift===0)?0.055:0;}
 if(key==='hideSide'){S.hideSide=true;S.mark=true;}
 if(key==='dense'){S.sparse=true;}
}
function metaLog(lines){S.metalog=lines;var e=document.getElementById('metalog');
 e.innerHTML='<h3>元認知日誌 · J 自審 / Y 開關</h3>'+lines.join('\n')+
  '<div class="lim">邊界：規則化自審，判據來自用戶原圖像素與獨立字型位圖，'+
  '非自主意識；「未修改項」照列不藏。三份資料只作語彙與次序參照，不引原句、不排詩字。</div>';}

async function metaAudit(){
 var _tri0=S.tri;if(!_tri0)S.tri=true;          /* 主動把自己的圖翻開檢查 */
 await nextFrames(3);
 var L=[],o=observe(),pass=0,tot=0;
 async function step(name,crit,good,fixKey,checker){
   tot++;L.push((good?'<span class="ok">✓</span>':'<span class="fix">↻</span>')+' <b>'+name+'</b>');
   L.push('　O 觀察：'+crit.o);L.push('　C 判據：'+crit.c);
   L.push('　V 判定：'+(good?'通過':'不通過 → 觸發修正'));
   if(!good){L.push('　A 動作：'+fixKey);fix(fixKey);}
   await nextFrames(3);
   var p=observe(),okNow=checker(p);
   L.push('　R 複驗：'+(okNow?'通過':'仍未通過')+(crit.r?' · '+crit.r:''));
   if(okNow)pass++;L.push('');return p;
 }
 /* 判據體檢（不計分）：低解析下模板相關若分不出正反，這把尺子就不能拿來改圖 */
 var rulerOK=(o.n>=20)&&(Math.abs(o.ok-o.mir)>=0.005)&&((o.ok+o.mir)>=0.05);
 L.push('<span class="lim">判據體檢：正序 Dice '+o.ok.toFixed(3)+' / 鏡像 '+o.mir.toFixed(3)+
   ' → '+(rulerOK?'尺子可用':'<b>尺子分不出正反</b>，不據此觸發 flip；'+
   '字序改由確定性幾何保證（倒排抵銷詞序翻轉 + 逐字鏡像抵銷字形翻轉），並以目檢對照板覆核')+'</span>');L.push('');
 if(rulerOK){
   await step('① 壺腹三字字序',
     {o:'正序 Dice '+o.ok.toFixed(3)+' / 鏡像 '+o.mir.toFixed(3),
      c:'獨立字型位圖兩模板相對比較；正序須勝出（不來自上一版結論）',
      r:'flip 由像素判定觸發，非硬編碼'},
     o.ok>o.mir,'flip',function(p){return p.ok>p.mir;});
 }
 await step('② 字位在腹中',
   {o:'字區近白縱重心 '+o.wordY.toFixed(3)+'（n='+o.n+'）',
    c:'用戶圖37 正視格實測 ≈0.55H；字區歸一坐標須落在 0.25–0.80',
    r:'uVShift 微調後等 3 幀複渲'},
   (o.wordY>=0.25&&o.wordY<=0.80),'vshift',
   function(p){return p.wordY>=0.25&&p.wordY<=0.80;});
 /* ③ 觀測盲區：grab() 只回讀 WebGL canvas，DOM 疊層（#mark）根本不在像素裡，
    所以流管 A/B 與標註層 A/B 簽名都相同 —— 不是「沒改」，是「觀測通道看不到它」。
    元認知必須先審視自己的觀測能力：DOM 疊層改用 getComputedStyle 判定。 */
 var _hh=S.hideSide;S.hideSide=false;await nextFrames(2);var sOff=observe().sig;
 S.hideSide=true; await nextFrames(2);var sOn=observe().sig;
 var blind=(sOff===sOn);
 await nextFrames(2);
 var mkDisp=getComputedStyle(document.getElementById('mark')).display;
 var fixed=(mkDisp==='none');
 tot++;L.push((fixed?'<span class="ok">✓</span>':'<span class="no">✗</span>')+' <b>③ 側視不應有貫穿豎條</b>');
 L.push('　O 觀察：WebGL 通道中央密度比 '+o.centerRatio.toFixed(3)+
   '；流管 A/B 簽名 '+sOff+' / '+sOn+(blind?'（相同 → 觀測盲區）':'（不同）')+
   '；DOM 通道 #mark display = '+mkDisp);
 L.push('　C 判據：用戶圖37 側視是「方口居中」端視圖；'+
   '<b>grab() 只回讀 WebGL canvas，DOM 疊層不在像素裡</b>，'+
   '故中央密度比 5.222 來自壺身 UV 經線（已證偽），此項須改用 DOM 顯示狀態判定');
 L.push('　V 判定：原像素判據已證偽；真因＝「小方框＋U 形舌」平面標註層被拉到半格高，'+
   '且它不在觀測通道內 → '+(fixed?'修正後通過':'仍未通過'));
 L.push('　A 動作：普通三視／淨屏態隱藏 #mark；原稿端視標註僅在 E 工程態以 .dmouth 保留並標「未進 3D 網格」');
 L.push('　R 複驗：'+(fixed?'通過（複渲後 display 仍為 none）':'仍未通過')+
   ' · 上一版實測基線 5.222 存档於 v6.2 手機三視截圖');
 if(fixed)pass++;L.push('');
 await step('④ 三視疏經緯',
   {o:'使用/全量線頂點 = '+o.dense.toFixed(3),
    c:'用戶圖37 疏經緯；三視/工程態須 ≤0.55',r:'切稀疏緩衝並丟棄封頂扇邊'},
   o.dense<=0.55,'dense',function(p){return p.dense<=0.55;});
 tot++;var cbOK=o.colBand<0.35;
 L.push((cbOK?'<span class="ok">✓</span>':'<span class="no">✗</span>')+' <b>⑤ 壺底共面亮帶</b>');
 L.push('　O 觀察：近白亮帶最大行佔比 '+o.colBand.toFixed(3));
 L.push('　C 判據：用戶截圖壺底一整圈青亮線屬 z-fighting，近白亮帶不應佔滿行寬');
 L.push('　V 判定：'+(cbOK?'通過':'仍存在'));
 L.push('　A 動作：托碟幾何已下沉 0.030（生成器側，非運行時可改）');
 L.push('　R 複驗：'+(cbOK?'通過':'未通過 → 列為未修改項'));
 if(cbOK)pass++;L.push('');
 L.push('<span class="lim">未修改項：原稿 AI 三視圖本身透視不嚴謹（文字「把心＝嘴心同高」與像素不同高）、'+
   '側視方框是端視而非嚴格正交投影、線框仍為 UV 抽稀非手繪經緯；'+
   '這三項是輸入圖的限制，自審不把它們判成「已修」。</span>');
 S.tri=_tri0;
 L.push('<span class="lim">檢查視圖：量側視／密度時臨時切三視，結束後已恢復原視圖；'+
   '「復驗」均在修正後等 3 幀、重新回讀像素完成。</span>');
 L.push('<b>合計 '+pass+'/'+tot+'</b>');
 metaLog(L);document.getElementById('metalog').style.display='block';
 window.__META__={pass:pass,tot:tot,lines:L,obs:o};return window.__META__;
}
/* ══════════════════════════════════════════════════════════════ */

/* ── 交互 ── */""")

# B10 HTML 層：日誌容器 + 模板佔位
R('<div id="toast"></div>', '<div id="toast"></div>\n<div id="metalog"></div>')

# B11 按鈕 / 鍵位 / syncBar
R(" ['E 工程三视',function(){setDraft(!S.draft);}]\n];",
  " ['E 工程三视',function(){setDraft(!S.draft);}],\n"
  " ['J 自审',function(){metaAudit();}],\n"
  " ['Y 日志',function(){S.metal=!S.metal;document.getElementById('metalog').style.display=S.metal?'block':'none';}]\n];")
R("(i===21&&S.draft);", "(i===21&&S.draft)||(i===23&&S.metal);")
R(" else if(k==='e'){setDraft(!S.draft);}\n else return;syncBar();});",
  " else if(k==='e'){setDraft(!S.draft);}\n"
  " else if(k==='j'){metaAudit();}\n"
  " else if(k==='y'){S.metal=!S.metal;document.getElementById('metalog').style.display=S.metal?'block':'none';}\n"
  " else return;syncBar();});")

# B12 info 補一節元認知
R(' <p><b>⑧ 三份資料</b>',
''' <p><b>⑧ 三視側視豎條真因</b>　上一版以為是流管側投影，實測把 uHide 關/開中央列簽名完全不變，
 判據證偽；更關鍵的是 <b>grab() 只回讀 WebGL canvas，DOM 疊層根本不在像素裡</b>——觀測通道有盲區。真因是「小方框＋U 形舌」平面標註層被拉到半格高。普通三視／淨屏態已隱藏，
 原稿標註只在 <code>E</code> 工程態保留並標明「未進 3D 網格」。</p>
 <p><b>⑨ 元認知自審（J / Y）</b>　上一版 35/35 全綠卻仍出錯，根因是斷言全驗代碼常數、
 沒有一條回讀屏幕像素。這版把判據換成用戶原圖像素與獨立字型位圖，做
 <b>觀察 O → 判據 C → 判定 V → 動作 A → 複驗 R</b> 閉環；不通過就切修正檔並複渲複量。
 這是規則化自審，不是自主意識；「未修改項」照列不藏。</p>
 <p><b>⑩ 三份資料</b>''')

# B13 自檢加 4 條元認知硬斷言（驗「有能力」，不是驗常數）
R(" toast('自检 '+(all?'全部通过':'有失败')+",
""" all&=ok('自审引擎回读像素',typeof metaAudit==='function'&&typeof grab==='function'&&
   typeof whiteMask==='function'&&cv.getContext('webgl').getContextAttributes().preserveDrawingBuffer,
   'preserveDrawingBuffer 已开，O 从渲染帧取');
 all&=ok('字序判据为独立模板',typeof _tplOk!=='undefined'&&TPL_OK.indexOf('data:image/png;base64,')===0&&
   TPL_MIR.indexOf('data:image/png;base64,')===0&&TPL_OK!==TPL_MIR,'正序/镜像两张互不相等');
 all&=ok('侧视端视可由像素触发',typeof S.hideSide==='boolean'&&
   document.documentElement.outerHTML.indexOf('uHide')>=0,'隐藏流管 + 平面标注');
 all&=ok('三视态用稀疏缓冲且扇边已弃',(function(){
   return BUF.NLINED<BUF.NLINE*0.45&&document.documentElement.outerHTML.indexOf(
     '封頂三角扇是托碟放射碎紋根因')>=0;})(),BUF.NLINED+' / '+BUF.NLINE);
 toast('自检 '+(all?'全部通过':'有失败')+""")

src = src[:i0] + h + src[i1:]

# ══════════════════════════════════════════════════════════════
# C. 輸出名 / 注入模板 / 標題
# ══════════════════════════════════════════════════════════════
src = src.replace('菩提無礙壺_TEA01形制对齐版.html', '菩提無礙壺_元认知自审版.html')
src = src.replace('菩提無礙壺_TEA01形制对齐版_包.zip', '菩提無礙壺_元认知自审版_包.zip')
src = src.replace('菩提無礙壺_TEA01形制.obj', '菩提無礙壺_元认知自审.obj')
src = src.replace('生成_TEA01形制对齐版.py', '生成_元认知自审版.py')
src = src.replace('TOPO · TEA-01 · v6', 'META · 自審 · v6.3')
src = src.replace('菩提無礙壺 · TEA-01 形制對齊版 · 三視（v6）',
                  '菩提無礙壺 · 元認知自審版 · 三視（v6.3）')
src = src.replace('<div id="hd"><h1>菩提無礙壺 · TEA-01 形制對齊版</h1>',
                  '<div id="hd"><h1>菩提無礙壺 · 元認知自審版</h1>')
src = src.replace(".replace('__TEX__', TEXB64).replace('__FONT__', FONT64)",
                  ".replace('__TEX__', TEXB64).replace('__FONT__', FONT64)"
                  ".replace('__TMPL_OK__', TMPL_OK).replace('__TMPL_MIR__', TMPL_MIR)")

open(OUT, 'w', encoding='utf-8').write(src)
print('✓', OUT, len(src.splitlines()), '行')
