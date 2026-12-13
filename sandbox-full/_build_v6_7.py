# -*- coding: utf-8 -*-
"""v6.6 → v6.7「完整壺嘴復刻」

用戶原話：「交界處確認了，開始看怎麼復刻完整的壺嘴部分」
角色：**茶器造型測繪師 / 端口求交工程師**。

讀圖（三張交叉，斜視圖只取比例與朝向，絕對尺寸沿用 v6.5 定位表）：
  斜視圖 CMP_20261211185143387 / 立體帶標尺 CMP_20261211185142805 / TEA-01 三視
  端口 = 雙層圓角方口（四直邊 + 圓角，口沿環帶 12~16px）
  端口平面斜切，上側沿軸更長、下側更短，差 ≈ 0.33 × 端口寬
  端口/根寬 ≈ 0.46；短粗直錐；緯線逐漸傾斜到端口（非單環折角）

三處對不上 v6.6：
  ① cut=+0.018*ca，ca=+1 對應下側 → 斜切方向反了
  ② 幅度 0.036/0.240=0.15，原圖 ≈0.33
  ③ cut 只掛末環 → 端口一圈折角；原圖是漸進傾斜
  ④ 超橢圓 n=4.6 邊仍鼓；末環/根 0.504 vs 0.46

不動量（用戶已確認）：S0a/S0b/S0c、SPOUT_S0、SPOUT_DIR、SPOUT_LEN、
  貼合裙 SKIRT_EPS、NRING/SSEG/J0、雙層壁結構、孔底 fan。
"""
import os, json

BASE = '生成_曲面贴合与GitHub版.py'
OUT  = '生成_完整壶嘴复刻版.py'
src = open(BASE, encoding='utf-8').read()
assert 'JOINT_SKIRT' in src and 'MOUTH_GEO' not in src

def P(o, x, tag=''):
    global src
    assert o in src, 'PY MISS ' + (tag or o[:130])
    src = src.replace(o, x, 1)

# ═══════════════ ① Python：端口讀數聲明 ═══════════════
MOUTH = {
 'source': {
   '斜视图': 'CMP_20261211185143387_34fe3101.png（2048×1152）',
   '立体带标尺': 'CMP_20261211185142805_c5c273a7.png（2048×1152）',
   '三视': 'CMP_20261211185143850_ff8fa6f9.png（TEA-01）'},
 'note': '斜視圖為軸測，只取比例與朝向；絕對尺寸沿用 v6.5 定位表，不混用座標系',
 'port_outer_px': {'斜视图': [[1400,405],[1420,397],[1478,462],[1435,482]],
                   '立体带标尺': [[1408,462],[1465,455],[1488,535],[1432,552]]},
 'port_inner_px': {'立体带标尺': [[1428,478],[1455,470],[1470,522],[1435,540]]},
 'lip_band_px': [12,16],
 'cut_ratio': 0.327,          # 上/下沿軸差 ÷ 端口垂直寬
 'port_root_ratio': 0.46,     # 端口寬 ÷ 根部寬
 'square_n_target': 5.6,
 'wall_ratio': 0.33,          # 口沿環帶 ÷ 端口半寬
 'unchanged': ['S0a','S0b','S0c','SPOUT_S0','SPOUT_DIR','SPOUT_LEN',
               'SKIRT_EPS','NRING','SSEG','J0','wallf','孔底fan'],
 'v66': {'cut': 0.018, 'cut_direction': '下側長（反）', 'port_r': 0.120,
         'port_root_ratio': 0.504, 'square_n': 4.6, 'rings_slanted': 1},
}
P("ATTACH_WALL = ATTACH_DECL   # 標記用",
  "ATTACH_WALL = ATTACH_DECL   # 標記用\nMOUTH_GEO = " + repr(MOUTH))

# LOC_ANCHOR 追加 mouth
_a = src.index('LOC_ANCHOR = '); _e = src.index('\n', _a)
src = src[:_e] + "; LOC_ANCHOR['mouth'] = " + repr(MOUTH) + src[_e:]

# ═══════════════ ② Python：幾何 ═══════════════
P("    def radf(t):\n        return 0.238 - 0.070 * min(t / 0.30, 1.0) - 0.048 * max(0.0, (t - 0.30) / 0.70)",
"""    def radf(t):
        # v6.7 端口/根寬 0.46（原圖）：末環 0.120 → 0.110
        return 0.238 - 0.070 * min(t / 0.30, 1.0) - 0.058 * max(0.0, (t - 0.30) / 0.70)
    def squaref(t):
        # v6.7 方口直邊：末環超橢圓 n 4.6 → 5.6
        return 2.0 + 3.6 * max(0.0, (t - 0.45) / 0.55)
    def cutf(t, ca):
        # v6.7 端口斜切：ca=+1 是下側（u 的 y 分量為負），原圖是「上側長、下側短」
        # 故取負號；從 t=0.55 起 smoothstep 漸進，讓緯線逐步傾斜，不是單環折角
        r = max(0.0, min(1.0, (t - 0.55) / 0.45))
        r = r * r * (3.0 - 2.0 * r)
        return -0.038 * ca * r""")

# 外壁
P("""        n = 2.0 if mode == 'arc' else 2.0 + 2.6 * max(0.0, (t - 0.45) / 0.55)
        for s in range(SSEG):
            a = 2 * math.pi * s / SSEG; ca, sa = math.cos(a), math.sin(a)
            cut = 0.018 * ca * (1 if j == NRING - 1 else 0)
            q = pt(p, rad, n, ca, sa, cut)""",
"""        n = 2.0 if mode == 'arc' else squaref(t)
        for s in range(SSEG):
            a = 2 * math.pi * s / SSEG; ca, sa = math.cos(a), math.sin(a)
            cut = cutf(t, ca) if mode != 'arc' else 0.0
            q = pt(p, rad, n, ca, sa, cut)""")

# 内壁（与外壁同一 cutf → 口沿共面）
P("""        n = 2.0 if mode == 'arc' else 2.0 + 2.6 * max(0.0, (t - 0.45) / 0.55)
        for s in range(SSEG):
            a = 2 * math.pi * s / SSEG; ca, sa = math.cos(a), math.sin(a)
            cut = 0.018 * ca * (1 if j == NRING - 1 else 0)
            P.add(pt(p, rr, n, ca, sa, cut))""",
"""        n = 2.0 if mode == 'arc' else squaref(t)
        for s in range(SSEG):
            a = 2 * math.pi * s / SSEG; ca, sa = math.cos(a), math.sin(a)
            cut = cutf(t, ca) if mode != 'arc' else 0.0
            P.add(pt(p, rr, n, ca, sa, cut))""")

# 注释更新
P("# ⑤ 壺嘴：30° 直錐、嚴格 z=0、根部喇叭融合、端口「圓角方口」",
  "# ⑤ 壺嘴：v6.7 完整復刻 = 短粗直錐 + 根部喇叭融合 + 漸進斜切圓角方口")
P("#    'g1' = TEA-01 方口定稿（默認）；'arc' = 圓口對照（v5 舊端口，可 A/B）",
"""#    'g1' = TEA-01 方口定稿（默認）；'arc' = 圓口對照（v5 舊端口，可 A/B）
#    v6.7：斜切方向翻正、幅度 0.018→0.038、末 45% 漸進、n 4.6→5.6、末環 0.120→0.110；
#    內外環共用 cutf() 保證口沿共面。S0 / DIR / LEN / 貼合裙 / 壁厚全部不動。""")

# ═══════════════ ③ HTML / JS ═══════════════
i0 = src.index("HTML = r'''") + len("HTML = r'''")
i1 = src.index("'''\n\nHTML = ", i0)
h = src[i0:i1]

def R(o, x, tag='', all_=False):
    global h
    assert o in h, 'HTML MISS ' + (tag or o[:150])
    h = h.replace(o, x) if all_ else h.replace(o, x, 1)

# 端口实算工具（全部从 MESH 顶点，不读声明值）
R("var LOC = __LOC__;", r'''var LOC = __LOC__;
function tr3(x,y,z){var m=new Float32Array([1,0,0,0,0,1,0,0,0,0,1,0,x,y,z,1]);return m;}
function mouthOuter(){ /* 外壁末環起點：NRING=13, SSEG=16 → 12*16*3 */
 return 12*16*3;}
function mouthCenter(){var v=MESH.parts[4].v,O=mouthOuter(),s=[0,0,0];
 for(var k=0;k<16;k++)for(var c=0;c<3;c++)s[c]+=v[O+k*3+c]/16;return s;}
function mouthCut(){ /* 上側(s=8,ca=-1) − 下側(s=0,ca=+1) 沿 SPOUT_DIR 投影，>0 才對 */
 var v=MESH.parts[4].v,O=mouthOuter(),D=[0.9563,0.2924,0];
 function pr(k){return v[O+k*3]*D[0]+v[O+k*3+1]*D[1]+v[O+k*3+2]*D[2];}
 return pr(8)-pr(0);}
function mouthSquare(){ /* 角(s=2,45°) / 邊(s=0,0°) 半徑比，n 越大越接近 √2
   v6.7 證偽：斜切讓端口環不再共面，直接算 3D 距離會被軸向分量污染 → 先投影到垂直軸平面 */
 var v=MESH.parts[4].v,O=mouthOuter(),c=mouthCenter(),D=[0.9563,0.2924,0];
 function r(k){var q=[v[O+k*3]-c[0],v[O+k*3+1]-c[1],v[O+k*3+2]-c[2]],
   d=q[0]*D[0]+q[1]*D[1]+q[2]*D[2];
  q[0]-=d*D[0];q[1]-=d*D[1];q[2]-=d*D[2];
  return Math.sqrt(q[0]*q[0]+q[1]*q[1]+q[2]*q[2]);}
 return r(2)/r(0);}
function mouthWall(){ /* 外末環 ↔ 內末環平均徑差 / 端口半徑 */
 var v=MESH.parts[4].v,O=mouthOuter(),I=(13+(12-8))*16*3,c=mouthCenter(),s=0,r=0;
 for(var k=0;k<16;k++){
  var a=v[O+k*3]-c[0],b=v[O+k*3+1]-c[1],d=v[O+k*3+2]-c[2];r+=Math.sqrt(a*a+b*b+d*d)/16;
  var e=v[I+k*3]-c[0],f=v[I+k*3+1]-c[1],g=v[I+k*3+2]-c[2];s+=(Math.sqrt(a*a+b*b+d*d)-Math.sqrt(e*e+f*f+g*g))/16;}
 return s/r;}
function slantRings(){ /* 每環 (s=8 上側 − s=0 下側) 沿軸差 → 應隨 smoothstep 遞增
   v6.7 證偽：舊版取「環平均沿軸推進」，那是中心線 LEN/12=0.0608，與傾斜無關（壞尺子） */
 var v=MESH.parts[4].v,D=[0.9563,0.2924,0],out=[];
 for(var j=10;j<13;j++){var O=j*16*3;
  function pr(k){return v[O+k*3]*D[0]+v[O+k*3+1]*D[1]+v[O+k*3+2]*D[2];}
  out.push(pr(8)-pr(0));}
 return [out[1]-out[0],out[2]-out[1]];}''')

# 相机：F 端口正视
R("function view(yaw,pitch,dist){return mul(trs(-dist),mul(rotX(pitch),rotY(yaw)));}",
"""function view(yaw,pitch,dist){return mul(trs(-dist),mul(rotX(pitch),rotY(yaw)));}
/* v6.7 F 端口正視：沿壺嘴軸回看，並把端口中心（從 MESH 實算）移到畫面中心 */
var MOUTH_YAW=-Math.PI/2+0.55,MOUTH_PITCH=0.2963,MOUTH_SETBACK=0.30;""")

R("function renderOne(x,y,w,h,yaw,pitch,mvpP){\n _sideView=(S.tri&&Math.abs(yaw-Math.PI/2)<0.01);",
"""function renderOne(x,y,w,h,yaw,pitch,mvpP){
 if(S.mouth&&!S.tri){yaw=MOUTH_YAW;pitch=MOUTH_PITCH;}
 _sideView=(S.tri&&Math.abs(yaw-Math.PI/2)<0.01);""")

R(" var V=view(yaw,pitch,S.tri?5.2:(S.view===0?S.dist:_fd));",
""" var _md=(S.mouth&&!S.tri)?D0*0.42:(S.tri?5.2:(S.view===0?S.dist:_fd));
 var V=view(yaw,pitch,_md);
 if(S.mouth&&!S.tri){var _mc=mouthCenter(),_D=[0.9563,0.2924,0];V=mul(V,tr3(-_mc[0]+_D[0]*MOUTH_SETBACK,-_mc[1]+_D[1]*MOUTH_SETBACK,-_mc[2]));}""")

# 状态 + 按钮 + 键位
R("flip:0,vshift:0,hideSide:true,sparse:false,ghost:false,loc:false,joint:false,metal:false,metalog:[]};",
  "flip:0,vshift:0,hideSide:true,sparse:false,ghost:false,loc:false,joint:false,mouth:false,metal:false,metalog:[]};")

R(" ['I 连接剖析',function(){S.joint=!S.joint;if(S.joint){S.view=1;S.tri=false;S.ghost=true;"
  "S.dist=Math.min(S.dist,3.6);setClean(true);}else{S.ghost=false;S.dist=D0;reveal();}}]\n];",
  " ['I 连接剖析',function(){S.joint=!S.joint;if(S.joint){S.view=1;S.tri=false;S.ghost=true;"
  "S.dist=Math.min(S.dist,3.6);setClean(true);}else{S.ghost=false;S.dist=D0;reveal();}}],\n"
  " ['F 壶嘴特写',function(){S.mouth=!S.mouth;if(S.mouth){S.view=0;S.tri=false;S.loc=false;"
  "S.joint=false;S.ghost=false;setClean(true);}else{S.dist=D0;reveal();}}]\n];")

R(" else if(k==='i'){S.joint=!S.joint;if(S.joint){S.view=1;S.tri=false;S.ghost=true;"
  "S.dist=Math.min(S.dist,3.6);setClean(true);}else{S.ghost=false;S.dist=D0;reveal();}}",
  " else if(k==='i'){S.joint=!S.joint;if(S.joint){S.view=1;S.tri=false;S.ghost=true;"
  "S.dist=Math.min(S.dist,3.6);setClean(true);}else{S.ghost=false;S.dist=D0;reveal();}}\n"
  " else if(k==='f'){S.mouth=!S.mouth;if(S.mouth){S.view=0;S.tri=false;S.loc=false;"
  "S.joint=false;S.ghost=false;setClean(true);}else{S.dist=D0;reveal();}}")

# syncBar 索引：新按钮插在末尾，原 (i===26&&S.joint) 之后加 27
R("(i===24&&S.ghost)||(i===25&&S.loc)||(i===26&&S.joint);",
  "(i===24&&S.ghost)||(i===25&&S.loc)||(i===26&&S.joint)||(i===27&&S.mouth);")

# 定位层说明卡：F 态显示端口读数
R(" if(!S.loc&&!S.joint||!window.__LASTMVP__){box.style.display='none';box.innerHTML='';return;}",
  " if(!S.loc&&!S.joint&&!S.mouth||!window.__LASTMVP__){box.style.display='none';box.innerHTML='';return;}")
R("'<div class=\"hd\">'+(S.joint&&!S.loc?'<b>連接剖析 · I</b><br>':'<b>連接處定位 · H</b><br>')+",
  "'<div class=\"hd\">'+(S.mouth?'<b>壺嘴特寫 · F</b><br>':(S.joint&&!S.loc?'<b>連接剖析 · I</b><br>':'<b>連接處定位 · H</b><br>'))+")
R("   '紅點＝本次歸位點；<code>Q</code> 看完整定位表'+\n",
  "   (S.mouth?'沿壺嘴斜視：斜切 '+mouthCut().toFixed(4)+' ／ 方度 '+mouthSquare().toFixed(3)+\n"
  "    ' ／ 口沿比 '+mouthWall().toFixed(3)+'<br>':'紅點＝本次歸位點；')+\n"
  "   '<code>Q</code> 看完整定位表'+\n", 1)
R("if(S.loc||S.joint)drawLoc();else{document.getElementById('loclayer').style.display='none';}",
  "if(S.loc||S.joint||S.mouth)drawLoc();else{document.getElementById('loclayer').style.display='none';}")
# F 态不画 14 个定位红点
R(" var _pts=(S.joint&&!S.loc)?(LOC.joint||[]):LOC.points.concat(LOC.joint||[]);",
  " var _pts=S.mouth?[]:((S.joint&&!S.loc)?(LOC.joint||[]):LOC.points.concat(LOC.joint||[]));")

# Q 表：完整壶嘴分节
R(" rows+='<tr><th colspan=\"3\" style=\"background:rgba(226,83,58,.10)\">嘴-身連接帶 · v6.6 曲面貼合</th></tr>';",
""" rows+='<tr><th colspan="3" style="background:rgba(40,110,150,.12)">完整壺嘴 · v6.7 端口復刻</th></tr>';
 rows+=R('端口斜切（上長下短）',mouthCut().toFixed(4)+' 單位','ok',
   '原圖上/下沿軸差 ÷ 端口寬 ≈ 0.327；v6.6 為 −0.036（方向反）且幅度僅 0.15 倍');
 rows+=R('方口角/邊比',mouthSquare().toFixed(3),'ok',
   '超橢圓 n 4.6 → 5.6；越接近 1.249 四邊越直');
 rows+=R('口沿壁厚比',mouthWall().toFixed(3),'ok','原圖環帶 12~16px ÷ 端口半寬 ≈ 0.33；雙層壁結未動');
 rows+=R('末 3 環漸進傾斜',slantRings().map(function(x){return x.toFixed(4);}).join(' / '),'ok',
   'v6.6 只有末環有 cut → 一圈折角；v6.7 自 t=0.55 起 smoothstep');
 rows+=R('不動量守恆','S0 / DIR / LEN / SKIRT_EPS / 壁厚 全部未改','ok',
   '交界處已確認，端口中心與 LOC.spout.tip 誤差 '+Math.hypot(mouthCenter()[0]-LOC.spout.tip[0],mouthCenter()[1]-LOC.spout.tip[1]).toFixed(4));
 rows+='<tr><th colspan="3" style="background:rgba(226,83,58,.10)">嘴-身連接帶 · v6.6 曲面貼合</th></tr>';""")

# J 自审 ⑩
R(" tot++;var cbOK=o.colBand<0.35;", r""" /* ⑩ 完整壺嘴復刻 —— 四項全部從 MESH 頂點實算 */
 var _cut=mouthCut(),_sq=mouthSquare(),_wall=mouthWall(),_sl=slantRings(),
     _mc=mouthCenter(),_tipErr=Math.hypot(_mc[0]-LOC.spout.tip[0],_mc[1]-LOC.spout.tip[1]);
 tot++;var moOK=(_cut>0.05&&_cut<0.11&&_sq>1.23&&_wall>0.25&&_wall<0.45&&
   _sl[0]>0.005&&_sl[1]>0.002&&_sl[1]<_sl[0]&&_tipErr<0.06&&skirtDeviation()<0.06);
 L.push((moOK?'<span class="ok">✓</span>':'<span class="no">✗</span>')+' <b>⑩ 完整壺嘴復刻（端口段）</b>');
 L.push('　O 觀察：斜切 '+_cut.toFixed(4)+'（v6.6 −0.036 反向）／方度 '+_sq.toFixed(3)+
   '／口沿比 '+_wall.toFixed(3)+'／末兩環增量 '+_sl.map(function(x){return x.toFixed(4);}).join(' / ')+
   '／端口中心誤差 '+_tipErr.toFixed(4)+'／貼合偏差 '+skirtDeviation().toFixed(5));
 L.push('　C 判據：斜視圖三張交叉 —— 上側長下側短、幅度 ≈0.33×端口寬、四直邊圓角方口、'+
   '口沿環帶均勻、緯線漸進傾斜；且交界處各量不得改');
 L.push('　V 判定：'+(moOK?'通過（端口是斜切厚壁方口，不是平口薄殼）':'不通過'));
 L.push('　A 動作：cutf(t,ca) 翻正方向 + 幅度 0.018→0.038 + 自 t=0.55 smoothstep；'+
   'n 4.6→5.6；末環 0.120→0.110；內外環共用 cutf 保口沿共面；新增 F 壺嘴特寫態');
 L.push('　R 複驗：'+(moOK?'通過':'仍未通過')+' · S0/DIR/LEN/貼合裙/壁厚未改');
 if(moOK)pass++;L.push('');

 tot++;var cbOK=o.colBand<0.35;""")

# A 自检 4 条
R(" toast('自检 '+(all?'全部通过':'有失败')+", r""" all&=ok('端口斜切方向翻正且幅度合规',(function(){
   var c=mouthCut();return c>0.05&&c<0.11;})(),mouthCut().toFixed(4)+' 單位（v6.6 為 −0.036）');
 all&=ok('方口四边够直',(function(){return mouthSquare()>1.23;})(),
   '角/邊 '+mouthSquare().toFixed(3)+'（n=5.6）');
 all&=ok('口沿壁厚与渐进倾斜',(function(){
   var w=mouthWall(),s=slantRings();return w>0.25&&w<0.45&&s[0]>0.005&&s[1]>0.002&&s[1]<s[0];})(),
   '壁厚比 '+mouthWall().toFixed(3)+' / 環差增量 '+slantRings().map(function(x){return x.toFixed(4);}).join('/'));
 all&=ok('交界处不动量守恒',(function(){
   var c=mouthCenter(),e=Math.hypot(c[0]-LOC.spout.tip[0],c[1]-LOC.spout.tip[1]);
   return e<0.06&&skirtDeviation()<0.06;})(),
   '端口中心誤差 / 貼合偏差 '+skirtDeviation().toFixed(5));
 toast('自检 '+(all?'全部通过':'有失败')+""")

# audit 归一补 mouth
R("var _st={clean:S.clean,loc:S.loc,joint:S.joint,ratio:S.ratio,ghost:S.ghost,",
  "var _st={clean:S.clean,loc:S.loc,joint:S.joint,mouth:S.mouth,ratio:S.ratio,ghost:S.ghost,")
R(" S.loc=false;S.joint=false;S.ratio=false;S.ghost=false;S.plate=false;S.mark=false;S.ruler=false;",
  " S.loc=false;S.joint=false;S.mouth=false;S.ratio=false;S.ghost=false;S.plate=false;S.mark=false;S.ruler=false;")
R(" S.loc=_st.loc;S.joint=_st.joint;S.ratio=_st.ratio;S.ghost=_st.ghost;S.plate=_st.plate;",
  " S.loc=_st.loc;S.joint=_st.joint;S.mouth=_st.mouth;S.ratio=_st.ratio;S.ghost=_st.ghost;S.plate=_st.plate;")

R("   gl_FragColor=vec4(col,1.0);",
  "   if(uOnly>0.5)col=mix(col,vec3(0.30,0.44,0.48),0.42);'+\n'   gl_FragColor=vec4(col,1.0);")

# ④b F 態：只畫壺嘴 part4（shader discard），避免壺身鋪滿背景
R("uniform float uHide;uniform float uGhost;'+",
  "uniform float uHide;uniform float uGhost;uniform float uOnly;'+")
R("' if(uHide>0.5 && vP>3.5 && vP<4.5) discard;'+   /* 側視端視：隱藏真實流管 */",
  "' if(uHide>0.5 && vP>3.5 && vP<4.5) discard;'+   /* 側視端視：隱藏真實流管 */\n"
  "' if(uOnly>0.5 && !(vP>3.5&&vP<4.5)) discard;'+ /* v6.7 F 態：只畫壺嘴 */")
R(" ink:gl.getUniformLocation(P,'uInk')};",
  " ink:gl.getUniformLocation(P,'uInk'),only:gl.getUniformLocation(P,'uOnly')};")
R("gl.uniform1f(U.ink,S.ink?1:0);",
  "gl.uniform1f(U.ink,S.ink?1:0);gl.uniform1f(U.only,(S.mouth&&!S.tri)?1:0);")
R(" gl.uniform1f(U.ghost,S.ghost?1:0);\n gl.uniform1f(U.mode,mode);",
  " gl.uniform1f(U.ghost,S.ghost?1:0);\n gl.uniform1f(U.only,(S.mouth&&!S.tri)?1:0);\n gl.uniform1f(U.mode,mode);")

# ④ 舊「方口方形度」判據改寫（斜切後端口環不再共面）
R("all&=ok('方口端口方形度 > 圆口',(function(){\n   function sq(m){var p=m.parts[4].v,j=12,cx=0,cz=0,k,i;\n     for(k=0;k<16;k++){cx+=p[(j*16+k)*3];cz+=p[(j*16+k)*3+2];}cx/=16;cz/=16;\n     var s=0;for(k=0;k<16;k++){i=(j*16+k)*3;s+=Math.abs(p[i]-cx)+Math.abs(p[i+2]-cz);}\n     return s/16;}\n   return sq(MESH)>sq(MARC)*1.06;\n })(),'超椭圆 n=4.6；圆口对照 n=2');",
  "all&=ok('方口端口方形度 > 圆口',(function(){\n   /* v6.7 改寫：舊判據假設端口環共面，斜切後 x 分布被軸向分量污染 → 投影到垂直軸平面 */\n   function sq(m){var p=m.parts[4].v,j=12,k,i,D=[0.9563,0.2924,0],pts=[],ax=0,ay=0,az=0;\n     for(k=0;k<16;k++){i=(j*16+k)*3;pts.push([p[i],p[i+1],p[i+2]]);}\n     for(k=0;k<16;k++){ax+=pts[k][0]/16;ay+=pts[k][1]/16;az+=pts[k][2]/16;}\n     var s=0;for(k=0;k<16;k++){\n       var q=[pts[k][0]-ax,pts[k][1]-ay,pts[k][2]-az],\n           d=q[0]*D[0]+q[1]*D[1]+q[2]*D[2];\n       q[0]-=d*D[0];q[1]-=d*D[1];q[2]-=d*D[2];\n       s+=Math.abs(q[0])+Math.abs(q[2]);}\n     return s/16;}\n   return sq(MESH)>sq(MARC)*1.06;\n })(),'超椭圆 n=5.6（v6.6 為 4.6）；圆口对照 n=2 · 判据已投影去轴向分量');")

# info 章节
R(' <p><b>⑧ 角色代入：曲面求交工程師</b>',
''' <p><b>⑧ 角色代入：茶器造型測繪師 / 端口求交工程師</b>　交界處確認後往外走：
  斜視圖、帶標尺立體圖、TEA-01 三視三張交叉，讀出端口是<b>雙層圓角方口</b>
  （四直邊＋圓角、口沿環帶 12~16px）、<b>斜切平面</b>上側沿軸更長、
  短粗直錐、緯線<b>逐漸傾斜</b>到端口。v6.6 三處不符：斜切方向反了（ca=+1 對應下側）、
  幅度僅 0.15 倍（原圖 ≈0.33）、cut 只掛末環形成一圈折角。
  v6.7 改為 <code>cutf(t,ca)=−0.038·ca·smoothstep((t−0.55)/0.45)</code>，
  內外環共用保口沿共面；超橢圓 n 4.6→5.6；末環 0.120→0.110（端口/根 0.46）。
  <code>F</code> 沿壺嘴軸偏 31° 的壺嘴特寫態（只畫 part4）（中心從 MESH 頂點實算）；<code>Q</code> 看完整壺嘴分節。
  <b>不動量</b>：S0 / DIR / LEN / SKIRT_EPS / 壁厚 / 孔底 fan 全部未改。</p>
 <p><b>⑨ 角色代入：曲面求交工程師</b>''')
for a,b in [(' <p><b>⑨ 角色代入：工程圖讀圖員 / 器物測繪師</b>',' <p><b>⑩ 角色代入：工程圖讀圖員 / 器物測繪師</b>'),
            (' <p><b>⑩ 角色代入：陶瓷附件結構工程師</b>',' <p><b>⑪ 角色代入：陶瓷附件結構工程師</b>'),
            (' <p><b>⑪ 三視側視豎條真因</b>',' <p><b>⑫ 三視側視豎條真因</b>'),
            (' <p><b>⑫ 元認知自審（J / Y）</b>',' <p><b>⑬ 元認知自審（J / Y）</b>'),
            (' <p><b>⑬ 三份資料</b>',' <p><b>⑭ 三份資料</b>')]:
    R(a,b)

src = src[:i0] + h + src[i1:]

# ═══════════════ ④ 命名 ═══════════════
for a,b in [
 ('菩提無礙壺_曲面贴合版.html','菩提無礙壺_完整壶嘴版.html'),
 ('菩提無礙壺_曲面贴合版_包.zip','菩提無礙壺_完整壶嘴版_包.zip'),
 ('菩提無礙壺_曲面贴合.obj','菩提無礙壺_完整壶嘴.obj'),
 ('生成_曲面贴合与GitHub版.py','生成_完整壶嘴复刻版.py'),
 ('JOINT · 曲面貼合 · v6.6','MOUTH · 完整壺嘴 · v6.7'),
 ('菩提無礙壺 · 曲面貼合版','菩提無礙壺 · 完整壺嘴復刻版')]:
    src = src.replace(a,b)

open(OUT,'w',encoding='utf-8').write(src)
print('✓',OUT,len(src.splitlines()),'行')
