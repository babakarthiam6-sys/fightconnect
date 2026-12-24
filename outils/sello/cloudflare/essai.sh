#!/bin/bash
# Essai de la copie sur ma machine : base locale + serveur local + tests
cd /root/travail/cf_test/site && export WRANGLER_SEND_METRICS=false CI=1 NO_COLOR=1
W=/root/travail/cf_test/node_modules/.bin/wrangler
$W d1 execute sello-solicitudes --local --file=schema.sql > ../d1.log 2>&1 || { tail -20 ../d1.log; exit 1; }
echo "LEADS_KEY=clave-de-prueba" > .dev.vars
($W pages dev --d1 DB=$(grep -oP "database_id = \"\K[^\"]+" wrangler.toml) --port 8788 --ip 127.0.0.1  > ../dev.log 2>&1 & echo $! > ../dev.pid)
for i in $(seq 1 40); do curl -s -o /dev/null http://127.0.0.1:8788/ && break; sleep 1; done
node ../prueba.mjs http://127.0.0.1:8788 clave-de-prueba > ../prueba.log 2>&1; echo "code $?" >> ../prueba.log
kill $(cat ../dev.pid) 2>/dev/null; pkill -f "workerd serve" 2>/dev/null; true
