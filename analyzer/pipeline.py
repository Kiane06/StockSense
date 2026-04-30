# analyzer/pipeline.py
# Classe Pipeline : orchestre le flux complet d'analyse en boucle continue
#
# C'est le processus peer-to-peer (machine à machine) du use case :
# tourne en arrière-plan indépendamment de Flask.
# Les deux communiquent uniquement via MongoDB → découplage total.
#
# KNOWN ISSUES GÉRÉS :
#   - Erreur sur un produit → on log et on continue (pas de crash)
#   - Arrêt propre sur Ctrl+C → évite de corrompre une écriture en cours

import time
import signal as signal_module
from datetime import datetime
from models.database  import DatabaseManager
from models.signal    import Signal
from models.alerte    import AlerteStock
from analyzer.analyseur import AnalyseurSentiment


class Pipeline:
    """
    Orchestre le flux complet d'analyse en boucle continue.

    Flux par cycle :
      1. Lit les avis non traités depuis MongoDB
      2. Groupe par produit
      3. AnalyseurSentiment.analyser() pour chaque produit
      4. Crée un Signal → MongoDB
      5. Si risque >= seuil → crée une AlerteStock → MongoDB
      6. Marque les avis comme traités
    """

    def __init__(self, db: DatabaseManager, intervalle_sec: int = 15):
        self.db         = db
        self.intervalle = intervalle_sec
        self.analyseur  = AnalyseurSentiment()
        self._actif     = True
        self.nb_cycles  = 0

    def arreter(self):
        """Arrêt propre sur Ctrl+C."""
        print("\n🛑 Arrêt du pipeline demandé...")
        self._actif = False

    def lancer(self):
        """Boucle principale — tourne jusqu'à Ctrl+C."""
        print(f"🚀 Pipeline StockSense démarré "
              f"(cycle toutes les {self.intervalle}s)")
        print("   Ctrl+C pour arrêter proprement\n")

        while self._actif:
            try:
                self._executer_cycle()
            except Exception as e:
                # KNOWN ISSUE : erreur inattendue → on logue et on continue
                print(f"❌ Erreur cycle #{self.nb_cycles} : {e}")
                print("   → Le pipeline continue sur le prochain cycle")

            if self._actif:
                print(f"\n   ⏳ Prochain cycle dans {self.intervalle}s...\n")
                time.sleep(self.intervalle)

        print("✅ Pipeline arrêté proprement.")

    def _executer_cycle(self):
        """Exécute un cycle complet d'analyse."""
        self.nb_cycles += 1
        print(f"─── Cycle #{self.nb_cycles} "
              f"— {datetime.utcnow().strftime('%H:%M:%S')} ───")

        avis_docs = self.db.get_avis_non_traites()
        if not avis_docs:
            print("   Aucun nouvel avis à traiter.")
            return

        print(f"   {len(avis_docs)} avis non traités trouvés")

        # Groupement par produit
        par_produit = {}
        for doc in avis_docs:
            par_produit.setdefault(doc["produit"], []).append(doc)

        # Analyse produit par produit
        avis_ids_traites = []
        for produit, docs in par_produit.items():
            print(f"\n   📦 Analyse de '{produit}' ({len(docs)} avis)...")
            self._analyser_produit(produit, docs)
            avis_ids_traites.extend([d["avis_id"] for d in docs])

        # Marque tous les avis comme traités
        self.db.marquer_avis_traites(avis_ids_traites)
        print(f"\n   ✓ {len(avis_ids_traites)} avis marqués comme traités")

    def _analyser_produit(self, produit: str, docs: list):
        """Analyse les avis d'un produit et génère Signal + Alerte si nécessaire."""
        metriques = self.analyseur.analyser(docs)

        if metriques is None:
            print(f"     ⚠️  Pas assez d'avis (minimum {AnalyseurSentiment.SEUIL_MIN_AVIS})")
            return

        # Création et sauvegarde du Signal
        signal = Signal(
            produit=produit,
            score_moyen=metriques["score_moyen"],
            volume_avis=metriques["volume_avis"],
            tendance=metriques["tendance"],
            score_risque_rupture=metriques["score_risque_rupture"],
        )
        self.db.inserer_signal(signal)
        print(f"     {signal}")

        # Génération d'alerte si le seuil est dépassé
        niveau = self.analyseur.determiner_niveau_alerte(
            metriques["score_risque_rupture"]
        )
        if niveau:
            message = self.analyseur.construire_message(produit, metriques)
            alerte  = AlerteStock(
                produit=produit,
                score_risque=metriques["score_risque_rupture"],
                niveau=niveau,
                message=message,
                sources_declencheurs=list(set(d["source"] for d in docs)),
            )
            self.db.inserer_alerte(alerte)
            icone = "🔴" if niveau == "critical" else "🟡"
            print(f"     {icone} Alerte {niveau.upper()} créée !")
            print(f"     → {message}")
