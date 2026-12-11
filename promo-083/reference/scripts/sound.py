"""Synthesised sound design: every finish is struck, every light is switched. No samples, no licences."""
import numpy as np, wave, sys
SR=48000; FPS=30; N=int(SR*632/FPS); L=np.zeros(N+SR*4); Rr=np.zeros(N+SR*4); rng=np.random.default_rng(7)
T=lambda f:int(f/FPS*SR)
def add(x,f,g=1,pan=0,off=0):
    i=T(f)+off
    if i<0: x=x[-i:]; i=0
    n=min(len(x),len(L)-i); a=(pan+1)*np.pi/4; L[i:i+n]+=x[:n]*g*np.cos(a)*1.414; Rr[i:i+n]+=x[:n]*g*np.sin(a)*1.414
def env(n,a,d): t=np.arange(n)/SR; return np.minimum(1,t/max(a,1e-4))*np.exp(-np.maximum(0,t-a)/d)
def band(n,lo,hi):
    X=np.fft.rfft(rng.normal(0,1,n)); f=np.fft.rfftfreq(n,1/SR); X*=1/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4); x=np.fft.irfft(X,n); return x/np.abs(x).max()
def modal(f0,ratios,dec,dur=2.0,click=.3,bright=1.0):
    n=int(SR*dur); t=np.arange(n)/SR; x=np.zeros(n)
    for k,q in enumerate(ratios): x+=np.sin(2*np.pi*f0*q*t+rng.uniform(0,6))*np.exp(-t/(dec/(1+k*.55)))*bright**k/(1+k*.6)
    m=int(SR*.012); c=band(m,900,9000)*np.exp(-np.arange(m)/SR/.0025); x[:m]+=c*click*2; return x/np.abs(x).max()
def whoosh(dur,lo,hi,peak=.5):
    n=int(SR*dur); t=np.linspace(0,1,n); e=np.where(t<peak,(t/peak)**2.2,((1-t)/(1-peak))**1.6); return band(n,lo,hi)*e
def sub(f0,f1,dur): n=int(SR*dur); t=np.arange(n)/SR; ph=2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-t/.05))/SR; return np.sin(ph)*env(n,.004,dur/3.2)
def click(hz=2600,g=1): n=int(SR*.05); t=np.arange(n)/SR; return (band(n,hz*.5,hz*2)*np.exp(-t/.004)+.5*np.sin(2*np.pi*hz*.22*t)*np.exp(-t/.010))*g
def pad(freqs,f0,f1,fi,fo,g):
    n=T(f1)-T(f0); t=np.arange(n)/SR
    for ch,de in ((0,-1),(1,1)):
        x=np.zeros(n)
        for q in freqs:
            for h,a in ((1,1),(2,.28),(3,.10),(4,.04)):
                x+=a*np.sin(2*np.pi*q*h*t*(1+de*.0011)+rng.uniform(0,6))*(1+.22*np.sin(2*np.pi*(.11+.07*h)*t+q))/q**.35
        x/=np.abs(x).max(); x*=np.clip(t/fi,0,1)**1.5*np.clip((n/SR-t)/fo,0,1)**1.5*g; (L if ch==0 else Rr)[T(f0):T(f0)+n]+=x
METAL=(1,2.76,5.40,8.93,13.3); STONE=(1,1.58,2.41,3.3); GLASS=(1,2.32,4.25,6.63,9.4)
# bed: A add9 > F maj7 > D > A
pad((55,110,164.8,246.9),0,215,1.6,1.6,.17); pad((43.65,130.8,174.6,220,329.6),196,335,1.0,1.2,.16); pad((49,98,146.8,220),322,508,.9,.7,.12); pad((55,110,220,277.2,329.6,493.9),500,632,.25,1.7,.21)
# ember and pull back
add(whoosh(1.5,180,1600,.8),2,.10,-.3); add(whoosh(1.1,120,2600,.62),30,.34); add(sub(90,44,1.6),52,.55)
# finishes: the front climbs, then the material answers
for f,snd,p in ((88,modal(1180,METAL[:3],.05,.5,.9),.2),(107,modal(520,(1,1.7,2.3,3.1),.10,1,.5),-.2),(126,modal(210,STONE,.06,.8,.8),.15),(150,modal(1480,GLASS,.75,2.4,.25),-.1),(170,modal(440,METAL,.95,2.8,.3),.1)):
    add(whoosh(.5,700,6500,.7),f,.17,p); add(snd,f+9,.27,p); add(sub(80,52,.35),f+9,.30)
add(sub(70,46,.5),144,.34); add(click(3200),144,.12)
# lights: breaker, then air
add(click(1700),204,.5); add(sub(95,48,.9),204,.5)
for f,p in ((227,-.4),(253,.4),(281,-.3)): add(whoosh(.55,160,1900,.6),f-4,.30,p); add(click(1500),f+4,.38,p); add(sub(74,50,.5),f+5,.34)
add(whoosh(.8,120,1500,.6),320,.28); add(whoosh(.45,300,3000,.7),346,.16); add(click(2300),364,.55); add(whoosh(.5,200,4200,.75),365,.30)
for k,(f,h) in enumerate(((371,1318),(374,1174),(376,988),(380,880),(383,659),(385,440))): add(modal(h,GLASS if k%2 else METAL[:4],.32,1.3,.3),f,.13,(-1)**k*.35)
add(sub(60,82,.9),372,.26); add(whoosh(.7,120,1600,.6),422,.22)
add(click(1900),452,.5,-.1); add(click(2200),465,.5,.1); add(click(2500),493,.65); add(sub(96,50,.6),494,.35)
# bench: parts land, then the switch
for k,(f,h,o) in enumerate(((517,330,STONE),(518,440,STONE),(519,1480,GLASS),(523,990,METAL[:4]))): add(modal(h,o,.14 if k<2 else .5,1.6,.8),f,.24,(-1)**k*.15)
add(whoosh(.5,300,3500,.85),501,.2); add(click(1300),525,.6); add(modal(220,(1,2,3,4.02),1.4,3,.02),527,.22); add(modal(880,(1,1.5,2),1.2,3,0),575,.05)
# small room
def rev(x,seed):
    r=np.random.default_rng(seed); n=int(SR*1.7); t=np.arange(n)/SR; ir=r.normal(0,1,n)*np.exp(-t/.36); ir[:int(SR*.011)]=0; M=len(x)+n; F=np.fft.rfft(ir,M); q=np.fft.rfftfreq(M,1/SR); F/=1+(q/5200)**2; F*=q/(q+160)
    y=np.fft.irfft(np.fft.rfft(x,M)*F,M)[:len(x)]; return y/(np.sqrt((ir**2).sum()))
l=L+.30*rev(L,1); r=Rr+.30*rev(Rr,2); l,r=l[:N],r[:N]; pk=max(np.abs(l).max(),np.abs(r).max()); g=1.5/pk; l,r=np.tanh(l*g)*.86,np.tanh(r*g)*.86
fo=np.clip((N-np.arange(N))/SR/.7,0,1); l*=fo; r*=fo
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.stack([l,r],1)*32767).astype('<i2').tobytes()); w.close()
for s in range(0,21,1): print(s,round(20*np.log10(np.sqrt((l[s*SR:(s+1)*SR]**2).mean())+1e-9),1),end=' | ')
