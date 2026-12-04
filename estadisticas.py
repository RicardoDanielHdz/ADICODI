"""
Módulo de estadísticas, progreso del estudiante, historial de actividad reciente
y preferencias de configuración con persistencia en JSON.
"""

import json
import os
from datetime import datetime


ESTADO_INICIAL = {
    "estadisticas": {
        "partidas_realizadas": 0,
        "partidas_acertadas": 0,
        "conceptos_descubiertos": [],
        "conceptos_ensenados": 0,
        "operaciones_ejecutadas": 0,
        "estructuras_exploradas": [],
    },
    "actividad_reciente": [],
    "configuracion": {
        "velocidad_animacion": "Normal",  # Lenta | Normal | Rápida
        "mostrar_explicaciones": True,
        "confirmar_reinicio": True,
    },
    "ejemplos_guardados": {},
}


class GestorProgreso:
    """Administra la lectura y escritura de progreso.json con manejo seguro de errores."""

    def __init__(self, ruta="datos/progreso.json"):
        self.ruta = ruta
        self.datos = self._copia_predeterminada()
        self.cargar()

    def _copia_predeterminada(self):
        return json.loads(json.dumps(ESTADO_INICIAL))

    def cargar(self):
        """Carga el archivo JSON de progreso; si no existe o está dañado, usa valores iniciales."""
        if not os.path.exists(self.ruta):
            self.datos = self._copia_predeterminada()
            self.guardar()
            return

        try:
            with open(self.ruta, "r", encoding="utf-8") as f:
                cargado = json.load(f)
            if not isinstance(cargado, dict):
                raise ValueError("Formato inválido")

            base = self._copia_predeterminada()
            for clave in ("estadisticas", "configuracion"):
                if isinstance(cargado.get(clave), dict):
                    base[clave].update(cargado[clave])
            if isinstance(cargado.get("actividad_reciente"), list):
                base["actividad_reciente"] = cargado["actividad_reciente"][:15]
            if isinstance(cargado.get("ejemplos_guardados"), dict):
                base["ejemplos_guardados"] = cargado["ejemplos_guardados"]

            self.datos = base
        except (OSError, json.JSONDecodeError, ValueError):
            self.datos = self._copia_predeterminada()
            self.guardar()

    def guardar(self):
        """Guarda los datos actuales en progreso.json."""
        carpeta = os.path.dirname(self.ruta)
        if carpeta:
            os.makedirs(carpeta, exist_ok=True)
        with open(self.ruta, "w", encoding="utf-8") as f:
            json.dump(self.datos, f, ensure_ascii=False, indent=2)

    def registrar_actividad(self, modulo, descripcion):
        """Agrega un evento reciente con hora y lo guarda."""
        hora = datetime.now().strftime("%H:%M")
        entrada = {"hora": hora, "modulo": modulo, "descripcion": descripcion}
        lista = self.datos["actividad_reciente"]
        lista.insert(0, entrada)
        self.datos["actividad_reciente"] = lista[:12]
        self.guardar()

    def registrar_partida(self, acerto, concepto):
        """Actualiza estadísticas tras finalizar una partida del Adivinador."""
        est = self.datos["estadisticas"]
        est["partidas_realizadas"] += 1
        if acerto:
            est["partidas_acertadas"] += 1
        else:
            est["conceptos_ensenados"] += 1

        if concepto and concepto not in est["conceptos_descubiertos"]:
            est["conceptos_descubiertos"].append(concepto)

        accion = f"Adivinó '{concepto}'" if acerto else f"Aprendió '{concepto}'"
        self.registrar_actividad("Adivinador", accion)

    def registrar_operacion_lab(self, estructura, instruccion):
        """Registra una operación ejecutada en el Laboratorio."""
        est = self.datos["estadisticas"]
        est["operaciones_ejecutadas"] += 1
        if estructura and estructura not in est["estructuras_exploradas"]:
            est["estructuras_exploradas"].append(estructura)
        self.registrar_actividad("Laboratorio", f"[{estructura}] {instruccion}")

    def obtener_resumen(self):
        """Retorna las métricas reales calculadas para Inicio y Estadísticas."""
        est = self.datos["estadisticas"]
        partidas = est["partidas_realizadas"]
        acertadas = est["partidas_acertadas"]
        tasa = round((acertadas / partidas) * 100) if partidas > 0 else 0
        return {
            "partidas_realizadas": partidas,
            "partidas_acertadas": acertadas,
            "tasa_acierto": tasa,
            "conceptos_descubiertos": len(est["conceptos_descubiertos"]),
            "lista_conceptos": list(est["conceptos_descubiertos"]),
            "conceptos_ensenados": est["conceptos_ensenados"],
            "operaciones_ejecutadas": est["operaciones_ejecutadas"],
            "estructuras_exploradas": len(est["estructuras_exploradas"]),
            "lista_estructuras": list(est["estructuras_exploradas"]),
        }

    def obtener_actividad_reciente(self):
        """Retorna la lista de actividades recientes."""
        return list(self.datos["actividad_reciente"])

    def obtener_configuracion(self):
        """Retorna el diccionario de preferencias."""
        return dict(self.datos["configuracion"])

    def actualizar_configuracion(self, clave, valor):
        """Actualiza una preferencia y guarda en JSON."""
        self.datos["configuracion"][clave] = valor
        self.guardar()

    def obtener_intervalo_ms(self):
        """Convierte la velocidad configurada en milisegundos para animaciones."""
        vel = self.datos["configuracion"].get("velocidad_animacion", "Normal")
        if vel == "Lenta":
            return 900
        if vel == "Rápida":
            return 250
        return 520

    def guardar_ejemplo(self, estructura, codigo):
        """Guarda un script de ejemplo personalizado para una estructura."""
        self.datos["ejemplos_guardados"][estructura] = codigo
        self.registrar_actividad("Laboratorio", f"Guardó ejemplo en {estructura}")

    def obtener_ejemplo_guardado(self, estructura):
        """Retorna el código guardado para una estructura o None."""
        return self.datos["ejemplos_guardados"].get(estructura)

    def reiniciar_estadisticas(self):
        """Restaura las estadísticas a cero sin borrar la configuración."""
        self.datos["estadisticas"] = json.loads(json.dumps(ESTADO_INICIAL["estadisticas"]))
        self.datos["actividad_reciente"] = []
        self.guardar()
