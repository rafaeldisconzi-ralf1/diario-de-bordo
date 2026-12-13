from kit import *
STILLS=[float(x) for x in sys.argv[1:]] or None
spoken="Seu pai nunca pede nada. Nunca diz o que quer de Natal. Então dá uma música com o nome dele e a história dele. Você responde algumas perguntas, ouve a prévia grátis, e só paga se gostar. Faça a música do seu pai. Toque em saiba mais."
P=lambda d,s:(d,None,s)
phr=[P("SEU PAI",0),P("NUNCA PEDE NADA.",0),P("NUNCA DIZ",1),P("O QUE QUER DE NATAL.",1),P("ENTÃO DÁ UMA MÚSICA",2),P("COM O NOME DELE",2),P("E A HISTÓRIA DELE.",2),P("VOCÊ RESPONDE",3),P("ALGUMAS PERGUNTAS,",3),P("OUVE A PRÉVIA GRÁTIS,",3),P("E SÓ PAGA SE GOSTAR.",3),P("FAÇA A MÚSICA",4),P("DO SEU PAI.",4),P("TOQUE EM",5),P("SAIBA MAIS.",5)]
plan=[('C3.mp4',0.5,1,dict(move='punch',zoom=0.2)),
('pai.mp4',2.0,3,dict(move='push',zoom=0.14,tr='glitch')),
('C3.mp4',4.5,6,dict(move='pull',zoom=0.14,tr='flash')),
('pai.mp4',6.0,10,dict(move='push',zoom=0.12)),
('C3.mp4',2.0,12,dict(move='push',zoom=0.16,flip=True,tr='flash')),
('pai.mp4',8.0,None,dict(move='punch',zoom=0.14))]
st=dict(skip=(5,),cta_idx=13,font='ArchivoBlack-Regular.ttf',size=80,y=1400,pal=dict(bg1=(40,24,10),bg2=(12,8,6),fg=(255,248,240),acc=(255,150,60),btn_fg=(40,20,8)),
end_font='ArchivoBlack-Regular.ttf',end_size=88,end_head=['Faça a música','do seu pai'],end_sub=['Prévia grátis','Só paga se gostar'],
pill=('PRESENTE DE NATAL',7,10),bullets=[('Prévia grátis',9,10),('Só paga se gostar',10,10)],
grade=dict(warm=0.1,contrast=1.14,sat=1.1,lift=(0,3,10),vig=0.45,grain=5),music=('/home/claude/v/m2.mp4',0,15,0.38),impacts=[2,11])
build('D-pai','voD.mp3',phr,spoken,plan,st,STILLS)
