# Hyper3D çıktısını oku, oyun ölçüsüne getir (ileri +z, yukarı y, +x sol). ortak işlevler
import struct,json,io,numpy as np
from PIL import Image
def oku(p):
    b=open(p,'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);B=b[28+n:]
    def acc(i):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];t={5123:'u2',5125:'u4',5126:'f4'}[a['componentType']];return np.frombuffer(B,t,a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)
    p=j['meshes'][0]['primitives'][0];A=p['attributes']
    def img(k):
        v=j['bufferViews'][j['images'][j['textures'][k['index']]['source']]['bufferView']];return np.array(Image.open(io.BytesIO(B[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']])).convert('RGB'))
    m=j['materials'][0];q=m['pbrMetallicRoughness'];return dict(P=acc(A['POSITION']).astype(float),N=acc(A['NORMAL']).astype(float),U=acc(A['TEXCOORD_0']).astype(float)*[1,-1]+[0,1],F=acc(p['indices']).reshape(-1,3).astype(int),c=img(q['baseColorTexture']),mr=img(q['metallicRoughnessTexture']),n=img(m['normalTexture']))
# tekerler: yere değen köşelerden dingil yerleri ve yarıçap (ham ölçüde)
def teker(P):
    y0=P[:,1].min();a=P[(P[:,1]<y0+.02)&(np.abs(P[:,0])>.12)];h,e=np.histogram(a[:,2],200,(-1,1));on=h>h.max()*.04;L=[];i=0
    while i<200:
        if on[i]:
            k=i
            while k<200 and on[k:k+4].any():k+=1
            L.append((e[i],e[k]));i=k
        i+=1
    return y0,L
