# Intelligent Courier Planning System
## Project Report

**Course project:** Integrated Algorithms Application  
**Language:** Python  
**Interface:** Streamlit

## Abstract
This project simulates an intelligent courier planning system. It integrates sorting, dynamic programming, graph processing, shortest-path computation and approximation techniques. The application prioritizes parcels by delivery deadline and priority, selects a feasible set of parcels under a vehicle weight limit, computes shortest paths from a depot, and creates an approximate delivery tour. It also benchmarks the runtime of its major algorithmic components.

## Problem statement
A courier has a limited vehicle capacity and multiple parcels to deliver at different locations. Each parcel has a weight, value, priority and delivery deadline. The objective is to select a valuable and urgent subset of parcels without exceeding vehicle capacity and to plan a short route that visits the selected delivery locations.

## Objectives
- Prioritize parcels using deadline and priority.
- Select parcels using 0/1 Knapsack dynamic programming.
- Represent delivery locations as a weighted graph.
- Calculate shortest paths from the depot using Dijkstra.
- Approximate a short round-trip delivery route.
- Measure and compare algorithm runtimes.

## Data structures
A parcel stores ID, destination, weight, priority, value and deadline. A delivery point stores a name and two-dimensional coordinates. The graph is an adjacency list with Euclidean edge weights.

## Methodology
The application first sorts parcels by earliest deadline, then higher priority, then higher value per kilogram. The sorted list is passed to a 0/1 Knapsack dynamic programming routine. The DP objective score is value + 10 × priority, and weights are converted into 0.1 kg integer units. The selected destinations form a weighted graph. Dijkstra computes shortest paths from the depot. The route planner uses nearest-neighbour to create a closed tour and 2-opt to improve it. Finally, `time.perf_counter()` records component runtimes.

## Algorithm complexity
| Component | Complexity |
|---|---|
| Sorting | O(n log n) |
| 0/1 Knapsack DP | O(nC) time and O(nC) space |
| Complete graph construction | O(V²) |
| Dijkstra with heap | O((V+E) log V) |
| Nearest-neighbour route | O(V²) |
| 2-opt | O(V²) per pass |

Here, n is the number of parcels, C is the capacity in 0.1 kg units, V is the number of delivery points and E is the number of graph edges.

## Testing plan
Test at least three cases:
1. Small input: sample data with seven parcels.
2. Capacity constraint: reduce vehicle capacity and verify the packed weight does not exceed it.
3. Larger input: use the benchmark tab to generate synthetic inputs and compare runtime values.

## Results and evidence
Insert your own screenshots after running the application:
- Figure 1: Main application and input datasets.
- Figure 2: Selected parcel packing plan.
- Figure 3: Delivery route and route length.
- Figure 4: Dijkstra shortest-path output.
- Figure 5: Runtime benchmark chart.

Do not invent benchmark values. Export the benchmark CSV from the running application and insert the actual chart or measurements from your computer.

## Conclusion
The prototype demonstrates how sorting, dynamic programming, graph algorithms and approximation can be integrated into a single courier-planning workflow. Knapsack provides a capacity-feasible parcel selection, Dijkstra provides shortest paths in the modeled graph, and nearest-neighbour with 2-opt creates a practical approximate tour. Runtime measurement makes it possible to compare the cost of the main algorithmic stages.

## Limitations
The current prototype uses Euclidean distances between illustrative coordinates rather than real road distances. The approximate route is not guaranteed to be globally optimal. The packing objective uses a combined value and priority score; real deployments should consider volume, deadlines as hard time windows, vehicle dimensions, traffic and multiple vehicles.
