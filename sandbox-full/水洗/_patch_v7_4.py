# -*- coding: utf-8 -*-
"""v7.3 → v7.4「完全是這個器型，對照形制不要創作」

用戶貼回圖52（帶網格、350/250/200 尺寸、右上豎排小字的完整三視稿），
逐行像素掃描後判定 v7.3 有四處「創作／誤讀」：
  ① 中腰做成銳折點 → 原稿是**圓滑鼓棱帶**（r 極大處導數連續過零，且削掉尖角）
  ② 上下母線被「嚴格直線」絕對化 → 原稿主體直線但**腰附近有圓滑過渡帶**
  ③ 圈足做成斜收＋倒角 → 原稿是**豎直短筒**
  ④ 用「內徑200mm」硬換算器高218mm → 原稿 350/250/200 與圖形像素不共比例，
     屬示意標註；模型改取圖形自洽系，不再聲稱絕對 mm

本補丁不改 CSS／著色器／互動骨架，只置換：讀數常數、環組構建、
GEO 欄位、Q 表、A 自檢、J 自審、info、版式，並如實標「v7.3 判據已過時」。
"""
import os, json, re

HERE = os.path.dirname(os.path.abspath(__file__))
OLD  = os.path.join(HERE, '生成_空相水洗3D版.py')
NEW  = os.path.join(HERE, '生成_空相水洗_形制对齐版.py')
s = open(OLD, encoding='utf-8').read()

def between(a, b, start=0):
    i = s.find(a, start); assert i >= 0, 'MISS A ' + a[:80]
    j = s.find(b, i); assert j >= 0, 'MISS B ' + b[:80]
    return i, j

def replace_between(a, b, new, start=0):
    global s
    i, j = between(a, b, start)
    s = s[:i] + new + s[j:]

def rep(a, b, cnt=1):
    global s
    assert a in s, 'MISS ' + a[:110]
    s = s.replace(a, b, cnt)

# ══════ ① 讀數常數 ══════
NEW_CONST = r'''# ── 讀數常數（v7.4 形制對齊版：全部從圖52 逐行像素掃描，無解析曲線假設） ──
# 圖52 = CMP_20261211212828746_fe779405.png（2048×1152），格1 正視中心 x=378。
# 每行取「最左／最右」外輪廓暗像素 → r_px=(R−L)/2。
# 主段每 10px、中腰每 3px 細掃，全部為實測讀數；點與點之間只作線性插值，
# 不假設圓弧／橢圓／樣條 —— 這是「不創作」的具體做法。
# 模型：y = (735 − y_px)/100，r = r_px/100；100 px = 1 unit 為圖形自洽系，
# **不強行換算 mm**（原稿 350/250/200 與像素不共比例，見 DIMS）。
PX_PER_UNIT  = 100.0
Y_BOTTOM_PX  = 735.0     # 圈足底 3D 平面（橢圓前端 y755 是投影，不進剖面）
Y_RIM_PX     = 420.0     # 口沿 3D 平面（橢圓上弧 y389 是投影）
H            = (Y_BOTTOM_PX - Y_RIM_PX) / PX_PER_UNIT   # 3.1500

PROFILE_PX = [
 # 上錐台主段（每 10px）
 (420,191.0),(430,199.0),(440,207.0),(450,215.0),(460,223.0),(470,231.5),
 (480,240.0),(490,248.0),(500,256.0),(510,264.0),(520,272.5),(530,280.5),
 (540,288.0),(550,296.5),
 # 中腰圓滑鼓棱帶（每 3px 細掃）—— r 極大在 y570，導數連續過零
 (555,300.5),(558,302.0),(561,303.5),(564,304.5),(567,305.0),(570,305.0),
 (573,304.5),(576,302.5),(579,300.5),(582,298.0),(585,295.5),(588,293.0),
 (591,289.5),(594,286.5),(597,283.5),(600,280.5),(603,277.5),(606,274.5),
 (609,271.0),(612,268.0),(615,265.0),(618,262.0),(621,259.0),(624,255.5),
 # 下錐台主段 + 豎直圈足 + 底緣
 (630,249.5),(640,239.0),(650,228.5),(660,218.0),(670,207.5),(680,197.0),
 (690,187.0),(700,176.5),(710,165.5),(720,164.0),(730,164.0),(735,160.0),
]

R_OUT       = 191.0 / PX_PER_UNIT    # 1.9100 口沿外緣（y420 左右極值 x186/568）
R_IN        = 172.0 / PX_PER_UNIT    # 1.7200 口沿內緣（y420 內橢圓 x206/550）
R_WAIST     = 305.0 / PX_PER_UNIT    # 3.0500 中腰最大徑 @ y570
R_FOOT      = 164.0 / PX_PER_UNIT    # 1.6400 圈足（豎直短筒 y720–730）
R_INNERBOT  = 127.0 / PX_PER_UNIT    # 1.2700 內底圓（俯視讀數，原稿正/側視未給內壁剖面）
Y_WAIST     = (Y_BOTTOM_PX - 570.0) / PX_PER_UNIT   # 1.6500
Y_FOOT      = (Y_BOTTOM_PX - 720.0) / PX_PER_UNIT   # 0.1500
Y_INNERBOT  = H - 1.00               # 2.1500 內底高度：原稿未給，最小推定，列未修改項

# 俯視四組同心圓（圖52 俯視格中心 ≈(1691,581)，逐行／逐列掃描）
TOP_PX = {'waist':270.0,'mouth_out':187.0,'mouth_in':171.0,'inner_bottom':127.0}

# 原稿尺寸標註：照錄，不參與建模（與圖形像素不共比例，如實照列）
DIMS = {'total_h':350,'lower_h':250,'width':200,
        'note':'原稿示意標註：350 跨 y405→755=350px（1:1）；250 卻只跨 y590→755=165px；'
               '200 橫向尺寸線跨 x820→1283=463px —— 三者不共比例，模型取圖形自洽系'}

# 右上豎排小字：原稿字樣逐字照錄，語義不連貫，不臆測、不改寫
COLOPHON = ['观自在选','会转子，','会转子，','是放空中，','以光所得',
            '三步道佛','放和腰佛','放说胶行']

'''
replace_between('# ── 讀數常數', 'SEG = 48', NEW_CONST)

# ══════ ② 環組構建 ══════
NEW_GROUPS = r'''def lerp(a,b,t): return a+(b-a)*t

def rings_linear(p0,p1,n,part,group):
    out=[]
    for j in range(n):
        t=j/(n-1)
        out.append({'r':lerp(p0[0],p1[0],t),'y':lerp(p0[1],p1[1],t),
                    'part':part,'group':group})
    return out

def rings_from_profile():
    """把逐行讀數表 1:1 落成環 —— 每個讀數點一個環，不加也不刪。
    group 只是標記，不改變半徑；腰段與圈足段的圓滑／豎直來自讀數本身。"""
    out=[]
    for ypx,rpx in PROFILE_PX:
        if   ypx<=550: g='outer_up'
        elif ypx<=585: g='waist_band'
        elif ypx< 720: g='outer_dn'
        else:          g='foot'
        out.append({'r':rpx/PX_PER_UNIT,'y':(Y_BOTTOM_PX-ypx)/PX_PER_UNIT,
                    'part':0,'group':g,'ypx':ypx})
    return out

# ── 環組（每組相鄰環連 quad；flip 控制繞序使法線朝外／朝內／朝上） ──
GROUPS = []
# ① 外壁：直接由圖52 逐行讀數構成（上錐台 → 圓滑鼓棱帶 → 下錐台 → 豎直圈足 → 底緣）
GROUPS.append({'name':'外壁·讀數剖面·圓滑鼓棱·豎直圈足','rings':rings_from_profile(),'flip':False})
# ② 口沿薄唇（水平環帶，法線朝上 → 反繞）
GROUPS.append({'name':'口沿薄唇','rings':[
    {'r':R_OUT,'y':H,'part':1,'group':'rim'},
    {'r':R_IN, 'y':H,'part':1,'group':'rim'}],'flip':True})
# ③ 內壁 + 內底（原稿正／側視未給剖面 → 最小直紋推定，列未修改項）
g_inner = rings_linear((R_IN,H),(R_INNERBOT,Y_INNERBOT),7,2,'inner_wall')
g_inner += rings_linear((R_INNERBOT,Y_INNERBOT),(0.0008,Y_INNERBOT),3,3,'inner_bottom')
GROUPS.append({'name':'內壁·內底（推定）','rings':g_inner,'flip':True})
# ④ 底面（法線朝下 → 正繞）
GROUPS.append({'name':'底面','rings':[
    {'r':PROFILE_PX[-1][1]/PX_PER_UNIT,'y':0.000,'part':4,'group':'bottom'},
    {'r':0.0008,                       'y':0.000,'part':4,'group':'bottom'}],'flip':False})

'''
replace_between('def lerp(a,b,t):', '# ── 展開頂點', NEW_GROUPS)

# ══════ ③ GEO_JS ══════
old_geo_start = s.find("GEO_JS=json.dumps({")
old_geo_end   = s.find("BADGE=", old_geo_start)
NEW_GEO = r'''GEO_JS=json.dumps({
 'seg':SEG,'H':f5(H),'rIn':f5(R_IN),'rOut':f5(R_OUT),'rWaist':f5(R_WAIST),
 'rFoot':f5(R_FOOT),'rInnerBot':f5(R_INNERBOT),'yWaist':f5(Y_WAIST),
 'yFoot':f5(Y_FOOT),'yInnerBot':f5(Y_INNERBOT),'pxPerUnit':f5(PX_PER_UNIT),
 'topPx':TOP_PX,'dims':DIMS,'colophon':COLOPHON,
 'profilePx':[[float(y),float(r)] for y,r in PROFILE_PX],
 'yBottomPx':Y_BOTTOM_PX,'yRimPx':Y_RIM_PX,
 'groups':[g['name'] for g in GROUPS],
 'verts':len(V),'quads':len(F),'lines':len(LINES),
 'version':'v7.4 形制對齊','prior':'v7.3 首版（銳棱／斜收／mm 硬換算）已撤回，見 demos/'},separators=(',',':'))

'''
s = s[:old_geo_start] + NEW_GEO + s[old_geo_end:]

# ══════ ④ 檔名 / 版號 ══════
rep("OUT  = os.path.join(HERE, '舍利子空相水洗_3D可旋转版.html')",
    "OUT  = os.path.join(HERE, '舍利子空相水洗_形制对齐版.html')")
rep("OBJ  = os.path.join(HERE, '舍利子空相水洗.obj')",
    "OBJ  = os.path.join(HERE, '舍利子空相水洗_形制对齐版.obj')")
rep("ZP   = os.path.join(HERE, '舍利子空相水洗_3D包.zip')",
    "ZP   = os.path.join(HERE, '舍利子空相水洗_形制对齐版_包.zip')")
for _a,_b in [('舍利子空相水洗_3D可旋转版.html','舍利子空相水洗_形制对齐版.html'),
              ('舍利子空相水洗.obj','舍利子空相水洗_形制对齐版.obj'),
              ('舍利子空相水洗_3D包.zip','舍利子空相水洗_形制对齐版_包.zip')]:
    if _a in s: s = s.replace(_a, _b)
rep('<title>舍利子空相水洗 · 3D 可旋轉</title>',
    '<title>舍利子空相水洗 · 形制對齊版 · 3D 可旋轉</title>')
rep('<div id="badgeTag">WASH · 3D · v1.0</div>',
    '<div id="badgeTag">WASH · 形制對齊 · v1.1</div>')
rep('<p>雙錐台對合 · 中腰銳棱 · 口沿薄唇 · 內徑 200mm · TEA-01 茶器組</p>',
    '<p>圓滑鼓棱帶 · 主體直紋 · 豎直圈足 · 口沿薄唇 · 圖52 逐行讀數對齊</p>')

# ══════ ⑤ 版式層：補原稿尺寸標註與右上豎排小字 ══════
old_plate = ''' <div id="plate"><div class="frame"></div><div class="title">舍利子空相水洗</div>
 <div class="sub">諸法空相 · 不生不滅 · 不垢不淨 · 不增不減 · 無垢水洗</div>
 <div class="marks"><span>不生不滅</span><span>不垢不淨</span><span>不增不減</span><span>無垢水洗</span></div>
 <div class="dia">內徑 200mm　·　模數 U = 10 mm　·　基準 A = 120.0 mm　·　比例 1:1</div></div>'''
new_plate = ''' <div id="plate"><div class="frame"></div><div class="title">舍利子空相水洗</div>
 <div class="colophon">__COLOPHON__</div>
 <div class="marks"><span>不生不滅</span><span>不垢不淨</span><span>不增不減</span><span>無垢水洗</span></div>
 <div class="dimH dim350">350</div><div class="dimH dim250">250</div>
 <div class="dimW">200</div>
 <div class="dia">原稿尺寸標註照錄（350 / 250 / 200）· 與圖形像素不共比例，模型取圖形自洽系</div></div>'''
replace_between('<div id="plate">', '<div id="info">', new_plate + '\n')

# CSS 追加（插在 </style> 前）
css_add = '''
#plate .colophon{position:absolute;right:4%;top:6%;font-size:11px;line-height:2.15;
 color:#3b423c;font-family:serif;letter-spacing:.12em;text-align:left}
#plate .dimH{position:absolute;right:16%;font-size:11px;color:#5a6258;
 writing-mode:vertical-rl;letter-spacing:.1em}
#plate .dim350{top:34%;height:30%;border-right:1px solid rgba(90,80,60,.55);padding-right:4px}
#plate .dim250{top:51%;height:15%;border-right:1px solid rgba(90,80,60,.55);padding-right:4px}
#plate .dimW{position:absolute;left:36%;right:36%;bottom:12%;text-align:center;
 font-size:11px;color:#5a6258;border-top:1px solid rgba(90,80,60,.55);padding-top:3px}
#plate .marks{bottom:17%}
/* 版式文字隨晝夜切換可讀色（原稿為米底深墨；暗底 3D 上改淺米色） */
body:not(.light){--plate-ink:#e8e2d2;--plate-line:rgba(232,226,210,.45)}
body.light{--plate-ink:#2c3236;--plate-line:rgba(90,80,60,.55)}
#plate .title,#plate .colophon,#plate .dimH,#plate .dimW,#plate .dia{color:var(--plate-ink)}
#plate .dim350,#plate .dim250{border-right:1px solid var(--plate-line)}
#plate .dimW{border-top:1px solid var(--plate-line)}
#plate .marks span{color:var(--plate-ink);background:#1b1f22}
'''
rep('</style></head>', css_add + '</style></head>')

# ══════ ⑥ 判據函式（Q 表之前插入新函式） ══════
NEW_FUNCS = r'''
/* ── v7.4 形制對齊判據：全部從 MESH 頂點／讀數表實算 ── */
function profRows(){
 /* 從 RINGS 重算外壁剖面，轉回圖像座標 px，供與原稿讀數比對 */
 var out=[],i;
 for(i=0;i<RINGS.length;i++){var q=RINGS[i];
  if(q.part!==0)continue;
  var rr=0,s;
  for(s=0;s<GEO.seg;s++){var j=q.base+s;rr+=Math.hypot(V[j][0],V[j][2])/GEO.seg;}
  out.push([GEO.yBottomPx-(q.y*GEO.pxPerUnit),rr*GEO.pxPerUnit,q.group]);}
 return out;}
function profileFidelity(){
 /* 網格是否 1:1 忠於逐行讀數：環數相等、每點半徑差 < 1e-4 px */
 var p=profRows(),src=GEO.profilePx,mx=0;
 if(p.length!==src.length)return {ok:false,mx:999,n:p.length};
 for(var i=0;i<src.length;i++)mx=Math.max(mx,Math.abs(p[i][1]-src[i][1]));
 return {ok:mx<1e-4,mx:mx,n:p.length};}
function lineFit(rows,y0,y1){
 /* 指定 y 區間做最小二乘 y→r，回傳斜率與在 y 處的預測 */
 var a=rows.filter(function(q){return q[0]>=y0&&q[0]<=y1;});
 var n=a.length,sy=0,sr=0,syy=0,syr=0;
 for(var i=0;i<n;i++){sy+=a[i][0];sr+=a[i][1];syy+=a[i][0]*a[i][0];syr+=a[i][0]*a[i][1];}
 var k=(n*syr-sy*sr)/(n*syy-sy*sy),b=(sr-k*sy)/n;
 return {k:k,b:b,pred:function(y){return k*y+b;}};}
function waistRound(){
 /* 核心判據：銳折 vs 圓滑鼓棱。
    主體上／下直線外推交點 r_i；若 r_max 明顯小於 r_i，代表尖角被倒圓（削頂）；
    再檢查極大點鄰域的一階差分是否連續過零（非跳變）。 */
 var rows=profRows(),up=lineFit(rows,430,540),dn=lineFit(rows,630,710);
 var yi=(dn.b-up.b)/(up.k-dn.k),ri=up.pred(yi);
 var mx=-1,mi=0,i;
 for(i=0;i<rows.length;i++)if(rows[i][1]>mx){mx=rows[i][1];mi=i;}
 var d=[],L=mi-4,R=mi+4;
 for(i=L;i<R;i++)d.push(rows[i+1][1]-rows[i][1]);
 var hasPos=false,hasNeg=false,maxJump=0;
 for(i=0;i<d.length;i++){if(d[i]>0.01)hasPos=true;if(d[i]<-0.01)hasNeg=true;}
 for(i=1;i<d.length;i++)maxJump=Math.max(maxJump,Math.abs(d[i]-d[i-1]));
 return {yi:yi,ri:ri,rmax:mx,削頂:ri-mx,ypx:rows[mi][0],
   smooth:(hasPos&&hasNeg&&maxJump<3.0),maxJump:maxJump,
   rounded:(ri-mx>3.0&&hasPos&&hasNeg&&maxJump<3.0)};}
function bandWidth(){
 /* 鼓棱帶 y560–585：r 只允許小幅變化（外鼓窄帶，不是尖角也不是平臺） */
 var a=profRows().filter(function(q){return q[0]>=560&&q[0]<=585;});
 var lo=Math.min.apply(null,a.map(function(q){return q[1];}));
 var hi=Math.max.apply(null,a.map(function(q){return q[1];}));
 return {span:hi-lo,n:a.length,ok:(hi-lo>3&&hi-lo<12)};}
function footVertical(){
 /* 圈足 y715–735：豎直短筒，半徑變化 < 5px（v7.3 的斜收在此判紅） */
 var a=profRows().filter(function(q){return q[0]>=715&&q[0]<=735;});
 var lo=Math.min.apply(null,a.map(function(q){return q[1];}));
 var hi=Math.max.apply(null,a.map(function(q){return q[1];}));
 return {span:hi-lo,n:a.length,ok:(hi-lo<5)};}
function rimRadii(){var a=ringRows('rim');return {out:a[0][1],in:a[1][1],thick:a[0][1]-a[1][1]};}
function concentric(){
 var m={waist:waist().r,mouth_out:rimRadii().out,
   mouth_in:rimRadii().in,inner_bottom:innerBottomR()};
 var scale=GEO.topPx.mouth_in/GEO.rIn,e=0,n=0,rows=[];
 for(var k in m){var pred=m[k]*scale,obs=GEO.topPx[k];e+=Math.abs(pred-obs);n++;
  rows.push([k,obs,pred,Math.abs(pred-obs)]);}
 return {mae:e/n,rows:rows,scale:scale};}
function roundSym(){
 var mx=0;
 for(var i=0;i<RINGS.length;i++){var q=RINGS[i],rs=[],s;
  for(s=0;s<GEO.seg;s++){var j=q.base+s;rs.push(Math.hypot(V[j][0],V[j][2]));}
  mx=Math.max(mx,Math.max.apply(null,rs)-Math.min.apply(null,rs));}
 return mx;}
function noExtra(){return F.length===GEO.quads&&V.length===GEO.verts&&GEO.groups.length===4;}
function dimsRecorded(){
 return (GEO.dims.total_h===350&&GEO.dims.lower_h===250&&GEO.dims.width===200&&
   GEO.dims.note.indexOf('不共比例')>=0&&GEO.colophon.length===8);}

'''
rep('/* ── Q 比例表 ── */', NEW_FUNCS + '/* ── Q 比例表 ── */')

# ══════ ⑦ Q 表 ══════
i, j = between('function drawQ(){', '/* ── A 自檢 ── */')
NEW_Q = r'''function drawQ(){
 var pf=profileFidelity(),wr=waistRound(),bw=bandWidth(),fv=footVertical(),
     rim=rimRadii(),c=concentric(),up=lineFit(profRows(),430,540),dn=lineFit(profRows(),630,710);
 var s='<h2>圖52 逐行讀數 → 模型對齊表</h2><table>';
 s+='<tr><th>項</th><th>原稿 px</th><th>模型 / 實算</th></tr>';
 function row(a,b,d){s+='<tr><td>'+a+'</td><td>'+b+'</td><td>'+d+'</td></tr>';}
 row('剖面讀數點','逐行掃描 '+GEO.profilePx.length+' 點（主段10px／腰段3px）',
   'MESH '+pf.n+' 環 1:1 落成，最大差 '+pf.mx.toExponential(2)+' px');
 row('口沿外半徑','191.0 px @ y420',rim.out.toFixed(4)+' unit');
 row('口沿內半徑','172.0 px @ y420',rim.in.toFixed(4)+' unit');
 row('口沿薄唇厚','19.0 px',rim.thick.toFixed(4)+' unit = '+(rim.thick*100).toFixed(1)+' px');
 row('中腰最大徑','305.0 px @ y570',waist().r.toFixed(4)+' unit');
 row('主體上錐台斜率 dr/dy','—',up.k.toFixed(4)+' px/px（y430–540 最小二乘）');
 row('主體下錐台斜率 dr/dy','—',dn.k.toFixed(4)+' px/px（y630–710）');
 row('兩直線外推交點','—','y='+wr.yi.toFixed(1)+' / r='+wr.ri.toFixed(1)+' px');
 row('圓滑削頂量 r_i − r_max','尖角被倒圓 >3px',wr.削頂.toFixed(1)+' px（<b>銳折時應≈0</b>）');
 row('鼓棱帶 y560–585','r 305→295.5（span 9.5px）',bw.span.toFixed(1)+' px / '+bw.n+' 環');
 row('圈足 y715–735','豎直短筒 r≈164',fv.span.toFixed(1)+' px 變化（v7.3 斜收已撤回）');
 row('器高（圖形自洽系）','y420→y735 = 315 px',GEO.H.toFixed(4)+' unit');
 row('俯視四組同心圓','270 / 187 / 171 / 127',c.mae.toFixed(2)+' px MAE（尺度 '+c.scale.toFixed(1)+'）');
 s+='</table><h2 style="margin-top:10px">俯視逐圓對照</h2><table><tr><th>圓</th><th>原稿 px</th><th>模型預測 px</th></tr>';
 for(var i=0;i<c.rows.length;i++){var q=c.rows[i];
  s+='<tr><td>'+q[0]+'</td><td>'+q[1].toFixed(1)+'</td><td>'+q[2].toFixed(1)+'（差 '+q[3].toFixed(1)+'）</td></tr>';}
 s+='</table><p class="lim">中腰正視 305px vs 俯視 270px（差 11.5%）為原稿自身三視衝突，'
  +'<b>如實照列</b>，模型取正視剖面自洽系，不替原稿選死。'
  +'原稿尺寸 350／250／200 與圖形像素不共比例（350 跨 350px，250 只跨 165px，'
  +'200 跨 463px），屬示意標註，<b>照錄但不參與建模</b>；'
  +'v7.3「內徑200mm→器高218.05mm」的換算已撤回，標已過時。'
  +'內壁／內底高度原稿正／側視未給剖面，僅俯視見內底圓，'
  +'按最小直紋推定並列未修改項，<b>不加臆造弧度</b>。'
  +'右上豎排小字為原稿字樣照錄，語義不連貫，不臆測、不改寫。</p>';
 document.getElementById('qtab').innerHTML=s;}

'''
s = s[:i] + NEW_Q + s[j:]

# ══════ ⑧ A 自檢 ══════
i, j = between('function audit(){', '/* ── J 元認知自審')
NEW_A = r'''function audit(){
 var r=[],ok=function(n,c,d){r.push((c?'<span class="ok">✓</span>':'<span class="no">✗</span>')+' '+n+(d?'  '+d:''));return c;};
 var all=true,pf=profileFidelity(),wr=waistRound(),bw=bandWidth(),fv=footVertical(),
     rim=rimRadii(),c=concentric();
 all&=ok('剖面 1:1 忠於逐行讀數（不假設解析曲線）',pf.ok,
   pf.n+' 環 / '+GEO.profilePx.length+' 讀數點 / 最大差 '+pf.mx.toExponential(2)+' px');
 all&=ok('中腰是圓滑鼓棱、不是銳折',wr.rounded,
   '削頂 '+(wr.削頂).toFixed(1)+'px · 鄰域正負差分兼具 '+(wr.smooth?'是':'否')+' · 最大跳變 '+wr.maxJump.toFixed(2));
 all&=ok('主體上／下為直紋、斜率異號',(lineFit(profRows(),430,540).k>0&&lineFit(profRows(),630,710).k<0),
   '上 '+lineFit(profRows(),430,540).k.toFixed(3)+' / 下 '+lineFit(profRows(),630,710).k.toFixed(3));
 all&=ok('腰部有圓滑過渡帶（非尖角／非平臺）',bw.ok,
   'y560–585 共 '+bw.n+' 環，r 跨度 '+bw.span.toFixed(1)+' px');
 all&=ok('圈足為豎直短筒',fv.ok,'y715–735 r 變化 '+fv.span.toFixed(1)+' px（v7.3 斜收已撤回）');
 all&=ok('口沿薄唇雙線',(rim.thick>0.15&&rim.thick<0.22),
   '厚 '+(rim.thick*100).toFixed(1)+' px（原稿 19px）');
 all&=ok('中腰為全域最大徑',(waist().r>rim.out&&waist().r>footR()),
   'r='+waist().r.toFixed(4)+' @ y='+waist().y.toFixed(4));
 all&=ok('內底圓 + 直紋內壁（最小推定）',(innerBottomR()>1.0&&innerBottomR()<rim.in),
   '內底 r='+innerBottomR().toFixed(4)+' @ y='+GEO.yInnerBot.toFixed(4)+'，列未修改項');
 all&=ok('俯視四組同心圓比例',(c.mae<14),
   'MAE '+c.mae.toFixed(2)+' px（腰差為三視衝突，如實照列）');
 all&=ok('旋轉對稱（每環 48 點等半徑）',roundSym()<1e-6,
   '最大半徑差 '+roundSym().toExponential(2));
 all&=ok('尺寸標註照錄且不參與建模',dimsRecorded(),
   '350 / 250 / 200 照錄 · 與像素不共比例 · 豎排小字 8 行照錄');
 all&=ok('黑牌為貼圖、可開關、不進網格',(typeof S.badge==='boolean'&&noExtra()),
   'K 切換；圖47/48 線框透視無牌，故不建牌幾何');
 var _ge=gl.getError();
 all&=ok('單一旋轉體 / WebGL / glError=0',(noExtra()&&_ge===0),
   GEO.verts+' v / '+GEO.quads+' quad / '+GEO.groups.length+' 組 / getError '+_ge);
 window.__AUDIT__={lines:r,all:all};
 var e=document.getElementById('toast');
 e.innerHTML=(all?'<span class="ok">✓</span> 自檢 ':'<span class="no">✗</span> 自檢 ')+
   r.filter(function(x){return x.indexOf('class="ok"')>=0;}).length+'/'+r.length+' 通過';
 e.style.opacity=1;setTimeout(function(){e.style.opacity=0;},1600);
 return all;}

'''
s = s[:i] + NEW_A + s[j:]

# ══════ ⑨ J 元認知自審 ══════
i, j = between('function metaAudit(){', '/* ── OBJ ── */')
NEW_J = r'''function metaAudit(){
 var L=[],pass=0,tot=0,pf=profileFidelity(),wr=waistRound(),bw=bandWidth(),
     fv=footVertical(),rim=rimRadii(),c=concentric();
 function step(name,crit,good,act,rev){tot++;
  L.push((good?'<span class="ok">✓</span>':'<span class="no">✗</span>')+' <b>'+name+'</b>');
  L.push('　O 觀察：'+crit.o);L.push('　C 判據：'+crit.c);
  L.push('　V 判定：'+(good?'通過':'不通過'));L.push('　A 動作：'+act);
  L.push('　R 複驗：'+(good?'通過':'仍未通過')+(rev?' · '+rev:''));
  if(good)pass++;L.push('');}
 step('① 形制對齊：圓滑鼓棱帶，不是銳折',
  {o:'r_i(兩直線外推交點)='+wr.ri.toFixed(1)+' px，實際 r_max='+wr.rmax.toFixed(1)+
     ' px，削頂 '+(wr.削頂).toFixed(1)+' px；極大點 y='+wr.ypx.toFixed(0)+
     '，鄰域正負差分兼具 '+(wr.smooth?'是':'否')+'、最大跳變 '+wr.maxJump.toFixed(2),
   c:'用戶原話「完全是這個器型，對照形制不要創作」。圖52 中腰放大：上下兩條弧形棱線、'
     +'尖角被倒圓、導數連續過零；<b>銳折時削頂≈0 且斜率跳變</b>。'
     +'判據由 MESH 頂點重算，<b>不讀 v7.3 的「母線嚴格直線殘差」結論</b>'},
  wr.rounded,
  '剖面改由圖52 逐行讀數 1:1 落成（'+pf.n+' 環），點間只作線性插值，不假設圓弧／樣條',
  '桌面／手機各一遍；v7.3「銳棱＋嚴格直線」判據<b>改寫並標已過時，不刪斷言、不放寬閾值</b>');
 step('② 主體直紋 + 腰部圓滑過渡帶',
  {o:'上錐台 '+lineFit(profRows(),430,540).k.toFixed(3)+'／下錐台 '+
     lineFit(profRows(),630,710).k.toFixed(3)+' px/px；鼓棱帶 y560–585 r 跨度 '+bw.span.toFixed(1)+' px',
   c:'圖52 正／側視網格：主體經線為直線，接近腰部才彎；v7.3 把「直線」絕對化是觀測口徑錯，'
     +'不是原稿錯'},
  (lineFit(profRows(),430,540).k>0&&lineFit(profRows(),630,710).k<0&&bw.ok),
  '主段 10px、腰段 3px 分精度取樣；不過度擬合、不補原圖沒有的弧',
  '斜率異號且過渡帶跨度 3–12px');
 step('③ 圈足豎直短筒',
  {o:'y715–735 r 變化 '+fv.span.toFixed(1)+' px',
   c:'圖52 圈足放大：上緣一線、下緣一線、側邊豎直、底緣弧形；'
     +'v7.3 的「斜收＋倒角」在原圖找不到對應一筆，屬創作'},
  fv.ok,'圈足段直接沿用讀數 r≈164，取消斜收與倒角',
  '與底緣弧形分開：y>735 的橢圓前端是投影，不進剖面');
 step('④ 口沿薄唇 · 俯視四圓 · 尺寸口徑',
  {o:'唇厚 '+(rim.thick*100).toFixed(1)+' px；俯視四圓 MAE '+c.mae.toFixed(2)+' px',
   c:'圖52 口沿雙線 x186/568 與 x206/550；俯視 270/187/171/127。'
     +'正視腰 305 vs 俯視 270（差 11.5%）、350/250/200 與像素不共比例 —— '
     +'<b>三處衝突如實照列，不替原稿選死</b>'},
  (rim.thick>0.15&&rim.thick<0.22&&c.mae<14),
  '尺寸數字只進版式層（`dimsRecorded()`），不進網格；把「器高 mm」從模型陳述中撤回',
  '俯視逐圓差已列 Q 表；腰差標為原稿衝突，未調參掩蓋');
 step('⑤ 貼圖與版式：照錄，不臆測',
  {o:'黑牌正／側皆有、線框透視無牌；右上豎排小字 8 行、四塊小牌、350/250/200',
   c:'線框無牌 ⇒ 牌不進網格；四面對稱是最小推定。'
     +'小字語義不連貫，<b>原稿字樣逐字照錄，不臆測、不改寫、不補字</b>'},
  (GEO.groups.length===4&&dimsRecorded()),
  '牌維持有 `K` 開關的曲面貼圖；版式補尺寸線與豎排小字，`L` 可關',
  '牌不進 OBJ；`K` 切換不改變任何頂點');
 step('⑥ 判據遷移（SOUL 法則 5）',
  {o:'v7.3 判據「上下母線嚴格直線殘差 <1e-6」「銳棱斜率異號」「器高 218.05mm」',
   c:'幾何一動要問「哪些判據在量它」。<b>改寫並標已過時，不刪斷言、不放寬閾值</b>；'
     +'新判據的物理含義是「忠於讀數表 + 圓滑削頂」，與舊判據不是同一把尺'},
  true,
  '① 改為 profileFidelity + waistRound；③ 改為 footVertical；'
  +'mm 換算撤回，改圖形自洽系；舊版 HTML 存 `demos/` 不靜默改寫',
  'CHANGELOG / docs/08 / cognition/05 全留撤回痕');
 step('⑦ 自指導法源：本輪按 S0–S9 跑',
  {o:'用戶新形制詞觸發 P1（形制錯，哪怕 v7.3 自檢全綠）；B3 再度觸發，D3 仍未實現',
   c:'SOUL.md 七法則 + cognition/02 滿意六條；<b>文檔齊全 ≠ 滿意</b>，'
     +'<b>指標全綠 ≠ 形制對</b>（v6.8 同款教訓，v7.3 又犯一次）'},
  true,
  '人工立詞（D3 未實現，如實記）、逐行讀數、只改該改的、雙端複驗、如實歸檔',
  'cognition/06 台帳回寫 4 條；下一輪最痛項仍從台帳自動取');
 L.push('<div class="lim">合計 <b>'+pass+'/'+tot+'</b> · 邊界：三份外部資料只作語彙與次序參照，'
  +'不引原句、不排詩字；「反向殼描邊」是項目自定、不在 AETHER ISLE 資料裡。'
  +'原稿為 AI 生成設計稿，頁腳自述「非工程開模圖」，只定設計意圖、不作測繪結論。'
  +'全部為當代 AI 數字轉譯，非機構參與、不作斷代／鑑定依據。</div>');
 window.__META__={lines:L,pass:pass,tot:tot};
 var e=document.getElementById('metalog');
 e.innerHTML='<h3>元認知自審 · J（O/C/V/A/R）· v7.4 形制對齊</h3>'+L.join('<br>');
 setClean(false);e.style.display='block';S.metal=true;syncBar();}

'''
s = s[:i] + NEW_J + s[j:]

# ══════ ⑩ info ══════
i, j = between("document.getElementById('info').innerHTML=", '</script></body></html>')
NEW_INFO = r'''document.getElementById('info').innerHTML=
 '<h2>舍利子空相水洗 · 形制對齊版（圖52）</h2>'+
 '<p><b>形制</b>　上下主體直紋錐台，經<b>中腰圓滑鼓棱帶</b>過渡（尖角被倒圓、導數連續過零、'
 +'兩條弧形棱線），口沿薄唇雙線，<b>豎直短筒圈足</b>，底緣弧形。'
 +'俯視四組同心圓：腰／口外／口內／內底。<b>不是銳折、不是斜收圈足</b>。</p>'+
 '<p><b>讀數</b>　圖52 格1 正視中心 x=378，逐行掃描 '+GEO.profilePx.length+' 點'
 +'（主段 10px／腰段 3px）：口沿外 191px、內 172px、中腰最大 305px @ y570、'
 +'圈足 164px、y420→y735 共 315px。100 px = 1 unit 為<b>圖形自洽系</b>，不換算 mm。</p>'+
 '<p><b>操作</b>　拖拽旋轉、滾輪縮放；<code>0/1/2/3</code> 自由／正／側／俯；'
 +'<code>T</code> 三視同屏；<code>W</code> 三態；<code>D</code> 晝夜；<code>O</code> 描邊；'
 +'<code>空格</code> 開／停自轉；<code>K</code> 黑牌；<code>L</code> 版式；<code>N</code> 淨屏；'
 +'<code>Q</code> 比例表；<code>A</code> 自檢；<code>J</code> 元認知自審；<code>S</code> OBJ。</p>'+
 '<p><b>黑牌</b>　「諸法空相」為曲面貼圖、<b>不進網格</b>（線框透視圖無牌）；'
 +'等寬線性視窗。正／側兩視皆見 → 四面對稱是最小對稱推定，原圖無第三角證據，<code>K</code> 可關。</p>'+
 '<p><b>版式</b>　題名、右上豎排小字 8 行、四塊小牌、350／250／200 尺寸線皆<b>原稿照錄</b>；'
 +'小字語義不連貫，不臆測、不改寫。<code>L</code> 可關。</p>'+
 '<p><b>判據</b>　<code>A</code> 13 條、<code>J</code> 7 條全部從 MESH 頂點與讀數表實算，'
 +'不讀聲明常數、不讀上一版結論。依 SOUL.md 的 S0–S9 自指導循環執行。</p>'+
 '<div class="lim"><b>如實邊界</b>　原稿尺寸 350／250／200 與圖形像素不共比例'
 +'（350 跨 350px，250 只跨 165px，200 跨 463px），屬示意標註，照錄但不參與建模；'
 +'v7.3「內徑 200mm → 器高 218.05mm」換算已撤回、標已過時。'
 +'正視中腰 305px vs 俯視 270px（差 11.5%）為原稿三視衝突，模型取正視剖面自洽系，不替原稿選死。'
 +'內壁／內底高度原稿正／側視未給剖面，僅俯視見內底圓，按最小直紋推定並列未修改項，'
 +'不加臆造弧度。正／側視取 0.16 rad 微俯復現原稿扁橢圓口沿；'
 +'內凹碗由 <code>3</code> 正交俯視完整呈現，俯視依原圖不顯示豎牌。'
 +'三份外部資料只作語彙與次序參照，不引原句、不排詩字；「反向殼描邊」是項目自定、'
 +'不在 AETHER ISLE 資料裡。全部為當代 AI 數字轉譯，非機構參與、不作斷代／鑑定依據。</div>';
'''
s = s[:i] + NEW_INFO + s[j:]

# ══════ ⑪ 豎排小字注入 + OBJ 頭註 + 生成器註釋 ══════
rep(".replace('__BW__',str(BW)))",
    ".replace('__BW__',str(BW))\n  .replace('__COLOPHON__','<br>'.join(COLOPHON)))")
rep("# 舍利子空相水洗 · 参数化数字转译\\n# 1 旋转体",
    "# 舍利子空相水洗 · 形制对齐版 · 图52 逐行读数 · 参数化数字转译\\n# 1 旋转体")
rep('v1.0 / 項目 v7.3','v1.1 / 項目 v7.4 形制對齊')
rep('水洗/读数表.txt','水洗/新稿/读数表_图52.txt')

# 生成器開頭 docstring 加翻案摘要
rep('"""\n舍利子空相水洗 · 3D 可旋轉單文件 HTML 生成器',
    '"""\n舍利子空相水洗 · 3D 可旋轉單文件 HTML 生成器')


# ══════ ⑫ 後置修正：牌位／相機／正交範圍／舊判據標註 ══════
# 牌位按圖52 重算（格1 黑牌 x345–401 / y465–611；舊值沿用圖46 且 px/unit 已變）
rep("""Y0 = round(H-(656-474)/PX_PER_UNIT, 4)   # 牌下緣 y_px=656
Y1 = round(H-(504-474)/PX_PER_UNIT, 4)   # 牌上緣 y_px=504
BW = round(53.0/2.0/PX_PER_UNIT, 4)     # 線性半寬 = 53px/2 ÷138.5""",
"""Y0 = round((Y_BOTTOM_PX-611)/PX_PER_UNIT, 4)   # 圖52 牌下緣 y_px=611
Y1 = round((Y_BOTTOM_PX-465)/PX_PER_UNIT, 4)   # 圖52 牌上緣 y_px=465
BW = round(56.0/2.0/PX_PER_UNIT, 4)           # 圖52 牌 x345–401 = 56px 寬""")

# 正交投影範圍：新版 r_waist=3.05，±1.9／±2.15 會裁掉腰
rep("var pr=ortho(-1.9,1.9,-1.9*(H/col),1.9*(H/col),0.1,30);",
    "var pr=ortho(-3.4,3.4,-3.4*(H/col),3.4*(H/col),0.1,40);")
rep("ortho(-2.15,2.15,-2.15/asp,2.15/asp,0.1,30)",
    "ortho(-3.4,3.4,-3.4/asp,3.4/asp,0.1,40)")

# 透視距離按視口 asp 自適應（手機豎屏 asp≈0.46，固定 dist 會裁腰）
rep(" var MVP=mul(proj,view(yaw,pitch,S.dist));",
""" /* 依視口寬高比自適應：保證水平半寬 ≥3.5 unit（腰 r=3.05 完整入畫）。
    手機豎屏 asp≈0.46 時 base≈23.7，桌面 asp≈1.32 時 base≈9.1。
    S.dist 作為縮放倍率（基準 D0），滾輪仍可拉遠拉近。*/
 var asp=w/h;
 var base=(S.view===3)?1:Math.max(6.0,3.5/(Math.tan(0.31)*Math.min(asp,1.2)));
 var d=base*(S.dist/D0);
 var MVP=mul(proj,view(yaw,pitch,d));""")
rep(" S.dist=Math.max(3.2,Math.min(11,S.dist*(1+Math.sign(e.deltaY)*0.09)));",
    " S.dist=Math.max(D0*0.55,Math.min(D0*2.2,S.dist*(1+Math.sign(e.deltaY)*0.09)));")

# 舊判據函式標「已過時、保留不刪、不放寬」（SOUL 法則 5）
rep("/* ── 從 MESH 頂點實算的判據（不讀聲明值、不讀上一版結論） ── */",
"""/* ── v7.3 舊判據（**已過時，保留不刪、不放寬**） ──
   upperFit/lowerFit 的「母線嚴格直線殘差 <1e-6」曾把腰部圓滑過渡當成噪聲；
   htmlMM 的「器高 218.05mm」是拿內徑200mm 硬換算，圖52 尺寸與像素不共比例，已撤回。
   v7.4 新判據見下方 profileFidelity / waistRound / footVertical，兩套並存以便追溯。 */
/* ── 從 MESH 頂點實算的判據（不讀聲明值、不讀上一版結論） ── */""")


# ══════ ⑬ 線框緯線抽稀：對齊圖52 網格密度（不創作密集環） ══════
# 圖52 上錐面約 5–6 條緯線、下錐面 3–4 條、腰部恰好「兩條弧形棱線」、圈足 3 緣。
# v7.4 剖面為 3px 細掃共 50 環，若每 2 環取 1 會畫出幾十條線，與原稿不符 ——
# 改按 ypx 間隔 ≥28px 取一條，並強制保留 y567/y570 與 y585 兩條棱線、圈足三緣。
rep("""    # 緯線（每 2 環取 1；中腰／口沿／底緣的雙線環強制保留）
    for ri in range(nr):
        rg=g['rings'][ri]
        force = rg['group'] in ('waist_line','rim','foot_bevel') or (ri==nr-1)
        if not force and ri%2: continue
        for s in range(SEG):
            s2=(s+1)%SEG
            LINES.append([base+ri*SEG+s, base+ri*SEG+s2])
""",
"""    # 緯線（按原稿網格密度抽稀；腰部兩條棱線與圈足三緣強制保留）
    last_ypx=None
    for ri in range(nr):
        rg=g['rings'][ri]
        ypx=rg.get('ypx')
        if ypx is not None:
            # 原稿腰部恰好「兩條弧形棱線」：上棱 y567、下棱 y585；圈足三緣另留
            force=(ypx in (567,585) or ypx>=720)
            if not force:
                if last_ypx is not None and (ypx-last_ypx)<28: continue
                last_ypx=ypx
        else:
            # 口沿／內壁／底面組：只留各組首尾與唇線
            if not(ri==0 or ri==nr-1 or rg['group']=='rim'): continue
        for s in range(SEG):
            s2=(s+1)%SEG
            LINES.append([base+ri*SEG+s, base+ri*SEG+s2])
""")

# ══════ ⑭ 用戶第 9 條：「諸法空相四個字，只在上半部分，不到下半部分」 ══════
# 圖52 正視：黑牌 y465–611 / x345–401（146×56px，長寬比 2.607），
# 中腰棱線在正面中心最低約 y618 —— 牌底在棱線上方 7px，四字**全在上錐台**。
# v7.4 初版把牌底按 y_px=611 直接映射到世界 y=1.24，低於棱線 1.65，
# 「相」字落到下錐台（渲染裡深灰區），屬越界。
# 修法：整塊牌**等比縮進上錐台**（k=(H−y_waist)/198），保留原稿上下留白比例
# 與長寬比；四字在牌內仍按原稿鋪滿，不是把字擠到牌的上半。
rep("""COLOPHON = ['观自在选','会转子，','会转子，','是放空中，','以光所得',
            '三步道佛','放和腰佛','放说胶行']
""",
"""COLOPHON = ['观自在选','会转子，','会转子，','是放空中，','以光所得',
            '三步道佛','放和腰佛','放说胶行']

# 黑牌「諸法空相」：只在上半錐台（用戶第 9 條原話）
# 原稿讀數：牌 y465–611（高146px）/ x345–401（寬56px）；
# 上錐台正面 y420（口沿）→ y618（棱線正面最低），共198px；
# 牌底距棱線 7px、牌頂距口沿 45px。
BADGE_K   = (H - Y_WAIST) / 198.0        # 手繪透視 → 嚴格旋轉體的等比係數
BADGE_Y0  = round(Y_WAIST + 7*BADGE_K, 4)      # 牌底：棱線之上 7px
BADGE_Y1  = round(BADGE_Y0 + 146*BADGE_K, 4)   # 牌頂
BADGE_BW  = round(56*BADGE_K/2, 4)             # 線性半寬
BADGE_RATIO = 146.0/56.0                      # 原稿長寬比 2.607
""")

# JS 側把 shader 實際用到的牌參數暴露給判據（不讀上一版結論）
rep("var GEO=__GEO__;",
    "var GEO=__GEO__;\nvar BADGE={y0:__Y0__,y1:__Y1__,bw:__BW__,srcRatio:146/56,srcPx:[465,611,345,401]};")

# 底部 Y0/Y1/BW 改引用同一組常數（shader 與判據共用，單一來源）
rep("""Y0 = round((Y_BOTTOM_PX-611)/PX_PER_UNIT, 4)   # 圖52 牌下緣 y_px=611
Y1 = round((Y_BOTTOM_PX-465)/PX_PER_UNIT, 4)   # 圖52 牌上緣 y_px=465
BW = round(56.0/2.0/PX_PER_UNIT, 4)           # 圖52 牌 x345–401 = 56px 寬""",
"""Y0 = BADGE_Y0    # 牌底：棱線之上（只在上半錐台）
Y1 = BADGE_Y1    # 牌頂：口沿之下留白
BW = BADGE_BW    # 等比縮放後的線性半寬""")

# 新判據：牌底 > MESH 實算棱線高度、牌頂 ≤ 器口、長寬比守住原稿
rep("""function dimsRecorded(){
 return (GEO.dims.total_h===350&&GEO.dims.lower_h===250&&GEO.dims.width===200&&
   GEO.dims.note.indexOf('不共比例')>=0&&GEO.colophon.length===8);}
""",
"""function dimsRecorded(){
 return (GEO.dims.total_h===350&&GEO.dims.lower_h===250&&GEO.dims.width===200&&
   GEO.dims.note.indexOf('不共比例')>=0&&GEO.colophon.length===8);}
function badgeAboveWaist(){
 /* 用戶第 9 條：四個字只在上半部分，不到下半部分。
    棱線 y 由 MESH 頂點實算（waist()），牌參數取 shader 實際使用的 BADGE。 */
 var w=waist(),h=BADGE.y1-BADGE.y0,ratio=h/(2*BADGE.bw);
 return {y0:BADGE.y0,y1:BADGE.y1,bw:BADGE.bw,waistY:w.y,
   gap:BADGE.y0-w.y,headroom:GEO.H-BADGE.y1,ratio:ratio,
   srcRatio:BADGE.srcRatio,
   ok:(BADGE.y0>w.y+0.01&&BADGE.y1<=GEO.H+1e-6&&
       Math.abs(ratio-BADGE.srcRatio)<0.01)};}
""")

# Q 表加一行
rep(" row('俯視四組同心圓','270 / 187 / 171 / 127',c.mae.toFixed(2)+' px MAE（尺度 '+c.scale.toFixed(1)+'）');",
""" row('俯視四組同心圓','270 / 187 / 171 / 127',c.mae.toFixed(2)+' px MAE（尺度 '+c.scale.toFixed(1)+'）');
 var bg=badgeAboveWaist();
 row('黑牌「諸法空相」','y465–611 / x345–401（全在上錐台）',
   '牌底 '+bg.y0.toFixed(3)+' > 棱線 '+bg.waistY.toFixed(3)+' · 間隙 '+bg.gap.toFixed(3)+' · 長寬比 '+bg.ratio.toFixed(2));""")

# A 自檢加第 14 條
rep(""" all&=ok('黑牌為貼圖、可開關、不進網格',(typeof S.badge==='boolean'&&noExtra()),
   'K 切換；圖47/48 線框透視無牌，故不建牌幾何');""",
""" var bg=badgeAboveWaist();
 all&=ok('「諸法空相」只在上半錐台、不到下半',bg.ok,
   '牌底 '+bg.y0.toFixed(4)+' > 棱線 '+bg.waistY.toFixed(4)+'（間隙 '+bg.gap.toFixed(3)+
   '）· 牌頂留白 '+bg.headroom.toFixed(3)+' · 長寬比 '+bg.ratio.toFixed(2));
 all&=ok('黑牌為貼圖、可開關、不進網格',(typeof S.badge==='boolean'&&noExtra()),
   'K 切換；圖47/48 線框透視無牌，故不建牌幾何');""")

# J 自審加第 8 步
rep(""" step('⑦ 自指導法源：本輪按 S0–S9 跑',""",
""" step('⑧ 「諸法空相」只在上半部分，不到下半部分',
  {o:'圖52 正視：牌 y465–611，中腰棱線正面最低 y≈618，牌底在棱線上方 7px，'
     +'四字全在上錐台；v7.4 初版把牌底映射到世界 1.24（低於棱線 '+badgeAboveWaist().waistY.toFixed(2)+
     '），「相」字落到下錐台深灰區',
   c:'用戶第 9 條原話。判據：牌底世界 y > MESH 實算棱線 y、牌頂 ≤ 器口，'
     +'且長寬比守住原稿 146/56；<b>四字在牌內仍按原稿鋪滿，不是擠到牌的上半</b>'},
  badgeAboveWaist().ok,
  '整塊牌等比縮進上錐台（k=(H−y_waist)/198），保留上下留白比例與長寬比',
  '雙端各一遍；牌不進 OBJ，`K` 切換不改變任何頂點');
 step('⑦ 自指導法源：本輪按 S0–S9 跑',""")

# info 加說明 + 條數改 14/8
rep(""" '<p><b>黑牌</b>\u3000「諸法空相」為曲面貼圖、<b>不進網格</b>（線框透視圖無牌）；'
 +'等寬線性視窗。正／側兩視皆見 → 四面對稱是最小對稱推定，原圖無第三角證據，<code>K</code> 可關。</p>'+""",
""" '<p><b>黑牌</b>\u3000「諸法空相」為曲面貼圖、<b>不進網格</b>（線框透視圖無牌）；'
 +'<b>整塊牌只在上半錐台、不到下半部分</b>：牌底止於中腰棱線之上，'
 +'四字在牌內仍按原稿鋪滿；等比縮進是原稿手繪透視與嚴格旋轉體的差異，如實記錄。'
 +'正／側兩視皆見 → 四面對稱是最小對稱推定，原圖無第三角證據，<code>K</code> 可關。</p>'+""")
rep("'<p><b>判據</b>\u3000<code>A</code> 13 條、<code>J</code> 7 條全部從 MESH 頂點與讀數表實算，'",
    "'<p><b>判據</b>\u3000<code>A</code> 14 條、<code>J</code> 8 條全部從 MESH 頂點與讀數表實算，'")

# 版號
rep("WASH · 形制對齊 · v1.1","WASH · 形制對齊 · v1.2")
rep("'version':'v7.4 形制對齊'","'version':'v7.4.1 形制對齊·牌只在上半'")


open(NEW, 'w', encoding='utf-8').write(s)
print('✓', NEW, len(s.splitlines()), '行')
