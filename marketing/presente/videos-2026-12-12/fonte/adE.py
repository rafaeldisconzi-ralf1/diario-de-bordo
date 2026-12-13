from kit import *
STILLS=[float(x) for x in sys.argv[1:]] or None
spoken="Cansou de dar presente igual? Diga eu te amo de um jeito que ela nunca viu. Uma música com a história de vocês dois. A prévia é grátis. Só paga se gostar. Toque em saiba mais."
P=lambda d,s:(d,None,s)
phr=[P("CANSOU DE DAR",0),P("PRESENTE IGUAL?",0),P("DIGA EU TE AMO",1),P("DE UM JEITO",1),P("QUE ELA NUNCA VIU.",1),P("UMA MÚSICA",2),P("COM A HISTÓRIA",2),P("DE VOCÊS DOIS.",2),P("A PRÉVIA É GRÁTIS.",3),P("SÓ PAGA",4),P("SE GOSTAR.",4),P("TOQUE EM",5),P("SAIBA MAIS.",5)]
plan=[('B2.mp4',2.0,1,dict(move='punch',zoom=0.2)),
('B4.mp4',0.5,4,dict(move='push',zoom=0.14,tr='glitch',bw=0.0)),
('casal.mp4',2.0,6,dict(move='push',zoom=0.14,tr='whip')),
('B4.mp4',5.0,7,dict(move='pull',zoom=0.14,flip=True,tr='flash')),
('C2.mp4',3.0,10,dict(move='push',zoom=0.14,tr='whip')),
('casal.mp4',6.5,None,dict(move='punch',zoom=0.14,tr='flash'))]
st=dict(skip=(5,),cta_idx=11,font='Poppins-BoldItalic.ttf',size=92,y=1380,pal=dict(bg1=(60,8,28),bg2=(18,4,12),fg=(255,240,244),acc=(255,120,150),btn_fg=(60,8,28)),
end_font='Poppins-BoldItalic.ttf',end_size=92,end_head=['Diga eu te amo','com uma música'],end_sub=['Prévia grátis','Só paga se gostar'],
pill=('PRESENTE DE NATAL',5,7),bullets=[('Prévia grátis',8,8),('Só paga se gostar',9,10)],by=330,
grade=dict(warm=0.05,contrast=1.16,sat=1.22,lift=(6,0,4),vig=0.45,grain=5),music=('/home/claude/v/m1.mp4',6,9,0.38),impacts=[2,5])
build('E-casal','voE.mp3',phr,spoken,plan,st,STILLS)
