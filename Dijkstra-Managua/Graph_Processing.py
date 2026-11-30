import csv
import json
from math import isfinite
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = PROJECT_DIR.parent / "output"
NODES_FILE = OUTPUT_DIR / "nodes.csv"
EDGES_FILE = OUTPUT_DIR / "edges.csv"
ADJACENCY_FILE = OUTPUT_DIR / "adjacency_list.json"


def load_network(nodes_path=NODES_FILE, edges_path=EDGES_FILE):
    """Read node coordinates and directed road segments from the exported CSVs."""
    coordinates = {}
    with open(nodes_path, encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            node = int(row["node_id"])
            longitude = float(row["longitude"])
            latitude = float(row["latitude"])
            if node in coordinates:
                raise ValueError(f"Duplicate node ID: {node}")
            if not (-180 <= longitude <= 180 and -90 <= latitude <= 90):
                raise ValueError(f"Invalid coordinates for node {node}")
            coordinates[node] = (longitude, latitude)

    if not coordinates:
        raise ValueError(f"No nodes found in {nodes_path}")

    roads = []
    with open(edges_path, encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            source = int(row["source"])
            destination = int(row["destination"])
            weight = float(row["weight_meters"])
            if source not in coordinates or destination not in coordinates:
                raise ValueError(f"Unknown node in edge {source} -> {destination}")
            if not isfinite(weight) or weight < 0:
                raise ValueError(f"Invalid road length for edge {source} -> {destination}")

            if geometry := row.get("geometry"):
                points = json.loads(geometry)
            else:
                points = [coordinates[source], coordinates[destination]]
            roads.append((source, destination, weight, points))

    return coordinates, roads


def build_adjacency(nodes, roads):
    graph = {node: [] for node in nodes}
    for source, destination, weight, _ in roads:
        graph[source].append((destination, weight))
    return graph


if __name__ == "__main__":
    coordinates, roads = load_network()
    graph = build_adjacency(coordinates, roads)
    with ADJACENCY_FILE.open("w", encoding="utf-8") as file:
        json.dump(graph, file, indent=2)
    print(f"Saved {len(graph):,} nodes and {len(roads):,} directed edges to {ADJACENCY_FILE.name}")
