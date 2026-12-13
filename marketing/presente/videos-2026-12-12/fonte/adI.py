from kit import *
STILLS=[float(x) for x in sys.argv[1:]] or None
spoken="Seus pais já têm tudo. Então, o que dar de Natal? Uma música só deles. Com o nome dos dois, e a história de como se conheceram. É só responder algumas perguntas, pelo celular. Ouça a prévia grátis, e só pague se gostar. Toque em saiba mais."
P=lambda d,s:(d,None,s)
D=dict(tr='dissolve')
phr=[P("SEUS PAIS",0),P("JÁ TÊM TUDO.",0),P("ENTÃO,",1),P("O QUE DAR",1),P("DE NATAL?",1),P("UMA MÚSICA",2),P("SÓ DELES.",2),P("COM O NOME",3),P("DOS DOIS,",3),P("E A HISTÓRIA",3),P("DE COMO SE CONHECERAM.",3),P("É SÓ RESPONDER",4),P("ALGUMAS PERGUNTAS,",4),P("PELO CELULAR.",4),P("OUÇA A PRÉVIA GRÁTIS,",5),P("E SÓ PAGUE",5),P("SE GOSTAR.",5),P("TOQUE EM",6),P("SAIBA MAIS.",6)]
plan=[('O4.mp4',0.5,"JÁ TÊM TUDO.",dict(move='push',zoom=0.1)),
('O3.mp4',1.0,"DE NATAL?",dict(move='push',zoom=0.1,**D)),
('O2.mp4',0.8,"SÓ DELES.",dict(move='pull',zoom=0.1,**D)),
('O5.mp4',1.0,"DOS DOIS,",dict(move='push',zoom=0.1,**D)),
('O4.mp4',3.5,"DE COMO SE CONHECERAM.",dict(move='push',zoom=0.1,**D)),
('O3.mp4',4.0,"PELO CELULAR.",dict(move='push',zoom=0.1,flip=True,**D)),
('O2.mp4',4.0,"SE GOSTAR.",dict(move='push',zoom=0.1,**D)),
('O4.mp4',5.5,None,dict(move='push',zoom=0.1,**D))]
pal=dict(bg1=(40,16,16),bg2=(14,6,8),fg=(255,248,242),acc=(255,196,150),btn_fg=(50,18,12))
st=dict(skip=(6,),cta_idx="TOQUE EM",font='Lora-Variable.ttf',size=104,y=1420,stroke=10,pal=pal,
end_font='Lora-Variable.ttf',end_size=96,end_head=['Uma música','pros seus pais'],end_sub=['Prévia grátis','Só paga se gostar'],
pill=('PRESENTE DE NATAL',"UMA MÚSICA","SÓ DELES."),
bullets=[('Prévia grátis',"OUÇA A PRÉVIA GRÁTIS,","SE GOSTAR."),('Só paga se gostar',"E SÓ PAGUE","SE GOSTAR.")],bsize=52,by=330,bgap=130,
grade=dict(warm=0.08,contrast=1.08,sat=1.08,lift=(4,2,2),vig=0.35,grain=4),music=('/home/claude/v/m2.mp4',2,12,0.32),impacts=["UMA MÚSICA"])
build('I-pais','voI.mp3',phr,spoken,plan,st,STILLS)
