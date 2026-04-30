# analyzer/analyseur.py
# Classe AnalyseurSentiment : calcule le score de risque de rupture
# à partir des avis bruts avec des stats simples (Pandas + Scipy).
#
# ALGORITHME :
#   score_risque = 50% sentiment positif
#               + 30% tendance (montante/stable/descendante)
#               + 20% buzz (volume d'avis)

import numpy as np
import pandas as pd
from scipy.stats import zscore as scipy_zscore
from datetime import datetime, timedelta
from models.signal import Signal
from models.alerte import AlerteStock


class AnalyseurSentiment:
    """
    Analyse statistique des avis pour un produit donné.

    On utilise des stats simples plutôt que du ML complexe :
    suffisant pour le prototype et facile à expliquer
    aux investisseurs non-techniques.

    SCALABILITÉ : classe stateless (sans état interne).
    On peut lancer 10 instances en parallèle sur 10 produits
    différents sans aucun conflit → scale horizontal naturel.
    """

    SEUIL_MIN_AVIS = 3       # En dessous, pas assez de données
    SEUIL_WARNING  = 0.70    # Score risque → alerte "warning"
    SEUIL_CRITICAL = 0.85    # Score risque → alerte "critical"

    def analyser(self, avis_docs: list) -> dict:
        """
        Analyse une liste de documents avis et retourne les métriques.
        Retourne None si pas assez d'avis.
        """
        if len(avis_docs) < self.SEUIL_MIN_AVIS:
            return None

        df = pd.DataFrame(avis_docs)

        # Étape 1 : Nettoyage des outliers avec z-score (Scipy)
        # z-score > 3 = valeur aberrante → on l'exclut
        scores = df["score_sentiment"].values
        if len(scores) > 5:
            z_scores  = np.abs(scipy_zscore(scores))
            masque    = z_scores < 3.0
            nb_exclu  = (~masque).sum()
            if nb_exclu > 0:
                print(f"     ⚠️  {nb_exclu} avis outlier(s) exclus")
            df     = df[masque]
            scores = df["score_sentiment"].values

        # Étape 2 : Métriques de base
        score_moyen    = float(np.mean(scores))
        score_positifs = float((scores > 0.3).mean())
        score_negatifs = float((scores < -0.3).mean())

        # Étape 3 : Tendance (6 dernières heures vs 18 heures précédentes)
        tendance = self._calculer_tendance(df)

        # Étape 4 : Score de buzz (volume normalisé)
        buzz_score = min(len(df) / 50.0, 1.0)

        # Étape 5 : Score de risque composite (formule propriétaire StockSense)
        poids_tendance = {"montante": 1.0, "stable": 0.5, "descendante": 0.0}
        score_risque   = (
            0.50 * score_positifs +
            0.30 * poids_tendance.get(tendance, 0.5) +
            0.20 * buzz_score
        )
        score_risque = round(min(max(score_risque, 0.0), 1.0), 3)

        return {
            "score_moyen":          round(score_moyen, 3),
            "score_positifs":       round(score_positifs, 3),
            "score_negatifs":       round(score_negatifs, 3),
            "tendance":             tendance,
            "volume_avis":          len(df),
            "buzz_score":           round(buzz_score, 3),
            "score_risque_rupture": score_risque,
        }

    def _calculer_tendance(self, df: pd.DataFrame) -> str:
        """Compare les avis récents (6h) aux avis anciens."""
        df        = df.copy()
        df["collecte_le"] = pd.to_datetime(df["collecte_le"])
        seuil     = datetime.utcnow() - timedelta(hours=6)
        recents   = df[df["collecte_le"] >= seuil]["score_sentiment"]
        anciens   = df[df["collecte_le"] <  seuil]["score_sentiment"]

        if len(recents) < 2 or len(anciens) < 2:
            return "stable"

        delta = recents.mean() - anciens.mean()
        if delta > 0.15:
            return "montante"
        elif delta < -0.15:
            return "descendante"
        return "stable"

    def determiner_niveau_alerte(self, score_risque: float) -> str:
        """Retourne le niveau d'alerte ou None si pas d'alerte."""
        if score_risque >= self.SEUIL_CRITICAL:
            return "critical"
        elif score_risque >= self.SEUIL_WARNING:
            return "warning"
        return None

    def construire_message(self, produit: str, metriques: dict) -> str:
        """Génère un message lisible pour le gestionnaire de stock."""
        parties = []
        if metriques["tendance"] == "montante":
            parties.append("Demande en forte hausse sur les réseaux sociaux")
        if metriques["score_positifs"] > 0.6:
            parties.append(f"{metriques['score_positifs']:.0%} d'avis positifs")
        if metriques["buzz_score"] > 0.5:
            parties.append(f"Buzz important ({metriques['volume_avis']} avis)")
        if not parties:
            parties.append("Combinaison de signaux positifs détectée")
        return (f"{produit} : " + ", ".join(parties) +
                f". Risque rupture estimé à {metriques['score_risque_rupture']:.0%}.")
