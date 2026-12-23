import json, sys, pathlib
here = pathlib.Path(__file__).parent
ZE = (here / 'ze.svg').read_text()
BASE = (here / 'base.html').read_text()
AB = dict(el='Teste 7 dias<br><span class="yel">grátis</span>', ep='Comenta APP', es='Sem cartão · R$ 19,90 por mês')
V = {}
# ---------- V50 Caminhão parado custa quanto por dia? (só cards, sem voz) ----------
# fixos: parcela 8.400 + seguro 1.350 + IPVA/licenc. 300 + rastreador 150 = 10.200; ÷ 30 = 340/dia; 3 dias = 1.020
# ---------- V53 Pneu de R$ 12.000 em 10x (só cards; mostra o gasto parcelado novo do app) ----------
# 12.000 ÷ 10 = 1.200 por mês
V['pneu'] = dict(TOT=22.6, ft=[3.3, 17.8], end=dict(a=18.0), endtxt=AB, ph=[], ze=[],
 html="""
<div class="abs tag" id="h0" style="top:480px">Novo no app</div>
<div class="abs big" id="h1" style="top:620px;font-size:176px">Pneu de<br><span class="yel">R$ 12.000</span><br>em 10x</div>
<div class="abs chip r" id="a0" style="top:300px;font-size:58px">Lançou tudo de uma vez?</div>
<div class="abs cm br" id="a1" style="top:450px"><div class="l">Mês da<br>compra</div><div class="v red">− R$ 12.000</div></div>
<div class="abs row" id="a2" style="top:710px"><span>Mês seguinte</span><span class="grn">R$ 0</span></div>
<div class="abs big" id="a3" style="top:900px;font-size:130px">A conta<br><span class="red">mente</span></div>
<div class="abs chip g" id="b0" style="top:300px;font-size:58px">Lançou parcelado?</div>
<div class="abs cm bg" id="b1" style="top:450px"><div class="l">Por mês<br>em 10x</div><div class="v grn" id="b1v">R$ 0</div></div>
<div class="abs row" id="b2" style="top:720px"><span>Janeiro · 1/10</span><span>R$ 1.200</span></div>
<div class="abs row" id="b3" style="top:850px"><span>Fevereiro · 2/10</span><span>R$ 1.200</span></div>
<div class="abs row" id="b4" style="top:980px"><span>Março · 3/10</span><span>R$ 1.200</span></div>
<div class="abs big" id="q1" style="top:1130px;font-size:128px">Uma parcela<br><span class="grn">por mês</span></div><style>#ft{top:1480px!important}</style>""",
 anim="""
 vis('#h0',0,3.2);pop('#h0',0,.9,X);vis('#h1',0.3,3.2);pop('#h1',0.3,.8);
 vis('#a0',3.3,9.4);pop('#a0',3.3,.7,X);
 vis('#a1',4.2,9.4);pop('#a1',4.2,.9);
 slide('#a2',6.0,9.4);
 vis('#a3',7.4,9.4);pop('#a3',7.4,.8);
 vis('#b0',9.6,17.7);pop('#b0',9.6,.7,X);
 vis('#b1',10.4,17.7);pop('#b1',10.4,.9);cnt('#b1v',10.5,1.0,0,1200,'R$ ');
 slide('#b2',12.2,17.7);slide('#b3',13.4,17.7);slide('#b4',14.6,17.7);
 vis('#q1',15.9,17.7);pop('#q1',15.9,.8);""")

# ---------- V55 Natal na estrada (só cards, sem números) ----------
V['natal'] = dict(TOT=15.4, ft=[99, 99], end=dict(a=10.8), endtxt=AB, ph=[], ze=[],
 html="""
<div class="abs tag" id="h0" style="top:520px">Feliz Natal</div>
<div class="abs big" id="h1" style="top:660px;font-size:200px">Natal<br><span class="yel">na estrada</span></div>
<div class="abs big" id="q1" style="top:560px;font-size:128px">Quem roda<br>hoje merece<br><span class="grn">voltar</span> com<br>a conta feita</div>
<div class="abs chip" id="d1" style="top:1180px;font-size:66px">Boa estrada, caminhoneiro</div>""",
 anim="""
 vis('#h0',0,3.2);pop('#h0',0,.9,X);vis('#h1',0.3,3.2);pop('#h1',0.3,.8);
 vis('#q1',3.4,10.7);pop('#q1',3.4,.8);
 vis('#d1',7.0,10.7);pop('#d1',7.0,.7,X);""")

# ---------- V56 Meta 2027: sobrar R$ 6.000 por mês ----------
# 6.000 ÷ 1.500 = 4 viagens; 3 x 1.500 = 4.500; faltam 1.500
V['meta'] = dict(TOT=22.6, ft=[3.3, 17.8], end=dict(a=18.0), endtxt=AB, ph=[], ze=[],
 html="""
<div class="abs tag" id="h0" style="top:480px">Meta 2027</div>
<div class="abs big" id="h1" style="top:620px;font-size:176px">Sobrar<br><span class="yel">R$ 6.000</span><br>por mês</div>
<div class="abs cm by" id="c1" style="top:330px"><div class="l">Meta<br>do mês</div><div class="v yel">R$ 6.000</div></div>
<div class="abs row" id="r1" style="top:620px"><span>Sobra por viagem</span><span class="grn">R$ 1.500</span></div>
<div class="abs chip" id="d1" style="top:800px;font-size:58px">R$ 6.000 ÷ R$ 1.500</div>
<div class="abs cm bg" id="c2" style="top:960px"><div class="l">Viagens<br>no mês</div><div class="v grn" id="c2v">0</div></div>
<div class="abs cm br" id="c3" style="top:330px"><div class="l">Fez só<br>3 viagens</div><div class="v red">R$ 4.500</div></div>
<div class="abs chip r" id="d2" style="top:640px;font-size:58px">Faltaram R$ 1.500</div>
<div class="abs big" id="q1" style="top:900px;font-size:112px">Veja isso<br><span class="grn">antes do fim do mês</span></div><style>#ft{top:1480px!important}</style>""",
 anim="""
 vis('#h0',0,3.2);pop('#h0',0,.9,X);vis('#h1',0.3,3.2);pop('#h1',0.3,.8);
 vis('#c1',3.3,12.2);pop('#c1',3.3,.9);
 slide('#r1',5.2,12.2);
 vis('#d1',7.0,12.2);pop('#d1',7.0,.7,X);
 vis('#c2',8.8,12.2);pop('#c2',8.8,.9);cnt('#c2v',8.9,.8,0,4);
 vis('#c3',12.4,17.7);pop('#c3',12.4,.9);
 vis('#d2',14.2,17.7);pop('#d2',14.2,.7,X);
 vis('#q1',15.8,17.7);pop('#q1',15.8,.8);""")

# ---------- V54 Zé: consumo caiu de 2,5 para 2,3 (voz consumo.mp3, 24,53 s) ----------
# 1.000 km: 400 L (2,5) x 435 L (2,3) = 35 L a mais; x R$ 6,20 = R$ 217; x 5 viagens = R$ 1.085
V['consumo'] = dict(TOT=25.0, ft=[3.7, 19.5], end=dict(a=19.62), endtxt=AB, ph=[],
 ze=[[0, 3.65, 'worried'], [17.72, 19.6, 'shock', 0, .9]],
 html="""
<div class="abs tag" id="h0" style="top:230px">Conta do Zé</div>
<div class="abs big" id="h1" style="top:1000px;font-size:140px">Consumo caiu<br><span class="yel">e ninguém viu</span></div>
<div class="abs cm by" id="c1" style="top:300px"><div class="l">Antes</div><div class="v yel">2,5 km/l</div></div>
<div class="abs cm br" id="c2" style="top:540px"><div class="l">Agora</div><div class="v red">2,3 km/l</div></div>
<div class="abs cm br" id="c3" style="top:790px"><div class="l">A mais em<br>1.000 km</div><div class="v red" id="c3v">0 L</div></div>
<div class="abs chip" id="d1" style="top:330px;font-size:60px">35 L × R$ 6,20</div>
<div class="abs cm br" id="c4" style="top:500px"><div class="l">A mais<br>por viagem</div><div class="v red" id="c4v">R$ 0</div></div>
<div class="abs chip" id="d2" style="top:330px;font-size:60px">5 viagens no mês</div>
<div class="abs cm br" id="c5" style="top:500px"><div class="l">A mais<br>no mês</div><div class="v red" id="c5v">R$ 0</div></div>
<div class="abs big" id="q1" style="top:1000px;font-size:150px">Nem<br><span class="red">percebeu</span></div><style>#ft{top:1480px!important}</style>""",
 anim="""
 vis('#h0',0,3.65);pop('#h0',0,.9,X);vis('#h1',0.3,3.65);pop('#h1',0.3,.8);
 vis('#c1',3.7,9.9);pop('#c1',3.7,.9);vis('#c2',4.1,9.9);pop('#c2',4.1,.9);
 vis('#c3',6.6,9.9);pop('#c3',6.6,.9);cnt('#c3v',7.2,1.0,0,35,'',' L');
 vis('#d1',9.98,13.7);pop('#d1',9.98,.7,X);
 vis('#c4',11.0,13.7);pop('#c4',11.0,.9);cnt('#c4v',11.1,1.0,0,217,'R$ ');
 vis('#d2',13.8,17.65);pop('#d2',13.8,.7,X);
 vis('#c5',15.2,17.65);pop('#c5',15.2,.9);cnt('#c5v',15.3,1.2,0,1085,'R$ ');
 vis('#q1',17.72,19.6);pop('#q1',17.72,.8);""")

# ---------- V57 Zé: fechou 2026 sabendo quanto sobrou? (voz fechou.mp3, 20,61 s; sem números) ----------
V['fechou'] = dict(TOT=21.3, ft=[99, 99], end=dict(a=15.85), endtxt=AB, ph=[],
 ze=[[0, 5.1, 'worried'], [12.25, 15.85, 'happy', 0, .9]],
 html="""
<div class="abs tag" id="h0" style="top:230px">Fim de ano</div>
<div class="abs big" id="h1" style="top:1000px;font-size:128px">Fechou 2026<br><span class="yel">sabendo quanto<br>sobrou?</span></div>
<div class="abs n" id="n1" style="top:330px">1</div><div class="abs nt" id="t1" style="top:380px;font-size:84px">Quanto foi de diesel?</div>
<div class="abs n" id="n2" style="top:590px">2</div><div class="abs nt" id="t2" style="top:640px;font-size:84px">Quanto foi de diária?</div>
<div class="abs n" id="n3" style="top:850px">3</div><div class="abs nt" id="t3" style="top:900px;font-size:84px">Qual frete valeu mais?</div>
<div class="abs big" id="q1" style="top:1130px;font-size:112px">Sem lançar na hora,<br><span class="red">ninguém lembra</span></div>
<div class="abs big" id="q2" style="top:1000px;font-size:120px">Em 2027:<br><span class="grn">cada viagem<br>lançada</span></div>""",
 anim="""
 vis('#h0',0,5.1);pop('#h0',0,.9,X);vis('#h1',0.3,5.1);pop('#h1',0.3,.8);
 vis('#n1',5.4,12.0);pop('#n1',5.4,.8);slide('#t1',5.5,12.0);
 vis('#n2',6.65,12.0);pop('#n2',6.65,.8);slide('#t2',6.75,12.0);
 vis('#n3',7.95,12.0);pop('#n3',7.95,.8);slide('#t3',8.05,12.0);
 vis('#q1',9.75,12.0);pop('#q1',9.75,.8);
 vis('#q2',12.25,15.8);pop('#q2',12.25,.8);""")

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
