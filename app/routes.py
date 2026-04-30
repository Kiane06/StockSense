# app/routes.py
from flask import jsonify, request, render_template_string
from datetime import datetime
from urllib.parse import unquote
from app.dashboard import DASHBOARD_HTML
from app import flask_app, db


def verifier_db():
    if db is None:
        return jsonify({"erreur": "MongoDB indisponible"}), 503
    return None


@flask_app.route("/")
def dashboard():
    return render_template_string(DASHBOARD_HTML)


@flask_app.route("/api/stats")
def api_stats():
    err = verifier_db()
    if err: return err
    try:
        return jsonify(db.get_stats())
    except Exception as e:
        return jsonify({"erreur": str(e)}), 500


@flask_app.route("/api/alertes")
def api_alertes():
    err = verifier_db()
    if err: return err
    try:
        alertes = db.get_alertes_actives()
        for a in alertes:
            a.pop("_id", None)
            if isinstance(a.get("cree_le"), datetime):
                a["cree_le"] = a["cree_le"].isoformat()
        return jsonify(alertes)
    except Exception as e:
        return jsonify({"erreur": str(e)}), 500


@flask_app.route("/api/signaux")
def api_signaux():
    err = verifier_db()
    if err: return err
    try:
        pipeline = [
            {"$sort": {"calcule_le": -1}},
            {"$group": {
                "_id": "$produit",
                "produit":              {"$first": "$produit"},
                "score_moyen":          {"$first": "$score_moyen"},
                "volume_avis":          {"$first": "$volume_avis"},
                "tendance":             {"$first": "$tendance"},
                "score_risque_rupture": {"$first": "$score_risque_rupture"},
                "calcule_le":           {"$first": "$calcule_le"},
            }},
            {"$sort": {"score_risque_rupture": -1}}
        ]
        signaux = list(db.signaux.aggregate(pipeline))
        for s in signaux:
            s.pop("_id", None)
            if isinstance(s.get("calcule_le"), datetime):
                s["calcule_le"] = s["calcule_le"].isoformat()
        return jsonify(signaux)
    except Exception as e:
        return jsonify({"erreur": str(e)}), 500


@flask_app.route("/api/top10")
def api_top10():
    """
    Top 10 des produits tendance sur le marché global.
    FILTRE : exclut les produits déjà dans le catalogue du commerce.
    Score maximum = signal fort = forte tendance sur le marché.
    En prod : données venant de Google Trends, TikTok, Reddit API.
    """
    err = verifier_db()
    if err: return err
    try:
        # Produits déjà dans le catalogue du commerce
        produits_catalogue = set(db.avis_bruts.distinct("produit"))

        # Produits tendance marché global simulés
        # En prod : viendrait de Google Trends, TikTok scraping, etc.
        tendances_marche = [
            {"produit": "Stanley Cup 40oz",       "score": 0.98, "tendance": "montante"},
            {"produit": "Dyson Airwrap",           "score": 0.95, "tendance": "montante"},
            {"produit": "New Balance 574",         "score": 0.91, "tendance": "montante"},
            {"produit": "Lego Technic 42196",      "score": 0.88, "tendance": "montante"},
            {"produit": "Samsung Galaxy S25",      "score": 0.85, "tendance": "montante"},
            {"produit": "AirPods Pro 3",           "score": 0.82, "tendance": "montante"},
            {"produit": "Kindle Paperwhite 2025",  "score": 0.79, "tendance": "montante"},
            {"produit": "Nutribullet Pro 1200",    "score": 0.76, "tendance": "montante"},
            {"produit": "Crocs Classic Clog",      "score": 0.73, "tendance": "stable"},
            {"produit": "Roomba j9+",              "score": 0.70, "tendance": "montante"},
            {"produit": "GoPro Hero 13",           "score": 0.67, "tendance": "stable"},
            {"produit": "Fujifilm Instax Mini 12", "score": 0.64, "tendance": "montante"},
        ]

        # Filtre : garde uniquement les produits PAS dans le catalogue
        top10 = [
            p for p in tendances_marche
            if p["produit"] not in produits_catalogue
        ][:10]

        # Vérifie si le commerce a déjà signalé son intérêt
        for i, item in enumerate(top10):
            item["rang"]                 = i + 1
            item["score_risque_rupture"] = item.pop("score")
            # Compte les intérêts signalés pour ce produit
            nb_interets = db.db["interets_drop"].count_documents(
                {"produit": item["produit"]}
            )
            item["nb_interets"]      = nb_interets
            item["interet_signale"]  = db.db["interets_drop"].find_one(
                {"produit": item["produit"], "commerce_id": "demo_commerce"}
            ) is not None

        return jsonify(top10)
    except Exception as e:
        return jsonify({"erreur": str(e)}), 500


@flask_app.route("/api/signaler-interet", methods=["POST"])
def api_signaler_interet():
    """
    Le commerce signale son intérêt pour un produit tendance.
    StockSense agrège les intérêts de tous les commerces.
    Quand assez de commerces sont intéressés → négociation fournisseur.
    """
    err = verifier_db()
    if err: return err
    try:
        data    = request.get_json(force=True, silent=True) or {}
        produit = (data.get("produit") or "").strip()

        if not produit:
            return jsonify({"erreur": "Produit manquant"}), 400

        interets = db.db["interets_drop"]

        # Vérifie si déjà signalé
        existant = interets.find_one({
            "produit":     produit,
            "commerce_id": "demo_commerce"
        })

        if existant:
            # Annule l'intérêt si déjà signalé (toggle)
            interets.delete_one({"_id": existant["_id"]})
            nb_total = interets.count_documents({"produit": produit})
            return jsonify({
                "action":    "annule",
                "message":   f"Intérêt annulé pour '{produit}'",
                "nb_interets": nb_total
            })
        else:
            # Signale l'intérêt
            interets.insert_one({
                "produit":     produit,
                "commerce_id": "demo_commerce",
                "cree_le":     datetime.utcnow()
            })
            nb_total = interets.count_documents({"produit": produit})

            # Seuil : si 3+ commerces intéressés → alerte négociation
            # En prod : seuil réel = 50-100 commerces
            message = f"✅ Intérêt signalé pour '{produit}' ({nb_total} commerce(s) intéressé(s))"
            if nb_total >= 3:
                message += " — Seuil atteint ! StockSense va contacter le fournisseur."

            return jsonify({
                "action":      "signale",
                "message":     message,
                "nb_interets": nb_total,
                "negociation": nb_total >= 3
            })
    except Exception as e:
        return jsonify({"erreur": str(e)}), 500


@flask_app.route("/api/commande-drop", methods=["POST"])
def api_commande_drop():
    err = verifier_db()
    if err: return err
    try:
        data           = request.get_json(force=True, silent=True) or {}
        produit        = (data.get("produit") or "").strip()
        score_tendance = data.get("score_tendance", 0.0)
        prix_negocie   = data.get("prix_negocie", 29.90)
        commission     = data.get("commission", 8)

        if not produit:
            return jsonify({"erreur": "Produit manquant"}), 400

        commande_id    = db.creer_commande_drop(
            produit=produit,
            score_tendance=score_tendance,
            prix_negocie=prix_negocie,
            commission_pct=commission
        )
        commission_eur = round(prix_negocie * commission / 100, 2)
        return jsonify({
            "message":      f"✅ Commande drop créée pour '{produit}'",
            "commande_id":  commande_id,
            "commission":   f"{commission}% = {commission_eur}€",
            "statut":       "en_negociation"
        })
    except Exception as e:
        return jsonify({"erreur": str(e)}), 500


@flask_app.route("/api/commandes-drop")
def api_commandes_drop():
    err = verifier_db()
    if err: return err
    try:
        commandes = db.get_commandes_drop()
        for c in commandes:
            c.pop("_id", None)
            if isinstance(c.get("cree_le"), datetime):
                c["cree_le"] = c["cree_le"].isoformat()
        stats = db.get_stats_drop()
        return jsonify({"commandes": commandes, "stats": stats})
    except Exception as e:
        return jsonify({"erreur": str(e)}), 500


@flask_app.route("/api/avis-produit/<path:produit>")
def api_avis_produit(produit):
    err = verifier_db()
    if err: return err
    try:
        produit = unquote(produit)
        avis    = list(db.avis_bruts.find(
            {"produit": produit},
            {"_id": 0, "texte": 1, "source": 1, "score_sentiment": 1,
             "collecte_le": 1, "est_simule": 1}
        ).sort("collecte_le", -1).limit(10))
        for a in avis:
            if isinstance(a.get("collecte_le"), datetime):
                a["collecte_le"] = a["collecte_le"].isoformat()
        return jsonify(avis)
    except Exception as e:
        return jsonify({"erreur": str(e)}), 500


@flask_app.route("/api/demo")
def api_demo():
    err = verifier_db()
    if err: return err
    try:
        from data.generateur import generer_avis_simules
        import random
        produits_en_base = db.avis_bruts.distinct("produit")
        if not produits_en_base:
            produits_en_base = ["Nike Air Max 2024", "PlayStation 5", "iPhone 16 Pro"]
        produit = random.choice(produits_en_base)
        avis    = generer_avis_simules(produit, n=10)
        nb      = db.inserer_avis_batch(avis)
        return jsonify({"message": f"{nb} avis ajoutés pour '{produit}'",
                        "produit": produit, "nb_avis": nb})
    except Exception as e:
        return jsonify({"erreur": str(e)}), 500


@flask_app.route("/api/ajouter-produit", methods=["POST"])
def api_ajouter_produit():
    err = verifier_db()
    if err: return err
    try:
        from data.generateur import generer_avis_simules
        data    = request.get_json(force=True, silent=True) or {}
        produit = (data.get("produit") or "").strip()
        if not produit or len(produit) < 2:
            return jsonify({"erreur": "Nom invalide (minimum 2 caractères)"}), 400
        if len(produit) > 100:
            return jsonify({"erreur": "Nom trop long (maximum 100 caractères)"}), 400
        if db.avis_bruts.find_one({"produit": produit}):
            return jsonify({"erreur": f"'{produit}' existe déjà dans la base"}), 409
        avis = generer_avis_simules(produit, n=20)
        nb   = db.inserer_avis_batch(avis)
        return jsonify({
            "message": f"✅ '{produit}' ajouté ! Le signal apparaîtra dans ~15s.",
            "produit": produit, "nb_avis": nb
        })
    except Exception as e:
        return jsonify({"erreur": str(e)}), 500


@flask_app.route("/api/supprimer-produit", methods=["DELETE"])
def api_supprimer_produit():
    err = verifier_db()
    if err: return err
    try:
        data    = request.get_json(force=True, silent=True) or {}
        produit = (data.get("produit") or "").strip()
        if not produit:
            return jsonify({"erreur": "Nom de produit manquant"}), 400
        nb_avis    = db.avis_bruts.delete_many({"produit": produit}).deleted_count
        nb_signaux = db.signaux.delete_many({"produit": produit}).deleted_count
        nb_alertes = db.alertes_stock.delete_many({"produit": produit}).deleted_count
        return jsonify({
            "message":    f"✅ '{produit}' supprimé.",
            "produit":    produit,
            "nb_avis":    nb_avis,
            "nb_signaux": nb_signaux,
            "nb_alertes": nb_alertes
        })
    except Exception as e:
        return jsonify({"erreur": str(e)}), 500


@flask_app.route("/api/produits")
def api_produits():
    err = verifier_db()
    if err: return err
    try:
        return jsonify(db.avis_bruts.distinct("produit"))
    except Exception as e:
        return jsonify({"erreur": str(e)}), 500
