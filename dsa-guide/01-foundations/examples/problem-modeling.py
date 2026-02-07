"""
Problem Modeling — Translating a Real-World Problem into a Computational Model
================================================================================

Purpose:
    Demonstrates how to take a real-world problem ("find the shortest route 
    between two cities") and model it as a weighted graph, then solve it 
    using Dijkstra's algorithm.

Key Concepts:
    - Identifying entities (cities) and relationships (roads)
    - Choosing an abstract model (weighted directed graph)
    - Selecting appropriate data structures (adjacency list, priority queue)
    - Implementing the solution

Expected Output:
    Shortest distances from the source city to all reachable cities,
    along with the actual paths.
"""

import heapq
from collections import defaultdict


def build_graph(edges):
    """
    Build an adjacency list representation of a weighted directed graph.

    Each edge is a tuple: (source, destination, weight).
    Returns a dict mapping each node to a list of (neighbor, weight) pairs.
    """
    graph = defaultdict(list)
    for source, dest, weight in edges:
        graph[source].append((dest, weight))
        # For undirected roads, also add the reverse edge:
        graph[dest].append((source, weight))
    return graph


def dijkstra(graph, start):
    """
    Dijkstra's shortest path algorithm.

    Args:
        graph: adjacency list {node: [(neighbor, weight), ...]}
        start: source node

    Returns:
        distances: dict mapping each node to its shortest distance from start
        predecessors: dict for reconstructing shortest paths
    """
    distances = {start: 0}
    predecessors = {start: None}
    priority_queue = [(0, start)]  # (distance, node)

    while priority_queue:
        current_dist, current_node = heapq.heappop(priority_queue)

        # Skip if we've already found a shorter path
        if current_dist > distances.get(current_node, float('inf')):
            continue

        for neighbor, weight in graph[current_node]:
            new_dist = current_dist + weight

            if new_dist < distances.get(neighbor, float('inf')):
                distances[neighbor] = new_dist
                predecessors[neighbor] = current_node
                heapq.heappush(priority_queue, (new_dist, neighbor))

    return distances, predecessors


def reconstruct_path(predecessors, target):
    """Reconstruct the shortest path from source to target."""
    path = []
    current = target
    while current is not None:
        path.append(current)
        current = predecessors.get(current)
    return list(reversed(path))


def main():
    # ── Step 1: Real-world data ──
    # Roads between cities with distances (km)
    roads = [
        ("Austin",      "Dallas",       195),
        ("Austin",      "Houston",      165),
        ("Austin",      "San Antonio",   80),
        ("Dallas",      "Houston",      240),
        ("Dallas",      "Fort Worth",    32),
        ("Houston",     "San Antonio",  197),
        ("Fort Worth",  "San Antonio",  264),
    ]

    # ── Step 2: Model as a graph ──
    city_graph = build_graph(roads)

    print("=== Graph (Adjacency List) ===")
    for city, neighbors in sorted(city_graph.items()):
        neighbor_str = ", ".join(f"{n} ({w} km)" for n, w in neighbors)
        print(f"  {city} → {neighbor_str}")

    # ── Step 3: Solve with Dijkstra ──
    source = "Austin"
    distances, predecessors = dijkstra(city_graph, source)

    print(f"\n=== Shortest Distances from {source} ===")
    for city, dist in sorted(distances.items()):
        path = reconstruct_path(predecessors, city)
        path_str = " → ".join(path)
        print(f"  {city}: {dist} km  (path: {path_str})")


if __name__ == "__main__":
    main()
