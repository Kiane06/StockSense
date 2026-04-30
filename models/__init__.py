# models/__init__.py
# Expose les classes principales du dossier models
# Grâce à ce fichier, on peut écrire :
#   from models import Avis, Signal, AlerteStock, DatabaseManager
# au lieu de :
#   from models.avis import Avis
#   from models.signal import Signal  etc.

from models.avis      import Avis
from models.signal    import Signal
from models.alerte    import AlerteStock
from models.database  import DatabaseManager
