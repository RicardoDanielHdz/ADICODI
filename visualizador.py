"""
Módulo de visualización gráfica en tiempo real para DECODI.
Utiliza QGraphicsScene / QGraphicsView para representar:
1. El Árbol Binario de Decisiones del Adivinador (seguimiento suave, zoom y ajuste).
2. Las estructuras reales del Laboratorio (BST, Pila, Cola, Lista Enlazada y Tabla Hash).
"""

from PySide6 import QtCore, QtGui, QtWidgets
from temas import COLORES


class LienzoInteractivo(QtWidgets.QGraphicsView):
    """Lienzo base con zoom manual, paneo con ratón, ajuste a pantalla y cámara suave."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.escena = QtWidgets.QGraphicsScene(self)
        self.setScene(self.escena)
        self.setRenderHint(QtGui.QPainter.Antialiasing, True)
        self.setRenderHint(QtGui.QPainter.TextAntialiasing, True)
        self.setDragMode(QtWidgets.QGraphicsView.ScrollHandDrag)
        self.setTransformationAnchor(QtWidgets.QGraphicsView.AnchorUnderMouse)
        self.setResizeAnchor(QtWidgets.QGraphicsView.AnchorViewCenter)
        self.setBackgroundBrush(QtGui.QColor(COLORES["panel"]))
        self.setStyleSheet(
            f"QGraphicsView {{ border: 1px solid {COLORES['beige_oscuro']}; border-radius: 12px; }}"
        )

        self._zoom = 1.0
        self._modo_ajuste = False

        # Variables simples para movimiento suave de cámara
        self._cam_x = 0.0
        self._cam_y = 0.0
        self._destino_x = 0.0
        self._destino_y = 0.0
        self._timer_camara = QtCore.QTimer(self)
        self._timer_camara.timeout.connect(self._paso_camara)

    def mousePressEvent(self, event):
        """Si el usuario arrastra manualmente, detenemos la animación automática de cámara."""
        self._timer_camara.stop()
        self._modo_ajuste = False
        super().mousePressEvent(event)

    def wheelEvent(self, event):
        """Zoom manual con la rueda del ratón sin perder el control."""
        self._timer_camara.stop()
        self._modo_ajuste = False
        factor = 1.12 if event.angleDelta().y() > 0 else 1 / 1.12
        self._aplicar_zoom_factor(factor)

    def _aplicar_zoom_factor(self, factor):
        nuevo_zoom = self._zoom * factor
        if 0.22 <= nuevo_zoom <= 2.8:
            self._zoom = nuevo_zoom
            self.scale(factor, factor)

    def establecer_zoom(self, nivel_zoom):
        """Aplica un nivel de zoom absoluto entre 0.22 y 2.8."""
        nivel = max(0.22, min(2.8, nivel_zoom))
        self.resetTransform()
        self.scale(nivel, nivel)
        self._zoom = self.transform().m11()

    def acercar(self):
        self._timer_camara.stop()
        self._modo_ajuste = False
        self._aplicar_zoom_factor(1.18)

    def alejar(self):
        self._timer_camara.stop()
        self._modo_ajuste = False
        self._aplicar_zoom_factor(1 / 1.18)

    def ajustar_a_pantalla(self):
        """
        Calcula los límites completos de la escena y ajusta el zoom con margen
        para mostrar toda la estructura sin recortes ni tamaños diminutos.
        """
        self._timer_camara.stop()
        rect = self.escena.itemsBoundingRect()
        if rect.isNull():
            return

        margen = 48
        rect_con_margen = rect.adjusted(-margen, -margen, margen, margen)
        vp = self.viewport().rect()
        if vp.width() <= 10 or vp.height() <= 10:
            return

        escala_x = vp.width() / max(1.0, rect_con_margen.width())
        escala_y = vp.height() / max(1.0, rect_con_margen.height())
        escala = min(escala_x, escala_y)
        escala = max(0.22, min(1.25, escala))

        self.establecer_zoom(escala)
        centro = rect_con_margen.center()
        self._cam_x = centro.x()
        self._cam_y = centro.y()
        self.centerOn(centro)
        self._modo_ajuste = True

    def centrar(self):
        """Alias compatible que ajusta toda la estructura a la pantalla."""
        self.ajustar_a_pantalla()

    def centrar_en(self, x, y, suave=True):
        """Desplaza la cámara hacia el punto (x, y), de forma suave o inmediata."""
        self._modo_ajuste = False
        self._destino_x = float(x)
        self._destino_y = float(y)

        if not suave:
            self._timer_camara.stop()
            self._cam_x = self._destino_x
            self._cam_y = self._destino_y
            self.centerOn(self._cam_x, self._cam_y)
            return

        centro_actual = self.mapToScene(self.viewport().rect().center())
        self._cam_x = centro_actual.x()
        self._cam_y = centro_actual.y()
        if not self._timer_camara.isActive():
            self._timer_camara.start(18)

    def _paso_camara(self):
        """Interpolación lineal sencilla hacia el nodo objetivo."""
        dx = self._destino_x - self._cam_x
        dy = self._destino_y - self._cam_y

        if abs(dx) < 1.5 and abs(dy) < 1.5:
            self._cam_x = self._destino_x
            self._cam_y = self._destino_y
            self.centerOn(self._cam_x, self._cam_y)
            self._timer_camara.stop()
            return

        self._cam_x += dx * 0.24
        self._cam_y += dy * 0.24
        self.centerOn(self._cam_x, self._cam_y)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self._modo_ajuste and not self.escena.itemsBoundingRect().isNull():
            self.ajustar_a_pantalla()


class VisualizadorArbolDecisiones(LienzoInteractivo):
    """Visualizador en tiempo real del Árbol Binario de Decisiones del Adivinador."""

    ANCHO_NODO = 142
    ALTO_NODO = 52
    ESPACIO_X = 26
    ESPACIO_Y = 96

    def __init__(self, parent=None):
        super().__init__(parent)
        self.seguimiento_automatico = True
        self.posiciones = {}
        self._ultimo_id_actual = None

        self._pulso_timer = QtCore.QTimer(self)
        self._pulso_timer.timeout.connect(self._alternar_pulso)
        self._pulso_activo = False
        self._ultimo_args = None

    def activar_seguimiento(self, activo):
        """Activa o desactiva el seguimiento automático del nodo actual."""
        self.seguimiento_automatico = bool(activo)
        if not self.seguimiento_automatico:
            self._timer_camara.stop()
        elif self._ultimo_id_actual in self.posiciones:
            self.centrar_en_actual(suave=True)

    def centrar_en_actual(self, suave=True):
        """Centra la cámara en el nodo actual con un zoom legible."""
        if self._ultimo_id_actual in self.posiciones:
            if self._zoom < 0.72:
                self.establecer_zoom(0.95)
            x, y = self.posiciones[self._ultimo_id_actual]
            self.centrar_en(x, y, suave=suave)
        else:
            self.ajustar_a_pantalla()

    def _alternar_pulso(self):
        self._pulso_activo = not self._pulso_activo
        if self._ultimo_args:
            self.dibujar(*self._ultimo_args, desde_timer=True)

    def _calcular_anchos(self, nodo, anchos):
        """Calcula recursivamente el ancho horizontal requerido por cada subárbol."""
        if nodo is None:
            return 0
        if nodo.es_hoja:
            anchos[nodo.id_nodo] = self.ANCHO_NODO
            return self.ANCHO_NODO
        w_izq = self._calcular_anchos(nodo.si, anchos)
        w_der = self._calcular_anchos(nodo.no, anchos)
        total = max(self.ANCHO_NODO, w_izq + w_der + self.ESPACIO_X)
        anchos[nodo.id_nodo] = total
        return total

    def _asignar_posiciones(self, nodo, x_centro, y, anchos):
        """Asigna coordenadas reales (x, y) a cada nodo sin superposiciones."""
        if nodo is None:
            return
        self.posiciones[nodo.id_nodo] = (x_centro, y)
        if nodo.es_hoja:
            return

        w_izq = anchos.get(nodo.si.id_nodo, self.ANCHO_NODO) if nodo.si else self.ANCHO_NODO
        w_der = anchos.get(nodo.no.id_nodo, self.ANCHO_NODO) if nodo.no else self.ANCHO_NODO
        total = w_izq + w_der + self.ESPACIO_X
        x_inicio = x_centro - total / 2

        if nodo.si:
            self._asignar_posiciones(nodo.si, x_inicio + w_izq / 2, y + self.ESPACIO_Y, anchos)
        if nodo.no:
            self._asignar_posiciones(
                nodo.no, x_inicio + w_izq + self.ESPACIO_X + w_der / 2, y + self.ESPACIO_Y, anchos
            )

    def _dibujar_aristas(self, nodo, visitados, id_actual):
        """Dibuja las conexiones Sí/No entre nodos padre e hijos."""
        if nodo is None or nodo.es_hoja:
            return
        x1, y1 = self.posiciones[nodo.id_nodo]
        for hijo, etiqueta in ((nodo.si, "Sí"), (nodo.no, "No")):
            if hijo is None:
                continue
            x2, y2 = self.posiciones[hijo.id_nodo]
            en_camino = (nodo.id_nodo in visitados) and (
                hijo.id_nodo in visitados or hijo.id_nodo == id_actual
            )
            color_linea = COLORES["verde_exito"] if en_camino else COLORES["beige_oscuro"]
            grosor = 2.6 if en_camino else 1.6
            pen = QtGui.QPen(QtGui.QColor(color_linea), grosor)
            self.escena.addLine(x1, y1 + self.ALTO_NODO / 2, x2, y2 - self.ALTO_NODO / 2, pen)

            mx, my = (x1 + x2) / 2, (y1 + y2) / 2 - 8
            txt = self.escena.addText(etiqueta)
            txt.setDefaultTextColor(
                QtGui.QColor(COLORES["naranja_oscuro"] if etiqueta == "Sí" else COLORES["texto_secundario"])
            )
            txt.setFont(QtGui.QFont("Segoe UI", 8, QtGui.QFont.Bold))
            txt.setPos(mx - 10, my)

            self._dibujar_aristas(hijo, visitados, id_actual)

    def _dibujar_nodos(self, nodo, visitados, id_actual, id_nuevo):
        """Dibuja cada nodo del árbol con su color según estado."""
        if nodo is None:
            return
        x, y = self.posiciones[nodo.id_nodo]
        rx = x - self.ANCHO_NODO / 2
        ry = y - self.ALTO_NODO / 2

        if id_nuevo and nodo.id_nodo == id_nuevo:
            fondo = "#BCE0B7" if self._pulso_activo else "#D7ECD3"
            borde = COLORES["verde_exito"]
            grosor = 2.8
        elif nodo.id_nodo == id_actual:
            fondo = COLORES["amarillo_pastel"]
            borde = COLORES["naranja_principal"]
            grosor = 3.0
        elif nodo.id_nodo in visitados:
            fondo = "#DCEBD9"
            borde = COLORES["verde_exito"]
            grosor = 2.0
        elif nodo.es_hoja:
            fondo = "#FCE8D5"
            borde = COLORES["naranja_principal"]
            grosor = 1.8
        else:
            fondo = COLORES["fondo_secundario"]
            borde = COLORES["beige_oscuro"]
            grosor = 1.5

        rect_item = QtWidgets.QGraphicsPathItem()
        path = QtGui.QPainterPath()
        path.addRoundedRect(rx, ry, self.ANCHO_NODO, self.ALTO_NODO, 10, 10)
        rect_item.setPath(path)
        rect_item.setBrush(QtGui.QBrush(QtGui.QColor(fondo)))
        rect_item.setPen(QtGui.QPen(QtGui.QColor(borde), grosor))
        rect_item.setToolTip(nodo.texto)
        self.escena.addItem(rect_item)

        texto_mostrar = nodo.texto
        if len(texto_mostrar) > 34:
            texto_mostrar = texto_mostrar[:31] + "..."

        etiqueta = QtWidgets.QGraphicsTextItem(texto_mostrar)
        etiqueta.setTextWidth(self.ANCHO_NODO - 12)
        etiqueta.setDefaultTextColor(QtGui.QColor(COLORES["texto_principal"]))
        fuente = QtGui.QFont("Segoe UI", 8, QtGui.QFont.Bold if nodo.es_hoja else QtGui.QFont.Normal)
        etiqueta.setFont(fuente)
        opcion = etiqueta.document().defaultTextOption()
        opcion.setAlignment(QtCore.Qt.AlignCenter)
        etiqueta.document().setDefaultTextOption(opcion)
        etiqueta.setPos(rx + 6, ry + 6)
        self.escena.addItem(etiqueta)

        if not nodo.es_hoja:
            self._dibujar_nodos(nodo.si, visitados, id_actual, id_nuevo)
            self._dibujar_nodos(nodo.no, visitados, id_actual, id_nuevo)

    def dibujar(self, raiz, id_actual=None, visitados=None, id_nuevo=None, desde_timer=False):
        """Dibuja el árbol real y actualiza el seguimiento suave si está activo."""
        nodo_cambio = id_actual != self._ultimo_id_actual
        primera_vez = len(self.posiciones) == 0
        self._ultimo_args = (raiz, id_actual, visitados, id_nuevo)
        self._ultimo_id_actual = id_actual

        if not desde_timer:
            if id_nuevo:
                if not self._pulso_timer.isActive():
                    self._pulso_timer.start(450)
            else:
                self._pulso_timer.stop()

        self.escena.clear()
        self.posiciones = {}
        if raiz is None:
            return

        visitados = visitados or set()
        anchos = {}
        self._calcular_anchos(raiz, anchos)
        self._asignar_posiciones(raiz, 0, 0, anchos)

        self._dibujar_aristas(raiz, visitados, id_actual)
        self._dibujar_nodos(raiz, visitados, id_actual, id_nuevo)

        # Dar margen amplio a la escena para permitir desplazamiento libre
        rect = self.escena.itemsBoundingRect()
        if not rect.isNull():
            self.escena.setSceneRect(rect.adjusted(-140, -140, 140, 140))

        if not desde_timer and self.seguimiento_automatico and (nodo_cambio or primera_vez):
            self.centrar_en_actual(suave=not primera_vez)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if not self._modo_ajuste and self.seguimiento_automatico and self._ultimo_id_actual in self.posiciones:
            x, y = self.posiciones[self._ultimo_id_actual]
            self.centrar_en(x, y, suave=False)


class VisualizadorLaboratorio(LienzoInteractivo):
    """Visualizador sincronizado para las 5 estructuras de datos del Laboratorio."""

    def dibujar_estructura(self, nombre_estructura, instancia, resaltado=None):
        """
        Dibuja el estado real de la estructura seleccionada.
        resaltado: dict opcional con {"accion": ..., "valor": ..., "indice": ...}
        """
        self.escena.clear()
        resaltado = resaltado or {}

        if nombre_estructura == "Árbol Binario de Búsqueda":
            self._dibujar_bst(instancia, resaltado)
        elif nombre_estructura == "Pila":
            self._dibujar_pila(instancia, resaltado)
        elif nombre_estructura == "Cola":
            self._dibujar_cola(instancia, resaltado)
        elif nombre_estructura == "Lista Enlazada":
            self._dibujar_lista(instancia, resaltado)
        elif nombre_estructura == "Tabla Hash":
            self._dibujar_hash(instancia, resaltado)

        self.ajustar_a_pantalla()

    def _dibujar_mensaje_vacio(self, texto):
        item = self.escena.addText(texto)
        item.setDefaultTextColor(QtGui.QColor(COLORES["texto_secundario"]))
        item.setFont(QtGui.QFont("Segoe UI", 12, QtGui.QFont.Medium))
        item.setPos(-120, -15)

    def _color_por_accion(self, accion, es_objetivo):
        if not es_objetivo:
            return COLORES["panel"], COLORES["naranja_principal"]
        if accion in ("encontrado", "crear", "insertar", "insertar_cima", "insertar_final"):
            return "#D7ECD3", COLORES["verde_exito"]
        if accion in ("eliminar", "eliminar_cima", "eliminar_frente", "error", "colision"):
            return "#F8DCD6", COLORES["rojo_error"]
        return COLORES["amarillo_pastel"], COLORES["naranja_oscuro"]

    def _dibujar_bst(self, arbol, resaltado):
        if arbol.raiz is None:
            self._dibujar_mensaje_vacio("Árbol vacío. Usa arbol.insertar(valor) para comenzar.")
            return

        radio = 24
        espacio_y = 78
        anchos = {}

        def _calc(nodo):
            if nodo is None:
                return 0
            wi = _calc(nodo.izquierdo)
            wd = _calc(nodo.derecho)
            anchos[id(nodo)] = max(62, wi + wd + 24)
            return anchos[id(nodo)]

        _calc(arbol.raiz)
        pos = {}

        def _pos(nodo, cx, y):
            if nodo is None:
                return
            pos[id(nodo)] = (cx, y)
            wi = anchos[id(nodo.izquierdo)] if nodo.izquierdo else 32
            wd = anchos[id(nodo.derecho)] if nodo.derecho else 32
            total = wi + wd + 24
            x0 = cx - total / 2
            if nodo.izquierdo:
                _pos(nodo.izquierdo, x0 + wi / 2, y + espacio_y)
            if nodo.derecho:
                _pos(nodo.derecho, x0 + wi + 24 + wd / 2, y + espacio_y)

        _pos(arbol.raiz, 0, 0)

        def _aristas(nodo):
            if nodo is None:
                return
            x1, y1 = pos[id(nodo)]
            for hijo in (nodo.izquierdo, nodo.derecho):
                if hijo is not None:
                    x2, y2 = pos[id(hijo)]
                    self.escena.addLine(
                        x1, y1, x2, y2, QtGui.QPen(QtGui.QColor(COLORES["beige_oscuro"]), 2.2)
                    )
                    _aristas(hijo)

        _aristas(arbol.raiz)

        val_res = resaltado.get("valor")
        accion = resaltado.get("accion", "")

        def _nodos(nodo):
            if nodo is None:
                return
            x, y = pos[id(nodo)]
            es_obj = val_res is not None and nodo.valor == val_res
            fondo, borde = self._color_por_accion(accion, es_obj)

            elipse = self.escena.addEllipse(
                x - radio,
                y - radio,
                radio * 2,
                radio * 2,
                QtGui.QPen(QtGui.QColor(borde), 2.6 if es_obj else 2.0),
                QtGui.QBrush(QtGui.QColor(fondo)),
            )
            elipse.setZValue(2)

            txt = self.escena.addText(str(nodo.valor))
            txt.setDefaultTextColor(QtGui.QColor(COLORES["texto_principal"]))
            txt.setFont(QtGui.QFont("Segoe UI", 10, QtGui.QFont.Bold))
            br = txt.boundingRect()
            txt.setPos(x - br.width() / 2, y - br.height() / 2)
            txt.setZValue(3)

            _nodos(nodo.izquierdo)
            _nodos(nodo.derecho)

        _nodos(arbol.raiz)

    def _dibujar_pila(self, pila, resaltado):
        elementos = pila.mostrar()
        if not elementos:
            self._dibujar_mensaje_vacio("Pila vacía (LIFO). Usa pila.push(valor) para apilar.")
            return

        ancho = 130
        alto = 42
        gap = 8
        val_res = resaltado.get("valor")
        accion = resaltado.get("accion", "")

        for idx, val in enumerate(elementos):
            y = idx * (alto + gap)
            es_cima = idx == 0
            es_obj = (val_res is not None and val == val_res and es_cima)
            fondo, borde = self._color_por_accion(accion, es_obj)
            if not es_obj and es_cima:
                fondo = COLORES["amarillo_pastel"]

            rect = QtWidgets.QGraphicsPathItem()
            path = QtGui.QPainterPath()
            path.addRoundedRect(0, y, ancho, alto, 9, 9)
            rect.setPath(path)
            rect.setBrush(QtGui.QBrush(QtGui.QColor(fondo)))
            rect.setPen(QtGui.QPen(QtGui.QColor(borde), 2.4 if es_cima else 1.8))
            self.escena.addItem(rect)

            txt = self.escena.addText(str(val))
            txt.setDefaultTextColor(QtGui.QColor(COLORES["texto_principal"]))
            txt.setFont(QtGui.QFont("Segoe UI", 11, QtGui.QFont.Bold))
            br = txt.boundingRect()
            txt.setPos((ancho - br.width()) / 2, y + (alto - br.height()) / 2)

            if es_cima:
                lbl = self.escena.addText("◀ CIMA (Top)")
                lbl.setDefaultTextColor(QtGui.QColor(COLORES["naranja_oscuro"]))
                lbl.setFont(QtGui.QFont("Segoe UI", 9, QtGui.QFont.Bold))
                lbl.setPos(ancho + 12, y + 10)

        base_y = len(elementos) * (alto + gap) + 4
        self.escena.addLine(
            -15, base_y, ancho + 15, base_y, QtGui.QPen(QtGui.QColor(COLORES["texto_secundario"]), 3)
        )
        lbl_base = self.escena.addText("BASE")
        lbl_base.setDefaultTextColor(QtGui.QColor(COLORES["texto_secundario"]))
        lbl_base.setFont(QtGui.QFont("Segoe UI", 8, QtGui.QFont.Bold))
        lbl_base.setPos(ancho / 2 - 18, base_y + 4)

    def _dibujar_cola(self, cola, resaltado):
        elementos = cola.mostrar()
        if not elementos:
            self._dibujar_mensaje_vacio("Cola vacía (FIFO). Usa cola.enqueue(valor) para encolar.")
            return

        ancho = 96
        alto = 48
        gap = 28
        val_res = resaltado.get("valor")
        accion = resaltado.get("accion", "")

        for idx, val in enumerate(elementos):
            x = idx * (ancho + gap)
            es_frente = idx == 0
            es_final = idx == len(elementos) - 1
            es_obj = val_res is not None and val == val_res and (es_frente or es_final)
            fondo, borde = self._color_por_accion(accion, es_obj)
            if not es_obj and es_frente:
                fondo = COLORES["amarillo_pastel"]

            rect = QtWidgets.QGraphicsPathItem()
            path = QtGui.QPainterPath()
            path.addRoundedRect(x, 0, ancho, alto, 9, 9)
            rect.setPath(path)
            rect.setBrush(QtGui.QBrush(QtGui.QColor(fondo)))
            rect.setPen(QtGui.QPen(QtGui.QColor(borde), 2.2 if es_frente else 1.8))
            self.escena.addItem(rect)

            txt = self.escena.addText(str(val))
            txt.setDefaultTextColor(QtGui.QColor(COLORES["texto_principal"]))
            txt.setFont(QtGui.QFont("Segoe UI", 11, QtGui.QFont.Bold))
            br = txt.boundingRect()
            txt.setPos(x + (ancho - br.width()) / 2, (alto - br.height()) / 2)

            if idx < len(elementos) - 1:
                self._dibujar_flecha(x + ancho, alto / 2, x + ancho + gap, alto / 2)

            if es_frente:
                lbl_f = self.escena.addText("FRENTE (Sale) ▲")
                lbl_f.setDefaultTextColor(QtGui.QColor(COLORES["naranja_oscuro"]))
                lbl_f.setFont(QtGui.QFont("Segoe UI", 8, QtGui.QFont.Bold))
                lbl_f.setPos(x, alto + 10)
            if es_final:
                lbl_fin = self.escena.addText("▼ FINAL (Entra)")
                lbl_fin.setDefaultTextColor(QtGui.QColor(COLORES["verde_exito"]))
                lbl_fin.setFont(QtGui.QFont("Segoe UI", 8, QtGui.QFont.Bold))
                lbl_fin.setPos(x, -26)

    def _dibujar_lista(self, lista, resaltado):
        elementos = lista.mostrar()
        if not elementos:
            self._dibujar_mensaje_vacio("Lista vacía. Usa lista.insertar_final(valor) para agregar nodos.")
            return

        ancho_val = 66
        ancho_ptr = 28
        ancho_total = ancho_val + ancho_ptr
        alto = 44
        gap = 34
        idx_res = resaltado.get("indice")
        accion = resaltado.get("accion", "")

        for idx, val in enumerate(elementos):
            x = idx * (ancho_total + gap)
            es_obj = idx_res is not None and idx == idx_res
            fondo, borde = self._color_por_accion(accion, es_obj)

            self.escena.addRect(
                x, 0, ancho_val, alto,
                QtGui.QPen(QtGui.QColor(borde), 2.2 if es_obj else 1.8),
                QtGui.QBrush(QtGui.QColor(fondo)),
            )
            self.escena.addRect(
                x + ancho_val, 0, ancho_ptr, alto,
                QtGui.QPen(QtGui.QColor(borde), 1.8),
                QtGui.QBrush(QtGui.QColor(COLORES["fondo_secundario"])),
            )

            txt = self.escena.addText(str(val))
            txt.setDefaultTextColor(QtGui.QColor(COLORES["texto_principal"]))
            txt.setFont(QtGui.QFont("Segoe UI", 10, QtGui.QFont.Bold))
            br = txt.boundingRect()
            txt.setPos(x + (ancho_val - br.width()) / 2, (alto - br.height()) / 2)

            idx_lbl = self.escena.addText(f"[{idx}]")
            idx_lbl.setDefaultTextColor(QtGui.QColor(COLORES["texto_secundario"]))
            idx_lbl.setFont(QtGui.QFont("Segoe UI", 8))
            idx_lbl.setPos(x + 22, alto + 6)

            if idx == 0:
                cab = self.escena.addText("CABEZA ▼")
                cab.setDefaultTextColor(QtGui.QColor(COLORES["naranja_oscuro"]))
                cab.setFont(QtGui.QFont("Segoe UI", 8, QtGui.QFont.Bold))
                cab.setPos(x + 6, -24)

            if idx < len(elementos) - 1:
                self._dibujar_flecha(
                    x + ancho_val + ancho_ptr / 2,
                    alto / 2,
                    x + ancho_total + gap,
                    alto / 2,
                )
            else:
                self._dibujar_flecha(
                    x + ancho_val + ancho_ptr / 2,
                    alto / 2,
                    x + ancho_total + 24,
                    alto / 2,
                )
                nulo = self.escena.addText("None")
                nulo.setDefaultTextColor(QtGui.QColor(COLORES["texto_secundario"]))
                nulo.setFont(QtGui.QFont("Consolas", 9, QtGui.QFont.Bold))
                nulo.setPos(x + ancho_total + 26, alto / 2 - 11)

    def _dibujar_hash(self, tabla, resaltado):
        cubetas = tabla.obtener_cubetas()
        alto_cubeta = 36
        ancho_cubeta = 58
        gap_y = 12
        idx_res = resaltado.get("indice")
        accion = resaltado.get("accion", "")

        for i, cadena in enumerate(cubetas):
            y = i * (alto_cubeta + gap_y)
            es_idx = idx_res is not None and i == idx_res
            fondo_c, borde_c = self._color_por_accion(accion, es_idx)
            if not es_idx:
                fondo_c = COLORES["fondo_secundario"]
                borde_c = COLORES["beige_oscuro"]

            self.escena.addRect(
                0, y, ancho_cubeta, alto_cubeta,
                QtGui.QPen(QtGui.QColor(borde_c), 2.2 if es_idx else 1.6),
                QtGui.QBrush(QtGui.QColor(fondo_c)),
            )
            lbl_i = self.escena.addText(f"[{i}]")
            lbl_i.setDefaultTextColor(QtGui.QColor(COLORES["texto_principal"]))
            lbl_i.setFont(QtGui.QFont("Consolas", 10, QtGui.QFont.Bold))
            lbl_i.setPos(14, y + 6)

            if not cadena:
                vacio = self.escena.addText("—")
                vacio.setDefaultTextColor(QtGui.QColor(COLORES["texto_secundario"]))
                vacio.setPos(ancho_cubeta + 16, y + 6)
                continue

            x_actual = ancho_cubeta + 30
            self._dibujar_flecha(ancho_cubeta, y + alto_cubeta / 2, x_actual, y + alto_cubeta / 2)

            for j, (clave, valor) in enumerate(cadena):
                texto_par = f"{clave}: {valor}"
                ancho_par = max(115, len(texto_par) * 8 + 20)
                es_colision = len(cadena) > 1
                fondo_n = COLORES["amarillo_pastel"] if es_colision else COLORES["panel"]
                borde_n = COLORES["naranja_oscuro"] if es_colision else COLORES["naranja_principal"]

                rect = QtWidgets.QGraphicsPathItem()
                path = QtGui.QPainterPath()
                path.addRoundedRect(x_actual, y, ancho_par, alto_cubeta, 8, 8)
                rect.setPath(path)
                rect.setBrush(QtGui.QBrush(QtGui.QColor(fondo_n)))
                rect.setPen(QtGui.QPen(QtGui.QColor(borde_n), 1.8))
                self.escena.addItem(rect)

                txt = self.escena.addText(texto_par)
                txt.setDefaultTextColor(QtGui.QColor(COLORES["texto_principal"]))
                txt.setFont(QtGui.QFont("Segoe UI", 9, QtGui.QFont.Bold))
                txt.setPos(x_actual + 8, y + 6)

                if j < len(cadena) - 1:
                    self._dibujar_flecha(
                        x_actual + ancho_par,
                        y + alto_cubeta / 2,
                        x_actual + ancho_par + 26,
                        y + alto_cubeta / 2,
                    )
                x_actual += ancho_par + 26

            if len(cadena) > 1:
                aviso = self.escena.addText(f"Colisión ({len(cadena)})")
                aviso.setDefaultTextColor(QtGui.QColor(COLORES["naranja_oscuro"]))
                aviso.setFont(QtGui.QFont("Segoe UI", 8, QtGui.QFont.Bold))
                aviso.setPos(x_actual - 16, y + 7)

    def _dibujar_flecha(self, x1, y1, x2, y2):
        pen = QtGui.QPen(QtGui.QColor(COLORES["texto_secundario"]), 2.0)
        self.escena.addLine(x1, y1, x2, y2, pen)
        punta = QtGui.QPolygonF(
            [
                QtCore.QPointF(x2, y2),
                QtCore.QPointF(x2 - 7, y2 - 4),
                QtCore.QPointF(x2 - 7, y2 + 4),
            ]
        )
        self.escena.addPolygon(punta, pen, QtGui.QBrush(QtGui.QColor(COLORES["texto_secundario"])))
