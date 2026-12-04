"""
Intérprete seguro de instrucciones para el Laboratorio de DECODI.
Analiza instrucciones mediante expresiones regulares y ejecuta métodos reales
sobre las estructuras de datos sin utilizar eval() ni exec().
"""

import re


class InterpreteSeguro:
    """Analiza y ejecuta instrucciones válidas sobre estructuras de datos."""

    # Patrón estricto: objeto.metodo(argumentos_opcionales)
    PATRON_INSTRUCCION = re.compile(
        r"^\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*\.\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*\((.*)\)\s*$"
    )

    OBJETOS_POR_ESTRUCTURA = {
        "Árbol Binario de Búsqueda": "arbol",
        "Pila": "pila",
        "Cola": "cola",
        "Lista Enlazada": "lista",
        "Tabla Hash": "tabla",
    }

    METODOS_PERMITIDOS = {
        "arbol": {
            "insertar": (1, 1),
            "buscar": (1, 1),
            "eliminar": (1, 1),
            "inorden": (0, 0),
            "preorden": (0, 0),
            "postorden": (0, 0),
            "por_niveles": (0, 0),
        },
        "pila": {
            "push": (1, 1),
            "pop": (0, 0),
            "peek": (0, 0),
            "is_empty": (0, 0),
            "mostrar": (0, 0),
        },
        "cola": {
            "enqueue": (1, 1),
            "dequeue": (0, 0),
            "peek": (0, 0),
            "is_empty": (0, 0),
            "mostrar": (0, 0),
        },
        "lista": {
            "insertar_inicio": (1, 1),
            "insertar_final": (1, 1),
            "insertar_en": (2, 2),
            "buscar": (1, 1),
            "eliminar": (1, 1),
            "recorrer": (0, 0),
        },
        "tabla": {
            "insertar": (2, 2),
            "buscar": (1, 1),
            "eliminar": (1, 1),
            "mostrar": (0, 0),
        },
    }

    def _dividir_argumentos(self, texto_args):
        """
        Divide argumentos separados por coma respetando comillas simples y dobles.
        """
        texto = texto_args.strip()
        if not texto:
            return []

        partes = []
        actual = []
        en_comilla = None
        escape = False

        for ch in texto:
            if escape:
                actual.append(ch)
                escape = False
                continue
            if ch == "\\":
                actual.append(ch)
                escape = True
                continue
            if en_comilla:
                actual.append(ch)
                if ch == en_comilla:
                    en_comilla = None
            else:
                if ch in ('"', "'"):
                    en_comilla = ch
                    actual.append(ch)
                elif ch == ",":
                    partes.append("".join(actual).strip())
                    actual = []
                else:
                    actual.append(ch)

        if en_comilla is not None:
            raise ValueError("Comilla sin cerrar en los argumentos.")

        ultima = "".join(actual).strip()
        if ultima == "" and partes:
            raise ValueError("Coma sobrante en la lista de argumentos.")
        if ultima != "":
            partes.append(ultima)
        return partes

    def _convertir_literal(self, token):
        """
        Convierte un literal seguro (entero, flotante, booleano o cadena entre comillas)
        sin utilizar eval().
        """
        t = token.strip()
        if not t:
            raise ValueError("Argumento vacío.")

        if (t.startswith('"') and t.endswith('"')) or (t.startswith("'") and t.endswith("'")):
            if len(t) >= 2:
                return t[1:-1]

        if t == "True":
            return True
        if t == "False":
            return False

        if re.fullmatch(r"-?\d+", t):
            return int(t)
        if re.fullmatch(r"-?\d+\.\d+", t):
            return float(t)

        raise ValueError(
            f"Valor no válido: {t}. Usa números (ej. 15) o texto entre comillas (ej. \"Ana\")."
        )

    def analizar_linea(self, linea, nombre_estructura):
        """
        Valida una línea de código y retorna una tupla (objeto, metodo, args) o None si es comentario/vacía.
        Lanza ValueError con mensajes claros si la instrucción no es válida.
        """
        limpia = linea.strip()
        if not limpia or limpia.startswith("#"):
            return None

        # Permitir comentarios al final de la línea fuera de comillas (simple)
        if "#" in limpia and '"' not in limpia and "'" not in limpia:
            limpia = limpia.split("#", 1)[0].strip()
            if not limpia:
                return None

        coincidencia = self.PATRON_INSTRUCCION.match(limpia)
        if not coincidencia:
            raise ValueError(
                f"Sintaxis no reconocida: '{limpia}'. Usa el formato objeto.metodo(valor)."
            )

        nombre_obj, metodo, texto_args = coincidencia.groups()
        objeto_esperado = self.OBJETOS_POR_ESTRUCTURA.get(nombre_estructura)

        if nombre_obj not in self.METODOS_PERMITIDOS:
            raise ValueError(
                f"Objeto '{nombre_obj}' desconocido. En '{nombre_estructura}' usa '{objeto_esperado}'."
            )

        if objeto_esperado and nombre_obj != objeto_esperado:
            raise ValueError(
                f"El objeto '{nombre_obj}' no corresponde a {nombre_estructura}. Usa '{objeto_esperado}'."
            )

        metodos_obj = self.METODOS_PERMITIDOS[nombre_obj]
        if metodo not in metodos_obj:
            disponibles = ", ".join(metodos_obj.keys())
            raise ValueError(
                f"Operación '{metodo}()' no permitida en '{nombre_obj}'. Disponibles: {disponibles}."
            )

        tokens_args = self._dividir_argumentos(texto_args)
        min_args, max_args = metodos_obj[metodo]
        if not (min_args <= len(tokens_args) <= max_args):
            raise ValueError(
                f"'{nombre_obj}.{metodo}()' espera {min_args} argumento(s), pero recibió {len(tokens_args)}."
            )

        args = [self._convertir_literal(tok) for tok in tokens_args]

        # Validaciones específicas por estructura
        if nombre_obj == "arbol" and metodo in ("insertar", "buscar", "eliminar"):
            if not isinstance(args[0], (int, float)) or isinstance(args[0], bool):
                raise ValueError("En el Árbol Binario de Búsqueda utiliza valores numéricos (ej. 15).")

        if nombre_obj == "lista" and metodo == "insertar_en":
            if not isinstance(args[0], int) or isinstance(args[0], bool):
                raise ValueError("La posición en insertar_en(posicion, valor) debe ser un número entero.")

        return (nombre_obj, metodo, args)

    def ejecutar_linea(self, linea, nombre_estructura, instancia_estructura):
        """
        Analiza y ejecuta una instrucción sobre la instancia real de la estructura.
        Retorna un diccionario con el resultado de la operación.
        """
        analisis = self.analizar_linea(linea, nombre_estructura)
        if analisis is None:
            return None

        nombre_obj, metodo, args = analisis
        funcion = getattr(instancia_estructura, metodo)
        resultado = funcion(*args)

        # Normalizar respuestas booleanas simples como is_empty()
        if isinstance(resultado, bool):
            return {
                "exito": True,
                "valor": resultado,
                "mensaje": f"{metodo}() -> {resultado}",
                "pasos": [
                    {
                        "accion": "info",
                        "descripcion": f"{nombre_obj}.{metodo}() devolvió {resultado}.",
                    }
                ],
                "instruccion": linea.strip(),
            }

        if isinstance(resultado, list):
            return {
                "exito": True,
                "elementos": resultado,
                "mensaje": f"{metodo}() -> {resultado}",
                "pasos": [
                    {
                        "accion": "mostrar",
                        "descripcion": f"Elementos actuales: {resultado}",
                    }
                ],
                "instruccion": linea.strip(),
            }

        resultado["instruccion"] = linea.strip()
        return resultado
