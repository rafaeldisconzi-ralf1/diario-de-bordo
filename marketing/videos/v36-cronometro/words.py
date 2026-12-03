import json,re
OFF=0.25
P=[("Eu te desafio!",0.0,1.18),
("Em um minuto, você descobre quanto sobrou da sua última viagem.",1.49,5.01),
("Abre o app.",5.48,6.11),("Lança o frete.",6.38,7.26),("Lança o diesel.",7.59,8.33),
("Lança o pedágio e a diária.",8.63,10.23),("Pronto:",10.61,10.92),("sobrou ou faltou.",11.22,12.40),
("E o teste é de sete dias grátis.",12.76,15.05),("Sem cartão, sem Pix,",15.35,16.81),("só o seu e-mail.",17.0,17.91),
("Gostou?",18.25,18.65),("Dezenove e noventa por mês.",18.97,20.54),("Toque no link e comece o teste.",20.83,22.66)]
W=[]
for ci,(txt,a,b) in enumerate(P):
    ws=txt.split(); tot=sum(len(re.sub(r'\W','',w))+1 for w in ws); t=a
    for w in ws:
        d=(b-a)*(len(re.sub(r'\W','',w))+1)/tot
        W.append({'w':w,'s':round(t+OFF,3),'e':round(t+d+OFF,3),'c':ci}); t+=d
json.dump(W,open('words.json','w'),ensure_ascii=False)
print(len(W))
