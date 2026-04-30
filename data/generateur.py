# data/generateur.py
# Génération de données simulées pour la démo
#
# KNOWN ISSUE DOCUMENTÉ (à mentionner dans les slides) :
#   Twitter/X  : API gratuite supprimée en 2023
#   TikTok     : pas d'API publique officielle
#   Solution prod : Brandwatch (~500€/mois) ou Reddit API (gratuit)

import random
from datetime import datetime, timedelta
from models.avis import Avis


SOURCES_CONFIG = {
    "reddit":         {"simule": False, "poids": 0.30},
    "amazon":         {"simule": False, "poids": 0.30},
    "google_trends":  {"simule": False, "poids": 0.20},
    "twitter_simule": {"simule": True,  "poids": 0.10},
    "tiktok_simule":  {"simule": True,  "poids": 0.10},
}

TEXTES_POSITIFS = [
    "{p} est incroyable, je recommande à tout le monde !",
    "Impossible de trouver {p} en stock, tout le monde en veut !",
    "J'ai attendu 3 semaines pour avoir mon {p} tellement c'est populaire",
    "Le {p} est sold-out partout, grosse demande en ce moment",
    "Le {p} est viral sur les réseaux, tout le monde en parle !",
]
TEXTES_NEGATIFS = [
    "Le {p} est décevant, je ne recommande pas",
    "Livraison trop lente pour le {p}",
    "Rupture de stock {p} encore... vraiment agaçant",
]
TEXTES_NEUTRES = [
    "J'ai acheté le {p}, correct sans plus",
    "Le {p} fait le travail mais rien d'exceptionnel",
]

CHAMPS_PAR_SOURCE = {
    "reddit": lambda: {
        "subreddit": random.choice(["r/frugalmalefashion", "r/Sneakers", "r/deals"]),
        "upvotes": random.randint(10, 5000)
    },
    "amazon": lambda: {
        "note_etoiles": random.randint(1, 5),
        "achat_verifie": random.choice([True, True, False]),
        "helpful_votes": random.randint(0, 500)
    },
    "google_trends": lambda: {
        "indice_interet": random.randint(40, 100),
        "region": random.choice(["FR", "BE", "CH"])
    },
    "twitter_simule": lambda: {
        "likes": random.randint(0, 10000),
        "retweets": random.randint(0, 2000),
        "note": "API restreinte 2023 - simulé"
    },
    "tiktok_simule": lambda: {
        "vues": random.randint(10000, 5000000),
        "likes": random.randint(1000, 500000),
        "hashtags": ["#viral", "#deal"],
        "note": "Pas d'API publique TikTok - simulé"
    },
}


def generer_avis_simules(produit: str, n: int = 20) -> list:
    """Génère n avis simulés réalistes pour un produit."""
    sources = list(SOURCES_CONFIG.keys())
    poids   = [SOURCES_CONFIG[s]["poids"] for s in sources]
    result  = []

    for _ in range(n):
        source = random.choices(sources, weights=poids)[0]
        tirage = random.random()

        if tirage < 0.60:
            texte = random.choice(TEXTES_POSITIFS).format(p=produit)
            score = round(random.uniform(0.4, 1.0), 3)
        elif tirage < 0.85:
            texte = random.choice(TEXTES_NEGATIFS).format(p=produit)
            score = round(random.uniform(-1.0, -0.2), 3)
        else:
            texte = random.choice(TEXTES_NEUTRES).format(p=produit)
            score = round(random.uniform(-0.2, 0.4), 3)

        result.append(Avis(
            source=source,
            produit=produit,
            texte=texte,
            score_sentiment=score,
            collecte_le=datetime.utcnow() - timedelta(minutes=random.randint(0, 1440)),
            est_simule=SOURCES_CONFIG[source]["simule"],
            champs_source=CHAMPS_PAR_SOURCE[source]()
        ))

    return result
