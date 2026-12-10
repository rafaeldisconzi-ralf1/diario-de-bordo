import json, sys, pathlib
here = pathlib.Path(__file__).parent
ZE = (here / 'ze.svg').read_text()
BASE = (here / 'base.html').read_text()
AB = dict(el='Teste 7 dias<br><span class="yel">grátis</span>', ep='Comenta APP', es='Sem cartão · R$ 19,90 por mês')
V = {}
# ---------- V50 Caminhão parado custa quanto por dia? (só cards, sem voz) ----------
# fixos: parcela 8.400 + seguro 1.350 + IPVA/licenc. 300 + rastreador 150 = 10.200; ÷ 30 = 340/dia; 3 dias = 1.020
V['parado'] = dict(TOT=22.6, ft=[3.3, 17.8], end=dict(a=18.0), endtxt=AB, ph=[], ze=[],
 html="""
<div class="abs tag" id="h0" style="top:480px">Conta do caminhão</div>
<div class="abs big" id="h1" style="top:620px;font-size:176px">Caminhão<br><span class="red">parado</span><br>custa quanto?</div>
<div class="abs cm by" id="cn" style="top:330px"><div class="l">Custo fixo<br>do mês</div><div class="v yel" id="cnv">R$ 0</div></div>
<div class="abs row" id="r1" style="top:620px"><span>Parcela</span><span class="red">R$ 8.400</span></div>
<div class="abs row" id="r2" style="top:750px"><span>Seguro</span><span class="red">R$ 1.350</span></div>
<div class="abs row" id="r3" style="top:880px"><span>IPVA e licenc.</span><span class="red">R$ 300</span></div>
<div class="abs row" id="r4" style="top:1010px"><span>Rastreador</span><span class="red">R$ 150</span></div>
<div class="abs cm br" id="sb" style="top:330px"><div class="l">Parado<br>por dia</div><div class="v red">R$ 340</div></div>
<div class="abs chip" id="d1" style="top:640px;font-size:58px">R$ 10.200 ÷ 30 dias</div>
<div class="abs row" id="r5" style="top:790px"><span>3 dias parado</span><span class="red">− R$ 1.020</span></div>
<div class="abs big" id="q1" style="top:1010px;font-size:124px">Parou?<br><span class="yel">Lança a diária</span></div><style>#ft{top:1480px!important}</style>""",
 anim="""
 vis('#h0',0,3.2);pop('#h0',0,.9,X);vis('#h1',0.3,3.2);pop('#h1',0.3,.8);
 vis('#cn',3.3,12.2);pop('#cn',3.3,.9);
 slide('#r1',5.0,12.2);slide('#r2',6.8,12.2);slide('#r3',8.6,12.2);slide('#r4',10.4,12.2);
 {const v=__t<5.0?0:__t<5.9?8400*eo((__t-5.0)/.8):__t<6.8?8400:__t<7.6?8400+1350*eo((__t-6.8)/.7):__t<8.6?9750:__t<9.3?9750+300*eo((__t-8.6)/.6):__t<10.4?10050:10050+150*eo((__t-10.4)/.6);$('#cnv').textContent='R$ '+fmi(v)}
 vis('#sb',12.3,17.7);pop('#sb',12.3,.9);
 vis('#d1',13.9,17.7);pop('#d1',13.9,.7,X);
 slide('#r5',15.2,17.7);
 vis('#q1',16.4,17.7);pop('#q1',16.4,.8);""")

# ---------- V52 Gastos pequenos que somem no caderninho (só cards, sem voz) ----------
# 80 + 60 + 40 = 180 por viagem; x 8 viagens = 1.440
V['pequenos'] = dict(TOT=22.6, ft=[3.3, 17.8], end=dict(a=18.0), endtxt=AB, ph=[], ze=[],
 html="""
<div class="abs tag" id="h0" style="top:480px">Gastos pequenos</div>
<div class="abs big" id="h1" style="top:620px;font-size:170px">O que não<br>entra no<br><span class="yel">caderninho</span></div>
<div class="abs n" id="n1" style="top:330px">1</div><div class="abs nt" id="t1" style="top:335px"><div class="gr" style="font-size:62px">Chapa de descarga</div><div class="red" style="font-size:112px">R$ 80</div></div>
<div class="abs n" id="n2" style="top:590px">2</div><div class="abs nt" id="t2" style="top:595px"><div class="gr" style="font-size:62px">Borracharia</div><div class="red" style="font-size:112px">R$ 60</div></div>
<div class="abs n" id="n3" style="top:850px">3</div><div class="abs nt" id="t3" style="top:855px"><div class="gr" style="font-size:62px">Estacionamento</div><div class="red" style="font-size:112px">R$ 40</div></div>
<div class="abs chip" id="d0" style="top:1130px;font-size:58px">Cada um parece pouco</div>
<div class="abs cm by" id="cn" style="top:330px"><div class="l">Por<br>viagem</div><div class="v yel">R$ 180</div></div>
<div class="abs chip" id="d1" style="top:620px;font-size:58px">× 8 viagens no mês</div>
<div class="abs cm br" id="sb" style="top:770px"><div class="l">No mês</div><div class="v red" id="sbv">R$ 0</div></div>
<div class="abs big" id="q1" style="top:1060px;font-size:118px">Lançou na hora?<br><span class="grn">Nada some</span></div><style>#ft{top:1480px!important}</style>""",
 anim="""
 vis('#h0',0,3.2);pop('#h0',0,.9,X);vis('#h1',0.3,3.2);pop('#h1',0.3,.8);
 vis('#n1',3.3,11.9);pop('#n1',3.3,.8);slide('#t1',3.5,11.9);
 vis('#n2',5.5,11.9);pop('#n2',5.5,.8);slide('#t2',5.7,11.9);
 vis('#n3',7.7,11.9);pop('#n3',7.7,.8);slide('#t3',7.9,11.9);
 vis('#d0',9.9,11.9);pop('#d0',9.9,.7,X);
 vis('#cn',12.0,17.7);pop('#cn',12.0,.9);
 vis('#d1',13.6,17.7);pop('#d1',13.6,.7,X);
 vis('#sb',14.8,17.7);pop('#sb',14.8,.9);cnt('#sbv',14.9,1.2,0,1440,'R$ ');
 vis('#q1',16.3,17.7);pop('#q1',16.3,.8);""")

# ---------- V51 Zé: correr a 90 compensa? (voz velocidade.mp3, 28,76 s) ----------
# 1.000 km: 90 km/h a 2,3 km/l = 435 L; 80 km/h a 2,6 km/l = 385 L; diferença 50 L x R$ 6,20 = R$ 310; tempo: 12 h 30 - 11 h 07 = 1 h 23 (diz "uma hora e vinte")
V['velocidade'] = dict(TOT=29.3, ft=[3.5, 23.8], end=dict(a=23.96), endtxt=AB, ph=[],
 ze=[[0, 3.4, 'worried'], [22.98, 23.95, 'worried', 0, .9]],
 html="""
<div class="abs tag" id="h0" style="top:230px">Conta do Zé</div>
<div class="abs big" id="h1" style="top:1000px;font-size:140px">Correr a 90<br><span class="yel">chega antes?</span></div>
<div class="abs cm by" id="c1" style="top:300px"><div class="l">Correndo<br>a 90 km/h</div><div class="v yel">2,3 km/l</div></div>
<div class="abs row" id="e1" style="top:560px"><span>1.000 km ÷ 2,3</span></div>
<div class="abs cm br" id="c2" style="top:720px"><div class="l">Diesel<br>na viagem</div><div class="v red" id="c2v">0 L</div></div>
<div class="abs cm bg" id="c3" style="top:300px"><div class="l">Devagar<br>a 80 km/h</div><div class="v grn">2,6 km/l</div></div>
<div class="abs row" id="e2" style="top:560px"><span>1.000 km ÷ 2,6</span></div>
<div class="abs cm bg" id="c4" style="top:720px"><div class="l">Diesel<br>na viagem</div><div class="v grn" id="c4v">0 L</div></div>
<div class="abs cm br" id="c5" style="top:300px"><div class="l">A mais<br>de diesel</div><div class="v red" id="c5v">0 L</div></div>
<div class="abs chip" id="d1" style="top:560px;font-size:58px">× R$ 6,20 por litro</div>
<div class="abs cm br" id="c6" style="top:720px"><div class="l">A mais<br>por viagem</div><div class="v red" id="c6v">R$ 0</div></div>
<div class="abs cm by" id="c7" style="top:300px"><div class="l">Tempo<br>ganho</div><div class="v yel">1 h 20</div></div>
<div class="abs chip r" id="d2" style="top:560px;font-size:58px">Só isso</div>
<div class="abs big" id="q1" style="top:1000px;font-size:150px">Vale a<br><span class="grn">pena?</span></div><style>#ft{top:1480px!important}</style>""",
 anim="""
 vis('#h0',0,3.4);pop('#h0',0,.9,X);vis('#h1',0.3,3.4);pop('#h1',0.3,.8);
 vis('#c1',3.43,11.0);pop('#c1',3.43,.9);
 slide('#e1',7.44,11.0);vis('#c2',8.9,11.0);pop('#c2',8.9,.9);cnt('#c2v',9.0,1.0,0,435,'',' L');
 vis('#c3',11.11,15.9);pop('#c3',11.11,.9);
 slide('#e2',12.2,15.9);vis('#c4',13.7,15.9);pop('#c4',13.7,.9);cnt('#c4v',13.8,1.0,0,385,'',' L');
 vis('#c5',15.99,20.7);pop('#c5',15.99,.9);cnt('#c5v',16.1,1.0,0,50,'',' L');
 vis('#d1',17.0,20.7);pop('#d1',17.0,.7,X);
 vis('#c6',18.91,20.7);pop('#c6',18.91,.9);cnt('#c6v',19.0,.9,0,310,'R$ ');
 vis('#c7',20.8,22.9);pop('#c7',20.8,.9);vis('#d2',21.9,22.9);pop('#d2',21.9,.7,X);
 vis('#q1',22.98,23.95);pop('#q1',22.98,.8);""")

def build(k):
    s = V[k]
    et = s['endtxt']
    h = (BASE.replace('%%ZE%%', ZE).replace('%%HTML%%', s['html']).replace('%%ANIM%%', s['anim'])
         .replace('%%TOT%%', str(s['TOT'])).replace('%%PH%%', json.dumps(s['ph'], ensure_ascii=False))
         .replace('%%ZEV%%', json.dumps(s['ze'])).replace('%%END%%', json.dumps(s['end'])).replace('%%FT%%', json.dumps(s['ft']))
         .replace('%%EL%%', et['el']).replace('%%EP%%', et['ep']).replace('%%ES%%', et['es']))
    (here / f'index-{k}.html').write_text(h)

for k in (sys.argv[1:] or V):
    build(k)
print('ok', list(sys.argv[1:] or V))
