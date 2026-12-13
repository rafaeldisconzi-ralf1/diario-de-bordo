import subprocess,re,numpy as np,wave,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
F='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
def sh(c): subprocess.run(c,shell=True,check=True)
# ---------- voice timing
sil=subprocess.run("ffmpeg -i vo.mp3 -af silencedetect=n=-35dB:d=0.15 -f null - 2>&1",shell=True,capture_output=True,text=True).stdout
dur=25.547750
st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',sil)];en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',sil)]
segs=[];cur=0.0
for s,e in zip(st,en+[dur]*len(st)):
    if s>cur+0.03: segs.append((cur,s))
    cur=e
if cur<dur-0.05: segs.append((cur,dur))
# first sentence starts after leading silence
off=max(0,segs[0][0]-0.12); segs=[(a-off,b-off) for a,b in segs]; vend=segs[-1][1]
SENT=[ [("ELE CHOROU",2),("QUANDO OUVIU",2),("ESSA MÚSICA",2)],
 [("E ELA FOI",3),("FEITA SÓ",2),("PRA ELE,",2),("COM A HISTÓRIA",3),("DA VIDA DELE",3)],
 [("TODO NATAL",2),("É IGUAL:",2),("PRESENTE QUE",2),("NINGUÉM LEMBRA",2),("DEPOIS",1)],
 [("AGORA IMAGINA",2),("DAR UMA MÚSICA",3),("COM O NOME",3),("E A HISTÓRIA",3),("DE QUEM",2),("VOCÊ AMA",2)],
 [("VOCÊ RESPONDE",2),("ALGUMAS PERGUNTAS,",2),("OUVE A PRÉVIA",3),("GRÁTIS,",1),("E SÓ PAGA",3),("SE GOSTAR",2)],
 [("R$ 14,90",4),("SÓ ATÉ",2),("24 DE DEZEMBRO",5)],
 [("TOQUE EM",2),("SAIBA MAIS",2)]]
groups=[];sid=[]
for si,s in enumerate(SENT):
    for t,n in s: groups.append((t,n,si))
SPOKEN=("Ele chorou quando ouviu essa música. E ela foi feita só pra ele, com a história da vida dele. Todo Natal é igual: presente que ninguém lembra depois. Agora imagina dar uma música com o nome e a história de quem você ama. Você responde algumas perguntas, ouve a prévia grátis, e só paga se gostar. Catorze reais e noventa, só até vinte e quatro de dezembro. Toque em saiba mais.").split()
assert sum(n for _,n,_ in groups)==len(SPOKEN),(sum(n for _,n,_ in groups),len(SPOKEN))
w=[len(x)+(4 if x[-1] in '.?,:' else 0) for x in SPOKEN]
tot=sum(b-a for a,b in segs); W=sum(w)
def real(t):
    for a,b in segs:
        if t<=b-a: return a+t
        t-=b-a
    return segs[-1][1]
cum=0;wt=[]
for x in w: wt.append((real(cum/W*tot),real((cum+x)/W*tot)));cum+=x
gt=[];i=0
for t,n,si in groups:
    gt.append((wt[i][0],wt[i+n-1][1],t,si));i+=n
# sentence boundaries
sb=[]
for si in range(7):
    g=[x for x in gt if x[3]==si]; sb.append((g[0][0],g[-1][1]))
print([ (round(a,2),round(b,2)) for a,b in sb], vend)
bounds=[0]+[ (sb[i][1]+sb[i+1][0])/2 for i in range(6)]
END=vend+1.8
bounds.append(END)  # bounds[i]..bounds[i+1] = sentence i region
def seg(i): return bounds[i],bounds[i+1]
# ---------- demo frames
def demo(n,crop,tag):
    im=Image.open(f's_{n}.png').convert('RGB').crop(crop).resize((840,int((crop[3]-crop[1])*840/1080)),Image.LANCZOS)
    H=min(im.height,1240); im=im.crop((0,0,840,H))
    bg=Image.new('RGB',(1080,1920),(29,18,32))
    d=ImageDraw.Draw(bg)
    for y in range(1920):
        c=int(20+30*(y/1920)); d.line((0,y,1080,y),fill=(c+10,int(c*0.5)+6,c+12))
    sh_=Image.new('RGBA',(1080,1920),(0,0,0,0));ds=ImageDraw.Draw(sh_)
    x0,y0=120,210
    ds.rounded_rectangle((x0-14,y0-14,x0+840+14,y0+H+14),48,fill=(255,154,168,255))
    sh_=sh_.filter(ImageFilter.GaussianBlur(30)); bg.paste(sh_,(0,0),sh_)
    d=ImageDraw.Draw(bg)
    d.rounded_rectangle((x0-12,y0-12,x0+852,y0+H+12),44,fill=(14,10,16))
    m=Image.new('L',im.size,0);ImageDraw.Draw(m).rounded_rectangle((0,0,im.width,im.height),36,fill=255)
    bg.paste(im,(x0,y0),m)
    f=ImageFont.truetype(F,46)
    t=tag; wd=d.textlength(t,font=f)
    d.rounded_rectangle((540-wd/2-34,70,540+wd/2+34,150),40,fill=(255,154,168))
    d.text((540-wd/2,82),t,font=f,fill=(42,16,32))
    bg.save(f'd_{n}.png')
for n,c in [('q1',(0,409,1080,2338)),('q2',(0,0,1080,1929)),('q3',(0,0,1080,1929)),('q6',(0,0,1080,1929))]:
    demo(n,c,'PRÉVIA GRÁTIS')
# ---------- end card
def endcard():
    im=Image.new('RGB',(1080,1920),(29,18,32));d=ImageDraw.Draw(im)
    for y in range(1920):
        c=int(20+30*(y/1920)); d.line((0,y,1080,y),fill=(c+10,int(c*0.5)+6,c+12))
    f0=ImageFont.truetype(F,40);f1=ImageFont.truetype(F,84);f2=ImageFont.truetype(F,52);f3=ImageFont.truetype(F,62)
    t="♪ CANÇÃO PRA QUEM VOCÊ AMA";t="CANÇÃO PRA QUEM VOCÊ AMA"
    wd=d.textlength(t,font=f0);d.text(((1080-wd)/2,300),t,font=f0,fill=(255,154,168))
    for i,l in enumerate(["Uma música com a","história de quem","você ama"]):
        wd=d.textlength(l,font=f1);d.text(((1080-wd)/2,520+i*112),l,font=f1,fill=(251,244,241))
    for i,l in enumerate(["Ouça a prévia grátis.","Só paga se gostar."]):
        wd=d.textlength(l,font=f2);d.text(((1080-wd)/2,960+i*72),l,font=f2,fill=(255,154,168))
    d.rounded_rectangle((200,1200,880,1340),70,fill=(255,154,168))
    t="SAIBA MAIS";wd=d.textlength(t,font=f3);d.text(((1080-wd)/2,1233),t,font=f3,fill=(42,16,32))
    im.save('end.png')
endcard()
# ---------- shots: (source, start_in_src, fx, sentence index, fraction range)
# each shot: kind 'v' video or 'i' image; time range inside the ad
shots=[]
def add(kind,src,ss,t0,t1,fx):
    shots.append((kind,src,ss,t0,t1,fx))
a,b=seg(0); add('v','pai.mp4',1.6,a,b,'in')
a,b=seg(1); m=(a+b)/2; add('v','mae.mp4',2.0,a,m,'in'); add('v','casal.mp4',3.2,m,b,'in')
a,b=seg(2); add('v','b1.mp4',0.4,a,b,'bw')
a,b=seg(3); m=(a+b)/2; add('v','b3.mp4',0.6,a,m+0.3,'in'); add('v','b2.mp4',1.0,m+0.3,b,'out')
a,b=seg(4); q=(b-a)/4
for k,n in enumerate(['q1','q2','q3','q6']): add('i',f'd_{n}.png',0,a+k*q,a+(k+1)*q,'dem')
a,b=seg(5); q=(b-a)/4
for k,(s,ss) in enumerate([('b4.mp4',1.2),('pai.mp4',5.6),('casal.mp4',6.0),('mae.mp4',6.3)]): add('v',s,ss,a+k*q,a+(k+1)*q,'in' if k%2==0 else 'out')
a,b=seg(6); add('i','end.png',0,a,b,'endz')
os.makedirs('sh',exist_ok=True)
files=[]
for k,(kind,src,ss,t0,t1,fx) in enumerate(shots):
    d=t1-t0; fr=max(2,int(round(d*30)))
    if fx=='in': z="min(1+0.0011*on,1.15)"
    elif fx=='out': z="max(1.15-0.0011*on,1)"
    elif fx=='bw': z="max(1.12-0.0007*on,1)"
    elif fx=='dem': z="min(1+0.0009*on,1.06)"
    else: z="min(1+0.0006*on,1.05)"
    xy="x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
    pre="fps=30,scale=1080:1920:flags=lanczos,"
    if kind=='v':
        extra=",eq=saturation=0.35:contrast=1.05:brightness=-0.05" if fx=='bw' else ",eq=contrast=1.06:saturation=1.1"
        inp=f"-ss {ss} -t {d+0.2} -i {src}"; 
    else:
        extra="";inp=f"-loop 1 -t {d+0.2} -i {src}"
    sh(f"""ffmpeg -v error -y {inp} -vf "{pre}zoompan=z='{z}':{xy}:d=1:s=1080x1920:fps=30{extra},format=yuv420p" -frames:v {fr} -an -c:v libx264 -preset veryfast -crf 17 sh/{k:02d}.mp4""")
    files.append(f"sh/{k:02d}.mp4")
open('list.txt','w').write("".join(f"file '{f}'\n" for f in files))
sh("ffmpeg -v error -y -f concat -safe 0 -i list.txt -c copy base.mp4")
# ---------- caption overlays
FN=ImageFont.truetype(F,92)
ov=[]
for k,(t0,t1,txt,si) in enumerate(gt):
    if si==6: continue  # end card has its own CTA
    im=Image.new('RGBA',(1080,1920),(0,0,0,0));d=ImageDraw.Draw(im)
    big=(si==5 and k and txt.startswith('R$'))
    f=ImageFont.truetype(F,118 if big else 92)
    wd=d.textlength(txt,font=f)
    while wd>980: f=ImageFont.truetype(F,f.size-4);wd=d.textlength(txt,font=f)
    demo_scene= si==4
    y=1580 if demo_scene else 1290
    x=(1080-wd)/2
    col=(255,154,168) if (big or txt in("GRÁTIS,","SÓ PAGA","SE GOSTAR","E SÓ PAGA")) else (255,255,255)
    for dx in range(-6,7,3):
        for dy in range(-6,7,3): d.text((x+dx,y+dy),txt,font=f,fill=(0,0,0,255))
    d.text((x,y),txt,font=f,fill=col)
    nxt=gt[k+1][0] if k+1<len(gt) and gt[k+1][3]==si else t1+0.25
    fn=f'cap{k:02d}.png';im.save(fn);ov.append((fn,t0,max(nxt,t0+0.3)))
# price badge during sentence 6
im=Image.new('RGBA',(1080,1920),(0,0,0,0));d=ImageDraw.Draw(im)
f=ImageFont.truetype(F,56);t="PROMOÇÃO DE NATAL"
wd=d.textlength(t,font=f);d.rounded_rectangle((540-wd/2-36,210,540+wd/2+36,300),45,fill=(255,154,168));d.text((540-wd/2,222),t,font=f,fill=(42,16,32));im.save('badge.png')
a6,b6=seg(5)
# hook tag first sentence
im=Image.new('RGBA',(1080,1920),(0,0,0,0));d=ImageDraw.Draw(im)
t="PRESENTE DE NATAL";wd=d.textlength(t,font=f);d.rounded_rectangle((540-wd/2-36,210,540+wd/2+36,300),45,fill=(255,154,168));d.text((540-wd/2,222),t,font=f,fill=(42,16,32));im.save('hook.png')
inputs="-i base.mp4 "+"".join(f"-i {fn} " for fn,_,_ in ov)+"-i badge.png -i hook.png "
fc="";last="[0:v]"
for i,(fn,t0,t1) in enumerate(ov):
    fc+=f"{last}[{i+1}:v]overlay=0:0:enable='between(t,{t0:.3f},{t1:.3f})'[o{i}];";last=f"[o{i}]"
n=len(ov)
fc+=f"{last}[{n+1}:v]overlay=0:0:enable='between(t,{a6:.3f},{b6:.3f})'[p1];[p1][{n+2}:v]overlay=0:0:enable='between(t,0.2,{seg(0)[1]+seg(1)[1]-seg(1)[0]:.3f})'[vout]"
sh(f"""ffmpeg -v error -y {inputs} -filter_complex "{fc}" -map "[vout]" -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p silent.mp4""")
# ---------- audio: voice + music + whooshes
sr=44100; N=int(END*sr)
def whoosh(L=0.38):
    t=np.arange(int(L*sr))/sr; n=np.random.randn(len(t)); 
    from numpy.fft import rfft,irfft
    X=rfft(n);fr=np.fft.rfftfreq(len(n),1/sr); 
    c=np.interp(t,[0,L],[400,5000]); out=np.zeros(len(t))
    # simple moving band: sum of two filtered passes
    k=np.exp(-((t-L*0.5)/(L*0.28))**2)
    lp=np.convolve(n,np.ones(12)/12,'same'); return (lp*k*0.5)
np.random.seed(1)
sfx=np.zeros(N)
for (_,_,_,t0,t1,fx) in shots[1:]:
    s=int(max(0,t0-0.12)*sr); w_=whoosh(); sfx[s:s+len(w_)]+=w_[:max(0,N-s)] if s<N else 0
# pop on end card
tt=np.arange(int(0.25*sr))/sr; pop=np.sin(2*np.pi*880*tt)*np.exp(-tt*18)*0.4
s=int(seg(6)[0]*sr); sfx[s:s+len(pop)]+=pop[:N-s]
w16=(np.clip(sfx,-1,1)*32767).astype(np.int16)
with wave.open('sfx.wav','wb') as wf: wf.setnchannels(1);wf.setsampwidth(2);wf.setframerate(sr);wf.writeframes(w16.tobytes())
sh(f"""ffmpeg -v error -y -ss {off} -i vo.mp3 -i music.wav -i sfx.wav -filter_complex "
[0:a]aresample=44100,highpass=f=80,acompressor=threshold=-18dB:ratio=3,volume=1.25,apad,asplit=2[v][v2];
[1:a]atrim=3:15,asetpts=PTS-STARTPTS,aloop=loop=3:size=529200,atrim=0:{END},volume=0.30,afade=t=in:d=0.8,afade=t=out:st={END-1.2}:d=1.2[m];
[2:a]volume=0.55[s];
[m][v2]sidechaincompress=threshold=0.04:ratio=6:attack=15:release=250[md];
[v][md][s]amix=inputs=3:normalize=0:duration=longest,atrim=0:{END},alimiter=limit=0.95[a]" -map "[a]" -c:a pcm_s16le mix.wav""")
sh(f"ffmpeg -v error -y -i silent.mp4 -i mix.wav -c:v copy -c:a aac -b:a 192k -shortest Presente-AD-V1.mp4")
print('END',END)
