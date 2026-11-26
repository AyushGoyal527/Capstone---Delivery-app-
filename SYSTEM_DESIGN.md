# System Design

```mermaid
flowchart TD
    A[Parcel data + delivery points] --> B[Validate input]
    B --> C[Sort by deadline, priority, value density]
    C --> D[0/1 Knapsack Dynamic Programming]
    D --> E[Selected parcels and destinations]
    E --> F[Build weighted delivery graph]
    F --> G[Dijkstra shortest paths from Depot]
    G --> H[Nearest-neighbour TSP approximation]
    H --> I[2-opt route improvement]
    I --> J[Delivery route + route distance]
    C --> K[Runtime measurement]
    D --> K
    F --> K
    G --> K
    H --> K
    K --> L[Benchmark table and chart]
```
