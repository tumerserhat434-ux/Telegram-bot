# bash yap.sh <foto klasörü> <çıktı> <python>: beş tırı kurar, olcu.json ve oyun paketlerini yazar
T=$(cd "$(dirname "$0")"; pwd); mkdir -p "$2"; for a in emektar bozkir ayi kuzey kral; do "$3" "$T/tirlar.py" "$1" "$2" $a & done; wait; "$3" "$T/paket.py" "$1" "$2" "$T/olcu.json" "$T/../../assets/tir"
