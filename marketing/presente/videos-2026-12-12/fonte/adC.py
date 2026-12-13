import sys; sys.path.insert(0,'/home/claude/pv')
from engine import *
import glob
G='/usr/share/fonts/truetype/google-fonts/'
arch=glob.glob(G+'ofl/**/ArchivoBlack-Regular.ttf',recursive=True)[0]
STILLS=[float(x) for x in sys.argv[1:]] or None
VO='voC.mp3'
phr=[("SE VOCÊ PUDESSE","3","0"),("DAR UMA MÚSICA","3","0"),("PRA ALGUÉM,","2","0"),("PRA QUEM SERIA?","3","0"),
("SUA MÃE?","2","1"),("SEU PAI?","2","1"),("SEU AMOR?","2","1"),("AGORA DÁ.","2","2"),
("VOCÊ RESPONDE","2","3"),("ALGUMAS PERGUNTAS","2","3"),("E A GENTE CRIA","4","3"),("UMA MÚSICA","2","3"),("COM A HISTÓRIA","3","3"),("DE VOCÊS.","2","3"),
("A PRÉVIA","2","4"),("É GRÁTIS.","2","4"),("SÓ PAGA","2","5"),("SE GOSTAR.","2","5"),
("ESCOLHA QUEM","2","6"),("VAI CHORAR","2","6"),("DE EMOÇÃO.","2","6"),("TOQUE EM","2","7"),("SAIBA MAIS.","2","7")]
grp=[(d,int(n),int(s)) for d,n,s in phr]
spoken="Se você pudesse dar uma música pra alguém, pra quem seria? Sua mãe? Seu pai? Seu amor? Agora dá. Você responde algumas perguntas e a gente cria uma música com a história de vocês. A prévia é grátis. Só paga se gostar. Escolha quem vai chorar de emoção. Toque em saiba mais."
words=spoken.split(); print(len(words),sum(g[1] for g in grp))
# fix counts to actual word counts
grp=[(d,len(d.split()) if d!="E A GENTE CRIA" else 4,s) for d,n,s in grp]
# adjust: displayed words may differ from spoken; compute spoken counts manually
nsp=[3,3,2,3,2,2,2,2,2,2,4,2,3,2,2,2,2,2,2,2,2,2,2]
# 'SE VOCÊ PUDESSE'3 'DAR UMA MÚSICA'3 'PRA ALGUÉM,'2 'PRA QUEM SERIA?'3 | 'SUA MÃE?'2 'SEU PAI?'2 'SEU AMOR?'2 'AGORA DÁ.'2 | 'VOCÊ RESPONDE'2 'ALGUMAS PERGUNTAS'2 'E A GENTE CRIA'4 'UMA MÚSICA'2 'COM A HISTÓRIA'3 'DE VOCÊS.'2 | 'A PRÉVIA'2 'É GRÁTIS.'2 | 'SÓ PAGA'2 'SE GOSTAR.'2 | 'ESCOLHA QUEM'2 'VAI CHORAR'2 'DE EMOÇÃO.'2 | 'TOQUE EM'2 'SAIBA MAIS.'2
grp=[(d,n,s) for (d,_,s),n in zip(grp,nsp)]
print(sum(nsp),len(words)); assert sum(nsp)==len(words)
gt,vend,vdur=word_times(VO,spoken,grp)
for g in gt: print(f"{g['t0']:.2f} {g['text']}")
END=round(vdur+1.0,2)
shots=[]
def S(src,ss,t0,t1,**k): shots.append(Shot(src,ss,t0,t1,**k))
S('C1.mp4',0.5,0,gt[3]['t1']+0.1,move='push',zoom=0.14,tr=None)
S('mae.mp4',4.0,gt[3]['t1']+0.1,gt[4]['t1']+0.05,move='punch',zoom=0.16,tr='flash')
S('pai.mp4',3.0,gt[4]['t1']+0.05,gt[5]['t1']+0.05,move='punch',zoom=0.16,tr='flash')
S('casal.mp4',3.0,gt[5]['t1']+0.05,gt[7]['t1']+0.1,move='punch',zoom=0.16,tr='flash')
S('C2.mp4',0.5,gt[7]['t1']+0.1,gt[10]['t1']+0.1,move='push',zoom=0.12,tr='whip')
S('C1.mp4',4.0,gt[10]['t1']+0.1,gt[13]['t1']+0.1,move='pull',zoom=0.12,tr='whip')
S('C3.mp4',0.5,gt[13]['t1']+0.1,gt[15]['t1']+0.1,move='push',zoom=0.12,tr='whip')
S('C2.mp4',4.5,gt[15]['t1']+0.1,gt[17]['t1']+0.1,move='push',zoom=0.14,tr='whip')
S('C3.mp4',4.5,gt[17]['t1']+0.1,gt[20]['t1']+0.1,move='push',zoom=0.16,tr='whip')
S('endcard',0,gt[21]['t0']-0.25,END,kind='endcard',tr='whip')
fonts=dict(brand=ImageFont.truetype(G+'Poppins-Bold.ttf',46),head=ImageFont.truetype(arch,86),sub=ImageFont.truetype(G+'Poppins-Medium.ttf',46),cta=ImageFont.truetype(G+'Poppins-Bold.ttf',58))
end=EndCard(gt[21]['t0']-0.25,END,'CANÇÃO PRA QUEM VOCÊ AMA',['Quem vai chorar','de emoção?'],['Prévia grátis','Só paga se gostar'],'SAIBA MAIS',fonts,dict(bg1=(8,40,48),bg2=(10,14,30),fg=(255,255,255),acc=(110,235,210),btn_fg=(8,30,36)))
cap=ImageFont.truetype(arch,76)
class Chips:
    def __init__(s,items,f): s.i=items; s.f=f
    def draw(s,cv,t):
        for k,(txt,ta,tb) in enumerate(s.i):
            if not (ta<=t<tb): continue
            e=ease_out_back((t-ta)/0.3)
            pulse=1+0.05*math.sin((t-ta)*10)*max(0,1-(t-ta)/0.6)
            d0=ImageDraw.Draw(cv); w=d0.textlength(txt,font=s.f)
            bw,bh=int(w+130),130
            im=Image.new('RGBA',(bw,bh),(0,0,0,0)); d=ImageDraw.Draw(im)
            d.rounded_rectangle((0,0,bw-1,bh-1),65,fill=(110,235,210,255))
            d.text((bw/2,bh/2),txt,font=s.f,fill=(8,30,36,255),anchor='mm')
            paste_center(cv,im,W/2,300,(0.6+0.4*e)*pulse)
fch=ImageFont.truetype(arch,64)
chips=Chips([('MÃE',gt[4]['t0'],gt[5]['t0']),('PAI',gt[5]['t0'],gt[6]['t0']),('SEU AMOR',gt[6]['t0'],gt[7]['t0']),('AGORA DÁ.',gt[7]['t0'],gt[8]['t0'])],fch)
ov=[chips,Captions(gt,cap,hi=(110,235,210),y=1400,skip_sent=(7,),stroke=9),
    Pill('PRÉVIA GRÁTIS',gt[8]['t0'],gt[17]['t1']+0.4,ImageFont.truetype(G+'Poppins-Bold.ttf',42),y=210,bg=(110,235,210),fg=(8,30,36)),
    Bullets([('Responde perguntas',gt[8]['t0'],gt[13]['t1']+0.3),('Ouve a prévia',gt[14]['t0'],gt[17]['t1']+0.4),('Só paga se gostar',gt[16]['t0'],gt[17]['t1']+0.4)],ImageFont.truetype(G+'Poppins-Bold.ttf',44),y0=330,gap=120,chk=(110,235,210)),
    end,Progress(END-0.3,(110,235,210))]
grade=Grade(warm=-0.04,contrast=1.1,sat=1.05,lift=(8,3,0),vig=0.4,grain=4)
ev=[('impact',0.0,0.8),('pop',gt[4]['t0'],0.8),('pop',gt[5]['t0'],0.8),('pop',gt[6]['t0'],0.8),('impact',gt[7]['t0'],1.0),('ding',gt[8]['t0'],0.6),('pop',gt[16]['t0'],0.8),('riser',gt[21]['t0'],0.5),('ding',gt[21]['t0']+0.2,0.7)]
for s in shots[1:]: ev.append(('whoosh',s.t0,0.6))
if STILLS: render(shots,ov,END,grade,'/home/claude/pv/s/C',endcard=end,stills=STILLS); sys.exit()
render(shots,ov,END,grade,'C_silent.mp4',endcard=end)
sfx=sfx_track(END,ev); sh("cp sfx_tmp.wav sfxC.wav")
mix_audio(VO,'/home/claude/v/m1.mp4',4,11,'sfxC.wav',END,'C_audio.wav',mvol=0.36)
sh(f"ffmpeg -v error -y -i C_silent.mp4 -i C_audio.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart Presente-AD-C-pergunta.mp4")
print('done',END)
