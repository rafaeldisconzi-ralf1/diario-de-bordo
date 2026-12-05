import json, sys, pathlib
here = pathlib.Path(__file__).parent
ZE = (here / 'ze.svg').read_text()
BASE = (here / 'base.html').read_text()
AB = dict(el='O que o Zé faz?', ep='Comenta A ou B', es='Amanhã: a conta')
V = {}
# ---------------- V38 Zé: pneu novo ou recapado (A ou B, números de exemplo) ----------------
V['pneu'] = dict(TOT=31.0, ft=[6.6, 27.9], end=dict(a=27.95), endtxt=AB | dict(el='Qual pesa menos<br>no <span class="yel">bolso?</span>'),
 ze=[[0, 6.6, 'calm'], [21.75, 27.9, 'worried', 0, .9]], ph=[],
 html="""
<div class="abs tag" id="h0" style="top:230px">Pergunta do Zé</div>
<div class="abs big" id="h1" style="top:1000px;font-size:150px">Pneu novo<br>ou <span class="yel">recapado?</span></div>
<div class="abs chip r" id="h2" style="top:1060px">Faz a conta antes</div>
<div class="abs cm by" id="pa" style="top:300px"><div class="l"><span class="yel" style="font-size:110px">A</span><br>Novo</div><div class="v yel" style="text-align:right">R$ 3.200<br><span id="ka" style="font-size:62px;color:#c9c5ba">roda 80 mil km</span></div></div>
<div class="abs cm" id="pb" style="top:660px;border:5px solid #c9c5ba"><div class="l"><span style="font-size:110px;color:#f4f3ee">B</span><br>Recapado</div><div class="v" style="text-align:right">R$ 1.400<br><span id="kb" style="font-size:62px;color:#c9c5ba">roda 45 mil km</span></div></div>
<div class="abs chip" id="d1" style="top:1040px">Zé roda 12 mil km por mês</div>
<div class="abs big" id="q1" style="top:1000px;font-size:140px">Qual pesa menos<br>no <span class="yel">bolso?</span></div>
<div class="abs big" id="q2" style="top:1000px;font-size:150px">Comenta<br><span class="yel">A ou B</span></div>""",
 anim="""
 vis('#h0',0,3.7);pop('#h0',0,.9,X);vis('#h1',2.35,3.8);pop('#h1',2.35,.8);
 vis('#h2',4.25,6.55);pop('#h2',4.25,.7,X);
 vis('#pa',6.62,21.5);pop('#pa',6.62,.9);vis('#ka',10.4,21.5);
 vis('#pb',12.69,21.5);pop('#pb',12.69,.9);vis('#kb',16.9,21.5);
 vis('#d1',18.71,21.5);pop('#d1',18.71,.7,X);
 vis('#q1',21.75,24.7);pop('#q1',21.75,.8);
 vis('#q2',24.76,27.9);pop('#q2',24.76,.8);""")

# ---------------- V39 Zé: frete à vista ou a prazo ----------------
V['prazo'] = dict(TOT=25.8, ft=[1.7, 22.4], end=dict(a=22.5), endtxt=AB | dict(el='Vale esperar<br>os <span class="grn">R$ 600?</span>'),
 ze=[[0, 1.75, 'calm'], [16.42, 22.45, 'worried', 0, .9]], ph=[],
 html="""
<div class="abs tag" id="h0" style="top:230px">Pergunta do Zé</div>
<div class="abs big" id="h1" style="top:1000px;font-size:150px">Dois <span class="yel">fretes</span></div>
<div class="abs cm by" id="pa" style="top:330px"><div class="l"><span class="yel" style="font-size:110px">A</span><br>Paga na hora</div><div class="v yel">R$ 6.000</div></div>
<div class="abs cm" id="pb" style="top:690px;border:5px solid #c9c5ba"><div class="l"><span style="font-size:110px;color:#f4f3ee">B</span><br>Em 30 dias</div><div class="v">R$ 6.600</div></div>
<div class="abs chip" id="d1" style="top:1040px">Mesma carga</div>
<div class="abs chip" id="d2" style="top:1180px">Mesmo caminho</div>
<div class="abs tag" id="k0" style="top:300px;background:#ff6b5b">O Zé tem que pagar</div>
<div class="abs row" id="k1" style="top:470px"><span>Parcela</span><span class="red">esta semana</span></div>
<div class="abs row" id="k2" style="top:590px"><span>Diesel</span><span class="red">esta semana</span></div>
<div class="abs big" id="q1" style="top:1000px;font-size:140px">Esperar vale<br><span class="grn">R$ 600</span> a mais?</div>
<div class="abs big" id="q2" style="top:1000px;font-size:150px">Comenta<br><span class="yel">A ou B</span></div>""",
 anim="""
 vis('#h0',0,1.7);pop('#h0',0,.9,X);vis('#h1',0.3,1.7);pop('#h1',0.3,.8);
 vis('#pa',1.69,11.8);pop('#pa',1.69,.9);vis('#pb',4.65,11.8);pop('#pb',4.65,.9);
 vis('#d1',9.47,11.8);pop('#d1',9.47,.7,X);vis('#d2',10.4,11.8);pop('#d2',10.4,.7,X);
 vis('#k0',11.97,16.3);pop('#k0',11.97,.9,X);slide('#k1',12.3,16.3);slide('#k2',14.2,16.3);
 vis('#q1',16.42,19.3);pop('#q1',16.42,.8);
 vis('#q2',19.37,22.4);pop('#q2',19.37,.8);""")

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
