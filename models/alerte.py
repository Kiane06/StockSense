# models/alerte.py
# Classe AlerteStock : alerte envoyée au gestionnaire de stock
#
# KNOWN ISSUE GÉRÉ : faux positifs possibles (buzz viral temporaire).
# En v2 : feedback loop → le gestionnaire valide/invalide
# pour améliorer le modèle ML au fil du temps.

from dataclasses import dataclass, field, asdict
from datetime import datetime
import uuid


@dataclass
class AlerteStock:
    """
    Alerte générée automatiquement quand score_risque_rupture >= 0.70.

    C'est la valeur concrète de StockSense : le client reçoit
    l'alerte AVANT la rupture, pas après.
    """
    produit: str
    score_risque: float
    niveau: str                       # "warning" (0.70-0.85) ou "critical" (>0.85)
    message: str
    sources_declencheurs: list        = field(default_factory=list)
    cree_le: datetime                 = field(default_factory=datetime.utcnow)
    traitee: bool                     = False
    alerte_id: str                    = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> dict:
        d = asdict(self)
        d["cree_le"] = self.cree_le
        return d

    def __str__(self) -> str:
        icone = "🔴" if self.niveau == "critical" else "🟡"
        return (f"[{icone} {self.niveau.upper()}] {self.produit} | "
                f"risque: {self.score_risque:.0%} | "
                f"{self.message[:60]}")
