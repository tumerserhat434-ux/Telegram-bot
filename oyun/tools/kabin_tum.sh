# bash kabin_tum.sh <geçici klasör> <python> <gltf-transform klasörü> [stil...]: tır kabinlerini kurar, pişirir, assets/kabin/ altına paketler
T=$(cd "$(dirname "$0")"; pwd); W=$1; P=$2; N=$3; shift 3; mkdir -p "$T/../assets/kabin"
for k in "${@:-emektar bozkir ayi kuzey kral}"; do for k in $k; do mkdir -p "$W/$k"; "$P" "$T/kabin.py" "$W/$k" 2048 170 $k > "$W/$k/log.txt" 2>&1
(cd "$N"; npx gltf-transform quantize "$W/$k/kabin.glb" "$W/$k/kabin.q.glb" --quantize-texcoord 14 --pattern "{NORMAL,TEXCOORD_*}" >/dev/null 2>&1)
"$P" "$T/kabin_paket.py" "$W/$k" "$T/../assets/kabin/$k.js" $k > "$W/$k/paket.txt" 2>&1; echo $k tamam; done; done
