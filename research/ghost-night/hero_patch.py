import re,base64,hashlib,io,json,pathlib
from PIL import Image,ImageDraw,ImageFilter

def apply(s,P):
 def rep(a,b):
  nonlocal s
  assert s.count(a)==1,(a[:100],s.count(a));s=s.replace(a,b,1)
 d=json.loads(re.search(r'const l2data=(\{[^\n]+\});',s)[1])
 source=base64.b64decode(d['texture'],validate=True)
 im=Image.open(io.BytesIO(source)).convert('RGB');assert im.size==(2048,1024)
 im=im.crop((0,0,420,890))
 # Hand-traced mask of the actual existing front projection, not invented new art.
 pts=[(145,76),(153,53),(181,42),(192,33),(224,30),(248,39),(266,54),(278,76),(261,100),(251,121),(250,146),(244,166),(262,185),(286,189),(316,191),(339,197),(358,208),(374,230),(387,257),(377,269),(371,258),(368,291),(365,354),(358,397),(343,420),(328,420),(315,405),(310,389),(313,458),(324,535),(336,635),(344,725),(323,735),(326,802),(286,817),(277,834),(280,861),(302,889),(231,889),(222,869),(209,843),(200,844),(190,872),(180,889),(115,889),(134,859),(142,835),(142,818),(86,813),(89,737),(72,737),(81,647),(99,553),(115,463),(115,405),(101,421),(82,422),(67,405),(59,374),(56,300),(56,267),(49,265),(55,239),(63,218),(79,204),(100,195),(121,191),(151,190),(165,170),(166,147),(159,128),(155,104)]
 mask=Image.new('L',im.size);ImageDraw.Draw(mask).polygon(pts,fill=255);mask=mask.filter(ImageFilter.GaussianBlur(1.4))
 bg=Image.new('RGB',im.size,(15,26,31));bg.paste(im,mask=mask);bg=bg.crop((31,20,398,880))
 out=io.BytesIO();bg.save(out,format='JPEG',quality=91,subsampling=0);photo=out.getvalue();(P/'hero-portrait.jpg').write_bytes(photo)
 root=pathlib.Path(__file__).parent
 css=(root/'hero.css').read_text();js=(root/'hero.js').read_text()
 rep('</style><div id="mobile-stage">',css+'\n</style><div id="mobile-stage">')
 rep('<button id="perspective">第一人称</button>','<button id="hero-info" aria-haspopup="dialog">主角信息 · 图鉴</button>')
 rep('<div id="menu" hidden><section>','<div id="menu" hidden><section id="menu-main">')
 html="""<article id="hero-book" role="dialog" aria-modal="true" aria-labelledby="hero-title" hidden>
 <header><div><small>華夏志怪 · 人物图鉴</small><h2 id="hero-title">无名 · 小僵尸</h2></div><button id="hero-close" aria-label="关闭主角图鉴">返回</button></header>
 <div class="hero-layout"><figure><img id="hero-photo" alt="无名小僵尸身着深色官服、双臂前伸的正面角色图像" src="data:image/jpeg;base64,"""+base64.b64encode(photo).decode()+""""><figcaption>人物原设 · 荒山夜路</figcaption></figure>
 <div class="hero-record"><div class="hero-kicker">第一章 · 尸从土出</div><dl><dt>姓名</dt><dd>无名</dd><dt>身份</dt><dd>初醒的小僵尸</dd><dt>来历</dt><dd>不详，生前记忆散失</dd><dt>衣着</dt><dd>旧官服、官帽、长辫</dd><dt>习性</dt><dd>僵行而跳，夜游山野，喜在棺中小憩</dd><dt>心性</dt><dd>好奇、懵懂，视山野幽灵如寻常邻人</dd></dl>
 <h3>残卷所记</h3><p>月下初醒，只见一双苍白的手。沿着山间灯火走去，陌生的义庄竟有几分熟悉。无名牌位与残簿，是否与他的来历有关？</p><p class="hero-note">更多身世，尚待寻访。</p></div></div></article>"""
 rep('</section></div><div id="mobile-toast"', '</section>'+html+'</div><div id="mobile-toast"')
 # Keep the old hidden asset and diagnostics as compatibility baseline. The public and internal mode cannot enable third person.
 rep('third=!!v;rig.setEnabled(!third);','third=false;rig.setEnabled(!third);')
 rep("document.getElementById('perspective').textContent=third?'第三人称':'第一人称';","")
 rep("toggle:()=>set(!third)","toggle:()=>set(false)")
 rep('function setPause(v){',''+js+'\nfunction setPause(v){if(!v)heroBook.hide(false);')
 rep("menu.addEventListener('click',e=>{if(e.target===menu)setPause(false)});document.getElementById('perspective').onclick=()=>{if(!running)return;perspective.toggle();if(!paused)tick(0)};","menu.addEventListener('click',e=>{if(e.target===menu){if(heroBook.open())heroBook.hide();else setPause(false)}});document.getElementById('hero-info').onclick=()=>heroBook.show();")
 rep("if(k==='escape'&&running){setPause(!paused);return}","if(k==='escape'&&running){if(heroBook.open())heroBook.hide();else setPause(!paused);return}")
 rep('window.qa={','window.qa={heroBook:heroBook.inspect,')
 return s,{'source_sha':hashlib.sha256(source).hexdigest(),'portrait_sha':hashlib.sha256(photo).hexdigest(),'width':367,'height':860,'bytes':len(photo),'source':'existing L2 texture front projection, manual mask, no new network request','legacy_asset_retained':True}
