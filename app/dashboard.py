# app/dashboard.py
DASHBOARD_HTML = """
<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>StockSense — Dashboard</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
           background: #f0f2f5; color: #1a1a2e; min-height: 100vh; }
    header { background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
             color: white; padding: 1.2rem 2rem;
             display: flex; align-items: center; justify-content: space-between;
             box-shadow: 0 2px 10px rgba(0,0,0,0.3); }
    .logo { font-size: 1.5rem; font-weight: 700; }
    .logo span { color: #4cc9f0; }
    .header-right { font-size: 0.8rem; color: #adb5bd; }
    #last-update { color: #4cc9f0; }
    main { padding: 1.5rem 2rem; max-width: 1200px; margin: 0 auto; }

    /* KPI */
    .kpi-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
                gap: 1rem; margin-bottom: 1.5rem; }
    .kpi { background: white; border-radius: 12px; padding: 1.2rem 1.5rem;
           box-shadow: 0 1px 4px rgba(0,0,0,0.08); border-left: 4px solid #e9ecef; }
    .kpi.critical { border-left-color: #e63946; }
    .kpi.warning  { border-left-color: #f4a261; }
    .kpi.info     { border-left-color: #4cc9f0; }
    .kpi.ok       { border-left-color: #2a9d8f; }
    .kpi.drop     { border-left-color: #7B68EE; }
    .kpi-label { font-size: 0.75rem; color: #6c757d; text-transform: uppercase;
                 letter-spacing: 0.05em; margin-bottom: 0.4rem; }
    .kpi-value { font-size: 2rem; font-weight: 700; line-height: 1; }
    .kpi-sub   { font-size: 0.75rem; color: #6c757d; margin-top: 0.3rem; }

    /* Cards */
    .grid-2 { display: grid; grid-template-columns: 1fr 1fr;
               gap: 1.5rem; margin-bottom: 1.5rem; }
    @media (max-width: 768px) { .grid-2 { grid-template-columns: 1fr; } }
    .card { background: white; border-radius: 12px;
            box-shadow: 0 1px 4px rgba(0,0,0,0.08); overflow: hidden;
            margin-bottom: 1.5rem; }
    .card-header { padding: 1rem 1.5rem; border-bottom: 1px solid #f0f2f5;
                   font-weight: 600; font-size: 0.9rem;
                   display: flex; align-items: center; justify-content: space-between; }
    .card-body { padding: 1rem 1.5rem; }

    /* Alertes */
    .alerte { padding: 1rem; border-radius: 8px; margin-bottom: 0.75rem; border: 1px solid; }
    .alerte.critical { background: #fff5f5; border-color: #ffc9c9; }
    .alerte.warning  { background: #fffbf0; border-color: #ffe066; }
    .alerte-header { display: flex; align-items: center;
                     justify-content: space-between; margin-bottom: 0.4rem; }
    .alerte-produit { font-weight: 600; font-size: 0.9rem; }
    .badge { font-size: 0.7rem; padding: 2px 8px; border-radius: 20px;
             font-weight: 600; text-transform: uppercase; }
    .badge.critical { background: #e63946; color: white; }
    .badge.warning  { background: #f4a261; color: white; }
    .alerte-message { font-size: 0.82rem; color: #495057; line-height: 1.4; }
    .alerte-meta    { font-size: 0.75rem; color: #adb5bd; margin-top: 0.4rem; }
    .risk-bar-wrap  { background: #e9ecef; border-radius: 4px; height: 6px; margin-top: 0.5rem; }
    .risk-bar       { height: 6px; border-radius: 4px; transition: width 0.5s; }

    /* Signaux */
    .signal-row { display: flex; align-items: center; gap: 0.75rem;
                  padding: 0.75rem 0; border-bottom: 1px solid #f0f2f5; }
    .signal-row:last-child { border-bottom: none; }
    .signal-produit { font-weight: 500; font-size: 0.9rem; flex: 1; min-width: 0;
                      white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .signal-tendance { font-size: 0.75rem; padding: 2px 8px;
                       border-radius: 20px; font-weight: 500; white-space: nowrap; }
    .tendance-montante    { background: #d3f9d8; color: #1a7f3c; }
    .tendance-stable      { background: #e9ecef; color: #495057; }
    .tendance-descendante { background: #ffe3e3; color: #c92a2a; }
    .signal-score { font-size: 0.85rem; font-weight: 600; width: 40px; text-align: right; }
    .btn-suppr { background: none; border: none; cursor: pointer;
                 color: #dee2e6; font-size: 0.95rem; padding: 2px 4px;
                 border-radius: 4px; transition: color 0.15s; }
    .btn-suppr:hover { color: #e63946; background: #fff0f0; }
    .btn-avis { background: none; border: 1px solid #dee2e6; cursor: pointer;
                color: #6c757d; font-size: 0.75rem; padding: 3px 8px;
                border-radius: 6px; transition: all 0.15s; white-space: nowrap; }
    .btn-avis:hover { background: #e6f1fb; border-color: #4cc9f0; color: #0c447c; }

    /* Panneau avis */
    .avis-panel { display: none; background: #f8f9fa; border-top: 1px solid #f0f2f5; }
    .avis-panel.open { display: block; padding: 1rem 1.5rem; max-height: 400px; overflow-y: auto; }
    .avis-panel-titre { font-size: 0.8rem; font-weight: 600; color: #6c757d;
                        text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 0.75rem; }
    .avis-item { background: white; border-radius: 8px; padding: 0.75rem 1rem;
                 margin-bottom: 0.5rem; border: 1px solid #e9ecef; }
    .avis-item-header { display: flex; align-items: center; gap: 0.5rem;
                        margin-bottom: 0.4rem; flex-wrap: wrap; }
    .avis-source { font-size: 0.7rem; padding: 2px 7px; border-radius: 10px;
                   font-weight: 600; text-transform: uppercase;
                   background: #e9ecef; color: #495057; }
    .avis-source.simule { background: #fff3cd; color: #856404; }
    .avis-score-pos { font-size: 0.75rem; color: #2a9d8f; font-weight: 600; }
    .avis-score-neg { font-size: 0.75rem; color: #e63946; font-weight: 600; }
    .avis-score-neu { font-size: 0.75rem; color: #6c757d; font-weight: 600; }
    .avis-date  { font-size: 0.7rem; color: #adb5bd; margin-left: auto; }
    .avis-texte { font-size: 0.82rem; color: #495057; line-height: 1.5; }
    .avis-warning { font-size: 0.75rem; color: #856404; background: #fff3cd;
                    border: 1px solid #ffc107; border-radius: 6px;
                    padding: 4px 10px; margin-top: 0.4rem; display: inline-block; }

    /* ── TOP 10 ─────────────────────────────────────────── */
    .drop-row {
      display: flex; align-items: center; gap: 0.75rem;
      padding: 0.8rem 0; border-bottom: 1px solid #f0f2f5;
    }
    .drop-row:last-child { border-bottom: none; }
    .drop-rang {
      width: 28px; height: 28px; border-radius: 50%;
      display: flex; align-items: center; justify-content: center;
      font-size: 0.8rem; font-weight: 700; flex-shrink: 0;
    }
    .rang-1 { background: #FFD700; color: #7A6000; }
    .rang-2 { background: #C0C0C0; color: #505050; }
    .rang-3 { background: #CD7F32; color: white; }
    .rang-n { background: #e9ecef; color: #6c757d; }
    .drop-produit { font-weight: 500; font-size: 0.9rem; flex: 1; min-width: 0;
                    white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

    /* Bouton intérêt */
    .btn-interet {
      font-size: 0.75rem; padding: 5px 10px; border-radius: 6px;
      cursor: pointer; font-weight: 600; white-space: nowrap;
      transition: all 0.15s; flex-shrink: 0; border: 1px solid;
    }
    .btn-interet.non-signale {
      background: white; color: #7B68EE; border-color: #7B68EE;
    }
    .btn-interet.non-signale:hover { background: #EEEDFE; }
    .btn-interet.signale {
      background: #EEEDFE; color: #3C3489; border-color: #7B68EE;
    }
    .interet-count {
      font-size: 0.75rem; color: #6c757d; white-space: nowrap; flex-shrink: 0;
    }
    .interet-count.chaud { color: #e63946; font-weight: 600; }

    /* Notification négociation */
    .negociation-banner {
      background: linear-gradient(135deg, #1a1a2e, #16213e);
      border: 1px solid #7B68EE; border-radius: 8px;
      padding: 0.75rem 1rem; margin-bottom: 1rem;
      font-size: 0.82rem; color: #CADCFC;
      display: none;
    }
    .negociation-banner.visible { display: block; }
    .negociation-banner strong { color: #7B68EE; }

    /* Historique commandes */
    .commande-item { display: flex; align-items: center; gap: 0.75rem;
                     padding: 0.6rem 0; border-bottom: 1px solid #f0f2f5; font-size: 0.82rem; }
    .commande-item:last-child { border-bottom: none; }
    .statut-badge { font-size: 0.7rem; padding: 2px 8px; border-radius: 10px; font-weight: 600; }
    .statut-en_negociation { background: #fff3cd; color: #856404; }
    .statut-confirmee      { background: #d3f9d8; color: #1a7f3c; }

    /* Stats drop */
    .drop-stats { display: grid; grid-template-columns: repeat(3, 1fr); gap: 0.75rem; margin-bottom: 1rem; }
    .drop-stat { background: #f8f9fa; border-radius: 8px; padding: 0.75rem; text-align: center; border: 1px solid #e9ecef; }
    .drop-stat-val { font-size: 1.4rem; font-weight: 700; color: #7B68EE; }
    .drop-stat-lbl { font-size: 0.7rem; color: #6c757d; margin-top: 2px; }

    /* Sources */
    .source-row { display: flex; flex-direction: column; gap: 0.3rem;
                  padding: 0.6rem 0; border-bottom: 1px solid #f0f2f5; }
    .source-row:last-child { border-bottom: none; }
    .source-bar-wrap { background: #e9ecef; border-radius: 4px; height: 6px; width: 100%; }
    .source-bar { height: 6px; border-radius: 4px; background: #4cc9f0; }

    /* Formulaire */
    .form-ajout { display: flex; gap: 0.75rem; align-items: center; flex-wrap: wrap; }
    .form-ajout input { flex: 1; min-width: 200px; padding: 9px 14px;
                        border: 1.5px solid #dee2e6; border-radius: 8px;
                        font-size: 0.9rem; outline: none; transition: border-color 0.15s; }
    .form-ajout input:focus { border-color: #4cc9f0; }
    .btn-ajouter { background: #4cc9f0; color: white; border: none;
                   padding: 9px 18px; border-radius: 8px; cursor: pointer;
                   font-size: 0.9rem; font-weight: 600; white-space: nowrap; }
    .btn-ajouter:hover { background: #3ab7de; }
    .btn-ajouter:disabled { background: #adb5bd; cursor: not-allowed; }
    .form-message { font-size: 0.82rem; margin-top: 0.6rem; padding: 6px 12px;
                    border-radius: 6px; display: none; }
    .form-message.ok  { background: #d3f9d8; color: #1a7f3c; display: block; }
    .form-message.err { background: #ffe3e3; color: #c92a2a; display: block; }

    /* Status bar */
    .status-bar { background: white; border-radius: 12px; padding: 0.75rem 1.5rem;
                  margin-bottom: 1.5rem; box-shadow: 0 1px 4px rgba(0,0,0,0.08);
                  display: flex; align-items: center; gap: 1.5rem;
                  font-size: 0.8rem; color: #6c757d; flex-wrap: wrap; }
    @keyframes pulse { 0%,100%{opacity:1} 50%{opacity:0.6} }
    .pulse { animation: pulse 2s infinite; }
    .status-dot { width: 8px; height: 8px; border-radius: 50%; background: #2a9d8f;
                  display: inline-block; margin-right: 6px; animation: pulse 2s infinite; }
    .btn-demo { background: #e9ecef; color: #495057; border: none;
                padding: 6px 14px; border-radius: 8px; cursor: pointer;
                font-size: 0.8rem; font-weight: 600; }
    .btn-demo:hover { background: #dee2e6; }
    .empty { text-align: center; padding: 2rem; color: #adb5bd; font-size: 0.9rem; }
    .sources-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px,1fr)); gap: 0.5rem; }

    /* Modal suppression */
    .modal-overlay { display: none; position: fixed; inset: 0;
                     background: rgba(0,0,0,0.4); z-index: 100;
                     align-items: center; justify-content: center; }
    .modal-overlay.visible { display: flex; }
    .modal { background: white; border-radius: 12px; padding: 2rem;
             max-width: 380px; width: 90%; box-shadow: 0 8px 32px rgba(0,0,0,0.2); }
    .modal h3 { font-size: 1rem; margin-bottom: 0.75rem; }
    .modal p  { font-size: 0.85rem; color: #6c757d; margin-bottom: 1rem; line-height: 1.5; }
    .modal-btns { display: flex; gap: 0.75rem; justify-content: flex-end; }
    .btn-annuler   { background: #e9ecef; color: #495057; border: none;
                     padding: 8px 16px; border-radius: 8px; cursor: pointer; font-size: 0.9rem; }
    .btn-suppr-modal { background: #e63946; color: white; border: none;
                       padding: 8px 16px; border-radius: 8px; cursor: pointer;
                       font-size: 0.9rem; font-weight: 600; }
  </style>
</head>
<body>

<!-- Modal suppression -->
<div class="modal-overlay" id="modal-suppr">
  <div class="modal">
    <h3>🗑️ Supprimer ce produit ?</h3>
    <p>Tu vas supprimer <strong id="suppr-nom"></strong> et toutes ses données. Action irréversible.</p>
    <div class="modal-btns">
      <button class="btn-annuler" onclick="fermerModalSuppr()">Annuler</button>
      <button class="btn-suppr-modal" onclick="confirmerSuppression()">Supprimer</button>
    </div>
  </div>
</div>

<header>
  <div class="logo">Stock<span>Sense</span></div>
  <div class="header-right">
    Mise à jour auto toutes les 10s &nbsp;|&nbsp;
    Dernière : <span id="last-update">—</span>
  </div>
</header>

<main>

  <div class="status-bar">
    <span><span class="status-dot"></span>Pipeline actif</span>
    <span id="status-avis">Chargement...</span>
    <button class="btn-demo" onclick="ajouterAvisDemo()">+ Simuler des avis (démo)</button>
  </div>

  <div class="kpi-grid">
    <div class="kpi critical">
      <div class="kpi-label">Alertes Critiques</div>
      <div class="kpi-value" id="kpi-critical">—</div>
      <div class="kpi-sub">Réapprovisionnement urgent</div>
    </div>
    <div class="kpi warning">
      <div class="kpi-label">Alertes Warning</div>
      <div class="kpi-value" id="kpi-warning">—</div>
      <div class="kpi-sub">À surveiller</div>
    </div>
    <div class="kpi info">
      <div class="kpi-label">Produits analysés</div>
      <div class="kpi-value" id="kpi-signaux">—</div>
      <div class="kpi-sub">Signaux calculés</div>
    </div>
    <div class="kpi ok">
      <div class="kpi-label">Avis collectés</div>
      <div class="kpi-value" id="kpi-avis">—</div>
      <div class="kpi-sub">Total en base</div>
    </div>
    <div class="kpi drop">
      <div class="kpi-label">Intérêts signalés</div>
      <div class="kpi-value" id="kpi-interets">—</div>
      <div class="kpi-sub">Produits tendance</div>
    </div>
  </div>

  <div class="grid-2">
    <div class="card">
      <div class="card-header">🔔 Alertes stock actives</div>
      <div class="card-body" id="alertes-container">
        <div class="empty">Chargement...</div>
      </div>
    </div>
    <div class="card">
      <div class="card-header">📦 Signaux par produit — Mon catalogue</div>
      <div class="card-body" id="signaux-container">
        <div class="empty">Chargement...</div>
      </div>
      <div class="avis-panel" id="avis-panel">
        <div class="avis-panel-titre" id="avis-panel-titre">Avis sources</div>
        <div id="avis-panel-contenu"></div>
      </div>
    </div>
  </div>

  <!-- ── TOP 10 TENDANCES MARCHÉ ───────────────────────── -->
  <div class="card">
    <div class="card-header">
      <span>🔥 Top 10 — Produits tendance hors catalogue</span>
      <span style="font-size:0.75rem;color:#6c757d;font-weight:400">Signal votre intérêt → StockSense négocie</span>
    </div>
    <div class="card-body">

      <!-- Bannière négociation -->
      <div class="negociation-banner" id="negociation-banner">
        🎯 <strong>Seuil atteint !</strong> Plusieurs commerces sont intéressés par ce produit.
        StockSense va contacter le fournisseur pour négocier un prix groupé.
        <span id="negociation-produit"></span>
      </div>

      <div id="top10-container">
        <div class="empty">Chargement...</div>
      </div>
    </div>
  </div>

  <!-- ── HISTORIQUE INTÉRÊTS / COMMANDES ──────────────── -->
  <div class="card">
    <div class="card-header">📋 Historique commandes drop</div>
    <div class="card-body">
      <div class="drop-stats">
        <div class="drop-stat"><div class="drop-stat-val" id="stat-total">0</div><div class="drop-stat-lbl">Commandes</div></div>
        <div class="drop-stat"><div class="drop-stat-val" id="stat-volume">0€</div><div class="drop-stat-lbl">Volume traité</div></div>
        <div class="drop-stat"><div class="drop-stat-val" id="stat-commission">0€</div><div class="drop-stat-lbl">Commissions StockSense</div></div>
      </div>
      <div id="commandes-container">
        <div class="empty">Aucune commande pour l'instant.</div>
      </div>
    </div>
  </div>

  <!-- Ajouter produit -->
  <div class="card">
    <div class="card-header">➕ Ajouter un produit à mon catalogue</div>
    <div class="card-body">
      <div class="form-ajout">
        <input type="text" id="input-produit"
               placeholder="Ex: Stanley Cup, Croissant beurre..."
               maxlength="100"
               onkeydown="if(event.key==='Enter') ajouterProduit()">
        <button class="btn-ajouter" id="btn-ajouter" onclick="ajouterProduit()">Ajouter</button>
      </div>
      <div class="form-message" id="form-message"></div>
    </div>
  </div>

  <!-- Sources -->
  <div class="card">
    <div class="card-header">🌐 Répartition par source</div>
    <div class="card-body" id="sources-container">
      <div class="empty">Chargement...</div>
    </div>
  </div>

</main>

<script>
  let produitASupprimer    = null;
  let produitPanneauOuvert = null;

  // ── Alertes ────────────────────────────────────────────────
  function afficherAlertes(alertes) {
    const el = document.getElementById('alertes-container');
    if (!alertes || alertes.length === 0) {
      el.innerHTML = '<div class="empty">✅ Aucune alerte active</div>'; return;
    }
    el.innerHTML = alertes.map(a => {
      const pct     = Math.round(a.score_risque * 100);
      const couleur = a.niveau === 'critical' ? '#e63946' : '#f4a261';
      return `<div class="alerte ${a.niveau}">
        <div class="alerte-header">
          <span class="alerte-produit ${a.niveau==='critical'?'pulse':''}">${a.produit}</span>
          <span class="badge ${a.niveau}">${a.niveau}</span>
        </div>
        <div class="alerte-message">${a.message}</div>
        <div class="risk-bar-wrap"><div class="risk-bar" style="width:${pct}%;background:${couleur}"></div></div>
        <div class="alerte-meta">Risque : ${pct}% · Sources : ${(a.sources_declencheurs||[]).join(', ')}</div>
      </div>`;
    }).join('');
  }

  // ── Signaux catalogue ──────────────────────────────────────
  function afficherSignaux(signaux) {
    const el = document.getElementById('signaux-container');
    if (!signaux || signaux.length === 0) {
      el.innerHTML = '<div class="empty">Aucun signal calculé</div>'; return;
    }
    el.innerHTML = signaux.map(s => {
      const pct     = Math.round(s.score_risque_rupture * 100);
      const couleur = pct >= 85 ? '#e63946' : pct >= 70 ? '#f4a261' : '#2a9d8f';
      return `<div class="signal-row">
        <div class="signal-produit" title="${s.produit}">${s.produit}</div>
        <span class="signal-tendance tendance-${s.tendance}">${s.tendance}</span>
        <div style="flex:1;background:#e9ecef;border-radius:4px;height:6px;min-width:40px">
          <div style="width:${pct}%;height:6px;border-radius:4px;background:${couleur};transition:width .5s"></div>
        </div>
        <div class="signal-score" style="color:${couleur}">${pct}%</div>
        <button class="btn-avis" onclick="toggleAvis(this)">👁 Avis</button>
        <button class="btn-suppr" onclick="ouvrirModalSuppr(this)">🗑️</button>
      </div>`;
    }).join('');
  }

  // ── Top 10 tendances hors catalogue ───────────────────────
  function afficherTop10(top10) {
    const el = document.getElementById('top10-container');
    if (!top10 || top10.length === 0) {
      el.innerHTML = '<div class="empty">Tous les produits tendance sont déjà dans votre catalogue !</div>';
      return;
    }

    // KPI intérêts
    const totalInterets = top10.reduce((s, i) => s + (i.nb_interets || 0), 0);
    document.getElementById('kpi-interets').textContent = totalInterets;

    el.innerHTML = top10.map(item => {
      const pct     = Math.round(item.score_risque_rupture * 100);
      const couleur = pct >= 85 ? '#e63946' : pct >= 70 ? '#f4a261' : '#2a9d8f';
      const rangCls = item.rang===1?'rang-1':item.rang===2?'rang-2':item.rang===3?'rang-3':'rang-n';
      const tendCls = `tendance-${item.tendance}`;
      const signale = item.interet_signale;
      const nbInt   = item.nb_interets || 0;
      const chaud   = nbInt >= 3;

      return `<div class="drop-row">
        <div class="drop-rang ${rangCls}">${item.rang}</div>
        <div class="drop-produit" title="${item.produit}">${item.produit}</div>
        <span class="signal-tendance ${tendCls}">${item.tendance}</span>
        <div style="width:80px;background:#e9ecef;border-radius:4px;height:6px;flex-shrink:0">
          <div style="width:${pct}%;height:6px;border-radius:4px;background:${couleur}"></div>
        </div>
        <div class="signal-score" style="color:${couleur};width:40px">${pct}%</div>
        <span class="interet-count ${chaud?'chaud':''}">
          ${nbInt > 0 ? `${nbInt} intérêt${nbInt>1?'s':''}${chaud?' 🔥':''}` : ''}
        </span>
        <button class="btn-interet ${signale?'signale':'non-signale'}"
                onclick="signalerInteret(this, this.dataset.produit)"
                data-produit="${item.produit.replace(/"/g, '&quot;')}">
          ${signale ? '✅ Intérêt signalé' : '🔔 Me tenir informé'}
        </button>
      </div>`;
    }).join('');
  }

  // ── Signaler intérêt ───────────────────────────────────────
  async function signalerInteret(btn, produit) {
    btn.disabled = true;
    try {
      const res  = await fetch('/api/signaler-interet', {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify({ produit })
      });
      const data = await res.json();

      if (res.ok) {
        // Met à jour le bouton
        if (data.action === 'signale') {
          btn.textContent = '✅ Intérêt signalé';
          btn.className   = 'btn-interet signale';
          // Affiche la bannière si seuil atteint
          if (data.negociation) {
            const banner = document.getElementById('negociation-banner');
            document.getElementById('negociation-produit').textContent =
              ` → ${produit}`;
            banner.classList.add('visible');
            setTimeout(() => banner.classList.remove('visible'), 8000);
          }
        } else {
          btn.textContent = '🔔 Me tenir informé';
          btn.className   = 'btn-interet non-signale';
        }
        // Rafraîchit le top10 pour mettre à jour les compteurs
        const top10 = await fetch('/api/top10').then(r => r.json());
        afficherTop10(top10);
      }
    } catch(e) { console.error(e); }
    btn.disabled = false;
  }

  // ── Historique commandes ───────────────────────────────────
  function afficherCommandes(data) {
    const stats = data.stats || {};
    document.getElementById('stat-total').textContent      = stats.total_commandes || 0;
    document.getElementById('stat-volume').textContent     = (stats.total_volume||0).toFixed(2) + '€';
    document.getElementById('stat-commission').textContent = (stats.total_commission||0).toFixed(2) + '€';

    const el        = document.getElementById('commandes-container');
    const commandes = data.commandes || [];
    if (commandes.length === 0) {
      el.innerHTML = `<div class="empty">Aucune commande pour l'instant.</div>`;
      return;
    }
    el.innerHTML = commandes.map(c => {
      const date = c.cree_le ? new Date(c.cree_le).toLocaleString('fr-FR') : '';
      return `<div class="commande-item">
        <span class="statut-badge statut-${c.statut}">${c.statut.replace('_',' ')}</span>
        <span style="flex:1;font-weight:500">${c.produit}</span>
        <span style="color:#7B68EE;font-weight:600">+${c.commission_eur}€</span>
        <span style="color:#adb5bd;font-size:0.75rem">${date}</span>
      </div>`;
    }).join('');
  }

  // ── Panneau avis ───────────────────────────────────────────
  async function toggleAvis(btn) {
    const row     = btn.closest('.signal-row');
    const produit = row.querySelector('.signal-produit').textContent.trim();
    const panel   = document.getElementById('avis-panel');
    if (produitPanneauOuvert === produit && panel.classList.contains('open')) {
      panel.classList.remove('open'); produitPanneauOuvert=null; btn.textContent='👁 Avis'; return;
    }
    produitPanneauOuvert = produit;
    panel.classList.add('open');
    btn.textContent = '⏳';
    document.querySelectorAll('.btn-avis').forEach(b => { if(b!==btn) b.textContent='👁 Avis'; });
    document.getElementById('avis-panel-titre').textContent = `10 derniers avis — ${produit}`;
    document.getElementById('avis-panel-contenu').innerHTML = '<div class="empty">Chargement...</div>';
    try {
      const avis = await fetch(`/api/avis-produit/${encodeURIComponent(produit)}`).then(r=>r.json());
      btn.textContent = '👁 Avis';
      if (!avis||avis.length===0) { document.getElementById('avis-panel-contenu').innerHTML='<div class="empty">Aucun avis.</div>'; return; }
      const mots = ['retard','cassé','nul','horrible','jamais','déçu','pire','encore'];
      document.getElementById('avis-panel-contenu').innerHTML = avis.map(a => {
        const sc   = a.score_sentiment;
        const cls  = sc>0.2?'avis-score-pos':sc<-0.2?'avis-score-neg':'avis-score-neu';
        const icon = sc>0.2?'😊':sc<-0.2?'😠':'😐';
        const date = a.collecte_le?new Date(a.collecte_le).toLocaleString('fr-FR'):'';
        const sarc = sc>0.3&&mots.some(m=>(a.texte||'').toLowerCase().includes(m));
        return `<div class="avis-item">
          <div class="avis-item-header">
            <span class="avis-source ${a.est_simule?'simule':''}">${a.source}</span>
            <span class="${cls}">${icon} ${sc>0?'+':''}${sc.toFixed(2)}</span>
            <span class="avis-date">${date}</span>
          </div>
          <div class="avis-texte">${a.texte||'—'}</div>
          ${sarc?'<div class="avis-warning">⚠️ Possible sarcasme détecté</div>':''}
        </div>`;
      }).join('');
    } catch(e) { btn.textContent='👁 Avis'; document.getElementById('avis-panel-contenu').innerHTML='<div class="empty">Erreur.</div>'; }
  }

  // ── Sources ────────────────────────────────────────────────
  function afficherSources(sources) {
    const el = document.getElementById('sources-container');
    if (!sources||sources.length===0) { el.innerHTML='<div class="empty">Aucune donnée</div>'; return; }
    const sorted=[...sources].sort((a,b)=>b.count-a.count); const max=sorted[0].count;
    el.innerHTML=`<div class="sources-grid">${sorted.map(s=>{
      const pct=Math.round((s.count/max)*100);
      const sent=s.sentiment_moyen>=0?`<span style="color:#2a9d8f">+${s.sentiment_moyen.toFixed(2)}</span>`:`<span style="color:#e63946">${s.sentiment_moyen.toFixed(2)}</span>`;
      const tag=s._id.includes('simule')?'<span style="font-size:0.7rem;color:#adb5bd"> [simulé]</span>':'';
      return `<div class="source-row"><div style="display:flex;justify-content:space-between;font-size:0.85rem"><b>${s._id}</b>${tag}<span style="color:#6c757d">${s.count} avis · ${sent}</span></div><div class="source-bar-wrap"><div class="source-bar" style="width:${pct}%"></div></div></div>`;
    }).join('')}</div>`;
  }

  // ── Modals ─────────────────────────────────────────────────
  function ouvrirModalSuppr(btn) {
    const produit = btn.closest('.signal-row').querySelector('.signal-produit').textContent.trim();
    produitASupprimer = produit;
    document.getElementById('suppr-nom').textContent = produit;
    document.getElementById('modal-suppr').classList.add('visible');
  }
  function fermerModalSuppr() {
    produitASupprimer = null;
    document.getElementById('modal-suppr').classList.remove('visible');
  }
  async function confirmerSuppression() {
    if (!produitASupprimer) return;
    const produit = produitASupprimer; fermerModalSuppr();
    try {
      const res = await fetch('/api/supprimer-produit', {
        method:'DELETE', headers:{'Content-Type':'application/json'},
        body: JSON.stringify({produit})
      });
      if (res.ok) {
        if (produitPanneauOuvert===produit) { document.getElementById('avis-panel').classList.remove('open'); produitPanneauOuvert=null; }
        await rafraichir();
      } else { const d=await res.json(); alert('❌ '+d.erreur); }
    } catch(e) { alert('❌ Erreur réseau.'); }
  }
  document.getElementById('modal-suppr').addEventListener('click', function(e) { if(e.target===this) fermerModalSuppr(); });

  // ── Rafraîchissement ───────────────────────────────────────
  async function rafraichir() {
    try {
      const [stats, alertes, signaux, top10, commandes] = await Promise.all([
        fetch('/api/stats').then(r=>r.json()),
        fetch('/api/alertes').then(r=>r.json()),
        fetch('/api/signaux').then(r=>r.json()),
        fetch('/api/top10').then(r=>r.json()),
        fetch('/api/commandes-drop').then(r=>r.json()),
      ]);
      document.getElementById('kpi-critical').textContent = stats.alertes_critiques??'—';
      document.getElementById('kpi-warning').textContent  = Math.max((stats.alertes_actives-stats.alertes_critiques)||0,0);
      document.getElementById('kpi-signaux').textContent  = stats.total_signaux??'—';
      document.getElementById('kpi-avis').textContent     = stats.total_avis??'—';
      document.getElementById('status-avis').textContent  = `${stats.avis_non_traites} avis en attente`;
      afficherAlertes(alertes);
      afficherSignaux(signaux);
      afficherTop10(top10);
      afficherCommandes(commandes);
      afficherSources(stats.par_source);
      document.getElementById('last-update').textContent = new Date().toLocaleTimeString('fr-FR');
    } catch(err) { console.error('Erreur:', err); }
  }

  async function ajouterAvisDemo() { await fetch('/api/demo'); await rafraichir(); }

  async function ajouterProduit() {
    const input=document.getElementById('input-produit'),btn=document.getElementById('btn-ajouter'),msg=document.getElementById('form-message');
    const produit=input.value.trim();
    if(!produit){msg.className='form-message err';msg.textContent='⚠️ Entre un nom de produit.';return;}
    btn.disabled=true;btn.textContent='Ajout...';msg.className='form-message';
    try {
      const res=await fetch('/api/ajouter-produit',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({produit})});
      const data=await res.json();
      if(res.ok){msg.className='form-message ok';msg.textContent=data.message;input.value='';setTimeout(rafraichir,16000);}
      else{msg.className='form-message err';msg.textContent='❌ '+data.erreur;}
    }catch(e){msg.className='form-message err';msg.textContent='❌ Erreur réseau.';}
    btn.disabled=false;btn.textContent='Ajouter';
  }

  rafraichir();
  setInterval(rafraichir, 10000);
</script>
</body>
</html>
"""
