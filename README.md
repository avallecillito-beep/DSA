# Ruta más corta con Dijkstra – Metrocentro, Managua

Proyecto final de Data Structure & Algorithms. Desarollamos una Aplicación en Python que calcula la **ruta más corta entre dos puntos** de la red de calles de Metrocentro (Managua, Nicaragua) applicando  el **algoritmo de Dijkstra**, y la muestra sobre el mapa en un interfaz gráfico.

<p align="center">
  <img src="output/road_network.png" width="400" alt="Red de calles de Metrocentro">
</p>


## ¿Qué hace?

1. Convierte una parte del mapa de OpenStreetMap en un **grafo**: las intersecciones son nodos y las calles son aristas con su longitud en metros.

2. Implementa **Dijkstra** con una cola de prioridad (`heapq`) para encontrar el camino de menor distancia.

3. Ofrece una **interfaz gráfica**: se hace clic en el origen, clic en el destino, y la ruta se dibuja en rojo con su distancia.

## Datos del grafo

| Dato | Valor |
| --- | --- |
| Nodos (intersecciones) | 1,294 |
| Aristas (tramos de calle) | 3,390 |
| Peso de cada arista | Longitud en metros |
| Tipo de grafo | **Dirigido** (respeta calles de un solo sentido) |

Como el grafo es dirigido, entre algunos pares de puntos puede no existir ruta. En ese caso la interfaz muestra un mensaje en lugar de fallar.

## Estructura de nuestro proyecto

```
DSA/
├── Generate_Network.py   -> Descarga el mapa y genera los archivos del grafo
├── Graph_Processing.py   -> Procesa el grafo y genera la lista de adyacencia
├── dijkstra.py           -> Algoritmo de Dijkstra y lectura del grafo
├── map_ui.py             -> Interfaz gráfica (tkinter + matplotlib)
├── output/
│   ├── adjacency_list.json   -> Grafo como lista de adyacencia (entrada de Dijkstra)
│   ├── connected_graph.json  -> Grafo conectado
│   ├── nodes.csv             -> Coordenadas (latitud, longitud) de cada nodo
│   ├── edges.csv             -> Aristas con su peso en metros
│   ├── metrocentro.graphml   -> Grafo en formato GraphML
│   └── road_network.png      -> Imagen de la red de calles
└── cache/                    -> Datos descargados de OpenStreetMap
```

## Cómo se ejecutarlo:

### 1. Requisitos

- Python 3.10 o superior (en Windows ya incluye `tkinter`).
- Librerías:

```bash
pip install matplotlib
```

Para volver a generar el mapa desde cero (`Generate_Network.py`) también se necesitan:

```bash
pip install osmnx pandas networkx
```

### 2. Abrir la interfaz

Con los archivos de `output/` ya generados:

```bash
python map_ui.py
```

### 3. Probar solo el algoritmo

```bash
python dijkstra.py
```

Imprime el número de nodos, una ruta de ejemplo y su distancia en metros.

## Cómo usar la interfaz

| Acción | Qué hace |
| --- | --- |
| Primer clic en el mapa | Elige el **origen** (punto verde) |
| Segundo clic en el mapa | Elige el **destino** (cuadro azul) y dibuja la ruta en rojo |
| **Ruta aleatoria** | Calcula una ruta entre dos nodos al azar |
| **Limpiar** | Borra la ruta y empieza de nuevo |
| Barra de herramientas | Zoom y desplazamiento del mapa |

Junto a los botones se muestra la distancia (m y km), la cantidad de nodos de la ruta, un tiempo estimado a pie (5 km/h) y cuánto tardó el algoritmo.

----
## ¿Cómo funciona el algoritmo?

`dijkstra.py` tiene dos funciones principales:

- `load_graph(path)`: lee `adjacency_list.json` y devuelve un diccionario `{nodo: [(vecino, peso), ...]}`.
- `dijkstra(graph, start, end)`: devuelve `(ruta, distancia_en_metros)`. Si no existe camino, devuelve `([], inf)`.


------------

## Pasos del algoritmo:

1. Todas las distancias empiezan en infinito, excepto el origen, que vale 0.
2. Se guarda el origen en una **cola de prioridad** ordenada por distancia.
3. Se saca el nodo con menor distancia y se revisan sus vecinos. Si pasar por ese nodo da un camino más corto, se actualiza la distancia del vecino y se guarda de dónde viene.
4. Se repite hasta llegar al destino o hasta que la cola quede vacía.
5. La ruta se reconstruye hacia atrás siguiendo el nodo previo de cada paso.


### La Complejidad: 
O((V + E) log V), donde V es el número de nodos y E el de aristas.

### Su Validación: 
El resultado se comparó con `nx.dijkstra_path_length` de `networkx` en 30 pares de nodos al azar y las distancias coincidieron en todos.

---

## Limitaciones

- El mapa cubre solo la zona de Metrocentro.
- El tiempo a pie es una estimación sobre la distancia; no considera pendientes, tráfico ni cruces.
- El nodo más cercano a cada clic se busca recorriendo todos los nodos, lo cual es suficiente para este tamaño de grafo.
---

## Equipo
[![Yara](https://img.shields.io/badge/Yara%20Sofia%20Aguilar%20Rodriguez-ff69b4?style=for-the-badge&labelColor=444444&logo=github&logoColor=white)](https://github.com/SweetlemonUWU)

[![Alexis](https://img.shields.io/badge/Alexis%20Benjamin%20Vallecillo%20Hernandez-fbc02d?style=for-the-badge&labelColor=444444&logo=github&logoColor=white)](https://github.com/avallecillito-beep)

[![Yuli](https://img.shields.io/badge/-Yuliana%20De%20Fatima%20Rivera%20Aragón-8e44ad?style=for-the-badge&labelColor=444444&logo=github&logoColor=white)](https://github.com/Orwyui)


