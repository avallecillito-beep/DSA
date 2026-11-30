
import math
import random
import time
import tkinter as tk
from tkinter import ttk

from matplotlib.backends.backend_tkagg import (
    FigureCanvasTkAgg,
    NavigationToolbar2Tk
)

from matplotlib.collections import LineCollection
from matplotlib.figure import Figure

from dijkstra import dijkstra
from Graph_Processing import build_adjacency, load_network


# Configuration
SPEED_KMH = 40
ANIMATION_DELAY_MS = 250


class MapApp:

    def __init__(self, master):

        self.master = master

        master.title(
            "Dijkstra Algorithm - Metrocentro, Managua"
        )

        master.geometry("1100x800")

        # Load road network and build graph
        self.coords, roads = load_network()
        self.graph = build_adjacency(self.coords, roads)
        self.nodes = list(self.coords)

        if not self.nodes:
            raise ValueError("The road network is empty.")

        # Store the shortest edge between each pair of nodes
        self.shortest_roads = {}

        for source, destination, weight, points in roads:

            endpoints = (source, destination)

            best_weight, _ = self.shortest_roads.get(
                endpoints, (math.inf, None)
            )

            if weight < best_weight:
                self.shortest_roads[endpoints] = (
                    weight, points
                )

        # Application state
        self.start = None
        self.end = None
        self.route_artists = []
        self.animation_id = None

        # Information labels
        self.status = tk.StringVar(master)
        self.progress = tk.StringVar(master)

        self.status.set(
            "Haz clic en el mapa para elegir el origen."
        )

        self.build_widgets()
        self.draw_map(roads)


    def build_widgets(self):

        # Top controls
        controls = ttk.Frame(self.master)
        controls.pack(side=tk.TOP, fill=tk.X, padx=8, pady=8)

        ttk.Button(
            controls,
            text="Ruta aleatoria",
            command=self.random_route
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            controls,
            text="Limpiar",
            command=self.reset
        ).pack(side=tk.LEFT, padx=5)

        ttk.Label(
            controls,
            text=f"Velocidad del vehículo: {SPEED_KMH} km/h"
        ).pack(side=tk.RIGHT, padx=5)

        # Route information
        ttk.Label(
            self.master,
            textvariable=self.status,
            wraplength=1000
        ).pack(side=tk.TOP, fill=tk.X, padx=10, pady=4)

        # Animation information
        ttk.Label(
            self.master,
            textvariable=self.progress
        ).pack(side=tk.TOP, fill=tk.X, padx=10, pady=4)

        # Matplotlib figure
        self.figure = Figure(figsize=(9, 7), dpi=100)
        self.ax = self.figure.add_subplot(111)

        self.canvas = FigureCanvasTkAgg(
            self.figure,
            master=self.master
        )

        # Navigation toolbar
        self.toolbar = NavigationToolbar2Tk(
            self.canvas,
            self.master
        )

        self.toolbar.update()

        self.canvas.get_tk_widget().pack(
            side=tk.TOP,
            fill=tk.BOTH,
            expand=True
        )

        # Mouse click event
        self.canvas.mpl_connect(
            "button_press_event",
            self.on_click
        )


    def draw_map(self, roads):

        # Draw all road geometries
        segments = [
            points for _, _, _, points in roads
        ]

        self.ax.add_collection(
            LineCollection(
                segments,
                colors="#9aa0a6",
                linewidths=0.7
            )
        )

        # Draw graph nodes
        xs, ys = zip(*self.coords.values())

        self.ax.scatter(
            xs,
            ys,
            s=3,
            color="#5f6368",
            zorder=2
        )

        # Geographic aspect ratio correction
        mean_lat = sum(ys) / len(ys)

        self.ax.set_aspect(
            1 / math.cos(math.radians(mean_lat))
        )

        self.ax.autoscale()
        self.ax.set_title("Metrocentro, Managua")
        self.ax.set_xlabel("Longitude")
        self.ax.set_ylabel("Latitude")

        self.figure.tight_layout()
        self.canvas.draw_idle()


    def nearest_node(self, x, y):

        cos_lat = math.cos(math.radians(y))

        best = None
        best_dist = math.inf

        for node, (node_x, node_y) in self.coords.items():

            distance = (
                ((node_x - x) * cos_lat) ** 2
                + (node_y - y) ** 2
            )

            if distance < best_dist:
                best = node
                best_dist = distance

        return best


    def on_click(self, event):

        # Ignore invalid clicks and navigation actions
        if (
            event.inaxes != self.ax
            or event.button != 1
            or self.toolbar.mode
        ):
            return

        node = self.nearest_node(
            event.xdata, event.ydata
        )

        # Select starting node
        if self.start is None or self.end is not None:

            self.reset()
            self.set_start(node)

            self.status.set(
                "Origen elegido. Ahora selecciona el destino."
            )

            self.canvas.draw_idle()

        # Select destination and execute Dijkstra
        else:

            self.set_end(node)
            self.run_dijkstra()


    def set_start(self, node):

        self.start = node

        x, y = self.coords[node]

        marker = self.ax.scatter(
            x, y,
            s=80,
            color="#188038",
            edgecolors="white",
            zorder=5
        )

        self.route_artists.append(marker)


    def set_end(self, node):

        self.end = node

        x, y = self.coords[node]

        marker = self.ax.scatter(
            x, y,
            s=80,
            color="#1a73e8",
            edgecolors="white",
            zorder=5
        )

        self.route_artists.append(marker)


    def run_dijkstra(self):

        # Measure algorithm execution time
        started = time.perf_counter()

        path, distance = dijkstra(
            self.graph,
            self.start,
            self.end
        )

        elapsed_ms = (
            time.perf_counter() - started
        ) * 1000

        # Handle unreachable destinations
        if not path:

            self.status.set(
                "No existe una ruta entre estos dos puntos."
            )

            self.progress.set("")
            self.canvas.draw_idle()

            return

        # Calculate estimated travel time
        speed_ms = SPEED_KMH / 3.6

        total_seconds = round(distance / speed_ms)

        minutes, seconds = divmod(
            total_seconds, 60
        )

        # Display route information
        self.status.set(
            f"Distancia: {distance:,.0f} m "
            f"({distance / 1000:.2f} km) | "
            f"Viaje estimado: {minutes} min {seconds} s | "
            f"Nodos: {len(path)} | "
            f"Dijkstra: {elapsed_ms:.2f} ms"
        )

        # Create an initially empty route
        line = LineCollection(
            [],
            colors="#d93025",
            linewidths=3,
            zorder=4
        )

        self.ax.add_collection(
            line,
            autolim=False
        )

        self.route_artists.append(line)

        # Create moving yellow marker
        marker, = self.ax.plot(
            [],
            [],
            "o",
            color="#f9ab00",
            markersize=8,
            zorder=6
        )

        self.route_artists.append(marker)

        # Start route animation
        self.animate_route(
            path,
            0,
            line,
            marker,
            [],
            0
        )


    def animate_route(
        self, path, index, line,
        marker, segments, traveled
    ):

        self.animation_id = None

        # Current node
        node = path[index]

        # Add the next road segment
        if index > 0:

            edge = (path[index - 1], node)

            weight, points = self.shortest_roads[edge]

            segments.append(points)

            traveled += weight

            line.set_segments(segments)

        # Move marker to current node
        x, y = self.coords[node]

        marker.set_data([x], [y])

        # Display animation progress
        self.progress.set(
            f"Nodo: {index + 1}/{len(path)} | "
            f"ID: {node} | "
            f"Distancia recorrida: {traveled:,.0f} m"
        )

        self.canvas.draw_idle()

        # Schedule the next animation step
        if index + 1 < len(path):

            self.animation_id = self.master.after(
                ANIMATION_DELAY_MS,
                self.animate_route,
                path,
                index + 1,
                line,
                marker,
                segments,
                traveled
            )

        # Finish animation
        else:

            marker.set_visible(False)

            self.progress.set(
                f"Ruta completada | "
                f"Nodos recorridos: {len(path)} | "
                f"Distancia: {traveled:,.0f} m | "
                f"Destino: {node}"
            )

            self.canvas.draw_idle()


    def random_route(self):

        if len(self.nodes) < 2:
            self.status.set("No hay suficientes nodos.")
            return

        self.reset()

        start, end = random.sample(
            self.nodes, 2
        )

        self.set_start(start)
        self.set_end(end)

        self.run_dijkstra()


    def reset(self):

        # Cancel any pending animation
        if self.animation_id is not None:

            self.master.after_cancel(
                self.animation_id
            )

            self.animation_id = None

        # Remove previous route and markers
        for artist in self.route_artists:
            artist.remove()

        self.route_artists.clear()

        self.start = None
        self.end = None

        self.progress.set("")

        self.status.set(
            "Haz clic en el mapa para elegir el origen."
        )

        self.canvas.draw_idle()


if __name__ == "__main__":

    root = tk.Tk()

    MapApp(root)

    root.mainloop()
