"""
Módulo de Cola (Queue) implementada manualmente mediante nodos enlazados.
Sigue el principio FIFO (First In, First Out): el primer elemento en entrar
es el primero en salir.
"""


class NodoCola:
    """Representa un nodo individual dentro de la cola."""

    def __init__(self, valor):
        self.valor = valor
        self.siguiente = None


class Cola:
    """Estructura de datos Cola (FIFO) con punteros explícitos al frente y al final."""

    def __init__(self):
        self.frente = None
        self.final = None
        self._tamanio = 0

    def is_empty(self):
        """Retorna True si la cola está vacía."""
        return self.frente is None

    def tamanio(self):
        """Retorna el número de elementos en la cola."""
        return self._tamanio

    def enqueue(self, valor):
        """
        Agrega un elemento al final de la cola.
        Complejidad temporal: O(1).
        """
        nuevo_nodo = NodoCola(valor)
        if self.is_empty():
            self.frente = nuevo_nodo
            self.final = nuevo_nodo
        else:
            self.final.siguiente = nuevo_nodo
            self.final = nuevo_nodo
        self._tamanio += 1

        pasos = [
            {
                "accion": "crear",
                "valor": valor,
                "descripcion": f"Se crea un nuevo nodo con {repr(valor)}.",
            },
            {
                "accion": "insertar_final",
                "valor": valor,
                "descripcion": f"Se coloca {repr(valor)} al final de la cola (O(1)).",
            },
        ]
        return {
            "exito": True,
            "valor": valor,
            "mensaje": f"enqueue({repr(valor)}): elemento agregado al final de la cola.",
            "pasos": pasos,
        }

    def dequeue(self):
        """
        Retira y retorna el elemento ubicado en el frente de la cola.
        Complejidad temporal: O(1).
        """
        if self.is_empty():
            return {
                "exito": False,
                "valor": None,
                "mensaje": "Error: la cola está vacía, no se puede ejecutar dequeue().",
                "pasos": [
                    {
                        "accion": "error",
                        "valor": None,
                        "descripcion": "La cola está vacía. No hay elemento al frente para retirar.",
                    }
                ],
            }

        nodo_frente = self.frente
        valor = nodo_frente.valor
        self.frente = nodo_frente.siguiente
        if self.frente is None:
            self.final = None
        nodo_frente.siguiente = None
        self._tamanio -= 1

        pasos = [
            {
                "accion": "resaltar_frente",
                "valor": valor,
                "descripcion": f"Se identifica el primer elemento (frente): {repr(valor)}.",
            },
            {
                "accion": "eliminar_frente",
                "valor": valor,
                "descripcion": f"Se retira {repr(valor)} del frente siguiendo el orden FIFO (O(1)).",
            },
        ]
        return {
            "exito": True,
            "valor": valor,
            "mensaje": f"dequeue() -> {repr(valor)}: se retiró el primer elemento de la cola.",
            "pasos": pasos,
        }

    def peek(self):
        """
        Consulta el elemento del frente sin retirarlo de la cola.
        Complejidad temporal: O(1).
        """
        if self.is_empty():
            return {
                "exito": False,
                "valor": None,
                "mensaje": "La cola está vacía: peek() no encontró elementos.",
                "pasos": [
                    {
                        "accion": "error",
                        "valor": None,
                        "descripcion": "La cola está vacía, no hay elemento en el frente.",
                    }
                ],
            }

        valor = self.frente.valor
        return {
            "exito": True,
            "valor": valor,
            "mensaje": f"peek() -> {repr(valor)}: elemento actual en el frente.",
            "pasos": [
                {
                    "accion": "resaltar_frente",
                    "valor": valor,
                    "descripcion": f"El frente actual es {repr(valor)} (sin modificar la cola).",
                }
            ],
        }

    def mostrar(self):
        """Retorna una lista de valores desde el frente hasta el final."""
        elementos = []
        actual = self.frente
        while actual is not None:
            elementos.append(actual.valor)
            actual = actual.siguiente
        return elementos

    def reiniciar(self):
        """Vacía la cola por completo."""
        self.frente = None
        self.final = None
        self._tamanio = 0
