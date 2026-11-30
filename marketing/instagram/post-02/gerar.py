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
 """<div class="pad" style="top:110px"><span class="tagp">NOVIDADE NO APP</span></div>
 <div class="pad" style="top:260px"><h1>Agora você<br>pode <span class="p">falar</span><br>com o seu<br>diário</h1></div>
 <div class="pad" style="top:960px"><p>Lance o gasto <b style="font-weight:800">falando</b>.<br>Pergunte e ele <b style="font-weight:800">responde</b>.</p></div>
 <div class="pad" style="top:1130px;text-align:right"><p class="y" style="font-weight:800">Arrasta pro lado →</p></div>""",
 """<div class="pad" style="top:90px"><h2>Abasteceu?<br><span class="p">Só fale.</span></h2>
 <p style="margin-top:20px">Fale e ele preenche o formulário pra você.</p></div>
 <div class="phone"><div style="background-image:url(03-form-preenchido.png);background-position:0 -250px"></div></div>""",
 """<div class="pad" style="top:90px"><h2>Esse frete<br><span class="y">compensa?</span></h2>
 <p style="margin-top:20px">Pergunte. Ele faz a conta com os seus números.</p></div>
 <div class="phone"><div style="background-image:url(06-chat-frete.png);background-position:0 -100px"></div></div>""",
 """<div class="pad" style="top:90px"><h2>Pergunte<br><span class="y">o que quiser</span></h2></div>
 <div class="pad" style="top:400px">
 <div class="q">Quanto gastei de diesel este mês?</div>
 <div class="q">Qual viagem deu mais lucro por km?</div>
 <div class="q">Meu consumo está normal?</div>
 <div class="q">Quanto sobrou do último frete?</div></div>
 <div class="pad" style="top:1090px"><p>Ele olha os seus lançamentos<br>e responde com número.</p></div>""",
 """<div class="pad" style="top:90px"><h2>Você <span class="g">confere</span><br>antes de salvar</h2></div>
 <ul class="pad" style="top:360px;padding:0">
 <li>🎤 Fala o que gastou</li>
 <li>📝 O app preenche tudo</li>
 <li>👀 Você olha os valores</li>
 <li>✅ Toca em Salvar</li></ul>
 <div class="pad" style="top:1000px"><p>Nada é salvo sozinho.<br>A IA pode errar, por isso a última palavra é sua.</p></div>""",
 """<div class="pad" style="top:110px"><span class="tag">DIÁRIO DE BORDO</span></div>
 <div class="pad" style="top:250px"><h1>Já está<br><span class="y">no app</span></h1></div>
 <ul class="pad" style="top:600px;padding:0">
 <li>Lançar falando <span class="y">✓</span></li>
 <li>Pergunte ao Diário <span class="y">✓</span></li>
 <li>Quanto sobrou de cada viagem <span class="y">✓</span></li>
 <li>7 dias de garantia <span class="y">✓</span></li></ul>
 <div class="pad" style="top:1080px"><div style="background:#f2b705;color:#16181b;font-family:BC;font-size:64px;text-align:center;padding:22px;border-radius:16px">TOQUE NO LINK DA BIO</div></div>""",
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
