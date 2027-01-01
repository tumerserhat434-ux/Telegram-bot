# bash kabin2_tum.sh <geçici klasör> <python> <gltf-transform klasörü> <parça kökü> <çözünürlük> <örnek> <tır>...: Hyper3D parçalı kabini pişirir, assets/kabin/<tır>.js yapar
T=$(cd "$(dirname "$0")"; pwd); W=$1; P=$2; N=$3; K=$4; R=$5; Q=$6; shift 6
for k in "$@"; do a=${k%0}; mkdir -p "$W/$k"; "$P" -I "$T/kabin2.py" "$W/$k" $R $Q $a "$K/$k" > "$W/$k/log.txt" 2>&1 || { tail -5 "$W/$k/log.txt"; continue; }
"$P" -I "$T/hyper/kabin_ag.py" "$K/$k" "$W/$k/p.glb" >> "$W/$k/log.txt" 2>&1
for g in kabin p; do (cd "$N"; npx gltf-transform quantize "$W/$k/$g.glb" "$W/$k/$g.q.glb" --quantize-texcoord 14 --pattern "{NORMAL,TEXCOORD_*}" >/dev/null 2>&1); done
"$P" -I "$T/kabin_paket.py" "$W/$k" "$T/../assets/kabin/$a.js" $a "$K/$k" 2>&1 | tail -1; done
