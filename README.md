# 📦 StockSense

> Plateforme de veille réseaux sociaux pour anticiper les ruptures de stock et détecter les produits tendance — dédiée aux PME et petits commerces.

---

## 🎯 Présentation

StockSense est une application Big Data développée dans le cadre du cours **NoSQL — CY TECH 2026**.

L'idée : les petits commerces perdent en moyenne **4% de leur CA** à cause de ruptures de stock. Les signaux existent pourtant sur Reddit, Amazon, Google Trends — mais personne ne les capte pour les PME.

StockSense résout deux problèmes :
- **Problème 1** — Anticiper les ruptures de stock grâce à l'analyse des avis clients en temps réel
- **Problème 2** — Détecter les produits tendance hors catalogue et les proposer sans risque de stock (modèle dropshipping)

---

## 🚀 Fonctionnalités

- **Alertes temps réel** — Warning / Critical selon un score de risque calculé toutes les 15s
- **Signaux par produit** — Score de tendance, sentiment moyen, accès aux avis sources
- **Détection de sarcasme** — Alerte quand un score positif contredit un contenu négatif
- **Top 10 hors catalogue** — Produits qui buzzent sur le marché et absents du catalogue
- **Bouton "Me tenir informé"** — Agrégation des intérêts → négociation fournisseur automatique
- **Ajout / suppression de produits** — Depuis l'interface web, sans redémarrer
- **Dashboard temps réel** — Rafraîchissement automatique toutes les 10 secondes

---

## 🏗️ Architecture

```
Projet/
├── models/
│   ├── avis.py          # Classe Avis — document MongoDB de base
│   ├── signal.py        # Classe Signal — résumé ML par produit
│   ├── alerte.py        # Classe AlerteStock — alerte générée automatiquement
│   └── database.py      # Classe DatabaseManager — toutes les opérations MongoDB
│
├── analyzer/
│   ├── analyseur.py     # Algorithme de calcul du score de risque
│   └── pipeline.py      # Boucle peer-to-peer — tourne en arrière-plan
│
├── app/
│   ├── routes.py        # Routes Flask — API JSON
│   ├── dashboard.py     # Interface web — HTML/CSS/JS
│   └── __init__.py      # Initialisation Flask + connexion MongoDB
│
├── data/
│   └── generateur.py    # Génération de données simulées (known issue APIs)
│
├── main.py              # Point d'entrée unique
└── requirements.txt
```

---

## ⚙️ Algorithme de détection

Le score de risque de rupture est calculé dans `analyzer/analyseur.py` :

```
score_risque =
  50% × score_positifs      (% d'avis positifs)
+ 30% × tendance            (montante=1.0, stable=0.5, descendante=0.0)
+ 20% × buzz_score          (volume d'avis normalisé)

>= 85% → 🔴 CRITICAL
>= 70% → 🟡 WARNING
```

Les outliers sont filtrés via **z-score Scipy** (`|z| > 3`) avant le calcul.

---

## 🛠️ Stack technique

| Composant | Technologie |
|-----------|-------------|
| Base de données | MongoDB (document store NoSQL) |
| Backend | Python + Flask |
| Analyse statistique | Pandas, Numpy, Scipy |
| Interface web | HTML/CSS/JavaScript (AJAX) |
| Point d'entrée | main.py |

---

## 📋 Installation

```bash
# 1. Cloner le projet
git clone https://github.com/ton-user/stocksense.git
cd stocksense

# 2. Installer les dépendances
pip install -r requirements.txt

# 3. Démarrer MongoDB (si local)
mongod --dbpath /data/db

# 4. Initialiser la base
python main.py init

# 5. Terminal 1 — lancer le pipeline
python main.py pipeline

# 6. Terminal 2 — lancer le dashboard
python main.py app
```

Ouvre ensuite **http://localhost:5000** dans ton navigateur.

---

## ⚠️ Known Issues documentés

| Problème | Cause | Solution v2 |
|----------|-------|-------------|
| APIs restreintes | Twitter/X et TikTok ont supprimé leurs APIs gratuites en 2023 | Brandwatch (~500€/mois) ou Reddit API |
| Scores simulés | Les scores de sentiment sont générés aléatoirement | Intégration NLP CamemBERT (français) |
| Sarcasme | "Super, encore en retard !" → score positif | Détection heuristique en place, NLP en v2 |
| Produits fictifs | Le formulaire accepte n'importe quel nom | Vérification via Google Trends API en v2 |

---

## 💼 Modèle Business

- **Abonnement** : 49€/mois par commerce
- **Commission dropshipping** : 8% par commande routée
- **B2B Data** : données agrégées vendues aux fournisseurs
- **Cible** : 3,9 millions de PME en France, marché sous-équipé

Modèle inspiré de **Booking.com** — StockSense n'achète jamais rien, il agrège les intérêts, négocie et route. Zéro risque de stock.

---

## 👨‍💻 Auteur

Projet Big Data — CY TECH 2026
