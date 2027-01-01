# Web sayfası klasörünü hazırlar: python sayfa.py <boş çıktı klasörü>
# sonradan inen içerik (assets/{tir,kamyon,kabin,isci}) kayıpsız sıkıştırılıp .bin olur (js/core.js: icerik), gerisi bağlantı olarak kalır; sayfa toplamı 256 MB'ı aşmamalı
import re,os,sys,glob,json,zlib,struct,base64,shutil
K=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');C=sys.argv[1];os.makedirs(C,exist_ok=True);assert not os.listdir(C),'çıktı klasörü boş olmalı'
I=open(K+'/index.html',encoding='utf8').read();D=set(re.findall(r'src="(assets/[^"]+)"',I));T=0
def yaz(yol,v):
    global T;p=os.path.join(C,yol);os.makedirs(os.path.dirname(p),exist_ok=True);open(p,'wb').write(v);T+=len(v)
for f in sorted(glob.glob(K+'/**/*',recursive=True)):
    y=os.path.relpath(f,K)
    if os.path.isdir(f) or y.startswith('tools') or y.endswith('.md'): continue
    v=open(f,'rb').read()
    if y=='index.html': v=I.replace('<script src="assets/sahne.js">','<script>window.PAKET=1</script>\n<script src="assets/sahne.js">',1).encode();assert b'PAKET' in v
    elif re.match(r'assets/(tir|kamyon|kabin|isci)/',y):
        if y in D: yaz(y,v)      # açılışta okunan (Emektar): ikisi de dursun
        P=[]
        def al(m):
            h=base64.b64decode(m[0])
            if base64.b64encode(h)!=m[0]: return m[0]
            P.append(h);return b'\x01%d\x01'%(len(P)-1)
        s=re.sub(rb'[A-Za-z0-9+/]{2000,}={0,2}',al,v);h=json.dumps([len(s)]+[len(p) for p in P]).encode();v=zlib.compress(struct.pack('<I',len(h))+h+s+b''.join(P),9);y=y[:-2]+'bin'
    yaz(y,v)
print(round(T/1048576,1),'MB')
