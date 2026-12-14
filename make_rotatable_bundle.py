#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把之前四個已交付的 3D 可旋轉 HTML **原樣**封裝成一個自包含切換頁。
不改任何既有 HTML 內容、不改幾何、不新增判據；只做 base64 封裝 + tab 導覽。
"""
import base64, os, hashlib, json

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

HTML = """<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<title>四器 · 三維可旋轉合集（之前項目原樣封裝）</title>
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
#busy{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;
 font-size:13px;color:#7f8ba1;pointer-events:none}
footer{flex:none;padding:7px 12px;border-top:1px solid #262c3a;font-size:11px;color:#7f8ba1;
 display:flex;justify-content:space-between;gap:10px;line-height:1.5}
footer b{color:#b9c3d4;font-weight:500}
</style></head><body>
<div id="app">
 <header>
  <h1>四器 · 三維可旋轉合集</h1>
  <div class="sub">之前四個設計項目的交付 HTML <b>原樣封裝</b>（base64 → Blob → iframe），
   未改幾何、未改判據、未改既有頁面內容；點標籤切換，進入後拖拽旋轉／滾輪縮放。</div>
 </header>
 <div class="tabs" id="tabs"></div>
 <div id="stage"><div id="busy">載入中…</div></div>
 <footer><span id="meta"></span><span>離線自足 · 零外鏈 · 需要 WebGL</span></footer>
</div>
""" + "".join('<script type="text/plain" id="b64_%s">%s</script>' % (it["id"], b)
              for it, b in zip(ITEMS, blobs)) + """
<script>
var ITEMS=__ITEMS__, URLS={}, FRAMES={}, cur=null;
var tabs=document.getElementById('tabs'), stage=document.getElementById('stage'),
    busy=document.getElementById('busy'), meta=document.getElementById('meta');
ITEMS.forEach(function(it,i){
 var b=document.createElement('button');b.className='tab';b.textContent=(i+1)+' '+it.name;
 b.onclick=function(){open(i);};tabs.appendChild(b);
});
function decode(id){
 if(URLS[id])return URLS[id];
 var b64=document.getElementById('b64_'+id).textContent.trim();
 var bin=atob(b64),u=new Uint8Array(bin.length);
 for(var i=0;i<bin.length;i++)u[i]=bin.charCodeAt(i);
 var text=new TextDecoder('utf-8').decode(u);
 var url=URL.createObjectURL(new Blob([text],{type:'text/html;charset=utf-8'}));
 URLS[id]=url;return url;
}
function open(i){
 var it=ITEMS[i];cur=it.id;
 [].forEach.call(tabs.children,function(b,j){b.className='tab'+(j===i?' on':'');});
 if(!FRAMES[it.id]){
  busy.style.display='flex';busy.textContent='載入 '+it.name+'…';
  var f=document.createElement('iframe');f.title=it.name;f.src=decode(it.id);
  f.onload=function(){busy.style.display='none';};
  stage.appendChild(f);FRAMES[it.id]=f;
 }else busy.style.display='none';
 Object.keys(FRAMES).forEach(function(k){FRAMES[k].className=(k===it.id?'on':'');});
 meta.innerHTML='<b>'+it.name+'</b> · '+it.sub+' · '+it.verts+' 頂點 · '+it.md5+
   '<br>'+it.keys+'（點一下畫面再按鍵）';
}
open(0);
</script></body></html>
""".replace("__ITEMS__", items_json)

out = os.path.join(ROOT, "四器三维可旋转合集.html")
with open(out, "w", encoding="utf-8") as f:
    f.write(HTML)
print(json.dumps(dict(out=out, bytes=os.path.getsize(out),
                     items=[dict(id=i["id"], file=i["file"], md5=i["md5"], bytes=i["bytes"])
                            for i in ITEMS]), ensure_ascii=False, indent=2))
