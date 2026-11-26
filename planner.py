"""Core algorithms for the Intelligent Courier Planning System."""
from __future__ import annotations
import heapq
import math
import random
import time
from typing import Dict, List, Tuple

def sample_data():
    return {
        "parcels": [
            {"parcel_id":"P-101","destination":"North Hub","weight_kg":4.0,"priority":5,"value":90,"deadline_hr":2.0},
            {"parcel_id":"P-102","destination":"East Market","weight_kg":6.0,"priority":4,"value":70,"deadline_hr":4.0},
            {"parcel_id":"P-103","destination":"West Park","weight_kg":3.0,"priority":3,"value":55,"deadline_hr":3.0},
            {"parcel_id":"P-104","destination":"South Gate","weight_kg":8.0,"priority":5,"value":120,"deadline_hr":1.5},
            {"parcel_id":"P-105","destination":"Lake View","weight_kg":2.0,"priority":2,"value":25,"deadline_hr":6.0},
            {"parcel_id":"P-106","destination":"Tech Square","weight_kg":5.0,"priority":4,"value":85,"deadline_hr":2.5},
            {"parcel_id":"P-107","destination":"Old Town","weight_kg":7.0,"priority":3,"value":65,"deadline_hr":5.0},
        ],
        "points": [
            {"name":"Depot","x":0,"y":0},
            {"name":"North Hub","x":2,"y":8},
            {"name":"East Market","x":8,"y":5},
            {"name":"West Park","x":-5,"y":4},
            {"name":"South Gate","x":1,"y":-6},
            {"name":"Lake View","x":-3,"y":-5},
            {"name":"Tech Square","x":6,"y":-1},
            {"name":"Old Town","x":-7,"y":-2},
        ]
    }

def validate_data(parcels, points):
    if not parcels: raise ValueError("Add at least one parcel.")
    if not points: raise ValueError("Add delivery points including Depot.")
    names = [str(p["name"]) for p in points]
    if len(names) != len(set(names)): raise ValueError("Delivery point names must be unique.")
    if "Depot" not in names: raise ValueError('A point named "Depot" is required.')
    valid = set(names)
    for p in parcels:
        if str(p["destination"]) not in valid: raise ValueError(f'Unknown destination: {p["destination"]}')
        if float(p["weight_kg"]) <= 0: raise ValueError("Parcel weights must be positive.")
        if int(p["priority"]) < 1 or int(p["priority"]) > 5: raise ValueError("Priority must be between 1 and 5.")
        if float(p["deadline_hr"]) < 0: raise ValueError("Deadline must be non-negative.")
    return names

def sort_parcels(parcels):
    """Sort urgent/high-priority parcels first; stable tie-break by value density."""
    return sorted(parcels, key=lambda p: (
        float(p["deadline_hr"]), -int(p["priority"]),
        -(float(p["value"])/float(p["weight_kg"]))
    ))

def knapsack_dp(parcels, capacity_kg):
    """0/1 knapsack DP. Weights are represented in 0.1 kg units."""
    cap = int(round(float(capacity_kg)*10))
    weights = [int(round(float(p["weight_kg"])*10)) for p in parcels]
    values = [float(p["value"]) + int(p["priority"])*10 for p in parcels]
    n = len(parcels)
    dp = [[0.0]*(cap+1) for _ in range(n+1)]
    keep = [[False]*(cap+1) for _ in range(n+1)]
    for i in range(1,n+1):
        wi, vi = weights[i-1], values[i-1]
        for c in range(cap+1):
            dp[i][c] = dp[i-1][c]
            if wi <= c and dp[i-1][c-wi]+vi > dp[i][c]:
                dp[i][c] = dp[i-1][c-wi]+vi
                keep[i][c] = True
    chosen, c = [], cap
    for i in range(n,0,-1):
        if keep[i][c]:
            chosen.append(parcels[i-1])
            c -= weights[i-1]
    chosen.reverse()
    return chosen, dp, sum(float(p["weight_kg"]) for p in chosen)

def build_graph(points):
    """Create an undirected weighted adjacency list from coordinate points."""
    coords = {str(p["name"]):(float(p["x"]),float(p["y"])) for p in points}
    graph = {name:{} for name in coords}
    names = list(coords)
    for i,a in enumerate(names):
        for b in names[i+1:]:
            d = math.dist(coords[a],coords[b])
            graph[a][b] = d
            graph[b][a] = d
    return graph, coords

def dijkstra(graph, start):
    distances = {v:float("inf") for v in graph}
    previous = {v:None for v in graph}
    distances[start]=0.0
    pq=[(0.0,start)]
    while pq:
        dist,u=heapq.heappop(pq)
        if dist != distances[u]: continue
        for v,w in graph[u].items():
            candidate=dist+w
            if candidate < distances[v]:
                distances[v]=candidate
                previous[v]=u
                heapq.heappush(pq,(candidate,v))
    return distances, previous

def reconstruct_path(previous, target):
    path=[]
    cur=target
    while cur is not None:
        path.append(cur)
        cur=previous[cur]
    return list(reversed(path))

def route_length(route, graph):
    return sum(graph[a][b] for a,b in zip(route,route[1:]))

def nearest_neighbour_tsp(graph, start="Depot"):
    """Construct a round trip using nearest-neighbour; O(V^2)."""
    route=[start]
    remaining=set(graph)-{start}
    while remaining:
        nxt=min(remaining,key=lambda node:graph[route[-1]][node])
        route.append(nxt)
        remaining.remove(nxt)
    if len(route)>1: route.append(start)
    return route

def two_opt(route, graph):
    """Simple 2-opt improvement of a closed tour."""
    if len(route)<4: return route[:]
    best=route[:]
    improved=True
    while improved:
        improved=False
        for i in range(1,len(best)-2):
            for j in range(i+1,len(best)-1):
                old=graph[best[i-1]][best[i]]+graph[best[j]][best[j+1]]
                new=graph[best[i-1]][best[j]]+graph[best[i]][best[j+1]]
                if new+1e-10<old:
                    best[i:j+1]=reversed(best[i:j+1])
                    improved=True
    return best

def benchmark_algorithms(max_n=120):
    """Measure representative algorithm components on deterministic synthetic data."""
    rng=random.Random(42)
    rows=[]
    for n in [10,25,50,100]:
        if n>max_n: continue
        parcels=[{"parcel_id":f"X{i}","destination":"D","weight_kg":round(rng.uniform(.5,5),1),
                  "priority":rng.randint(1,5),"value":rng.randint(10,100),
                  "deadline_hr":rng.uniform(.5,12)} for i in range(n)]
        t=time.perf_counter(); sort_parcels(parcels); sort_ms=(time.perf_counter()-t)*1000
        # Keep capacity bounded to make the DP benchmark practical.
        t=time.perf_counter(); knapsack_dp(parcels,25); dp_ms=(time.perf_counter()-t)*1000
        points=[{"name":"Depot","x":0,"y":0}]
        points += [{"name":f"N{i}","x":rng.uniform(-50,50),"y":rng.uniform(-50,50)} for i in range(min(n,100))]
        t=time.perf_counter(); graph,_=build_graph(points); graph_ms=(time.perf_counter()-t)*1000
        t=time.perf_counter(); dijkstra(graph,"Depot"); dij_ms=(time.perf_counter()-t)*1000
        t=time.perf_counter(); tour=nearest_neighbour_tsp(graph); route_ms=(time.perf_counter()-t)*1000
        rows.append({"input_size":n,"sorting_ms":sort_ms,"knapsack_dp_ms":dp_ms,
                     "graph_build_ms":graph_ms,"dijkstra_ms":dij_ms,"nearest_neighbour_ms":route_ms,
                     "route_distance":route_length(tour,graph)})
    return rows

def create_plan(parcels, points, capacity_kg, max_stops=None):
    validate_data(parcels,points)
    timings={}
    t=time.perf_counter(); sorted_parcels=sort_parcels(parcels); timings["Sorting"]=(time.perf_counter()-t)*1000
    t=time.perf_counter(); selected,dp,total_weight=knapsack_dp(sorted_parcels,capacity_kg); timings["Knapsack DP"]=(time.perf_counter()-t)*1000
    if not selected: raise ValueError("No parcel fits within the vehicle capacity.")
    t=time.perf_counter(); graph,coords=build_graph(points); timings["Graph construction"]=(time.perf_counter()-t)*1000
    t=time.perf_counter(); distances,previous=dijkstra(graph,"Depot"); timings["Dijkstra"]=(time.perf_counter()-t)*1000
    destinations=list(dict.fromkeys(p["destination"] for p in selected if p["destination"]!="Depot"))
    if max_stops is not None:
        destinations=destinations[:int(max_stops)]
    # Route only locations that have selected parcels.
    route_graph={u:{v:w for v,w in graph[u].items() if v in set(["Depot"]+destinations)}
                 for u in ["Depot"]+destinations}
    t=time.perf_counter()
    route=nearest_neighbour_tsp(route_graph,"Depot")
    route=two_opt(route,route_graph)
    timings["Route approximation"]=(time.perf_counter()-t)*1000
    distance=route_length(route,route_graph)
    dp_rows=[]
    # Compact evidence: final capacity row, in 0.1 kg units.
    for i,p in enumerate(sorted_parcels,1):
        dp_rows.append({"parcel_id":p["parcel_id"],"deadline_hr":p["deadline_hr"],
                        "priority":p["priority"],"weight_kg":p["weight_kg"],
                        "value":p["value"],"selected":p in selected})
    paths={d:reconstruct_path(previous,d) for d in graph}
    return {"sorted_parcels":sorted_parcels,"selected":selected,"total_weight":total_weight,
            "remaining_capacity":float(capacity_kg)-total_weight,"route":route,
            "route_distance":distance,"coordinates":coords,"graph":graph,
            "shortest_distances":distances,"shortest_paths":paths,
            "dp_evidence":dp_rows,"timings":timings}
