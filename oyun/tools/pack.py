# varlıkları JS içine gömer (file:// ve korumalı çerçevelerde de çalışsın diye)
import base64,sys
g,t,o=sys.argv[1:4]; b=lambda p:base64.b64encode(open(p,'rb').read()).decode()
open(o+'/models.js','w').write('window.MODELS={veh:"%s",\nprops:"%s",\ndriver:"%s"};\n'%(b(g+'/vehicles.q.glb'),b(g+'/props.q.glb'),b(g+'/driver.q.glb')))
open(o+'/textures.js','w').write('window.TEX={albedo:"data:image/jpeg;base64,%s",\nnormal:"data:image/jpeg;base64,%s",\nleaf:"data:image/png;base64,%s"};\n'%(b(t+'/albedo.jpg'),b(t+'/normal.jpg'),b(t+'/leaf.png')))
