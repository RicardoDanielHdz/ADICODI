"""
Módulo del Laboratorio de DECODI.
Integra:
- Editor de código cálido inspirado en VS Code (números de línea, indentación, resaltado de sintaxis).
- Intérprete seguro (sin eval/exec).
- Visualizador en tiempo real conectado a las clases reales.
- Controles de ejecución (Ejecutar, Pausar/Continuar, Siguiente paso, Limpiar, Reiniciar).
- Consola limpia de resultados y panel educativo breve.
"""

import re
from PySide6 import QtCore, QtGui, QtWidgets

from arbol_busqueda import ArbolBinarioBusqueda
from cola import Cola
from interprete import InterpreteSeguro
from lista_enlazada import ListaEnlazada
from mascota import WidgetMascota
from pila import Pila
from tabla_hash import TablaHash
from temas import COLORES
from visualizador import VisualizadorLaboratorio


INFO_ESTRUCTURAS = {
    "Árbol Binario de Búsqueda": {
        "objeto": "arbol",
        "que_es": "Estructura jerárquica donde cada nodo tiene como máximo dos hijos: los menores a la izquierda y los mayores a la derecha.",
        "como_funciona": "Cada comparación descarta la mitad del subárbol restante, facilitando búsquedas y recorridos ordenados.",
        "para_que": "Búsqueda rápida, diccionarios ordenados, índices y organización jerárquica de datos.",
        "operaciones": "insertar(v), buscar(v), eliminar(v), inorden(), preorden(), postorden(), por_niveles()",
        "complejidad": "Búsqueda/Inserción/Eliminación: O(h) (O(log n) balanceado, O(n) si degenera en línea).",
        "ejemplo": (
            "arbol.insertar(15)\n"
            "arbol.insertar(10)\n"
            "arbol.insertar(20)\n"
            "arbol.insertar(8)\n"
            "arbol.buscar(10)\n"
            "arbol.inorden()"
        ),
    },
    "Pila": {
        "objeto": "pila",
        "que_es": "Estructura lineal que sigue el principio LIFO (Last In, First Out): el último elemento en entrar es el primero en salir.",
        "como_funciona": "Todas las inserciones y retiros ocurren únicamente por un extremo llamado cima (top).",
        "para_que": "Historial de navegación, deshacer cambios (Ctrl+Z), evaluación de expresiones y pila de llamadas.",
        "operaciones": "push(v), pop(), peek(), is_empty(), mostrar()",
        "complejidad": "push: O(1) | pop: O(1) | peek: O(1) | is_empty: O(1).",
        "ejemplo": (
            "pila.push(10)\n"
            "pila.push(20)\n"
            "pila.push(30)\n"
            "pila.peek()\n"
            "pila.pop()"
        ),
    },
    "Cola": {
        "objeto": "cola",
        "que_es": "Estructura lineal que sigue el principio FIFO (First In, First Out): el primero en entrar es el primero en salir.",
        "como_funciona": "Los elementos entran por el final (enqueue) y salen por el frente (dequeue).",
        "para_que": "Turnos de atención, colas de impresión, buffers de datos y recorrido por niveles (BFS).",
        "operaciones": "enqueue(v), dequeue(), peek(), is_empty(), mostrar()",
        "complejidad": "enqueue: O(1) | dequeue: O(1) | peek: O(1).",
        "ejemplo": (
            "cola.enqueue(10)\n"
            "cola.enqueue(20)\n"
            "cola.enqueue(30)\n"
            "cola.peek()\n"
            "cola.dequeue()"
        ),
    },
    "Lista Enlazada": {
        "objeto": "lista",
        "que_es": "Colección dinámica formada por nodos donde cada nodo guarda un valor y una referencia al siguiente.",
        "como_funciona": "Los nodos no ocupan memoria contigua; se enlazan mediante punteros desde la cabeza hasta None.",
        "para_que": "Inserciones dinámicas sin redimensionar arreglos y base para pilas, colas y tablas hash.",
        "operaciones": "insertar_inicio(v), insertar_final(v), insertar_en(pos, v), buscar(v), eliminar(v), recorrer()",
        "complejidad": "insertar_inicio: O(1) | insertar_final/buscar/eliminar: O(n).",
        "ejemplo": (
            "lista.insertar_inicio(10)\n"
            "lista.insertar_final(20)\n"
            "lista.insertar_final(30)\n"
            "lista.buscar(20)\n"
            "lista.eliminar(10)\n"
            "lista.recorrer()"
        ),
    },
    "Tabla Hash": {
        "objeto": "tabla",
        "que_es": "Estructura asociativa que guarda pares (clave, valor) usando una función hash para calcular su posición.",
        "como_funciona": "Convierte la clave en un índice de cubeta. Si dos claves caen en el mismo índice (colisión), se encadenan en una lista.",
        "para_que": "Diccionarios, cachés, indexación rápida y conteo de frecuencias.",
        "operaciones": "insertar(clave, valor), buscar(clave), eliminar(clave), mostrar()",
        "complejidad": "Promedio: O(1) | Peor caso con muchas colisiones: O(n).",
        "ejemplo": (
            'tabla.insertar("nombre", "Ana")\n'
            'tabla.insertar("edad", 20)\n'
            'tabla.insertar("carrera", "Sistemas")\n'
            'tabla.buscar("nombre")\n'
            "tabla.mostrar()"
        ),
    },
}


class ResaltadorSintaxis(QtGui.QSyntaxHighlighter):
    """Coloreado de sintaxis con tonos cálidos coherentes con la estética de DECODI."""

    def __init__(self, documento):
        super().__init__(documento)
        self.reglas = []

        # Palabras reservadas / objetos permitidos -> naranja terracota
        fmt_reservada = QtGui.QTextCharFormat()
        fmt_reservada.setForeground(QtGui.QColor("#C76B32"))
        fmt_reservada.setFontWeight(QtGui.QFont.Bold)
        for palabra in ("arbol", "pila", "cola", "lista", "tabla", "True", "False"):
            self.reglas.append((re.compile(rf"\b{palabra}\b"), fmt_reservada))

        # Métodos -> naranja principal
        fmt_metodo = QtGui.QTextCharFormat()
        fmt_metodo.setForeground(QtGui.QColor("#D97A34"))
        fmt_metodo.setFontWeight(QtGui.QFont.Bold)
        self.reglas.append((re.compile(r"\.([a-zA-Z_][a-zA-Z0-9_]*)\s*(?=\()"), fmt_metodo))

        # Números -> verde suave
        fmt_numero = QtGui.QTextCharFormat()
        fmt_numero.setForeground(QtGui.QColor("#5E8259"))
        self.reglas.append((re.compile(r"\b-?\d+(\.\d+)?\b"), fmt_numero))

        # Cadenas -> amarillo oscuro
        fmt_cadena = QtGui.QTextCharFormat()
        fmt_cadena.setForeground(QtGui.QColor("#9E7627"))
        self.reglas.append((re.compile(r'"[^"]*"|\'[^\']*\''), fmt_cadena))

        # Comentarios -> gris cálido
        fmt_comentario = QtGui.QTextCharFormat()
        fmt_comentario.setForeground(QtGui.QColor("#82776A"))
        fmt_comentario.setFontItalic(True)
        self.reglas.append((re.compile(r"#[^\n]*"), fmt_comentario))

    def highlightBlock(self, texto):
        for patron, formato in self.reglas:
            for coincidencia in patron.finditer(texto):
                if coincidencia.lastindex:
                    inicio, fin = coincidencia.span(1)
                else:
                    inicio, fin = coincidencia.span()
                self.setFormat(inicio, fin - inicio, formato)


class AreaNumerosLinea(QtWidgets.QWidget):
    """Margen izquierdo del editor que muestra los números de línea."""

    def __init__(self, editor):
        super().__init__(editor)
        self.editor = editor

    def sizeHint(self):
        return QtCore.QSize(self.editor.ancho_area_numeros(), 0)

    def paintEvent(self, event):
        self.editor.pintar_area_numeros(event)


class EditorCodigo(QtWidgets.QPlainTextEdit):
    """Editor de código sencillo con números de línea, tabulación de 4 espacios y resaltado."""

    def __init__(self, parent=None):
        super().__init__(parent)
        fuente = QtGui.QFont("Consolas", 11)
        fuente.setStyleHint(QtGui.QFont.Monospace)
        self.setFont(fuente)
        self.setTabStopDistance(QtGui.QFontMetricsF(fuente).horizontalAdvance(" ") * 4)
        self.setStyleSheet(
            f"""
            QPlainTextEdit {{
                background-color: #FFFDF8;
                color: {COLORES['texto_principal']};
                border: 1px solid {COLORES['beige_oscuro']};
                border-radius: 10px;
                padding: 6px 6px 6px 2px;
                selection-background-color: {COLORES['amarillo_pastel']};
            }}
            """
        )

        self.area_numeros = AreaNumerosLinea(self)
        self.resaltador = ResaltadorSintaxis(self.document())

        self.blockCountChanged.connect(self.actualizar_ancho_area_numeros)
        self.updateRequest.connect(self.actualizar_area_numeros)
        self.actualizar_ancho_area_numeros(0)

    def ancho_area_numeros(self):
        digitos = len(str(max(1, self.blockCount())))
        return 14 + self.fontMetrics().horizontalAdvance("9") * digitos

    def actualizar_ancho_area_numeros(self, _):
        self.setViewportMargins(self.ancho_area_numeros(), 0, 0, 0)

    def actualizar_area_numeros(self, rect, dy):
        if dy:
            self.area_numeros.scroll(0, dy)
        else:
            self.area_numeros.update(0, rect.y(), self.area_numeros.width(), rect.height())
        if rect.contains(self.viewport().rect()):
            self.actualizar_ancho_area_numeros(0)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        cr = self.contentsRect()
        self.area_numeros.setGeometry(
            QtCore.QRect(cr.left(), cr.top(), self.ancho_area_numeros(), cr.height())
        )

    def pintar_area_numeros(self, event):
        painter = QtGui.QPainter(self.area_numeros)
        painter.fillRect(event.rect(), QtGui.QColor(COLORES["fondo_secundario"]))

        bloque = self.firstVisibleBlock()
        numero = bloque.blockNumber()
        top = round(self.blockBoundingGeometry(bloque).translated(self.contentOffset()).top())
        bottom = top + round(self.blockBoundingRect(bloque).height())

        while bloque.isValid() and top <= event.rect().bottom():
            if bloque.isVisible() and bottom >= event.rect().top():
                painter.setPen(QtGui.QColor(COLORES["texto_secundario"]))
                painter.drawText(
                    0,
                    top,
                    self.area_numeros.width() - 6,
                    self.fontMetrics().height(),
                    QtCore.Qt.AlignRight,
                    str(numero + 1),
                )
            bloque = bloque.next()
            top = bottom
            bottom = top + round(self.blockBoundingRect(bloque).height())

    def keyPressEvent(self, event):
        if event.key() == QtCore.Qt.Key_Tab:
            self.insertPlainText("    ")
            return
        super().keyPressEvent(event)


class PaginaLaboratorio(QtWidgets.QWidget):
    """Página completa del Laboratorio interactivo de estructuras de datos."""

    def __init__(self, gestor_progreso, parent=None):
        super().__init__(parent)
        self.gestor_progreso = gestor_progreso
        self.interprete = InterpreteSeguro()

        # Instancias reales independientes de las estructuras
        self.estructuras = {
            "Árbol Binario de Búsqueda": ArbolBinarioBusqueda(),
            "Pila": Pila(),
            "Cola": Cola(),
            "Lista Enlazada": ListaEnlazada(),
            "Tabla Hash": TablaHash(capacidad=8),
        }
        self.estructura_actual = "Árbol Binario de Búsqueda"

        # Estado de ejecución paso a paso
        self._cola_lineas = []
        self._pasos_pendientes = []
        self._pausado = False
        self._timer = QtCore.QTimer(self)
        self._timer.timeout.connect(self._tick_ejecucion)

        self._construir_ui()
        self.seleccionar_estructura(self.estructura_actual, cargar_ejemplo=True)

    def _construir_ui(self):
        layout_principal = QtWidgets.QVBoxLayout(self)
        layout_principal.setContentsMargins(18, 16, 18, 16)
        layout_principal.setSpacing(12)

        # Barra superior: título + selector de estructura + controles de ejecución
        barra_sup = QtWidgets.QHBoxLayout()
        barra_sup.setSpacing(10)

        titulo = QtWidgets.QLabel("Laboratorio de Estructuras")
        titulo.setStyleSheet("font-size: 20px; font-weight: 700;")
        barra_sup.addWidget(titulo)

        barra_sup.addStretch()

        lbl_est = QtWidgets.QLabel("Estructura:")
        lbl_est.setStyleSheet(f"color: {COLORES['texto_secundario']}; font-weight: 600;")
        barra_sup.addWidget(lbl_est)

        self.combo_estructura = QtWidgets.QComboBox()
        self.combo_estructura.addItems(list(self.estructuras.keys()))
        self.combo_estructura.setMinimumWidth(210)
        self.combo_estructura.currentTextChanged.connect(
            lambda nombre: self.seleccionar_estructura(nombre, cargar_ejemplo=True)
        )
        barra_sup.addWidget(self.combo_estructura)

        self.btn_explicacion = QtWidgets.QPushButton("Ver guía")
        self.btn_explicacion.setObjectName("BotonSecundario")
        self.btn_explicacion.setCheckable(True)
        self.btn_explicacion.setChecked(True)
        self.btn_explicacion.toggled.connect(self._alternar_guia)
        barra_sup.addWidget(self.btn_explicacion)

        layout_principal.addLayout(barra_sup)

        # Panel educativo breve (colapsable)
        self.tarjeta_guia = QtWidgets.QFrame()
        self.tarjeta_guia.setObjectName("TarjetaDestacada")
        guia_layout = QtWidgets.QHBoxLayout(self.tarjeta_guia)
        guia_layout.setContentsMargins(14, 10, 14, 10)
        guia_layout.setSpacing(12)

        self.mascota_lab = WidgetMascota(expresion="aprendiendo", tamano=62)
        guia_layout.addWidget(self.mascota_lab)

        self.lbl_guia = QtWidgets.QLabel()
        self.lbl_guia.setWordWrap(True)
        self.lbl_guia.setStyleSheet("font-size: 12px; line-height: 1.35;")
        guia_layout.addWidget(self.lbl_guia, 1)

        layout_principal.addWidget(self.tarjeta_guia)

        # Área central dividida: izquierda (Editor + Consola), derecha (Visualizador)
        splitter_h = QtWidgets.QSplitter(QtCore.Qt.Horizontal)
        splitter_h.setChildrenCollapsible(False)

        # Panel izquierdo
        panel_izq = QtWidgets.QWidget()
        izq_layout = QtWidgets.QVBoxLayout(panel_izq)
        izq_layout.setContentsMargins(0, 0, 6, 0)
        izq_layout.setSpacing(8)

        # Botonera del editor
        botones_editor = QtWidgets.QHBoxLayout()
        botones_editor.setSpacing(6)

        self.btn_ejecutar = QtWidgets.QPushButton("▶ Ejecutar")
        self.btn_ejecutar.setObjectName("BotonPrincipal")
        self.btn_ejecutar.clicked.connect(self.ejecutar_todo)
        botones_editor.addWidget(self.btn_ejecutar)

        self.btn_pausar = QtWidgets.QPushButton("Pausar")
        self.btn_pausar.setObjectName("BotonSecundario")
        self.btn_pausar.setEnabled(False)
        self.btn_pausar.clicked.connect(self.alternar_pausa)
        botones_editor.addWidget(self.btn_pausar)

        self.btn_paso = QtWidgets.QPushButton("Siguiente paso")
        self.btn_paso.setObjectName("BotonSecundario")
        self.btn_paso.clicked.connect(self.ejecutar_siguiente_paso)
        botones_editor.addWidget(self.btn_paso)

        self.btn_limpiar = QtWidgets.QPushButton("Limpiar")
        self.btn_limpiar.setObjectName("BotonSecundario")
        self.btn_limpiar.clicked.connect(self.limpiar_editor_y_consola)
        botones_editor.addWidget(self.btn_limpiar)

        self.btn_reiniciar = QtWidgets.QPushButton("Reiniciar")
        self.btn_reiniciar.setObjectName("BotonSecundario")
        self.btn_reiniciar.clicked.connect(self.reiniciar_estructura)
        botones_editor.addWidget(self.btn_reiniciar)

        self.btn_guardar_ej = QtWidgets.QPushButton("Guardar")
        self.btn_guardar_ej.setObjectName("BotonSecundario")
        self.btn_guardar_ej.setToolTip("Guardar este código como ejemplo en Mis estructuras")
        self.btn_guardar_ej.clicked.connect(self.guardar_ejemplo_actual)
        botones_editor.addWidget(self.btn_guardar_ej)

        izq_layout.addLayout(botones_editor)

        splitter_v = QtWidgets.QSplitter(QtCore.Qt.Vertical)
        splitter_v.setChildrenCollapsible(False)

        self.editor = EditorCodigo()
        self.editor.setMinimumHeight(180)
        splitter_v.addWidget(self.editor)

        # Consola limpia
        cont_consola = QtWidgets.QFrame()
        cont_consola.setObjectName("Tarjeta")
        cons_layout = QtWidgets.QVBoxLayout(cont_consola)
        cons_layout.setContentsMargins(10, 8, 10, 8)
        cons_layout.setSpacing(4)

        lbl_cons = QtWidgets.QLabel("Consola de resultados y explicaciones")
        lbl_cons.setStyleSheet(f"font-weight: 700; font-size: 12px; color: {COLORES['texto_secundario']};")
        cons_layout.addWidget(lbl_cons)

        self.consola = QtWidgets.QTextEdit()
        self.consola.setReadOnly(True)
        self.consola.setFont(QtGui.QFont("Consolas", 10))
        self.consola.setStyleSheet(
            f"""
            QTextEdit {{
                background-color: #FAF6EE;
                border: none;
                color: {COLORES['texto_principal']};
            }}
            """
        )
        cons_layout.addWidget(self.consola)
        splitter_v.addWidget(cont_consola)
        splitter_v.setSizes([320, 200])

        izq_layout.addWidget(splitter_v, 1)
        splitter_h.addWidget(panel_izq)

        # Panel derecho: Visualizador en tiempo real
        panel_der = QtWidgets.QFrame()
        panel_der.setObjectName("Tarjeta")
        der_layout = QtWidgets.QVBoxLayout(panel_der)
        der_layout.setContentsMargins(12, 10, 12, 12)
        der_layout.setSpacing(8)

        vis_header = QtWidgets.QHBoxLayout()
        self.lbl_vis_titulo = QtWidgets.QLabel("Visualización en tiempo real")
        self.lbl_vis_titulo.setStyleSheet("font-weight: 700; font-size: 14px;")
        vis_header.addWidget(self.lbl_vis_titulo)
        vis_header.addStretch()

        btn_zoom_in = QtWidgets.QPushButton("+")
        btn_zoom_in.setObjectName("BotonSecundario")
        btn_zoom_in.setFixedWidth(34)
        btn_zoom_out = QtWidgets.QPushButton("-")
        btn_zoom_out.setObjectName("BotonSecundario")
        btn_zoom_out.setFixedWidth(34)
        btn_centrar = QtWidgets.QPushButton("Centrar")
        btn_centrar.setObjectName("BotonSecundario")

        vis_header.addWidget(btn_zoom_in)
        vis_header.addWidget(btn_zoom_out)
        vis_header.addWidget(btn_centrar)
        der_layout.addLayout(vis_header)

        self.visualizador = VisualizadorLaboratorio()
        der_layout.addWidget(self.visualizador, 1)

        self.lbl_estado_paso = QtWidgets.QLabel("Listo para ejecutar instrucciones.")
        self.lbl_estado_paso.setWordWrap(True)
        self.lbl_estado_paso.setStyleSheet(
            f"background-color: {COLORES['fondo_secundario']}; padding: 8px 10px; border-radius: 8px; font-size: 12px;"
        )
        der_layout.addWidget(self.lbl_estado_paso)

        btn_zoom_in.clicked.connect(self.visualizador.acercar)
        btn_zoom_out.clicked.connect(self.visualizador.alejar)
        btn_centrar.clicked.connect(self.visualizador.centrar)

        splitter_h.addWidget(panel_der)
        splitter_h.setSizes([470, 560])

        layout_principal.addWidget(splitter_h, 1)

    def _alternar_guia(self, visible):
        self.tarjeta_guia.setVisible(visible)
        self.btn_explicacion.setText("Ocultar guía" if visible else "Ver guía")

    def aplicar_configuracion(self):
        cfg = self.gestor_progreso.obtener_configuracion()
        mostrar = cfg.get("mostrar_explicaciones", True)
        self.btn_explicacion.setChecked(mostrar)
        self.tarjeta_guia.setVisible(mostrar)

    def seleccionar_estructura(self, nombre, cargar_ejemplo=False, codigo_personalizado=None):
        """Cambia la estructura activa, actualiza la guía y redibuja el visualizador."""
        self._detener_animacion()
        self.estructura_actual = nombre
        if self.combo_estructura.currentText() != nombre:
            self.combo_estructura.blockSignals(True)
            self.combo_estructura.setCurrentText(nombre)
            self.combo_estructura.blockSignals(False)

        info = INFO_ESTRUCTURAS[nombre]
        self.lbl_guia.setText(
            f"<b>{nombre}</b> — {info['que_es']} "
            f"<br><b>Cómo funciona:</b> {info['como_funciona']} "
            f"<b>Para qué sirve:</b> {info['para_que']}"
            f"<br><b>Operaciones:</b> <code>{info['operaciones']}</code> | "
            f"<b>Complejidad:</b> {info['complejidad']}"
        )
        self.lbl_vis_titulo.setText(f"Visualización en tiempo real: {nombre}")

        if codigo_personalizado is not None:
            self.editor.setPlainText(codigo_personalizado)
        elif cargar_ejemplo:
            guardado = self.gestor_progreso.obtener_ejemplo_guardado(nombre)
            self.editor.setPlainText(guardado if guardado else info["ejemplo"])

        self.mascota_lab.establecer_expresion("aprendiendo")
        self.visualizador.dibujar_estructura(nombre, self.estructuras[nombre])

    def _escribir_consola(self, texto, color=None):
        color = color or COLORES["texto_principal"]
        cursor = self.consola.textCursor()
        cursor.movePosition(QtGui.QTextCursor.End)
        fmt = QtGui.QTextCharFormat()
        fmt.setForeground(QtGui.QColor(color))
        cursor.insertText(texto + "\n", fmt)
        self.consola.setTextCursor(cursor)
        self.consola.ensureCursorVisible()

    def _detener_animacion(self):
        self._timer.stop()
        self._cola_lineas = []
        self._pasos_pendientes = []
        self._pausado = False
        self.btn_pausar.setEnabled(False)
        self.btn_pausar.setText("Pausar")

    def ejecutar_todo(self):
        """Reinicia el estado de reproducción y ejecuta todas las instrucciones del editor."""
        self._detener_animacion()
        lineas = [ln for ln in self.editor.toPlainText().splitlines() if ln.strip() and not ln.strip().startswith("#")]
        if not lineas:
            self._escribir_consola("No hay instrucciones para ejecutar.", COLORES["texto_secundario"])
            return

        self._cola_lineas = lineas
        self._pausado = False
        self.btn_pausar.setEnabled(True)
        self.btn_pausar.setText("Pausar")
        self._tick_ejecucion()
        self._timer.start(self.gestor_progreso.obtener_intervalo_ms())

    def alternar_pausa(self):
        if not self._cola_lineas and not self._pasos_pendientes:
            return
        self._pausado = not self._pausado
        if self._pausado:
            self._timer.stop()
            self.btn_pausar.setText("Continuar")
            self.mascota_lab.establecer_expresion("esperando")
            self.lbl_estado_paso.setText("Ejecución en pausa. Usa 'Continuar' o 'Siguiente paso'.")
        else:
            self.btn_pausar.setText("Pausar")
            self._timer.start(self.gestor_progreso.obtener_intervalo_ms())

    def ejecutar_siguiente_paso(self):
        """Ejecuta una sola instrucción o un paso visual a la vez."""
        if not self._cola_lineas and not self._pasos_pendientes:
            lineas = [ln for ln in self.editor.toPlainText().splitlines() if ln.strip() and not ln.strip().startswith("#")]
            if not lineas:
                self._escribir_consola("No hay instrucciones para ejecutar.", COLORES["texto_secundario"])
                return
            self._cola_lineas = lineas
            self._pausado = True
            self.btn_pausar.setEnabled(True)
            self.btn_pausar.setText("Continuar")

        self._tick_ejecucion()

    def _tick_ejecucion(self):
        """Procesa el siguiente paso visual o la siguiente instrucción de la cola."""
        instancia = self.estructuras[self.estructura_actual]

        if self._pasos_pendientes:
            paso = self._pasos_pendientes.pop(0)
            desc = paso.get("descripcion", "")
            self.lbl_estado_paso.setText(desc)
            self._escribir_consola(f"   ↳ {desc}", COLORES["texto_secundario"])
            self.visualizador.dibujar_estructura(self.estructura_actual, instancia, resaltado=paso)
            return

        if not self._cola_lineas:
            self._detener_animacion()
            self.visualizador.dibujar_estructura(self.estructura_actual, instancia)
            self.lbl_estado_paso.setText("Ejecución completada.")
            return

        linea = self._cola_lineas.pop(0)
        try:
            res = self.interprete.ejecutar_linea(linea, self.estructura_actual, instancia)
            if res is None:
                return
            self.gestor_progreso.registrar_operacion_lab(self.estructura_actual, linea.strip())

            color = COLORES["verde_exito"] if res.get("exito", True) else COLORES["rojo_error"]
            self._escribir_consola(f"> {linea.strip()}", COLORES["naranja_oscuro"])
            self._escribir_consola(f"  {res['mensaje']}", color)

            if res.get("exito", True):
                self.mascota_lab.establecer_expresion("celebrando")
            else:
                self.mascota_lab.establecer_expresion("error")

            pasos = res.get("pasos", [])
            if pasos:
                self._pasos_pendientes = list(pasos)
                primer_paso = self._pasos_pendientes.pop(0)
                self.lbl_estado_paso.setText(primer_paso.get("descripcion", res["mensaje"]))
                self.visualizador.dibujar_estructura(self.estructura_actual, instancia, resaltado=primer_paso)
            else:
                self.visualizador.dibujar_estructura(self.estructura_actual, instancia)

        except ValueError as err:
            self._detener_animacion()
            self.mascota_lab.establecer_expresion("error")
            self._escribir_consola(f"> {linea.strip()}", COLORES["naranja_oscuro"])
            self._escribir_consola(f"  Error: {err}", COLORES["rojo_error"])
            self.lbl_estado_paso.setText(f"Error: {err}")

    def limpiar_editor_y_consola(self):
        self._detener_animacion()
        self.editor.clear()
        self.consola.clear()
        self.lbl_estado_paso.setText("Editor y consola limpios.")

    def reiniciar_estructura(self):
        self._detener_animacion()
        self.estructuras[self.estructura_actual].reiniciar()
        self.visualizador.dibujar_estructura(self.estructura_actual, self.estructuras[self.estructura_actual])
        self._escribir_consola(f"[{self.estructura_actual}] Estructura reiniciada.", COLORES["naranja_oscuro"])
        self.lbl_estado_paso.setText(f"{self.estructura_actual} reiniciada.")
        self.mascota_lab.establecer_expresion("saludo")

    def guardar_ejemplo_actual(self):
        codigo = self.editor.toPlainText().strip()
        if not codigo:
            return
        self.gestor_progreso.guardar_ejemplo(self.estructura_actual, codigo)
        self._escribir_consola(f"Ejemplo guardado para {self.estructura_actual}.", COLORES["verde_exito"])
