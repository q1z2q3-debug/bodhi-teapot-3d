#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""四器三维可旋转合集 v2（修空白）。

v1 用 `URL.createObjectURL(new Blob(...))` 作 iframe.src，在部分手机 APP WebView
+ file:// 源下 blob: 导航被拒，iframe 全白且 onload 不触发（headless 软渲染验不出）。
v2 改为**同源 contentDocument 注入**：about:blank iframe 直接 open/write/close，
不依赖 blob:、createObjectURL、data:、网络；并加显式状态栏、失败原因与相对路径兜底。

不改任何既有 HTML 内容、不改几何、不新增判據。
"""
import base64, os, hashlib, json, zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
ITEMS = [
    dict(id="p1", file="index.html", name="菩提無礙壺", sub="TEA-01 形制對齊版 · 單純壺",
         verts=3588, keys="拖拽旋轉 · 滾輪縮放 · 鍵位見原頁"),
    dict(id="p2", file="wash-basin/index.html", name="舍利子空相水洗", sub="形制對齊版 · 3D 可旋轉",
         verts=3072, keys="拖拽旋轉 · 滾輪縮放 · 鍵位見原頁"),
    dict(id="p3", file="deer-3d/index.html", name="小鹿三視", sub="數學對齊版 · 3D 可旋轉",
         verts=6278, keys="拖拽旋轉 · 滾輪縮放 · 鍵位見原頁"),
    dict(id="p4", file="prajna-kettle-3d/index.html", name="般若自在燒壺", sub="第三類幾何 · 3D 可旋轉",
         verts=8552, keys="拖拽旋轉 · 滾輪縮放 · 鍵位見原頁"),
]

blobs = []
for it in ITEMS:
    raw = open(os.path.join(ROOT, it["file"]), "rb").read()
    it["md5"] = hashlib.md5(raw).hexdigest()[:12]
    it["bytes"] = len(raw)
    blobs.append(base64.b64encode(raw).decode("ascii"))

items_json = json.dumps([{k: v for k, v in it.items() if k != "file"} for it in ITEMS],
                        ensure_ascii=False, separators=(",", ":"))

HTML = r"""<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<title>四器 · 三維可旋轉合集 v2</title>
<style>
*{box-sizing:border-box}html,body{margin:0;height:100%;background:#10131a;color:#e8eaf0;
 font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif}
#app{display:flex;flex-direction:column;height:100%;height:100dvh}
header{padding:10px 12px 6px;border-bottom:1px solid #262c3a;flex:none}
h1{font-size:15px;margin:0 0 2px;letter-spacing:.5px}
.sub{font-size:11px;color:#8d97ab;line-height:1.5}
.tabs{display:flex;gap:6px;overflow-x:auto;padding:8px 12px;border-bottom:1px solid #262c3a;
 flex:none;-webkit-overflow-scrolling:touch;scrollbar-width:none}
.tabs::-webkit-scrollbar{display:none}
.tab{flex:none;padding:8px 12px;border:1px solid #333c50;border-radius:18px;background:#171c27;
 color:#aeb7c8;font-size:12px;white-space:nowrap;cursor:pointer}
.tab.on{background:#1d5f74;border-color:#3aa7bf;color:#fff}
#stage{position:relative;flex:1;min-height:0;background:#0b0e14}
iframe{position:absolute;inset:0;width:100%;height:100%;border:0;background:#0b0e14;display:none}
iframe.on{display:block}
#status{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;
 flex-direction:column;gap:10px;padding:24px;text-align:center;font-size:13px;color:#aab6c9;
 background:#0b0e14;z-index:5;line-height:1.7}
#status.err{color:#ffb4a8}
#status a{color:#68d3e8;font-size:12px}
footer{flex:none;padding:7px 12px;border-top:1px solid #262c3a;font-size:11px;color:#7f8ba1;
 display:flex;justify-content:space-between;gap:10px;line-height:1.5}
footer b{color:#b9c3d4;font-weight:500}
.links{font-size:11px;color:#7f8ba1;padding:6px 12px;border-top:1px solid #262c3a;
 display:none;flex-wrap:wrap;gap:10px}
.links a{color:#68d3e8;text-decoration:none}
</style></head><body>
<div id="app">
 <header>
  <h1>四器 · 三維可旋轉合集 v2</h1>
  <div class="sub">之前四個設計項目的交付 HTML <b>原樣注入</b>（同源 document 寫入，不用 blob／網路）；
   點標籤切換，進入後拖拽旋轉／滾輪縮放。點一下畫面再按鍵。</div>
 </header>
 <div class="tabs" id="tabs"></div>
 <div id="stage"><div id="status">初始化…</div></div>
 <div class="links" id="links"></div>
 <footer><span id="meta"></span><span>離線自足 · 零外鏈 · 需要 WebGL</span></footer>
</div>
""" + "".join('<script type="text/plain" id="b64_%s">%s</script>' % (it["id"], b)
              for it, b in zip(ITEMS, blobs)) + r"""
<script>
var ITEMS=__ITEMS__, FRAMES={}, READY={}, cur=null;
var tabs=document.getElementById('tabs'), stage=document.getElementById('stage'),
    stEl=document.getElementById('status'), meta=document.getElementById('meta'),
    links=document.getElementById('links');
function say(msg,err){stEl.className=err?'err':'';stEl.style.display='flex';stEl.innerHTML=msg;}
function hide(){stEl.style.display='none';}
function decodeText(b64){
 var bin=atob(b64),u=new Uint8Array(bin.length);
 for(var i=0;i<bin.length;i++)u[i]=bin.charCodeAt(i);
 if(typeof TextDecoder!=='undefined')return new TextDecoder('utf-8').decode(u);
 // 老 WebView 回退：分段 escape/decodeURIComponent，避免大字串堆疊溢出
 var out='',CH=32768,bs='';
 for(var j=0;j<bin.length;j+=CH)bs+=bin.substr(j,CH);
 return decodeURIComponent(escape(bs));
}
function checkFrame(id){
 var f=FRAMES[id];if(!f)return false;
 try{
  var d=f.contentDocument;if(!d||!d.body)return false;
  var c=d.querySelector('canvas');
  if(!c)return false;
  var g=c.getContext('webgl')||c.getContext('experimental-webgl');
  if(!g){say('此瀏覽器／APP 未啟用 <b>WebGL</b>，無法渲染 3D。<br>請用系統瀏覽器開啟本檔，或改用下方「單頁」連結。',true);links.style.display='flex';return false;}
  return true;
 }catch(e){return false;}
}
function build(i){
 var it=ITEMS[i],id=it.id;
 if(READY[id])return true;
 say('正在載入 <b>'+it.name+'</b>…');
 try{
  var text=decodeText(document.getElementById('b64_'+id).textContent.trim());
  var f=document.createElement('iframe');
  f.title=it.name;f.setAttribute('scrolling','no');
  /* 先插入 DOM 取得同源 about:blank document，再 open/write/close；
     不設 src 為 blob:/data:，避免 file:// 下 WebView 拒絕導航導致全白 */
  stage.insertBefore(f,stEl);
  var d=f.contentDocument||f.contentWindow.document;
  d.open();d.write(text);d.close();
  FRAMES[id]=f;READY[id]=true;
  return true;
 }catch(e){
  say('注入失敗：'+(e&&e.message?e.message:e)+
      '<br><a href="'+it.file+'" target="_blank">直接開啟 '+it.name+' 單頁 →</a>',true);
  links.style.display='flex';return false;
 }
}
function open(i){
 var it=ITEMS[i];cur=it.id;
 [].forEach.call(tabs.children,function(b,j){b.className='tab'+(j===i?' on':'');});
 var ok=build(i);
 if(!ok)return;
 var f=FRAMES[it.id];
 /* 給足腳本執行與首幀繪製時間；同時用 canvas 實檢，不再依賴 onload */
 var tries=0;
 (function poll(){
  var ready=checkFrame(it.id);
  if(ready||tries++>40){
   Object.keys(FRAMES).forEach(function(k){FRAMES[k].className=(k===it.id?'on':'');});
   if(ready){hide();links.style.display='none';
    meta.innerHTML='<b>'+it.name+'</b> · '+it.sub+' · '+it.verts+' 頂點 · '+it.md5+
      '<br>'+it.keys+'（點一下畫面再按鍵）';
   }else if(stEl.style.display==='none'){
    say('已載入文件但沒有可見 canvas。<br><a href="'+it.file+'" target="_blank">直接開啟 '+it.name+' 單頁 →</a>',true);
    links.style.display='flex';
   }
  }else setTimeout(poll,150);
 })();
}
ITEMS.forEach(function(it,i){
 var b=document.createElement('button');b.className='tab';b.textContent=(i+1)+' '+it.name;
 b.onclick=function(){open(i);};tabs.appendChild(b);
});
links.innerHTML='單頁兜底（多檔案包內含這四份）： '+ITEMS.map(function(it){
 return '<a href="'+it.file+'" target="_blank">'+it.name+'</a>';}).join(' · ');
open(0);
</script></body></html>
""".replace("__ITEMS__", items_json)

out = os.path.join(ROOT, "四器三维可旋转合集.html")
with open(out, "w", encoding="utf-8") as f:
    f.write(HTML)

# 多檔案兜底包：4 份原 HTML（原路徑）＋輕量導覽頁（相對路徑 iframe src，無 base64）
NAV = """<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>四器導覽（多檔案版）</title>
<style>*{box-sizing:border-box}html,body{margin:0;height:100%;background:#10131a;color:#e8eaf0;
font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif}
#app{display:flex;flex-direction:column;height:100%;height:100dvh}
header{padding:10px 12px;font-size:13px;border-bottom:1px solid #262c3a}
.tabs{display:flex;gap:6px;overflow-x:auto;padding:8px 12px;flex:none}
.tab{flex:none;padding:8px 12px;border:1px solid #333c50;border-radius:18px;background:#171c27;
color:#aeb7c8;font-size:12px;cursor:pointer;white-space:nowrap}
.tab.on{background:#1d5f74;border-color:#3aa7bf;color:#fff}
#st{flex:1;min-height:0;position:relative}
iframe{position:absolute;inset:0;width:100%;height:100%;border:0;display:none}
iframe.on{display:block}</style></head><body><div id="app">
<header>四器導覽 · 相對路徑載入（需與四份 HTML 同目錄）· 拖拽旋轉／滾輪縮放</header>
<div class="tabs" id="t"></div><div id="st"></div></div>
<script>
var I=[["菩提無礙壺","index.html"],["舍利子空相水洗","wash-basin/index.html"],
["小鹿三視","deer-3d/index.html"],["般若自在燒壺","prajna-kettle-3d/index.html"]];
var t=document.getElementById('t'),st=document.getElementById('st'),F={};
I.forEach(function(x,i){var b=document.createElement('button');b.className='tab';b.textContent=(i+1)+' '+x[0];
 b.onclick=function(){o(i);};t.appendChild(b);});
function o(i){[].forEach.call(t.children,function(b,j){b.className='tab'+(j===i?' on':'');});
 if(!F[i]){var f=document.createElement('iframe');f.src=I[i][1];f.title=I[i][0];st.appendChild(f);F[i]=f;}
 Object.keys(F).forEach(function(k){F[k].className=(+k===i?'on':'');});}
o(0);</script></body></html>
"""
zip_path = os.path.join(ROOT, "四器三维可旋转_多文件兜底包.zip")
with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
    for it in ITEMS:
        z.write(os.path.join(ROOT, it["file"]), it["file"])
    z.writestr("导航.html", NAV)

print(json.dumps(dict(v2=out, v2_bytes=os.path.getsize(out), zip=zip_path,
                      zip_bytes=os.path.getsize(zip_path),
                      change="移除 blob: iframe.src → 同源 contentDocument.open/write/close；"
                             "加 canvas 實檢、明確錯誤、相對路徑兜底"),
                 ensure_ascii=False, indent=2))
