"""
Módulo de Árbol Binario de Búsqueda (BST) para el Laboratorio de DECODI.
Implementado manualmente con nodos y referencias izquierdo/derecho.
Nota: Es una estructura distinta al árbol de decisiones del Adivinador.
"""

from cola import Cola


class NodoBST:
    """Representa un nodo del Árbol Binario de Búsqueda."""

    def __init__(self, valor):
        self.valor = valor
        self.izquierdo = None
        self.derecho = None


class ArbolBinarioBusqueda:
    """Árbol Binario de Búsqueda con inserción, búsqueda, eliminación y recorridos."""

    def __init__(self):
        self.raiz = None

    def is_empty(self):
        """Retorna True si el árbol no contiene nodos."""
        return self.raiz is None

    def insertar(self, valor):
        """
        Inserta un valor manteniendo la propiedad BST:
        menores a la izquierda, mayores a la derecha.
        Complejidad promedio: O(log n), peor caso: O(n) -> O(h).
        """
        pasos = []
        if self.raiz is None:
            self.raiz = NodoBST(valor)
            pasos.append(
                {
                    "accion": "crear",
                    "valor": valor,
                    "descripcion": f"El árbol estaba vacío; se crea la raíz con {valor}.",
                }
            )
            return {
                "exito": True,
                "valor": valor,
                "mensaje": f"insertar({valor}): insertado como raíz del árbol.",
                "pasos": pasos,
            }

        actual = self.raiz
        while True:
            pasos.append(
                {
                    "accion": "visitar",
                    "valor": actual.valor,
                    "descripcion": f"Comparamos {valor} con el nodo actual ({actual.valor}).",
                }
            )
            if valor == actual.valor:
                pasos.append(
                    {
                        "accion": "error",
                        "valor": actual.valor,
                        "descripcion": f"El valor {valor} ya existe en el árbol (no se permiten duplicados).",
                    }
                )
                return {
                    "exito": False,
                    "valor": valor,
                    "mensaje": f"insertar({valor}): el valor ya existe en el árbol.",
                    "pasos": pasos,
                }
            elif valor < actual.valor:
                pasos.append(
                    {
                        "accion": "avanzar",
                        "valor": actual.valor,
                        "descripcion": f"{valor} es menor que {actual.valor}: avanzamos hacia la izquierda.",
                    }
                )
                if actual.izquierdo is None:
                    actual.izquierdo = NodoBST(valor)
                    pasos.append(
                        {
                            "accion": "crear",
                            "valor": valor,
                            "descripcion": f"Se crea un nuevo nodo {valor} como hijo izquierdo de {actual.valor}.",
                        }
                    )
                    break
                actual = actual.izquierdo
            else:
                pasos.append(
                    {
                        "accion": "avanzar",
                        "valor": actual.valor,
                        "descripcion": f"{valor} es mayor que {actual.valor}: avanzamos hacia la derecha.",
                    }
                )
                if actual.derecho is None:
                    actual.derecho = NodoBST(valor)
                    pasos.append(
                        {
                            "accion": "crear",
                            "valor": valor,
                            "descripcion": f"Se crea un nuevo nodo {valor} como hijo derecho de {actual.valor}.",
                        }
                    )
                    break
                actual = actual.derecho

        return {
            "exito": True,
            "valor": valor,
            "mensaje": f"insertar({valor}): nodo insertado correctamente.",
            "pasos": pasos,
        }

    def buscar(self, valor):
        """
        Busca un valor en el BST.
        Complejidad temporal: O(h), donde h es la altura del árbol.
        """
        actual = self.raiz
        pasos = []

        while actual is not None:
            pasos.append(
                {
                    "accion": "visitar",
                    "valor": actual.valor,
                    "descripcion": f"Comparamos {valor} con el nodo {actual.valor}.",
                }
            )
            if valor == actual.valor:
                pasos.append(
                    {
                        "accion": "encontrado",
                        "valor": actual.valor,
                        "descripcion": f"¡Se encontró el elemento {valor}!",
                    }
                )
                return {
                    "exito": True,
                    "encontrado": True,
                    "valor": valor,
                    "mensaje": f"buscar({valor}): elemento encontrado en el árbol.",
                    "pasos": pasos,
                }
            elif valor < actual.valor:
                pasos.append(
                    {
                        "accion": "avanzar",
                        "valor": actual.valor,
                        "descripcion": f"{valor} < {actual.valor}: avanzamos hacia la izquierda.",
                    }
                )
                actual = actual.izquierdo
            else:
                pasos.append(
                    {
                        "accion": "avanzar",
                        "valor": actual.valor,
                        "descripcion": f"{valor} > {actual.valor}: avanzamos hacia la derecha.",
                    }
                )
                actual = actual.derecho

        pasos.append(
            {
                "accion": "no_encontrado",
                "valor": None,
                "descripcion": f"Llegamos a una rama vacía: el elemento {valor} no existe.",
            }
        )
        return {
            "exito": True,
            "encontrado": False,
            "valor": valor,
            "mensaje": f"buscar({valor}): el elemento no existe en el árbol.",
            "pasos": pasos,
        }

    def eliminar(self, valor):
        """
        Elimina un nodo del BST contemplando los tres casos clásicos:
        1. Nodo sin hijos (hoja).
        2. Nodo con un solo hijo.
        3. Nodo con dos hijos (reemplazo por el sucesor inorden).
        Complejidad temporal: O(h).
        """
        pasos = []
        estado = {"eliminado": False}

        def _eliminar_rec(nodo, objetivo):
            if nodo is None:
                return None

            pasos.append(
                {
                    "accion": "visitar",
                    "valor": nodo.valor,
                    "descripcion": f"Buscando {objetivo} en el nodo {nodo.valor}.",
                }
            )

            if objetivo < nodo.valor:
                nodo.izquierdo = _eliminar_rec(nodo.izquierdo, objetivo)
            elif objetivo > nodo.valor:
                nodo.derecho = _eliminar_rec(nodo.derecho, objetivo)
            else:
                estado["eliminado"] = True
                # Caso 1: nodo hoja (sin hijos)
                if nodo.izquierdo is None and nodo.derecho is None:
                    pasos.append(
                        {
                            "accion": "eliminar",
                            "valor": nodo.valor,
                            "descripcion": f"Caso 1 (hoja): se elimina el nodo {nodo.valor} sin hijos.",
                        }
                    )
                    return None

                # Caso 2: nodo con un solo hijo
                if nodo.izquierdo is None:
                    pasos.append(
                        {
                            "accion": "eliminar",
                            "valor": nodo.valor,
                            "descripcion": f"Caso 2 (un hijo): {nodo.valor} es reemplazado por su hijo derecho ({nodo.derecho.valor}).",
                        }
                    )
                    return nodo.derecho
                if nodo.derecho is None:
                    pasos.append(
                        {
                            "accion": "eliminar",
                            "valor": nodo.valor,
                            "descripcion": f"Caso 2 (un hijo): {nodo.valor} es reemplazado por su hijo izquierdo ({nodo.izquierdo.valor}).",
                        }
                    )
                    return nodo.izquierdo

                # Caso 3: nodo con dos hijos -> buscar el menor del subárbol derecho (sucesor inorden)
                sucesor = nodo.derecho
                while sucesor.izquierdo is not None:
                    sucesor = sucesor.izquierdo

                pasos.append(
                    {
                        "accion": "eliminar",
                        "valor": nodo.valor,
                        "descripcion": (
                            f"Caso 3 (dos hijos): se reemplaza {nodo.valor} por su sucesor inorden "
                            f"({sucesor.valor}) y se elimina el sucesor duplicado."
                        ),
                    }
                )
                nodo.valor = sucesor.valor
                nodo.derecho = _eliminar_rec(nodo.derecho, sucesor.valor)

            return nodo

        self.raiz = _eliminar_rec(self.raiz, valor)

        if not estado["eliminado"]:
            pasos.append(
                {
                    "accion": "no_encontrado",
                    "valor": None,
                    "descripcion": f"El elemento {valor} no existe en el árbol, no se eliminó nada.",
                }
            )
            return {
                "exito": False,
                "valor": None,
                "mensaje": f"eliminar({valor}): el elemento no existe en el árbol.",
                "pasos": pasos,
            }

        return {
            "exito": True,
            "valor": valor,
            "mensaje": f"eliminar({valor}): nodo eliminado correctamente.",
            "pasos": pasos,
        }

    def inorden(self):
        """Recorrido Izquierda -> Raíz -> Derecha (produce valores ordenados)."""
        resultado = []
        pasos = []

        def _rec(nodo):
            if nodo is None:
                return
            _rec(nodo.izquierdo)
            resultado.append(nodo.valor)
            pasos.append(
                {
                    "accion": "visitar",
                    "valor": nodo.valor,
                    "descripcion": f"Inorden visita: {nodo.valor}.",
                }
            )
            _rec(nodo.derecho)

        _rec(self.raiz)
        return {
            "exito": True,
            "elementos": resultado,
            "mensaje": f"inorden() -> {resultado}",
            "pasos": pasos,
        }

    def preorden(self):
        """Recorrido Raíz -> Izquierda -> Derecha."""
        resultado = []
        pasos = []

        def _rec(nodo):
            if nodo is None:
                return
            resultado.append(nodo.valor)
            pasos.append(
                {
                    "accion": "visitar",
                    "valor": nodo.valor,
                    "descripcion": f"Preorden visita: {nodo.valor}.",
                }
            )
            _rec(nodo.izquierdo)
            _rec(nodo.derecho)

        _rec(self.raiz)
        return {
            "exito": True,
            "elementos": resultado,
            "mensaje": f"preorden() -> {resultado}",
            "pasos": pasos,
        }

    def postorden(self):
        """Recorrido Izquierda -> Derecha -> Raíz."""
        resultado = []
        pasos = []

        def _rec(nodo):
            if nodo is None:
                return
            _rec(nodo.izquierdo)
            _rec(nodo.derecho)
            resultado.append(nodo.valor)
            pasos.append(
                {
                    "accion": "visitar",
                    "valor": nodo.valor,
                    "descripcion": f"Postorden visita: {nodo.valor}.",
                }
            )

        _rec(self.raiz)
        return {
            "exito": True,
            "elementos": resultado,
            "mensaje": f"postorden() -> {resultado}",
            "pasos": pasos,
        }

    def por_niveles(self):
        """Recorrido en anchura (BFS) utilizando nuestra clase Cola."""
        resultado = []
        pasos = []
        if self.raiz is None:
            return {
                "exito": True,
                "elementos": [],
                "mensaje": "por_niveles() -> []",
                "pasos": pasos,
            }

        cola = Cola()
        cola.enqueue(self.raiz)

        while not cola.is_empty():
            nodo = cola.dequeue()["valor"]
            resultado.append(nodo.valor)
            pasos.append(
                {
                    "accion": "visitar",
                    "valor": nodo.valor,
                    "descripcion": f"Por niveles visita: {nodo.valor}.",
                }
            )
            if nodo.izquierdo is not None:
                cola.enqueue(nodo.izquierdo)
            if nodo.derecho is not None:
                cola.enqueue(nodo.derecho)

        return {
            "exito": True,
            "elementos": resultado,
            "mensaje": f"por_niveles() -> {resultado}",
            "pasos": pasos,
        }

    def reiniciar(self):
        """Vacía el árbol por completo."""
        self.raiz = None
