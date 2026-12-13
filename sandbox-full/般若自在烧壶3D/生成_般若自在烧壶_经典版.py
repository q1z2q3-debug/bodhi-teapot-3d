# -*- coding: utf-8 -*-
"""般若自在烧壶 · 经典版 HTML（v8.7）

用户第 18 句：「你还是给我你之前做的类似这种的html」，并附上
`菩提無礙壺_单纯壶版.html`（v7.1 深色科技 UI／完整按钮栏／工程三视／
版式／标尺／比例表／O-C-V-A-R 元认知日志／默认净屏）。

做法：**UI 与几何解耦**
  · 样式与交互骨架 = 用户附的单纯壶版（CSS 原样复用，文案换成新器）
  · 几何与形制判据 = v8.6 般若自在烧壶（8552 v / 16752 f / 2172 线，
    壶嘴楔形收敛直纹面、16 条形制词、A 23 条、J 7 步）——一个顶点不改
  · 默认 `body.clean` 净屏，按 N 或右下 UI 唤出全部；C6 前景不遮挡未破
  · 不引经文原句、不排诗字；版式态只放器物读数与如实边界
"""
import os, json, hashlib, re

HERE = os.path.dirname(os.path.abspath(__file__))
OUT  = os.path.join(HERE, '般若自在烧壶_经典版.html')
SRC_REF = '/data/inputs/菩提無礙壺_单纯壶版.html'
SRC_V86 = os.path.join(HERE, '般若自在烧壶_3D可旋转版.html')

ref = open(SRC_REF, encoding='utf-8').read()
CSS = ref[ref.index('<style>'):ref.index('</style>')+8]
# 经典版 CSS 原样复用，仅补两条新器专属样式
CSS = CSS.replace('</style>', '''#metalog .ok{color:#4bbf86}#metalog .no{color:#d98a5a}
#plate #psutra p{letter-spacing:.08em}
/* v8.7 順手修經典版既有偏差：E 工程態 DOM 題頭與頁眉疊字 */
body.drafton #hd,body.drafton #badge{display:none!important}
#draft .dink{opacity:.30;font-size:clamp(12px,1.2vw,20px)}
</style>''')

v86 = open(SRC_V86, encoding='utf-8').read()
JS  = v86[v86.index('<script>')+8:v86.rindex('</script>')]
C_GL   = JS[:JS.index('function drawOne')]        # 数据+shader+GL+矩阵+bind
C_JUDGE= JS[JS.index('/* ══ 從 MESH 頂點實算的獨立形制詞判據'):JS.index('/* ── A 自檢')]
A_BODY = JS[JS.index('function audit('):JS.index('/* ── J 自審')]
J_BODY = JS[JS.index('function metaAudit('):JS.index('function drawQ')]

# 从 v8.6 audit 函数体抽出全部 ok(...) 断言（不手敲、不重造判据）
def ok_block(body):
    a = body.index(' function ok(')
    b = body.index(' window.__AUDIT__=')
    txt = body[a:b]
    # 去掉 v8.6 的面板展示残留（若夹在中间）
    return txt
OKS = ok_block(A_BODY)
# metaAudit 的 step 定义与 7 个 step 调用
STEPS = J_BODY[J_BODY.index(' function step('):J_BODY.index(' window.__META__=')]

BODY = r'''<body class="clean">
<canvas id="cv"></canvas>
<div id="hd"><h1>般若自在烧壶 · 单纯壶版风格</h1><p>圆角方拉伸体＋平面拱扫掠提梁＋直纹附件 / 壶嘴楔形收敛直纹面 / 16 条形制词独立判据</p></div>
<div id="badge">FORM · 第三类几何 · v8.7</div>
<div id="labels"></div>
<div id="plate">
 <div id="pframe"></div><div id="ptitle">般若自在烧壶</div>
 <div id="psutra"><p>第三類幾何 · 圓角方拉伸體＋平面拱掃掠提梁＋直紋附件</p>
  <p>原稿三視逐行讀數　|　壺嘴楔形收斂直紋面　|　44 閉合藤圈　|　1u = 237px</p></div>
 <div id="pfoot"><span>原稿頁角自標「元宝 AI生成」　|　三視不共比例照列</span><span>當代 AI 數字轉譯 · 非工程開模圖</span></div>
</div>
<div id="draft">
 <div class="dg"></div><div class="dfr"></div>
 <div class="dh1">般若自在烧壶 · AI 三视图</div>
 <div class="dh2">PRAJNA KETTLE / THREE ORTHOGRAPHIC VIEWS · ROUNDED-SQUARE BODY</div>
 <div class="dm"><b>原稿 AI 生成線框稿</b><br>1 單位 = 237 px · 正視寬 474 / 側視 408 / 俯視 466×465<br>三視不共比例 · 照列不調參</div>
 <div class="dt" style="left:33.333%"></div><div class="dt" style="left:66.666%"></div>
 <div class="dlab" style="left:0%">正視圖<small>FRONT</small></div>
 <div class="dlab" style="left:33.333%">側視圖<small>SIDE</small></div>
 <div class="dlab" style="left:66.666%">俯視圖<small>TOP</small></div>
 <div class="dnote" style="left:0%">扁方斜流自肩起　銘牌只在前左</div>
 <div class="dnote" style="left:33.333%">提梁側視為窄豎桿＋頂端纏繞　平面拱非空間環</div>
 <div class="dnote" style="left:66.666%">圓角方 ≈1:1　端口斜切圓口（外圓＋內圓）</div>
 <div class="dmouth"><svg viewBox="0 0 64 88">
  <circle cx="32" cy="30" r="13" fill="none" stroke="#6b604a" stroke-width="1.4"/>
  <circle cx="32" cy="30" r="8" fill="none" stroke="#6b604a" stroke-width="1.2"/>
 </svg></div>
 <div class="dink">般若自在烧壶</div>
 <div class="dfoot"><span>版式題頭為讀數照錄；通體經緯網格是表現層線稿，非拓撲邊</span>
  <span><i>AI 生成 · 非工程開模圖</i>　|　不作斷代／鑑定依據</span></div>
 <div class="ddot"></div>
</div>
<div id="ruler"><div class="rv" id="rulerV"></div></div>
<div id="scale"></div>
<div id="ratio"><h3>三視讀數核對 · 般若自在烧壶</h3><table id="rtab"></table>
 <p id="rnote" style="margin:7px 0 0;color:var(--mut);line-height:1.75"></p></div>
<div id="mark"></div>
<div id="info" class="hide">
 <h2>v8.7 · 经典版 UI × 第三类几何</h2>
 <table id="ptable"></table>
 <p><b>① 样式来源</b>　本页的深色科技 UI、底部胶囊按钮栏、工程三视方格纸、版式框、
 标尺、比例表与 <b>O→C→V→A→R 元认知日志</b>，照用户附回的
 「菩提無礙壺_单纯壶版」样式骨架复用；几何与判据换成 v8.6 般若自在烧壶，
 <b>8552 顶点 / 16752 四边面 / 2172 抽稀线，一个顶点未动</b>。</p>
 <p><b>② 净屏沿用</b>　默认 <code>body.clean</code>，题头／按钮栏／全部面板收起，
 底部胶囊按钮栏沿用经典版常显（窄条不遮中央模型）；<code>N</code> 收起题头与全部面板，
 工程態另修掉原稿「題頭與頁眉疊字」的既有偏差。面板按需开、互不叠
 （承第 13 句「文字挡到了我看到的内容」）。</p>
 <p><b>③ 壶嘴深度复刻</b>　原稿粗黑轮廓实扫为风筝形楔面＋斜切圆口，
 不是等截面管。超椭圆隐函数解析贴合根部 → Gram–Schmidt 端口基 →
 直纹 <code>V=(1−t)A+tB</code> → Powell 双视投影对齐（端口圆心／半径硬锚）。
 正视 MAE <b>10.89→6.43px</b>、俯视 9.29px、母线二阶差分 6.66e-16。</p>
 <p><b>④ 形制词判据独立化</b>　16 条各自从 MESH 顶点实算、不并入 Chamfer；
 壶嘴 6 条专属判据（收敛比／直纹／斜切圆口／根部贴合／环带壁厚／双视对齐）。
 <code>A</code> 23 条断言、<code>J</code> 7 步 O/C/V/A/R 实文，<code>Y</code> 翻日志。</p>
 <p><b>⑤ 如实边界</b>　斜切圆口在严格正交俯视必投影椭圆，原稿画正圆且正视画斜边，
 两者不自洽，照列不硬改；三视差 0.1055u 只作读图坐标平移扣除；
 根部贴合非布尔并集；超椭圆 n=4.6 近似圆角方；平面拱 RMF 扭转 0；
 铭牌字形为系统衬线近似；侧视无壶嘴独立读数，未臆造。</p>
 <p><b>⑥ 口径</b>　三份资料只作语汇与次序参照，不引原句、不排诗字；
 AETHER ISLE 可核对的只有手写 toon／无后处理／描边开关／D·O·空格／需要 WebGL，
 「反向壳描边」是项目自定、不在资料里。Q5 恒红 <code>selfCertified=false</code>，
 不自称「最佳／完成」；全部为当代 AI 数字转译，非机构参与、不作断代／鉴定依据。</p>
 <p><b>键位</b>：拖拽 · 滚轮 · <b>N 净屏</b> · <b>T 三视</b> · <b>E 工程三视</b> ·
 W 三态 · 1/2/3/0 视 · D 昼夜 · O 描边 · K 铭牌 · L 版式 · U 标尺 ·
 Q 比例表 · P 说明 · A 自检 · J 自审 · Y 日志 · H 定位 · G 网格 · S OBJ · R 复位 · 空格自转</p>
 <p style="color:#c8a06a">版式中的图号／读数为原稿照录，不代表授权或合作；
 LICENSE.md 仍标「待维护者确认」。</p>
</div>
<div id="bar"></div><div id="toast"></div><div id="loclayer"></div><div id="metalog"></div>
'''

JS_HEAD = r'''
var S={yaw:0.42,pitch:0.12,dist:1,mode:0,tri:false,day:true,light:true,
 outline:true,wire:false,plaque:true,plate:false,mark:false,ruler:false,ratio:false,
 draft:false,view:0,views:['自由','正视','侧视','俯视'],panel:false,clean:true,
 metal:false,spin:true,loc:false,labels:[],metalog:[]};
function setClean(v){S.clean=v;document.body.classList.toggle('clean',v);syncBar();}
function reveal(){if(S.clean)setClean(false);}
function setDraft(v){S.draft=v;document.body.classList.toggle('drafton',v);
 if(v){S.mode=1;S.tri=true;S.day=false;document.body.classList.add('light');}
 else{S.mode=0;S.tri=false;S.day=true;document.body.classList.remove('light');}
 syncBar();}
function toast(t){var e=document.getElementById('toast');e.textContent=t;e.style.display='block';
 clearTimeout(window.__TT);window.__TT=setTimeout(function(){e.style.display='none';},2200);}
function metaLog(title,lines,ok){S.metalog=lines;var e=document.getElementById('metalog');
 e.innerHTML='<h3>'+title+'</h3>'+lines.join('\n')+
  '<div class="lim">合計 <b>'+(ok===undefined?'':(ok?'全綠':'有紅燈'))+'</b> · '+
  '規則化自審，判據只讀原稿控制點與 MESH 頂點，不讀上一版結論；非自主意識。'+
  '「未修改項」照列不藏。三份資料只作語彙與次序參照，不引原句、不排詩字。</div>';
 e.style.display='block';S.metal=true;syncBar();}
function drawOne(x,y,w,h,yaw,pitch,proj,dist){
 gl.viewport(x,y,w,h);gl.enable(gl.SCISSOR_TEST);gl.scissor(x,y,w,h);
 gl.clearColor(S.day?0.051:0.949,S.day?0.067:0.937,S.day?0.090:0.906,1);
 gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
 var MVP=mul(proj,view(yaw,pitch,dist));
 gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);
 var _wire=(S.mode===1||S.wire);
 if(S.mode!==1){
  if(S.outline){bindSolid();gl.uniformMatrix4fv(U_M,false,MVP);
   gl.uniform1f(U_O,.020);gl.uniform1f(U_D,S.day?1:0);gl.uniform1f(U_S,0);
   gl.cullFace(gl.FRONT);gl.enable(gl.CULL_FACE);
   gl.drawElements(gl.TRIANGLES,TRI.length,gl.UNSIGNED_SHORT,0);}
  bindSolid();gl.uniformMatrix4fv(U_M,false,MVP);
  gl.uniform1f(U_O,0);gl.uniform1f(U_D,S.day?1:0);gl.uniform1f(U_S,_wire?0:1);
  gl.cullFace(gl.BACK);gl.enable(gl.CULL_FACE);
  gl.drawElements(gl.TRIANGLES,TRI.length,gl.UNSIGNED_SHORT,0);}
 if(_wire){bindWire();gl.uniformMatrix4fv(W_M,false,MVP);gl.uniform1f(W_D,S.day?1:0);
  gl.disable(gl.CULL_FACE);gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(-1,-1);
  gl.drawElements(gl.LINES,LIN.length,gl.UNSIGNED_SHORT,0);
  gl.disable(gl.POLYGON_OFFSET_FILL);}
 if(S.plaque&&S.mode!==1){gl.disable(gl.CULL_FACE);gl.useProgram(PT);
  gl.bindBuffer(gl.ARRAY_BUFFER,pb);
  gl.enableVertexAttribArray(T_P);gl.vertexAttribPointer(T_P,3,gl.FLOAT,false,20,0);
  gl.enableVertexAttribArray(T_UV);gl.vertexAttribPointer(T_UV,2,gl.FLOAT,false,20,12);
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,pib);gl.uniformMatrix4fv(T_M,false,MVP);
  gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,tex);gl.uniform1i(T_S,0);
  gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(-1,-1);
  gl.drawElements(gl.TRIANGLES,PI.length,gl.UNSIGNED_SHORT,0);
  gl.disable(gl.POLYGON_OFFSET_FILL);}
 window.__LASTMVP__=MVP;window.__LASTVP__=[x,y,w,h];
 gl.disable(gl.SCISSOR_TEST);}
function setLabels(a){var b=document.getElementById('labels');
 b.innerHTML=a.map(function(x){return '<span class="lb" style="left:'+x[1]+'px;top:'+x[2]+
  'px;transform:translateX(-50%)">'+x[0]+'</span>';}).join('');}
function resize(){var d=Math.min(devicePixelRatio||1,2);
 cv.width=Math.floor(innerWidth*d);cv.height=Math.floor(innerHeight*d);}
function frame(){
 var W=cv.width,H=cv.height,asp=W/H,d=Math.min(devicePixelRatio||1,2);
 document.getElementById('plate').style.display=(S.plate&&!S.tri)?'block':'none';
 document.getElementById('ruler').style.display=(S.ruler&&!S.tri)?'block':'none';
 document.getElementById('scale').style.display=(S.ruler&&!S.tri)?'block':'none';
 document.getElementById('ratio').style.display=S.ratio?'block':'none';
 document.getElementById('mark').style.display=(S.mark&&S.tri&&!S.draft&&!S.clean)?'block':'none';
 if(S.tri){
  var vertical=(W/d)<700,gap=Math.floor(W*0.006)*2,pad=Math.floor(W*0.006);
  if(!vertical){
   var cw=Math.floor((W-pad*2-gap*2)/3),vh=Math.min(Math.floor(H*.80),Math.floor(cw*1.18)),
       y0=Math.floor((H-vh)/2),av=cw/vh,vp=ortho(-2.05*av,2.05*av,-2.05,2.05,.1,60);
   drawOne(pad,y0,cw,vh,0,0,vp,7);drawOne(pad+cw+gap,y0,cw,vh,-Math.PI/2,0,vp,7);
   drawOne(pad+2*(cw+gap),y0,cw,vh,0,Math.PI/2-.0001,vp,7);
   var ly=(H-y0)/d-30;
   setLabels([['正视 FRONT',(pad+cw/2)/d,ly],['侧视 SIDE',(pad+cw+gap+cw/2)/d,ly],
              ['俯视 TOP',(pad+2*(cw+gap)+cw/2)/d,ly]]);
  }else{
   var off=Math.floor(70*d),ch=Math.floor((H-off)/3),av2=W/ch,Hc=H/d,bh=Hc/3,
       chc=ch/d,offc=off/d,vp2=ortho(-2.05*av2,2.05*av2,-2.05,2.05,.1,60);
   drawOne(0,2*ch+off,W,ch,0,0,vp2,7);drawOne(0,ch+off,W,ch,-Math.PI/2,0,vp2,7);
   drawOne(0,off,W,ch,0,Math.PI/2-.0001,vp2,7);
   setLabels([['正视 FRONT',W/(2*d),Hc-(2*chc+offc)-24],
              ['侧视 SIDE',W/(2*d),Hc-(chc+offc)-24],['俯视 TOP',W/(2*d),Hc-offc-24]]);
  }
 }else{
  var hh=Math.max(2.05,2.05/asp),hw=hh*asp,
      pr=(S.view===1||S.view===2||S.view===3)?ortho(-hw,hw,-hh,hh,.1,80):pers(.62,asp,.1,80),
      base=Math.max(6.0,2.05/(Math.tan(.31)*Math.min(asp,1.25))),dd=base*S.dist,
      yaw=S.view===2?-Math.PI/2:(S.view===1||S.view===3?0:S.yaw),
      pit=S.view===3?Math.PI/2-.0001:(S.view===1||S.view===2?0:S.pitch);
  drawOne(0,0,W,H,yaw,pit,pr,dd);setLabels([]);}
 if(S.loc)drawLoc();else document.getElementById('loclayer').style.display='none';
 requestAnimationFrame(frame);}
function projP(m,p){return [(m[0]*p[0]+m[4]*p[1]+m[8]*p[2]+m[12])/
 (m[3]*p[0]+m[7]*p[1]+m[11]*p[2]+m[15]),
 (m[1]*p[0]+m[5]*p[1]+m[9]*p[2]+m[13])/
 (m[3]*p[0]+m[7]*p[1]+m[11]*p[2]+m[15])];}
function drawLoc(){
 var box=document.getElementById('loclayer');
 if(!window.__LASTMVP__){box.style.display='none';return;}
 var m=window.__LASTMVP__,vp=window.__LASTVP__,W=cv.width,H=cv.height,
     d=Math.min(devicePixelRatio||1,2),S0=GEO.spout;
 var pts=[['P1','根部曲面弧',[Math.cos(0)*S0.ay+S0.yc]],['P2','端口斜切圓心',[S0.cx]],
          ['P3','提梁拱頂',[GEO.archY0+GEO.archH]]];
 /* 三點世界座標一律從 GEO/MESH 實算，不另造相機 */
 var world=[];
 for(var i=0;i<GEO.verts;i++)if(VB[i*7+6]===4&&Math.abs(VB[i*7]-1.0)<.02&&
    Math.abs(VB[i*7+2])<S0.az*.6){world.push(['P1','根部貼合點',
      [VB[i*7],VB[i*7+1],VB[i*7+2]]]);break;}
 world.push(['P2','端口斜切圓心',[S0.cx,S0.cy,0]]);
 for(var j=0;j<GEO.verts;j++)if(VB[j*7+6]===2&&VB[j*7+1]>2.7){world.push(['P3','提梁拱頂',
   [VB[j*7],VB[j*7+1],VB[j*7+2]]]);break;}
 var html='<div class="hd"><b>壺嘴連接處定位 · H</b><br>'+
  '原稿三視逐行讀數 → 模型座標（1u = 237px）<br>'+
  '端口正視 1.2616u / 俯視 1.3671u · 差 0.1055u 照列<br><code>Q</code> 看完整讀數表</div>';
 world.forEach(function(q){var n=projP(m,q[2]),
  sx=((n[0]+1)/2*vp[2]+vp[0])/d,sy=((1-n[1])/2*vp[3]+vp[1])/d;
  if(sx<0||sx>W/d||sy<0||sy>H/d)return;
  html+='<div class="dot" style="left:'+sx.toFixed(1)+'px;top:'+sy.toFixed(1)+'px"></div>'+
    '<div class="tag" style="left:'+sx.toFixed(1)+'px;top:'+sy.toFixed(1)+'px">'+q[0]+' '+q[1]+'</div>';});
 box.innerHTML=html;box.style.display='block';}
resize();addEventListener('resize',resize);requestAnimationFrame(frame);
'''

# A 自检：原样搬 v8.6 的 23 条 ok 断言
AUDIT = r'''
function audit(){
 var r=[],all=true;
 function ok(n,c,d){r.push((c?'<span class="ok">✓</span>':'<span class="no">✗</span>')+' '+n+(d?'  '+d:''));all=all&&c;}
''' + OKS + r'''
 window.__AUDIT__={lines:r,all:all};
 metaLog('自檢 · A（23 條形制詞判據，從 MESH 頂點實算）',r,all);
 toast('A 自檢 '+(all?'全綠':'有紅燈'));
 return all;}
'''
# J 自审：原样搬 v8.6 的 7 步 O/C/V/A/R
META = r'''
async function metaAudit(){
 var L=[],pass=0,tot=0;
 function step(n,o,c,v,a,rv){tot++;if(v)pass++;
  L.push('<b>'+n+'</b>　O '+o+'<br>　C '+c+'<br>　V '+(v?'<span class="ok">✓ 通過</span>':'<span class="no">✗ 未通過</span>')+
   '<br>　A '+a+'<br>　R '+rv+'<br>');}
''' + STEPS + r'''
 window.__META__={pass:pass,tot:tot,lines:L};
 metaLog('元認知日誌 · J 自審 / Y 開關（O→C→V→A→R）',L,pass===tot);
 toast('J 自審 '+pass+'/'+tot);
 return window.__META__;}
'''

JS_TAIL = r'''
function drawRuler(){
 var v=document.getElementById('rulerV');v.innerHTML='';
 for(var i=0;i<=40;i++){var t=document.createElement('div');
  t.className='tk'+(i%5===0?' maj':'');t.style.left=(i*2.5)+'%';
  if(i%5===0){var l=document.createElement('div');l.className='lb';
   l.style.left=(i*2.5)+'%';l.textContent=(i*0.05).toFixed(2);v.appendChild(l);}
  v.appendChild(t);}
 document.getElementById('scale').innerHTML='標尺 · 1u = 237px　|　'+
  '正視殼寬 2.000u / 含提梁全高 2.759u　|　讀數為原稿逐行橫掃，三視不共比例照列';}
function refillRatio(){
 var R=GEO.read,t=document.getElementById('rtab'),rows=[
  ['正視殼寬',R.正视.壳宽px+'px','2.000 u'],['側視殼寬',R.侧视.壳宽px+'px','不共比例 +16.2%'],
  ['俯視外輪廓',R.俯视.宽px+'×'+R.俯视.高px+'px','≈1:1 圓角方'],
  ['提梁拱頂',R.正视.含提梁高px+'px','2.759 u'],
  ['蓋外圈 / 內圓',R.俯视.盖外圈px+' / '+R.俯视.盖内圆直径px+'px','平蓋圓珠鈕'],
  ['流端 x',R.俯视.流端x+'px','端口斜切圓口'],
  ['端口錨（正視/俯視）','1.2616 / 1.3671 u','差 0.1055 u 照列'],
  ['正視投影 MAE','6.43 px','優化前 10.89'],
  ['俯視投影 MAE','9.29 px','已扣 25px 座標平移'],
  ['母線二階差分','6.66e-16','嚴格直紋'],
  ['網格','8552 v / 16752 f','2172 抽稀線']];
 t.innerHTML=rows.map(function(q){return '<tr><td>'+q[0]+'</td><td>'+q[1]+'</td><td>'+q[2]+'</td></tr>';}).join('');
 document.getElementById('rnote').innerHTML='16 條形制詞判據各自從 MESH 頂點實算，'+
  '<b>不併入 Chamfer</b>（'+GEO.chamfer.toFixed(4)+' 只作讀數）。'+
  'Q5 恆紅：selfCertified=false，無外部實機／獨立評審／第三方尺子。';}
function refillInfo(){
 var rows=[['版本','v8.7 经典版 UI × v8.6 几何'],['部件','6'],['顶点',GEO.verts],
  ['四边面',GEO.faces],['抽稀线',GEO.lines],['形制词判据',GEO.formCriteria.length],
  ['A 自检','23'],['J 自审','7'],['Q5','false（恒红）']];
 document.getElementById('ptable').innerHTML=rows.map(function(q){
  return '<tr><td>'+q[0]+'</td><td>'+q[1]+'</td></tr>';}).join('');}
function saveOBJ(){
 var s='# 般若自在烧壶 · v8.7 经典版 UI / v8.6 几何 · 非工程開模圖\n';
 for(var i=0;i<GEO.verts;i++)s+='v '+VB[i*7].toFixed(5)+' '+VB[i*7+1].toFixed(5)+' '+VB[i*7+2].toFixed(5)+'\n';
 for(var i=0;i<TRI.length;i+=3)s+='f '+(TRI[i]+1)+' '+(TRI[i+1]+1)+' '+(TRI[i+2]+1)+'\n';
 var a=document.createElement('a');a.href=URL.createObjectURL(new Blob([s],{type:'text/plain'}));
 a.download='般若自在烧壶_v87.obj';a.click();toast('OBJ 已導出');}
var BTNS=[
 ['拓扑+实体',function(){S.mode=0;}],['纯线框',function(){S.mode=1;}],['素坯实体',function(){S.mode=2;}],
 ['T 三视',function(){S.tri=!S.tri;}],['正视',function(){S.view=1;S.tri=false;}],
 ['侧视',function(){S.view=2;S.tri=false;}],['俯视',function(){S.view=3;S.tri=false;}],
 ['自由',function(){S.view=0;S.tri=false;}],['D 昼夜',function(){S.day=!S.day;document.body.classList.toggle('light',!S.day);}],
 ['R 复位',function(){S.yaw=.42;S.pitch=.12;S.dist=1;S.view=0;S.tri=false;}],
 ['S OBJ',saveOBJ],['A 自检',audit],
 ['P 说明',function(){reveal();S.panel=!S.panel;document.getElementById('info').classList.toggle('hide',!S.panel);}],
 ['O 描边',function(){S.outline=!S.outline;}],['K 铭牌',function(){S.plaque=!S.plaque;}],
 ['W 三态',function(){S.mode=(S.mode+1)%3;}],
 ['L 版式',function(){reveal();S.plate=!S.plate;if(S.plate){S.day=false;document.body.classList.add('light');}}],
 ['U 标尺',function(){reveal();S.ruler=!S.ruler;if(S.ruler){S.day=false;document.body.classList.add('light');}drawRuler();}],
 ['Q 比例表',function(){reveal();S.ratio=!S.ratio;refillRatio();}],
 ['N 净屏',function(){setClean(!S.clean);}],['E 工程三视',function(){setDraft(!S.draft);}],
 ['J 自审',function(){metaAudit();}],
 ['Y 日志',function(){S.metal=!S.metal;document.getElementById('metalog').style.display=S.metal?'block':'none';}],
 ['H 定位',function(){S.loc=!S.loc;if(S.loc){S.view=1;S.tri=false;}}],
 ['空格 自转',function(){S.spin=!S.spin;}],
 ['G 网格',function(){S.wire=!S.wire;}]
];
var bar=document.getElementById('bar');
BTNS.forEach(function(b,i){var e=document.createElement('button');e.textContent=b[0];e.dataset.i=i;
 e.onclick=function(){b[1]();syncBar();};bar.appendChild(e);});
function syncBar(){var bs=bar.children;
 document.getElementById('hd').classList.toggle('dim',S.tri);
 for(var i=0;i<bs.length;i++){var on=(i===0&&S.mode===0)||(i===1&&S.mode===1)||(i===2&&S.mode===2)||
  (i===3&&S.tri)||(i===4&&!S.tri&&S.view===1)||(i===5&&!S.tri&&S.view===2)||
  (i===6&&!S.tri&&S.view===3)||(i===7&&!S.tri&&S.view===0)||
  (i===13&&S.outline)||(i===14&&S.plaque)||(i===15&&S.mode!==0)||(i===16&&S.plate)||
  (i===17&&S.ruler)||(i===18&&S.ratio)||(i===19&&S.clean)||(i===20&&S.draft)||
  (i===22&&S.metal)||(i===23&&S.loc)||(i===24&&S.spin)||(i===25&&S.wire);
  bs[i].classList.toggle('on',!!on);}}
document.addEventListener('keydown',function(e){var k=e.key.toLowerCase();
 if(k==='t')S.tri=!S.tri;
 else if(k==='w')S.mode=(S.mode+1)%3;
 else if(k==='1'){S.view=1;S.tri=false;}else if(k==='2'){S.view=2;S.tri=false;}
 else if(k==='3'){S.view=3;S.tri=false;}else if(k==='0'){S.view=0;S.tri=false;}
 else if(k==='d'){S.day=!S.day;document.body.classList.toggle('light',!S.day);}
 else if(k==='o')S.outline=!S.outline;
 else if(k==='k')S.plaque=!S.plaque;
 else if(k==='g')S.wire=!S.wire;
 else if(k===' ')S.spin=!S.spin;
 else if(k==='r'){S.yaw=.42;S.pitch=.12;S.dist=1;S.view=0;S.tri=false;}
 else if(k==='l'){reveal();S.plate=!S.plate;if(S.plate){S.day=false;document.body.classList.add('light');}}
 else if(k==='u'){reveal();S.ruler=!S.ruler;if(S.ruler){S.day=false;document.body.classList.add('light');}drawRuler();}
 else if(k==='q'){reveal();S.ratio=!S.ratio;refillRatio();}
 else if(k==='n')setClean(!S.clean);
 else if(k==='e')setDraft(!S.draft);
 else if(k==='a')audit();
 else if(k==='j')metaAudit();
 else if(k==='y'){S.metal=!S.metal;document.getElementById('metalog').style.display=S.metal?'block':'none';}
 else if(k==='h'){S.loc=!S.loc;if(S.loc){S.view=1;S.tri=false;}}
 else if(k==='p'){reveal();S.panel=!S.panel;document.getElementById('info').classList.toggle('hide',!S.panel);}
 else if(k==='s')saveOBJ();
 else if(k==='escape'){S.plate=S.ruler=S.ratio=S.loc=false;S.panel=true;
  document.getElementById('info').classList.add('hide');document.getElementById('metalog').style.display='none';S.metal=false;}
 syncBar();});
var drag=false,lx=0,ly=0;
cv.addEventListener('pointerdown',function(e){drag=true;lx=e.clientX;ly=e.clientY;cv.setPointerCapture(e.pointerId);S.spin=false;syncBar();});
cv.addEventListener('pointermove',function(e){if(!drag)return;
 S.yaw+=(e.clientX-lx)*.009;S.pitch=Math.max(-.9,Math.min(.9,S.pitch-(e.clientY-ly)*.006));
 lx=e.clientX;ly=e.clientY;S.view=0;syncBar();});
cv.addEventListener('pointerup',function(){drag=false;});
cv.addEventListener('wheel',function(e){e.preventDefault();
 S.dist=Math.max(.55,Math.min(2.6,S.dist*(1+Math.sign(e.deltaY)*.07)));},{passive:false});
setInterval(function(){if(S.spin)S.yaw+=.005;},16);
syncBar();refillInfo();refillRatio();drawRuler();setClean(S.clean);
'''

HTML = ('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
 '<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">'
 '<title>般若自在烧壶 · 经典版 · 3D 可旋转</title>' + CSS + '</head>' + BODY +
 '<script>' + C_GL + JS_HEAD + C_JUDGE + AUDIT + META + JS_TAIL + '</script></body></html>')
open(OUT,'w',encoding='utf-8').write(HTML)
json.dump({'style':'经典版 UI（用户附 菩提無礙壺_单纯壶版.html CSS 骨架）',
           'geometry':'v8.6 般若自在烧壶（8552v/16752f/2172线，一个顶点未动）',
           'A':23,'J':7,'formCriteria':16,'selfCertified':False,
           'html_md5':hashlib.md5(HTML.encode()).hexdigest()},
          open(os.path.join(HERE,'经典版交付说明.json'),'w',encoding='utf-8'),
          ensure_ascii=False,indent=1)
print('✓ 经典版 HTML %.2f MB'%(os.path.getsize(OUT)/1048576))
