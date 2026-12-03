import numpy as np, wave, json, subprocess
SR=44100; TOT=32.6; N=int(SR*TOT); rng=np.random.default_rng(11); t=np.arange(N)/SR
W=json.load(open('words.json'))
def add(buf,sig,t0,g=1.0):
    i=int(t0*SR); j=min(N,i+len(sig))
    if 0<=i<N: buf[i:j]+=g*sig[:j-i]
def tone(f,dur,d=0.1,a=0.004):
    n=int(dur*SR); tt=np.arange(n)/SR; return np.sin(2*np.pi*f*tt)*np.minimum(1,tt/a)*np.exp(-tt/d)
def lp(x,k=8): return np.convolve(x,np.ones(k)/k,'same')
def kick(g=1.0,d=0.16):
    kt=np.arange(int(0.45*SR))/SR; return g*np.sin(2*np.pi*(42+120*np.exp(-kt/0.035))*kt)*np.exp(-kt/d)
def whoosh(dur=0.45,k=5):
    n=int(dur*SR); return lp(rng.standard_normal(n),k)*np.sin(np.pi*np.arange(n)/n)**2
def slam(): # carimbo
    n=int(0.45*SR); kt=np.arange(n)/SR
    return kick(1.0,0.2)[:n]+0.5*lp(rng.standard_normal(n),3)*np.exp(-kt/0.05)
# --- música: 124 bpm, graves e batida ---
mus=np.zeros(N); bpm=124; beat=60/bpm
prog=[[220,261.6,329.6],[196,246.9,293.7],[174.6,220,261.6],[196,246.9,293.7]]
bass=[55,49,43.65,49]
for b in range(int(TOT/beat)+1):
    tb=b*beat; ch=prog[(b//4)%4]
    add(mus,kick(0.55),tb) if b%2==0 else None
    if b%2==1:
        n=int(0.14*SR); c=rng.standard_normal(n)*np.exp(-np.arange(n)/SR/0.035); add(mus,np.diff(c,prepend=0),tb,0.16)
    for s in range(2):
        add(mus,tone(ch[(b*2+s)%3]*2,0.25,0.09)*0.5,tb+s*beat/2,0.07)
    bt=np.arange(int(0.45*SR))/SR; add(mus,np.sin(2*np.pi*bass[(b//4)%4]*bt)*np.exp(-bt/0.28),tb,0.22)
    n=int(0.04*SR); add(mus,np.diff(rng.standard_normal(n),prepend=0)*np.exp(-np.arange(n)/SR/0.012),tb+beat/2,0.05)
vol=np.where(t<0.25,0.0,0.50)
vol=np.where(t>28.0,0.8,vol)
mus*=vol; mus[int((TOT-1.0)*SR):]*=np.linspace(1,0,N-int((TOT-1.0)*SR))
# --- efeitos ---
fx=np.zeros(N)
add(fx,kick(1.4,0.3),0.25); add(fx,whoosh(0.3),0.0,0.4)
for x in [2.25,5.2,7.7,13.95,20.9,24.2]: add(fx,whoosh(0.4),x-0.25,0.45)
for x in [2.25,5.2,7.7,10.7,13.95,20.9,24.2,28.0]: add(fx,kick(1.0,0.22),x,0.7)
# contador embaralhando
for k in range(60): add(fx,tone(1500+(k%7)*120,0.03,0.01),3.2+k*0.045,0.10)
# calendário
for i in range(7): add(fx,tone(900+i*140,0.12,0.05),8.3+i*0.3,0.22)
# carimbos
for x in [10.7,11.55,12.35]: add(fx,slam(),x,0.9)
# itens do frete
for x,f in [(14.2,1200),(15.3,500),(16.0,520),(16.7,1300)]:
    k=[w for w in W if w['w'].lower().startswith(('frete','diesel','pedágio','diária'))]
for w in W:
    lw=w['w'].lower().strip(',.?!:')
    if lw in('frete','diesel','pedágio','diária'):
        pos= lw in('frete','diária'); add(fx,tone(1318 if pos else 330,0.25,0.12),w['s'],0.35); add(fx,whoosh(0.2),w['s']-0.1,0.3)
# sobrou (caixa registradora) / faltou
s=[w for w in W if w['w'].lower()=='sobrou'][-1]['s']
for f,dt in [(1047,0),(1319,0.08),(1568,0.16),(2093,0.24)]: add(fx,tone(f,0.9,0.4),s+dt,0.35)
for k in range(10): add(fx,tone(3000+k*90,0.04,0.012),s+0.35+k*0.04,0.1)
fa=[w for w in W if w['w'].lower().startswith('faltou')][0]['s']
add(fx,tone(196,0.5,0.25),fa,0.4); add(fx,tone(185,0.5,0.25),fa+0.12,0.35)
# preço / gostou
dz=[w for w in W if w['w'].lower()=='dezenove'][0]['s']
for f,dt in [(1047,0),(1319,0.09),(1568,0.18)]: add(fx,tone(f,0.7,0.3),dz-0.1+dt,0.3)
add(fx,kick(1.2,0.25),dz-0.1,0.8)
# check de "não cobra sozinho"
ck=[w for w in W if w['w'].lower().startswith('sozinho')][0]['s']
for f,dt in [(1319,0),(1760,0.1)]: add(fx,tone(f,0.5,0.2),ck+dt,0.3)
# final: impacto + pulsos
add(fx,kick(1.4,0.3),28.0,0.9)
for f,dt in [(1047,0.4),(1319,0.5),(1568,0.6),(2093,0.7)]: add(fx,tone(f,0.9,0.4),28.0+dt,0.22)
for k in range(5): add(fx,tone(880,0.08,0.03),29.0+k*0.45,0.12)
# --- voz ---
v=subprocess.run(['ffmpeg','-v','error','-i','narracao.wav','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout
v=np.frombuffer(v,dtype=np.float32).astype(np.float64); v/=np.max(np.abs(v))
voice=np.zeros(N); add(voice,v,0.25,0.95)
# duck: música abaixa quando a voz fala
env=np.abs(voice); k=int(0.15*SR); env=np.convolve(env,np.ones(k)/k,'same'); duck=1-0.55*np.clip(env*8,0,1)
mix=voice*1.0+mus*duck*1.0+fx*0.9
mix/=np.max(np.abs(mix))*1.05
st=np.stack([mix,mix],1)
with wave.open('mix.wav','wb') as wf:
    wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((st*32767).astype('<i2').tobytes())
print('ok')
