import subprocess,re,sys,os
from PIL import Image,ImageDraw,ImageFont
FONT='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
TXT={1:"Seu pai passa semanas na estrada. E todo reencontro é uma festa. Agora imagina receber ele com uma música que conta a história dele. Você responde oito perguntas, ouve a prévia grátis, e só paga se gostar. Catorze reais e noventa, no Pix ou no cartão. Faça a música do seu pai.",
2:"O que dar de Natal pra quem já tem de tudo? Dê uma música com a história dele. Você conta como é a vida na estrada, ouve a prévia grátis, e só paga se gostar. Catorze reais e noventa, só até vinte e quatro de dezembro. Um presente que ele nunca vai esquecer.",
3:"Quem ama um caminhoneiro conhece a saudade. A espera, o telefonema de madrugada, o reencontro. Essa história merece virar música. Você conta, ouve a prévia grátis, e só paga se gostar. Qual música você faria para ele? Conta aqui nos comentários."}
# captions shown with digits for price
SHOW={1:{"Catorze":"R$","reais":"14,90,","e":"","noventa,":""},}
IMG={1:('f2','f3','e2'),2:('f3','f1','e3'),3:('f1','f2','e1')}
def sh(c): subprocess.run(c,shell=True,check=True)
def active(path):
    o=subprocess.run(f"ffmpeg -i {path} -af silencedetect=n=-35dB:d=0.15 -f null - 2>&1",shell=True,capture_output=True,text=True).stdout
    dur=float(subprocess.run(f"ffprobe -v error -show_entries format=duration -of csv=p=0 {path}",shell=True,capture_output=True,text=True).stdout)
    st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',o)]; en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',o)]
    segs=[];cur=0.0
    for s,e in zip(st,en+[dur]*len(st)):
        if s>cur+0.05: segs.append((cur,s))
        cur=e
    if cur<dur-0.05: segs.append((cur,dur))
    return segs,dur
def mk(n):
    voice=f'v{n}.mp3'
    segs,dur=active(voice)
    # trim leading silence: start at segs[0][0]-0.15
    off=max(0,segs[0][0]-0.15)
    segs=[(a-off,b-off) for a,b in segs]
    vend=segs[-1][1]
    words=TXT[n].split()
    w=[len(x)+ (3 if x[-1] in '.?,' else 0) for x in words]
    tot_act=sum(b-a for a,b in segs)
    # map word weighted position (in active time) to real time
    def real(t):
        for a,b in segs:
            if t<=b-a: return a+t
            t-=b-a
        return segs[-1][1]
    cum=0;ts=[]
    for x in w: ts.append((real(cum/sum(w)*tot_act),real((cum+x)/sum(w)*tot_act)));cum+=x
    # groups of up to 3 words (break at sentence end)
    groups=[];cur=[]
    for i,x in enumerate(words):
        cur.append(i)
        if len(cur)==3 or x[-1] in '.?': groups.append(cur);cur=[]
    if cur: groups.append(cur)
    TAIL=3.5;T0=0.3
    total=T0+vend+0.4+TAIL
    f=ImageFont.truetype(FONT,84)
    ov=[]
    os.makedirs(f'c{n}',exist_ok=True)
    for gi,g in enumerate(groups):
        t=" ".join(words[i] for i in g).upper().replace(',','').rstrip('.')
        a=T0+ts[g[0]][0]; b=T0+ts[g[-1]][1]
        if gi+1<len(groups): b=T0+ts[groups[gi+1][0]][0]
        im=Image.new('RGBA',(1080,1920),(0,0,0,0));d=ImageDraw.Draw(im)
        # wrap
        lines=[t]
        if d.textlength(t,font=f)>980:
            ws=t.split();m=len(ws)//2+len(ws)%2;lines=[" ".join(ws[:m])," ".join(ws[m:])]
        y=1340
        for ln in lines:
            tw=d.textlength(ln,font=f)
            d.text(((1080-tw)/2,y),ln,font=f,fill=(255,255,255,255),stroke_width=9,stroke_fill=(0,0,0,255));y+=105
        p=f'c{n}/{gi:02d}.png';im.save(p);ov.append((p,a,b))
    a_,b_,e_=IMG[n]
    d1=(total-TAIL)*0.55; 
    inputs=f"-loop 1 -t {total} -i f{ {1:2,2:3,3:1}[n] }.png -loop 1 -t {total} -i f{ {1:3,2:1,3:2}[n] }.png -loop 1 -t {TAIL+0.5} -i e{ {1:2,2:3,3:1}[n] }.png -i {voice} -stream_loop 2 -i s{n}.wav"
    inputs+=''.join(f" -i {p}" for p,_,_ in ov)
    fc=[]
    # ken burns
    fc.append(f"[0:v]scale=1188:2112,zoompan=z='1.0+0.1*on/{int(total*25)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=25[a]")
    fc.append(f"[1:v]scale=1188:2112,zoompan=z='1.1-0.1*on/{int(total*25)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=25[b]")
    fc.append(f"[2:v]scale=1080:1920,format=yuv420p,fps=25[c]")
    X=round(d1,2);Y=round(total-TAIL,2)
    fc.append(f"[a][b]xfade=transition=fade:duration=0.8:offset={X}[ab]")
    fc.append(f"[ab][c]xfade=transition=fade:duration=0.6:offset={Y}[v0]")
    last='v0'
    for k,(p,a,b) in enumerate(ov):
        fc.append(f"[{last}][{5+k}:v]overlay=enable='between(t,{a:.2f},{b:.2f})'[o{k}]");last=f"o{k}"
    fc.append(f"[3:a]atrim=start={off:.2f},asetpts=PTS-STARTPTS,adelay={int(T0*1000)}|{int(T0*1000)},volume=1.6[vo]")
    fc.append(f"[4:a]volume=0.20,afade=t=in:d=0.5,afade=t=out:st={total-1.2:.2f}:d=1.2[mu]")
    fc.append(f"[vo][mu]amix=inputs=2:duration=longest:normalize=0,atrim=0:{total:.2f}[aout]")
    cmd=f"ffmpeg -v error -y {inputs} -filter_complex \"{';'.join(fc)}\" -map [{last}] -map [aout] -t {total:.2f} -c:v libx264 -preset veryfast -crf 21 -pix_fmt yuv420p -c:a aac -b:a 160k Cancao-V{n}.mp4"
    sh(cmd)
    print(n,'ok',round(total,1))
for n in map(int,sys.argv[1:]): mk(n)
