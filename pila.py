"""
Módulo de Pila (Stack) implementada manualmente mediante nodos enlazados.
Sigue el principio LIFO (Last In, First Out): el último elemento en entrar
es el primero en salir.
"""


class NodoPila:
    """Representa un nodo individual dentro de la pila."""

    def __init__(self, valor):
        self.valor = valor
        self.siguiente = None


class Pila:
    """Estructura de datos Pila (LIFO) implementada con referencias entre nodos."""

    def __init__(self):
        self.cima = None
        self._tamanio = 0

    def is_empty(self):
        """Retorna True si la pila no contiene elementos."""
        return self.cima is None

    def tamanio(self):
        """Retorna la cantidad actual de elementos en la pila."""
        return self._tamanio

    def push(self, valor):
        """
        Inserta un nuevo elemento en la cima de la pila.
        Complejidad temporal: O(1).
        """
        nuevo_nodo = NodoPila(valor)
        nuevo_nodo.siguiente = self.cima
        self.cima = nuevo_nodo
        self._tamanio += 1

        pasos = [
            {
                "accion": "crear",
                "valor": valor,
                "descripcion": f"Se crea un nuevo nodo con el valor {repr(valor)}.",
            },
            {
                "accion": "insertar_cima",
                "valor": valor,
                "descripcion": f"Se enlaza el nuevo nodo como la nueva cima de la pila (O(1)).",
            },
        ]
        return {
            "exito": True,
            "valor": valor,
            "mensaje": f"push({repr(valor)}): elemento agregado a la cima.",
            "pasos": pasos,
        }

    def pop(self):
        """
        Elimina y retorna el elemento en la cima de la pila.
        Complejidad temporal: O(1).
        """
        if self.is_empty():
            return {
                "exito": False,
                "valor": None,
                "mensaje": "Error: la pila está vacía, no se puede ejecutar pop().",
                "pasos": [
                    {
                        "accion": "error",
                        "valor": None,
                        "descripcion": "La pila está vacía (underflow). No hay elemento en la cima.",
                    }
                ],
            }

        nodo_eliminado = self.cima
        valor = nodo_eliminado.valor
        self.cima = nodo_eliminado.siguiente
        nodo_eliminado.siguiente = None
        self._tamanio -= 1

        pasos = [
            {
                "accion": "resaltar_cima",
                "valor": valor,
                "descripcion": f"Se identifica la cima actual: {repr(valor)}.",
            },
            {
                "accion": "eliminar_cima",
                "valor": valor,
                "descripcion": f"Se retira {repr(valor)} y la cima pasa al nodo siguiente (O(1)).",
            },
        ]
        return {
            "exito": True,
            "valor": valor,
            "mensaje": f"pop() -> {repr(valor)}: elemento retirado de la cima.",
            "pasos": pasos,
        }

    def peek(self):
        """
        Consulta el elemento en la cima sin eliminarlo.
        Complejidad temporal: O(1).
        """
        if self.is_empty():
            return {
                "exito": False,
                "valor": None,
                "mensaje": "La pila está vacía: peek() no encontró elementos.",
                "pasos": [
                    {
                        "accion": "error",
                        "valor": None,
                        "descripcion": "La pila está vacía, no existe cima para consultar.",
                    }
                ],
            }

        valor = self.cima.valor
        return {
            "exito": True,
            "valor": valor,
            "mensaje": f"peek() -> {repr(valor)}: elemento actual en la cima.",
            "pasos": [
                {
                    "accion": "resaltar_cima",
                    "valor": valor,
                    "descripcion": f"La cima actual contiene {repr(valor)} (sin modificar la pila).",
                }
            ],
        }

    def mostrar(self):
        """Retorna una lista de valores desde la cima hasta la base."""
        elementos = []
        actual = self.cima
        while actual is not None:
            elementos.append(actual.valor)
            actual = actual.siguiente
        return elementos

    def reiniciar(self):
        """Vacía todos los elementos de la pila."""
        self.cima = None
        self._tamanio = 0
