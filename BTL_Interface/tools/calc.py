import cmath, math
pi=math.pi
# divider chain per leg (top->bottom), E96 0.1%
chain=[49.9e3,24.9e3,12.4e3,6.19e3,3.09e3,3.09e3]
Rtot=sum(chain)
taps=[]  # ratio and thevenin at B, T2..T32
below=Rtot
for i in range(6):
    above=Rtot-below
    taps.append((below/Rtot, (above*below/Rtot) ))
    below-=chain[i]
Rs=1e3; Cf=1e-9; Cin=2.2e-6; Rprot=2.0e3
print("Divider total %.2fk"%(Rtot/1e3))
for n,(r,th) in zip([1,2,4,8,16,32],taps):
    print(f"  /{n:<2} ratio {r:.5f} = {20*math.log10(r):7.3f} dB (ideal {-20*math.log10(n):7.3f})  Thevenin {th/1e3:.2f}k")
def Hfront(f):
    s=2j*pi*f
    Zload=Rtot
    Zc=1/(s*Cf)
    Zb=(Zc*Zload)/(Zc+Zload)
    Zcin=1/(s*Cin)
    return Zb/(Zb+Rs+Zcin)
Rd=4.7e3; Cd=680e-12
def Hdiff(f):
    s=2j*pi*f; Z2=Rd/(1+s*Rd*Cd); return -Z2/Rd
R=2.0e3; C1=4.7e-9; C2=470e-12
def Hmfb(f):
    s=2j*pi*f
    num=-(1/(R*R*C1*C2)); den=s*s+s*(1/C1)*(3/R)+1/(R*R*C1*C2); return num/den
f0=1/(2*pi*R*math.sqrt(C1*C2)); Q=math.sqrt(C1/C2)/3
print(f"MFB f0 {f0/1e3:.1f} kHz Q {Q:.3f}; diff pole {1/(2*pi*Rd*Cd)/1e3:.1f} kHz; RC pole {1/(2*pi*Rs*Cf)/1e3:.1f} kHz")
def H(f): return Hfront(f)*Hdiff(f)*Hmfb(f)
ref=abs(H(1000))
print("Response re 1 kHz (x1 gain, /1 tap):")
for f in [10,20,50,100,1e3,5e3,10e3,15e3,20e3,30e3,40e3,50e3,70e3,100e3,200e3,450e3,900e3,1.35e6]:
    h=H(f); print(f"  {f/1e3:8.2f} kHz {20*math.log10(abs(h)/ref):8.3f} dB  phase {math.degrees(cmath.phase(h)):7.1f}")
# noise
k=1.38e-23;T=300
def vr(Rv): return math.sqrt(4*k*T*Rv)
en=4.3e-9
e2=math.sqrt(4*en**2+4*vr(Rd)**2)
emfb=math.sqrt((en*2)**2+3*vr(R)**2)  # rough
for n,(r,th) in zip([1,2,4,8,16,32],taps):
    for G in (1,10):
        Rleg=(Rs if n==1 else th+0)+Rprot
        if n==1: Rleg=Rs+Rprot
        legs=math.sqrt(2)*vr(Rleg)
        amps=math.sqrt(2)*en
        if G==1: rf=math.sqrt(2)*vr(1e3); rg=0
        else: rf=math.sqrt(2)*vr(1e3)/10; rg=vr(220)
        later=math.sqrt(e2**2+emfb**2)/G
        tot=math.sqrt(legs**2+amps**2+rf**2+rg**2+later**2)
        rti=tot/r*math.sqrt(20e3)
        out=tot*G*math.sqrt(20e3)
        uca=228e-6  # UCA222 noise floor, Vrms 22k BW (from -75 dB THD+N re 1.28 V)
        maxin=1.14/(G*r)
        print(f"/{n:<2} x{G:<2} gain {20*math.log10(G*r):6.1f} dB  max in {maxin:7.3f} Vrms  interface noise RTI {rti*1e6:7.2f} uV  UCA222 floor RTI {uca/(G*r)*1e6:8.1f} uV")
