# models/database.py
from pymongo import MongoClient, ASCENDING, DESCENDING
from datetime import datetime, timedelta
from typing import Optional
from models.avis    import Avis
from models.signal  import Signal
from models.alerte  import AlerteStock


class DatabaseManager:
    """
    Centralise toutes les opérations MongoDB.

    COLLECTIONS :
      - avis_bruts      : avis collectés sur le web
      - signaux         : résumés ML par produit
      - alertes_stock   : alertes pour le gestionnaire
      - commandes_drop  : commandes dropshipping via StockSense

    KNOWN ISSUE GÉRÉ : connexion MongoDB peut échouer.
    SCALABILITÉ : index créés dès l'init pour tenir la charge.
    """

    def __init__(self, uri: str = "mongodb://localhost:27017/",
                 nom_base: str = "stocksense"):
        try:
            self.client = MongoClient(uri, serverSelectionTimeoutMS=3000)
            self.client.server_info()
            self.db = self.client[nom_base]
            print(f"✅ Connecté à MongoDB — base : '{nom_base}'")
        except Exception as e:
            print(f"❌ Connexion MongoDB impossible : {e}")
            print("   → Lance MongoDB avec : mongod --dbpath /data/db")
            raise

        self.avis_bruts      = self.db["avis_bruts"]
        self.signaux         = self.db["signaux"]
        self.alertes_stock   = self.db["alertes_stock"]
        self.commandes_drop  = self.db["commandes_drop"]
        self._creer_index()

    def _creer_index(self):
        self.avis_bruts.create_index(
            [("produit", ASCENDING), ("collecte_le", DESCENDING)],
            name="idx_produit_date"
        )
        self.avis_bruts.create_index([("traite", ASCENDING)], name="idx_traite")
        self.signaux.create_index(
            [("produit", ASCENDING), ("calcule_le", DESCENDING)],
            name="idx_signal_produit"
        )
        self.alertes_stock.create_index(
            [("traitee", ASCENDING), ("niveau", ASCENDING)],
            name="idx_alertes_actives"
        )
        self.commandes_drop.create_index(
            [("statut", ASCENDING), ("cree_le", DESCENDING)],
            name="idx_commandes_statut"
        )
        print("   Index MongoDB créés ✓")

    # ── Avis ────────────────────────────────────────────────

    def inserer_avis(self, avis: Avis) -> str:
        result = self.avis_bruts.insert_one(avis.to_dict())
        return str(result.inserted_id)

    def inserer_avis_batch(self, liste_avis: list) -> int:
        if not liste_avis:
            return 0
        result = self.avis_bruts.insert_many([a.to_dict() for a in liste_avis])
        return len(result.inserted_ids)

    def get_avis_non_traites(self) -> list:
        return list(self.avis_bruts.find({"traite": False}))

    def get_avis_par_produit(self, produit: str, heures: int = 24) -> list:
        depuis = datetime.utcnow() - timedelta(hours=heures)
        return list(self.avis_bruts.find(
            {"produit": produit, "collecte_le": {"$gte": depuis}}
        ).sort("collecte_le", DESCENDING))

    def marquer_avis_traites(self, avis_ids: list):
        self.avis_bruts.update_many(
            {"avis_id": {"$in": avis_ids}},
            {"$set": {"traite": True}}
        )

    # ── Signaux ─────────────────────────────────────────────

    def inserer_signal(self, signal: Signal) -> str:
        result = self.signaux.insert_one(signal.to_dict())
        return str(result.inserted_id)

    def get_dernier_signal(self, produit: str) -> Optional[dict]:
        return self.signaux.find_one(
            {"produit": produit},
            sort=[("calcule_le", DESCENDING)]
        )

    def get_tous_signaux(self) -> list:
        return list(self.signaux.find().sort("calcule_le", DESCENDING))

    # ── Alertes ─────────────────────────────────────────────

    def inserer_alerte(self, alerte: AlerteStock) -> str:
        result = self.alertes_stock.insert_one(alerte.to_dict())
        return str(result.inserted_id)

    def get_alertes_actives(self) -> list:
        return list(self.alertes_stock.find(
            {"traitee": False},
            sort=[("cree_le", DESCENDING)]
        ))

    # ── Commandes Drop ───────────────────────────────────────

    def creer_commande_drop(self, produit: str, score_tendance: float,
                             prix_negocie: float, commission_pct: float) -> str:
        """
        Crée une commande dropshipping.

        MODÈLE BOOKING.COM :
        StockSense ne stocke rien — il route la commande au fournisseur
        et prend une commission. Zéro risque stock pour tout le monde.

        Statuts : "en_negociation" → "confirmee" → "expediee" → "livree"
        """
        doc = {
            "produit":        produit,
            "score_tendance": round(score_tendance, 3),
            "prix_negocie":   round(prix_negocie, 2),
            "commission_pct": commission_pct,
            "commission_eur": round(prix_negocie * commission_pct / 100, 2),
            "statut":         "en_negociation",
            "cree_le":        datetime.utcnow(),
            "note":           (
                "StockSense route cette commande directement au fournisseur. "
                "Aucun stock immobilisé. Commission prélevée à la livraison."
            )
        }
        result = self.commandes_drop.insert_one(doc)
        return str(result.inserted_id)

    def get_commandes_drop(self) -> list:
        return list(self.commandes_drop.find(
            sort=[("cree_le", DESCENDING)]
        ).limit(20))

    def get_stats_drop(self) -> dict:
        """Stats globales dropshipping — montre la valeur générée."""
        total      = self.commandes_drop.count_documents({})
        confirmees = self.commandes_drop.count_documents({"statut": "confirmee"})
        pipeline   = [{"$group": {
            "_id": None,
            "total_commission": {"$sum": "$commission_eur"},
            "total_volume":     {"$sum": "$prix_negocie"}
        }}]
        agg = list(self.commandes_drop.aggregate(pipeline))
        return {
            "total_commandes":   total,
            "confirmees":        confirmees,
            "total_commission":  round(agg[0]["total_commission"], 2) if agg else 0,
            "total_volume":      round(agg[0]["total_volume"], 2) if agg else 0,
        }

    # ── Stats globales ───────────────────────────────────────

    def get_stats(self) -> dict:
        pipeline = [
            {"$group": {
                "_id": "$source",
                "count": {"$sum": 1},
                "sentiment_moyen": {"$avg": "$score_sentiment"}
            }}
        ]
        return {
            "total_avis":        self.avis_bruts.count_documents({}),
            "avis_non_traites":  self.avis_bruts.count_documents({"traite": False}),
            "total_signaux":     self.signaux.count_documents({}),
            "alertes_actives":   self.alertes_stock.count_documents({"traitee": False}),
            "alertes_critiques": self.alertes_stock.count_documents(
                                     {"traitee": False, "niveau": "critical"}),
            "par_source":        list(self.avis_bruts.aggregate(pipeline))
        }

    def reset_base(self):
        self.avis_bruts.drop()
        self.signaux.drop()
        self.alertes_stock.drop()
        self.commandes_drop.drop()
        self._creer_index()
        print("   Base réinitialisée ✓")
