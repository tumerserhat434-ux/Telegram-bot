# bash pack.sh <glb klasörü> <python> <gltf-transform kurulu klasör> : konumlar SIKIŞTIRILMAZ (düğüm adları/konumları fizik için gerekli)
T=$(cd "$(dirname "$0")"; pwd); for f in vehicles props; do (cd "$3" && npx gltf-transform quantize "$1/$f.glb" "$1/$f.q.glb" --pattern "{NORMAL,COLOR_0,TEXCOORD_*}" >/dev/null 2>&1) & done; wait; "$2" "$T/pack.py" "$1" "$T/../assets"; ls -la "$T/../assets/"
