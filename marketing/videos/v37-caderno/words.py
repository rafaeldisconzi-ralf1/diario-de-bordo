import json,re
OFF=0.25
P=[("Caderninho ou celular?",0.0,1.76),
("Vamos fazer o teste de sete dias.",2.07,4.6),("Grátis, sem cartão.",4.75,5.87),
("O caderninho molha,",6.20,7.5),("rasga e some.",7.6,8.83),
("No celular, cada gasto fica salvo na hora,",9.22,12.2),("e a conta fecha sozinha.",12.3,13.65),
("Gostou?",14.03,14.53),("Dezenove e noventa por mês.",14.79,16.62),
("Não gostou?",16.91,17.8),("Não paga nada.",17.9,18.91),
("Toque no link e teste.",19.31,20.71)]
W=[]
for ci,(txt,a,b) in enumerate(P):
    ws=txt.split(); tot=sum(len(re.sub(r'\W','',w))+1 for w in ws); t=a
    for w in ws:
        d=(b-a)*(len(re.sub(r'\W','',w))+1)/tot
        W.append({'w':w,'s':round(t+OFF,3),'e':round(t+d+OFF,3),'c':ci}); t+=d
json.dump(W,open('words.json','w'),ensure_ascii=False)
print(len(W))
