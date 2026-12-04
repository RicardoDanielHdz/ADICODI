"""
Punto de entrada principal de la aplicación de escritorio DECODI.python main.py 
"""

import os
import sys
from PySide6 import QtCore, QtWidgets

from interfaz import VentanaPrincipal


def main():
    # Asegurar que las rutas relativas funcionen desde la carpeta del proyecto
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    QtWidgets.QApplication.setHighDpiScaleFactorRoundingPolicy(
        QtCore.Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    app = QtWidgets.QApplication(sys.argv)
    app.setApplicationName("ADICODI")

    ventana = VentanaPrincipal()
    ventana.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
