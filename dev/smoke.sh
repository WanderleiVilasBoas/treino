#!/bin/bash
# roda o teste rápido com o Supabase simulado; sai 1 se falhar
cd /home/claude
pkill -f sbm/mock.py; pkill -f "http.server 8765"; sleep .3
python3 sbm/mock.py >/tmp/mock.log 2>&1 & M=$!
(cd imp/srv && python3 -m http.server 8765 >/tmp/srv.log 2>&1) & S=$!
sleep 1; node ${T:-imp/smoke.js}; R=$?; kill $M $S 2>/dev/null; exit $R
