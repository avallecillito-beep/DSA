# Ruta más corta con Dijkstra en Metrocentro, Managua

Proyecto final de Data Structures & Algorithms. La aplicación convierte las calles de OpenStreetMap en un grafo dirigido y usa Dijkstra para encontrar la ruta de menor distancia entre dos nodos. Cada arista conserva el sentido de circulación y la longitud del tramo en metros. El mapa incluido contiene 1.294 nodos y 3.390 aristas dirigidas.

## Abrir el mapa

Con Python y Tkinter instalados, abre PowerShell en la carpeta `DSA`, la raíz del repositorio. Si aún necesitas el entorno virtual, créalo e instala las dependencias.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\Dijkstra-Managua\requirements.txt
```

Desde `DSA`, abre el mapa con este comando. El lanzador encuentra el entorno virtual automáticamente.

```powershell
.\map
```

Si ya estás en `Dijkstra-Managua`, ejecuta `..\map`.

Haz clic en el mapa para elegir el origen y luego el destino. Los nodos que visita Dijkstra y los tramos por los que llega a ellos aparecen en rojo conforme avanza la animación. Al terminar, la ruta más corta se dibuja en verde y la interfaz muestra su distancia. Si el destino no es alcanzable en la red vial, aparece un mensaje. Usa **Ruta aleatoria** para elegir dos nodos al azar y **Limpiar** para empezar de nuevo.

Para verificar las dependencias y ejecutar el ejemplo de Dijkstra, usa estos comandos. Con los datos incluidos, el ejemplo imprime 1294 nodos y una ruta de 869.87 metros.

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe .\Dijkstra-Managua\dijkstra.py
```

Si VS Code ya tenía otro intérprete seleccionado, busca **Python: Select Interpreter** en la paleta de comandos y elige el de `.venv`.

## Regenerar los datos

```powershell
.\.venv\Scripts\python.exe .\Dijkstra-Managua\Generate_Network.py
.\.venv\Scripts\python.exe .\Dijkstra-Managua\Graph_Processing.py
```

`Generate_Network.py` guarda los datos del mapa en `Dijkstra-Managua/output/`. La interfaz y el ejemplo de Dijkstra usan `nodes.csv` y `edges.csv`. `Graph_Processing.py` exporta la lista de adyacencia a `adjacency_list.json` en esa misma carpeta.

Datos del mapa © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).

## Equipo

- [Yara Sofia Aguilar Rodriguez](https://github.com/SweetlemonUWU)
- [Alexis Benjamin Vallecillo Hernandez](https://github.com/avallecillito-beep)
- [Yuliana De Fatima Rivera Aragón](https://github.com/Orwyui)
