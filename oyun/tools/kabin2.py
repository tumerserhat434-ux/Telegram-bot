# Yedi yeni tırın kabini: kabin.py kabuğu (torpido, direksiyon ve vites olmadan) + Hyper3D parçaları, ışığı birlikte pişmiş
# python kabin2.py <çıktı klasörü> <çözünürlük> <örnek> <tır> [parça klasörü]   parça klasörü: tools/hyper/kabin_parca.py çıktısı (<ad>.npz, yer.json)
import os,sys;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);import kabin_stil,kabin_stil2;kabin_stil.STIL.update(kabin_stil2.STIL2)
s=open(H+'/kabin.py').read()
def kes(a,b,y=''):
    global s;i=s.index(a);j=s.index(b,i);s=s[:i]+y+s[j:]
kes('# --- torpido','# pedallar',open(H+'/kabin2_ek.py').read()+'\n')
kes('# --- direksiyon (kendi','# --- stile özel')
s=s.replace("EK={n for n in grp if n in('kb_gosterge','kb_ekran','kb_led')","EK={n for n in grp if n in('kb_gosterge','kb_ekran','kb_led','kb_cam')")
s=s.replace("mk('bant',v,f,'siyah',w=.4)","mk('bant',v,f,Q.get('cer','siyah'),w=.6)")
s=s.replace("if n=='kb_led': u.data","if n in('kb_led','kb_cam'): u.data")
if len(sys.argv)>5:
    s=s.replace("if RES<=64: print('ONIZLEME')",open(H+'/kabin2_parca.py').read()+"\nif RES<=64: print('ONIZLEME')",1)
    s=s.replace("M=bpy.data.materials.new('kabin')","parca_isik()\nM=bpy.data.materials.new('kabin')",1).replace("bpy.ops.export_scene.gltf(","[bpy.data.objects.remove(q) for q in PO]\nbpy.ops.export_scene.gltf(",1)
exec(compile(s,H+'/kabin.py','exec'),{'__name__':'__main__','__file__':H+'/kabin.py'})
