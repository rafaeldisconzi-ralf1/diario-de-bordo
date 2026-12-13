from kit import *
STILLS=[float(x) for x in sys.argv[1:]] or None
spoken="Meia, perfume, camisa. Todo Natal é a mesma coisa, e vai tudo pra gaveta. Mas uma música com a história da família, fica pra sempre. Ninguém esquece o dia em que ouviu o próprio nome cantado. Ouça a prévia grátis, e só pague se gostar. Toque em saiba mais."
P=lambda d,s:(d,None,s)
D=dict(tr='dissolve')
phr=[P("MEIA,",0),P("PERFUME,",0),P("CAMISA.",0),P("TODO NATAL",1),P("É A MESMA COISA,",1),P("E VAI TUDO",1),P("PRA GAVETA.",1),P("MAS UMA MÚSICA",2),P("COM A HISTÓRIA",2),P("DA FAMÍLIA,",2),P("FICA PRA SEMPRE.",2),P("NINGUÉM ESQUECE",3),P("O DIA EM QUE OUVIU",3),P("O PRÓPRIO NOME",3),P("CANTADO.",3),P("OUÇA A PRÉVIA GRÁTIS,",4),P("E SÓ PAGUE SE GOSTAR.",4),P("TOQUE EM",5),P("SAIBA MAIS.",5)]
plan=[('O3.mp4',0.5,"PERFUME,",dict(move='push',zoom=0.1)),
('O5.mp4',0.5,"CAMISA.",dict(move='push',zoom=0.1,**D)),
('O2.mp4',0.5,"PRA GAVETA.",dict(move='pull',zoom=0.1,**D)),
('O4.mp4',0.5,"DA FAMÍLIA,",dict(move='push',zoom=0.1,**D)),
('O5.mp4',4.5,"FICA PRA SEMPRE.",dict(move='push',zoom=0.1,**D)),
('O2.mp4',3.5,"O DIA EM QUE OUVIU",dict(move='push',zoom=0.1,flip=True,**D)),
('O4.mp4',4.0,"CANTADO.",dict(move='push',zoom=0.1,**D)),
('O3.mp4',3.0,"E SÓ PAGUE SE GOSTAR.",dict(move='push',zoom=0.1,**D)),
('O5.mp4',5.5,None,dict(move='push',zoom=0.1,**D))]
pal=dict(bg1=(34,26,12),bg2=(12,9,4),fg=(255,250,240),acc=(255,214,110),btn_fg=(44,30,8))
st=dict(skip=(5,),cta_idx="TOQUE EM",font='Lora-Variable.ttf',size=108,y=1420,stroke=10,pal=pal,
end_font='Lora-Variable.ttf',end_size=96,end_head=['Presente que','fica pra sempre'],end_sub=['Prévia grátis','Só paga se gostar'],
pill=('PRESENTE DE NATAL',"MAS UMA MÚSICA","DA FAMÍLIA,"),
bullets=[('Prévia grátis',"OUÇA A PRÉVIA GRÁTIS,","E SÓ PAGUE SE GOSTAR."),('Só paga se gostar',"E SÓ PAGUE SE GOSTAR.","E SÓ PAGUE SE GOSTAR.")],bsize=52,by=330,bgap=130,
grade=dict(warm=0.1,contrast=1.08,sat=1.06,lift=(4,2,0),vig=0.35,grain=4),music=('/home/claude/v/m1.mp4',1,12,0.32),impacts=["MEIA,","MAS UMA MÚSICA"])
build('J-gaveta','voJ.mp3',phr,spoken,plan,st,STILLS)
