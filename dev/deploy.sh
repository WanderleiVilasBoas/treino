#!/bin/bash
# monta os dois apps, carimba a versão e publica no GitHub Pages
set -e
BID=$(TZ=America/Sao_Paulo date +%Y%m%d%H%M); LBL=$(TZ=America/Sao_Paulo date +%d/%m\ %Hh%M)
cd /home/claude && python3 al/mk_aluno.py >/dev/null && python3 sa/mk.py >/dev/null
# trava a publicação se algo estiver quebrado
python3 chk_syntax.py sa/gerador-treino-independente.html /mnt/user-data/outputs/app-aluno.html || { echo "PUBLICAÇÃO CANCELADA: erro de sintaxe"; exit 1; }
cp sa/gerador-treino-independente.html imp/srv/admin.html && cp /mnt/user-data/outputs/app-aluno.html imp/srv/app-aluno.html
./smoke.sh || { echo "PUBLICAÇÃO CANCELADA: o teste dos apps falhou"; exit 1; }
cp sa/gerador-treino-independente.html /mnt/user-data/outputs/treinador.html
sed -i "s|__BUILDLBL__|$LBL|g; s|__BUILD__|$BID|g" /mnt/user-data/outputs/treinador.html /mnt/user-data/outputs/app-aluno.html
cd treino && git pull -q
cp /mnt/user-data/outputs/treinador.html treinador.html && cp /mnt/user-data/outputs/app-aluno.html index.html
echo "{\"t\":\"$BID\"}" > versao.json
# cópia dos fontes e ferramentas, para não depender deste ambiente
mkdir -p dev && cp /home/claude/al/app-aluno.src.html /home/claude/al/mk_aluno.py /home/claude/al/logo.b64 /home/claude/al/logo-t.b64 /home/claude/al/logo-transparente.png /mnt/user-data/outputs/gerador-treino.html /home/claude/sa/mk.py /mnt/user-data/outputs/logo-colorido.jpg /mnt/user-data/outputs/timbrado.jpg /mnt/user-data/outputs/supabase-config.sql /home/claude/deploy.sh /home/claude/smoke.sh /home/claude/chk_syntax.py /home/claude/sbm/mock.py dev/ && cp /home/claude/imp/smoke.js dev/smoke.js && cp /home/claude/BASE.md dev/BASE.md
git add -A && git commit -qm "${1:-Atualização dos apps}

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_0173gzh9u2hvZ2B3C7oc7ckN" && git push -q && git log --oneline -1
echo "versão $LBL ($BID)"
