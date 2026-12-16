"""C02.2: pure descriptive geometry in integer price ticks, no quality score."""
import math
from itertools import pairwise

I64=2**63-1

def razon(a,b):
    return a/b if b else None

def episodios(x,sentido):
    pico=x[0]; a=None; profundidad=0; ip=None; out=[]
    for i,v in enumerate(x[1:],1):
        pico=max(pico,v) if sentido=="D" else min(pico,v)
        q=(pico-v) if sentido=="D" else (v-pico)
        if q:
            if a is None:a=i;profundidad=0
            if q>profundidad:profundidad=q;ip=i
        elif a is not None:
            out.append(dict(sentido=sentido,ordinal=len(out)+1,inicio=a,profundidad_indice=ip,ultimo=i-1,
                recuperacion=i,profundidad_ticks=profundidad,duracion=i-a,censurado=False,motivo=None))
            a=None
    if a is not None:
        out.append(dict(sentido=sentido,ordinal=len(out)+1,inicio=a,profundidad_indice=ip,ultimo=len(x)-1,
            recuperacion=None,profundidad_ticks=profundidad,duracion=len(x)-a,censurado=True,motivo="CENSURA_FINAL"))
    return out

def medir_intervalo(barras):
    """A complete, ordered, consecutive physical interval; caller checks time/coverage.
    Returns metric fields, explicit null reasons and episodes; no input timestamps.
    """
    b=list(barras)
    if not b:raise ValueError("Intervalo vacío")
    for r in b:
        if len(r)!=4 or any(type(v) is not int or not 0<v<=I64 for v in r):
            raise ValueError("Se requieren cuatro ticks enteros positivos int64")
        o,h,l,c=r
        if not l<=min(o,c)<=max(o,c)<=h:raise ValueError("OHLC incoherente")
    n=len(b);O=b[0][0];Z=b[-1][3]
    H=max(r[1] for r in b);L=min(r[2] for r in b)
    delta=Z-O;d=abs(delta);s=(delta>0)-(delta<0)
    A=H-O;B=O-L;R=H-L;GH=H-Z;GL=Z-L
    x=[O]+[r[3] for r in b]
    K=J=O;dc=uc=di=ui=mayor_rango=V=Vmin=Q=n_saltos=salto_abs=0
    pc=qc=prev=O;logs=[]
    for o,h,l,c in b:
        di=max(di,K-l,o-l,h-c)
        ui=max(ui,h-J,h-o,c-l)
        mayor_rango=max(mayor_rango,h-l)
        K=max(K,h);J=min(J,l)
        pc=max(pc,c);qc=min(qc,c)
        dc=max(dc,pc-c);uc=max(uc,c-qc)
        r=c-prev;g=o-prev
        V+=abs(r);Vmin+=abs(g)+2*(h-l)-abs(c-o)
        Q+=r*r;n_saltos+=int(g!=0);salto_abs+=abs(g)
        logs.append((math.log1p((c-prev)/prev) if abs(c-prev)<=prev//2 else math.log(c/prev))**2)
        prev=c
    ds=max(di,mayor_rango);us=max(ui,mayor_rango)
    if not (0<=dc<=di<=ds<=R and 0<=uc<=ui<=us<=R and d<=R and d<=V<=Vmin):
        raise ValueError("Invariante geométrica")
    hs=[i for i,r in enumerate(b,1) if r[1]==H];ls=[i for i,r in enumerate(b,1) if r[2]==L]
    arriba=sum(c>O for c in x[1:]);abajo=sum(c<O for c in x[1:]);igual=n-arriba-abajo
    signos=[1 if c>O else -1 for c in x[1:] if c!=O]
    epD=episodios(x,"D");epU=episodios(x,"U")
    m=dict(n=n,O=O,Z=Z,H=H,L=L,cuerpo_inicial=b[0][3]-O,delta=delta,d=d,s=s,A=A,B=B,R=R,GH=GH,GL=GL,
           pos=razon(GL,R),balance=razon(A-B,R),D_c=dc,D_inf=di,D_sup=ds,U_c=uc,U_inf=ui,U_sup=us,
           ancho_D=ds-di,ancho_U=us-ui,V=V,Vmin=Vmin,ef=razon(d,V),ef_max=razon(d,Vmin),
           n_saltos=n_saltos,salto_abs=salto_abs,Q=Q,vol=math.sqrt(Q)/10,vol_m1=math.sqrt(Q/n)/10,
           RV_log=math.fsum(logs),iH1=hs[0],iH2=hs[-1],nH=len(hs),iL1=ls[0],iL2=ls[-1],nL=len(ls),
           arriba=arriba,abajo=abajo,igual=igual,frac_arriba=arriba/n,frac_abajo=abajo/n,frac_igual=igual/n,
           cruces=sum(a!=b for a,b in pairwise(signos)),vel_neta=delta/(10*n),vel_abs=d/(10*n),ritmo=V/(10*n),
           n_ep_D=len(epD),n_ep_U=len(epU))
    razones={k:"DENOMINADOR_CERO" for k in ("pos","balance","ef","ef_max") if m[k] is None}
    if s:
        F,C,mc,mi,ms,G=(A,B,dc,di,ds,GH) if s>0 else (B,A,uc,ui,us,GL)
        if not (F>=d>0 and G==F-d and max(G,C)<=mi):raise ValueError("Invariante de orientación")
        m.update(F=F,C_op=C,M_c=mc,M_inf=mi,M_sup=ms,G=G,conservacion=d/F)
    else:
        for k in ("F","C_op","M_c","M_inf","M_sup","G","conservacion"):
            m[k]=None;razones[k]="SIN_SIGNO"
    if any(type(v) is int and abs(v)>I64 for v in m.values()):
        raise OverflowError("Resultado no cabe en int64")
    return dict(metrica=m,nulos=razones,episodios=epD+epU)
