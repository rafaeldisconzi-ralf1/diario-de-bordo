from kit import *
STILLS=[float(x) for x in sys.argv[1:]] or None
spoken="Na ceia de Natal, a família toda reunida. E se, de repente, tocasse uma música com o nome de cada um, e a história de vocês? Os avós chorando. Os netos rindo. É fácil de fazer, pelo celular. Ouça a prévia grátis, e só pague se gostar. Toque em saiba mais."
P=lambda d,s:(d,None,s)
D=dict(tr='dissolve')
phr=[P("NA CEIA DE NATAL,",0),P("A FAMÍLIA TODA REUNIDA.",0),P("E SE, DE REPENTE,",1),P("TOCASSE UMA MÚSICA",1),P("COM O NOME DE CADA UM,",1),P("E A HISTÓRIA",1),P("DE VOCÊS?",1),P("OS AVÓS CHORANDO.",2),P("OS NETOS RINDO.",3),P("É FÁCIL DE FAZER,",4),P("PELO CELULAR.",4),P("OUÇA A PRÉVIA GRÁTIS,",5),P("E SÓ PAGUE SE GOSTAR.",5),P("TOQUE EM",6),P("SAIBA MAIS.",6)]
plan=[('O4.mp4',1.0,"NA CEIA DE NATAL,",dict(move='push',zoom=0.1)),
('O2.mp4',1.0,"A FAMÍLIA TODA REUNIDA.",dict(move='push',zoom=0.1,**D)),
('O3.mp4',2.0,"TOCASSE UMA MÚSICA",dict(move='push',zoom=0.1,**D)),
('O5.mp4',2.0,"COM O NOME DE CADA UM,",dict(move='pull',zoom=0.1,**D)),
('O4.mp4',3.0,"DE VOCÊS?",dict(move='push',zoom=0.1,**D)),
('O2.mp4',3.0,"OS AVÓS CHORANDO.",dict(move='push',zoom=0.1,**D)),
('O4.mp4',5.0,"OS NETOS RINDO.",dict(move='push',zoom=0.1,flip=True,**D)),
('O3.mp4',5.0,"PELO CELULAR.",dict(move='push',zoom=0.1,**D)),
('O2.mp4',5.0,"E SÓ PAGUE SE GOSTAR.",dict(move='push',zoom=0.1,**D)),
('O4.mp4',6.0,None,dict(move='push',zoom=0.1,**D))]
pal=dict(bg1=(10,30,26),bg2=(5,12,10),fg=(255,250,242),acc=(255,200,130),btn_fg=(10,30,24))
st=dict(skip=(6,),cta_idx="TOQUE EM",font='Lora-Variable.ttf',size=104,y=1420,stroke=10,pal=pal,
end_font='Lora-Variable.ttf',end_size=96,end_head=['A música da','sua família'],end_sub=['Prévia grátis','Só paga se gostar'],
pill=('CEIA DE NATAL',"E SE, DE REPENTE,","TOCASSE UMA MÚSICA"),
bullets=[('Prévia grátis',"OUÇA A PRÉVIA GRÁTIS,","E SÓ PAGUE SE GOSTAR."),('Só paga se gostar',"E SÓ PAGUE SE GOSTAR.","E SÓ PAGUE SE GOSTAR.")],bsize=52,by=330,bgap=130,
grade=dict(warm=0.06,contrast=1.08,sat=1.08,lift=(2,4,2),vig=0.35,grain=4),music=('/home/claude/v/m3.mp4',2,12,0.32),impacts=["NA CEIA DE NATAL,"])
build('K-ceia','voK.mp3',phr,spoken,plan,st,STILLS)
