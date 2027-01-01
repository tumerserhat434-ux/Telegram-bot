# öğretici sesleri -> assets/anlat.js içindeki d: python anlat.py <ses klasörü (<kimlik>.mp3|wav)> <ffmpeg> <assets/anlat.js>
import sys,re,os,json,base64,subprocess
K,ff,o=sys.argv[1:4];M=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'anlat.json')));y=re.search(r'y:"([^"]+)"',open(o).read())[1];d={}
for k in M:
    f=next((f'{K}/{k}.{e}' for e in('mp3','wav') if os.path.exists(f'{K}/{k}.{e}')),None)
    if not f: print('YOK',k);continue
    # baş ve son sessizlik kırpılır, ses düzeyi eşitlenir, mono 48 kbit
    b=subprocess.run([ff,'-v','error','-i',f,'-af','silenceremove=start_periods=1:start_threshold=-48dB,areverse,silenceremove=start_periods=1:start_threshold=-48dB,areverse,loudnorm=I=-17:TP=-2,apad=pad_dur=0.15','-ac','1','-ar','32000','-b:a','48k','-f','mp3','-'],capture_output=True,check=True).stdout;d[k]=base64.b64encode(b).decode()
open(o,'w').write('// Anlatıcı: yüzü (oyuncu modelinden çekildi) ve sesi (d: ders kimliği -> mp3)\nwindow.ANLAT={y:"%s",d:{%s}};\n'%(y,',\n'.join(f'{k}:"{v}"' for k,v in d.items())));print(len(d),'ses',os.path.getsize(o)//1024,'KB')
