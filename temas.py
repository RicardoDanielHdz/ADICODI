"""
Identidad visual de DECODI: paleta de colores cálida beige/naranja y estilos QSS.
"""

COLORES = {
    "fondo_principal": "#F5F0E6",
    "fondo_secundario": "#EBE3D5",
    "panel": "#FFFDF8",
    "beige_oscuro": "#D8C9B3",
    "amarillo_pastel": "#F2DEAA",
    "amarillo_suave": "#EBCB78",
    "naranja_principal": "#E58B45",
    "naranja_oscuro": "#C76B32",
    "texto_principal": "#40382F",
    "texto_secundario": "#82776A",
    "verde_exito": "#7A9B76",
    "rojo_error": "#C87568",
}


ESTILO_GLOBAL = f"""
QMainWindow, QWidget {{
    background-color: {COLORES['fondo_principal']};
    color: {COLORES['texto_principal']};
    font-family: "Segoe UI", "Inter", "Arial", sans-serif;
    font-size: 13px;
}}

QFrame#BarraLateral {{
    background-color: {COLORES['fondo_secundario']};
    border-right: 1px solid {COLORES['beige_oscuro']};
}}

QFrame#Tarjeta, QGroupBox {{
    background-color: {COLORES['panel']};
    border: 1px solid {COLORES['beige_oscuro']};
    border-radius: 14px;
}}

QFrame#TarjetaDestacada {{
    background-color: #FFF9EE;
    border: 1px solid {COLORES['amarillo_suave']};
    border-radius: 14px;
}}

QPushButton#NavBoton {{
    background-color: transparent;
    color: {COLORES['texto_principal']};
    border: none;
    border-radius: 10px;
    padding: 10px 14px;
    text-align: left;
    font-size: 14px;
    font-weight: 500;
}}

QPushButton#NavBoton:hover {{
    background-color: #E2D7C5;
}}

QPushButton#NavBoton[activo="true"] {{
    background-color: {COLORES['naranja_principal']};
    color: #FFFDF8;
    font-weight: 700;
}}

QPushButton#BotonPrincipal {{
    background-color: {COLORES['naranja_principal']};
    color: #FFFDF8;
    border: none;
    border-radius: 10px;
    padding: 10px 18px;
    font-weight: 600;
    font-size: 13px;
}}

QPushButton#BotonPrincipal:hover {{
    background-color: {COLORES['naranja_oscuro']};
}}

QPushButton#BotonPrincipal:disabled {{
    background-color: {COLORES['beige_oscuro']};
    color: {COLORES['texto_secundario']};
}}

QPushButton#BotonSecundario {{
    background-color: {COLORES['fondo_secundario']};
    color: {COLORES['texto_principal']};
    border: 1px solid {COLORES['beige_oscuro']};
    border-radius: 10px;
    padding: 9px 16px;
    font-weight: 600;
    font-size: 13px;
}}

QPushButton#BotonSecundario:hover {{
    background-color: {COLORES['amarillo_pastel']};
    border-color: {COLORES['amarillo_suave']};
}}

QPushButton#BotonSecundario:disabled {{
    color: {COLORES['texto_secundario']};
    background-color: {COLORES['fondo_principal']};
}}

QPushButton#BotonExito {{
    background-color: {COLORES['verde_exito']};
    color: #FFFDF8;
    border: none;
    border-radius: 10px;
    padding: 10px 18px;
    font-weight: 600;
}}

QPushButton#BotonExito:hover {{
    background-color: #678763;
}}

QPushButton#BotonPeligro {{
    background-color: {COLORES['rojo_error']};
    color: #FFFDF8;
    border: none;
    border-radius: 10px;
    padding: 9px 16px;
    font-weight: 600;
}}

QPushButton#BotonPeligro:hover {{
    background-color: #B26256;
}}

QLineEdit, QComboBox, QTextEdit {{
    background-color: {COLORES['panel']};
    color: {COLORES['texto_principal']};
    border: 1px solid {COLORES['beige_oscuro']};
    border-radius: 8px;
    padding: 7px 10px;
    selection-background-color: {COLORES['amarillo_pastel']};
    selection-color: {COLORES['texto_principal']};
}}

QLineEdit:focus, QComboBox:focus, QTextEdit:focus {{
    border: 1.5px solid {COLORES['naranja_principal']};
}}

QComboBox::drop-down {{
    border: none;
    width: 24px;
}}

QProgressBar {{
    background-color: {COLORES['fondo_secundario']};
    border: 1px solid {COLORES['beige_oscuro']};
    border-radius: 6px;
    height: 10px;
    text-align: center;
}}

QProgressBar::chunk {{
    background-color: {COLORES['naranja_principal']};
    border-radius: 5px;
}}

QScrollArea {{
    border: none;
    background-color: transparent;
}}

QScrollBar:vertical {{
    background: {COLORES['fondo_principal']};
    width: 10px;
    border-radius: 5px;
}}

QScrollBar::handle:vertical {{
    background: {COLORES['beige_oscuro']};
    border-radius: 5px;
    min-height: 24px;
}}

QScrollBar::handle:vertical:hover {{
    background: {COLORES['texto_secundario']};
}}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}
"""
