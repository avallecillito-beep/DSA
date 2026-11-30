import heapq
import json
from math import inf, isfinite

from Graph_Processing import ADJACENCY_FILE


def load_graph(path):
    with open(path, encoding="utf-8") as file:
        data = json.load(file)

    graph = {}
    for node, neighbors in data.items():
        source = int(node)
        edges = graph.setdefault(source, [])
        for neighbor, weight in neighbors:
            destination = int(neighbor)
            if not isfinite(weight) or weight < 0:
                raise ValueError(f"Invalid road length for edge {source} -> {destination}")
            edges.append((destination, weight))
            graph.setdefault(destination, [])
    return graph


def dijkstra(graph, start, end):
    """Find the shortest path in a graph with finite, nonnegative weights."""
    if start not in graph or end not in graph:
        return [], inf

    distances = {start: 0}
    previous = {}
    queue = [(0, start)]

    while queue:
        dist, current = heapq.heappop(queue)
        if dist > distances[current]:
            continue
        if current == end:
            path = [end]
            while path[-1] != start:
                path.append(previous[path[-1]])
            path.reverse()
            return path, dist

        for neighbor, weight in graph[current]:
            new_dist = dist + weight
            if new_dist < distances.get(neighbor, inf):
                distances[neighbor] = new_dist
                previous[neighbor] = current
                heapq.heappush(queue, (new_dist, neighbor))

    return [], inf


if __name__ == "__main__":
    graph = load_graph(ADJACENCY_FILE)
    print("Nodes:", len(graph))
    if graph:
        path, distance = dijkstra(graph, next(iter(graph)), next(reversed(graph)))
        print("Path:", path)
        print("Distance (m):", round(distance, 2))
