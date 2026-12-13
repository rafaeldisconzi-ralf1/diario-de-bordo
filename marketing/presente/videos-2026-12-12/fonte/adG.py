from kit import *
STILLS=[float(x) for x in sys.argv[1:]] or None
spoken="Quantos anos de casados? Trinta? Quarenta? Ela já ganhou de tudo. Perfume, flores, joias. Mas já ganhou uma música com o nome dela e a história de vocês dois? É simples, dá pra fazer pelo celular. Você conta como se conheceram, ouve a prévia grátis, e só paga se gostar. Faça a música do seu grande amor. Toque em saiba mais."
P=lambda d,s:(d,None,s)
phr=[P("QUANTOS ANOS",0),P("DE CASADOS?",0),P("TRINTA?",0),P("QUARENTA?",0),P("ELA JÁ GANHOU",1),P("DE TUDO.",1),P("PERFUME,",2),P("FLORES,",2),P("JOIAS.",2),P("MAS JÁ GANHOU",3),P("UMA MÚSICA",3),P("COM O NOME DELA",3),P("E A HISTÓRIA",3),P("DE VOCÊS DOIS?",3),P("É SIMPLES,",4),P("DÁ PRA FAZER",4),P("PELO CELULAR.",4),P("VOCÊ CONTA",5),P("COMO SE CONHECERAM,",5),P("OUVE A PRÉVIA GRÁTIS,",5),P("E SÓ PAGA SE GOSTAR.",5),P("FAÇA A MÚSICA",6),P("DO SEU",6),P("GRANDE AMOR.",6),P("TOQUE EM",7),P("SAIBA MAIS.",7)]
D=dict(tr='dissolve')
plan=[('O3.mp4',0.5,"DE CASADOS?",dict(move='push',zoom=0.1)),
('O5.mp4',0.5,"QUARENTA?",dict(move='push',zoom=0.1,**D)),
('O1.mp4',1.0,"DE TUDO.",dict(move='push',zoom=0.1,**D)),
('O1.mp4',5.5,"JOIAS.",dict(move='push',zoom=0.1,**D)),
('O5.mp4',3.5,"DE VOCÊS DOIS?",dict(move='pull',zoom=0.1,**D)),
('O3.mp4',3.5,"PELO CELULAR.",dict(move='push',zoom=0.1,flip=True,**D)),
('O1.mp4',3.5,"E SÓ PAGA SE GOSTAR.",dict(move='push',zoom=0.1,**D)),
('O5.mp4',5.0,None,dict(move='push',zoom=0.1,**D))]
pal=dict(bg1=(40,22,10),bg2=(14,8,4),fg=(255,248,238),acc=(255,214,120),btn_fg=(50,24,8))
st=dict(skip=(7,),cta_idx="TOQUE EM",font='Lora-Variable.ttf',size=104,y=1420,stroke=10,pal=pal,
end_font='Lora-Variable.ttf',end_size=96,end_head=['A música do','seu grande amor'],end_sub=['Prévia grátis','Só paga se gostar'],
pill=('PRESENTE DE NATAL',"MAS JÁ GANHOU","DE VOCÊS DOIS?"),
bullets=[('Prévia grátis',"OUVE A PRÉVIA GRÁTIS,","E SÓ PAGA SE GOSTAR."),('Só paga se gostar',"E SÓ PAGA SE GOSTAR.","E SÓ PAGA SE GOSTAR.")],bsize=52,by=330,bgap=130,
grade=dict(warm=0.12,contrast=1.08,sat=1.08,lift=(2,2,6),vig=0.35,grain=4),music=('/home/claude/v/m3.mp4',0,15,0.34),impacts=["QUANTOS ANOS","MAS JÁ GANHOU"])
build('G-casados','voG.mp3',phr,spoken,plan,st,STILLS)
