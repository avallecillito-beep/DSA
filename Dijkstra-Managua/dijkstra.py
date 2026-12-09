
import heapq
from math import inf

from Graph_Processing import build_adjacency, load_network


def dijkstra(graph, start, end, *, on_visit=None):
    """Find the shortest path and optionally report each settled node and its predecessor."""

    if start not in graph or end not in graph:
        return [], inf

    # Data structures
    distances = {start: 0}
    previous = {}
    queue = [(0, start)]

    while queue:

        # Extract the node with the lowest distance
        dist, current = heapq.heappop(queue)

        # Ignore outdated distances
        if dist > distances[current]:
            continue

        if on_visit is not None:
            on_visit(current, previous.get(current))

        # Reconstruct the shortest path
        if current == end:
            path = [end]

            while path[-1] != start:
                path.append(previous[path[-1]])

            path.reverse()

            return path, dist

        # Edge relaxation
        for neighbor, weight in graph[current]:

            new_dist = dist + weight

            if new_dist < distances.get(neighbor, inf):

                distances[neighbor] = new_dist
                previous[neighbor] = current

                heapq.heappush(
                    queue, (new_dist, neighbor)
                )

    # Destination is unreachable
    return [], inf


if __name__ == "__main__":

    coordinates, roads = load_network()
    graph = build_adjacency(coordinates, roads)

    print("Nodes:", len(graph))

    if graph:

        start = next(iter(graph))
        end = next(reversed(graph))

        path, distance = dijkstra(graph, start, end)

        print("Start:", start)
        print("Destination:", end)
        print("Path:", path)
        print("Distance (m):", round(distance, 2))
