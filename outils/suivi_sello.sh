#!/bin/bash
# Compte les VRAIES demandes Sello (sans les tests). Usage : suivi_sello.sh
K=/root/travail/fidelite/.leads_key
[ -s "$K" ] || { echo "ERREUR : clé des demandes absente ($K)"; exit 2; }
curl -s --max-time 30 "https://sello-fidelidad.vercel.app/api/solicitud?key=$(cat $K)" | python3 -c "
import json,sys
d=json.load(sys.stdin); s=d.get('solicitudes',[])
test=lambda x:any(w in (x.get('negocio','')+x.get('nombre','')).lower() for w in ('prueba','test','volnix'))
vraies=[x for x in s if not test(x)]
print('demandes total',len(s),'| vraies',len(vraies))
for x in vraies[:10]: print(' -',x['fecha'][:16],x.get('tipo'),x.get('ciudad'),x.get('motivo'),'|',x.get('negocio'),'|',x.get('contacto'))
"
