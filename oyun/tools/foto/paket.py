# tır ağı + kaplama -> assets/tir/<ad>.js (yalnız gerekince yüklenir)
import sys,json,base64,os
D,O,J,A=sys.argv[1:5];os.makedirs(A,exist_ok=True);b=lambda p:base64.b64encode(open(p,'rb').read()).decode()
FO=dict(emektar=1,bozkir=2,ayi=7,kuzey=6,kral=5);ARKA=dict(emektar=1.3,bozkir=-.24,ayi=-.42,kuzey=.66,kral=-3.18);ol={}
for a,k in FO.items():
    o=json.load(open(f'{O}/{a}.json'));cam=json.load(open(D+'/cam.json'))[str(k)];zs=(o['w'][1][2]-o['w'][0][2])/(cam['z'][1]-cam['z'][0]);o['arka']=round(o['w'][0][2]+(ARKA[a]-1.9)*zs,3);o['zs']=round(zs,3);ol[a]=o
    open(f'{A}/{a}.js','w').write('(window.TIRV=window.TIRV||{}).%s={g:"%s",\nc:"data:image/webp;base64,%s",\no:"data:image/webp;base64,%s"};\n'%(a,b(f'{O}/{a}.glb'),b(f'{O}/{a}.webp'),b(f'{O}/{a}_orm.webp')))
json.dump(ol,open(J,'w'),indent=1);print({a:(ol[a]['w'][0][2],ol[a]['arka'],ol[a]['mn'],ol[a]['mx'],ol[a]['far'],ol[a]['ref']) for a in ol})
