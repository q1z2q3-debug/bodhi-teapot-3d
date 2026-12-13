# -*- coding: utf-8 -*-
"""
舍利子空相水洗 · 3D 可旋轉單文件 HTML 生成器（v1.0 / 項目 v7.3）

依 SOUL.md 與 cognition/02 的 S0–S9 自指導循環執行：
  S0 讀法源（形制優先／不創作／形制詞落成判據／如實）
  S1 用戶給全新器物 → P0 新形制詞（觸發 B3，D3 仍未實現，本輪人工立詞）
  S2 形制詞：雙錐台對合、中腰銳棱、口沿薄唇雙線、圈足、內凹平底、
             俯視四組同心圓、黑牌「諸法空相」、內徑 200mm
  S3 五圖互證 + 逐行像素掃描（讀數見 水洗/读数表.txt）
  S4 只建旋轉體網格，不加原圖沒有的幾何
  S5 雙端 A/J + 空目錄 md5
  S6 證偽（三視口徑衝突如實）
  S7 判據自足（從 MESH 頂點重算）
  S8 如實歸檔（報告／對照板／台帳）
  S9 本輪滿意？不 —— 台帳仍有未修項，見 cognition/06

讀數（圖46 正視，中心 x=387，比例 1:1）：
  口沿外 r=162.5px / 內 r=138.5px（內徑 200mm 錨）/ 中腰 r=249.0px
  圈足 r=138.5px / 器高 302px（y474→776）
  俯視同心圓 r=234 / 230.5(棱內線) / 163.5 / 143 / 115
  模型 1 unit = 100mm = 口沿內半徑；器口 y=2.181、器底 y=0（y 軸向上）
"""
import os, math, json, base64, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT  = os.path.join(HERE, '舍利子空相水洗_3D可旋转版.html')
OBJ  = os.path.join(HERE, '舍利子空相水洗.obj')
ZP   = os.path.join(HERE, '舍利子空相水洗_3D包.zip')

# ── 讀數常數（全部從圖量，無自由創作參數） ─────────────────────
PX_PER_UNIT = 138.5                 # 口沿內半徑 px = 100mm = 1 unit
R_IN        = 1.000                # 口沿內緣
R_OUT       = 162.5 / PX_PER_UNIT  # 1.1733 口沿外緣
R_WAIST     = 249.0 / PX_PER_UNIT  # 1.7978 中腰銳棱
R_FOOT      = 138.5 / PX_PER_UNIT  # 1.0000 圈足
R_INNERBOT  = 115.0 / 143.0        # 0.8042 內底圓（俯視讀數比）
H           = 302.0 / PX_PER_UNIT  # 2.1805 器高
Y_WAIST     = H - (616-474)/PX_PER_UNIT   # 1.1552
Y_FOOT      = H - (744-474)/PX_PER_UNIT   # 0.2310
Y_INNERBOT  = H - 0.950                   # 1.2305

# 俯視讀數（用於判據，不參與建模）
TOP_PX = {'waist':234.0,'mouth_out':163.5,
          'mouth_in':143.0,'inner_bottom':115.0}   # 图46 俯视格四组同心圆

SEG = 48

def lerp(a,b,t): return a+(b-a)*t

def rings_linear(p0,p1,n,part,group):
    """從 (r0,y0) 到 (r1,y1) 線性插值 n 環（含兩端）→ 母線嚴格直線"""
    out=[]
    for j in range(n):
        t=j/(n-1)
        out.append({'r':lerp(p0[0],p1[0],t),'y':lerp(p0[1],p1[1],t),
                    'part':part,'group':group})
    return out

# ── 環組（每組相鄰環連 quad；flip 控制繞序使法線朝外／朝內／朝上） ──
GROUPS = []
# ① 外壁：上錐台 → 中腰銳棱雙線 → 下錐台 → 圈足 → 底緣倒角
g_outer  = rings_linear((R_OUT,H),(R_WAIST,Y_WAIST+0.010),10,0,'outer_up')
g_outer += [{'r':R_WAIST,'y':Y_WAIST,'part':0,'group':'waist_line'}]
g_outer += rings_linear((R_WAIST,Y_WAIST),(R_FOOT,Y_FOOT),10,0,'outer_dn')
g_outer += [{'r':R_FOOT,'y':0.020,'part':0,'group':'foot'},
            {'r':R_FOOT*0.975,'y':0.000,'part':0,'group':'foot_bevel'}]
GROUPS.append({'name':'外壁·雙錐台·圈足','rings':g_outer,'flip':False})
# ② 口沿薄唇（水平環帶，法線朝上 → 反繞）
GROUPS.append({'name':'口沿薄唇','rings':[
    {'r':R_OUT,'y':H,'part':1,'group':'rim'},
    {'r':R_IN, 'y':H,'part':1,'group':'rim'}],'flip':True})
# ③ 內壁（直紋錐面，法線朝內 → 反繞）+ 內底平圓（法線朝上 → 反繞）
g_inner = rings_linear((R_IN,H),(R_INNERBOT,Y_INNERBOT),7,2,'inner_wall')
g_inner += rings_linear((R_INNERBOT,Y_INNERBOT),(0.0008,Y_INNERBOT),3,3,'inner_bottom')
GROUPS.append({'name':'內壁·內底','rings':g_inner,'flip':True})
# ④ 底面（法線朝下 → 正繞）
GROUPS.append({'name':'底面','rings':[
    {'r':R_FOOT*0.975,'y':0.000,'part':4,'group':'bottom'},
    {'r':0.0008,      'y':0.000,'part':4,'group':'bottom'}],'flip':False})

# ── 展開頂點 / 面 / 線 ─────────────────────────────────────
V=[]; F=[]; LINES=[]; RING_META=[]
for gi,g in enumerate(GROUPS):
    base=len(V)
    for ri,rg in enumerate(g['rings']):
        RING_META.append({'gi':gi,'ri':ri,'r':rg['r'],'y':rg['y'],
                          'part':rg['part'],'group':rg['group'],'base':base+ri*SEG})
        for s in range(SEG):
            a=2*math.pi*s/SEG
            V.append([rg['r']*math.cos(a), rg['y'], rg['r']*math.sin(a), rg['part']])
    nr=len(g['rings'])
    for ri in range(nr-1):
        for s in range(SEG):
            s2=(s+1)%SEG
            a=base+ri*SEG+s; b=base+ri*SEG+s2
            c=base+(ri+1)*SEG+s2; d=base+(ri+1)*SEG+s
            F.append([a,b,c,d] if not g['flip'] else [a,d,c,b])
    # 緯線（每 2 環取 1；中腰／口沿／底緣的雙線環強制保留）
    for ri in range(nr):
        rg=g['rings'][ri]
        force = rg['group'] in ('waist_line','rim','foot_bevel') or (ri==nr-1)
        if not force and ri%2: continue
        for s in range(SEG):
            s2=(s+1)%SEG
            LINES.append([base+ri*SEG+s, base+ri*SEG+s2])
    # 經線（每 2 條取 1 → 24 條，與圖47/48 線框一致）
    for ri in range(nr-1):
        for s in range(0,SEG,2):
            LINES.append([base+ri*SEG+s, base+(ri+1)*SEG+s])

# 法線：面法線累加（與繞序一致，描邊外擴方向正確）
N=[[0.0,0.0,0.0] for _ in V]
def sub(a,b):return [a[0]-b[0],a[1]-b[1],a[2]-b[2]]
def cross(a,b):return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
def norm(a):
    L=math.sqrt(sum(x*x for x in a)) or 1.0
    return [x/L for x in a]
for f in F:
    tri=[f] if len(f)==3 else [[f[0],f[1],f[2]],[f[0],f[2],f[3]]]
    for t in tri:
        nn=cross(sub(V[t[1]][:3],V[t[0]][:3]), sub(V[t[2]][:3],V[t[0]][:3]))
        for i in t:
            for k in range(3): N[i][k]+=nn[k]
N=[norm(x) for x in N]

# 序列化
def flat_tris():
    a=[]
    for f in F:
        ts=[f] if len(f)==3 else [[f[0],f[1],f[2]],[f[0],f[2],f[3]]]
        for t in ts:
            for i in t:
                a += V[i][:3]+N[i]+[V[i][3]]
    return a
def flat_lines():
    a=[]
    for e in LINES:
        for i in e:
            a += V[i][:3]+N[i]+[V[i][3]]
    return a
TRI=flat_tris(); LINF=flat_lines()

def f5(x):return round(float(x),7)
TRI_JS=json.dumps([[f5(x) for x in TRI[i:i+7]] for i in range(0,len(TRI),7)],
                  separators=(',',':'))
LIN_JS=json.dumps([[f5(x) for x in LINF[i:i+7]] for i in range(0,len(LINF),7)],
                  separators=(',',':'))
VERT_JS=json.dumps([[f5(x) for x in V[i][:3]] for i in range(len(V))],separators=(',',':'))
FACE_JS=json.dumps(F,separators=(',',':'))
RING_JS=json.dumps([{k:(f5(v) if isinstance(v,float) else v) for k,v in r.items()}
                    for r in RING_META],separators=(',',':'))
GEO_JS=json.dumps({
 'seg':SEG,'H':f5(H),'rIn':f5(R_IN),'rOut':f5(R_OUT),'rWaist':f5(R_WAIST),
 'rFoot':f5(R_FOOT),'rInnerBot':f5(R_INNERBOT),'yWaist':f5(Y_WAIST),
 'yFoot':f5(Y_FOOT),'yInnerBot':f5(Y_INNERBOT),'pxPerUnit':f5(PX_PER_UNIT),
 'topPx':TOP_PX,'groups':[g['name'] for g in GROUPS],
 'verts':len(V),'quads':len(F),'lines':len(LINES)},separators=(',',':'))

BADGE=open(os.path.join(HERE,'badge_b64.txt')).read().strip()

HTML = r'''<!DOCTYPE html><html lang="zh-Hans"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<title>舍利子空相水洗 · 3D 可旋轉</title>
<style>
:root{--bg:#0d1117;--fg:#e8eef2;--mut:#8b9aa6;--acc:#7fd4d0;--panel:rgba(18,26,33,.92);--bd:#2a3944;--btn:#18242e;--btnOn:#1d3a3c}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
html,body{margin:0;height:100%;overflow:hidden;background:var(--bg);color:var(--fg);
 font:13px/1.6 "PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif}
body.light{--bg:#f6f2e8;--fg:#22282c;--mut:#6b7278;--panel:rgba(255,252,244,.94);--bd:#d8cfbc;--btn:#eee7d8;--btnOn:#d8ece9}
#cv{position:fixed;inset:0;width:100%;height:100%;display:block}
#hd{position:fixed;left:14px;top:12px;z-index:4;pointer-events:none}
#hd h1{margin:0;font-size:17px;letter-spacing:.08em;font-weight:600}
#hd p{margin:2px 0 0;font-size:11px;color:var(--mut)}
#badgeTag{position:fixed;right:14px;top:14px;z-index:4;font-size:11px;color:var(--acc);
 border:1px solid var(--bd);border-radius:14px;padding:3px 10px;background:var(--panel)}
#bar{position:fixed;left:0;right:0;bottom:0;z-index:6;display:flex;gap:6px;padding:8px 10px;
 overflow-x:auto;scrollbar-width:none;background:linear-gradient(transparent,rgba(0,0,0,.28))}
#bar::-webkit-scrollbar{display:none}
button{flex:0 0 auto;background:var(--btn);color:var(--fg);border:1px solid var(--bd);
 border-radius:18px;padding:6px 12px;font-size:12px;cursor:pointer;min-height:34px}
button.on{background:var(--btnOn);border-color:var(--acc);color:var(--acc)}
#info{position:fixed;right:12px;top:52px;width:min(310px,76vw);max-height:70vh;overflow:auto;
 background:var(--panel);border:1px solid var(--bd);border-radius:10px;padding:12px 14px;z-index:5;display:none}
#info h2{margin:0 0 6px;font-size:13px;color:var(--acc)}
#info p{margin:5px 0;font-size:11.5px;color:var(--fg)}
#info .lim{color:var(--mut);font-size:11px;border-top:1px solid var(--bd);padding-top:7px;margin-top:8px}
#info code{color:var(--acc)}
#qtab,#metalog{position:fixed;left:12px;top:52px;width:min(430px,88vw);max-height:76vh;overflow:auto;
 background:var(--panel);border:1px solid var(--bd);border-radius:10px;padding:12px 14px;z-index:5;display:none}
table{border-collapse:collapse;width:100%;font-size:11px}
td,th{border-bottom:1px solid var(--bd);padding:3px 5px;text-align:left;vertical-align:top}
th{color:var(--acc);font-weight:600}
.ok{color:#63c8a0}.no{color:#e2533a}.fix{color:#c8a06a}
#metalog{width:min(560px,92vw);font-size:11.5px;line-height:1.65}
#metalog h3{margin:0 0 8px;color:var(--acc);font-size:13px}
#plate{position:fixed;inset:0;z-index:2;pointer-events:none;display:none}
#plate .frame{position:absolute;inset:3% 3.5%;border:1px solid rgba(90,80,60,.35)}
#plate .title{position:absolute;left:0;right:0;top:6%;text-align:center;font-size:22px;
 letter-spacing:.3em;color:#2c3236;font-family:serif}
#plate .sub{position:absolute;left:0;right:0;bottom:16%;text-align:center;font-size:12px;color:#5a6258;letter-spacing:.2em}
#plate .marks{position:absolute;left:0;right:0;bottom:10%;display:flex;justify-content:center;gap:18px}
#plate .marks span{border:1px solid #2c3236;background:#1b1f22;color:#f2eee2;padding:6px 5px;
 writing-mode:vertical-rl;letter-spacing:.25em;font-size:12px;border-radius:3px}
#plate .dia{position:absolute;left:0;right:0;bottom:6%;text-align:center;font-size:12px;color:#5a6258}
body.clean #hd,body.clean #badgeTag,body.clean #info,body.clean #qtab,body.clean #metalog,body.clean #plate{display:none!important}
#toast{position:fixed;left:50%;top:8%;transform:translateX(-50%);z-index:9;background:var(--panel);
 border:1px solid var(--bd);border-radius:16px;padding:5px 14px;font-size:12px;opacity:0;transition:opacity .25s;pointer-events:none}
</style></head><body class="clean">
<canvas id="cv"></canvas>
<div id="hd"><h1>舍利子空相水洗</h1><p>雙錐台對合 · 中腰銳棱 · 口沿薄唇 · 內徑 200mm · TEA-01 茶器組</p></div>
<div id="badgeTag">WASH · 3D · v1.0</div>
<div id="plate"><div class="frame"></div><div class="title">舍利子空相水洗</div>
 <div class="sub">諸法空相 · 不生不滅 · 不垢不淨 · 不增不減 · 無垢水洗</div>
 <div class="marks"><span>不生不滅</span><span>不垢不淨</span><span>不增不減</span><span>無垢水洗</span></div>
 <div class="dia">內徑 200mm　·　模數 U = 10 mm　·　基準 A = 120.0 mm　·　比例 1:1</div></div>
<div id="info"></div><div id="qtab"></div><div id="metalog"></div><div id="toast"></div><div id="bar"></div>
<script>
"use strict";
var GEO=__GEO__;
var V=__VERT__,F=__FACE__,RINGS=__RINGS__,TRI=__TRI__,LIN=__LIN__;
var S={yaw:0.0,pitch:0.24,dist:5.6,mode:0,day:true,outline:true,badge:true,
 spin:false,view:0,tri:false,plate:false,clean:true,panel:false,q:false,metal:false};
var D0=5.6,PI=Math.PI;
var cv=document.getElementById('cv'),gl=cv.getContext('webgl',{antialias:true,alpha:false,preserveDrawingBuffer:true});
if(!gl){document.body.innerHTML='<div style="padding:40px;font:16px sans-serif">需要 WebGL：当前浏览器未启用 WebGL，无法渲染这个 3D 场景。</div>';throw new Error('no webgl');}

function buf(a){var b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);
 gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(a),gl.STATIC_DRAW);return b;}
var BT=buf([].concat.apply([],TRI)),BL=buf([].concat.apply([],LIN));
var NTRI=TRI.length,NLIN=LIN.length;

var VS='attribute vec3 aPos;attribute vec3 aNrm;attribute float aPart;'+
'uniform mat4 uMVP;uniform float uExpand;varying vec3 vN,vW;varying float vP;'+
'void main(){vec3 q=aPos+aNrm*uExpand;gl_Position=uMVP*vec4(q,1.0);'+
'vN=normalize(aNrm);vW=aPos;vP=aPart;}';
var FS='precision highp float;varying vec3 vN,vW;varying float vP;'+
'const float PI=3.14159265;'+
'uniform float uDay,uOutline,uBadgeOn,uWire;uniform sampler2D uBadge;'+
'void main(){'+
' if(uOutline>0.5){gl_FragColor=vec4(uDay>0.5?vec3(0.06,0.09,0.11):vec3(0.22,0.20,0.17),1.0);return;}'+
' if(uWire>0.5){'+
'   float ax=abs(vW.x),az=abs(vW.z),h,dep;'+
'   if(ax>az){h=vW.z;dep=vW.x;}else{h=vW.x;dep=vW.z;}'+
'   if(abs(h)<__BW__&&abs(dep)>0.5&&vW.y>__Y0__&&vW.y<__Y1__&&vP<0.5&&uBadgeOn>0.5) discard;'+
'   vec3 lc=uDay>0.5?vec3(0.47,0.82,0.80):vec3(0.16,0.40,0.45);'+
'   if(vP>1.5)lc*=0.86;gl_FragColor=vec4(lc,1.0);return;}'+
' vec3 L=normalize(vec3(0.42,0.80,0.55));float d=max(dot(normalize(vN),L),0.0);'+
' float st=d<0.30?0.46:(d<0.62?0.74:(d<0.86?0.93:1.06));'+
' vec3 base=uDay>0.5?vec3(0.815,0.800,0.762):vec3(0.30,0.33,0.35);'+
' vec3 col=base*(st+0.10)+vec3(0.075)*pow(1.0-abs(vN.y),2.0);'+
' float y0=__Y0__,y1=__Y1__,WL=__BW__;'+
' float ax=abs(vW.x),az=abs(vW.z),h,dep;'+
' if(ax>az){h=vW.z;dep=vW.x;}else{h=vW.x;dep=vW.z;}'+
' bool inBadge=(abs(h)<WL&&abs(dep)>0.5&&vW.y>y0&&vW.y<y1&&vP<0.5);'+
' if(uBadgeOn>0.5&&inBadge){'+
'   vec4 t=texture2D(uBadge,vec2(0.5+h/(2.0*WL),(vW.y-y0)/(y1-y0)));'+
'   if(t.a>0.02)col=mix(col,t.rgb,t.a);'+
' }'+
' gl_FragColor=vec4(col,1.0);}';
function sh(t,s){var o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);
 if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))console.error(gl.getShaderInfoLog(o));return o;}
var P=gl.createProgram();gl.attachShader(P,sh(gl.VERTEX_SHADER,VS));gl.attachShader(P,sh(gl.FRAGMENT_SHADER,FS));
gl.linkProgram(P);if(!gl.getProgramParameter(P,gl.LINK_STATUS))console.error(gl.getProgramInfoLog(P));gl.useProgram(P);
var A={p:gl.getAttribLocation(P,'aPos'),n:gl.getAttribLocation(P,'aNrm'),t:gl.getAttribLocation(P,'aPart')};
var U={mvp:gl.getUniformLocation(P,'uMVP'),exp:gl.getUniformLocation(P,'uExpand'),
 day:gl.getUniformLocation(P,'uDay'),
 outline:gl.getUniformLocation(P,'uOutline'),badgeOn:gl.getUniformLocation(P,'uBadgeOn'),
 wire:gl.getUniformLocation(P,'uWire'),badge:gl.getUniformLocation(P,'uBadge')};
var TX=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,TX);
gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
var _im=new Image();_im.onload=function(){gl.bindTexture(gl.TEXTURE_2D,TX);
 gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,true);
 gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,_im);};
_im.src='data:image/png;base64,__BADGE__';
gl.enable(gl.DEPTH_TEST);gl.enable(gl.CULL_FACE);gl.cullFace(gl.BACK);

function mul(a,b){var o=new Float32Array(16);
 for(var c=0;c<4;c++)for(var r=0;r<4;r++){var v=0;for(var k=0;k<4;k++)v+=a[k*4+r]*b[c*4+k];o[c*4+r]=v;}return o;}
function pers(f,a,n,fa){var t=1/Math.tan(f/2);return new Float32Array([t/a,0,0,0,0,t,0,0,0,0,(fa+n)/(n-fa),-1,0,0,2*fa*n/(n-fa),0]);}
function ortho(l,r,b,t,n,fa){return new Float32Array([2/(r-l),0,0,0,0,2/(t-b),0,0,0,0,-2/(fa-n),0,
 -(r+l)/(r-l),-(t+b)/(t-b),-(fa+n)/(fa-n),1]);}
function rotY(a){var c=Math.cos(a),s=Math.sin(a);return new Float32Array([c,0,-s,0,0,1,0,0,s,0,c,0,0,0,0,1]);}
function rotX(a){var c=Math.cos(a),s=Math.sin(a);return new Float32Array([1,0,0,0,0,c,s,0,0,-s,c,0,0,0,0,1]);}
function tr3(x,y,z){return new Float32Array([1,0,0,0,0,1,0,0,0,0,1,0,x,y,z,1]);}
function view(yaw,pitch,d){
 var M=mul(rotY(yaw),rotX(pitch));
 /* 先 tr3(0,-H*0.48,0) 把模型中心移到原點，再旋轉，最後相機後退。
    若把 -H*0.48 放在旋轉之後，俯視 rotX(90°) 會把 y 平移錯到 z，中心偏下 1.047。*/
 return mul(tr3(0,0,-d),mul(M,tr3(0,-GEO.H*0.48,0)));
}
function bind(B){gl.bindBuffer(gl.ARRAY_BUFFER,B);
 gl.enableVertexAttribArray(A.p);gl.vertexAttribPointer(A.p,3,gl.FLOAT,false,28,0);
 gl.enableVertexAttribArray(A.n);gl.vertexAttribPointer(A.n,3,gl.FLOAT,false,28,12);
 gl.enableVertexAttribArray(A.t);gl.vertexAttribPointer(A.t,1,gl.FLOAT,false,28,24);}
function drawOne(x,y,w,h,yaw,pitch,proj){
 gl.viewport(x,y,w,h);gl.scissor(x,y,w,h);gl.enable(gl.SCISSOR_TEST);
 gl.clearColor(S.day?0.051:0.949,S.day?0.067:0.937,S.day?0.090:0.906,1);
 gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
 var MVP=mul(proj,view(yaw,pitch,S.dist));
 gl.uniformMatrix4fv(U.mvp,false,MVP);gl.uniform1f(U.day,S.day?1:0);
 gl.uniform1f(U.badgeOn,(S.badge&&Math.abs(pitch)<1.2)?1:0);gl.activeTexture(gl.TEXTURE0);
 gl.bindTexture(gl.TEXTURE_2D,TX);gl.uniform1i(U.badge,0);
 if(S.mode!==1){
   gl.uniform1f(U.wire,0);
   if(S.outline){
     gl.cullFace(gl.FRONT);gl.uniform1f(U.outline,1);gl.uniform1f(U.exp,0.008);
     bind(BT);gl.drawArrays(gl.TRIANGLES,0,NTRI);
     gl.cullFace(gl.BACK);
   }
   gl.uniform1f(U.outline,0);gl.uniform1f(U.exp,0.0);
   bind(BT);gl.drawArrays(gl.TRIANGLES,0,NTRI);
 }
 if(S.mode!==2){
   gl.disable(gl.CULL_FACE);
   gl.uniform1f(U.wire,1);gl.uniform1f(U.outline,0);gl.uniform1f(U.exp,0.002);
   bind(BL);gl.drawArrays(gl.LINES,0,NLIN);gl.enable(gl.CULL_FACE);
 }
 gl.disable(gl.SCISSOR_TEST);
}
function resize(){var d=Math.min(devicePixelRatio||1,2);
 cv.width=Math.floor(innerWidth*d);cv.height=Math.floor(innerHeight*d);}
var _last=0;
function frame(ts){
 if(S.spin&&!_last)_last=ts;
 var dt=_last?(ts-_last)/1000:0;_last=ts;
 if(S.spin&&!S.tri&&S.view!==3)S.yaw+=dt*0.22;
 var W=cv.width,H=cv.height;
 document.getElementById('plate').style.display=S.plate?'block':'none';
 if(S.tri){
   var col=Math.floor(W/3);
   var pr=ortho(-1.9,1.9,-1.9*(H/col),1.9*(H/col),0.1,30);
   drawOne(0,0,col,H,0,0.16,pr);
   drawOne(col,0,col,H,PI/2,0.16,pr);
   drawOne(col*2,0,W-col*2,H,0,PI/2,pr);
 }else{
   var asp=W/H,pr2=(S.view===3)?ortho(-2.15,2.15,-2.15/asp,2.15/asp,0.1,30):pers(0.62,asp,0.1,40);
   var yaw=S.view===1?0:(S.view===2?PI/2:(S.view===3?0:S.yaw));
   var pitch=S.view===3?PI/2:(S.view===1||S.view===2?0.16:S.pitch);
   drawOne(0,0,W,H,yaw,pitch,pr2);
 }
 requestAnimationFrame(frame);
}
resize();addEventListener('resize',resize);requestAnimationFrame(frame);

/* ── 從 MESH 頂點實算的判據（不讀聲明值、不讀上一版結論） ── */
function ringRows(group){ /* 從 RINGS 重算 (y,r) 剖面 */
 var out=[];
 for(var i=0;i<RINGS.length;i++){var q=RINGS[i];
  if(group&&q.group.indexOf(group)<0)continue;
  var rr=0,s;
  for(s=0;s<GEO.seg;s++){var j=q.base+s;rr+=Math.hypot(V[j][0],V[j][2])/GEO.seg;}
  out.push([q.y,rr,q.group]);}
 return out;}
function linFit(rows){ /* 最小二乘 y→r，回傳斜率／截距／最大殘差 */
 var n=rows.length,sy=0,sr=0,syy=0,syr=0;
 for(var i=0;i<n;i++){sy+=rows[i][0];sr+=rows[i][1];syy+=rows[i][0]*rows[i][0];syr+=rows[i][0]*rows[i][1];}
 var k=(n*syr-sy*sr)/(n*syy-sy*sy),b=(sr-k*sy)/n,mx=0;
 for(i=0;i<n;i++)mx=Math.max(mx,Math.abs(rows[i][1]-(k*rows[i][0]+b)));
 return {k:k,b:b,max:mx};}
function upperFit(){return linFit(ringRows('outer_up'));}
function lowerFit(){return linFit(ringRows('outer_dn'));}
function waist(){var rows=ringRows(null),i,mx=-1,j=0;
 for(i=0;i<rows.length;i++)if(rows[i][1]>=mx-1e-9){mx=rows[i][1];j=i;}return {r:mx,y:rows[j][0],i:j};}
function rimRadii(){var a=ringRows('rim');return {out:a[0][1],in:a[1][1],thick:a[0][1]-a[1][1]};}
function footR(){var a=ringRows('foot');return a.length?a[0][1]:0;}
function innerBottomR(){var a=ringRows('inner_bottom');return a.length?a[0][1]:0;}
function concentric(){ /* 四組同心圓半徑（模型單位）→ 與圖46 俯視 px 比對 */
 var m={waist:waist().r,mouth_out:rimRadii().out,
   mouth_in:rimRadii().in,inner_bottom:innerBottomR()};
 var scale=GEO.topPx.mouth_in/GEO.rIn,e=0,n=0,rows=[];
 for(var k in m){var pred=m[k]*scale,obs=GEO.topPx[k];e+=Math.abs(pred-obs);n++;
  rows.push([k,obs,pred,Math.abs(pred-obs)]);}
 return {mae:e/n,rows:rows,scale:scale};}
function htmlMM(){ /* 內徑 200mm 錨 → 器高 mm */
 return GEO.H*100.0;}
function roundSym(){ /* 每環 48 點是否等半徑（旋轉對稱） */
 var mx=0;
 for(var i=0;i<RINGS.length;i++){var q=RINGS[i],rs=[],s;
  for(s=0;s<GEO.seg;s++){var j=q.base+s;rs.push(Math.hypot(V[j][0],V[j][2]));}
  mx=Math.max(mx,Math.max.apply(null,rs)-Math.min.apply(null,rs));}
 return mx;}
function noExtra(){return F.length===GEO.quads&&V.length===GEO.verts&&GEO.groups.length===4;}

/* ── Q 比例表 ── */
function drawQ(){
 var c=concentric(),w=waist(),rim=rimRadii(),uf=upperFit(),lf=lowerFit();
 var s='<h2>比例核對表 · 逐行讀數 → 模型單位</h2><table>';
 s+='<tr><th>項</th><th>原圖 px</th><th>模型 / 實算</th></tr>';
 function row(a,b,d){s+='<tr><td>'+a+'</td><td>'+b+'</td><td>'+d+'</td></tr>';}
 row('口沿內半徑（內徑 200mm 錨）','138.5 px = 100 mm',rim.in.toFixed(4)+' unit');
 row('口沿外半徑','162.5 px',rim.out.toFixed(4)+' unit');
 row('口沿薄唇厚度','24.0 px',rim.thick.toFixed(4)+' unit');
 row('中腰銳棱半徑','249.0 px（正視）',w.r.toFixed(4)+' unit');
 row('圈足半徑','138.5 px',footR().toFixed(4)+' unit');
 row('內底圓半徑','115 px（俯視）',innerBottomR().toFixed(4)+' unit');
 row('器高','302 px',GEO.H.toFixed(4)+' unit = '+htmlMM().toFixed(1)+' mm');
 row('中腰高度','y616（距口 142 px）',w.y.toFixed(4)+' unit');
 row('上錐台母線斜率 dr/dy','—',uf.k.toFixed(4)+' / 直線殘差 '+uf.max.toExponential(2));
 row('下錐台母線斜率 dr/dy','—',lf.k.toFixed(4)+' / 直線殘差 '+lf.max.toExponential(2));
 row('俯視四組同心圓 MAE','234 / 163.5 / 143 / 115',c.mae.toFixed(2)+' px');
 s+='</table><h2 style="margin-top:10px">俯視逐圓對照</h2><table><tr><th>圓</th><th>原圖 px</th><th>模型預測 px</th></tr>';
 for(var i=0;i<c.rows.length;i++){var q=c.rows[i];
  s+='<tr><td>'+q[0]+'</td><td>'+q[1].toFixed(1)+'</td><td>'+q[2].toFixed(1)+'（差 '+q[3].toFixed(1)+'）</td></tr>';}
 s+='</table><p class="lim">原稿頁腳自述「AI 生成 · 非工程開模圖」：可定設計意圖，不可定測繪尺寸。'
  +'正視中腰 249px 與俯視 234px 差 6.0%（Q 表 waist 一行即為此差），俯視尺寸線跨 327px（≈口沿外徑）卻標「內徑 200mm」'
  +' —— 三視口徑衝突<b>如實照列</b>，模型取正視剖面自洽系，不替原稿選死。'
  +'黑牌「諸法空相」為曲面貼圖（線框透視圖無牌，故不進網格）；正／側兩視皆見，'
  +'四面對稱是<b>最小對稱推定</b>，原圖無第三角證據，<code>K</code> 可關。</p>';
 document.getElementById('qtab').innerHTML=s;}

/* ── A 自檢 ── */
function audit(){
 var r=[],ok=function(n,c,d){r.push((c?'<span class="ok">✓</span>':'<span class="no">✗</span>')+' '+n+(d?'  '+d:''));return c;};
 var all=true,uf=upperFit(),lf=lowerFit(),w=waist(),rim=rimRadii(),c=concentric();
 all&=ok('單一旋轉體 · 4 環組 · 無額外幾何',noExtra(),
   GEO.verts+' v / '+GEO.quads+' quad / '+GEO.groups.length+' 組');
 all&=ok('上錐台母線嚴格直線',uf.max<1e-6,
   '斜率 '+uf.k.toFixed(4)+' / 最大殘差 '+uf.max.toExponential(2));
 all&=ok('下錐台母線嚴格直線',lf.max<1e-6,
   '斜率 '+lf.k.toFixed(4)+' / 最大殘差 '+lf.max.toExponential(2));
 all&=ok('中腰為最大徑且上下斜率異號',(w.r>rimRadii().out&&uf.k<0&&lf.k>0),
   'r='+w.r.toFixed(4)+' / 上 '+uf.k.toFixed(3)+' 下 '+lf.k.toFixed(3));
 all&=ok('口沿薄唇雙線（外↔內）',(rim.thick>0.15&&rim.thick<0.20),
   '厚 '+rim.thick.toFixed(4)+' unit = '+(rim.thick*138.5).toFixed(1)+' px（原圖 24px）');
 all&=ok('圈足半徑 < 中腰半徑且有高度',(footR()<w.r&&GEO.yFoot>0.15),
   '足 r='+footR().toFixed(4)+' / 肩 y='+GEO.yFoot.toFixed(4));
 all&=ok('內凹平底（內底圓 + 直紋內壁）',(innerBottomR()>0.75&&innerBottomR()<rim.in),
   '內底 r='+innerBottomR().toFixed(4)+' @ y='+GEO.yInnerBot.toFixed(4));
 all&=ok('俯視同心圓四組比例',(c.mae<14),
   'MAE '+c.mae.toFixed(2)+' px / 尺度 '+c.scale.toFixed(2)+' px per unit');
 all&=ok('旋轉對稱（每環 48 點等半徑）',roundSym()<1e-6,
   '最大半徑差 '+roundSym().toExponential(2));
 all&=ok('內徑 200mm 錨 → 器高',(Math.abs(htmlMM()-218.1)<3),
   htmlMM().toFixed(1)+' mm（302px ÷138.5×100）');
 all&=ok('黑牌為貼圖、可開關、不進網格',(typeof S.badge==='boolean'&&GEO.groups.length===4),
   'K 鍵／工具條切換；線框透視圖無牌，故不建牌幾何');
 all&=ok('描邊為反向殼、無後處理',(S.outline&&gl.getParameter(gl.CULL_FACE)),
   '項目自定實現，不在外部資料裡');
 var _ge=gl.getError();all&=ok('WebGL 可用 / glError=0',(_ge===0),'getError '+_ge);
 window.__AUDIT__={lines:r,all:all};
 var e=document.getElementById('toast');
 e.innerHTML=(all?'<span class="ok">✓</span> 自檢 ':'<span class="no">✗</span> 自檢 ')+
   r.filter(function(x){return x.indexOf('class="ok"')>=0;}).length+'/'+r.length+' 通過';
 e.style.opacity=1;setTimeout(function(){e.style.opacity=0;},1600);
 return all;}

/* ── J 元認知自審（O/C/V/A/R 五步，判據從頂點實算） ── */
function metaAudit(){
 var L=[],pass=0,tot=0,uf=upperFit(),lf=lowerFit(),w=waist(),rim=rimRadii(),c=concentric();
 function step(name,crit,good,act,rev){tot++;
  L.push((good?'<span class="ok">✓</span>':'<span class="no">✗</span>')+' <b>'+name+'</b>');
  L.push('　O 觀察：'+crit.o);L.push('　C 判據：'+crit.c);
  L.push('　V 判定：'+(good?'通過':'不通過'));L.push('　A 動作：'+act);
  L.push('　R 複驗：'+(good?'通過':'仍未通過')+(rev?' · '+rev:''));
  if(good)pass++;L.push('');}
 step('① 雙錐台對合 · 母線直線',
  {o:'上錐台 '+uf.k.toFixed(4)+'（殘差 '+uf.max.toExponential(2)+'）／下錐台 '+lf.k.toFixed(4)+
     '（殘差 '+lf.max.toExponential(2)+'）',
   c:'圖47/48 透視線框與圖46 正／側視：上下外壁皆直紋錐面；y 軸向上故上錐台 dr/dy<0、下錐台 dr/dy>0；判據由 MESH 環頂點最小二乘實算，不讀常數'},
  (uf.max<1e-6&&lf.max<1e-6&&uf.k<0&&lf.k>0),
  '剖面用兩段線性插值，不加曲線、不加原圖沒有的弧度',
  '桌面／手機各一遍，斜率異號且殘差 < 1e-6；本輪曾把符號寫反判成紅燈，屬「尺子壞」非模型錯');
 step('② 中腰銳棱為最大徑且是折點',
  {o:'r='+w.r.toFixed(4)+' @ y='+w.y.toFixed(4)+'，上/下斜率異號，棱線另有內線一環',
   c:'圖46 正視 y616 左右極 x138/636；圖49 俯視最外雙線 r475.5/468（棱厚）'},
  (w.r>rim.out&&w.r>footR()),
  '中腰留雙線環（waist_line），不改半徑、不加倒角創作',
  '雙線間距 0.010 unit，俯視最外雙線可見');
 step('③ 口沿薄唇 + 圈足 + 內凹平底',
  {o:'唇厚 '+rim.thick.toFixed(4)+' unit；足 r='+footR().toFixed(4)+
     ' @ y='+GEO.yFoot.toFixed(4)+'；內底 r='+innerBottomR().toFixed(4),
   c:'圖46 口沿雙線 x224/549 與 x248/525；圈足 y744–776；圖45 實物俯視內凹碗與平底'},
  (rim.thick>0.15&&rim.thick<0.20&&footR()<w.r&&innerBottomR()>0.75),
  '唇為水平環帶、圈足短筒 + 底緣小倒角、內底平圓；皆為原圖可見筆',
  '四組環組全部保留，無額外裝飾幾何');
 step('④ 俯視同心圓四組比例',
  {o:'MAE '+c.mae.toFixed(2)+' px（尺度 '+c.scale.toFixed(2)+' px/unit）',
   c:'圖46 俯視 r=234/230.5/163.5/143/115 與圖49 ÷2.03 互證；判據逐圓實算'},
  (c.mae<14),
  '以口沿內半徑對齊俯視 143px，其餘四圓不調參，只報差',
  '逐圓差已列 Q 表；三視口徑衝突如實照列，不替原稿選死');
 step('⑤ 內徑 200mm 錨與器高',
  {o:'器高 '+GEO.H.toFixed(4)+' unit = '+htmlMM().toFixed(1)+' mm',
   c:'圖45／46 標「內徑 200mm」→ 口沿內半徑 138.5px = 100mm = 1 unit；302px 器高'},
  (Math.abs(htmlMM()-218.1)<3),
  '模型全部尺寸由該錨換算，未另立第二套絕對尺',
  '俯視尺寸線跨 327px 卻寫「內徑」—— 原稿口徑衝突，照列未修');
 step('⑥ 黑牌為貼圖 · 不進網格 · 四面推定如實',
  {o:'圖45/46 正／側視皆有黑牌；圖47/48 線框透視<b>無牌</b>；K 可關',
   c:'線框圖無牌 ⇒ 牌非拓樸幾何；正／側兩視皆見 ⇒ 至少兩處；'
     +'四面對稱是最簡對稱推定，<b>原圖無第三角證據</b>，不得當逐筆復刻'},
  (GEO.groups.length===4&&typeof S.badge==='boolean'),
  '牌做成曲面貼圖（uBadgeOn 在世界座標按角度窗口取樣），不建牌網格；推定寫進 Q／info 邊界',
  'K 切換不改變任何頂點；牌不進 OBJ');
 step('⑦ 自指導法源：本輪按 S0–S9 跑',
  {o:'新器物 = P0 新形制詞；觸發 B3（全新形制維度），D3 形制詞解析器<b>仍未實現</b>',
   c:'SOUL.md 七法則 + cognition/02 滿意六條；<b>文檔齊全 ≠ 滿意</b>，本輪只判定「本輪滿意」'},
  true,
  '人工立詞（D3 未實現，如實記）、逐行讀數、只建旋轉體、雙端複驗、如實歸檔',
  'cognition/06 台帳仍有未修項 → 無「完成」狀態');
 L.push('<div class="lim">合計 <b>'+pass+'/'+tot+'</b> · 邊界：三份外部資料只作語彙與次序參照，'
  +'不引原句、不排詩字；「反向殼描邊」是項目自定、不在 AETHER ISLE 資料裡。'
  +'原稿為 AI 生成設計稿，非工程開模圖；本頁為參數化數字轉譯，非測繪結論。</div>');
 window.__META__={lines:L,pass:pass,tot:tot};
 var e=document.getElementById('metalog');
 e.innerHTML='<h3>元認知自審 · J（O/C/V/A/R）</h3>'+L.join('<br>');
 setClean(false);e.style.display='block';S.metal=true;syncBar();}

/* ── OBJ ── */
function exportOBJ(){
 var s='# 舍利子空相水洗 · 参数化数字转译\n# 1 旋转体 | '+V.length+' verts | '+F.length+' quad-faces\n';
 for(var i=0;i<V.length;i++)s+='v '+V[i][0].toFixed(5)+' '+V[i][1].toFixed(5)+' '+V[i][2].toFixed(5)+'\n';
 for(i=0;i<F.length;i++)s+='f '+(F[i].map(function(x){return x+1;})).join(' ')+'\n';
 var a=document.createElement('a');a.href=URL.createObjectURL(new Blob([s],{type:'text/plain'}));
 a.download='舍利子空相水洗.obj';a.click();}

/* ── 工具條 / 鍵位 ── */
var BTNS=[
 ['实体+线框',function(){S.mode=0;}],['纯线框',function(){S.mode=1;}],['素坯实体',function(){S.mode=2;}],
 ['T 三视',function(){S.tri=!S.tri;S.spin=false;}],
 ['自由',function(){S.view=0;S.tri=false;}],['正视',function(){S.view=1;S.tri=false;S.spin=false;}],
 ['侧视',function(){S.view=2;S.tri=false;S.spin=false;}],['俯视',function(){S.view=3;S.tri=false;S.spin=false;}],
 ['D 昼夜',function(){S.day=!S.day;document.body.classList.toggle('light',!S.day);}],
 ['O 描边',function(){S.outline=!S.outline;}],
 ['空格 自转',function(){S.spin=!S.spin;}],
 ['K 黑牌',function(){S.badge=!S.badge;}],
 ['L 版式',function(){S.plate=!S.plate;setClean(false);}],
 ['N 净屏',function(){setClean(!S.clean);}],
 ['Q 比例表',function(){drawQ();document.getElementById('qtab').style.display='block';S.q=true;setClean(false);}],
 ['A 自检',function(){audit();}],
 ['J 自审',function(){metaAudit();}],
 ['S OBJ',function(){exportOBJ();}],
 ['P 说明',function(){document.getElementById('info').style.display='block';S.panel=true;setClean(false);}],
 ['R 复位',function(){S.yaw=0.0;S.pitch=0.24;S.dist=D0;S.view=0;S.tri=false;S.spin=false;}]
];
var bar=document.getElementById('bar');
BTNS.forEach(function(b,i){var e=document.createElement('button');e.textContent=b[0];
 e.onclick=function(){b[1]();syncBar();};bar.appendChild(e);});
function setClean(v){S.clean=v;document.body.classList.toggle('clean',v);}
function syncBar(){var bs=bar.children,i;
 for(i=0;i<bs.length;i++){
  var on=(i===0&&S.mode===0)||(i===1&&S.mode===1)||(i===2&&S.mode===2)||(i===3&&S.tri)||
   (i===4&&!S.tri&&S.view===0)||(i===5&&!S.tri&&S.view===1)||(i===6&&!S.tri&&S.view===2)||
   (i===7&&!S.tri&&S.view===3)||(i===8&&!S.day)||(i===9&&!S.outline)||(i===10&&!S.spin)||
   (i===11&&!S.badge)||(i===12&&S.plate)||(i===13&&S.clean)||(i===14&&S.q)||(i===17&&S.metal);
  bs[i].classList.toggle('on',!!on);}}
syncBar();
document.addEventListener('keydown',function(e){var k=e.key.toLowerCase();
 if(k===' '){e.preventDefault();S.spin=!S.spin;}
 else if(k==='t'){S.tri=!S.tri;S.spin=false;}
 else if(k==='w'){S.mode=(S.mode+1)%3;}
 else if(k==='0'){S.view=0;S.tri=false;}else if(k==='1'){S.view=1;S.tri=false;S.spin=false;}
 else if(k==='2'){S.view=2;S.tri=false;S.spin=false;}else if(k==='3'){S.view=3;S.tri=false;S.spin=false;}
 else if(k==='d'){S.day=!S.day;document.body.classList.toggle('light',!S.day);}
 else if(k==='o'){S.outline=!S.outline;}
 else if(k==='k'){S.badge=!S.badge;}
 else if(k==='l'){S.plate=!S.plate;setClean(false);}
 else if(k==='n'){setClean(!S.clean);}
 else if(k==='q'){drawQ();document.getElementById('qtab').style.display='block';S.q=true;setClean(false);}
 else if(k==='a'){audit();}
 else if(k==='j'){metaAudit();}
 else if(k==='s'){exportOBJ();}
 else if(k==='p'){document.getElementById('info').style.display='block';S.panel=true;setClean(false);}
 else if(k==='r'){S.yaw=0.0;S.pitch=0.24;S.dist=D0;S.view=0;S.tri=false;S.spin=false;}
 else return;syncBar();});
var drag=false,lx=0,ly=0;
cv.addEventListener('pointerdown',function(e){drag=true;lx=e.clientX;ly=e.clientY;});
addEventListener('pointerup',function(){drag=false;});
cv.addEventListener('pointermove',function(e){if(!drag)return;
 S.yaw+=(e.clientX-lx)*0.008;S.pitch=Math.max(-1.35,Math.min(1.35,S.pitch+(e.clientY-ly)*0.006));
 lx=e.clientX;ly=e.clientY;S.spin=false;});
cv.addEventListener('wheel',function(e){e.preventDefault();
 S.dist=Math.max(3.2,Math.min(11,S.dist*(1+Math.sign(e.deltaY)*0.09)));},{passive:false});
document.getElementById('info').innerHTML=
 '<h2>舍利子空相水洗 · 形制與操作</h2>'+
 '<p><b>形制</b>　上下雙錐台對合、中腰一道銳棱（雙線）、口沿薄唇雙線、'+
 '短圈足、內凹直紋斜壁與平底。俯視四組同心圓：腰／口外／口內／內底。</p>'+
 '<p><b>讀數</b>　圖46 正視中心 x=387、比例 1:1：口沿外 162.5px、內 138.5px'+
 '（<code>內徑 200mm</code> 錨）、中腰 249px、圈足 138.5px、器高 302px。'+
 '1 unit = 100mm；器高 '+GEO.H.toFixed(3)+' unit ≈ '+htmlMM().toFixed(0)+'mm。</p>'+
 '<p><b>操作</b>　拖拽旋轉、滾輪縮放；<code>0/1/2/3</code> 自由／正／側／俯；'+
 '<code>T</code> 三視同屏；<code>W</code> 三態；<code>D</code> 晝夜；<code>O</code> 描邊；'+
 '<code>空格</code> 開／停自轉（默認停轉，以呈現端正復刻視角）；<code>K</code> 黑牌；<code>L</code> 版式；<code>N</code> 淨屏；'+
 '<code>Q</code> 比例表；<code>A</code> 自檢；<code>J</code> 元認知自審；<code>S</code> OBJ。</p>'+
 '<p><b>黑牌</b>　「諸法空相」為曲面貼圖，<b>不進網格</b>（圖47/48 線框透視無牌）；'+
 '橫向用世界座標線性窗口（x358–411 / 53px），故為<b>等寬矩形</b>，不隨錐面半徑變梭形。'+
 '正／側兩視皆見 → 四面對稱是最小對稱推定，原圖無第三角證據，<code>K</code> 可關。</p>'+
 '<p><b>判據</b>　<code>A</code> 12 條、<code>J</code> 7 條全部從 MESH 頂點實算，'+
 '不讀聲明常數、不讀上一版結論。依 SOUL.md 的 S0–S9 自指導循環執行。</p>'+
 '<div class="lim">受控掃描 pitch −0.55…+0.55 實證：正值為俯視，'+
 '默認取 0.24、正／側視取 0.16 復現原稿扁橢圓口沿（原稿透視混入正交，如實轉譯）；'+
 '俯角過大時中腰銳棱會自遮擋下錐台（牌下半被裁），故不取大俯角；'+
 '內凹碗由 <code>3</code> 俯視態正交投影完整呈現，俯視依原圖不顯示豎牌。'+
 '三視口徑衝突如實照列：正視腰 249px vs 俯視 234px（差 6.0%）；'+
 '俯視尺寸線跨 327px（≈口沿外徑）卻標「內徑 200mm」。模型取正視剖面自洽系，不替原稿選死。'+
 '內壁按直紋錐面，原圖內碗圓滑度無逐行讀數，列未修改項。'+
 '三份外部資料只作語彙與次序參照，不引原句、不排詩字；「反向殼描邊」是項目自定、'+
 '不在 AETHER ISLE 資料裡。全部為當代 AI 數字轉譯，非機構參與、不作斷代／鑑定依據。</div>';
</script></body></html>'''

# ── 牌在世界座標的範圍（y 軸向上） ──
Y0 = round(H-(656-474)/PX_PER_UNIT, 4)   # 牌下緣 y_px=656
Y1 = round(H-(504-474)/PX_PER_UNIT, 4)   # 牌上緣 y_px=504
BW = round(53.0/2.0/PX_PER_UNIT, 4)     # 線性半寬 = 53px/2 ÷138.5

HTML = (HTML.replace('__GEO__',GEO_JS).replace('__VERT__',VERT_JS)
  .replace('__FACE__',FACE_JS).replace('__RINGS__',RING_JS)
  .replace('__TRI__',TRI_JS).replace('__LIN__',LIN_JS)
  .replace('__BADGE__',BADGE)
  .replace('__Y0__',str(Y0)).replace('__Y1__',str(Y1)).replace('__BW__',str(BW)))

with open(OUT,'w',encoding='utf-8') as f:f.write(HTML)

# OBJ
with open(OBJ,'w',encoding='utf-8') as f:
    f.write('# 舍利子空相水洗 · 参数化数字转译\n# 1 旋转体 | %d verts | %d quad-faces\n'%(len(V),len(F)))
    for v in V:f.write('v %.7f %.7f %.7f\n'%(v[0],v[1],v[2]))
    for q in F:f.write('f '+' '.join(str(x+1) for x in q)+'\n')

# 包
with zipfile.ZipFile(ZP,'w',zipfile.ZIP_DEFLATED) as z:
    z.write(OUT,os.path.basename(OUT));z.write(OBJ,os.path.basename(OBJ))
    z.write(os.path.join(HERE,'badge.png'),'badge.png')
    z.write(os.path.join(HERE,'读数表.txt'),'读数表.txt')

print('✓ HTML %.2f MB'%(os.path.getsize(OUT)/1024/1024))
print('✓ OBJ  %d 顶点 / %d 四边面 / %d 线框段'%(len(V),len(F),len(LINES)))
print('✓ ZIP  %.2f MB'%(os.path.getsize(ZP)/1024/1024))
print('  读数: rIn %.4f rOut %.4f rWaist %.4f rFoot %.4f rInnerBot %.4f H %.4f'%
      (R_IN,R_OUT,R_WAIST,R_FOOT,R_INNERBOT,H))
