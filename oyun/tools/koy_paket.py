# Evler ve köy eşyaları -> assets/koy.js   (python koy_paket.py <assets> [ad,...]); BOLGE=1 ile dış bölgelerin yapıları -> assets/bolge.js, BOLGE=2 ile saha yapıları -> assets/sanayi.js, BOLGE=3 ile tamir atölyesi -> assets/tamir.js
import sys,os,json,base64; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np
BL=os.environ.get('BOLGE')
def yap(j):
    from koy_evler import EVLER,G; from koy_esya import ESYA
    if BL=='1': from koy_bolge import EVLER,ESYA
    if BL=='2': from koy_sanayi import EVLER,ESYA
    if BL=='3': from koy_tamir import EVLER,ESYA
    if BL=='4': from koy_tesis import EVLER,ESYA
    tur,n,L=j; g=G(L,7); b=(EVLER if tur=='ev' else ESYA)[n](g); m=g.bitir(ek=b.pop('_ek',None),isin=[56,24,16][L] if tur=='ev' else [40,20,12][L]); P,K=m['P'],m['K']
    q=[np.clip(np.round(P*1000),-32767,32767).astype('<i2'),np.clip(np.round(np.c_[m['N'],m['N'][:,0]*0]*127),-127,127).astype('i1'),np.clip(np.round(m['U']*2048),0,65535).astype('<u2'),np.round(np.c_[K[:,0],m['A']*255,K[:,1],K[:,2]*255]).astype('u1'),np.round(np.c_[np.clip(m['C']/1.25,0,1),m['C'][:,0]*0+1]*255).astype('u1')]
    n_=len(P); pos=np.c_[q[0],np.zeros((n_,1),'<i2')].astype('<i2'); blob=pos.tobytes()+q[1].tobytes()+q[2].tobytes()+q[3].tobytes()+q[4].tobytes()+m['I'].astype('<u2').tobytes(); assert n_<65536
    lo,hi=P.min(0),P.max(0); b={k:(np.round(np.array(v,float),3).tolist() if k in('kutu','baca','isik') else round(float(v),3)) for k,v in b.items()}
    return tur,n,L,n_,m['I'].size,blob,[round(float(v),2) for v in(*lo,*hi)],b
if __name__=='__main__':
    from koy_evler import EVLER; from koy_esya import ESYA
    if BL=='1': from koy_bolge import EVLER,ESYA
    if BL=='2': from koy_sanayi import EVLER,ESYA
    if BL=='3': from koy_tamir import EVLER,ESYA
    if BL=='4': from koy_tesis import EVLER,ESYA
    O=sys.argv[1]; sec=sys.argv[2].split(',') if len(sys.argv)>2 else None; J=[('ev',n,L) for n in EVLER for L in(0,1,2)]+[('es',n,L) for n in ESYA for L in(0,1)]; J=[j for j in J if not sec or j[1] in sec]; J.sort(key=lambda j:j[2])
    D={'ev':{},'es':{}}; B=bytearray()
    with ProcessPoolExecutor(int(os.environ.get('IS',3))) as x:
        for tur,n,L,v,i,blob,k,b in x.map(yap,J): e=D[tur].setdefault(n,dict(L=[],**b)); e['L'].append([len(B),v,i]); L or e.update(k=k); B+=blob+b'\0'*(-len(blob)%4)
    A={'1':'KOYB','2':'KOYS','3':'KOYT','4':'KOYR'}.get(BL,'KOYM'); open(f"{O}/{ {'1':'bolge','2':'sanayi','3':'tamir','4':'tesis'}.get(BL,'koy')}.js",'w').write(f'window.{A}='+json.dumps(D,separators=(',',':'))+f';{A}.b="'+base64.b64encode(bytes(B)).decode()+'";'); print('MB',len(B)/1e6,{n:e['k'] for n,e in D['ev'].items()})
