from kit import *
STILLS=[float(x) for x in sys.argv[1:]] or None
spoken="Na ceia de Natal, a família toda reunida. E se, de repente, tocasse uma música com o nome de cada um, e a história de vocês? Os avós chorando. Os netos rindo. É fácil de fazer, pelo celular. Ouça a prévia grátis, e só pague se gostar. Toque em saiba mais."
P=lambda d,s:(d,None,s)
D=dict(tr='dissolve')
phr=[P("NA CEIA DE NATAL,",0),P("A FAMÍLIA TODA REUNIDA.",0),P("E SE, DE REPENTE,",1),P("TOCASSE UMA MÚSICA",1),P("COM O NOME DE CADA UM,",1),P("E A HISTÓRIA",1),P("DE VOCÊS?",1),P("OS AVÓS CHORANDO.",2),P("OS NETOS RINDO.",3),P("É FÁCIL DE FAZER,",4),P("PELO CELULAR.",4),P("OUÇA A PRÉVIA GRÁTIS,",5),P("E SÓ PAGUE SE GOSTAR.",5),P("TOQUE EM",6),P("SAIBA MAIS.",6)]
plan=[('O2.mp4',0.5,"NA CEIA DE NATAL,",dict(move='punch',zoom=0.16)),
('O5.mp4',1.0,"A FAMÍLIA TODA REUNIDA.",dict(move='push',zoom=0.14,tr='flash')),
('O4.mp4',2.0,"TOCASSE UMA MÚSICA",dict(move='punch',zoom=0.16,tr='whip')),
('O3.mp4',1.0,"COM O NOME DE CADA UM,",dict(move='pull',zoom=0.14,tr='flash')),
('O2.mp4',3.5,"DE VOCÊS?",dict(move='push',zoom=0.14,tr='whip')),
('O4.mp4',4.0,"OS AVÓS CHORANDO.",dict(move='punch',zoom=0.16,tr='flash')),
('O5.mp4',5.0,"OS NETOS RINDO.",dict(move='push',zoom=0.14,flip=True,tr='whip')),
('O2.mp4',5.0,"PELO CELULAR.",dict(move='push',zoom=0.14,tr='flash')),
('O3.mp4',4.0,"E SÓ PAGUE SE GOSTAR.",dict(move='push',zoom=0.14,tr='whip')),
('O5.mp4',6.0,None,dict(move='push',zoom=0.14,tr='flash'))]
pal=dict(bg1=(30,22,4),bg2=(12,8,2),fg=(255,255,255),acc=(255,184,60),btn_fg=(36,24,4))
st=dict(skip=(6,),cta_idx="TOQUE EM",font='Poppins-Bold.ttf',size=88,y=1420,stroke=10,pal=pal,
end_font='Poppins-Bold.ttf',end_size=92,end_head=['A música da','sua família'],end_sub=['Prévia grátis','Só paga se gostar'],
pill=('CEIA DE NATAL',"E SE, DE REPENTE,","TOCASSE UMA MÚSICA"),
bullets=[('Prévia grátis',"OUÇA A PRÉVIA GRÁTIS,","E SÓ PAGUE SE GOSTAR."),('Só paga se gostar',"E SÓ PAGUE SE GOSTAR.","E SÓ PAGUE SE GOSTAR.")],bsize=52,by=330,bgap=130,
grade=dict(warm=0.06,contrast=1.08,sat=1.08,lift=(2,4,2),vig=0.35,grain=4),music=('/home/claude/v/m1.mp4',4,11,0.34),impacts=["NA CEIA DE NATAL,"])
build('K2-ceia','voK.mp3',phr,spoken,plan,st,STILLS)
