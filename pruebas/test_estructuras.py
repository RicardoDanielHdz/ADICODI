"""
Pruebas unitarias para las estructuras de datos del Laboratorio de DECODI.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from arbol_busqueda import ArbolBinarioBusqueda
from cola import Cola
from lista_enlazada import ListaEnlazada
from pila import Pila
from tabla_hash import TablaHash


class TestArbolBinarioBusqueda(unittest.TestCase):
    def setUp(self):
        self.arbol = ArbolBinarioBusqueda()
        for v in (15, 10, 20, 8, 12, 17, 25):
            self.arbol.insertar(v)

    def test_buscar_existente_e_inexistente(self):
        self.assertTrue(self.arbol.buscar(12)["encontrado"])
        self.assertFalse(self.arbol.buscar(99)["encontrado"])

    def test_recorridos(self):
        self.assertEqual(self.arbol.inorden()["elementos"], [8, 10, 12, 15, 17, 20, 25])
        self.assertEqual(self.arbol.preorden()["elementos"], [15, 10, 8, 12, 20, 17, 25])
        self.assertEqual(self.arbol.postorden()["elementos"], [8, 12, 10, 17, 25, 20, 15])
        self.assertEqual(self.arbol.por_niveles()["elementos"], [15, 10, 20, 8, 12, 17, 25])

    def test_eliminar_hoja(self):
        res = self.arbol.eliminar(8)
        self.assertTrue(res["exito"])
        self.assertEqual(self.arbol.inorden()["elementos"], [10, 12, 15, 17, 20, 25])

    def test_eliminar_un_hijo(self):
        self.arbol.eliminar(8)  # Ahora 10 solo tiene hijo derecho (12)
        res = self.arbol.eliminar(10)
        self.assertTrue(res["exito"])
        self.assertEqual(self.arbol.inorden()["elementos"], [12, 15, 17, 20, 25])

    def test_eliminar_dos_hijos(self):
        res = self.arbol.eliminar(15)  # Raíz con dos hijos
        self.assertTrue(res["exito"])
        self.assertEqual(self.arbol.inorden()["elementos"], [8, 10, 12, 17, 20, 25])
        self.assertEqual(self.arbol.raiz.valor, 17)


class TestPila(unittest.TestCase):
    def test_operaciones_y_vacia(self):
        pila = Pila()
        self.assertTrue(pila.is_empty())
        self.assertFalse(pila.pop()["exito"])

        pila.push(10)
        pila.push(20)
        pila.push(30)
        self.assertEqual(pila.peek()["valor"], 30)
        self.assertEqual(pila.pop()["valor"], 30)
        self.assertEqual(pila.pop()["valor"], 20)
        self.assertEqual(pila.pop()["valor"], 10)
        self.assertTrue(pila.is_empty())


class TestCola(unittest.TestCase):
    def test_fifo_y_vacia(self):
        cola = Cola()
        self.assertTrue(cola.is_empty())
        self.assertFalse(cola.dequeue()["exito"])

        cola.enqueue("A")
        cola.enqueue("B")
        cola.enqueue("C")
        self.assertEqual(cola.peek()["valor"], "A")
        self.assertEqual(cola.dequeue()["valor"], "A")
        self.assertEqual(cola.dequeue()["valor"], "B")
        self.assertEqual(cola.dequeue()["valor"], "C")
        self.assertTrue(cola.is_empty())


class TestListaEnlazada(unittest.TestCase):
    def test_operaciones(self):
        lista = ListaEnlazada()
        lista.insertar_inicio(10)
        lista.insertar_final(30)
        lista.insertar_en(1, 20)
        self.assertEqual(lista.recorrer()["elementos"], [10, 20, 30])
        self.assertTrue(lista.buscar(20)["encontrado"])
        self.assertEqual(lista.buscar(20)["indice"], 1)
        self.assertTrue(lista.eliminar(20)["exito"])
        self.assertEqual(lista.recorrer()["elementos"], [10, 30])


class TestTablaHash(unittest.TestCase):
    def test_colisiones_y_eliminacion(self):
        tabla = TablaHash(capacidad=8)
        # "ab" y "ba" producen exactamente el mismo hash (ord('a')+ord('b'))
        r1 = tabla.insertar("ab", 100)
        r2 = tabla.insertar("ba", 200)
        self.assertEqual(r1["indice"], r2["indice"])
        self.assertFalse(r1["colision"])
        self.assertTrue(r2["colision"])

        self.assertEqual(tabla.buscar("ab")["valor"], 100)
        self.assertEqual(tabla.buscar("ba")["valor"], 200)

        self.assertTrue(tabla.eliminar("ab")["exito"])
        self.assertFalse(tabla.buscar("ab")["encontrado"])
        self.assertEqual(tabla.buscar("ba")["valor"], 200)


if __name__ == "__main__":
    unittest.main()
