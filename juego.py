"""
Motor del juego Adivinador de DECODI.
Utiliza un ArbolDecisiones real para recorrer preguntas y una Pila real
para almacenar el historial de la partida y permitir retroceder.
"""

from pila import Pila


class MotorAdivinador:
    """Administra el flujo de una partida del Adivinador."""

    def __init__(self, arbol_decisiones):
        self.arbol = arbol_decisiones
        self.nodo_actual = None
        self.historial = Pila()  # Pila real para registrar (nodo, respuesta)
        self.nodos_visitados = set()
        self.ultimo_nodo_aprendido = None
        self.en_curso = False
        self.iniciar_partida()

    def iniciar_partida(self):
        """Reinicia la partida desde la raíz del árbol de decisiones."""
        self.nodo_actual = self.arbol.raiz
        self.historial.reiniciar()
        self.nodos_visitados = set()
        self.ultimo_nodo_aprendido = None
        self.en_curso = True
        if self.nodo_actual is not None:
            self.nodos_visitados.add(self.nodo_actual.id_nodo)

    def esta_en_hoja(self):
        """Retorna True si el nodo actual es una hoja (propuesta de concepto)."""
        return self.nodo_actual is not None and self.nodo_actual.es_hoja

    def puede_retroceder(self):
        """Indica si hay pasos previos en la pila de historial."""
        return not self.historial.is_empty()

    def responder(self, es_si):
        """
        Avanza por la rama 'Sí' o 'No' desde un nodo de pregunta.
        Guarda el paso actual en la pila de historial.
        """
        if self.nodo_actual is None or self.nodo_actual.es_hoja:
            return False

        registro = {
            "nodo": self.nodo_actual,
            "pregunta": self.nodo_actual.texto,
            "respuesta": "Sí" if es_si else "No",
        }
        self.historial.push(registro)

        siguiente = self.nodo_actual.si if es_si else self.nodo_actual.no
        if siguiente is None:
            return False

        self.nodo_actual = siguiente
        self.nodos_visitados.add(self.nodo_actual.id_nodo)
        return True

    def retroceder(self):
        """
        Desapila el último paso realizado y regresa al nodo de pregunta anterior.
        Retorna True si se pudo retroceder.
        """
        if self.historial.is_empty():
            return False

        if self.nodo_actual is not None:
            self.nodos_visitados.discard(self.nodo_actual.id_nodo)

        res = self.historial.pop()
        if not res["exito"]:
            return False

        registro = res["valor"]
        self.nodo_actual = registro["nodo"]
        self.nodos_visitados.add(self.nodo_actual.id_nodo)
        return True

    def obtener_historial(self):
        """
        Retorna el historial de preguntas en orden cronológico (desde la primera hasta la última).
        """
        elementos = self.historial.mostrar()  # Viene de cima a base
        return list(reversed(elementos))

    def aprender(self, nuevo_concepto, nueva_pregunta, respuesta_nuevo_si, descripcion=""):
        """
        Delega al árbol el aprendizaje de un nuevo concepto en la hoja actual
        y marca el nodo recién creado para destacarlo en el visualizador.
        """
        if self.nodo_actual is None or not self.nodo_actual.es_hoja:
            return None

        id_nuevo = self.arbol.aprender(
            nodo_hoja=self.nodo_actual,
            nuevo_concepto=nuevo_concepto.strip(),
            nueva_pregunta=nueva_pregunta.strip(),
            respuesta_nuevo_si=respuesta_nuevo_si,
            descripcion=descripcion.strip(),
        )
        self.ultimo_nodo_aprendido = id_nuevo
        self.en_curso = False
        return id_nuevo

    def progreso_estimado(self):
        """Calcula un porcentaje aproximado (0 a 100) según la profundidad recorrida."""
        if self.esta_en_hoja():
            return 100
        altura = max(1, self.arbol.altura_maxima() - 1)
        pasos = self.historial.tamanio()
        porcentaje = int((pasos / altura) * 100)
        return min(95, max(5, porcentaje))
