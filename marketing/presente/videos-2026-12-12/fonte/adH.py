from kit import *
STILLS=[float(x) for x in sys.argv[1:]] or None
spoken="Vovó, vovô: que tal deixar uma lembrança que seu neto vai guardar a vida toda? Uma música com o nome dele e a história da família. É fácil, dá pra fazer pelo celular. Ouça a prévia grátis, e só pague se gostar. Catorze reais e noventa, até vinte e quatro de dezembro. Toque em saiba mais."
P=lambda d,s:(d,None,s)
phr=[P("VOVÓ, VOVÔ:",0),P("QUE TAL DEIXAR",0),P("UMA LEMBRANÇA",0),P("QUE SEU NETO",0),P("VAI GUARDAR",0),P("A VIDA TODA?",0),P("UMA MÚSICA",1),P("COM O NOME DELE",1),P("E A HISTÓRIA",1),P("DA FAMÍLIA.",1),P("É FÁCIL,",2),P("DÁ PRA FAZER",2),P("PELO CELULAR.",2),P("OUÇA A PRÉVIA GRÁTIS,",3),P("E SÓ PAGUE",3),P("SE GOSTAR.",3),("R$ 14,90,",4,4),("ATÉ 24/12.",6,4),P("TOQUE EM",5),P("SAIBA MAIS.",5)]
D=dict(tr='dissolve')
plan=[('O2.mp4',0.5,"QUE TAL DEIXAR",dict(move='push',zoom=0.1)),
('O4.mp4',0.5,"QUE SEU NETO",dict(move='push',zoom=0.1,**D)),
('O2.mp4',3.0,"A VIDA TODA?",dict(move='pull',zoom=0.1,**D)),
('O4.mp4',3.5,"DA FAMÍLIA.",dict(move='push',zoom=0.1,**D)),
('O3.mp4',1.5,"PELO CELULAR.",dict(move='push',zoom=0.1,**D)),
('O2.mp4',4.5,"SE GOSTAR.",dict(move='push',zoom=0.1,flip=True,**D)),
('O4.mp4',5.0,None,dict(move='push',zoom=0.1,**D))]
pal=dict(bg1=(8,36,40),bg2=(6,12,20),fg=(255,250,242),acc=(150,235,215),btn_fg=(6,34,38))
st=dict(skip=(5,),cta_idx="TOQUE EM",font='Lora-Variable.ttf',size=104,y=1420,stroke=10,pal=pal,
end_font='Lora-Variable.ttf',end_size=96,end_head=['Uma música','pro seu neto'],end_sub=['Prévia grátis','Só paga se gostar'],
pill=('PRESENTE DE NATAL',"UMA MÚSICA","DA FAMÍLIA."),
bullets=[('Prévia grátis',"OUÇA A PRÉVIA GRÁTIS,","SE GOSTAR."),('Só paga se gostar',"E SÓ PAGUE","SE GOSTAR.")],bsize=52,by=330,bgap=130,
badge=("R$ 14,90,","ATÉ 24/12."),badge_y=1000,
grade=dict(warm=-0.02,contrast=1.08,sat=1.08,lift=(6,3,0),vig=0.35,grain=4),music=('/home/claude/v/m1.mp4',3,12,0.34),impacts=["UMA MÚSICA"])
build('H-neto','voH.mp3',phr,spoken,plan,st,STILLS)
