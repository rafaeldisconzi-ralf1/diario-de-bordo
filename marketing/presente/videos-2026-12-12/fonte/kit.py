import sys; sys.path.insert(0,'/home/claude/pv')
from engine import *
import glob
G='/usr/share/fonts/truetype/google-fonts/'
def F(name,size):
    p=name if name.startswith('/') else (G+name if os.path.exists(G+name) else glob.glob(G+'ofl/**/'+name,recursive=True)[0])
    f=ImageFont.truetype(p,size)
    if 'Variable' in p:
        try: f.set_variation_by_name('Bold')
        except Exception as e:
            try: f.set_variation_by_axes([700])
            except Exception: pass
    return f
class Chips2:
    def __init__(s,items,f,bg,fg,y=300): s.i=items; s.f=f; s.bg=bg; s.fg=fg; s.y=y
    def draw(s,cv,t):
        for txt,ta,tb in s.i:
            if not (ta<=t<tb): continue
            e=ease_out_back((t-ta)/0.3); pulse=1+0.05*math.sin((t-ta)*10)*max(0,1-(t-ta)/0.6)
            d0=ImageDraw.Draw(cv); w=d0.textlength(txt,font=s.f); bw,bh=int(w+130),130
            im=Image.new('RGBA',(bw,bh),(0,0,0,0)); d=ImageDraw.Draw(im)
            d.rounded_rectangle((0,0,bw-1,bh-1),65,fill=s.bg+(255,)); d.text((bw/2,bh/2),txt,font=s.f,fill=s.fg+(255,),anchor='mm')
            paste_center(cv,im,W/2,s.y,(0.6+0.4*e)*pulse)
def build(name,vo,phr,spoken,plan,st,stills=None):
    grp=[(d,len(d.split()) if k is None else k,s) for d,k,s in phr]
    assert sum(g[1] for g in grp)==len(spoken.split()),(sum(g[1] for g in grp),len(spoken.split()))
    gt,vend,vdur=word_times(vo,spoken,grp)
    END=round(vdur+1.0,2)
    def gi(x,start=0):
        if isinstance(x,int): return x
        for i in range(start,len(gt)):
            if gt[i]['text']==x: return i
        raise KeyError(x)
    cta=gi(st['cta_idx'])
    shots=[]; cur=0.0; lastg=0
    for i,(src,ss,endi,kw) in enumerate(plan):
        endi=None if endi is None else gi(endi,lastg); lastg=endi if endi is not None else lastg
        t1=gt[endi]['t1']+0.1 if endi is not None else gt[cta]['t0']-0.25
        kw=dict(kw); kind=kw.pop('kind','clip')
        shots.append(Shot(src,ss,cur,t1,kind=kind,tr=(None if i==0 else kw.pop('tr','whip')),**kw)); cur=t1
    shots.append(Shot('endcard',0,cur,END,kind='endcard',tr='whip'))
    pal=st['pal']
    R=lambda x:gi(x)
    for k in ('chips','bullets'):
        if st.get(k): st[k]=[(t,R(a),R(b)) for t,a,b in st[k]]
    if st.get('pill'): t,a,b=st['pill']; st['pill']=(t,R(a),R(b))
    if st.get('badge'): a,b=st['badge']; st['badge']=(R(a),R(b))
    st['impacts']=[R(x) for x in st.get('impacts',[])]
    if st.get('bigs'): st['bigs']=[(k[0],R(k[1]),R(k[2]))+tuple(k[3:]) for k in st['bigs']]
    fonts=dict(brand=F('Poppins-Bold.ttf',46),head=F(st['end_font'],st.get('end_size',96)),sub=F('Poppins-Medium.ttf',46),cta=F('Poppins-Bold.ttf',58))
    end=EndCard(gt[cta]['t0']-0.25,END,'CANÇÃO PRA QUEM VOCÊ AMA',st['end_head'],st['end_sub'],'SAIBA MAIS',fonts,pal)
    cap=F(st['font'],st['size'])
    ov=[]
    if st.get('chips'): ov.append(Chips2([(t,gt[a]['t0'],gt[b]['t0']) for t,a,b in st['chips']],F(st['font'],64),pal['acc'],pal['btn_fg'],y=st.get('chips_y',300)))
    ov.append(Captions(gt,cap,hi=pal['acc'],y=st.get('y',1400),ydict=st.get('ydict',{}),skip_sent=st.get('skip',()),stroke=st.get('stroke',9)))
    if st.get('pill'):
        t,a,b=st['pill']; ov.append(Pill(t,gt[a]['t0']-0.1,gt[b]['t1']+0.5,F('Poppins-Bold.ttf',42),y=210,bg=pal['acc'],fg=pal['btn_fg']))
    if st.get('bullets'):
        ov.append(Bullets([(t,gt[a]['t0'],gt[b]['t1']+0.4) for t,a,b in st['bullets']],F('Poppins-Bold.ttf',st.get('bsize',44)),y0=st.get('by',300),gap=st.get('bgap',120),chk=pal['acc']))
    if st.get('badge'):
        a,b=st['badge']; ov.append(Badge([('SÓ ATÉ',34),('24/12',70),('R$ 14,90',44)],gt[a]['t0'],gt[b]['t1']+0.3,F('Poppins-Bold.ttf',40),x=860,y=st.get('badge_y',1030),d=330,bg=pal['acc'],fg=pal['btn_fg']))
    for k in st.get('bigs',[]):
        ov.append(BigText([(k[0],gt[k[1]]['t0'],gt[k[2]]['t1']+0.2,pal['acc'])],F(st['font'],k[3]),k[4],pal['acc']))
    ov+= [end,Progress(END-0.3,pal['acc'])]
    grade=Grade(**st['grade'])
    ev=[('impact',0.0,0.9),('riser',gt[cta]['t0'],0.5),('ding',gt[cta]['t0']+0.2,0.7)]
    for s in shots[1:]: ev.append(('whoosh',s.t0,0.6))
    for t,a,b in st.get('bullets',[]): ev.append(('pop',gt[a]['t0'],0.8))
    for x in st.get('impacts',[]): ev.append(('impact',gt[x]['t0'],0.9))
    if st.get('badge'): ev.append(('pop',gt[st['badge'][0]]['t0'],0.9))
    if stills: render(shots,ov,END,grade,f'/home/claude/pv/s/{name}',endcard=end,stills=stills); return
    render(shots,ov,END,grade,f'{name}_silent.mp4',endcard=end)
    sfx=sfx_track(END,ev); sh(f"cp sfx_tmp.wav sfx{name}.wav")
    m=st['music']; mix_audio(vo,m[0],m[1],m[2],f'sfx{name}.wav',END,f'{name}_audio.wav',mvol=m[3])
    sh(f"ffmpeg -v error -y -i {name}_silent.mp4 -i {name}_audio.wav -c:v libx264 -preset medium -crf 23 -maxrate 9M -bufsize 18M -c:a aac -b:a 192k -shortest -movflags +faststart Presente-AD-{name}.mp4")
    print('done',name,END)
