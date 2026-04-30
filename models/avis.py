# models/avis.py
# Classe Avis : représente un avis collecté sur le web
#
# POURQUOI NOSQL ?
# Chaque source a des champs différents (Reddit a des upvotes,
# Amazon a des étoiles, TikTok a des vues...).
# En SQL → dizaines de colonnes NULL. En MongoDB → document flexible.

from dataclasses import dataclass, field, asdict
from datetime import datetime
import uuid


@dataclass
class Avis:
    """
    Un avis brut collecté depuis une source externe.

    KNOWN ISSUE : Twitter/TikTok ont restreint leurs API en 2023.
    On gère ça avec le flag 'est_simule'.
    Solution prod : Brandwatch (~500€/mois) ou Reddit API (gratuit).
    """
    source: str              # "reddit", "amazon", "google_trends", "tiktok_simule"
    produit: str             # ex: "Nike Air Max 2024"
    texte: str               # contenu brut de l'avis
    score_sentiment: float   # -1.0 (négatif) à +1.0 (positif)
    collecte_le: datetime    = field(default_factory=datetime.utcnow)
    est_simule: bool         = False   # True si donnée simulée
    traite: bool             = False   # False = pas encore analysé par le pipeline
    champs_source: dict      = field(default_factory=dict)  # champs spécifiques à la source
    avis_id: str             = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> dict:
        """Convertit en dictionnaire JSON pour MongoDB."""
        d = asdict(self)
        d["collecte_le"] = self.collecte_le
        return d

    def __str__(self) -> str:
        tag = " [SIMULÉ]" if self.est_simule else ""
        return (f"[{self.source.upper()}{tag}] {self.produit} | "
                f"sentiment: {self.score_sentiment:+.2f} | "
                f"'{self.texte[:50]}'")
