# tek fotoğraftan kamera çözümü: teker merkezleri + yere değme noktaları + sağ/sol simetrik nokta çiftleri
import numpy as np,json,sys
from scipy.optimize import least_squares
C0=np.array([1168.,876.])
P={
 1:dict(r=.52,rim=[(1145,1292),(1817,1119),(2028,1056)],bot=[(1111,1489),(1800,1286),(2002,1216)],
  pair=[((763,1122),(273,1035)),((882,428),(370,393)),((845,1027),(235,930)),((657,970),(340,922)),((655,1138),(350,1085)),((640,812),(338,768))]),
 2:dict(r=.52,rim=[(1042,1238),(1854,1063),(2058,1010)],bot=[(1002,1433),(1822,1219),(2033,1160)],
  pair=[((769,1074),(269,1006)),((1170,454),(723,436)),((569,927),(320,896)),((569,1056),(320,1020))]),
 7:dict(r=.62,rim=[(996,1271),(1832,1109),(2053,1059)],bot=[(959,1472),(1809,1280),(2022,1222)],
  pair=[((661,1017),(240,947)),((753,706),(526,683)),((528,836),(314,806)),((714,1097),(162,1002)),((437,1119),(237,1086)),((481,874),(268,844))]),
 5:dict(r=.52,rim=[(914,1318),(1884,1089),(2044,1049)],bot=[(883,1482),(1863,1213),(2019,1168)],
  pair=[((741,1124),(302,1064)),((681,1125),(339,1068)),((1130,563),(850,550)),((653,899),(364,871)),((628,1232),(364,1188))]),
 6:dict(r=.52,rim=[(1212,1392),(1835,1236),(2029,1186)],bot=[(1191,1572),(1815,1389),(2018,1328)],
  pair=[((680,548),(449,544)),((815,541),(361,532)),((824,925),(344,881)),((694,1154),(324,1107)),((632,1036),(368,1004))]),
}
def rot(a,b,c):   # yaw, pitch, roll
    ca,sa,cb,sb,cc,sc=np.cos(a),np.sin(a),np.cos(b),np.sin(b),np.cos(c),np.sin(c)
    Y=np.array([[ca,0,sa],[0,1,0],[-sa,0,ca]]);X=np.array([[1,0,0],[0,cb,-sb],[0,sb,cb]]);Z=np.array([[cc,-sc,0],[sc,cc,0],[0,0,1]])
    return Z@X@Y
def proj(cam,X):
    f,a,b,c,tx,ty,tz=cam;q=(np.atleast_2d(X)@rot(a,b,c).T)*[1,1,-1]+np.array([tx,ty,tz])   # kamera: +x sağ, +y yukarı, +z derinlik
    return np.stack([C0[0]+f*q[:,0]/q[:,2],C0[1]-f*q[:,1]/q[:,2]],1)
def solve(k,f0=None):
    p=P[k];n=len(p['pair']);r=p['r']
    def unpack(v):
        cam=v[:7].copy();cam[0]*=1000;z=v[7:10];xt=v[10];S=v[11:].reshape(n,3);return cam,z,xt,S
    def res(v):
        cam,z,xt,S=unpack(v);A=[];B=[];w=[]
        for i in range(3): A+=[(xt,r,z[i]),(xt-.02,0,z[i])];B+=[p['rim'][i],p['bot'][i]];w+=[1,1]
        for s,(a,b) in zip(S,p['pair']): A+=[s,(-s[0],s[1],s[2])];B+=[a,b];w+=[1,1]
        e=(proj(cam,np.array(A,float))-np.array(B,float))/4
        return np.concatenate([e.ravel(),[(cam[3])*30,(xt-1.2)/.05,(z[0]-1.9)*3,(cam[0]-3600)/4000]])
    best=None
    for ya in(-.4,-.7,-1.0,.4,.7,1.0):
      for D in(12,18):
        v=np.concatenate([[3.6,ya,-.12,0,0,-1,D],[1.9,-1.1,-2.4,1.2],np.tile([.9,1.2,2.8],n)])
        try:s=least_squares(res,v,max_nfev=400,x_scale='jac')
        except Exception:continue
        if s.x[6]>0 and(best is None or s.cost<best.cost):best=s
    cam,z,xt,S=unpack(best.x);e=res(best.x)[:-4]*4
    return cam,z,xt,S,np.abs(e).max(),np.sqrt((e**2).mean())
if __name__=='__main__':
    o={}
    for k in P:
        cam,z,xt,S,mx,rm=solve(k);print(k,'f %.0f yaw %.1f pitch %.1f roll %.2f t %s'%(cam[0],*np.degrees(cam[1:4]),np.round(cam[4:],2)),'z',np.round(z,2),'xt %.2f'%xt,'maks %.1f rms %.1f'%(mx,rm));print(np.round(S,2).tolist());o[k]=dict(cam=cam.tolist(),z=z.tolist(),xt=xt)
    json.dump(o,open(sys.argv[1],'w'))
