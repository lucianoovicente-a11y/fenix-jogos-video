#!/bin/bash
# Gera o video diario Jogos de hoje (Fenix Play TV).
# Catalogo = proxy publico do painel (mesmo catalogo do painel). Canais = Veja+Bolavip+Lance, so onde 2+ fontes concordam.
set -e; cd "$(dirname "$0")"
D="${1:-$(TZ=America/Sao_Paulo date +%F)}"; OUT="${2:-$PWD/jogos-de-hoje.mp4}"
curl -fsS -m 40 -A "Mozilla/5.0" "https://streamflow.totalmente.online/api/espn_scoreboard_proxy.php" -o cat.json
python3 -c "import json;c=json.load(open('cat.json'));assert c.get('success') and c.get('date')=='$D',('catalogo nao e de $D',c.get('date'));print('catalogo',c['total'],'jogos')"
curl -fsS -m 40 -A "Mozilla/5.0" "https://streamflow.totalmente.online/central_jogos2/fzstore/Img/684c539768afa.jpg" -o assets/fundo.jpg
python3 -c "from PIL import Image;Image.open('assets/fundo.jpg').verify()"
[ -f assets/musica_original.mp3 ] || { python3 gerar_musica.py /tmp/musica.wav && ffmpeg -y -v error -i /tmp/musica.wav -b:a 128k assets/musica_original.mp3; }
export PROXY_JSON=cat.json
python3 canais_multi.py "$D" cat.json canais.json || echo '{}' > canais.json
export CANAIS_JSON=canais.json
if [ "$(python3 -c "import json;print(len(json.load(open('canais.json'))))")" = "0" ]; then sed -i 's/ - CANAIS: VEJA, BOLAVIP E LANCE (PODEM VARIAR)//' render_video.py; fi
rm -rf frames; python3 render_video.py --date "$D"
python3 asm4.py "$OUT"
ffprobe -v error -show_entries format=duration,size -of default=nw=1 "$OUT"
