# Documentación Académica de DECODI

## 1. ¿Qué es DECODI?
**DECODI** es una aplicación educativa de escritorio desarrollada en Python con `PySide6` diseñada para estudiantes de Ingeniería en Sistemas Computacionales. Integra tres experiencias en un mismo entorno con estética cálida beige y naranja:

1. **Adivinador:** juego interactivo basado en un árbol binario de decisiones que identifica conceptos de programación mediante preguntas de Sí/No y aprende nuevos conceptos dinámicamente.
2. **Visualizador:** representación gráfica en tiempo real (mediante `QGraphicsView` y `QGraphicsScene`) tanto del árbol de decisiones del juego como de las estructuras de datos del Laboratorio.
3. **Laboratorio:** espacio de práctica con editor de código con resaltado de sintaxis, intérprete seguro, consola de resultados y ejecución paso a paso.

---

## 2. ¿Cuál es su objetivo?
El objetivo de DECODI es que el estudiante comprenda el funcionamiento interno de las estructuras de datos (referencias entre nodos, punteros, recorridos, colisiones y decisiones binarias) experimentando directamente sobre implementaciones reales en Python, en lugar de limitarse a memorizar definiciones teóricas.

---

## 3. ¿Cómo está organizado el proyecto?

```text
ADICODI/
├── main.py                  # Punto de entrada de la aplicación
├── temas.py                 # Paleta de colores cálida y hoja de estilos QSS
├── interfaz.py              # Ventana principal, barra lateral y páginas
├── juego.py                 # Motor del Adivinador y pila de historial
├── arbol_decisiones.py      # Árbol binario de decisiones y persistencia JSON
├── arbol_busqueda.py        # Árbol binario de búsqueda (BST) del Laboratorio
├── pila.py                  # Pila LIFO implementada con nodos
├── cola.py                  # Cola FIFO implementada con nodos
├── lista_enlazada.py        # Lista enlazada simple con nodos
├── tabla_hash.py            # Tabla hash con encadenamiento separado
├── interprete.py            # Intérprete seguro con expresiones regulares
├── visualizador.py          # Lienzos gráficos interactivos en tiempo real
├── laboratorio.py           # Editor de código, consola, guía y controles
├── mascota.py               # Ilustraciones SVG 2D de la mascota (10 expresiones)
├── estadisticas.py          # Persistencia JSON de métricas y preferencias
├── datos/
│   ├── arbol_decisiones.json
│   ├── conceptos.json
│   └── progreso.json
├── recursos/
│   └── mascota/             # Archivos SVG generados para cada expresión
├── pruebas/
│   ├── test_estructuras.py
│   ├── test_juego_interprete.py
│   └── test_ui.py
├── DOCUMENTACION.md
└── requirements.txt
```

---

## 4. ¿Qué hace cada archivo?

- **`main.py`**: inicializa `QApplication` y muestra `VentanaPrincipal`.
- **`temas.py`**: define el diccionario `COLORES` (beige `#F5F0E6`, crema `#FFFDF8`, naranja `#E58B45`, verde `#7A9B76`, rojo `#C87568`, etc.) y `ESTILO_GLOBAL`.
- **`arbol_decisiones.py`**: implementa `NodoDecision` y `ArbolDecisiones` para administrar las preguntas, el catálogo inicial de 22 conceptos, el aprendizaje de nuevos conceptos y el guardado en `datos/arbol_decisiones.json` y `datos/conceptos.json`.
- **`juego.py`**: implementa `MotorAdivinador`, que recorre el árbol de decisiones y utiliza una `Pila` real (`self.historial`) para registrar preguntas y permitir retroceder al paso anterior.
- **`arbol_busqueda.py`**: implementa `NodoBST` y `ArbolBinarioBusqueda` con inserción, búsqueda, eliminación (los 3 casos) y recorridos (`inorden`, `preorden`, `postorden`, `por_niveles`).
- **`pila.py`**: implementa `NodoPila` y `Pila` (LIFO) con referencias explícitas.
- **`cola.py`**: implementa `NodoCola` y `Cola` (FIFO) con punteros `frente` y `final`.
- **`lista_enlazada.py`**: implementa `NodoLista` y `ListaEnlazada` con inserción al inicio, al final, por posición, búsqueda, eliminación y recorrido.
- **`tabla_hash.py`**: implementa `EntradaHash` y `TablaHash` con función hash modular y resolución de colisiones por encadenamiento.
- **`interprete.py`**: implementa `InterpreteSeguro`, que valida instrucciones con expresiones regulares y ejecuta métodos reales sin usar `eval()` ni `exec()`.
- **`visualizador.py`**: implementa `LienzoInteractivo`, `VisualizadorArbolDecisiones` y `VisualizadorLaboratorio` con zoom, desplazamiento y centrado.
- **`laboratorio.py`**: implementa `EditorCodigo`, `ResaltadorSintaxis` y `PaginaLaboratorio` con controles de ejecución (`Ejecutar`, `Pausar/Continuar`, `Siguiente paso`, `Limpiar`, `Reiniciar`, `Guardar`).
- **`mascota.py`**: genera los 10 SVG consistentes del perrito DECODI (`saludo`, `pensando`, `pregunta`, `esperando`, `adivinando`, `celebrando`, `confundido`, `aprendiendo`, `error`, `despedida`) y provee `WidgetMascota`.
- **`estadisticas.py`**: implementa `GestorProgreso` para guardar estadísticas reales, actividad reciente, ejemplos personalizados y configuración en `datos/progreso.json`.
- **`interfaz.py`**: implementa `VentanaPrincipal` y las vistas `Inicio`, `Adivinador`, `Mis estructuras`, `Estadísticas` y `Configuración`.

---

## 5. ¿Qué estructuras de datos implementa?
1. **Árbol Binario de Decisiones** (`ArbolDecisiones`): utilizado exclusivamente por el Adivinador.
2. **Árbol Binario de Búsqueda** (`ArbolBinarioBusqueda`): utilizado en el Laboratorio.
3. **Pila** (`Pila`): utilizada en el Laboratorio y también en `MotorAdivinador` para el historial de preguntas y retroceso.
4. **Cola** (`Cola`): utilizada en el Laboratorio y en el recorrido `por_niveles()` del BST.
5. **Lista Enlazada Simple** (`ListaEnlazada`): utilizada en el Laboratorio.
6. **Tabla Hash con Encadenamiento** (`TablaHash`): utilizada en el Laboratorio.

---

## 6. ¿Cómo funciona el árbol de decisiones?
Cada nodo interno (`NodoDecision` con `es_hoja = False`) contiene una pregunta cerrada de Sí/No y dos referencias: `si` (rama izquierda) y `no` (rama derecha). Las hojas (`es_hoja = True`) representan conceptos finales.

Cuando el Adivinador se equivoca en una hoja:
1. Solicita el concepto correcto, una pregunta que lo distinga del concepto propuesto y cuál es la respuesta (`Sí` o `No`) para el concepto nuevo.
2. Convierte la hoja equivocada en un nodo de pregunta.
3. Crea un nodo hoja nuevo y reubica ambos conceptos en las ramas `si` y `no` según corresponda.
4. Guarda el árbol actualizado en `datos/arbol_decisiones.json`.

---

## 7. ¿Cómo funciona el árbol binario de búsqueda?
El `ArbolBinarioBusqueda` organiza valores numéricos cumpliendo la propiedad: todos los valores menores que un nodo van a su subárbol izquierdo y los mayores a su subárbol derecho.

- **Inserción / Búsqueda:** compara el valor con el nodo actual y avanza a la izquierda o derecha.
- **Eliminación:** contempla tres casos:
  1. **Sin hijos (hoja):** se desconecta directamente.
  2. **Un hijo:** el nodo es reemplazado por su único hijo.
  3. **Dos hijos:** se busca el sucesor inorden (el menor valor del subárbol derecho), se copia su valor al nodo actual y se elimina el sucesor duplicado.
- **Recorridos:** `inorden` (izquierda-raíz-derecha), `preorden` (raíz-izquierda-derecha), `postorden` (izquierda-derecha-raíz) y `por_niveles` (BFS usando la clase `Cola`).

---

## 8. ¿Cómo funcionan la pila y la cola?
- **Pila (`Pila`):** sigue el principio **LIFO** (*Last In, First Out*). Mantiene un puntero `cima`. Tanto `push()` (apilar) como `pop()` (desapilar) y `peek()` (consultar la cima) modifican o leen únicamente el nodo en `cima`.
- **Cola (`Cola`):** sigue el principio **FIFO** (*First In, First Out*). Mantiene dos punteros: `frente` y `final`. `enqueue()` enlaza un nuevo nodo después de `final`, y `dequeue()` retira el nodo en `frente`.

---

## 9. ¿Cómo funciona la lista enlazada?
`ListaEnlazada` mantiene una referencia `cabeza` al primer `NodoLista`. Cada nodo contiene `valor` y `siguiente`. Permite:
- `insertar_inicio(v)`: enlaza el nuevo nodo antes de `cabeza`.
- `insertar_final(v)`: recorre hasta el último nodo (`siguiente is None`) y lo enlaza.
- `insertar_en(pos, v)`: avanza hasta `pos - 1` y ajusta las referencias.
- `buscar(v)` y `eliminar(v)`: recorren secuencialmente desde `cabeza`.

---

## 10. ¿Cómo funciona la tabla hash?
`TablaHash` cuenta con un arreglo fijo de cubetas (`capacidad = 8`).
1. `funcion_hash(clave)` suma los códigos `ord(caracter)` de la clave en texto y aplica módulo `% capacidad` para obtener un índice entre `0` y `7`.
2. Si la cubeta está vacía, guarda un objeto `EntradaHash(clave, valor)`.
3. Si la cubeta ya tiene entradas (**colisión**), encadena la nueva `EntradaHash` al final de la lista enlazada de esa cubeta.

---

## 11. ¿Cómo funciona el intérprete?
`InterpreteSeguro` **no utiliza `eval()` ni `exec()`**. En su lugar:
1. Ignora líneas vacías y comentarios (`#`).
2. Aplica una expresión regular estricta (`objeto.metodo(argumentos)`) para separar el objeto, el método y los argumentos.
3. Verifica que el objeto corresponda a la estructura activa y que el método esté en el diccionario `METODOS_PERMITIDOS` con el número esperado de argumentos.
4. Convierte cada argumento únicamente si es un literal seguro (entero, flotante, booleano `True`/`False` o cadena entre comillas).
5. Invoca directamente el método real de la instancia Python mediante `getattr(instancia, metodo)(*args)`.

Ejemplos válidos:
```python
arbol.insertar(15)
pila.push(10)
cola.enqueue(20)
lista.insertar_final(30)
tabla.insertar("nombre", "Ana")
```

---

## 12. ¿Cómo se conecta la visualización con las estructuras reales?
No existe una estructura paralela o falsa para dibujar. Cada vez que una operación modifica `ArbolDecisiones`, `ArbolBinarioBusqueda`, `Pila`, `Cola`, `ListaEnlazada` o `TablaHash`, el visualizador lee directamente los atributos reales de la instancia (`raiz`, `cima`, `frente`, `cabeza`, `cubetas`) y reconstruye la escena gráfica en `QGraphicsScene`, resaltando el paso actual cuando se ejecuta paso a paso.

---

## 13. Complejidad temporal de las operaciones principales

| Estructura | Operación | Complejidad | Observación |
|---|---|---|---|
| **Pila** | `push`, `pop`, `peek` | $O(1)$ | Acceso directo a `cima`. |
| **Cola** | `enqueue`, `dequeue`, `peek` | $O(1)$ | Punteros directos a `frente` y `final`. |
| **Lista Enlazada** | `insertar_inicio` | $O(1)$ | Ajuste directo en `cabeza`. |
| **Lista Enlazada** | `insertar_final`, `buscar`, `eliminar` | $O(n)$ | Requiere recorrido secuencial. |
| **Árbol Binario de Búsqueda** | `insertar`, `buscar`, `eliminar` | $O(h)$ | $O(\log n)$ si está balanceado; $O(n)$ en el peor caso lineal. |
| **Árbol Binario de Búsqueda** | `inorden`, `preorden`, `postorden`, `por_niveles` | $O(n)$ | Visita cada nodo una vez. |
| **Tabla Hash** | `insertar`, `buscar`, `eliminar` | $O(1)$ promedio | $O(n)$ en el peor caso si todas las claves colisionan. |

---

## 14. ¿Cómo se ejecuta la aplicación?

1. Instalar dependencias (si no están instaladas):
   ```bash
   pip install -r requirements.txt
   ```
2. Ejecutar la aplicación de escritorio:
   ```bash
   python main.py
   ```
3. Ejecutar la batería de pruebas automatizadas:
   ```bash
   python -m unittest discover -s pruebas -v
   ```

---

## 15. Cómo funciona DECODI (Guía para defensa académica)

Esta sección resume paso a paso cómo opera el programa por dentro, usando conceptos básicos de programación orientada a objetos y estructuras de datos.

### 15.1 Cómo se inicia el programa
1. Al ejecutar `python main.py`, Python llama a `main()`, cambia el directorio de trabajo a la carpeta del proyecto para localizar `datos/` y `recursos/`, e inicia `QApplication`.
2. Se crea una instancia de `VentanaPrincipal` (en `interfaz.py`), la cual carga:
   - `ArbolDecisiones()` desde `datos/arbol_decisiones.json` y `datos/conceptos.json`.
   - `GestorProgreso()` desde `datos/progreso.json`.
   - Las 6 páginas dentro de un `QStackedWidget`: `Inicio`, `Adivinador`, `Laboratorio`, `Mis estructuras`, `Estadísticas` y `Configuración`.

### 15.2 Cómo funciona el Adivinador
- El controlador del juego es `MotorAdivinador` (en `juego.py`).
- Mantiene dos elementos principales:
  1. `self.nodo_actual`: referencia al nodo del árbol donde se encuentra el jugador.
  2. `self.historial`: una **Pila (`Pila`)** real donde se apila cada pregunta y respuesta dada.
- Si el usuario presiona **Sí** o **No**, `responder(es_si)` guarda el paso en la pila y avanza a `nodo_actual.si` o `nodo_actual.no`.
- Si el usuario presiona **Retroceder paso**, `retroceder()` desapila (`pop()`) el último registro de la pila y restaura `nodo_actual`.

### 15.3 Cómo se construye y recorre el árbol de decisiones
- Cada nodo es un objeto `NodoDecision` con `texto`, `es_hoja` (`True`/`False`), `si` y `no`.
- Si el archivo `datos/arbol_decisiones.json` no existe, `construir_arbol_inicial()` crea un árbol binario con 22 conceptos básicos y lo guarda en JSON.
- Cuando el juego llega a una hoja (`es_hoja == True`) y el usuario responde que **No** era ese concepto:
  1. `aprender(...)` convierte esa hoja en un nodo de pregunta (`es_hoja = False`).
  2. Crea dos hojas nuevas: una para el concepto anterior y otra para el concepto nuevo, colocándolas en `si` y `no`.
  3. Llama a `guardar()` para que el aprendizaje quede guardado en `datos/arbol_decisiones.json`.

### 15.4 Cómo se ejecutan las instrucciones del Laboratorio
- El estudiante escribe instrucciones en `EditorCodigo` (por ejemplo, `arbol.insertar(15)` o `pila.push(10)`).
- Al presionar **Ejecutar** o **Siguiente paso**, `InterpreteSeguro` (`interprete.py`):
  1. Usa una expresión regular (`PATRON_INSTRUCCION`) para separar `objeto`, `metodo` y `argumentos`.
  2. Verifica que `objeto` corresponda a la estructura seleccionada y que `metodo` esté en `METODOS_PERMITIDOS`.
  3. Convierte los argumentos a enteros, flotantes, booleanos o cadenas **sin usar `eval()` ni `exec()`**.
  4. Ejecuta el método real de la instancia Python (`getattr(instancia, metodo)(*args)`), lo que devuelve el resultado y una lista de `pasos` descriptivos para la consola y el visualizador.

### 15.5 Cómo funcionan las estructuras principales
- **Árbol Binario de Búsqueda (`ArbolBinarioBusqueda`):** cada `NodoBST` guarda `valor`, `izquierdo` y `derecho`. Los menores van a la izquierda y los mayores a la derecha. La eliminación contempla hoja, un hijo y dos hijos (sucesor inorden).
- **Pila (`Pila`):** usa `NodoPila(valor, siguiente)` y un puntero `cima`. `push` y `pop` solo modifican `cima` en $O(1)$.
- **Cola (`Cola`):** usa `NodoCola(valor, siguiente)` con punteros `frente` y `final`. `enqueue` agrega en `final` y `dequeue` retira de `frente` en $O(1)$ (orden FIFO).

### 15.6 Cómo se actualizan los visualizadores
- **Visualizador del Laboratorio (`VisualizadorLaboratorio`):** lee directamente los atributos reales de la estructura (`raiz`, `cima`, `frente`, `cabeza`, `cubetas`) y dibuja nodos y flechas en `QGraphicsScene`, ajustando el contenido con `ajustar_a_pantalla()`.
- **Visualizador del Adivinador (`VisualizadorArbolDecisiones`):**
  1. Calcula recursivamente el ancho de cada subárbol (`_calcular_anchos`) y asigna coordenadas reales `(x, y)` en `self.posiciones` sin superposiciones.
  2. Si **Seguimiento automático** está activo, al cambiar de pregunta desplaza suavemente la cámara (`centrar_en_actual`) usando interpolación lineal (`_paso_camara`) hacia la posición real del nodo actual.
  3. El botón **Centrar** enfoca el nodo actual con un zoom legible, mientras que **Ajustar a pantalla** calcula la escala exacta con margen para mostrar todo el árbol completo.
  4. Si el usuario arrastra con el ratón o usa el zoom manual (`+`, `-` o rueda), la animación automática se detiene para no interrumpir la exploración manual.

#   A D I C O D I  
 