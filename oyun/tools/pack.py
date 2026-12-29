# modelleri JS içine gömer (file:// ve korumalı çerçevelerde de çalışsın diye)
import base64,sys
g,o=sys.argv[1:3]; b=lambda p:base64.b64encode(open(g+'/'+p,'rb').read()).decode()
open(o+'/models.js','w').write('window.MODELS={veh:"%s",\nprops:"%s"};\n'%(b('vehicles.q.glb'),b('props.q.glb')))
open(o+'/tarama.js','w').write('window.TARA={insan:"%s",\nesya:"%s"};\n'%(b('insan.glb'),b('tarama.glb')))
