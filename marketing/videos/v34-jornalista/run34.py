import sys,subprocess
sys.path.insert(0,'/home/claude/ugc/lib')
from edit import *
from PIL import Image, ImageDraw, ImageFont
B='/home/claude/v34/build/'; IN='/home/claude/v34/in/'; L='/home/claude/ugc/lib/'
OFF=[0,9.6,19.2]; CL=9.6; D=31.3; OUT_AT=28.8
os_=__import__('os'); os_.makedirs(B,exist_ok=True)
# 1) juntar clipes (video+audio)
fc=''.join(f"[{i}:v]trim=0:{CL},setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos,fps=30[v{i}];[{i}:a]atrim=0:{CL},asetpts=PTS-STARTPTS[a{i}];" for i in range(3))
fc+="[v0][v1][v2]concat=n=3:v=1:a=0,tpad=stop_mode=clone:stop_duration=3[v];[a0][a1][a2]concat=n=3:v=0:a=1,apad=whole_dur=%s[a]"%D
subprocess.run(['ffmpeg','-v','error','-y']+sum([['-i',IN+f'c{i+1}.mp4'] for i in range(3)],[])+['-filter_complex',fc,'-map','[v]','-map','[a]','-t',str(D),'-c:v','libx264','-crf','16','-r','30','-c:a','aac',B+'joined.mp4'],check=True)
# 2) musica mais longa
subprocess.run(['ffmpeg','-v','error','-y','-stream_loop','1','-i',L+'music30.wav','-t','33',B+'music33.wav'],check=True)
# 3) faixa vermelha + selo
f=lambda s:ImageFont.truetype(F,s)
def banner(text,path,tag="URGENTE"):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    x0,x1,y0,y1=40,1040,1230,1440
    d.rectangle((x0,y0,x1,y1),fill=(200,16,30,255)); d.rectangle((x0,y1,x1,y1+14),fill=(255,255,255,255))
    d.rectangle((x0,y0-62,x0+250,y0),fill=(255,255,255,255)); d.text((x0+22,y0-62),tag,font=f(52),fill=(200,16,30,255))
    s=88
    while d.textlength(text,font=f(s))>x1-x0-60 or True:
        # quebra em 2 linhas se largo
        if d.textlength(text,font=f(s))<=x1-x0-60: lines=[text];break
        w=text.split(); k=len(w)//2+len(w)%2; l1=' '.join(w[:k]); l2=' '.join(w[k:])
        if max(d.textlength(l1,font=f(s)),d.textlength(l2,font=f(s)))<=x1-x0-60: lines=[l1,l2];break
        s-=4
    th=len(lines)*s; y=y0+(y1-y0-th)/2-12
    for ln in lines:
        d.text(((W-d.textlength(ln,font=f(s)))/2,y),ln,font=f(s),fill=(255,255,255,255)); y+=s
    im.save(path)
def bug(path):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rectangle((40,70,470,150),fill=(12,22,48,235)); d.rectangle((40,70,60,150),fill=(200,16,30,255))
    d.text((78,76),"PLANTÃO DA BOLEIA",font=f(60),fill=(255,255,255,255))
    d.rectangle((40,156,200,206),fill=(200,16,30,255)); d.text((58,158),"AO VIVO",font=f(44),fill=(255,255,255,255))
    im.save(path)
def ex(path):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); t="NÚMEROS DE EXEMPLO"
    tw=d.textlength(t,font=f(40)); x=(W-tw)/2
    d.rounded_rectangle((x-18,1470,x+tw+18,1522),radius=10,fill=(0,0,0,170)); d.text((x,1474),t,font=f(40),fill=(255,255,255,255)); im.save(path)
bs=["FATUROU R$ 32 MIL E SAIU NO VERMELHO","FRETE BONITO, BOLSO VAZIO","R$ 24,90 POR MÊS · 7 DIAS DE GARANTIA"]
for i,t in enumerate(bs): banner(t,B+f'ban{i}.png')
bug(B+'bug.png'); ex(B+'ex.png')
O=OFF
Y,G='Y','G'
caps=[
("PLANTÃO!",{"PLANTÃO!":Y},0.0,0.9),
("RODOU TRINTA DIAS,",{"TRINTA":Y},0.92,2.3),
("FATUROU TRINTA E DOIS MIL...",{"DOIS":Y,"MIL...":Y},2.3,4.24),
("E SAIU DEVENDO",{"DEVENDO":Y},4.55,6.0),
("QUATROCENTOS REAIS.",{"QUATROCENTOS":Y,"REAIS.":Y},6.0,7.87),
("COMO ISSO ACONTECE?",{"ACONTECE?":Y},8.27,9.55),
("DIESEL, PEDÁGIO,",{"DIESEL,":Y,"PEDÁGIO,":Y},O[1]+0.54,O[1]+1.9),
("MOTORISTA, PARCELA.",{"PARCELA.":Y},O[1]+1.9,O[1]+3.33),
("FRETE BONITO,",{"FRETE":Y,"BONITO,":Y},O[1]+3.79,O[1]+4.8),
("BOLSO VAZIO.",{"BOLSO":Y,"VAZIO.":Y},O[1]+4.8,O[1]+5.74),
("ESSE APP NOVO FAZ A CONTA",{"CONTA":Y},O[1]+6.25,O[1]+7.7),
("ANTES DE VOCÊ FECHAR O FRETE.",{"FECHAR":Y},O[1]+7.7,O[1]+9.5),
("QUEM FAZ ESSA CONTA",{"CONTA":Y},O[2]+0.57,O[2]+1.8),
("ANTES DE FECHAR,",{"FECHAR,":Y},O[2]+1.8,O[2]+2.87),
("DECIDE MELHOR.",{"MELHOR.":G},O[2]+3.3,O[2]+4.27),
("SÃO 7 DIAS DE GARANTIA.",{"7":G,"DIAS":G,"GARANTIA.":G},O[2]+4.9,O[2]+6.97),
("TOCA EM SAIBA MAIS.",{"SAIBA":Y,"MAIS.":Y},O[2]+8.0,O[2]+9.5)]
caps=[(t,h,a,round(b-0.04,2)) for t,h,a,b in caps]
# legendas ficam abaixo da faixa: y0 ajustado
import edit as E
_cap=E.caption
E.caption=lambda t,hl,p,size=100,y0=1600:_cap(t,hl,p,size=96,y0=1560)
ov=[dict(png=B+'bug.png',x=0,y=0,a=0,b=OUT_AT),
 dict(png=B+'ban0.png',x=0,y=0,a=0.35,b=9.5),dict(png=B+'ban1.png',x=0,y=0,a=O[1]+0.35,b=O[1]+9.5),dict(png=B+'ban2.png',x=0,y=0,a=O[2]+0.35,b=O[2]+9.5),
 dict(png=B+'ex.png',x=0,y=0,a=0.35,b=9.5),
 dict(png=L+'p3s.png',x=760,y=300,a=O[1]+6.4,b=O[1]+9.55)]
sf=[('whoosh',0.3),('whoosh',O[1]+0.3),('whoosh',O[2]+0.3),('pop',O[1]+6.35),('ding',O[1]+7.0),('whoosh',OUT_AT-0.05),('ding',OUT_AT+0.2)]
build(dict(dir=B,video=B+'joined.mp4',out='/home/claude/v34/v34-jornalista-final.mp4',dur=D,music=B+'music33.wav',
 icon='/home/claude/diario-de-bordo/marketing/videos/v29-pack-27-11/icon-512.png',caps=caps,overlays=ov,
 outro=[("DIÁRIO DE BORDO",130,WH),("Veja quanto SOBROU",84,GR),("7 DIAS DE GARANTIA",96,YEL),("Toque em Saiba mais",84,WH)],
 outro_at=OUT_AT,sfx=sf))
