"""
Pruebas funcionales del Adivinador (árbol de decisiones, pila de historial, persistencia JSON)
y del Intérprete Seguro (sin eval/exec).
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from arbol_busqueda import ArbolBinarioBusqueda
from arbol_decisiones import ArbolDecisiones
from interprete import InterpreteSeguro
from juego import MotorAdivinador


class TestAdivinadorYPersistencia(unittest.TestCase):
    def test_recorrido_retroceso_aprendizaje_y_persistencia(self):
        with tempfile.TemporaryDirectory() as tmp:
            ruta_arbol = os.path.join(tmp, "arbol.json")
            ruta_conceptos = os.path.join(tmp, "conceptos.json")

            arbol = ArbolDecisiones(ruta_arbol=ruta_arbol, ruta_conceptos=ruta_conceptos)
            juego = MotorAdivinador(arbol)

            # Avanzar hacia Pila: Sí -> Sí -> No -> Sí
            self.assertFalse(juego.esta_en_hoja())
            juego.responder(True)   # Estructura de datos
            juego.responder(True)   # Lineal
            juego.responder(False)  # No tamaño fijo
            juego.responder(True)   # LIFO -> Pila
            self.assertTrue(juego.esta_en_hoja())
            self.assertEqual(juego.nodo_actual.texto, "Pila")

            # Probar retroceso usando la Pila de historial
            self.assertTrue(juego.retroceder())
            self.assertFalse(juego.esta_en_hoja())
            juego.responder(True)
            self.assertEqual(juego.nodo_actual.texto, "Pila")

            # Enseñar nuevo concepto: "Pila acotada"
            nuevo_id = juego.aprender(
                nuevo_concepto="Pila acotada",
                nueva_pregunta="¿Tiene una capacidad máxima fija?",
                respuesta_nuevo_si=True,
                descripcion="Pila con límite máximo de elementos.",
            )
            self.assertIsNotNone(nuevo_id)

            # Recargar desde JSON y comprobar persistencia real
            arbol_recargado = ArbolDecisiones(ruta_arbol=ruta_arbol, ruta_conceptos=ruta_conceptos)
            nombres = [nombre for nombre, _ in arbol_recargado.obtener_conceptos()]
            self.assertIn("Pila acotada", nombres)
            self.assertIn("Pila", nombres)


class TestInterpreteSeguro(unittest.TestCase):
    def test_ejecucion_valida_y_rechazo_inseguro(self):
        interp = InterpreteSeguro()
        bst = ArbolBinarioBusqueda()

        res = interp.ejecutar_linea("arbol.insertar(15)", "Árbol Binario de Búsqueda", bst)
        self.assertTrue(res["exito"])
        self.assertEqual(bst.raiz.valor, 15)

        # Rechazar código arbitrario o métodos no permitidos
        with self.assertRaises(ValueError):
            interp.ejecutar_linea("__import__('os').system('dir')", "Árbol Binario de Búsqueda", bst)

        with self.assertRaises(ValueError):
            interp.ejecutar_linea("pila.push(10)", "Árbol Binario de Búsqueda", bst)

        with self.assertRaises(ValueError):
            interp.ejecutar_linea("arbol.insertar('texto')", "Árbol Binario de Búsqueda", bst)


if __name__ == "__main__":
    unittest.main()
