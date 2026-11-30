import csv
import json

from Graph_Processing import EDGES_FILE, NODES_FILE, OUTPUT_DIR, PROJECT_DIR


METROCENTRO = (12.12801, -86.26486)
DISTANCE = 1500


def export_network(graph, nodes_path=NODES_FILE, edges_path=EDGES_FILE):
    with open(nodes_path, "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["node_id", "latitude", "longitude"])
        for node, data in graph.nodes(data=True):
            writer.writerow([node, data["y"], data["x"]])

    with open(edges_path, "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["source", "destination", "key", "weight_meters", "geometry"])
        for source, destination, key, data in graph.edges(keys=True, data=True):
            geometry = data.get("geometry")
            points = "" if geometry is None else json.dumps(list(geometry.coords))
            writer.writerow([source, destination, key, data["length"], points])


def main():
    import osmnx as ox

    ox.settings.use_cache = True
    ox.settings.cache_folder = PROJECT_DIR / "cache"
    print("Downloading Metrocentro road network...")
    graph = ox.graph.graph_from_point(
        METROCENTRO, dist=DISTANCE, network_type="drive", simplify=True
    )

    OUTPUT_DIR.mkdir(exist_ok=True)
    export_network(graph)
    print(f"Exported {graph.number_of_nodes():,} nodes and {graph.number_of_edges():,} directed edges")


if __name__ == "__main__":
    main()
