"""
Pruebas de interfaz gráfica para verificar navegación, resoluciones 1366x768 y 1920x1080,
seguimiento automático, ajuste a pantalla, zoom manual y ejecución en el Laboratorio.
"""

import os
import sys
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6 import QtWidgets
from interfaz import VentanaPrincipal


class TestInterfazDECODI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])

    def test_navegacion_resoluciones_y_modulos(self):
        ventana = VentanaPrincipal()
        ventana.show()

        # Probar ambas resoluciones solicitadas
        for ancho, alto in ((1366, 768), (1920, 1080)):
            ventana.resize(ancho, alto)
            self.app.processEvents()
            for seccion in ventana.SECCIONES:
                ventana.cambiar_seccion(seccion)
                self.app.processEvents()
                self.assertEqual(ventana.stack.currentWidget(), ventana.paginas[seccion])

        # Probar Adivinador + panel desplegable "Visualizar estructura"
        ventana.cambiar_seccion("Adivinador")
        adiv = ventana.pag_adivinador
        adiv.btn_visualizar.setChecked(True)
        self.app.processEvents()
        self.assertTrue(adiv.panel_arbol.isVisible())
        self.assertGreater(len(adiv.vis_arbol.escena.items()), 0)

        # 1. Probar ajuste a pantalla completa del árbol
        adiv.vis_arbol.ajustar_a_pantalla()
        self.app.processEvents()
        zoom_ajustado = adiv.vis_arbol._zoom
        self.assertGreaterEqual(zoom_ajustado, 0.22)
        self.assertLessEqual(zoom_ajustado, 1.25)

        # 2. Probar zoom manual
        adiv.vis_arbol.acercar()
        self.app.processEvents()
        self.assertGreater(adiv.vis_arbol._zoom, zoom_ajustado)
        zoom_acercado = adiv.vis_arbol._zoom
        adiv.vis_arbol.alejar()
        self.app.processEvents()
        self.assertLess(adiv.vis_arbol._zoom, zoom_acercado)

        # 3. Probar seguimiento automático al responder
        adiv.chk_seguimiento.setChecked(True)
        adiv._accion_responder(True)
        self.app.processEvents()
        self.assertTrue(adiv.btn_retroceder.isEnabled())
        id_actual = adiv.juego.nodo_actual.id_nodo
        dest_x, dest_y = adiv.vis_arbol.posiciones[id_actual]
        self.assertAlmostEqual(adiv.vis_arbol._destino_x, dest_x, places=1)
        self.assertAlmostEqual(adiv.vis_arbol._destino_y, dest_y, places=1)

        # 4. Probar desactivar seguimiento automático
        adiv.chk_seguimiento.setChecked(False)
        self.assertFalse(adiv.vis_arbol.seguimiento_automatico)
        adiv.vis_arbol.centrar_en(0, 0, suave=False)
        adiv._accion_responder(True)
        self.app.processEvents()
        self.assertFalse(adiv.vis_arbol._timer_camara.isActive())

        # 5. Probar Laboratorio: Pila, Cola y BST
        ventana.cambiar_seccion("Laboratorio")
        lab = ventana.pag_laboratorio
        lab.seleccionar_estructura("Pila", codigo_personalizado="pila.push(10)\npila.push(20)")
        lab.ejecutar_todo()
        for _ in range(6):
            lab._tick_ejecucion()
        self.app.processEvents()
        self.assertEqual(lab.estructuras["Pila"].mostrar(), [20, 10])
        self.assertGreater(len(lab.visualizador.escena.items()), 0)
        self.assertIn("push(20)", lab.consola.toPlainText())

        ventana.close()


if __name__ == "__main__":
    unittest.main()
