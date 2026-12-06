import json, sys, pathlib
here = pathlib.Path(__file__).parent
ZE = (here / 'ze.svg').read_text()
BASE = (here / 'base.html').read_text()
AB = dict(el='Teste 7 dias<br><span class="yel">grátis</span>', ep='Comenta APP', es='Sem cartão · R$ 19,90 por mês')
V = {}
# ---------- V45 Frete de R$ 5.000: quanto sobra? (só cards, sem voz) ----------
# conta: 800 km ÷ 2,5 = 320 L × 6,20 = 1.984; 5.000 − 1.984 = 3.016; − 220 = 2.796; − 150 = 2.646
V['contas'] = dict(TOT=22.6, ft=[3.3, 17.8], end=dict(a=18.0), endtxt=AB, ph=[], ze=[],
 html="""
<div class="abs tag" id="h0" style="top:520px">Frete de exemplo</div>
<div class="abs big" id="h1" style="top:660px;font-size:190px">Frete de<br><span class="yel">R$ 5.000</span><br>quanto sobra?</div>
<div class="abs cm by" id="cn" style="top:330px"><div class="l">Frete<br>800 km</div><div class="v yel" id="cnv">R$ 5.000</div></div>
<div class="abs row" id="r1" style="top:640px"><span>Diesel</span><span class="red">− R$ 1.984</span></div>
<div class="abs chip" id="d1" style="top:790px;font-size:54px">320 litros × R$ 6,20</div>
<div class="abs row" id="r2" style="top:930px"><span>Pedágio</span><span class="red">− R$ 220</span></div>
<div class="abs row" id="r3" style="top:1070px"><span>Comida</span><span class="red">− R$ 150</span></div>
<div class="abs cm bg" id="sb" style="top:330px"><div class="l">Sobra</div><div class="v grn">R$ 2.646</div></div>
<div class="abs chip" id="d2" style="top:1220px;font-size:54px">antes dos outros gastos</div>
<div class="abs big" id="q1" style="top:1330px;font-size:104px">A conta fecha <span class="grn">sozinha</span></div><style>#ft{top:1480px!important}</style>""",
 anim="""
 vis('#h0',0,3.2);pop('#h0',0,.9,X);vis('#h1',0.3,3.2);pop('#h1',0.3,.8);
 vis('#cn',3.3,12.2);pop('#cn',3.3,.9);
 slide('#r1',5.0,17.7);vis('#d1',5.6,17.7);pop('#d1',5.6,.7,X);
 slide('#r2',8.3,17.7);slide('#r3',10.3,17.7);
 {const v=__t<5.4?5000:__t<7.4?5000-1984*eo((__t-5.4)/1.2):__t<8.7?3016:__t<9.4?3016-220*eo((__t-8.7)/.6):__t<10.7?2796:2796-150*eo((__t-10.7)/.6);$('#cnv').textContent='R$ '+fmi(v)}
 vis('#sb',12.3,17.7);pop('#sb',12.3,.9);
 vis('#d2',13.8,17.7);pop('#d2',13.8,.7,X);
 vis('#q1',15.4,17.7);pop('#q1',15.4,.8);""")

# ---------- V46 Zé: faturou mais, sobrou menos (voz faturou.mp3, 23,06 s) ----------
V['faturou'] = dict(TOT=23.8, ft=[3.4, 17.9], end=dict(a=17.95), endtxt=AB, ph=[],
 ze=[[0, 3.35, 'worried'], [12.4, 14.9, 'worried', 0, .9]],
 html="""
<div class="abs tag" id="h0" style="top:230px">Conta do Zé</div>
<div class="abs big" id="h1" style="top:1000px;font-size:140px">Faturou mais<br><span class="yel">sobrou menos?</span></div>
<div class="abs cm by" id="pa" style="top:300px"><div class="l">Outubro<br>faturou</div><div class="v yel">R$ 42.000</div></div>
<div class="abs row" id="r1" style="top:540px"><span>Sobrou</span><span class="red">R$ 4.800</span></div>
<div class="abs cm" id="pb" style="top:720px;border:5px solid #c9c5ba"><div class="l">Novembro<br>faturou</div><div class="v">R$ 36.000</div></div>
<div class="abs row" id="r2" style="top:960px"><span>Sobrou</span><span class="grn">R$ 7.600</span></div>
<div class="abs big" id="q1" style="top:1000px;font-size:128px">Rodar mais<br>não é <span class="yel">sobrar mais</span></div>
<div class="abs badge" id="s0" style="top:330px;font-size:64px">Sobrou de cada mês</div>
<div class="abs row" id="s1" style="top:520px"><span>Outubro</span><span class="red">R$ 4.800</span></div>
<div class="abs row" id="s2" style="top:670px"><span>Novembro</span><span class="grn">R$ 7.600</span></div>""",
 anim="""
 vis('#h0',0,3.35);pop('#h0',0,.9,X);vis('#h1',0.3,3.35);pop('#h1',0.3,.8);
 vis('#pa',3.37,12.3);pop('#pa',3.37,.9);slide('#r1',6.0,12.3);
 vis('#pb',7.88,12.3);pop('#pb',7.88,.9);slide('#r2',10.2,12.3);
 vis('#q1',12.4,14.95);pop('#q1',12.4,.8);
 vis('#s0',15.0,17.9);pop('#s0',15.0,.7,X);slide('#s1',15.7,17.9);slide('#s2',16.5,17.9);""")
# ---------- V47 Zé: diesel subiu 20 centavos (voz diesel20.mp3, 24,03 s) ----------
# conta: 400 L x R$ 0,20 = R$ 80 por viagem; x 5 viagens = R$ 400
V['diesel20'] = dict(TOT=24.7, ft=[3.5, 18.7], end=dict(a=18.75), endtxt=AB, ph=[],
 ze=[[0, 3.4, 'worried'], [16.5, 18.75, 'happy', 0, .9]],
 html="""
<div class="abs tag" id="h0" style="top:230px">Conta do Zé</div>
<div class="abs big" id="h1" style="top:1000px;font-size:150px">Diesel subiu<br><span class="yel">20 centavos</span></div>
<div class="abs chip r" id="h2" style="top:1350px">Parece pouco?</div>
<div class="abs cm by" id="c1" style="top:300px"><div class="l">Zé gasta<br>por viagem</div><div class="v yel">400 L</div></div>
<div class="abs row" id="e1" style="top:560px"><span>R$ 0,20 × 400 L</span></div>
<div class="abs cm br" id="c2" style="top:720px"><div class="l">A mais<br>por viagem</div><div class="v red">R$ 80</div></div>
<div class="abs chip" id="d1" style="top:340px">5 viagens no mês</div>
<div class="abs row" id="m1" style="top:520px"><span>R$ 80 × 5 viagens</span></div>
<div class="abs cm br" id="c3" style="top:700px"><div class="l">A mais<br>no mês</div><div class="v red" id="c3v">R$ 0</div></div>
<div class="abs chip" id="f1" style="top:1020px">Frete: igual</div>
<div class="abs chip r" id="f2" style="top:1170px">Sobra: menor</div>
<div class="abs big" id="q1" style="top:1000px;font-size:130px">A conta fecha<br><span class="grn">sozinha</span></div>""",
 anim="""
 vis('#h0',0,3.4);pop('#h0',0,.9,X);vis('#h1',0.3,3.4);pop('#h1',0.3,.8);vis('#h2',2.33,3.4);pop('#h2',2.33,.7,X);
 vis('#c1',3.42,10.9);pop('#c1',3.42,.9);
 slide('#e1',6.2,10.9);vis('#c2',8.7,10.9);pop('#c2',8.7,.9);
 vis('#d1',10.98,16.4);pop('#d1',10.98,.7,X);slide('#m1',11.4,16.4);
 vis('#c3',12.4,16.4);pop('#c3',12.4,.9);cnt('#c3v',12.5,1.0,0,400,'R$ ');
 vis('#f1',14.14,16.4);pop('#f1',14.14,.7,X);vis('#f2',15.31,16.4);pop('#f2',15.31,.7,X);
 vis('#q1',16.5,18.7);pop('#q1',16.5,.8);""")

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
