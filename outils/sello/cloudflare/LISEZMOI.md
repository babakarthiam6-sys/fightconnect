# Copie de Sello pour Cloudflare (prête, pas encore en ligne)
Le site Vercel reste en ligne et n'est jamais modifié par ces scripts.
1. `cloudflare.py --fecha "…" --base ID_D1` fabrique la copie à partir de `sites/sello` (textes de confidentialité adaptés, statistiques Vercel retirées, page 404, formulaire + base privée).
2. `essai.sh` la fait tourner sur la machine (wrangler 4.172.1) et lance `prueba.mjs` : 72 vérifications, 72 bonnes le 24/12/2026.
Le jour du déménagement (compte Cloudflare gratuit de Mbaye + clé dans le formulaire sécurisé) :
- `wrangler d1 create sello-solicitudes --jurisdiction=eu` → noter l'ID ; `wrangler d1 execute sello-solicitudes --remote --file=schema.sql`
- refaire la copie avec `--base ID` ; `wrangler pages project create sello-fidelidad --production-branch main` ; `wrangler pages secret put LEADS_KEY` ; `wrangler pages deploy`
- activer Web Analytics dans le projet ; lancer `node prueba.mjs https://…pages.dev CLÉ` contre le vrai site (il laisse 2 demandes de test à effacer)
- `indexnow.py` avec la nouvelle adresse ; ensuite seulement, faire suivre l'ancienne adresse vers la nouvelle.
Données : recopier les demandes gardées chez Vercel (GET /api/solicitud?key=…) avant de couper quoi que ce soit.
