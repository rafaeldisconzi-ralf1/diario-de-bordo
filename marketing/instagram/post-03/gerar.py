import subprocess, os
css = """
@font-face{font-family:BC;src:url(barlow-condensed-latin-800-normal.woff2)}
@font-face{font-family:B;font-weight:600;src:url(barlow-latin-600-normal.woff2)}
@font-face{font-family:B;font-weight:800;src:url(barlow-latin-800-normal.woff2)}
*{margin:0;box-sizing:border-box}
body{width:1080px;height:1350px;background:#16181b;color:#f4f3ee;font-family:B;font-weight:600;position:relative;overflow:hidden}
.road{position:absolute;left:0;right:0;bottom:0;height:70px;background:#22252a}
.road i{position:absolute;top:31px;height:8px;width:110px;background:#f2b705}
.tag{display:inline-block;background:#f2b705;color:#16181b;font-family:BC;font-size:44px;padding:8px 22px;letter-spacing:1px}
.tagp{display:inline-block;background:#6d28d9;color:#fff;font-family:BC;font-size:44px;padding:8px 22px;letter-spacing:1px}
h1{font-family:BC;font-size:132px;line-height:.95;text-transform:uppercase}
h2{font-family:BC;font-size:96px;line-height:.98;text-transform:uppercase}
.y{color:#f2b705}.g{color:#5fd39a}.p{color:#b794f6}
p{font-size:44px;line-height:1.3}
.pad{position:absolute;left:80px;right:80px}
.num{position:absolute;right:60px;top:60px;font-family:BC;font-size:36px;color:#6b6f76}
.phone{position:absolute;left:50%;transform:translateX(-50%);width:560px;height:780px;border-radius:56px;background:#22252a;padding:18px;bottom:110px}
.phone div{width:100%;height:100%;border-radius:40px;overflow:hidden;background-size:100% auto;background-repeat:no-repeat}
li{font-size:50px;list-style:none;padding:16px 0;border-bottom:2px solid #2c3036;line-height:1.15}
.q{background:#22252a;border-left:10px solid #6d28d9;border-radius:14px;padding:26px 30px;font-size:50px;line-height:1.15;margin-bottom:26px}
"""
road = '<div class="road">' + ''.join(f'<i style="left:{x}px"></i>' for x in range(40,1080,200)) + '</div>'
slides = [
 """<div class="pad" style="top:110px"><span class="tag">NOVIDADE NO APP</span></div>
 <div class="pad" style="top:260px"><h1>Teste o<br>app <span class="g">7 dias</span><br><span class="y">grátis</span></h1></div>
 <div class="pad" style="top:900px"><p>Lance frete, diesel e gastos.<br>Veja <b style="font-weight:800">quanto sobrou</b> da viagem.</p></div>
 <div class="pad" style="top:1130px;text-align:right"><p class="y" style="font-weight:800">Arrasta pro lado →</p></div>""",
 """<div class="pad" style="top:90px"><h2>Sem cartão.<br>Sem Pix.<br><span class="y">Só o e-mail.</span></h2></div>
 <ul class="pad" style="top:520px;padding:0">
 <li>1️⃣ Toque no link da bio</li>
 <li>2️⃣ Digite o seu e-mail</li>
 <li>3️⃣ Coloque o código de 6 números</li>
 <li>4️⃣ Pronto: já pode lançar a viagem</li></ul>
 <div class="pad" style="top:1100px"><p>Leva menos de 1 minuto.</p></div>""",
 """<div class="pad" style="top:90px"><h2>No teste você<br><span class="g">usa o app</span></h2></div>
 <ul class="pad" style="top:360px;padding:0">
 <li>🚛 Lança frete e viagem <span class="g">✓</span></li>
 <li>⛽ Lança diesel e gastos <span class="g">✓</span></li>
 <li>🛏️ Lança diárias <span class="g">✓</span></li>
 <li>💰 Vê quanto sobrou <span class="g">✓</span></li></ul>
 <div class="pad" style="top:1010px"><p>Tudo funcionando por 7 dias,<br>do jeito que o motorista usa.</p></div>""",
 """<div class="pad" style="top:90px"><h2>A <span class="p">IA</span> vem com<br>a <span class="y">assinatura</span></h2></div>
 <div class="pad" style="top:420px">
 <div class="q">🔒 Lançar falando</div>
 <div class="q">🔒 Pergunte ao Diário</div></div>
 <div class="pad" style="top:780px"><p>No teste grátis a IA fica trancada.<br>Quem assina libera as duas na hora.</p></div>""",
 """<div class="pad" style="top:110px"><span class="tag">DIÁRIO DE BORDO</span></div>
 <div class="pad" style="top:250px"><h1>Gostou?<br><span class="y">R$ 19,90</span><br>por mês</h1></div>
 <ul class="pad" style="top:790px;padding:0">
 <li>Não cobra sozinho <span class="g">✓</span></li>
 <li>Seus lançamentos ficam guardados <span class="g">✓</span></li>
 <li>7 dias de garantia <span class="g">✓</span></li></ul>
 <div class="pad" style="top:1130px"><div style="background:#f2b705;color:#16181b;font-family:BC;font-size:64px;text-align:center;padding:22px;border-radius:16px">TESTE GRÁTIS: LINK DA BIO</div></div>""",
]
n=len(slides)
for i,s in enumerate(slides,1):
    html=f'<html><head><meta charset="utf-8"><style>{css}</style></head><body><div class="num">{i}/{n}</div>{s}{road}</body></html>'
    open(f's{i}.html','w').write(html)
    subprocess.run(['google-chrome','--headless','--no-sandbox','--disable-gpu','--hide-scrollbars','--window-size=1080,1350','--virtual-time-budget=3000',f'--screenshot=slide-{i}.png',f'file://{os.getcwd()}/s{i}.html'],stderr=subprocess.DEVNULL)
from PIL import Image
ims=[Image.open(f'slide-{i}.png').convert('RGB').resize((360,450)) for i in range(1,n+1)]
c=Image.new('RGB',(370*3,460*2),'white')
for i,im in enumerate(ims): c.paste(im,((i%3)*370,(i//3)*460))
c.save('contato.png')
