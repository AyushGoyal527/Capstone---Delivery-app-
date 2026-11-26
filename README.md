# Intelligent Courier Planning System

## Overview
A Python application integrating parcel sorting, 0/1 knapsack dynamic programming, graph shortest paths, approximate TSP route planning, and runtime benchmarking.

## Features
- Editable parcel and delivery-point datasets in a Streamlit interface.
- Deadline-first sorting, then priority and value-per-kg tie-breakers.
- 0/1 Knapsack DP selects a high-value set of parcels within vehicle capacity.
- Weighted undirected graph represented by an adjacency list.
- Dijkstra computes individual shortest paths from the depot.
- Nearest-neighbour TSP approximation creates a delivery tour; 2-opt improves it.
- Runtime measurement for sorting, DP, graph construction, Dijkstra and route approximation.
- Runtime chart, CSV exports and route visualization.

## Data design
Parcels: `parcel_id`, `destination`, `weight_kg`, `priority` (1–5), `value`, `deadline_hr`.
Delivery points: `name`, `x`, `y`. A point named `Depot` is mandatory. Each parcel destination must match a point name.

## Algorithm design
1. **Sorting:** ascending deadline; ties use descending priority and value density.
2. **Packing:** 0/1 Knapsack DP. Weight is discretized into 0.1 kg units. The objective score is parcel value + 10 × priority.
3. **Graph:** complete undirected weighted graph; Euclidean distance between coordinates is the edge weight.
4. **Shortest paths:** Dijkstra with a min-priority queue from Depot to every graph vertex.
5. **Tour:** nearest-neighbour visits each selected destination, returns to Depot, then 2-opt locally improves the tour.
6. **Benchmark:** `time.perf_counter()` measures each major component on synthetic datasets.

## Complexity discussion
- Sorting: O(n log n).
- 0/1 Knapsack: O(n × C), where C is capacity in 0.1 kg units; memory O(n × C) in this implementation.
- Complete graph construction: O(V²) time and O(V²) space.
- Dijkstra with a heap: O((V + E) log V); for a complete graph E = O(V²).
- Nearest-neighbour: O(V²). 2-opt local search is typically O(V²) per pass and may require multiple passes.

## Run on Windows / VS Code
```powershell
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```
Open the local address printed by Streamlit (normally http://localhost:8501).

## Performance testing
Open the **Performance testing** tab and click **Run benchmark**. Export `runtime_benchmark.csv`. Runtime values vary by machine, operating system and Python version. For a fair report, run the benchmark at least three times and compare average values.

## Suggested evidence to capture
1. Main application with parcel and delivery-point tables.
2. Packing plan showing selected parcels and remaining capacity.
3. Delivery route visualization and route sequence.
4. Dijkstra shortest-path table.
5. Performance benchmark table and runtime chart.
6. Terminal showing successful `streamlit run app.py`.

## Limitations and future improvements
This is a simulation using Euclidean distances, not a live road network. Nearest-neighbour + 2-opt is a heuristic and not guaranteed globally optimal. Future versions can use real road-network distances, time windows, multiple vehicles, parcel volume, vehicle dimensions, and a database.
