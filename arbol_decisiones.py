"""
Módulo de Árbol Binario de Decisiones para el juego Adivinador de DECODI.
Administra preguntas de Sí/No, conceptos en las hojas, aprendizaje dinámico
y persistencia en archivos JSON.
"""

import json
import os


class NodoDecision:
    """
    Nodo de un árbol binario de decisiones.
    Si es_hoja es True, representa un concepto final; de lo contrario, una pregunta.
    """

    def __init__(self, texto, es_hoja=False, descripcion="", id_nodo=None):
        self.id_nodo = id_nodo
        self.texto = texto
        self.es_hoja = es_hoja
        self.descripcion = descripcion
        self.si = None  # Rama izquierda: respuesta "Sí"
        self.no = None  # Rama derecha: respuesta "No"

    def to_dict(self):
        """Convierte el subárbol a diccionario serializable en JSON."""
        data = {
            "id_nodo": self.id_nodo,
            "texto": self.texto,
            "es_hoja": self.es_hoja,
        }
        if self.es_hoja:
            data["descripcion"] = self.descripcion
        else:
            data["si"] = self.si.to_dict() if self.si else None
            data["no"] = self.no.to_dict() if self.no else None
        return data

    @staticmethod
    def from_dict(data):
        """Reconstruye un subárbol a partir de un diccionario JSON."""
        nodo = NodoDecision(
            texto=data.get("texto", ""),
            es_hoja=data.get("es_hoja", False),
            descripcion=data.get("descripcion", ""),
            id_nodo=data.get("id_nodo"),
        )
        if not nodo.es_hoja:
            if data.get("si"):
                nodo.si = NodoDecision.from_dict(data["si"])
            if data.get("no"):
                nodo.no = NodoDecision.from_dict(data["no"])
        return nodo


# Catálogo inicial de conceptos de programación y estructuras de datos
CONCEPTOS_INICIALES = {
    "Variable": "Espacio en memoria identificado por un nombre que almacena un valor modificable durante la ejecución.",
    "Constante": "Identificador cuyo valor permanece fijo y no cambia durante la ejecución del programa.",
    "Función": "Bloque de código reutilizable con un nombre que realiza una tarea específica y puede devolver un valor.",
    "Parámetro": "Variable declarada en la definición de una función para recibir datos de entrada al invocarla.",
    "Condicional": "Estructura de control que evalúa una condición lógica para decidir qué bloque de código ejecutar.",
    "If": "Sentencia condicional que ejecuta un bloque de instrucciones únicamente si su condición es verdadera.",
    "Else": "Rama alternativa de una sentencia condicional que se ejecuta cuando la condición del If resulta falsa.",
    "For": "Ciclo de repetición ideal cuando se conoce de antemano el número de iteraciones o se recorre una colección.",
    "While": "Ciclo que repite un bloque de instrucciones mientras una condición lógica continúe siendo verdadera.",
    "Arreglo": "Estructura de tamaño fijo que almacena elementos del mismo tipo en posiciones contiguas de memoria.",
    "Lista": "Colección ordenada y dinámica de elementos a los que se puede acceder y modificar por índice.",
    "Pila": "Estructura lineal LIFO donde el último elemento en entrar es el primero en salir (push y pop).",
    "Cola": "Estructura lineal FIFO donde el primer elemento en entrar es el primero en salir (enqueue y dequeue).",
    "Lista enlazada": "Colección dinámica formada por nodos donde cada uno guarda un dato y la referencia al siguiente.",
    "Nodo": "Unidad básica de estructuras dinámicas que almacena información y enlaces hacia otros nodos.",
    "Árbol binario": "Estructura jerárquica en la que cada nodo puede tener como máximo dos hijos: izquierdo y derecho.",
    "Recursividad": "Técnica en la que una función se llama a sí misma para resolver subproblemas más pequeños hasta un caso base.",
    "Algoritmo": "Conjunto ordenado, finito y preciso de pasos para resolver un problema o realizar un cálculo.",
    "Búsqueda": "Algoritmo encargado de localizar un elemento específico dentro de una estructura de datos.",
    "Ordenamiento": "Algoritmo que reorganiza los elementos de una colección siguiendo un criterio ascendente o descendente.",
    "Tabla hash": "Estructura que asocia claves con valores mediante una función hash para lograr accesos muy rápidos.",
    "Grafo": "Estructura no lineal compuesta por vértices (nodos) conectados entre sí mediante aristas.",
}


class ArbolDecisiones:
    """Administra el árbol binario de decisiones del Adivinador y su guardado en JSON."""

    def __init__(self, ruta_arbol="datos/arbol_decisiones.json", ruta_conceptos="datos/conceptos.json"):
        self.ruta_arbol = ruta_arbol
        self.ruta_conceptos = ruta_conceptos
        self.raiz = None
        self.conceptos = {}
        self._contador_id = 1
        self.cargar()

    def _siguiente_id(self):
        nid = f"n{self._contador_id}"
        self._contador_id += 1
        return nid

    def _asignar_ids_faltantes(self, nodo):
        """Asegura que cada nodo tenga un identificador único para el visualizador."""
        if nodo is None:
            return
        if not nodo.id_nodo:
            nodo.id_nodo = self._siguiente_id()
        else:
            # Mantener el contador por encima de los IDs existentes
            if nodo.id_nodo.startswith("n") and nodo.id_nodo[1:].isdigit():
                num = int(nodo.id_nodo[1:])
                if num >= self._contador_id:
                    self._contador_id = num + 1
        self._asignar_ids_faltantes(nodo.si)
        self._asignar_ids_faltantes(nodo.no)

    def construir_arbol_inicial(self):
        """Construye un árbol de decisiones balanceado con los 22 conceptos iniciales."""
        self.conceptos = dict(CONCEPTOS_INICIALES)
        self._contador_id = 1

        def hoja(nombre):
            return NodoDecision(
                texto=nombre,
                es_hoja=True,
                descripcion=self.conceptos.get(nombre, ""),
                id_nodo=self._siguiente_id(),
            )

        def preg(texto, rama_si, rama_no):
            n = NodoDecision(texto=texto, es_hoja=False, id_nodo=self._siguiente_id())
            n.si = rama_si
            n.no = rama_no
            return n

        # Rama SÍ: ¿Es una estructura o colección para organizar datos?
        rama_lineal_dinamica = preg(
            "¿Funciona estrictamente bajo el orden LIFO (último en entrar, primero en salir)?",
            hoja("Pila"),
            preg(
                "¿Funciona bajo el orden FIFO (primero en entrar, primero en salir)?",
                hoja("Cola"),
                preg(
                    "¿Cada elemento apunta explícitamente al siguiente mediante referencias?",
                    hoja("Lista enlazada"),
                    hoja("Lista"),
                ),
            ),
        )

        rama_estructuras = preg(
            "¿Almacena los datos de forma lineal o secuencial?",
            preg(
                "¿Tiene tamaño fijo y elementos contiguos en memoria?",
                hoja("Arreglo"),
                rama_lineal_dinamica,
            ),
            preg(
                "¿Utiliza pares clave-valor calculados con una función hash?",
                hoja("Tabla hash"),
                preg(
                    "¿Cada nodo tiene como máximo dos hijos (izquierdo y derecho)?",
                    hoja("Árbol binario"),
                    preg(
                        "¿Representa conexiones libres entre vértices y aristas?",
                        hoja("Grafo"),
                        hoja("Nodo"),
                    ),
                ),
            ),
        )

        # Rama NO: Conceptos de programación, control, funciones y algoritmos
        rama_control = preg(
            "¿Sirve para repetir instrucciones en un ciclo?",
            preg(
                "¿Se usa principalmente cuando conoces cuántas veces se repetirá?",
                hoja("For"),
                hoja("While"),
            ),
            preg(
                "¿Representa la rama que se ejecuta cuando la condición principal es falsa?",
                hoja("Else"),
                preg(
                    "¿Es la palabra clave específica que evalúa la condición inicial?",
                    hoja("If"),
                    hoja("Condicional"),
                ),
            ),
        )

        rama_algoritmos = preg(
            "¿Es una técnica donde una función se llama a sí misma?",
            hoja("Recursividad"),
            preg(
                "¿Su objetivo principal es encontrar un dato específico?",
                hoja("Búsqueda"),
                preg(
                    "¿Su objetivo principal es acomodar elementos de menor a mayor o viceversa?",
                    hoja("Ordenamiento"),
                    hoja("Algoritmo"),
                ),
            ),
        )

        rama_otros = preg(
            "¿Almacena un único dato en memoria?",
            preg(
                "¿Su valor puede cambiar durante la ejecución del programa?",
                hoja("Variable"),
                hoja("Constante"),
            ),
            preg(
                "¿Está relacionado con bloques de código reutilizables (funciones)?",
                preg(
                    "¿Es el dato de entrada que recibe la función en su definición?",
                    hoja("Parámetro"),
                    hoja("Función"),
                ),
                rama_algoritmos,
            ),
        )

        self.raiz = preg(
            "¿Tu concepto es una estructura de datos o unidad de almacenamiento para organizar varios datos?",
            rama_estructuras,
            preg(
                "¿Pertenece a las estructuras de control de flujo (decisiones o ciclos)?",
                rama_control,
                rama_otros,
            ),
        )

    def cargar(self):
        """Carga el árbol y el catálogo desde JSON; si fallan o no existen, crea los iniciales."""
        cargado = False
        if os.path.exists(self.ruta_arbol):
            try:
                with open(self.ruta_arbol, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.raiz = NodoDecision.from_dict(data)
                self._asignar_ids_faltantes(self.raiz)
                cargado = self.raiz is not None
            except (OSError, json.JSONDecodeError, TypeError):
                cargado = False

        if os.path.exists(self.ruta_conceptos):
            try:
                with open(self.ruta_conceptos, "r", encoding="utf-8") as f:
                    self.conceptos = json.load(f)
            except (OSError, json.JSONDecodeError):
                self.conceptos = dict(CONCEPTOS_INICIALES)
        else:
            self.conceptos = dict(CONCEPTOS_INICIALES)

        if not cargado:
            self.construir_arbol_inicial()
            self.guardar()
        elif not os.path.exists(self.ruta_conceptos):
            self.guardar()

    def guardar(self):
        """Guarda el árbol de decisiones y los conceptos en archivos JSON."""
        for ruta in (self.ruta_arbol, self.ruta_conceptos):
            carpeta = os.path.dirname(ruta)
            if carpeta:
                os.makedirs(carpeta, exist_ok=True)

        with open(self.ruta_arbol, "w", encoding="utf-8") as f:
            json.dump(self.raiz.to_dict(), f, ensure_ascii=False, indent=2)

        with open(self.ruta_conceptos, "w", encoding="utf-8") as f:
            json.dump(self.conceptos, f, ensure_ascii=False, indent=2)

    def aprender(self, nodo_hoja, nuevo_concepto, nueva_pregunta, respuesta_nuevo_si, descripcion=""):
        """
        Transforma una hoja equivocada en un nodo de pregunta y coloca el concepto
        nuevo y el anterior en las ramas correspondientes. Persiste en JSON.
        Retorna el ID del nodo recién insertado.
        """
        concepto_anterior = nodo_hoja.texto
        desc_anterior = nodo_hoja.descripcion or self.conceptos.get(concepto_anterior, "")

        if not descripcion:
            descripcion = f"Concepto agregado por el estudiante durante el Adivinador."

        self.conceptos[nuevo_concepto] = descripcion

        nodo_nuevo = NodoDecision(
            texto=nuevo_concepto,
            es_hoja=True,
            descripcion=descripcion,
            id_nodo=self._siguiente_id(),
        )
        nodo_anterior = NodoDecision(
            texto=concepto_anterior,
            es_hoja=True,
            descripcion=desc_anterior,
            id_nodo=self._siguiente_id(),
        )

        # Convertimos la hoja actual en un nodo de pregunta
        pregunta_limpia = nueva_pregunta.strip()
        if not pregunta_limpia.startswith("¿"):
            pregunta_limpia = "¿" + pregunta_limpia
        if not pregunta_limpia.endswith("?"):
            pregunta_limpia = pregunta_limpia + "?"

        nodo_hoja.texto = pregunta_limpia
        nodo_hoja.es_hoja = False
        nodo_hoja.descripcion = ""

        if respuesta_nuevo_si:
            nodo_hoja.si = nodo_nuevo
            nodo_hoja.no = nodo_anterior
        else:
            nodo_hoja.si = nodo_anterior
            nodo_hoja.no = nodo_nuevo

        self.guardar()
        return nodo_nuevo.id_nodo

    def obtener_conceptos(self):
        """Retorna una lista ordenada de tuplas (concepto, descripcion) presentes en el árbol."""
        encontrados = {}

        def _rec(nodo):
            if nodo is None:
                return
            if nodo.es_hoja:
                encontrados[nodo.texto] = nodo.descripcion or self.conceptos.get(nodo.texto, "")
            else:
                _rec(nodo.si)
                _rec(nodo.no)

        _rec(self.raiz)
        return sorted(encontrados.items(), key=lambda par: par[0].lower())

    def contar_conceptos(self):
        """Cuenta cuántas hojas (conceptos) existen actualmente en el árbol."""
        return len(self.obtener_conceptos())

    def altura_maxima(self):
        """Calcula la altura máxima del árbol para estimar el progreso de la partida."""
        def _alt(nodo):
            if nodo is None or nodo.es_hoja:
                return 1
            return 1 + max(_alt(nodo.si), _alt(nodo.no))

        return _alt(self.raiz)

    def reiniciar_predeterminado(self):
        """Restaura el árbol y catálogo a su estado inicial."""
        self.construir_arbol_inicial()
        self.guardar()
