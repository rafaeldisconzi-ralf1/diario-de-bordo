import numpy as np, wave, json, subprocess
SR=44100; TOT=24.2; N=int(SR*TOT); rng=np.random.default_rng(5); t=np.arange(N)/SR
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
def slam():
    n=int(0.45*SR); kt=np.arange(n)/SR
    return kick(1.0,0.2)[:n]+0.5*lp(rng.standard_normal(n),3)*np.exp(-kt/0.05)
def tick(): n=int(0.03*SR); return np.diff(rng.standard_normal(n),prepend=0)*np.exp(-np.arange(n)/SR/0.006)
# música 132 bpm, tom diferente
mus=np.zeros(N); bpm=132; beat=60/bpm
prog=[[196,233.1,293.7],[174.6,220,261.6],[155.6,196,233.1],[174.6,220,261.6]]
bass=[49,43.65,38.9,43.65]
for b in range(int(TOT/beat)+1):
    tb=b*beat; ch=prog[(b//4)%4]
    add(mus,kick(0.6),tb)
    if b%2==1:
        n=int(0.12*SR); c=rng.standard_normal(n)*np.exp(-np.arange(n)/SR/0.03); add(mus,np.diff(c,prepend=0),tb,0.18)
    for s in range(2): add(mus,tone(ch[(b*2+s)%3]*2,0.2,0.07)*0.5,tb+s*beat/2,0.07)
    bt=np.arange(int(0.4*SR))/SR; add(mus,np.sin(2*np.pi*bass[(b//4)%4]*bt)*np.exp(-bt/0.25),tb,0.22)
    n=int(0.04*SR); add(mus,np.diff(rng.standard_normal(n),prepend=0)*np.exp(-np.arange(n)/SR/0.012),tb+beat/2,0.05)
vol=np.where(t<0.25,0.0,0.50); vol=np.where(t>21.05,0.8,vol)
mus*=vol; k=int((TOT-1.0)*SR); mus[k:]*=np.linspace(1,0,N-k)
fx=np.zeros(N)
add(fx,kick(1.4,0.3),0.25); add(fx,whoosh(0.3),0.0,0.4)
for x in [1.74,5.73,10.86,13.01,15.6,18.5,21.08]: add(fx,whoosh(0.4),x-0.25,0.45); add(fx,kick(1.0,0.22),x,0.7)
# cronômetro: ticks na cena 3
for i in range(int((10.86-5.73)*8)): add(fx,tick(),5.73+i/8,0.5)
# cards entrando + check
for t0 in [5.73,6.63,7.84,8.88]: add(fx,whoosh(0.25),t0-0.05,0.3); add(fx,tone(660,0.12,0.06),t0+0.7,0.3); add(fx,tone(990,0.2,0.1),t0+0.78,0.3)
# resultado caixa registradora
for f,dt in [(1047,0),(1319,0.08),(1568,0.16),(2093,0.24)]: add(fx,tone(f,0.9,0.4),11.5+dt,0.35)
for k2 in range(10): add(fx,tone(3000+k2*90,0.04,0.012),11.85+k2*0.04,0.1)
# calendário
for i in range(7): add(fx,tone(900+i*140,0.12,0.05),13.6+i*0.25,0.22)
# carimbos
for x in [15.62,16.35,17.3]: add(fx,slam(),x,0.9)
# preço
for f,dt in [(1047,0),(1319,0.09),(1568,0.18)]: add(fx,tone(f,0.7,0.3),19.12+dt,0.3)
# final
add(fx,kick(1.4,0.3),21.08,0.9)
for f,dt in [(1047,0.4),(1319,0.5),(1568,0.6),(2093,0.7)]: add(fx,tone(f,0.9,0.4),21.08+dt,0.22)
for k2 in range(4): add(fx,tone(880,0.08,0.03),22.0+k2*0.45,0.12)
v=subprocess.run(['ffmpeg','-v','error','-i','narracao.wav','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout
v=np.frombuffer(v,dtype=np.float32).astype(np.float64); v/=np.max(np.abs(v))
voice=np.zeros(N); add(voice,v,0.25,0.95)
env=np.abs(voice); kk=int(0.15*SR); env=np.convolve(env,np.ones(kk)/kk,'same'); duck=1-0.55*np.clip(env*8,0,1)
mix=voice+mus*duck+fx*0.9
mix/=np.max(np.abs(mix))*1.05
st=np.stack([mix,mix],1)
with wave.open('mix.wav','wb') as wf:
    wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((st*32767).astype('<i2').tobytes())
print('ok')
