"""
Interfaz gráfica principal de DECODI en PySide6.
Incluye la navegación lateral y las 6 secciones:
Inicio, Adivinador (con panel lateral desplegable del árbol),
Laboratorio, Mis estructuras, Estadísticas y Configuración.
"""

from PySide6 import QtCore, QtGui, QtWidgets

from arbol_decisiones import ArbolDecisiones
from estadisticas import GestorProgreso
from juego import MotorAdivinador
from laboratorio import INFO_ESTRUCTURAS, PaginaLaboratorio
from mascota import WidgetMascota
from temas import COLORES, ESTILO_GLOBAL
from visualizador import VisualizadorArbolDecisiones


def _aplicar_sombra(widget):
    """Aplica una sombra muy discreta a las tarjetas principales."""
    sombra = QtWidgets.QGraphicsDropShadowEffect(widget)
    sombra.setBlurRadius(16)
    sombra.setOffset(0, 3)
    sombra.setColor(QtGui.QColor(64, 56, 47, 22))
    widget.setGraphicsEffect(sombra)


class PaginaInicio(QtWidgets.QWidget):
    """Panel de bienvenida de DECODI con accesos directos, progreso y actividad reciente."""

    ir_a_seccion = QtCore.Signal(str)
    abrir_estructura_lab = QtCore.Signal(str)

    def __init__(self, gestor_progreso, arbol_decisiones, parent=None):
        super().__init__(parent)
        self.gestor_progreso = gestor_progreso
        self.arbol = arbol_decisiones
        self._construir_ui()

    def _construir_ui(self):
        scroll = QtWidgets.QScrollArea(self)
        scroll.setWidgetResizable(True)
        contenedor = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(contenedor)
        layout.setContentsMargins(24, 20, 24, 24)
        layout.setSpacing(18)

        # Tarjeta de bienvenida con mascota
        hero = QtWidgets.QFrame()
        hero.setObjectName("TarjetaDestacada")
        _aplicar_sombra(hero)
        hero_layout = QtWidgets.QHBoxLayout(hero)
        hero_layout.setContentsMargins(22, 18, 22, 18)
        hero_layout.setSpacing(20)

        self.mascota = WidgetMascota(expresion="saludo", tamano=118)
        hero_layout.addWidget(self.mascota)

        texto_col = QtWidgets.QVBoxLayout()
        texto_col.setSpacing(6)
        titulo = QtWidgets.QLabel("Bienvenido a ADICODI")
        titulo.setStyleSheet("font-size: 26px; font-weight: 800;")
        desc = QtWidgets.QLabel(
            "Tu laboratorio interactivo para comprender estructuras de datos y conceptos de programación. "
            "Juega con el Adivinador basado en árbol binario de decisiones o experimenta en tiempo real "
            "con pilas, colas, listas enlazadas, árboles de búsqueda y tablas hash."
        )
        desc.setWordWrap(True)
        desc.setStyleSheet(f"color: {COLORES['texto_secundario']}; font-size: 13.5px;")
        texto_col.addWidget(titulo)
        texto_col.addWidget(desc)

        acciones = QtWidgets.QHBoxLayout()
        acciones.setSpacing(10)
        btn_adiv = QtWidgets.QPushButton("Jugar al Adivinador")
        btn_adiv.setObjectName("BotonPrincipal")
        btn_adiv.clicked.connect(lambda: self.ir_a_seccion.emit("Adivinador"))

        btn_lab = QtWidgets.QPushButton("Abrir Laboratorio")
        btn_lab.setObjectName("BotonSecundario")
        btn_lab.clicked.connect(lambda: self.ir_a_seccion.emit("Laboratorio"))

        acciones.addWidget(btn_adiv)
        acciones.addWidget(btn_lab)
        acciones.addStretch()
        texto_col.addSpacing(4)
        texto_col.addLayout(acciones)

        hero_layout.addLayout(texto_col, 1)
        layout.addWidget(hero)

        # Resumen rápido de progreso
        lbl_prog = QtWidgets.QLabel("Tu progreso actual")
        lbl_prog.setStyleSheet("font-size: 16px; font-weight: 700;")
        layout.addWidget(lbl_prog)

        fila_metricas = QtWidgets.QHBoxLayout()
        fila_metricas.setSpacing(14)
        self.card_partidas = self._crear_tarjeta_metrica("Partidas jugadas", "0")
        self.card_conceptos = self._crear_tarjeta_metrica("Conceptos en el árbol", "0")
        self.card_ops = self._crear_tarjeta_metrica("Operaciones en Laboratorio", "0")
        fila_metricas.addWidget(self.card_partidas)
        fila_metricas.addWidget(self.card_conceptos)
        fila_metricas.addWidget(self.card_ops)
        layout.addLayout(fila_metricas)

        # Fila inferior: Estructuras disponibles + Actividad reciente
        fila_inf = QtWidgets.QHBoxLayout()
        fila_inf.setSpacing(16)

        # Estructuras disponibles
        tarjeta_est = QtWidgets.QFrame()
        tarjeta_est.setObjectName("Tarjeta")
        est_layout = QtWidgets.QVBoxLayout(tarjeta_est)
        est_layout.setContentsMargins(16, 14, 16, 14)
        est_layout.setSpacing(8)
        lbl_est = QtWidgets.QLabel("Estructuras de datos disponibles")
        lbl_est.setStyleSheet("font-size: 15px; font-weight: 700;")
        est_layout.addWidget(lbl_est)

        for nombre_est, info in INFO_ESTRUCTURAS.items():
            fila = QtWidgets.QHBoxLayout()
            lbl = QtWidgets.QLabel(f"<b>{nombre_est}</b> <span style='color:{COLORES['texto_secundario']}'>({info['objeto']})</span>")
            btn = QtWidgets.QPushButton("Explorar")
            btn.setObjectName("BotonSecundario")
            btn.setFixedWidth(92)
            btn.clicked.connect(lambda _, n=nombre_est: self.abrir_estructura_lab.emit(n))
            fila.addWidget(lbl, 1)
            fila.addWidget(btn)
            est_layout.addLayout(fila)

        est_layout.addStretch()
        fila_inf.addWidget(tarjeta_est, 1)

        # Actividad reciente
        tarjeta_act = QtWidgets.QFrame()
        tarjeta_act.setObjectName("Tarjeta")
        act_layout = QtWidgets.QVBoxLayout(tarjeta_act)
        act_layout.setContentsMargins(16, 14, 16, 14)
        act_layout.setSpacing(8)
        lbl_act = QtWidgets.QLabel("Actividad reciente")
        lbl_act.setStyleSheet("font-size: 15px; font-weight: 700;")
        act_layout.addWidget(lbl_act)

        self.lista_actividad = QtWidgets.QListWidget()
        self.lista_actividad.setStyleSheet(
            f"QListWidget {{ border: none; background: transparent; color: {COLORES['texto_principal']}; }}"
            "QListWidget::item { padding: 5px 2px; }"
        )
        act_layout.addWidget(self.lista_actividad)
        fila_inf.addWidget(tarjeta_act, 1)

        layout.addLayout(fila_inf)
        layout.addStretch()

        scroll.setWidget(contenedor)
        raiz = QtWidgets.QVBoxLayout(self)
        raiz.setContentsMargins(0, 0, 0, 0)
        raiz.addWidget(scroll)

    def _crear_tarjeta_metrica(self, titulo, valor):
        card = QtWidgets.QFrame()
        card.setObjectName("Tarjeta")
        _aplicar_sombra(card)
        lay = QtWidgets.QVBoxLayout(card)
        lay.setContentsMargins(16, 14, 16, 14)
        lbl_val = QtWidgets.QLabel(valor)
        lbl_val.setObjectName("ValorMetrica")
        lbl_val.setStyleSheet(f"font-size: 24px; font-weight: 800; color: {COLORES['naranja_oscuro']};")
        lbl_tit = QtWidgets.QLabel(titulo)
        lbl_tit.setStyleSheet(f"color: {COLORES['texto_secundario']}; font-size: 12.5px;")
        lay.addWidget(lbl_val)
        lay.addWidget(lbl_tit)
        return card

    def actualizar(self):
        res = self.gestor_progreso.obtener_resumen()
        self.card_partidas.findChild(QtWidgets.QLabel, "ValorMetrica").setText(str(res["partidas_realizadas"]))
        self.card_conceptos.findChild(QtWidgets.QLabel, "ValorMetrica").setText(str(self.arbol.contar_conceptos()))
        self.card_ops.findChild(QtWidgets.QLabel, "ValorMetrica").setText(str(res["operaciones_ejecutadas"]))

        self.lista_actividad.clear()
        actividades = self.gestor_progreso.obtener_actividad_reciente()
        if not actividades:
            self.lista_actividad.addItem("Aún no hay actividad registrada. ¡Empieza una partida o prueba el Laboratorio!")
        else:
            for item in actividades[:7]:
                self.lista_actividad.addItem(f"[{item['hora']}] {item['modulo']}: {item['descripcion']}")


class PaginaAdivinador(QtWidgets.QWidget):
    """Módulo completo del Adivinador con panel lateral desplegable del árbol en tiempo real."""

    def __init__(self, arbol_decisiones, gestor_progreso, parent=None):
        super().__init__(parent)
        self.arbol = arbol_decisiones
        self.gestor_progreso = gestor_progreso
        self.juego = MotorAdivinador(self.arbol)
        self._construir_ui()
        self._actualizar_vista()

    def _construir_ui(self):
        layout_raiz = QtWidgets.QVBoxLayout(self)
        layout_raiz.setContentsMargins(20, 16, 20, 16)
        layout_raiz.setSpacing(12)

        # Cabecera
        header = QtWidgets.QHBoxLayout()
        titulo = QtWidgets.QLabel("Adivinador de Conceptos")
        titulo.setStyleSheet("font-size: 20px; font-weight: 700;")
        header.addWidget(titulo)
        header.addStretch()

        self.btn_retroceder = QtWidgets.QPushButton("← Retroceder paso")
        self.btn_retroceder.setObjectName("BotonSecundario")
        self.btn_retroceder.clicked.connect(self._accion_retroceder)
        header.addWidget(self.btn_retroceder)

        self.btn_nueva = QtWidgets.QPushButton("Nueva partida")
        self.btn_nueva.setObjectName("BotonSecundario")
        self.btn_nueva.clicked.connect(self._accion_nueva_partida)
        header.addWidget(self.btn_nueva)

        self.btn_visualizar = QtWidgets.QPushButton("Visualizar estructura")
        self.btn_visualizar.setObjectName("BotonPrincipal")
        self.btn_visualizar.setCheckable(True)
        self.btn_visualizar.toggled.connect(self._alternar_panel_arbol)
        header.addWidget(self.btn_visualizar)

        layout_raiz.addLayout(header)

        # Cuerpo dividido: juego a la izquierda, panel desplegable del árbol a la derecha
        self.splitter = QtWidgets.QSplitter(QtCore.Qt.Horizontal)
        self.splitter.setChildrenCollapsible(False)

        # Panel izquierdo del juego
        panel_juego = QtWidgets.QWidget()
        juego_layout = QtWidgets.QVBoxLayout(panel_juego)
        juego_layout.setContentsMargins(0, 0, 6, 0)
        juego_layout.setSpacing(12)

        # Barra de progreso
        prog_box = QtWidgets.QHBoxLayout()
        self.lbl_progreso = QtWidgets.QLabel("Progreso del recorrido")
        self.lbl_progreso.setStyleSheet(f"color: {COLORES['texto_secundario']}; font-size: 12px;")
        self.barra_progreso = QtWidgets.QProgressBar()
        self.barra_progreso.setRange(0, 100)
        self.barra_progreso.setTextVisible(False)
        prog_box.addWidget(self.lbl_progreso)
        prog_box.addWidget(self.barra_progreso, 1)
        juego_layout.addLayout(prog_box)

        # Tarjeta central de pregunta / resultado / aprendizaje
        self.tarjeta_central = QtWidgets.QFrame()
        self.tarjeta_central.setObjectName("Tarjeta")
        _aplicar_sombra(self.tarjeta_central)
        tc_layout = QtWidgets.QVBoxLayout(self.tarjeta_central)
        tc_layout.setContentsMargins(24, 22, 24, 22)
        tc_layout.setSpacing(14)

        fila_mascota = QtWidgets.QHBoxLayout()
        self.mascota = WidgetMascota(expresion="pregunta", tamano=115)
        fila_mascota.addWidget(self.mascota)

        msg_col = QtWidgets.QVBoxLayout()
        self.lbl_mensaje_dinamico = QtWidgets.QLabel("Piensa en un concepto de programación...")
        self.lbl_mensaje_dinamico.setWordWrap(True)
        self.lbl_mensaje_dinamico.setStyleSheet(
            f"color: {COLORES['naranja_oscuro']}; font-weight: 700; font-size: 13px;"
        )
        self.lbl_pregunta = QtWidgets.QLabel("")
        self.lbl_pregunta.setWordWrap(True)
        self.lbl_pregunta.setStyleSheet("font-size: 20px; font-weight: 700;")
        self.lbl_descripcion_concepto = QtWidgets.QLabel("")
        self.lbl_descripcion_concepto.setWordWrap(True)
        self.lbl_descripcion_concepto.setStyleSheet(
            f"color: {COLORES['texto_secundario']}; font-size: 13px;"
        )
        msg_col.addWidget(self.lbl_mensaje_dinamico)
        msg_col.addWidget(self.lbl_pregunta)
        msg_col.addWidget(self.lbl_descripcion_concepto)
        msg_col.addStretch()
        fila_mascota.addLayout(msg_col, 1)
        tc_layout.addLayout(fila_mascota)

        # Botones grandes Sí / No
        self.cont_botones_resp = QtWidgets.QWidget()
        resp_lay = QtWidgets.QHBoxLayout(self.cont_botones_resp)
        resp_lay.setContentsMargins(0, 6, 0, 0)
        resp_lay.setSpacing(14)

        self.btn_si = QtWidgets.QPushButton("Sí")
        self.btn_si.setObjectName("BotonPrincipal")
        self.btn_si.setMinimumHeight(48)
        self.btn_si.setStyleSheet("font-size: 16px; font-weight: 700;")
        self.btn_si.clicked.connect(lambda: self._accion_responder(True))

        self.btn_no = QtWidgets.QPushButton("No")
        self.btn_no.setObjectName("BotonSecundario")
        self.btn_no.setMinimumHeight(48)
        self.btn_no.setStyleSheet("font-size: 16px; font-weight: 700;")
        self.btn_no.clicked.connect(lambda: self._accion_responder(False))

        resp_lay.addWidget(self.btn_si, 1)
        resp_lay.addWidget(self.btn_no, 1)
        tc_layout.addWidget(self.cont_botones_resp)

        # Formulario de aprendizaje (oculto hasta que falle una predicción)
        self.cont_aprendizaje = QtWidgets.QFrame()
        self.cont_aprendizaje.setObjectName("TarjetaDestacada")
        apr_lay = QtWidgets.QFormLayout(self.cont_aprendizaje)
        apr_lay.setContentsMargins(16, 14, 16, 14)
        apr_lay.setSpacing(10)

        self.inp_concepto = QtWidgets.QLineEdit()
        self.inp_concepto.setPlaceholderText("Ej. Cola de prioridad")
        self.inp_pregunta = QtWidgets.QLineEdit()
        self.inp_pregunta.setPlaceholderText("Ej. ¿Atiende elementos según su nivel de prioridad?")
        self.cmb_resp_nuevo = QtWidgets.QComboBox()
        self.cmb_resp_nuevo.addItems(["Sí", "No"])
        self.inp_desc = QtWidgets.QLineEdit()
        self.inp_desc.setPlaceholderText("Breve explicación del concepto (opcional)")

        self.lbl_error_apr = QtWidgets.QLabel("")
        self.lbl_error_apr.setStyleSheet(f"color: {COLORES['rojo_error']}; font-weight: 600;")
        self.lbl_error_apr.hide()

        btn_guardar_apr = QtWidgets.QPushButton("Guardar aprendizaje")
        btn_guardar_apr.setObjectName("BotonExito")
        btn_guardar_apr.clicked.connect(self._accion_guardar_aprendizaje)

        apr_lay.addRow("Concepto correcto:", self.inp_concepto)
        apr_lay.addRow("Pregunta diferenciadora:", self.inp_pregunta)
        apr_lay.addRow("Para este concepto la respuesta es:", self.cmb_resp_nuevo)
        apr_lay.addRow("Descripción:", self.inp_desc)
        apr_lay.addRow(self.lbl_error_apr)
        apr_lay.addRow(btn_guardar_apr)
        self.cont_aprendizaje.hide()
        tc_layout.addWidget(self.cont_aprendizaje)

        # Botón de resultado final
        self.btn_jugar_otra = QtWidgets.QPushButton("Iniciar nueva partida")
        self.btn_jugar_otra.setObjectName("BotonPrincipal")
        self.btn_jugar_otra.setMinimumHeight(44)
        self.btn_jugar_otra.clicked.connect(self._accion_nueva_partida)
        self.btn_jugar_otra.hide()
        tc_layout.addWidget(self.btn_jugar_otra)

        juego_layout.addWidget(self.tarjeta_central)

        # Historial de preguntas (Pila)
        tarjeta_hist = QtWidgets.QFrame()
        tarjeta_hist.setObjectName("Tarjeta")
        hist_lay = QtWidgets.QVBoxLayout(tarjeta_hist)
        hist_lay.setContentsMargins(14, 10, 14, 10)
        hist_lay.setSpacing(6)
        lbl_h = QtWidgets.QLabel("Historial de preguntas (Pila LIFO)")
        lbl_h.setStyleSheet(f"font-weight: 700; font-size: 12.5px; color: {COLORES['texto_secundario']};")
        hist_lay.addWidget(lbl_h)
        self.lista_historial = QtWidgets.QListWidget()
        self.lista_historial.setMaximumHeight(130)
        self.lista_historial.setStyleSheet("QListWidget { border: none; background: transparent; }")
        hist_lay.addWidget(self.lista_historial)
        juego_layout.addWidget(tarjeta_hist)
        juego_layout.addStretch()

        self.splitter.addWidget(panel_juego)

        # Panel lateral desplegable del árbol de decisiones
        self.panel_arbol = QtWidgets.QFrame()
        self.panel_arbol.setObjectName("Tarjeta")
        pa_layout = QtWidgets.QVBoxLayout(self.panel_arbol)
        pa_layout.setContentsMargins(12, 10, 12, 10)
        pa_layout.setSpacing(8)

        pa_header = QtWidgets.QHBoxLayout()
        lbl_pa = QtWidgets.QLabel("Árbol de decisiones en tiempo real")
        lbl_pa.setStyleSheet("font-weight: 700; font-size: 14px;")
        pa_header.addWidget(lbl_pa)
        pa_header.addStretch()

        btn_zi = QtWidgets.QPushButton("+")
        btn_zi.setObjectName("BotonSecundario")
        btn_zi.setToolTip("Acercar")
        btn_zi.setFixedWidth(32)
        btn_zo = QtWidgets.QPushButton("-")
        btn_zo.setObjectName("BotonSecundario")
        btn_zo.setToolTip("Alejar")
        btn_zo.setFixedWidth(32)
        btn_c = QtWidgets.QPushButton("Centrar")
        btn_c.setObjectName("BotonSecundario")
        btn_c.setToolTip("Centrar en el nodo actual")
        btn_fit = QtWidgets.QPushButton("Ajustar a pantalla")
        btn_fit.setObjectName("BotonSecundario")
        btn_fit.setToolTip("Mostrar todo el árbol completo")
        pa_header.addWidget(btn_zi)
        pa_header.addWidget(btn_zo)
        pa_header.addWidget(btn_c)
        pa_header.addWidget(btn_fit)
        pa_layout.addLayout(pa_header)

        self.chk_seguimiento = QtWidgets.QCheckBox("Seguimiento automático del nodo actual")
        self.chk_seguimiento.setChecked(True)
        self.chk_seguimiento.setStyleSheet(f"font-size: 12px; color: {COLORES['texto_secundario']};")
        pa_layout.addWidget(self.chk_seguimiento)

        self.vis_arbol = VisualizadorArbolDecisiones()
        pa_layout.addWidget(self.vis_arbol, 1)

        btn_zi.clicked.connect(self.vis_arbol.acercar)
        btn_zo.clicked.connect(self.vis_arbol.alejar)
        btn_c.clicked.connect(lambda: self.vis_arbol.centrar_en_actual(suave=True))
        btn_fit.clicked.connect(self.vis_arbol.ajustar_a_pantalla)
        self.chk_seguimiento.toggled.connect(self.vis_arbol.activar_seguimiento)

        self.lbl_recorrido = QtWidgets.QLabel("Recorrido actual: Raíz")
        self.lbl_recorrido.setWordWrap(True)
        self.lbl_recorrido.setStyleSheet(f"font-size: 11.5px; color: {COLORES['texto_secundario']};")
        pa_layout.addWidget(self.lbl_recorrido)

        leyenda = QtWidgets.QLabel(
            "Estados: ■ Amarillo = Actual | ■ Verde = Visitado / Nuevo | ■ Crema = Concepto | ■ Beige = Pendiente"
        )
        leyenda.setWordWrap(True)
        leyenda.setStyleSheet(f"font-size: 11px; color: {COLORES['texto_secundario']};")
        pa_layout.addWidget(leyenda)

        self.panel_arbol.hide()
        self.splitter.addWidget(self.panel_arbol)
        self.splitter.setSizes([520, 480])

        layout_raiz.addWidget(self.splitter, 1)

    def _alternar_panel_arbol(self, visible):
        self.panel_arbol.setVisible(visible)
        if visible:
            self._actualizar_visualizador_arbol()

    def _actualizar_visualizador_arbol(self):
        if not self.panel_arbol.isVisible():
            return
        id_act = self.juego.nodo_actual.id_nodo if self.juego.nodo_actual else None
        self.vis_arbol.dibujar(
            self.arbol.raiz,
            id_actual=id_act,
            visitados=self.juego.nodos_visitados,
            id_nuevo=self.juego.ultimo_nodo_aprendido,
        )
        hist = self.juego.obtener_historial()
        if not hist:
            self.lbl_recorrido.setText("Recorrido actual: Inicio (Raíz)")
        else:
            camino = " → ".join([f"{h['respuesta']}" for h in hist])
            self.lbl_recorrido.setText(f"Recorrido actual: Raíz → {camino}")

    def _actualizar_vista(self):
        nodo = self.juego.nodo_actual
        self.btn_retroceder.setEnabled(self.juego.puede_retroceder() and self.juego.en_curso)
        self.barra_progreso.setValue(self.juego.progreso_estimado())

        # Actualizar pila de historial visual
        self.lista_historial.clear()
        for idx, paso in enumerate(self.juego.obtener_historial(), start=1):
            self.lista_historial.addItem(f"{idx}. {paso['pregunta']} → {paso['respuesta']}")

        if not self.juego.en_curso:
            self._actualizar_visualizador_arbol()
            return

        self.cont_aprendizaje.hide()
        self.btn_jugar_otra.hide()
        self.cont_botones_resp.show()

        if nodo is None:
            return

        if nodo.es_hoja:
            self.mascota.establecer_expresion("adivinando")
            self.lbl_mensaje_dinamico.setText("¡Creo que ya lo tengo!")
            self.lbl_pregunta.setText(f"¿Estás pensando en: {nodo.texto}?")
            self.lbl_descripcion_concepto.setText(nodo.descripcion or "")
            self.lbl_descripcion_concepto.setVisible(bool(nodo.descripcion))
        else:
            self.mascota.establecer_expresion("pregunta" if self.juego.historial.is_empty() else "pensando")
            pasos = self.juego.historial.tamanio() + 1
            self.lbl_mensaje_dinamico.setText(f"Pregunta #{pasos}")
            self.lbl_pregunta.setText(nodo.texto)
            self.lbl_descripcion_concepto.hide()

        self._actualizar_visualizador_arbol()

    def _accion_responder(self, es_si):
        if not self.juego.en_curso or self.juego.nodo_actual is None:
            return

        if self.juego.esta_en_hoja():
            concepto = self.juego.nodo_actual.texto
            if es_si:
                self.juego.en_curso = False
                self.gestor_progreso.registrar_partida(True, concepto)
                self.mascota.establecer_expresion("celebrando")
                self.lbl_mensaje_dinamico.setText("¡Adiviné correctamente!")
                self.lbl_pregunta.setText(f"El concepto era: {concepto}")
                self.cont_botones_resp.hide()
                self.btn_jugar_otra.show()
                self.btn_retroceder.setEnabled(False)
                self._actualizar_visualizador_arbol()
            else:
                self.mascota.establecer_expresion("confundido")
                self.lbl_mensaje_dinamico.setText("¡Vaya, me quedé pensando!")
                self.lbl_pregunta.setText(f"No era '{concepto}'. Ayúdame a aprender el concepto nuevo:")
                self.lbl_descripcion_concepto.hide()
                self.cont_botones_resp.hide()
                self.inp_concepto.clear()
                self.inp_pregunta.setPlaceholderText(
                    f"Pregunta de Sí/No para distinguir tu concepto de '{concepto}'"
                )
                self.inp_pregunta.clear()
                self.inp_desc.clear()
                self.lbl_error_apr.hide()
                self.cont_aprendizaje.show()
                self.btn_retroceder.setEnabled(False)
        else:
            self.juego.responder(es_si)
            self._actualizar_vista()

    def _accion_retroceder(self):
        if self.juego.retroceder():
            self.mascota.establecer_expresion("esperando")
            self._actualizar_vista()

    def _accion_guardar_aprendizaje(self):
        concepto = self.inp_concepto.text().strip()
        pregunta = self.inp_pregunta.text().strip()
        desc = self.inp_desc.text().strip()
        resp_si = self.cmb_resp_nuevo.currentText() == "Sí"

        if not concepto or not pregunta:
            self.lbl_error_apr.setText("Por favor escribe el concepto correcto y la pregunta diferenciadora.")
            self.lbl_error_apr.show()
            self.mascota.establecer_expresion("error")
            return

        self.lbl_error_apr.hide()
        self.juego.aprender(concepto, pregunta, resp_si, desc)
        self.gestor_progreso.registrar_partida(False, concepto)

        self.mascota.establecer_expresion("aprendiendo")
        self.cont_aprendizaje.hide()
        self.lbl_mensaje_dinamico.setText("¡Nuevo conocimiento guardado en el árbol!")
        self.lbl_pregunta.setText(f"Ahora ya conozco '{concepto}' para futuras partidas.")
        self.btn_jugar_otra.show()
        self._actualizar_visualizador_arbol()

    def _accion_nueva_partida(self):
        self.juego.iniciar_partida()
        self._actualizar_vista()


class PaginaMisEstructuras(QtWidgets.QWidget):
    """Consulta de estructuras disponibles, ejemplos guardados y catálogo de conceptos."""

    abrir_en_lab = QtCore.Signal(str, str)

    def __init__(self, arbol_decisiones, gestor_progreso, parent=None):
        super().__init__(parent)
        self.arbol = arbol_decisiones
        self.gestor_progreso = gestor_progreso
        self._construir_ui()

    def _construir_ui(self):
        scroll = QtWidgets.QScrollArea(self)
        scroll.setWidgetResizable(True)
        cont = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(cont)
        layout.setContentsMargins(24, 20, 24, 24)
        layout.setSpacing(16)

        titulo = QtWidgets.QLabel("Mis Estructuras y Catálogo")
        titulo.setStyleSheet("font-size: 20px; font-weight: 700;")
        layout.addWidget(titulo)

        self.cont_tarjetas_est = QtWidgets.QVBoxLayout()
        self.cont_tarjetas_est.setSpacing(10)
        layout.addLayout(self.cont_tarjetas_est)

        lbl_cat = QtWidgets.QLabel("Conceptos conocidos por el Adivinador")
        lbl_cat.setStyleSheet("font-size: 16px; font-weight: 700; margin-top: 8px;")
        layout.addWidget(lbl_cat)

        self.tabla_conceptos = QtWidgets.QTableWidget(0, 2)
        self.tabla_conceptos.setHorizontalHeaderLabels(["Concepto", "Descripción"])
        self.tabla_conceptos.horizontalHeader().setStretchLastSection(True)
        self.tabla_conceptos.setColumnWidth(0, 190)
        self.tabla_conceptos.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.tabla_conceptos.setMinimumHeight(250)
        self.tabla_conceptos.setStyleSheet(
            f"QTableWidget {{ background-color: {COLORES['panel']}; border: 1px solid {COLORES['beige_oscuro']}; border-radius: 10px; }}"
        )
        layout.addWidget(self.tabla_conceptos)

        scroll.setWidget(cont)
        raiz = QtWidgets.QVBoxLayout(self)
        raiz.setContentsMargins(0, 0, 0, 0)
        raiz.addWidget(scroll)

    def actualizar(self):
        # Limpiar tarjetas previas
        while self.cont_tarjetas_est.count():
            item = self.cont_tarjetas_est.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        for nombre, info in INFO_ESTRUCTURAS.items():
            card = QtWidgets.QFrame()
            card.setObjectName("Tarjeta")
            lay = QtWidgets.QHBoxLayout(card)
            lay.setContentsMargins(16, 12, 16, 12)

            guardado = self.gestor_progreso.obtener_ejemplo_guardado(nombre)
            estado = "Ejemplo personalizado guardado" if guardado else "Ejemplo predeterminado"

            texto = QtWidgets.QLabel(
                f"<b>{nombre}</b> · <span style='color:{COLORES['naranja_oscuro']}'>{estado}</span>"
                f"<br><span style='color:{COLORES['texto_secundario']}'>{info['que_es']}</span>"
                f"<br><small>Complejidad: {info['complejidad']}</small>"
            )
            texto.setWordWrap(True)
            lay.addWidget(texto, 1)

            btn = QtWidgets.QPushButton("Abrir en Laboratorio")
            btn.setObjectName("BotonPrincipal")
            codigo_usar = guardado if guardado else info["ejemplo"]
            btn.clicked.connect(lambda _, n=nombre, c=codigo_usar: self.abrir_en_lab.emit(n, c))
            lay.addWidget(btn)

            self.cont_tarjetas_est.addWidget(card)

        conceptos = self.arbol.obtener_conceptos()
        self.tabla_conceptos.setRowCount(len(conceptos))
        for fila, (nombre, desc) in enumerate(conceptos):
            self.tabla_conceptos.setItem(fila, 0, QtWidgets.QTableWidgetItem(nombre))
            self.tabla_conceptos.setItem(fila, 1, QtWidgets.QTableWidgetItem(desc))


class PaginaEstadisticas(QtWidgets.QWidget):
    """Muestra métricas reales calculadas a partir de la actividad del estudiante."""

    def __init__(self, gestor_progreso, parent=None):
        super().__init__(parent)
        self.gestor_progreso = gestor_progreso
        self._construir_ui()

    def _construir_ui(self):
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 24)
        layout.setSpacing(16)

        titulo = QtWidgets.QLabel("Estadísticas de Aprendizaje")
        titulo.setStyleSheet("font-size: 20px; font-weight: 700;")
        layout.addWidget(titulo)

        grid = QtWidgets.QGridLayout()
        grid.setSpacing(14)

        self.m_partidas = self._crear_card("Partidas realizadas", "0")
        self.m_acierto = self._crear_card("Tasa de acierto del Adivinador", "0%")
        self.m_conceptos = self._crear_card("Conceptos descubiertos", "0")
        self.m_ensenados = self._crear_card("Conceptos enseñados al árbol", "0")
        self.m_operaciones = self._crear_card("Operaciones en Laboratorio", "0")
        self.m_estructuras = self._crear_card("Estructuras exploradas", "0 / 5")

        cards = [
            self.m_partidas, self.m_acierto, self.m_conceptos,
            self.m_ensenados, self.m_operaciones, self.m_estructuras,
        ]
        for idx, c in enumerate(cards):
            grid.addWidget(c, idx // 3, idx % 3)

        layout.addLayout(grid)

        self.tarjeta_detalle = QtWidgets.QFrame()
        self.tarjeta_detalle.setObjectName("Tarjeta")
        det_lay = QtWidgets.QVBoxLayout(self.tarjeta_detalle)
        det_lay.setContentsMargins(18, 16, 18, 16)
        det_lay.setSpacing(8)
        self.lbl_detalle_conceptos = QtWidgets.QLabel("")
        self.lbl_detalle_conceptos.setWordWrap(True)
        self.lbl_detalle_estructuras = QtWidgets.QLabel("")
        self.lbl_detalle_estructuras.setWordWrap(True)
        det_lay.addWidget(self.lbl_detalle_conceptos)
        det_lay.addWidget(self.lbl_detalle_estructuras)
        layout.addWidget(self.tarjeta_detalle)
        layout.addStretch()

    def _crear_card(self, nombre, valor):
        card = QtWidgets.QFrame()
        card.setObjectName("Tarjeta")
        _aplicar_sombra(card)
        lay = QtWidgets.QVBoxLayout(card)
        lay.setContentsMargins(16, 16, 16, 16)
        v = QtWidgets.QLabel(valor)
        v.setObjectName("Valor")
        v.setStyleSheet(f"font-size: 26px; font-weight: 800; color: {COLORES['naranja_oscuro']};")
        t = QtWidgets.QLabel(nombre)
        t.setStyleSheet(f"color: {COLORES['texto_secundario']}; font-size: 13px;")
        lay.addWidget(v)
        lay.addWidget(t)
        return card

    def actualizar(self):
        r = self.gestor_progreso.obtener_resumen()
        self.m_partidas.findChild(QtWidgets.QLabel, "Valor").setText(str(r["partidas_realizadas"]))
        self.m_acierto.findChild(QtWidgets.QLabel, "Valor").setText(f"{r['tasa_acierto']}%")
        self.m_conceptos.findChild(QtWidgets.QLabel, "Valor").setText(str(r["conceptos_descubiertos"]))
        self.m_ensenados.findChild(QtWidgets.QLabel, "Valor").setText(str(r["conceptos_ensenados"]))
        self.m_operaciones.findChild(QtWidgets.QLabel, "Valor").setText(str(r["operaciones_ejecutadas"]))
        self.m_estructuras.findChild(QtWidgets.QLabel, "Valor").setText(f"{r['estructuras_exploradas']} / 5")

        c_txt = ", ".join(r["lista_conceptos"]) if r["lista_conceptos"] else "Ninguno todavía"
        e_txt = ", ".join(r["lista_estructuras"]) if r["lista_estructuras"] else "Ninguna todavía"
        self.lbl_detalle_conceptos.setText(f"<b>Conceptos descubiertos o enseñados:</b> {c_txt}")
        self.lbl_detalle_estructuras.setText(f"<b>Estructuras practicadas en el Laboratorio:</b> {e_txt}")


class PaginaConfiguracion(QtWidgets.QWidget):
    """Preferencias visuales, velocidad de animaciones y gestión de datos JSON."""

    config_cambiada = QtCore.Signal()
    arbol_reiniciado = QtCore.Signal()

    def __init__(self, gestor_progreso, arbol_decisiones, parent=None):
        super().__init__(parent)
        self.gestor_progreso = gestor_progreso
        self.arbol = arbol_decisiones
        self._construir_ui()
        self.actualizar()

    def _construir_ui(self):
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 24)
        layout.setSpacing(16)

        titulo = QtWidgets.QLabel("Configuración")
        titulo.setStyleSheet("font-size: 20px; font-weight: 700;")
        layout.addWidget(titulo)

        tarjeta_pref = QtWidgets.QFrame()
        tarjeta_pref.setObjectName("Tarjeta")
        form = QtWidgets.QFormLayout(tarjeta_pref)
        form.setContentsMargins(20, 18, 20, 18)
        form.setSpacing(14)

        self.cmb_velocidad = QtWidgets.QComboBox()
        self.cmb_velocidad.addItems(["Lenta", "Normal", "Rápida"])
        self.cmb_velocidad.currentTextChanged.connect(self._guardar_velocidad)

        self.chk_explicaciones = QtWidgets.QCheckBox("Mostrar panel educativo en el Laboratorio por defecto")
        self.chk_explicaciones.toggled.connect(self._guardar_explicaciones)

        form.addRow("Velocidad de animaciones:", self.cmb_velocidad)
        form.addRow("Guía del Laboratorio:", self.chk_explicaciones)
        layout.addWidget(tarjeta_pref)

        tarjeta_datos = QtWidgets.QFrame()
        tarjeta_datos.setObjectName("Tarjeta")
        dat_lay = QtWidgets.QVBoxLayout(tarjeta_datos)
        dat_lay.setContentsMargins(20, 18, 20, 18)
        dat_lay.setSpacing(10)

        lbl_dat = QtWidgets.QLabel("Administración de datos (JSON)")
        lbl_dat.setStyleSheet("font-size: 15px; font-weight: 700;")
        dat_lay.addWidget(lbl_dat)

        fila_btns = QtWidgets.QHBoxLayout()
        btn_reset_stats = QtWidgets.QPushButton("Reiniciar estadísticas")
        btn_reset_stats.setObjectName("BotonSecundario")
        btn_reset_stats.clicked.connect(self._reiniciar_estadisticas)

        btn_reset_arbol = QtWidgets.QPushButton("Restaurar árbol inicial del Adivinador")
        btn_reset_arbol.setObjectName("BotonPeligro")
        btn_reset_arbol.clicked.connect(self._reiniciar_arbol)

        fila_btns.addWidget(btn_reset_stats)
        fila_btns.addWidget(btn_reset_arbol)
        fila_btns.addStretch()
        dat_lay.addLayout(fila_btns)

        self.lbl_estado = QtWidgets.QLabel("")
        self.lbl_estado.setStyleSheet(f"color: {COLORES['verde_exito']}; font-weight: 600;")
        dat_lay.addWidget(self.lbl_estado)

        layout.addWidget(tarjeta_datos)
        layout.addStretch()

    def actualizar(self):
        cfg = self.gestor_progreso.obtener_configuracion()
        self.cmb_velocidad.blockSignals(True)
        self.cmb_velocidad.setCurrentText(cfg.get("velocidad_animacion", "Normal"))
        self.cmb_velocidad.blockSignals(False)

        self.chk_explicaciones.blockSignals(True)
        self.chk_explicaciones.setChecked(cfg.get("mostrar_explicaciones", True))
        self.chk_explicaciones.blockSignals(False)

    def _guardar_velocidad(self, valor):
        self.gestor_progreso.actualizar_configuracion("velocidad_animacion", valor)
        self.lbl_estado.setText(f"Velocidad actualizada a '{valor}'.")
        self.config_cambiada.emit()

    def _guardar_explicaciones(self, activo):
        self.gestor_progreso.actualizar_configuracion("mostrar_explicaciones", activo)
        self.lbl_estado.setText("Preferencia de guía educativa guardada.")
        self.config_cambiada.emit()

    def _reiniciar_estadisticas(self):
        resp = QtWidgets.QMessageBox.question(
            self,
            "Confirmar reinicio",
            "¿Deseas reiniciar tus estadísticas y actividad reciente a cero?",
        )
        if resp == QtWidgets.QMessageBox.Yes:
            self.gestor_progreso.reiniciar_estadisticas()
            self.lbl_estado.setText("Estadísticas reiniciadas.")
            self.config_cambiada.emit()

    def _reiniciar_arbol(self):
        resp = QtWidgets.QMessageBox.question(
            self,
            "Restaurar árbol",
            "Esto restaurará el árbol de decisiones del Adivinador al catálogo inicial. ¿Continuar?",
        )
        if resp == QtWidgets.QMessageBox.Yes:
            self.arbol.reiniciar_predeterminado()
            self.lbl_estado.setText("Árbol de decisiones restaurado al catálogo inicial.")
            self.arbol_reiniciado.emit()


class VentanaPrincipal(QtWidgets.QMainWindow):
    """Ventana principal de DECODI con navegación lateral y área de contenido."""

    SECCIONES = [
        "Inicio",
        "Adivinador",
        "Laboratorio",
        "Mis estructuras",
        "Estadísticas",
        "Configuración",
    ]

    def __init__(self):
        super().__init__()
        self.setWindowTitle("ADICODI — Laboratorio Educativo de Estructuras de Datos")
        self.resize(1280, 740)
        self.setMinimumSize(1080, 660)
        self.setStyleSheet(ESTILO_GLOBAL)

        # Estado compartido
        self.arbol_decisiones = ArbolDecisiones()
        self.gestor_progreso = GestorProgreso()

        self._construir_ui()
        self.cambiar_seccion("Inicio")

    def _construir_ui(self):
        central = QtWidgets.QWidget()
        self.setCentralWidget(central)
        layout_raiz = QtWidgets.QHBoxLayout(central)
        layout_raiz.setContentsMargins(0, 0, 0, 0)
        layout_raiz.setSpacing(0)

        # Barra lateral
        barra = QtWidgets.QFrame()
        barra.setObjectName("BarraLateral")
        barra.setFixedWidth(215)
        barra_lay = QtWidgets.QVBoxLayout(barra)
        barra_lay.setContentsMargins(14, 18, 14, 16)
        barra_lay.setSpacing(6)

        marca = QtWidgets.QLabel("ADICODI")
        marca.setStyleSheet(
            f"font-size: 22px; font-weight: 800; color: {COLORES['naranja_oscuro']}; padding-left: 6px;"
        )
        submarca = QtWidgets.QLabel("Estructuras de Datos")
        submarca.setStyleSheet(
            f"font-size: 11.5px; color: {COLORES['texto_secundario']}; padding-left: 6px; margin-bottom: 12px;"
        )
        barra_lay.addWidget(marca)
        barra_lay.addWidget(submarca)

        self.botones_nav = {}
        for nombre in self.SECCIONES:
            btn = QtWidgets.QPushButton(nombre)
            btn.setObjectName("NavBoton")
            btn.setCursor(QtCore.Qt.PointingHandCursor)
            btn.clicked.connect(lambda _, s=nombre: self.cambiar_seccion(s))
            barra_lay.addWidget(btn)
            self.botones_nav[nombre] = btn

        barra_lay.addStretch()

        # Mascota pequeña en pie de barra lateral
        self.mascota_lateral = WidgetMascota(expresion="saludo", tamano=72)
        barra_lay.addWidget(self.mascota_lateral)
        pie = QtWidgets.QLabel("v1.0 · Edición Académica")
        pie.setAlignment(QtCore.Qt.AlignCenter)
        pie.setStyleSheet(f"font-size: 11px; color: {COLORES['texto_secundario']};")
        barra_lay.addWidget(pie)

        layout_raiz.addWidget(barra)

        # Área central de contenido
        self.stack = QtWidgets.QStackedWidget()
        self.pag_inicio = PaginaInicio(self.gestor_progreso, self.arbol_decisiones)
        self.pag_adivinador = PaginaAdivinador(self.arbol_decisiones, self.gestor_progreso)
        self.pag_laboratorio = PaginaLaboratorio(self.gestor_progreso)
        self.pag_estructuras = PaginaMisEstructuras(self.arbol_decisiones, self.gestor_progreso)
        self.pag_estadisticas = PaginaEstadisticas(self.gestor_progreso)
        self.pag_config = PaginaConfiguracion(self.gestor_progreso, self.arbol_decisiones)

        self.paginas = {
            "Inicio": self.pag_inicio,
            "Adivinador": self.pag_adivinador,
            "Laboratorio": self.pag_laboratorio,
            "Mis estructuras": self.pag_estructuras,
            "Estadísticas": self.pag_estadisticas,
            "Configuración": self.pag_config,
        }

        for p in self.paginas.values():
            self.stack.addWidget(p)

        layout_raiz.addWidget(self.stack, 1)

        # Conexiones entre páginas
        self.pag_inicio.ir_a_seccion.connect(self.cambiar_seccion)
        self.pag_inicio.abrir_estructura_lab.connect(self._abrir_estructura_en_lab)
        self.pag_estructuras.abrir_en_lab.connect(self._abrir_estructura_con_codigo)
        self.pag_config.config_cambiada.connect(self.pag_laboratorio.aplicar_configuracion)
        self.pag_config.arbol_reiniciado.connect(self.pag_adivinador._accion_nueva_partida)

    def cambiar_seccion(self, nombre):
        if nombre not in self.paginas:
            return

        for sec, btn in self.botones_nav.items():
            btn.setProperty("activo", "true" if sec == nombre else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

        self.stack.setCurrentWidget(self.paginas[nombre])

        if nombre == "Inicio":
            self.pag_inicio.actualizar()
            self.mascota_lateral.establecer_expresion("saludo")
        elif nombre == "Adivinador":
            self.mascota_lateral.establecer_expresion("pregunta")
        elif nombre == "Laboratorio":
            self.pag_laboratorio.aplicar_configuracion()
            self.mascota_lateral.establecer_expresion("aprendiendo")
        elif nombre == "Mis estructuras":
            self.pag_estructuras.actualizar()
            self.mascota_lateral.establecer_expresion("esperando")
        elif nombre == "Estadísticas":
            self.pag_estadisticas.actualizar()
            self.mascota_lateral.establecer_expresion("celebrando")
        elif nombre == "Configuración":
            self.pag_config.actualizar()
            self.mascota_lateral.establecer_expresion("despedida")

    def _abrir_estructura_en_lab(self, nombre_est):
        self.cambiar_seccion("Laboratorio")
        self.pag_laboratorio.seleccionar_estructura(nombre_est, cargar_ejemplo=True)

    def _abrir_estructura_con_codigo(self, nombre_est, codigo):
        self.cambiar_seccion("Laboratorio")
        self.pag_laboratorio.seleccionar_estructura(nombre_est, codigo_personalizado=codigo)
