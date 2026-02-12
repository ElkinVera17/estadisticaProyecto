import sys
from pathlib import Path

# Agregar el directorio raíz del proyecto al path
sys.path.insert(0, str(Path(__file__).parent.parent))

from vista.gui import VentanaPrincipal
import multiprocessing as mp
if __name__ == "__main__":
    mp.freeze_support()
    app = VentanaPrincipal()
    app.mostrar()