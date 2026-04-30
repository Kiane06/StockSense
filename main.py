"""
StockSense — main.py
=====================
Point d'entrée unique du projet.

USAGE :
  python main.py init      → initialise la base MongoDB avec des données de démo
  python main.py pipeline  → lance le pipeline d'analyse (Terminal 1)
  python main.py app       → lance le dashboard Flask (Terminal 2)
"""

import sys


def cmd_init():
    """Initialise la base MongoDB avec des données simulées."""
    from models.database  import DatabaseManager
    from data.generateur  import generer_avis_simules

    print("=" * 55)
    print("  StockSense — Initialisation de la base MongoDB")
    print("=" * 55)

    db = DatabaseManager()
    db.reset_base()

    produits = ["Nike Air Max 2024", "PlayStation 5", "iPhone 16 Pro"]
    for produit in produits:
        avis = generer_avis_simules(produit, n=25)
        nb   = db.inserer_avis_batch(avis)
        print(f"\n   ✓ {nb} avis insérés pour '{produit}'")
        print(f"     Exemple : {avis[0]}")

    print("\n" + "─" * 55)
    stats = db.get_stats()
    print(f"  Total avis      : {stats['total_avis']}")
    print(f"  Non traités     : {stats['avis_non_traites']}")
    print(f"\n  Par source :")
    for s in sorted(stats["par_source"], key=lambda x: -x["count"]):
        print(f"    {s['_id']:20s} : {s['count']:3d} avis | "
              f"sentiment: {s['sentiment_moyen']:+.2f}")

    print("\n✅ Base initialisée — lance maintenant :")
    print("   Terminal 1 : python main.py pipeline")
    print("   Terminal 2 : python main.py app")


def cmd_pipeline():
    """Lance le pipeline d'analyse en boucle continue."""
    import signal as signal_module
    from models.database   import DatabaseManager
    from analyzer.pipeline import Pipeline

    db       = DatabaseManager()
    pipeline = Pipeline(db, intervalle_sec=15)

    def handler_arret(sig, frame):
        pipeline.arreter()

    signal_module.signal(signal_module.SIGINT, handler_arret)
    pipeline.lancer()


def cmd_app():
    """Lance le dashboard Flask."""
    from app import flask_app
    print("=" * 50)
    print("  StockSense — Dashboard Flask")
    print("=" * 50)
    print("  Ouvre http://localhost:5000 dans ton navigateur")
    print("  Ctrl+C pour arrêter\n")
    flask_app.run(debug=True, port=5000)


# ── Dispatch des commandes ───────────────────────────────────

COMMANDES = {
    "init":     cmd_init,
    "pipeline": cmd_pipeline,
    "app":      cmd_app,
}

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDES:
        print("Usage :")
        print("  python main.py init      ← initialise la base (1 seule fois)")
        print("  python main.py pipeline  ← lance le pipeline (Terminal 1)")
        print("  python main.py app       ← lance le dashboard (Terminal 2)")
        sys.exit(1)

    COMMANDES[sys.argv[1]]()
