#!/usr/bin/env python3
# Trilha original (sintetizada por codigo, sem amostras de terceiros): 124 BPM, 8 compassos em loop. Licenca: dominio publico (CC0) por ser gerada aqui.
import numpy as np, wave, sys
SR=44100; BPM=124; beat=60/BPM; bars=8; N=int(SR*beat*4*bars)
t=np.arange(N)/SR; mix=np.zeros(N)
def env(n,a=0.005,d=0.15):
    x=np.arange(n)/SR; return np.minimum(x/a,1)*np.exp(-x/d)
def put(buf,start,sig):
    s=int(start*SR); e=min(s+len(sig),len(buf)); buf[s:e]+=sig[:e-s]
rng=np.random.default_rng(7)
# acordes (Am, F, C, G) por compasso, 2 compassos cada
prog=[(57,60,64),(53,57,60),(48,52,55),(55,59,62)]
f=lambda m:440*2**((m-69)/12)
for b in range(bars):
    ch=prog[(b//2)%4]; t0=b*beat*4
    for i in range(16):  # 16avos: arpejo
        st=t0+i*beat/4; n=int(SR*beat/4*1.6); x=np.arange(n)/SR
        m=ch[i%3]+12*((i//3)%2)
        sig=(np.sign(np.sin(2*np.pi*f(m)*x))*0.5+np.sin(2*np.pi*f(m)*x)*0.5)*env(n,0.003,0.09)*0.10
        put(mix,st,sig)
    for q in range(4):  # kick e baixo a cada tempo
        st=t0+q*beat; n=int(SR*0.25); x=np.arange(n)/SR
        kick=np.sin(2*np.pi*(55+90*np.exp(-x*28))*x)*np.exp(-x*9)*0.9; put(mix,st,kick)
        nb=int(SR*beat*0.5); xb=np.arange(nb)/SR
        bass=np.sin(2*np.pi*f(ch[0]-24)*xb)*env(nb,0.004,0.22)*0.45; put(mix,st+beat/2,bass)
        nh=int(SR*0.06); hat=rng.standard_normal(nh)*np.exp(-np.arange(nh)/SR*70)*0.12; put(mix,st+beat/2,hat)
    for q in (1,3):  # palma/caixa
        nh=int(SR*0.18); x=np.arange(nh)/SR
        sn=(rng.standard_normal(nh)*0.5+np.sin(2*np.pi*190*x)*0.5)*np.exp(-x*22)*0.35; put(mix,t0+q*beat,sn)
    pad=sum(np.sin(2*np.pi*f(m)*t[:int(SR*beat*4)]) for m in ch)*0.05
    put(mix,t0,pad*np.minimum(np.arange(len(pad))/SR/0.3,1))
mix/=np.max(np.abs(mix))*1.05
a=(mix*32767).astype(np.int16)
w=wave.open(sys.argv[1],"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(a.tobytes()); w.close()
