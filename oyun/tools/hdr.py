import numpy as np,sys
def hdr(p):
    b=open(p,'rb').read();i=b.index(b'\n\n')+2;j=b.index(b'\n',i);q=b[i:j].split();h,w=int(q[1]),int(q[3]);d=np.frombuffer(b,'u1',offset=j+1);o=np.empty((h,w,4),'u1');k=0
    for y in range(h):
        assert d[k]==2 and d[k+1]==2;k+=4
        for c in range(4):
            x=0
            while x<w:
                n=int(d[k])
                if n>128:o[y,x:x+n-128,c]=d[k+1];x+=n-128;k+=2
                else:o[y,x:x+n,c]=d[k+1:k+1+n];x+=n;k+=1+n
    e=np.ldexp(1.,o[...,3].astype(int)-136);return o[...,:3]*e[...,None]
if __name__=='__main__':
    for f in sys.argv[1:]:
        a=hdr(f);L=a@[.2126,.7152,.0722];y,x=np.unravel_index(L.argmax(),L.shape);H,W=L.shape;u=a[:H//2];print(f.split('/')[-1],a.shape,'güneş u%.3f yük %.1f°'%(x/W,90-y/H*180),'maks',L.max(),'üst ort',u.mean((0,1)).round(3),'medyan',np.median(u,(0,1)).round(3),'ufuk',a[H//2-40:H//2-5].mean((0,1)).round(3),'p99.5',np.percentile(L,99.5).round(2))
