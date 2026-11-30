import numpy as np, wave
SR=44100; T=26.5; n=int(SR*T); t=np.arange(n)/SR
rng=np.random.default_rng(5)
def lp(x,k): return np.convolve(x,np.ones(k)/k,'same')
def win(a,b,f=0.2): return np.clip((t-a)/f,0,1)*np.clip((b-t)/f,0,1)
out=np.zeros(n)
# zip sound in hook 0.15-1.1
def zipsound(a,b,amp=0.35):
    i0,i1=int(a*SR),int(b*SR); L=i1-i0
    x=np.arange(L)/SR; rate=np.linspace(60,140,L)
    ph=np.cumsum(rate)/SR
    env=np.sin(np.pi*np.arange(L)/L)
    out[i0:i1]+=amp*env*(np.sign(np.sin(2*np.pi*ph))*0.5+0.5)*lp(rng.normal(0,1,L),2)
zipsound(0.15,1.1)
zipsound(14.8,20.7,0.12)
# whooshes at scene changes
for a in (3.2,8.0,14.2,20.8):
    i=int(a*SR); L=int(0.5*SR); x=np.arange(L)/SR
    out[i:i+L]+=0.12*np.sin(np.pi*x/0.5)*lp(rng.normal(0,1,L),8)
# lock tick in tooth scene (8.2+3.6)
i=int(11.8*SR); L=int(0.15*SR); x=np.arange(L)/SR
out[i:i+L]+=0.4*np.exp(-x/0.02)*np.sin(2*np.pi*1200*x)+0.3*np.exp(-x/0.05)*np.sin(2*np.pi*160*x)
out*=np.clip((T-t)/1.0,0,1)
out/=max(1,np.abs(out).max()/0.85)
with wave.open('out/audio.wav','wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes())
