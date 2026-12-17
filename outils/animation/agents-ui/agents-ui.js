/* agents-ui.js — petites briques d'interface pour montrer ce que font des agents IA (sans dépendance, sans compilation).
   Éléments : <agent-tree>, <tool-call>, <agent-trace>, <agent-handoff>, <agent-approval>.
   Les données passent en JSON dans l'attribut data='…' (ou via la propriété .data). Thème clair/sombre automatique. */
(() => {
  const css = `
  :host{--fond:#fff;--texte:#16181d;--doux:#6b7280;--bord:#e5e7eb;--ok:#16a34a;--att:#d97706;--err:#dc2626;--cours:#2563eb;--carte:#f8fafc;
    font:14px/1.45 system-ui,-apple-system,Segoe UI,Inter,sans-serif;color:var(--texte);display:block}
  @media (prefers-color-scheme:dark){:host{--fond:#0f1115;--texte:#e8eaf0;--doux:#9aa3b2;--bord:#272b35;--carte:#161a22}}
  .carte{background:var(--carte);border:1px solid var(--bord);border-radius:14px;padding:12px 14px}
  .ligne{display:flex;align-items:center;gap:8px}
  .pastille{width:9px;height:9px;border-radius:50%;flex:none}
  .ok{background:var(--ok)}.att{background:var(--att)}.err{background:var(--err)}.cours{background:var(--cours);animation:pulse 1.2s infinite}
  @keyframes pulse{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.35;transform:scale(.7)}}
  @keyframes entree{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
  .anime{animation:entree .35s ease both}
  .doux{color:var(--doux)} .petit{font-size:12px}
  .avatar{width:26px;height:26px;border-radius:8px;display:grid;place-items:center;background:var(--bord);font-size:15px;flex:none}
  button{font:inherit;border-radius:10px;border:1px solid var(--bord);padding:8px 14px;background:var(--fond);color:var(--texte);cursor:pointer}
  button.oui{background:var(--ok);color:#fff;border-color:transparent} button.non{color:var(--err)}
  pre{margin:8px 0 0;white-space:pre-wrap;word-break:break-word;font:12px/1.4 ui-monospace,Menlo,monospace;background:var(--fond);border:1px solid var(--bord);border-radius:10px;padding:8px}
  ul{list-style:none;margin:0;padding:0} li{margin:6px 0}
  .branche{margin-left:13px;padding-left:16px;border-left:2px solid var(--bord)}
  .fil li{display:grid;grid-template-columns:58px 1fr;gap:10px}
  .fleche{font-size:18px;color:var(--doux)}`;
  const etatClasse = e => ({fait:'ok',ok:'ok',reussi:'ok',attente:'att',attend:'att',bloque:'err',erreur:'err',cours:'cours',en_cours:'cours'})[e] || 'att';
  const etatTexte = e => ({fait:'fait',ok:'fait',reussi:'réussi',attente:'en attente',attend:'en attente',bloque:'bloqué',erreur:'erreur',cours:'au travail',en_cours:'au travail'})[e] || e || '';
  const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[c]);
  class Base extends HTMLElement {
    constructor(){ super(); this.attachShadow({mode:'open'}); }
    static get observedAttributes(){ return ['data']; }
    attributeChangedCallback(){ this.rendre(); }
    connectedCallback(){ this.rendre(); }
    set data(v){ this._d = v; this.rendre(); }
    get data(){ if (this._d) return this._d; try { return JSON.parse(this.getAttribute('data') || '{}'); } catch { return {}; } }
    rendre(){ this.shadowRoot.innerHTML = `<style>${css}</style>` + this.html(this.data); this.apres?.(); }
  }
  // Arbre des agents : {nom, role, emoji, etat, enfants:[…]}
  customElements.define('agent-tree', class extends Base {
    html(d){ const noeud = (n, i=0) => `<li class="anime" style="animation-delay:${i*60}ms"><div class="ligne"><span class="avatar">${esc(n.emoji||'🤖')}</span>
      <div><b>${esc(n.nom)}</b> <span class="doux petit">${esc(n.role||'')}</span></div><span style="flex:1"></span>
      <span class="pastille ${etatClasse(n.etat)}"></span><span class="petit doux">${esc(etatTexte(n.etat))}</span></div>
      ${n.enfants?.length ? `<ul class="branche">${n.enfants.map((c,j)=>noeud(c,i+j+1)).join('')}</ul>` : ''}</li>`;
      return `<div class="carte"><ul>${noeud(d)}</ul></div>`; }
  });
  // Appel d'outil : {outil, agent, etat, entree, sortie, duree}
  customElements.define('tool-call', class extends Base {
    html(d){ return `<div class="carte anime"><div class="ligne"><span class="avatar">🛠️</span><b>${esc(d.outil)}</b>
      <span class="doux petit">par ${esc(d.agent||'agent')}</span><span style="flex:1"></span><span class="pastille ${etatClasse(d.etat)}"></span>
      <span class="petit doux">${esc(etatTexte(d.etat))}${d.duree?` · ${esc(d.duree)}`:''}</span></div>
      ${d.entree?`<pre>➡️ ${esc(typeof d.entree==='string'?d.entree:JSON.stringify(d.entree,null,1))}</pre>`:''}
      ${d.sortie?`<pre>✅ ${esc(typeof d.sortie==='string'?d.sortie:JSON.stringify(d.sortie,null,1))}</pre>`:''}</div>`; }
  });
  // Fil d'actions : {etapes:[{heure, agent, texte, etat}]} — les étapes apparaissent une par une
  customElements.define('agent-trace', class extends Base {
    html(d){ return `<div class="carte"><ul class="fil">${(d.etapes||[]).map((e,i)=>`<li class="anime" style="animation-delay:${i*180}ms">
      <span class="doux petit">${esc(e.heure||'')}</span><div class="ligne"><span class="pastille ${etatClasse(e.etat)}"></span>
      <div><b>${esc(e.agent||'')}</b> ${esc(e.texte)}</div></div></li>`).join('')}</ul></div>`; }
  });
  // Passage de relais : {de, vers, raison}
  customElements.define('agent-handoff', class extends Base {
    html(d){ return `<div class="carte anime ligne"><span class="avatar">${esc(d.emojiDe||'🤖')}</span><b>${esc(d.de)}</b>
      <span class="fleche">→</span><span class="avatar">${esc(d.emojiVers||'🤖')}</span><b>${esc(d.vers)}</b>
      <span class="doux petit" style="margin-left:6px">${esc(d.raison||'')}</span></div>`; }
  });
  // Demande d'accord : {agent, action, details} — émet l'évènement « decision » {detail:{oui:true|false}}
  customElements.define('agent-approval', class extends Base {
    html(d){ const fait = this._decision; return `<div class="carte anime"><div class="ligne"><span class="avatar">✋</span>
      <div><b>${esc(d.agent||'Un agent')}</b> demande ton accord</div></div>
      <p style="margin:8px 0"><b>${esc(d.action)}</b><br><span class="doux">${esc(d.details||'')}</span></p>
      ${fait===undefined?`<div class="ligne"><button class="oui">Oui, vas-y</button><button class="non">Non</button></div>`
        :`<div class="ligne"><span class="pastille ${fait?'ok':'err'}"></span>${fait?'Accepté':'Refusé'}</div>`}</div>`; }
    apres(){ const r = this.shadowRoot; r.querySelector('.oui')?.addEventListener('click',()=>this.decider(true)); r.querySelector('.non')?.addEventListener('click',()=>this.decider(false)); }
    decider(oui){ this._decision = oui; this.rendre(); this.dispatchEvent(new CustomEvent('decision',{detail:{oui},bubbles:true})); }
  });
})();
