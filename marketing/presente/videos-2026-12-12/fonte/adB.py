import sys; sys.path.insert(0,'/home/claude/pv')
from engine import *
G='/usr/share/fonts/truetype/google-fonts/'; O=G+'ofl/'
import glob
anton=glob.glob(G+'ofl/**/Anton-Regular.ttf',recursive=True)[0]
STILLS=[float(x) for x in sys.argv[1:]] or None
VO='voB.mp3'
phr=[("FLORES DURAM",2,0),("ALGUNS DIAS.",2,0),("CHOCOLATE",1,1),("DURA MINUTOS.",2,1),
("MAS UMA MÚSICA",3,2),("COM O NOME DELA",4,2),("FICA PRA SEMPRE.",3,2),
("POR R$ 14,90,",4,3),("SÓ ATÉ 24 DE DEZEMBRO,",5,3),("VOCÊ CRIA",2,3),("UMA CANÇÃO",2,3),("COM A HISTÓRIA",3,3),("DE VOCÊS DOIS.",3,3),
("OUÇA A PRÉVIA GRÁTIS,",4,4),("E SÓ PAGUE",3,4),("SE GOSTAR.",2,4),("TOQUE EM",2,5),("SAIBA MAIS.",2,5)]
spoken="Flores duram alguns dias. Chocolate dura minutos. Mas uma música com o nome dela fica pra sempre. Por catorze reais e noventa, só até vinte e quatro de dezembro, você cria uma canção com a história de vocês dois. Ouça a prévia grátis, e só pague se gostar. Toque em saiba mais."
# spoken counts per phrase (numbers spoken as words)
nsp=[2,2,1,2,3,4,3, 5,7,2,2,3,3, 4,3,2,2,2]
grp=[(d,n,s) for (d,_,s),n in zip(phr,nsp)]
words=spoken.split(); print(len(words),sum(nsp)); assert sum(nsp)==len(words)
gt,vend,vdur=word_times(VO,spoken,grp)
for g in gt: print(f"{g['t0']:.2f} {g['text']}")
END=round(vdur+1.0,2)
shots=[]
def S(src,ss,t0,t1,**k): shots.append(Shot(src,ss,t0,t1,**k))
a=gt[1]['t1']+0.05
S('B1.mp4',1.0,0,gt[0]['t1']+0.1,move='punch',zoom=0.2,tr=None)
S('B1.mp4',4.0,gt[0]['t1']+0.1,gt[1]['t1']+0.1,move='push',zoom=0.25,tr='glitch',bw=0.6)
S('B2.mp4',2.0,gt[1]['t1']+0.1,gt[3]['t1']+0.15,move='punch',zoom=0.2,tr='glitch',bw=0.6)
S('B4.mp4',0.5,gt[3]['t1']+0.15,gt[6]['t1']+0.2,move='push',zoom=0.14,tr='flash')
S('casal.mp4',2.0,gt[6]['t1']+0.2,gt[8]['t1']+0.15,move='push',zoom=0.12,tr='whip')
S('B4.mp4',5.0,gt[8]['t1']+0.15,gt[10]['t1'],move='pull',zoom=0.14,tr='whip',flip=True)
S('casal.mp4',6.0,gt[10]['t1'],gt[12]['t1']+0.1,move='push',zoom=0.15,tr='whip')
S('b4.mp4',1.0,gt[12]['t1']+0.1,gt[15]['t1']+0.1,move='push',zoom=0.12,tr='whip')
S('endcard',0,gt[16]['t0']-0.25,END,kind='endcard',tr='whip')
fonts=dict(brand=ImageFont.truetype(G+'Poppins-Bold.ttf',46),head=ImageFont.truetype(anton,120),sub=ImageFont.truetype(G+'Poppins-Medium.ttf',46),cta=ImageFont.truetype(G+'Poppins-Bold.ttf',58))
end=EndCard(gt[16]['t0']-0.25,END,'CANÇÃO PRA QUEM VOCÊ AMA',['UMA MÚSICA','COM O NOME DELA'],['R$ 14,90 até 24/12','Prévia grátis'],'SAIBA MAIS',fonts,dict(bg1=(18,10,40),bg2=(70,12,50),fg=(255,255,255),acc=(255,214,64),btn_fg=(30,10,30)))
cap=ImageFont.truetype(anton,112)
ov=[Captions(gt,cap,hi=(255,214,64),y=1400,ydict={0:1250,1:1250},skip_sent=(5,),stroke=11),
    Badge([('SÓ ATÉ',34),('24/12',70),('R$ 14,90',44)],gt[7]['t0'],gt[12]['t1']+0.3,ImageFont.truetype(G+'Poppins-Bold.ttf',40),x=860,y=1030,d=330),
    Bullets([('Prévia grátis',gt[13]['t0'],gt[15]['t1']+0.4),('Só paga se gostar',gt[14]['t0'],gt[15]['t1']+0.4)],ImageFont.truetype(G+'Poppins-Bold.ttf',44),y0=300,gap=120,chk=(255,214,64)),
    end,Progress(END-0.3,(255,214,64))]
grade=Grade(warm=0.0,contrast=1.18,sat=1.25,lift=(6,0,6),vig=0.45,grain=6)
ev=[('impact',0.0,0.9),('impact',gt[2]['t0'],0.8),('impact',gt[4]['t0'],1.0),('pop',gt[7]['t0'],0.9),('pop',gt[13]['t0'],0.8),('pop',gt[14]['t0'],0.8),('riser',gt[16]['t0'],0.5),('ding',gt[16]['t0']+0.2,0.7)]
for s in shots[1:]: ev.append(('whoosh',s.t0,0.6))
if STILLS: render(shots,ov,END,grade,'/home/claude/pv/s/B',endcard=end,stills=STILLS); sys.exit()
render(shots,ov,END,grade,'B_silent.mp4',endcard=end)
sfx=sfx_track(END,ev)
sh(f"cp sfx_tmp.wav sfxB.wav")
mix_audio(VO,'/home/claude/v/m2.mp4',0,15,'sfxB.wav',END,'B_audio.wav',mvol=0.4)
sh(f"ffmpeg -v error -y -i B_silent.mp4 -i B_audio.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart Presente-AD-B-flores.mp4")
print('done',END)
