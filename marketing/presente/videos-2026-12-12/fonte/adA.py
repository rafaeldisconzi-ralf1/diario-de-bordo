import sys; sys.path.insert(0,'/home/claude/pv')
from engine import *
import subprocess
G='/usr/share/fonts/truetype/google-fonts/'
STILLS = [float(x) for x in sys.argv[1:]] or None
VO='voA.mp3'
phr=[("MÃE QUE DIZ",3,0),("QUE NÃO PRECISA",3,0),("DE NADA?",2,0),
("DÁ UMA MÚSICA",3,1),("FEITA SÓ PRA ELA,",4,1),("COM A HISTÓRIA",3,1),("DELA.",1,1),
("VOCÊ CONTA",2,2),("QUEM ELA É,",3,2),("OUVE A PRÉVIA",3,2),("GRÁTIS,",1,2),("E SÓ PAGA",3,2),("SE GOSTAR.",2,2),
("QUANDO ELA OUVIR",3,3),("O PRÓPRIO NOME",3,3),("CANTADO,",1,3),("VAI CHORAR.",2,3),
("FAÇA A MÚSICA",3,4),("DA SUA MÃE.",3,4),("TOQUE EM",2,5),("SAIBA MAIS.",2,5)]
spoken="Mãe que diz que não precisa de nada? Dá uma música feita só pra ela, com a história dela. Você conta quem ela é, ouve a prévia grátis, e só paga se gostar. Quando ela ouvir o próprio nome cantado, vai chorar. Faça a música da sua mãe. Toque em saiba mais."
# fix counts automatically
grp=[(d,len(d.split()),s) for d,_,s in phr]
words=spoken.split(); assert sum(g[1] for g in grp)==len(words),(sum(g[1] for g in grp),len(words))
gt,vend,vdur=word_times(VO,spoken,grp)
print('voice end',vend,vdur)
for g in gt: print(f"{g['t0']:.2f} {g['text']}")
END=round(vdur+1.0,2)
T=lambda i: gt[i]['t0']
# shot plan (scenes: A1 presente, A2 chora, A3 abraço, mae.mp4 reação 10s, b2/b3 broll)
sent_t=[min(g['t0'] for g in gt if g['sent']==s) for s in range(6)]
shots=[]
def S(src,ss,t0,t1,**k): shots.append(Shot(src,ss,t0,t1,**k))
t=[0]+sent_t[1:]+[END]
S('A2.mp4',2.2,0,sent_t[0]+ (gt[2]['t1']+0.15),move='punch',zoom=0.2,tr=None)        # hook on crying mother
h1=gt[2]['t1']+0.2
shots.clear(); S('A2.mp4',2.0,0,h1,move='punch',zoom=0.22,tr=None)
s1e=gt[6]['t1']+0.1
S('A1.mp4',0.0,h1,gt[4]['t1']+0.1,move='push',zoom=0.12,tr='whip')
S('b2.mp4',0.5,gt[4]['t1']+0.1,s1e,move='push',zoom=0.15,tr='whip')
s2e=gt[12]['t1']+0.1
S('b3.mp4',1.0,s1e,gt[9]['t1']+0.1,move='pull',zoom=0.12,tr='whip')
S('A3.mp4',0.8,gt[9]['t1']+0.1,s2e,move='push',zoom=0.14,tr='flash')
s3e=gt[16]['t1']+0.1
S('mae.mp4',3.0,s2e,gt[16]['t0'],move='push',zoom=0.1,tr='whip')
S('A2.mp4',3.5,gt[16]['t0'],s3e,move='punch',zoom=0.2,tr='flash')
S('A3.mp4',4.5,s3e,gt[18]['t1']+0.1,move='push',zoom=0.12,tr='whip')
S('endcard',0,gt[19]['t0']-0.25,END,kind='endcard',tr='whip')
fonts=dict(brand=ImageFont.truetype(G+'Poppins-Bold.ttf',46),head=ImageFont.truetype(G+'Lora-Italic-Variable.ttf',92),sub=ImageFont.truetype(G+'Poppins-Medium.ttf',46),cta=ImageFont.truetype(G+'Poppins-Bold.ttf',58))
end=EndCard(gt[19]['t0']-0.25,END,'CANÇÃO PRA QUEM VOCÊ AMA',['Faça a música','da sua mãe'],['Prévia grátis','Só paga se gostar'],'SAIBA MAIS',fonts,dict(bg1=(60,16,30),bg2=(20,8,16),fg=(255,244,236),acc=(255,196,120),btn_fg=(60,16,30)))
cap=ImageFont.truetype(G+'Poppins-Bold.ttf',84)
f_pill=ImageFont.truetype(G+'Poppins-Bold.ttf',42)
bul=ImageFont.truetype(G+'Poppins-Bold.ttf',44)
ov=[Captions(gt,cap,hi=(255,196,120),y=1380,ydict={0:1200},skip_sent=(5,)),
    Pill('PRESENTE DE NATAL',gt[3]['t0']-0.1,gt[12]['t1']+0.6,f_pill,y=210,bg=(255,196,120),fg=(60,16,30)),
    Bullets([('Prévia grátis',gt[10]['t0'],gt[12]['t1']+0.5),('Só paga se gostar',gt[11]['t0'],gt[12]['t1']+0.5)],bul,y0=300,gap=120),
    end,Progress(END-0.3,(255,196,120))]
grade=Grade(warm=0.08,contrast=1.1,sat=1.12,lift=(4,0,0),vig=0.4,grain=5)
ev=[('impact',0.0,0.9),('pop',gt[10]['t0'],0.8),('pop',gt[11]['t0'],0.8),('riser',gt[19]['t0'],0.5),('ding',gt[19]['t0']+0.2,0.7)]
for s in shots[1:]:
    ev.append(('whoosh',s.t0,0.6))
if STILLS: render(shots,ov,END,grade,'/home/claude/pv/s/A',endcard=end,stills=STILLS); sys.exit()
render(shots,ov,END,grade,'A_silent.mp4',endcard=end)
sfx=sfx_track(END,ev)
mix_audio(VO,'/home/claude/v/m3.mp4',0,15,sfx,END,'A_audio.wav',mvol=0.38)
sh(f"ffmpeg -v error -y -i A_silent.mp4 -i A_audio.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart Presente-AD-A-mae.mp4")
print('done',END)
