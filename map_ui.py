import math
import random
import time
import tkinter as tk
from tkinter import ttk

from matplotlib.backends.backend_tkagg import (
    FigureCanvasTkAgg,
    # Matplotlib documents this import in its Tk embedding example.
    NavigationToolbar2Tk,  # pyright: ignore[reportPrivateImportUsage]
)
from matplotlib.collections import LineCollection
from matplotlib.figure import Figure

from dijkstra import dijkstra
from Graph_Processing import build_adjacency, load_network


class MapApp:
    def __init__(self, master):
        self.master = master
        master.title("Ruta más corta con el algoritmo de Dijkstra - Metrocentro, Managua")

        self.coords, roads = load_network()
        self.graph = build_adjacency(self.coords, roads)
        self.nodes = list(self.coords)
        self.shortest_roads = {}
        for source, destination, weight, points in roads:
            endpoints = (source, destination)
            best_weight, _ = self.shortest_roads.get(endpoints, (math.inf, None))
            if weight < best_weight:
                self.shortest_roads[endpoints] = (weight, points)

        self.start = None
        self.end = None
        self.route_artists = []

        self.status = tk.StringVar(master)
        self.figure = Figure(figsize=(9, 7), dpi=100)
        self.ax = self.figure.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figure, master=master)
        self.toolbar = NavigationToolbar2Tk(self.canvas, master, pack_toolbar=False)

        self.build_widgets()
        self.draw_base_map(roads)
        self.reset()

    def build_widgets(self):
        top = ttk.Frame(self.master, padding=8)
        top.pack(side=tk.TOP, fill=tk.X)
        ttk.Button(top, text="Limpiar", command=self.reset).pack(side=tk.LEFT)
        random_button = ttk.Button(top, text="Ruta aleatoria", command=self.random_route)
        random_button.pack(side=tk.LEFT, padx=6)
        if len(self.nodes) < 2:
            random_button.state(["disabled"])
        ttk.Label(top, textvariable=self.status).pack(side=tk.LEFT, padx=12)

        self.toolbar.pack(side=tk.BOTTOM, fill=tk.X)
        self.canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        self.canvas.mpl_connect("button_press_event", self.on_click)

    def draw_base_map(self, roads):
        segments = [points for _, _, _, points in roads]
        self.ax.add_collection(LineCollection(segments, colors="#9aa0a6", linewidths=0.7))
        xs, ys = zip(*self.coords.values())
        self.ax.scatter(xs, ys, s=3, color="#5f6368", zorder=2)

        mean_lat = sum(ys) / len(ys)
        self.ax.set_aspect(1 / math.cos(math.radians(mean_lat)))
        self.ax.autoscale()
        self.ax.set_title("Metrocentro, Managua")
        self.ax.set_xlabel("Longitud")
        self.ax.set_ylabel("Latitud")
        self.figure.text(0.98, 0.01, "© OpenStreetMap contributors", ha="right", fontsize=8)
        self.figure.tight_layout(rect=(0, 0.03, 1, 1))

    def nearest_node(self, x, y):
        """Return the node closest to the given longitude and latitude."""
        cos_lat = math.cos(math.radians(y))
        best, best_dist = None, math.inf
        for node, (node_x, node_y) in self.coords.items():
            distance = ((node_x - x) * cos_lat) ** 2 + (node_y - y) ** 2
            if distance < best_dist:
                best, best_dist = node, distance
        return best

    def on_click(self, event):
        if event.inaxes != self.ax or event.button != 1 or self.toolbar.mode:
            return

        node = self.nearest_node(event.xdata, event.ydata)
        if self.start is None or self.end is not None:
            self.reset()
            self.set_start(node)
            self.status.set("Origen elegido. Ahora haz clic en el destino.")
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
        started = time.perf_counter()
        path, distance = dijkstra(self.graph, self.start, self.end)
        elapsed_ms = (time.perf_counter() - started) * 1000

        if path:
            segments = [self.shortest_roads[edge][1] for edge in zip(path, path[1:])]
            if segments:
                line = LineCollection(segments, colors="#d93025", linewidths=3, zorder=4)
                self.ax.add_collection(line, autolim=False)
                self.route_artists.append(line)
            self.status.set(
                f"Distancia: {distance:,.0f} m ({distance / 1000:.2f} km)  |  "
                f"Nodos en la ruta: {len(path)}  |  Calculado en {elapsed_ms:.1f} ms"
            )
        else:
            self.status.set("No hay ruta entre esos dos puntos en la red vial.")
        self.canvas.draw_idle()

    def random_route(self):
        self.reset()
        start, end = random.sample(self.nodes, 2)
        self.set_start(start)
        self.set_end(end)
        self.run_dijkstra()

    def reset(self):
        for artist in self.route_artists:
            artist.remove()
        self.route_artists.clear()
        self.start = None
        self.end = None
        self.status.set("Haz clic en el mapa para elegir el origen.")
        self.canvas.draw_idle()


if __name__ == "__main__":
    root = tk.Tk()
    MapApp(root)
    root.mainloop()
