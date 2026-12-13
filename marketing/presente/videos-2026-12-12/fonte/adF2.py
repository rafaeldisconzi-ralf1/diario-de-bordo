from kit import *
STILLS=[float(x) for x in sys.argv[1:]] or None
spoken="Como criar uma música pra quem você ama, em três passos simples. Passo um: escolha pra quem é a música. Sua mãe, seu pai, seu amor, um filho, um amigo. Passo dois: conte um pouco da história. O nome, o jeito da pessoa, aquela lembrança que vocês nunca esquecem. Passo três: escolha o estilo. Sertanejo, pop, gospel, o que combinar com ela. Pronto. A gente cria a letra e a música com a história que você contou. Você ouve a prévia grátis, antes de pagar qualquer coisa. Se não gostar, não paga nada. Se gostar, você leva a música completa, pra guardar e pra compartilhar com a família inteira. É um presente que ninguém espera, e que a pessoa guarda pra sempre. Imagina o rosto dela ouvindo o próprio nome cantado. Imagina todo mundo reunido, ouvindo juntos, no dia de Natal. Faça a sua agora. Toque em saiba mais."
G_=[("COMO CRIAR UMA MÚSICA",None,0),("PRA QUEM VOCÊ AMA,",None,0),("EM TRÊS PASSOS SIMPLES.",None,0),
("PASSO UM:",None,1),("ESCOLHA PRA QUEM",None,1),("É A MÚSICA.",None,1),
("SUA MÃE,",None,2),("SEU PAI,",None,2),("SEU AMOR,",None,2),("UM FILHO,",None,2),("UM AMIGO.",None,2),
("PASSO DOIS:",None,3),("CONTE UM POUCO",None,3),("DA HISTÓRIA.",None,3),
("O NOME,",None,4),("O JEITO DA PESSOA,",None,4),("AQUELA LEMBRANÇA",None,4),("QUE VOCÊS",None,4),("NUNCA ESQUECEM.",None,4),
("PASSO TRÊS:",None,5),("ESCOLHA O ESTILO.",None,5),
("SERTANEJO,",None,6),("POP,",None,6),("GOSPEL,",None,6),("O QUE COMBINAR COM ELA.",None,6),
("PRONTO.",None,7),("A GENTE CRIA",None,7),("A LETRA E A MÚSICA",None,7),("COM A HISTÓRIA",None,7),("QUE VOCÊ CONTOU.",None,7),
("VOCÊ OUVE A PRÉVIA GRÁTIS,",None,8),("ANTES DE PAGAR",None,8),("QUALQUER COISA.",None,8),
("SE NÃO GOSTAR,",None,9),("NÃO PAGA NADA.",None,9),
("SE GOSTAR,",None,10),("VOCÊ LEVA A MÚSICA",None,10),("COMPLETA,",None,10),("PRA GUARDAR E",None,10),("PRA COMPARTILHAR",None,10),("COM A FAMÍLIA INTEIRA.",None,10),
("É UM PRESENTE",None,11),("QUE NINGUÉM ESPERA,",None,11),("E QUE A PESSOA",None,11),("GUARDA PRA SEMPRE.",None,11),
("IMAGINA O ROSTO DELA",None,12),("OUVINDO O PRÓPRIO",None,12),("NOME CANTADO.",None,12),
("IMAGINA TODO MUNDO",None,13),("REUNIDO,",None,13),("OUVINDO JUNTOS,",None,13),("NO DIA DE NATAL.",None,13),
("FAÇA A SUA AGORA.",None,14),("TOQUE EM",None,15),("SAIBA MAIS.",None,15)]
phr=G_
I=lambda f,ss,e,**k:(f,ss,e,dict(kind='image',**k))
plan=[('C2.mp4',0.5,"EM TRÊS PASSOS SIMPLES.",dict(move='push',zoom=0.14)),
 ('dF_q1.png',0,"É A MÚSICA.",dict(kind='image',move='push',zoom=0.08,tr='whip')),
 ('mae.mp4',2.0,"SUA MÃE,",dict(move='punch',zoom=0.14,tr='flash')),
 ('pai.mp4',3.0,"SEU PAI,",dict(move='punch',zoom=0.14,tr='flash')),
 ('casal.mp4',3.0,"SEU AMOR,",dict(move='punch',zoom=0.14,tr='flash')),
 ('b3.mp4',1.0,"UM FILHO,",dict(move='punch',zoom=0.14,tr='flash')),
 ('C1.mp4',2.0,"UM AMIGO.",dict(move='punch',zoom=0.14,tr='flash')),
 ('dF_q6.png',0,"DA HISTÓRIA.",dict(kind='image',move='push',zoom=0.08,tr='whip')),
 ('A1.mp4',0.5,"O JEITO DA PESSOA,",dict(move='push',zoom=0.14)),
 ('A3.mp4',1.0,"NUNCA ESQUECEM.",dict(move='push',zoom=0.14,tr='flash')),
 ('dF_q3.png',0,"GOSPEL,",dict(kind='image',move='push',zoom=0.08,tr='whip')),
 ('B4.mp4',1.0,"O QUE COMBINAR COM ELA.",dict(move='push',zoom=0.14)),
 ('C1.mp4',4.5,"A LETRA E A MÚSICA",dict(move='pull',zoom=0.14,flip=True)),
 ('A2.mp4',2.0,"QUE VOCÊ CONTOU.",dict(move='punch',zoom=0.18,tr='flash')),
 ('C3.mp4',0.5,"QUALQUER COISA.",dict(move='push',zoom=0.14)),
 ('b2.mp4',1.0,"NÃO PAGA NADA.",dict(move='push',zoom=0.14)),
 ('casal.mp4',6.0,"COM A FAMÍLIA INTEIRA.",dict(move='push',zoom=0.14,tr='whip')),
 ('A3.mp4',4.5,"GUARDA PRA SEMPRE.",dict(move='push',zoom=0.14,tr='flash')),
 ('mae.mp4',5.0,"NOME CANTADO.",dict(move='punch',zoom=0.18)),
 ('B4.mp4',5.0,"NO DIA DE NATAL.",dict(move='push',zoom=0.12,tr='flash')),
 ('A1.mp4',3.5,None,dict(move='push',zoom=0.12,tr='whip'))]
pal=dict(bg1=(70,14,44),bg2=(14,6,26),fg=(255,244,248),acc=(255,190,110),btn_fg=(60,16,30))
st=dict(skip=(15,),cta_idx="TOQUE EM",font='Poppins-Bold.ttf',size=88,y=1420,ydict={1:1700,3:1700,5:1700,6:1700},pal=pal,
 end_font='Poppins-Bold.ttf',end_size=84,end_head=['Faça a música','em 3 passos'],end_sub=['Prévia grátis','Só paga se gostar'],
 chips=[('PASSO 1',"PASSO UM:","SUA MÃE,"),('PASSO 2',"PASSO DOIS:","O NOME,"),('PASSO 3',"PASSO TRÊS:","SERTANEJO,"),('PRONTO!',"PRONTO.","A GENTE CRIA")],
 chips_y=200,bullets=[('Ouve a prévia grátis',"VOCÊ OUVE A PRÉVIA GRÁTIS,","QUALQUER COISA."),('Só paga se gostar',"SE NÃO GOSTAR,","NÃO PAGA NADA.")],by=330,
 grade=dict(warm=0.07,contrast=1.1,sat=1.1,lift=(4,0,2),vig=0.4,grain=4),music=('/home/claude/v/m3.mp4',0,15,0.34),impacts=["PASSO UM:","PASSO DOIS:","PASSO TRÊS:"])
build('F-passos-sem-preco','voF2.mp3',phr,spoken,plan,st,STILLS)
