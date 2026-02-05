import sys
import os

# 1. El nombre de tu carpeta es 'app' según el error
CARPETA_JUEGO = "app" 

ruta_proyecto = os.path.abspath(CARPETA_JUEGO)

if ruta_proyecto not in sys.path:
    sys.path.append(ruta_proyecto)

try:
    # Importamos desde la carpeta app el archivo play.py
    from app.play import main
    if __name__ == "__main__":
        main()
except Exception as e:
    print(f"Error al iniciar: {e}")