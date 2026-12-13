from kit import *
STILLS=[float(x) for x in sys.argv[1:]] or None
spoken="Seus pais já têm tudo. Então, o que dar de Natal? Uma música só deles. Com o nome dos dois, e a história de como se conheceram. É só responder algumas perguntas, pelo celular. Ouça a prévia grátis, e só pague se gostar. Toque em saiba mais."
P=lambda d,s:(d,None,s)
D=dict(tr='dissolve')
phr=[P("SEUS PAIS",0),P("JÁ TÊM TUDO.",0),P("ENTÃO,",1),P("O QUE DAR",1),P("DE NATAL?",1),P("UMA MÚSICA",2),P("SÓ DELES.",2),P("COM O NOME",3),P("DOS DOIS,",3),P("E A HISTÓRIA",3),P("DE COMO SE CONHECERAM.",3),P("É SÓ RESPONDER",4),P("ALGUMAS PERGUNTAS,",4),P("PELO CELULAR.",4),P("OUÇA A PRÉVIA GRÁTIS,",5),P("E SÓ PAGUE",5),P("SE GOSTAR.",5),P("TOQUE EM",6),P("SAIBA MAIS.",6)]
plan=[('O5.mp4',1.0,"JÁ TÊM TUDO.",dict(move='punch',zoom=0.16)),
('O2.mp4',2.0,"DE NATAL?",dict(move='punch',zoom=0.16,tr='flash')),
('O4.mp4',1.0,"SÓ DELES.",dict(move='push',zoom=0.14,tr='whip')),
('O3.mp4',2.5,"DOS DOIS,",dict(move='pull',zoom=0.14,tr='flash')),
('O2.mp4',4.5,"DE COMO SE CONHECERAM.",dict(move='push',zoom=0.14,tr='whip')),
('O5.mp4',4.0,"PELO CELULAR.",dict(move='punch',zoom=0.16,flip=True,tr='flash')),
('O3.mp4',0.5,"SE GOSTAR.",dict(move='push',zoom=0.14,tr='whip')),
('O4.mp4',6.0,None,dict(move='push',zoom=0.14,tr='flash'))]
pal=dict(bg1=(14,20,50),bg2=(5,8,22),fg=(255,255,255),acc=(120,200,255),btn_fg=(8,16,40))
st=dict(skip=(6,),cta_idx="TOQUE EM",font='Poppins-Bold.ttf',size=88,y=1420,stroke=10,pal=pal,
end_font='Poppins-Bold.ttf',end_size=92,end_head=['Uma música','pros seus pais'],end_sub=['Prévia grátis','Só paga se gostar'],
pill=('PRESENTE DE NATAL',"UMA MÚSICA","SÓ DELES."),
bullets=[('Prévia grátis',"OUÇA A PRÉVIA GRÁTIS,","SE GOSTAR."),('Só paga se gostar',"E SÓ PAGUE","SE GOSTAR.")],bsize=52,by=330,bgap=130,
grade=dict(warm=0.08,contrast=1.08,sat=1.08,lift=(4,2,2),vig=0.35,grain=4),music=('/home/claude/v/m3.mp4',1,12,0.34),impacts=["UMA MÚSICA"])
build('I2-pais','voI.mp3',phr,spoken,plan,st,STILLS)
