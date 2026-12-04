"""
Módulo de Lista Enlazada Simple (Singly Linked List).
Cada nodo almacena su valor y una referencia explícita al siguiente nodo.
"""


class NodoLista:
    """Nodo de una lista enlazada simple."""

    def __init__(self, valor):
        self.valor = valor
        self.siguiente = None


class ListaEnlazada:
    """Lista enlazada simple con operaciones de inserción, búsqueda, eliminación y recorrido."""

    def __init__(self):
        self.cabeza = None
        self._tamanio = 0

    def is_empty(self):
        """Retorna True si la lista no tiene nodos."""
        return self.cabeza is None

    def tamanio(self):
        """Retorna la cantidad de nodos en la lista."""
        return self._tamanio

    def insertar_inicio(self, valor):
        """
        Inserta un nodo al principio de la lista.
        Complejidad temporal: O(1).
        """
        nuevo = NodoLista(valor)
        nuevo.siguiente = self.cabeza
        self.cabeza = nuevo
        self._tamanio += 1

        pasos = [
            {
                "accion": "crear",
                "indice": 0,
                "valor": valor,
                "descripcion": f"Se crea un nodo con {repr(valor)} y se enlaza a la cabeza actual (O(1)).",
            }
        ]
        return {
            "exito": True,
            "valor": valor,
            "mensaje": f"insertar_inicio({repr(valor)}): nodo agregado al inicio.",
            "pasos": pasos,
        }

    def insertar_final(self, valor):
        """
        Inserta un nodo al final de la lista recorriendo desde la cabeza.
        Complejidad temporal: O(n).
        """
        nuevo = NodoLista(valor)
        pasos = []

        if self.is_empty():
            self.cabeza = nuevo
            self._tamanio += 1
            pasos.append(
                {
                    "accion": "crear",
                    "indice": 0,
                    "valor": valor,
                    "descripcion": f"La lista estaba vacía; {repr(valor)} se convierte en la cabeza.",
                }
            )
        else:
            actual = self.cabeza
            indice = 0
            while actual.siguiente is not None:
                pasos.append(
                    {
                        "accion": "visitar",
                        "indice": indice,
                        "valor": actual.valor,
                        "descripcion": f"Avanzamos por el nodo [{indice}] ({repr(actual.valor)}) buscando el final.",
                    }
                )
                actual = actual.siguiente
                indice += 1

            pasos.append(
                {
                    "accion": "visitar",
                    "indice": indice,
                    "valor": actual.valor,
                    "descripcion": f"Llegamos al último nodo [{indice}] ({repr(actual.valor)}).",
                }
            )
            actual.siguiente = nuevo
            self._tamanio += 1
            pasos.append(
                {
                    "accion": "crear",
                    "indice": indice + 1,
                    "valor": valor,
                    "descripcion": f"Se enlaza el nuevo nodo {repr(valor)} al final (O(n)).",
                }
            )

        return {
            "exito": True,
            "valor": valor,
            "mensaje": f"insertar_final({repr(valor)}): nodo agregado al final.",
            "pasos": pasos,
        }

    def insertar_en(self, posicion, valor):
        """
        Inserta un nodo en una posición específica (0-indexada).
        Complejidad temporal: O(n).
        """
        if not isinstance(posicion, int) or posicion < 0 or posicion > self._tamanio:
            return {
                "exito": False,
                "valor": None,
                "mensaje": f"Error: posición {posicion} fuera de rango (0 a {self._tamanio}).",
                "pasos": [
                    {
                        "accion": "error",
                        "indice": -1,
                        "valor": None,
                        "descripcion": f"La posición {posicion} no es válida para una lista de tamaño {self._tamanio}.",
                    }
                ],
            }

        if posicion == 0:
            return self.insertar_inicio(valor)

        actual = self.cabeza
        pasos = []
        for idx in range(posicion - 1):
            pasos.append(
                {
                    "accion": "visitar",
                    "indice": idx,
                    "valor": actual.valor,
                    "descripcion": f"Avanzamos al nodo [{idx}] ({repr(actual.valor)}).",
                }
            )
            actual = actual.siguiente

        nuevo = NodoLista(valor)
        nuevo.siguiente = actual.siguiente
        actual.siguiente = nuevo
        self._tamanio += 1

        pasos.append(
            {
                "accion": "crear",
                "indice": posicion,
                "valor": valor,
                "descripcion": f"Se inserta {repr(valor)} en la posición [{posicion}] ajustando las referencias.",
            }
        )
        return {
            "exito": True,
            "valor": valor,
            "mensaje": f"insertar_en({posicion}, {repr(valor)}): nodo insertado en posición {posicion}.",
            "pasos": pasos,
        }

    def buscar(self, valor):
        """
        Busca un valor recorriendo secuencialmente los nodos.
        Complejidad temporal: O(n).
        """
        actual = self.cabeza
        indice = 0
        pasos = []

        while actual is not None:
            pasos.append(
                {
                    "accion": "visitar",
                    "indice": indice,
                    "valor": actual.valor,
                    "descripcion": f"Comparamos el nodo [{indice}] ({repr(actual.valor)}) con {repr(valor)}.",
                }
            )
            if actual.valor == valor:
                pasos.append(
                    {
                        "accion": "encontrado",
                        "indice": indice,
                        "valor": valor,
                        "descripcion": f"¡Se encontró {repr(valor)} en la posición [{indice}]!",
                    }
                )
                return {
                    "exito": True,
                    "encontrado": True,
                    "indice": indice,
                    "valor": valor,
                    "mensaje": f"buscar({repr(valor)}): encontrado en la posición {indice}.",
                    "pasos": pasos,
                }
            actual = actual.siguiente
            indice += 1

        pasos.append(
            {
                "accion": "no_encontrado",
                "indice": -1,
                "valor": valor,
                "descripcion": f"Se recorrió toda la lista y {repr(valor)} no existe.",
            }
        )
        return {
            "exito": True,
            "encontrado": False,
            "indice": -1,
            "valor": valor,
            "mensaje": f"buscar({repr(valor)}): el elemento no existe en la lista.",
            "pasos": pasos,
        }

    def eliminar(self, valor):
        """
        Elimina la primera ocurrencia de un valor en la lista.
        Complejidad temporal: O(n).
        """
        if self.is_empty():
            return {
                "exito": False,
                "valor": None,
                "mensaje": f"Error: la lista está vacía, no se puede eliminar {repr(valor)}.",
                "pasos": [
                    {
                        "accion": "error",
                        "indice": -1,
                        "valor": valor,
                        "descripcion": "La lista está vacía.",
                    }
                ],
            }

        pasos = []
        if self.cabeza.valor == valor:
            pasos.append(
                {
                    "accion": "encontrado",
                    "indice": 0,
                    "valor": valor,
                    "descripcion": f"Se encontró {repr(valor)} en la cabeza [0].",
                }
            )
            nodo_borrar = self.cabeza
            self.cabeza = self.cabeza.siguiente
            nodo_borrar.siguiente = None
            self._tamanio -= 1
            pasos.append(
                {
                    "accion": "eliminar",
                    "indice": 0,
                    "valor": valor,
                    "descripcion": f"Se elimina la cabeza y el siguiente nodo pasa a ser la nueva cabeza.",
                }
            )
            return {
                "exito": True,
                "valor": valor,
                "mensaje": f"eliminar({repr(valor)}): nodo eliminado de la cabeza.",
                "pasos": pasos,
            }

        anterior = self.cabeza
        actual = self.cabeza.siguiente
        indice = 1

        pasos.append(
            {
                "accion": "visitar",
                "indice": 0,
                "valor": anterior.valor,
                "descripcion": f"Revisamos la cabeza [0] ({repr(anterior.valor)}).",
            }
        )

        while actual is not None:
            pasos.append(
                {
                    "accion": "visitar",
                    "indice": indice,
                    "valor": actual.valor,
                    "descripcion": f"Revisamos el nodo [{indice}] ({repr(actual.valor)}).",
                }
            )
            if actual.valor == valor:
                anterior.siguiente = actual.siguiente
                actual.siguiente = None
                self._tamanio -= 1
                pasos.append(
                    {
                        "accion": "eliminar",
                        "indice": indice,
                        "valor": valor,
                        "descripcion": f"Se enlaza el nodo anterior directamente con el siguiente, eliminando {repr(valor)}.",
                    }
                )
                return {
                    "exito": True,
                    "valor": valor,
                    "mensaje": f"eliminar({repr(valor)}): nodo eliminado de la posición {indice}.",
                    "pasos": pasos,
                }
            anterior = actual
            actual = actual.siguiente
            indice += 1

        return {
            "exito": False,
            "valor": None,
            "mensaje": f"eliminar({repr(valor)}): el elemento no existe en la lista.",
            "pasos": pasos
            + [
                {
                    "accion": "no_encontrado",
                    "indice": -1,
                    "valor": valor,
                    "descripcion": f"No se encontró {repr(valor)} en la lista.",
                }
            ],
        }

    def recorrer(self):
        """
        Recorre todos los nodos de la lista desde la cabeza hasta None.
        Complejidad temporal: O(n).
        """
        elementos = []
        pasos = []
        actual = self.cabeza
        indice = 0
        while actual is not None:
            elementos.append(actual.valor)
            pasos.append(
                {
                    "accion": "visitar",
                    "indice": indice,
                    "valor": actual.valor,
                    "descripcion": f"Visitando nodo [{indice}] -> {repr(actual.valor)}.",
                }
            )
            actual = actual.siguiente
            indice += 1

        return {
            "exito": True,
            "elementos": elementos,
            "mensaje": f"recorrer() -> {elementos}",
            "pasos": pasos,
        }

    def mostrar(self):
        """Retorna una lista con los valores actuales."""
        elementos = []
        actual = self.cabeza
        while actual is not None:
            elementos.append(actual.valor)
            actual = actual.siguiente
        return elementos

    def reiniciar(self):
        """Elimina todos los nodos de la lista."""
        self.cabeza = None
        self._tamanio = 0
