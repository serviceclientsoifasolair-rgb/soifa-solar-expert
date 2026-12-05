import numpy as np, sys
from scipy.io import wavfile
from scipy.signal import butter, lfilter
SR=48000; D=float(sys.argv[2]); OUT=float(sys.argv[3]); SH=OUT-99.0; N=int(SR*D); rng=np.random.default_rng(7)
L=np.zeros(N); R=np.zeros(N)
bpm=96; beat=60/bpm; bar=4*beat
def f(m): return 440*2**((m-69)/12)
prog=[[50,57,62,66],[47,54,59,62],[43,50,55,59],[45,52,57,61]]  # D Bm G A
def lvl(t, pts):  # piecewise linear automation
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]; return np.interp(t,xs,ys)
def add(sig,s,pan=0.0):
    a=int(s*SR); 
    if a>=N: return
    sig=sig[:N-a]; L[a:a+len(sig)]+=sig*(1-pan)/1; R[a:a+len(sig)]+=sig*(1+pan)/1
nb=int(D/bar)+1
for b in range(nb):
    s=b*bar; ch=prog[b%4]; n=int(bar*1.15*SR); t=np.arange(n)/SR
    env=np.minimum(1,t/0.8)*np.minimum(1,(t[-1]-t)/0.6)
    g=lvl(s,[(0,.5),(7,.8),(90.0+SH,.8),(95.0+SH,.6),(99.0+SH,1.0),(112.0+SH,.8),(115.0+SH,0)])
    pad=sum((np.sin(2*np.pi*f(m)*t)+0.5*np.sin(2*np.pi*f(m)*1.003*t)+0.25*np.sin(2*np.pi*f(m+12)*t))*(0.8+0.2*np.sin(2*np.pi*0.25*t+m)) for m in ch)
    add(0.022*g*pad*env,s,-0.15); add(0.022*g*pad*env*0.9,s+0.012,0.15)
    # bass (from 40s)
    gb=lvl(s,[(0,0),(38,0),(41,1),(90.0+SH,1),(93.0+SH,0),(99.0+SH,1),(112.0+SH,.7)])
    if gb>0:
        for k in [0,1.5,2,3]:
            bt=np.arange(int(beat*0.9*SR))/SR
            add(0.11*gb*np.sin(2*np.pi*f(ch[0]-12)*bt)*np.exp(-bt*2.5)*np.minimum(1,bt/0.01),s+k*beat)
    # kalimba pattern (from 7s)
    gk=lvl(s,[(0,0),(6,0),(8,1),(90.0+SH,1),(93.0+SH,.5),(97.0+SH,.4),(99.0+SH,1),(112.0+SH,.8)])
    if gk>0:
        pat=[ch[1]+12,ch[2]+12,ch[3]+12,ch[2]+12,ch[1]+24,ch[3]+12,ch[2]+12,ch[3]+24]
        for k,m in enumerate(pat):
            kt=np.arange(int(0.9*SR))/SR; fr=f(m)
            tone=(np.sin(2*np.pi*fr*kt)+0.35*np.sin(2*np.pi*fr*2.76*kt)*np.exp(-kt*14)+0.15*np.sin(2*np.pi*fr*5.4*kt)*np.exp(-kt*25))*np.exp(-kt*5)
            add(0.05*gk*tone,s+k*beat/2,0.3 if k%2 else -0.3)
# drums: shaker 16ths from 20s, soft kick from 40s
nbeats=int(D/beat)
for k in range(nbeats):
    s=k*beat
    gs=lvl(s,[(0,0),(18,0),(21,1),(90.0+SH,1),(93.0+SH,0),(99.0+SH,0),(101.0+SH,1),(110.0+SH,.6),(113.0+SH,0)])
    for q in range(4):
        if gs<=0: break
        n=int(0.05*SR); sh=rng.standard_normal(n)*np.exp(-np.arange(n)/SR*(60 if q%2 else 90))
        add(0.025*gs*(1.0 if q==2 else 0.6)*sh,s+q*beat/4,0.4)
    gk=lvl(s,[(0,0),(39,0),(41,1),(89.0+SH,1),(91.0+SH,0),(101.0+SH,0),(102.0+SH,1),(111.0+SH,.6),(113.0+SH,0)])
    if gk>0 and k%2==0 or (gk>0 and k%4==3):
        kt=np.arange(int(0.3*SR))/SR
        add(0.25*gk*np.sin(2*np.pi*(48+70*np.exp(-kt*35))*kt)*np.exp(-kt*9),s)
    if gk>0 and k%4==2:
        n=int(0.12*SR); add(0.04*gk*rng.standard_normal(n)*np.exp(-np.arange(n)/SR*35),s,-0.2)
# shimmer / risers
def shimmer(s,dur=2.5,amp=0.05):
    t=np.arange(int(dur*SR))/SR; sig=np.zeros_like(t)
    for m in [86,90,93,98]:
        sig+=np.sin(2*np.pi*f(m)*t)*np.exp(-t*1.5)*(0.5+0.5*np.sin(2*np.pi*6*t+m))
    add(amp*sig*np.minimum(1,t/0.05),s)
shimmer(0.3,3,0.035); shimmer(OUT-0.2,3.5,0.05)
# whooshes at transitions
for ts in map(float,sys.argv[1].split(',')):
    n=int(0.7*SR); w=rng.standard_normal(n)*np.sin(np.linspace(0,np.pi,n))**2
    b,a=butter(2,[500/(SR/2),4500/(SR/2)],'band'); add(0.05*lfilter(b,a,w),ts-0.45)
# impact at outro
kt=np.arange(int(2.5*SR))/SR; add(0.35*np.sin(2*np.pi*(40+60*np.exp(-kt*20))*kt)*np.exp(-kt*2.2),OUT)
b,a=butter(2,10000/(SR/2)); L=lfilter(b,a,L); R=lfilter(b,a,R)
fo=int(3*SR); L[-fo:]*=np.linspace(1,0,fo); R[-fo:]*=np.linspace(1,0,fo)
fi=int(0.8*SR); L[:fi]*=np.linspace(0,1,fi); R[:fi]*=np.linspace(0,1,fi)
m=max(np.abs(L).max(),np.abs(R).max()); L/=m/0.8; R/=m/0.8
wavfile.write(sys.argv[4],SR,np.stack([L,R],1).astype(np.float32))
