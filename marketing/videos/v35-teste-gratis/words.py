import json,re
OFF=0.25
# frases: (texto, inicio, fim) medidos por silencedetect na narração
P=[("Caminhoneiro,",0.0,0.76),("para um minuto!",0.90,1.59),
("Você sabe quanto sobrou da sua última viagem?",2.03,4.55),
("Agora você descobre de graça.",4.96,7.09),
("O Diário de Bordo tem teste de sete dias.",7.50,10.15),
("Sem cartão. Sem Pix.",10.41,12.10),("Só o seu e-mail.",12.20,13.26),
("Você lança o frete, o diesel, o pedágio e a diária,",13.72,16.90),
("e o app mostra na hora:",17.14,18.68),("sobrou",18.81,19.38),("ou faltou.",19.51,20.12),
("Gostou?",20.54,21.0),("Assina por dezenove e noventa por mês.",21.28,23.62),
("Não gostou?",23.91,24.56),("Não paga nada,",24.75,25.81),
("e o app não cobra sozinho.",26.02,27.73),("Toque no link",28.20,29.04),("e teste agora.",29.19,30.10)]
W=[]
for ci,(txt,a,b) in enumerate(P):
    ws=txt.split(); tot=sum(len(re.sub(r'\W','',w))+1 for w in ws); t=a
    for w in ws:
        d=(b-a)*(len(re.sub(r'\W','',w))+1)/tot
        W.append({'w':w,'s':round(t+OFF,3),'e':round(t+d+OFF,3),'c':ci}); t+=d
json.dump(W,open('words.json','w'),ensure_ascii=False)
print(len(W),'palavras')
