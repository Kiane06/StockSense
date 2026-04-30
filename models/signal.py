# models/signal.py
# Classe Signal : résumé ML calculé par produit sur 24h
#
# SCALABILITÉ : recalculé toutes les X heures par le pipeline.
# On ne recalcule que les produits avec de nouveaux avis → lean.

from dataclasses import dataclass, field, asdict
from datetime import datetime
import uuid


@dataclass
class Signal:
    """
    Résumé de l'opinion publique sur un produit.

    Pipeline : avis_bruts → analyzer → Signal → AlerteStock éventuelle.
    """
    produit: str
    score_moyen: float           # moyenne des sentiments
    volume_avis: int             # nombre d'avis analysés
    tendance: str                # "montante", "stable", "descendante"
    score_risque_rupture: float  # 0.0 à 1.0 — seuil alerte à 0.70
    fenetre_heures: int          = 24
    calcule_le: datetime         = field(default_factory=datetime.utcnow)
    signal_id: str               = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> dict:
        d = asdict(self)
        d["calcule_le"] = self.calcule_le
        return d

    def necessite_alerte(self) -> bool:
        """Retourne True si le score dépasse le seuil critique."""
        return self.score_risque_rupture >= 0.70

    def __str__(self) -> str:
        tag = " ⚠️  ALERTE" if self.necessite_alerte() else ""
        return (f"[SIGNAL] {self.produit} | "
                f"score: {self.score_moyen:+.2f} | "
                f"tendance: {self.tendance} | "
                f"risque: {self.score_risque_rupture:.0%}{tag}")
