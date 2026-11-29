import csv
import math
import random
import time
import tkinter as tk
from pathlib import Path
from tkinter import ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.collections import LineCollection
from matplotlib.figure import Figure

from dijkstra import ADJACENCY_FILE, dijkstra, load_graph

BASE_DIR = Path(__file__).parent
NODES_FILE = BASE_DIR / "output" / "nodes.csv"

ID_NAMES = ("node_id", "osmid", "id", "node", "nodeid")
LAT_NAMES = ("latitude", "lat", "y")
LON_NAMES = ("longitude", "lon", "lng", "x")

WALKING_SPEED_M_PER_MIN = 83.3

def find_column(headers, names):
    lowered = {h.strip().lower(): h for h in headers}
    for name in names:
        if name in lowered:
            return lowered[name]
    return None

def to_int(value):
    try:
        return int(value)
    except ValueError:
        return int(float(value))

def load_coordinates(path):
    coords = {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        headers = list(reader.fieldnames or [])
        if not headers:
            raise ValueError(f"{Path(path).name} is empty")

        id_col = find_column(headers, ID_NAMES) or headers[0]
        lat_col = find_column(headers, LAT_NAMES)
        lon_col = find_column(headers, LON_NAMES)
        if lat_col is None or lon_col is None:
            raise ValueError(
                f"Could not find latitude and longitude columns in {Path(path).name}. "
                f"Columns found: {headers}"
            )


        for row in reader:
            try:
                coords[to_int(row[id_col])] = (float(row[lon_col]), float(row[lat_col]))
            except (ValueError, TypeError):
                continue
    return coords

class MapApp:
    def __init__(self, master):
        self.master = master
        master.title("Ruta más corta con el algoritmo de Dijkstra - Metrocentro, Managua")


        self.graph = load_graph(ADJACENCY_FILE)
        self.coords = load_coordinates(NODES_FILE)
        self.nodes = [n for n in self.graph if n in self.coords]

        self.start = None
        self.end = None
        self.route_artists = []

        self.status = tk.StringVar()
        self.figure = Figure(figsize=(9, 7), dpi=100)
        self.ax = self.figure.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figure, master=master)
        self.toolbar = NavigationToolbar2Tk(self.canvas, master)


        self.build_widgets()
        self.draw_base_map()
        self.reset()



    def build_widgets(self):
        top = ttk.Frame(self.master, padding=8)
        top.pack(side=tk.TOP, fill=tk.X)
        ttk.Button(top, text="Limpiar", command=self.reset).pack(side=tk.LEFT)
        ttk.Button(top, text="Ruta aleatoria", command=self.random_route).pack(
            side=tk.LEFT, padx=6
        )
        ttk.Label(top, textvariable=self.status).pack(side=tk.LEFT, padx=12)

        self.toolbar.update()
        self.canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        self.canvas.mpl_connect("button_press_event", self.on_click)


    def draw_base_map(self):
        segments = []
        for u, neighbors in self.graph.items():
            if u not in self.coords:
                continue
            for v, _ in neighbors:
                if v in self.coords:
                    segments.append([self.coords[u], self.coords[v]])

        self.ax.add_collection(LineCollection(segments, colors="#9aa0a6", linewidths=0.7))
        xs = [self.coords[n][0] for n in self.nodes]
        ys = [self.coords[n][1] for n in self.nodes]
        self.ax.scatter(xs, ys, s=3, color="#5f6368", zorder=2)


        mean_lat = sum(ys) / len(ys)
        self.ax.set_aspect(1 / math.cos(math.radians(mean_lat)))
        self.ax.autoscale()
        self.ax.set_title("Metrocentro, Managua")
        self.ax.set_xlabel("Longitud")
        self.ax.set_ylabel("Latitud")
        self.figure.tight_layout()


    def nearest_node(self, x, y):
        """Closest node to the point (x, y), in lon/lat."""
        cos_lat = math.cos(math.radians(y))
        best, best_dist = None, float("inf")
        for n in self.nodes:
            node_x, node_y = self.coords[n]
            d = ((node_x - x) * cos_lat) ** 2 + (node_y - y) ** 2
            if d < best_dist:
                best, best_dist = n, d
        return best

    def on_click(self, event):
        if event.inaxes != self.ax or event.button != 1:
            return
        if self.toolbar.mode != "":
            return

        node = self.nearest_node(event.xdata, event.ydata)
        if self.start is None or self.end is not None:
            self.reset()
            self.set_start(node)
            self.status.set("Origen elegido. Ahora haga clic en el destino.")
            self.canvas.draw_idle()
        else:
            self.set_end(node)
            self.run_dijkstra()

    def set_start(self, node):
        self.start = node
        x, y = self.coords[node]
        (marker,) = self.ax.plot(x, y, "o", color="#188038", markersize=11, zorder=5)
        self.route_artists.append(marker)

    def set_end(self, node):
        self.end = node
        x, y = self.coords[node]
        (marker,) = self.ax.plot(x, y, "s", color="#1a73e8", markersize=11, zorder=5)
        self.route_artists.append(marker)


    def run_dijkstra(self):
        t0 = time.perf_counter()
        path, distance = dijkstra(self.graph, self.start, self.end)
        elapsed_ms = (time.perf_counter() - t0) * 1000

        if not path:
            self.status.set("No hay ruta entre esos dos puntos (calles de un solo sentido).")
            self.canvas.draw_idle()
            return


        distance = float(distance)
        xs = [self.coords[n][0] for n in path if n in self.coords]
        ys = [self.coords[n][1] for n in path if n in self.coords]
        (line,) = self.ax.plot(xs, ys, color="#d93025", linewidth=3, zorder=4)
        self.route_artists.append(line)


        minutes = distance / WALKING_SPEED_M_PER_MIN
        self.status.set(
            f"Distancia: {distance:,.0f} m ({distance / 1000:.2f} km)  |  "
            f"Nodos en la ruta: {len(path)}  |  A pie: {minutes:.0f} min  |  "
            f"Calculado en {elapsed_ms:.1f} ms"
        )
        self.canvas.draw_idle()


    def random_route(self):
        self.reset()
        a, b = random.sample(self.nodes, 2)
        self.set_start(a)
        self.set_end(b)
        self.run_dijkstra()


    def reset(self):
        for artist in self.route_artists:
            artist.remove()
        self.route_artists = []
        self.start = None
        self.end = None
        self.status.set("Haz clic en el mapa para elegir el Origen.")
        self.canvas.draw_idle()


if __name__ == "__main__":
    root = tk.Tk()
    MapApp(root)
    root.mainloop()