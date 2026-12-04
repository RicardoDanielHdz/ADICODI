"""
Módulo de la mascota oficial de DECODI: un perrito 2D original con estética
cálida (crema, beige, café claro y naranja discreto).
Genera ilustraciones vectoriales SVG consistentes para todas las expresiones
en recursos/mascota/ y provee un widget reutilizable para la interfaz.
"""

import os
from PySide6 import QtCore, QtSvgWidgets, QtWidgets


EXPRESIONES_VALIDAS = (
    "saludo",
    "pensando",
    "pregunta",
    "esperando",
    "adivinando",
    "celebrando",
    "confundido",
    "aprendiendo",
    "error",
    "despedida",
)


def _svg_perrito(expresion):
    """
    Construye un SVG 2D consistente manteniendo exactamente las mismas proporciones,
    cabeza, orejas, cuerpo, collar naranja y paleta en todas las expresiones.
    """
    # Ojos según expresión
    if expresion == "celebrando":
        ojos = """
        <path d="M 74 96 Q 81 88 88 96" fill="none" stroke="#40382F" stroke-width="3.2" stroke-linecap="round"/>
        <path d="M 112 96 Q 119 88 126 96" fill="none" stroke="#40382F" stroke-width="3.2" stroke-linecap="round"/>
        """
    elif expresion == "pensando":
        ojos = """
        <circle cx="81" cy="95" r="5.5" fill="#40382F"/>
        <circle cx="82.5" cy="92.8" r="2" fill="#FFFDF8"/>
        <circle cx="119" cy="95" r="5.5" fill="#40382F"/>
        <circle cx="120.5" cy="92.8" r="2" fill="#FFFDF8"/>
        <path d="M 73 85 Q 81 82 88 85" fill="none" stroke="#82776A" stroke-width="2.2" stroke-linecap="round"/>
        <path d="M 112 83 Q 119 80 127 84" fill="none" stroke="#82776A" stroke-width="2.2" stroke-linecap="round"/>
        """
    elif expresion == "confundido":
        ojos = """
        <circle cx="81" cy="96" r="5.2" fill="#40382F"/>
        <circle cx="82.5" cy="94.2" r="1.8" fill="#FFFDF8"/>
        <circle cx="119" cy="96" r="6" fill="#40382F"/>
        <circle cx="120.5" cy="94" r="2" fill="#FFFDF8"/>
        <path d="M 73 84 L 88 87" fill="none" stroke="#82776A" stroke-width="2.4" stroke-linecap="round"/>
        <path d="M 112 86 L 127 82" fill="none" stroke="#82776A" stroke-width="2.4" stroke-linecap="round"/>
        """
    elif expresion == "error":
        ojos = """
        <circle cx="81" cy="97" r="5.2" fill="#40382F"/>
        <circle cx="82.5" cy="95.2" r="1.8" fill="#FFFDF8"/>
        <circle cx="119" cy="97" r="5.2" fill="#40382F"/>
        <circle cx="120.5" cy="95.2" r="1.8" fill="#FFFDF8"/>
        <path d="M 73 88 L 88 84" fill="none" stroke="#82776A" stroke-width="2.4" stroke-linecap="round"/>
        <path d="M 127 88 L 112 84" fill="none" stroke="#82776A" stroke-width="2.4" stroke-linecap="round"/>
        """
    else:
        ojos = """
        <circle cx="81" cy="96" r="5.6" fill="#40382F"/>
        <circle cx="83" cy="94" r="2.1" fill="#FFFDF8"/>
        <circle cx="119" cy="96" r="5.6" fill="#40382F"/>
        <circle cx="121" cy="94" r="2.1" fill="#FFFDF8"/>
        """

    # Boca según expresión
    if expresion in ("saludo", "celebrando", "despedida", "aprendiendo"):
        boca = """
        <path d="M 92 117 Q 100 124 108 117" fill="none" stroke="#40382F" stroke-width="2.6" stroke-linecap="round"/>
        <path d="M 96 120 Q 100 127 104 120" fill="#E58B45" opacity="0.85"/>
        """
    elif expresion == "pensando":
        boca = '<path d="M 94 118 Q 101 116 106 119" fill="none" stroke="#40382F" stroke-width="2.5" stroke-linecap="round"/>'
    elif expresion == "confundido":
        boca = '<path d="M 92 119 Q 96 115 100 119 Q 104 123 108 118" fill="none" stroke="#40382F" stroke-width="2.5" stroke-linecap="round"/>'
    elif expresion == "error":
        boca = '<path d="M 93 121 Q 100 115 107 121" fill="none" stroke="#40382F" stroke-width="2.6" stroke-linecap="round"/>'
    else:
        boca = '<path d="M 93 117 Q 100 122 107 117" fill="none" stroke="#40382F" stroke-width="2.5" stroke-linecap="round"/>'

    # Detalle de pata / pose
    if expresion in ("saludo", "despedida"):
        pata_extra = """
        <g transform="translate(142, 134) rotate(-25)">
            <ellipse cx="0" cy="0" rx="10" ry="15" fill="#F7EFE2" stroke="#D8C9B3" stroke-width="2"/>
            <circle cx="-3" cy="-8" r="2.2" fill="#C59B76"/>
            <circle cx="3" cy="-8" r="2.2" fill="#C59B76"/>
        </g>
        """
    elif expresion == "pensando":
        pata_extra = """
        <g transform="translate(120, 128) rotate(18)">
            <ellipse cx="0" cy="0" rx="9" ry="13" fill="#F7EFE2" stroke="#D8C9B3" stroke-width="2"/>
        </g>
        """
    else:
        pata_extra = ""

    # Accesorios discretos por estado (coherentes con la paleta)
    accesorio = ""
    if expresion == "pregunta":
        accesorio = """
        <circle cx="162" cy="44" r="15" fill="#F2DEAA" stroke="#E58B45" stroke-width="2"/>
        <text x="162" y="50" text-anchor="middle" font-family="Segoe UI, Arial" font-size="18" font-weight="bold" fill="#C76B32">?</text>
        """
    elif expresion == "pensando":
        accesorio = """
        <circle cx="154" cy="58" r="4" fill="#F2DEAA" stroke="#D8C9B3" stroke-width="1.5"/>
        <circle cx="163" cy="46" r="6" fill="#F2DEAA" stroke="#D8C9B3" stroke-width="1.5"/>
        <circle cx="174" cy="34" r="9" fill="#FFFDF8" stroke="#E58B45" stroke-width="1.8"/>
        """
    elif expresion == "esperando":
        accesorio = """
        <circle cx="152" cy="48" r="3" fill="#E58B45"/>
        <circle cx="162" cy="48" r="3" fill="#EBCB78"/>
        <circle cx="172" cy="48" r="3" fill="#D8C9B3"/>
        """
    elif expresion == "adivinando":
        accesorio = """
        <circle cx="160" cy="48" r="12" fill="#FFFDF8" stroke="#E58B45" stroke-width="3"/>
        <line x1="168" y1="57" x2="178" y2="67" stroke="#C76B32" stroke-width="4" stroke-linecap="round"/>
        """
    elif expresion == "celebrando":
        accesorio = """
        <path d="M 35 48 L 38 38 L 41 48 L 51 51 L 41 54 L 38 64 L 35 54 L 25 51 Z" fill="#E58B45"/>
        <path d="M 164 42 L 166 34 L 168 42 L 176 44 L 168 46 L 166 54 L 164 46 L 156 44 Z" fill="#EBCB78"/>
        <circle cx="46" cy="30" r="3.5" fill="#7A9B76"/>
        <circle cx="152" cy="28" r="3.5" fill="#E58B45"/>
        """
    elif expresion == "confundido":
        accesorio = """
        <circle cx="162" cy="44" r="14" fill="#EBE3D5" stroke="#82776A" stroke-width="2"/>
        <text x="162" y="50" text-anchor="middle" font-family="Segoe UI, Arial" font-size="16" font-weight="bold" fill="#40382F">¿?</text>
        """
    elif expresion == "aprendiendo":
        accesorio = """
        <circle cx="162" cy="40" r="11" fill="#F2DEAA" stroke="#E58B45" stroke-width="2"/>
        <rect x="158" y="51" width="8" height="5" rx="2" fill="#82776A"/>
        <line x1="162" y1="22" x2="162" y2="26" stroke="#E58B45" stroke-width="2.2" stroke-linecap="round"/>
        <line x1="145" y1="30" x2="149" y2="33" stroke="#E58B45" stroke-width="2.2" stroke-linecap="round"/>
        <line x1="179" y1="30" x2="175" y2="33" stroke="#E58B45" stroke-width="2.2" stroke-linecap="round"/>
        """
    elif expresion == "error":
        accesorio = """
        <circle cx="162" cy="44" r="14" fill="#F9E3DF" stroke="#C87568" stroke-width="2"/>
        <text x="162" y="50" text-anchor="middle" font-family="Segoe UI, Arial" font-size="18" font-weight="bold" fill="#C87568">!</text>
        """
    elif expresion == "despedida":
        accesorio = """
        <path d="M 162 52 C 154 45 150 38 156 34 C 160 31 162 35 162 35 C 162 35 164 31 168 34 C 174 38 170 45 162 52 Z" fill="#E58B45"/>
        """

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" width="200" height="200">
  <!-- Fondo circular suave -->
  <circle cx="100" cy="105" r="82" fill="#EBE3D5" opacity="0.65"/>

  <!-- Cuerpo del perrito -->
  <path d="M 62 175 C 62 142 75 130 100 130 C 125 130 138 142 138 175 Z" fill="#EAD9C1" stroke="#D8C9B3" stroke-width="2"/>
  <!-- Pecho crema -->
  <ellipse cx="100" cy="156" rx="22" ry="20" fill="#FFFDF8"/>

  <!-- Orejas caídas café claro (idénticas proporciones) -->
  <ellipse cx="52" cy="95" rx="16" ry="30" transform="rotate(14 52 95)" fill="#C59B76" stroke="#A87C56" stroke-width="2"/>
  <ellipse cx="148" cy="95" rx="16" ry="30" transform="rotate(-14 148 95)" fill="#C59B76" stroke="#A87C56" stroke-width="2"/>

  <!-- Cabeza -->
  <ellipse cx="100" cy="94" rx="46" ry="42" fill="#F7EFE2" stroke="#D8C9B3" stroke-width="2"/>

  <!-- Mancha cálida café claro alrededor del ojo izquierdo -->
  <ellipse cx="80" cy="93" rx="14" ry="13" fill="#EAD9C1"/>

  <!-- Hocico crema -->
  <ellipse cx="100" cy="112" rx="21" ry="15" fill="#FFFDF8"/>

  <!-- Mejillas suaves -->
  <ellipse cx="68" cy="107" rx="6" ry="3.5" fill="#E58B45" opacity="0.28"/>
  <ellipse cx="132" cy="107" rx="6" ry="3.5" fill="#E58B45" opacity="0.28"/>

  <!-- Ojos -->
  {ojos}

  <!-- Nariz -->
  <ellipse cx="100" cy="106" rx="7.5" ry="5.5" fill="#40382F"/>
  <ellipse cx="98" cy="104.5" rx="2" ry="1.2" fill="#FFFDF8" opacity="0.7"/>

  <!-- Boca -->
  {boca}

  <!-- Collar naranja discreto y placa -->
  <path d="M 71 134 Q 100 144 129 134" fill="none" stroke="#E58B45" stroke-width="7" stroke-linecap="round"/>
  <circle cx="100" cy="144" r="6.5" fill="#EBCB78" stroke="#C76B32" stroke-width="1.5"/>

  <!-- Patitas frontales -->
  <ellipse cx="80" cy="173" rx="11" ry="7" fill="#FFFDF8" stroke="#D8C9B3" stroke-width="1.8"/>
  <ellipse cx="120" cy="173" rx="11" ry="7" fill="#FFFDF8" stroke="#D8C9B3" stroke-width="1.8"/>

  <!-- Pata en movimiento si aplica -->
  {pata_extra}

  <!-- Accesorio de expresión -->
  {accesorio}
</svg>
"""


def generar_recursos_mascota(carpeta="recursos/mascota"):
    """Genera los 10 archivos SVG de la mascota en disco si no existen o los actualiza."""
    os.makedirs(carpeta, exist_ok=True)
    rutas = {}
    for exp in EXPRESIONES_VALIDAS:
        ruta = os.path.join(carpeta, f"{exp}.svg")
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(_svg_perrito(exp))
        rutas[exp] = ruta
    return rutas


class WidgetMascota(QtWidgets.QWidget):
    """Widget reutilizable que muestra al perrito DECODI con la expresión actual."""

    def __init__(self, expresion="saludo", tamano=120, carpeta="recursos/mascota", parent=None):
        super().__init__(parent)
        self.carpeta = carpeta
        generar_recursos_mascota(self.carpeta)

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setAlignment(QtCore.Qt.AlignCenter)

        self.visor_svg = QtSvgWidgets.QSvgWidget()
        self.visor_svg.setFixedSize(tamano, tamano)
        self.visor_svg.setStyleSheet("background: transparent;")
        layout.addWidget(self.visor_svg)

        self.establecer_expresion(expresion)

    def establecer_expresion(self, expresion):
        """Cambia la ilustración de la mascota manteniendo su diseño consistente."""
        if expresion not in EXPRESIONES_VALIDAS:
            expresion = "saludo"
        ruta = os.path.join(self.carpeta, f"{expresion}.svg")
        if not os.path.exists(ruta):
            generar_recursos_mascota(self.carpeta)
        self.visor_svg.load(ruta)
        self.expresion_actual = expresion
