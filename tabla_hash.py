"""
Módulo de Tabla Hash con resolución de colisiones mediante encadenamiento separado.
Cada cubeta (posición del arreglo interno) mantiene una lista enlazada de entradas.
"""


class EntradaHash:
    """Representa un par (clave, valor) en una cubeta de la tabla hash."""

    def __init__(self, clave, valor):
        self.clave = clave
        self.valor = valor
        self.siguiente = None


class TablaHash:
    """Tabla Hash implementada manualmente con cubetas y encadenamiento."""

    def __init__(self, capacidad=8):
        self.capacidad = capacidad
        self.cubetas = [None] * capacidad
        self._tamanio = 0

    def funcion_hash(self, clave):
        """
        Calcula el índice de cubeta sumando los códigos ASCII/Unicode
        de la representación en texto de la clave y aplicando módulo.
        """
        texto = str(clave)
        suma = 0
        for caracter in texto:
            suma += ord(caracter)
        return suma % self.capacidad

    def tamanio(self):
        """Retorna el número total de pares clave-valor almacenados."""
        return self._tamanio

    def insertar(self, clave, valor):
        """
        Inserta o actualiza un par (clave, valor) en la tabla hash.
        Complejidad promedio: O(1), peor caso con colisiones: O(n).
        """
        indice = self.funcion_hash(clave)
        pasos = [
            {
                "accion": "calcular_hash",
                "indice": indice,
                "clave": clave,
                "descripcion": f"hash({repr(clave)}) = {indice}. Nos dirigimos a la cubeta [{indice}].",
            }
        ]

        cabeza = self.cubetas[indice]
        actual = cabeza
        while actual is not None:
            if actual.clave == clave:
                actual.valor = valor
                pasos.append(
                    {
                        "accion": "actualizar",
                        "indice": indice,
                        "clave": clave,
                        "descripcion": f"La clave {repr(clave)} ya existía en [{indice}]; se actualiza su valor a {repr(valor)}.",
                    }
                )
                return {
                    "exito": True,
                    "indice": indice,
                    "colision": False,
                    "mensaje": f"insertar({repr(clave)}, {repr(valor)}): valor actualizado en índice {indice}.",
                    "pasos": pasos,
                }
            actual = actual.siguiente

        hubo_colision = cabeza is not None
        nueva_entrada = EntradaHash(clave, valor)
        if not hubo_colision:
            self.cubetas[indice] = nueva_entrada
            pasos.append(
                {
                    "accion": "insertar",
                    "indice": indice,
                    "clave": clave,
                    "descripcion": f"Cubeta [{indice}] libre: se almacena ({repr(clave)}: {repr(valor)}).",
                }
            )
        else:
            # Encadenamiento al final de la cubeta para preservar orden de llegada visual
            ultimo = cabeza
            while ultimo.siguiente is not None:
                ultimo = ultimo.siguiente
            ultimo.siguiente = nueva_entrada
            pasos.append(
                {
                    "accion": "colision",
                    "indice": indice,
                    "clave": clave,
                    "descripcion": (
                        f"¡Colisión en cubeta [{indice}]! Se encadena ({repr(clave)}: {repr(valor)}) "
                        f"al final de la lista de la cubeta."
                    ),
                }
            )

        self._tamanio += 1
        aviso_colision = " (colisión resuelta por encadenamiento)" if hubo_colision else ""
        return {
            "exito": True,
            "indice": indice,
            "colision": hubo_colision,
            "mensaje": f"insertar({repr(clave)}, {repr(valor)}): guardado en índice {indice}{aviso_colision}.",
            "pasos": pasos,
        }

    def buscar(self, clave):
        """
        Busca el valor asociado a una clave.
        Complejidad promedio: O(1), peor caso: O(n).
        """
        indice = self.funcion_hash(clave)
        pasos = [
            {
                "accion": "calcular_hash",
                "indice": indice,
                "clave": clave,
                "descripcion": f"hash({repr(clave)}) = {indice}. Buscamos en la cubeta [{indice}].",
            }
        ]

        actual = self.cubetas[indice]
        while actual is not None:
            pasos.append(
                {
                    "accion": "visitar",
                    "indice": indice,
                    "clave": actual.clave,
                    "descripcion": f"Comparamos con la entrada {repr(actual.clave)} en cubeta [{indice}].",
                }
            )
            if actual.clave == clave:
                pasos.append(
                    {
                        "accion": "encontrado",
                        "indice": indice,
                        "clave": clave,
                        "descripcion": f"¡Encontrado! {repr(clave)} -> {repr(actual.valor)}.",
                    }
                )
                return {
                    "exito": True,
                    "encontrado": True,
                    "indice": indice,
                    "valor": actual.valor,
                    "mensaje": f"buscar({repr(clave)}) -> {repr(actual.valor)} (índice {indice}).",
                    "pasos": pasos,
                }
            actual = actual.siguiente

        pasos.append(
            {
                "accion": "no_encontrado",
                "indice": indice,
                "clave": clave,
                "descripcion": f"La clave {repr(clave)} no se encontró en la cubeta [{indice}].",
            }
        )
        return {
            "exito": True,
            "encontrado": False,
            "indice": indice,
            "valor": None,
            "mensaje": f"buscar({repr(clave)}): clave no encontrada.",
            "pasos": pasos,
        }

    def eliminar(self, clave):
        """
        Elimina una entrada por su clave si existe.
        Complejidad promedio: O(1), peor caso: O(n).
        """
        indice = self.funcion_hash(clave)
        pasos = [
            {
                "accion": "calcular_hash",
                "indice": indice,
                "clave": clave,
                "descripcion": f"hash({repr(clave)}) = {indice}. Revisamos cubeta [{indice}].",
            }
        ]

        anterior = None
        actual = self.cubetas[indice]

        while actual is not None:
            if actual.clave == clave:
                if anterior is None:
                    self.cubetas[indice] = actual.siguiente
                else:
                    anterior.siguiente = actual.siguiente
                valor = actual.valor
                actual.siguiente = None
                self._tamanio -= 1
                pasos.append(
                    {
                        "accion": "eliminar",
                        "indice": indice,
                        "clave": clave,
                        "descripcion": f"Se elimina ({repr(clave)}: {repr(valor)}) de la cubeta [{indice}].",
                    }
                )
                return {
                    "exito": True,
                    "indice": indice,
                    "valor": valor,
                    "mensaje": f"eliminar({repr(clave)}): entrada eliminada del índice {indice}.",
                    "pasos": pasos,
                }
            anterior = actual
            actual = actual.siguiente

        pasos.append(
            {
                "accion": "no_encontrado",
                "indice": indice,
                "clave": clave,
                "descripcion": f"La clave {repr(clave)} no existe en la cubeta [{indice}].",
            }
        )
        return {
            "exito": False,
            "indice": indice,
            "valor": None,
            "mensaje": f"eliminar({repr(clave)}): la clave no existe en la tabla.",
            "pasos": pasos,
        }

    def obtener_cubetas(self):
        """Retorna una lista de listas con los pares (clave, valor) de cada cubeta."""
        resultado = []
        for cabeza in self.cubetas:
            cadena = []
            actual = cabeza
            while actual is not None:
                cadena.append((actual.clave, actual.valor))
                actual = actual.siguiente
            resultado.append(cadena)
        return resultado

    def mostrar(self):
        """Devuelve un resumen legible de todas las cubetas y colisiones."""
        cubetas = self.obtener_cubetas()
        resumen = {}
        for i, cadena in enumerate(cubetas):
            if cadena:
                resumen[i] = cadena
        return {
            "exito": True,
            "cubetas": cubetas,
            "mensaje": f"mostrar() -> {len(resumen)} cubetas ocupadas, {self._tamanio} elementos totales.",
            "pasos": [
                {
                    "accion": "mostrar",
                    "indice": -1,
                    "clave": None,
                    "descripcion": "Se muestran todas las cubetas de la tabla hash y sus cadenas.",
                }
            ],
        }

    def reiniciar(self):
        """Limpia todas las cubetas de la tabla hash."""
        self.cubetas = [None] * self.capacidad
        self._tamanio = 0
