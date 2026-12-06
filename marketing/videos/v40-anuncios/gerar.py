import json, sys, pathlib
here = pathlib.Path(__file__).parent
ZE = (here / 'ze.svg').read_text()
BASE = (here / 'base.html').read_text()
AB = dict(el='Teste 7 dias<br><span class="yel">grátis</span>', ep='Comenta APP', es='Sem cartão · R$ 19,90 por mês')
V = {}
# ---------- V40 Antes de aceitar, vê se compensa ----------
V['antes'] = dict(TOT=23.7, ft=[2.9, 17.9], end=dict(a=18.05), endtxt=AB, ph=[],
 ze=[[0, 2.9, 'calm']],
 html="""
<div class="abs tag" id="h0" style="top:230px">Antes de aceitar</div>
<div class="abs big" id="h1" style="top:1000px;font-size:150px">Vê se<br><span class="yel">compensa</span></div>
<div class="abs cm by" id="c1" style="top:300px"><div class="l">Frete<br>1.000 km</div><div class="v yel">R$ 6.000</div></div>
<div class="abs chip" id="c2" style="top:720px">2,5 km por litro</div>
<div class="abs chip" id="c3" style="top:880px">Diesel R$ 6,20</div>
<div class="abs row" id="r1" style="top:300px"><span>Frete</span><span class="yel">R$ 6.000</span></div>
<div class="abs row" id="r2" style="top:440px"><span>Diesel</span><span class="red">− R$ 2.480</span></div>
<div class="abs cm bg" id="r3" style="top:620px"><div class="l">Sobra</div><div class="v grn">R$ 3.520</div></div>
<div class="abs chip" id="r4" style="top:900px;font-size:54px">antes dos outros gastos</div>
<div class="abs badge" id="r5" style="top:1040px;font-size:86px;padding:16px 50px 8px">Compensa</div>
<div class="abs big" id="q1" style="top:930px;font-size:130px">Quer fazer<br>a <span class="grn">sua conta?</span></div>""",
 anim="""
 vis('#h0',0,2.9);pop('#h0',0,.9,X);vis('#h1',0.3,2.9);pop('#h1',0.3,.8);
 vis('#c1',2.97,9.9);pop('#c1',2.97,.9);vis('#c2',5.85,9.9);pop('#c2',5.85,.7,X);vis('#c3',8.17,9.9);pop('#c3',8.17,.7,X);
 slide('#r1',9.96,16.8);slide('#r2',10.4,16.8);vis('#r3',13.38,16.8);pop('#r3',13.38,.9);
 vis('#r4',15.31,16.8);pop('#r4',15.31,.7,X);vis('#r5',15.6,16.8);pop('#r5',15.6,.7,X);
 vis('#q1',16.9,17.95);pop('#q1',16.9,.8);""")
# ---------- V41 Ficou parado? Isso é dinheiro ----------
V['parado'] = dict(TOT=21.0, ft=[3.0, 14.7], end=dict(a=14.8), endtxt=AB, ph=[],
 ze=[[0, 7.0, 'worried']],
 html="""
<div class="abs tag" id="h0" style="top:230px">Pergunta do Zé</div>
<div class="abs big" id="h1" style="top:1000px;font-size:140px">Ficou parado?<br><span class="yel">Isso é dinheiro</span></div>
<div class="abs chip r" id="d1" style="top:980px">2 dias esperando descarga</div>
<div class="abs chip g" id="d2" style="top:1130px">Dinheiro pra receber</div>
<div class="abs row" id="k1" style="top:300px"><span>Diária</span><span class="red">não lançou</span></div>
<div class="abs row" id="k2" style="top:440px"><span>Fim do mês</span><span class="red">quanto tenho?</span></div>
<div class="abs row" id="a1" style="top:300px"><span>Parado 2 dias</span><span class="yel">+ R$ 600</span></div>
<div class="abs badge" id="a2" style="top:480px;font-size:70px">Diária lançada</div>
<div class="abs cm bg" id="a3" style="top:660px"><div class="l">Sobrou</div><div class="v grn" id="a3v">R$ 3.520</div></div>""",
 anim="""
 vis('#h0',0,3.0);pop('#h0',0,.9,X);vis('#h1',0.3,3.0);pop('#h1',0.3,.8);
 vis('#d1',3.41,6.7);pop('#d1',3.41,.7,X);vis('#d2',5.33,7.0);pop('#d2',5.33,.7,X);
 slide('#k1',7.16,10.4);slide('#k2',8.06,10.4);
 slide('#a1',10.46,14.7);vis('#a2',11.2,14.7);pop('#a2',11.2,.7,X);vis('#a3',12.0,14.7);pop('#a3',12.0,.9);
 cnt('#a3v',12.4,1.2,3520,4120,'R$ ');""")
# ---------- V42 Qual posto sai mais barato (com a resposta) ----------
V['posto'] = dict(TOT=24.9, ft=[3.3, 18.7], end=dict(a=18.8), endtxt=AB, ph=[],
 ze=[[0, 3.6, 'calm']],
 html="""
<div class="abs tag" id="h0" style="top:230px">Pergunta do Zé</div>
<div class="abs big" id="h1" style="top:1000px;font-size:140px">Qual posto<br>sai <span class="yel">mais barato?</span></div>
<div class="abs cm by" id="pa" style="top:300px"><div class="l"><span class="yel" style="font-size:110px">A</span><br>Posto</div><div class="v yel">R$ 6,19</div></div>
<div class="abs cm" id="pb" style="top:660px;border:5px solid #c9c5ba"><div class="l"><span style="font-size:110px;color:#f4f3ee">B</span><br>Posto</div><div class="v">R$ 6,49</div></div>
<div class="abs chip" id="d1" style="top:1040px">Zé gasta 1.000 litros</div>
<div class="abs row" id="r1" style="top:300px"><span>Diferença</span><span class="yel">R$ 0,30 / litro</span></div>
<div class="abs row" id="r2" style="top:440px"><span>1.000 litros</span><span class="yel">× 0,30</span></div>
<div class="abs cm bg" id="r3" style="top:640px"><div class="l">Posto A<br>sai mais barato</div><div class="v grn">R$ 300</div></div>
<div class="abs big" id="q1" style="top:930px;font-size:140px">A conta fecha<br><span class="grn">sozinha</span></div>""",
 anim="""
 vis('#h0',0,3.3);pop('#h0',0,.9,X);vis('#h1',0.4,3.3);pop('#h1',0.4,.8);
 vis('#pa',3.79,12.2);pop('#pa',3.79,.9);vis('#pb',6.59,12.2);pop('#pb',6.59,.9);
 vis('#d1',9.69,12.2);pop('#d1',9.69,.7,X);
 slide('#r1',12.4,16.3);slide('#r2',13.5,16.3);vis('#r3',14.4,16.3);pop('#r3',14.4,.9);
 vis('#q1',16.35,18.7);pop('#q1',16.35,.8);""")
# ---------- V43 Caderninho ou celular? ----------
V['caderno'] = dict(TOT=20.8, ft=[2.1, 14.9], end=dict(a=15.0), endtxt=AB, ph=[],
 ze=[[0, 2.2, 'calm']],
 html="""
<div class="abs tag" id="h0" style="top:230px">Pergunta do Zé</div>
<div class="abs big" id="h1" style="top:1000px;font-size:150px">Caderninho<br>ou <span class="yel">celular?</span></div>
<div class="abs chip r" id="m1" style="top:300px;font-size:90px">Molha</div>
<div class="abs chip r" id="m2" style="top:480px;font-size:90px">Rasga</div>
<div class="abs chip r" id="m3" style="top:660px;font-size:90px">Some</div>
<div class="abs row" id="n1" style="top:300px"><span>Frete</span><span class="yel">R$ 6.000</span></div>
<div class="abs row" id="n2" style="top:440px"><span>Diesel</span><span class="yel">R$ 2.480</span></div>
<div class="abs row" id="n3" style="top:580px"><span>Pedágio</span><span class="yel">R$ 180</span></div>
<div class="abs chip r" id="p1" style="top:900px;font-size:84px">Cadê a página?</div>
<div class="abs badge" id="s1" style="top:300px;font-size:70px">Salvo na hora</div>
<div class="abs cm bg" id="s2" style="top:480px"><div class="l">Sobrou</div><div class="v grn">R$ 3.340</div></div>
<div class="abs big" id="s3" style="top:930px;font-size:130px">A conta fecha<br><span class="grn">sozinha</span></div>""",
 anim="""
 vis('#h0',0,2.2);pop('#h0',0,.9,X);vis('#h1',0.3,2.2);pop('#h1',0.3,.8);
 vis('#m1',2.1,3.83);pop('#m1',2.1,.7,X);vis('#m2',2.9,4.45);pop('#m2',2.9,.7,X);vis('#m3',3.9,4.9);pop('#m3',3.9,.7,X);
 slide('#n1',4.94,9.9);slide('#n2',5.6,9.9);slide('#n3',6.3,9.9);
 vis('#p1',7.99,9.95);pop('#p1',7.99,.7,X);
 vis('#s1',10.35,14.9);pop('#s1',10.35,.7,X);vis('#s2',11.0,14.9);pop('#s2',11.0,.9);
 vis('#s3',13.2,14.9);pop('#s3',13.2,.8);""")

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
