"""Regenerates all schematics in this folder:  pip install schemdraw matplotlib && python draw.py"""
import os, math, numpy as np, schemdraw, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import schemdraw.elements as e
os.chdir(os.path.dirname(os.path.abspath(__file__)))

def new(name):
    d = schemdraw.Drawing(file=name+'.png', show=False, dpi=220)
    d.config(fontsize=11, unit=2.0, lw=1.4)
    return d
def W(d,*p):
    for a,b in zip(p,p[1:]): d.add(e.Line().at(a).to(b))
def T(d,xy,s,h='center',v='center',fs=11):
    d.add(e.Label().at(xy).label(s,halign=h,valign=v,fontsize=fs))
def R(d,a,b,s,loc='top'): d.add(e.Resistor().at(a).to(b).label(s,loc=loc))
def C(d,a,b,s,loc='bottom'): d.add(e.Capacitor().at(a).to(b).label(s,loc=loc))
def G(d,p): d.add(e.Ground().at(p))
def dot(d,*p):
    for q in p: d.add(e.Dot().at(q))
def O(d,p): d.add(e.Dot(open=True).at(p))
def box(d,x0,y0,x1,y1,title=''):
    W(d,(x0,y0),(x1,y0),(x1,y1),(x0,y1),(x0,y0))
    if title: T(d,((x0+x1)/2,(y0+y1)/2),title)
def pin(d,x,y,num,name,side):
    T(d,(x+(.15 if side=='l' else -.15),y),name,'left' if side=='l' else 'right',fs=10)
    T(d,(x+(-.15 if side=='l' else .15),y+.2),str(num),'right' if side=='l' else 'left',fs=9)

# 1. 555 carrier generator (topology as built, plus AC coupling)
with new('01_carrier_555') as d:
    box(d,4,0,8,6); T(d,(6,3),'555 timer',fs=13)
    for y,n,nm in [(4.5,6,'THR'),(3.5,2,'TRIG'),(1,5,'CTRL')]: pin(d,4,y,n,nm,'l')
    for y,n,nm in [(4.5,3,'OUT'),(2,7,'DISCH (n.c.)')]: pin(d,8,y,n,nm,'r')
    T(d,(5,5.7),'RST 4',fs=10); T(d,(7,5.7),'8 VCC',fs=10); T(d,(6,.3),'GND 1',fs=10)
    W(d,(5,6),(5,6.8),(7,6.8),(7,6)); W(d,(6,6.8),(6,7.2)); dot(d,(6,6.8)); T(d,(6,7.45),'+15 V')
    W(d,(6,0),(6,-.4)); G(d,(6,-.4))
    W(d,(4,4.5),(2,4.5)); W(d,(4,3.5),(2,3.5),(2,4.5)); dot(d,(2,4.5))
    R(d,(2,6.8),(2,4.5),'R1\n10 kΩ'); T(d,(2,7.1),'+15 V')
    C(d,(2,3.5),(2,1.5),'C1\n10 nF','top'); G(d,(2,1.5))
    W(d,(4,1),(3.4,1)); C(d,(3.4,1),(3.4,-.6),'C2\n10 nF','top'); G(d,(3.4,-.6))
    W(d,(8,4.5),(9,4.5),(9,8)); R(d,(9,8),(2.9,8),'R2 ≈ 300 Ω (220 Ω + 200 Ω trimmer)'); W(d,(2.9,8),(2.9,4.5)); dot(d,(2.9,4.5))
    W(d,(2,4.5),(0,4.5)); C(d,(0,4.5),(-2,4.5),'100 nF','top'); W(d,(-2,4.5),(-3,4.5)); O(d,(-3,4.5)); T(d,(-3.2,4.5),'VTRI','right')
    R(d,(-2,4.5),(-2,2),'10 kΩ'); G(d,(-2,2)); dot(d,(-2,4.5))

# 2. TL082 buffer and gain stage
with new('02_preamp_tl082') as d:
    O(d,(0,0)); T(d,(-.2,0),'v_sig\n(audio)','right'); R(d,(0,0),(2.5,0),'R = 4.7 kΩ')
    a=d.add(e.Opamp(leads=False).anchor('in2').at((2.5,0))); T(d,(3.7,a.out[1]),'U1A')
    o=a.out; i=a.in1
    W(d,i,(2,i[1]),(2,i[1]+1),(o[0]+.5,i[1]+1),(o[0]+.5,o[1])); W(d,o,(o[0]+1.5,o[1])); dot(d,(o[0]+.5,o[1]))
    x=o[0]+1.5; T(d,(x-.5,o[1]-.35),'v_B')
    W(d,(x,o[1]),(x,-1.5)); R(d,(x,-1.5),(x+2.8,-1.5),'Rc = 8.2 kΩ','bottom')
    b=d.add(e.Opamp(leads=False).anchor('in2').at((x+2.8,-1.5))); T(d,(x+4,b.out[1]),'U1B')
    i=b.in1; o=b.out; n=(x+2,i[1])
    W(d,i,n); R(d,n,(n[0],i[1]+2),'Ra\n10 kΩ','bottom')
    W(d,(n[0],i[1]+2),(n[0]-.8,i[1]+2)); G(d,(n[0]-.8,i[1]+2)); dot(d,n)
    W(d,(x+2.6,i[1]),(x+2.6,i[1]+1)); dot(d,(x+2.6,i[1])); R(d,(x+2.6,i[1]+1),(o[0]+.6,i[1]+1),'Rb = 39 kΩ + 1 kΩ')
    W(d,(o[0]+.6,i[1]+1),(o[0]+.6,o[1])); W(d,o,(o[0]+1.5,o[1])); dot(d,(o[0]+.6,o[1])); O(d,(o[0]+1.5,o[1])); T(d,(o[0]+1.7,o[1]),'v_ref','left')
    T(d,(x+.5,-3.4),'U1 = TL082, supply: pin 8 = +15 V, pin 4 = −15 V')

# 3. LM319 comparator with hysteresis
with new('03_pwm_lm319') as d:
    box(d,4,0,8,6); T(d,(6,3),'LM319\n(comparator 1)',fs=12)
    for y,n,nm in [(4.5,4,'+IN'),(3,5,'−IN'),(1,3,'GND')]: pin(d,4,y,n,nm,'l')
    for y,n,nm in [(4.5,12,'OUT')]: pin(d,8,y,n,nm,'r')
    T(d,(6,5.7),'11  V+',fs=10); T(d,(6,.3),'6  V−',fs=10)
    O(d,(0,4.5)); T(d,(-.2,4.5),'VTRI','right'); R(d,(0,4.5),(2.6,4.5),'rc2 = 1 kΩ'); W(d,(2.6,4.5),(4,4.5))
    O(d,(0,3)); T(d,(-.2,3),'v_ref','right'); R(d,(0,3),(2.6,3),'rc1 = 1 kΩ','bottom'); W(d,(2.6,3),(4,3))
    W(d,(4,1),(3,1)); G(d,(3,1))
    W(d,(6,6),(6,7)); T(d,(6,7.25),'+15 V'); C(d,(6,6.6),(4.2,6.6),'1 µF','top'); G(d,(4.2,6.6)); dot(d,(6,6.6))
    W(d,(6,0),(6,-1)); T(d,(6,-1.3),'−15 V'); C(d,(6,-.6),(4.2,-.6),'1 µF','bottom'); G(d,(4.2,-.6)); dot(d,(6,-.6))
    W(d,(8,4.5),(11,4.5)); O(d,(11,4.5)); T(d,(11.2,4.5),'PWM\n0–15 V','left')
    R(d,(9.2,6.6),(9.2,4.5),'rc4 = 1 kΩ','bottom'); T(d,(9.2,6.85),'+15 V'); dot(d,(9.2,4.5))
    W(d,(10,4.5),(10,8)); R(d,(10,8),(3,8),'rc3 = 150 kΩ (hysteresis)'); W(d,(3,8),(3,4.5)); dot(d,(3,4.5),(10,4.5))

# 4. Half bridge + IR2104  (shared by amplifier and inverter)
def bridge(name,pwm,cb,busc,outlabel,diode,fet):
    with new(name) as d:
        box(d,3,0,6,6); T(d,(4.5,3),'IR2104',fs=13)
        for y,n,nm in [(5,1,'VCC'),(3.5,2,'IN'),(2,3,'SD'),(.6,4,'COM')]: pin(d,3,y,n,nm,'l')
        for y,n,nm in [(5,8,'VB'),(4,7,'HO'),(2.5,6,'VS'),(1,5,'LO')]: pin(d,6,y,n,nm,'r')
        W(d,(3,5),(.8,5)); T(d,(.6,5),'+15 V','right'); C(d,(2,5),(2,4.25),'10 µF','top'); G(d,(2,4.25)); dot(d,(2,5))
        d.add(e.Diode().at((2.4,7)).to((5,7)).label(diode)); W(d,(2.4,7),(2.4,5)); dot(d,(2.4,5)); W(d,(5,7),(6.6,7),(6.6,5),(6,5)); dot(d,(6.6,5))
        W(d,(3,3.5),(.8,3.5)); O(d,(.8,3.5)); T(d,(.6,3.5),pwm,'right')
        R(d,(3,2),(.8,2),'10 kΩ','bottom'); T(d,(.6,2),'+15 V','right')
        W(d,(3,.6),(2.3,.6)); G(d,(2.3,.6))
        C(d,(6.6,5),(6.6,2.5),cb); W(d,(6,2.5),(6.6,2.5)); dot(d,(6.6,2.5))
        q1=d.add(e.NFet(diode=True).anchor('source').at((11,3.4)).reverse()); 
        q2=d.add(e.NFet(diode=True).anchor('source').at((11,-.4)).reverse())
        g1,g2,d1,d2,s1,s2=q1.gate,q2.gate,q1.drain,q2.drain,q1.source,q2.source
        W(d,(6,4),(7.4,4),(7.4,g1[1])); R(d,(7.4,g1[1]),g1,'10 Ω')
        W(d,(6,1),(7.4,1),(7.4,g2[1])); R(d,(7.4,g2[1]),g2,'10 Ω','bottom')
        mid=(s1[0],2.5); W(d,s1,mid,d2); W(d,(6.6,2.5),mid); dot(d,mid)
        W(d,d1,(d1[0],d1[1]+1)); T(d,(d1[0],d1[1]+1.3),'VDC = 50 V')
        C(d,(d1[0]+2,d1[1]+.5),(d1[0]+2,d1[1]-1),busc); W(d,(d1[0],d1[1]+.5),(d1[0]+2,d1[1]+.5)); G(d,(d1[0]+2,d1[1]-1)); dot(d,(d1[0],d1[1]+.5))
        G(d,s2)
        W(d,mid,(mid[0]+2.6,2.5)); O(d,(mid[0]+2.6,2.5)); T(d,(mid[0]+2.8,2.5),outlabel,'left')
        T(d,(s1[0]+.6,q1.drain[1]-.7),'S1\n'+fet,'left'); T(d,(s2[0]+.6,.3),'S2\n'+fet,'left')
bridge('04_power_stage','PWM','0.47 µF','100 µF\n100 V','Vsw\n(to filter)','UF4007','IRF540N')
bridge('06_inverter_leg','PWM\n(Arduino)','0.47 µF','220 µF\n100 V','To load\n(phase a)','1N4007 /\nUF4007','IRF740')

# 5. output filter
with new('05_output_filter') as d:
    O(d,(0,0)); T(d,(-.2,0),'Vsw','right')
    d.add(e.Inductor2().at((0,0)).to((3,0)).label('Lf = 22 µH, ≥10 A'))
    W(d,(3,0),(4,0)); dot(d,(4,0)); C(d,(4,0),(4,-2.5),'Cf\n2.2 µF','top'); C(d,(4,0),(7,0),'CH = 2200 µF / 50 V','top')
    W(d,(7,0),(8,0)); d.add(e.Speaker().at((8,0)).down().reverse()) if False else R(d,(8,0),(8,-2.5),'Speaker\n4 Ω','bottom')
    W(d,(0,-2.5),(8,-2.5)); O(d,(0,-2.5)); dot(d,(4,-2.5)); G(d,(4,-2.5))

# 7. regulator
with new('07_regulator_7815') as d:
    box(d,3,-.6,5.5,.8,'7815')
    O(d,(0,0)); T(d,(-.2,0),'VS = 25 V','right'); W(d,(0,0),(3,0)); W(d,(5.5,0),(8.5,0)); O(d,(8.5,0)); T(d,(8.7,0),'VCC = 15 V','left')
    C(d,(1.5,0),(1.5,-2),'CR1 1 µF'); C(d,(7,0),(7,-2),'CR2 1 µF'); W(d,(4.25,-.6),(4.25,-2)); W(d,(1.5,-2),(7,-2)); G(d,(4.25,-2)); dot(d,(1.5,0),(7,0),(4.25,-2))
    T(d,(2.8,.2),'1',fs=9); T(d,(4.45,-.8),'2',fs=9); T(d,(5.7,.2),'3',fs=9)

# block diagrams and layouts
def blocks(name,items,arrows,size):
    fig,ax=plt.subplots(figsize=size)
    for (x,y,w,h,t) in items:
        ax.add_patch(plt.Rectangle((x,y),w,h,fc='#eef3f8',ec='#1f3a5f',lw=1.5)); ax.text(x+w/2,y+h/2,t,ha='center',va='center',fontsize=10)
    for p,q,t in arrows:
        ax.annotate('',xy=q,xytext=p,arrowprops=dict(arrowstyle='->',color='#222',lw=1.4))
        if t: ax.text((p[0]+q[0])/2,(p[1]+q[1])/2+.18,t,ha='center',fontsize=8)
    ax.autoscale_view(); ax.set_aspect('equal'); ax.axis('off'); fig.savefig(name+'.png',dpi=220,bbox_inches='tight'); plt.close(fig)
blocks('00_amp_block',[(0,2,2,1.2,'TL082\nbuffer + gain'),(0,0,2,1.2,'555 carrier\n200 kHz'),(3,1,2,1.2,'LM319\nPWM'),(6,1,2,1.2,'IR2104 +\nhalf bridge'),(9,1,2,1.2,'LC low-pass'),(12,1,2,1.2,'Coupling cap\n+ speaker')],
 [((-1.2,2.6),(0,2.6),'audio'),((2,2.6),(3,1.9),''),((2,.6),(3,1.3),''),((5,1.6),(6,1.6),'PWM'),((8,1.6),(9,1.6),'0–50 V'),((11,1.6),(12,1.6),'')],(11,3))
blocks('08_inverter_layout',[(0,4,2.6,.9,'4-pin supply'),(3.2,4,2.6,.9,'7815 regulator'),(6.4,4,2.6,.9,'3-pin PWM in'),(0,1.6,2.6,1.8,'Phase a\nmodule'),(3.2,1.6,2.6,1.8,'Phase b\nmodule'),(6.4,1.6,2.6,1.8,'Phase c\nmodule'),(3.2,0,2.6,.9,'3-pin output')],[],(7,4))
blocks('09_amp_layout',[(0,4,3,.8,'±15 V + GND (3-pin)'),(6,4,3,.8,'50 V + GND (2-pin)'),(0,2.2,2,1.2,'Audio in\n+ TL082'),(0,0,2,1.2,'555\ntimer'),(2.6,1,1.5,1.8,'LM319'),(5,.6,2.2,2.6,'Power\nstage'),(8,.6,2.2,2.6,'LC\nfilter'),(11,1,2,1.8,'Speaker\noutput')],
 [((2,2.8),(2.6,2.3),''),((2,.6),(2.6,1.5),''),((4.1,1.9),(5,1.9),''),((7.2,1.9),(8,1.9),''),((10.2,1.9),(11,1.9),'')],(10,4))

# filter response (calculated)
L,Cf=22e-6,2.2e-6
f=np.logspace(0,6,1500); s=2j*np.pi*f
def H(RL,Cc): return s*RL*Cc/(s**3*L*Cf*RL*Cc+s**2*L*(Cf+Cc)+s*RL*Cc+1)
fig,ax=plt.subplots(figsize=(8,4))
for RL,Cc,l,st in [(4,2200e-6,'4 Ω, CH = 2200 µF (recommended)','-'),(6,2200e-6,'6 Ω, CH = 2200 µF','--'),(4,100e-6,'4 Ω, CH = 100 µF (original)',':')]:
    ax.semilogx(f,20*np.log10(abs(H(RL,Cc))),st,label=l)
for x in (20,20e3,200e3): ax.axvline(x,color='0.7',lw=.8)
ax.set(xlabel='Frequency (Hz)',ylabel='Gain Vspk/Vsw (dB)',ylim=(-40,10)); ax.grid(alpha=.3); ax.legend(fontsize=8)
fig.savefig('10_filter_response.png',dpi=220,bbox_inches='tight')
for RL in (4,6):
    for fr in (20,1e3,20e3,200e3):
        s0=2j*np.pi*fr; h=s0*RL*2200e-6/(s0**3*L*Cf*RL*2200e-6+s0**2*L*(Cf+2200e-6)+s0*RL*2200e-6+1); print(RL,fr,20*math.log10(abs(h)))
