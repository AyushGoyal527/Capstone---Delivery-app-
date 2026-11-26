import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from planner import sample_data, create_plan, benchmark_algorithms

st.set_page_config(page_title="Intelligent Courier Planner",page_icon="📦",layout="wide")
st.title("📦 Intelligent Courier Planning System")
st.write("Integrated algorithm prototype: parcel prioritization, capacity optimization, shortest paths, route approximation and runtime analysis.")

defaults=sample_data()
if "parcels_data" not in st.session_state: st.session_state.parcels_data=pd.DataFrame(defaults["parcels"])
if "points_data" not in st.session_state: st.session_state.points_data=pd.DataFrame(defaults["points"])

with st.sidebar:
    st.header("Vehicle settings")
    capacity=st.number_input("Vehicle capacity (kg)",1.0,500.0,25.0,1.0)
    max_stops=st.number_input("Maximum delivery stops",1,50,20,1)
    st.caption("Parcel deadlines are measured in hours from dispatch.")
    st.markdown("---")
    st.caption("Coordinates are illustrative Euclidean map units, not real GPS distances.")

tab1,tab2,tab3=st.tabs(["Planning system","Performance testing","Project guide"])
with tab1:
    col1,col2=st.columns(2)
    with col1:
        st.subheader("Parcel dataset")
        parcels=st.data_editor(st.session_state.parcels_data,num_rows="dynamic",use_container_width=True,key="parcel_editor")
    with col2:
        st.subheader("Delivery points")
        points=st.data_editor(st.session_state.points_data,num_rows="dynamic",use_container_width=True,key="point_editor")
    if st.button("Generate delivery and packing plan",type="primary",use_container_width=True):
        try:
            st.session_state.plan=create_plan(parcels.to_dict("records"),points.to_dict("records"),capacity,int(max_stops))
        except Exception as e: st.error(str(e))
    if "plan" in st.session_state:
        r=st.session_state.plan
        st.divider(); st.subheader("Final plan")
        a,b,c,d=st.columns(4)
        a.metric("Selected parcels",len(r["selected"]))
        b.metric("Packed load",f'{r["total_weight"]:.1f} kg')
        c.metric("Remaining capacity",f'{r["remaining_capacity"]:.1f} kg')
        d.metric("Route length",f'{r["route_distance"]:.2f} units')
        left,right=st.columns(2)
        with left:
            st.markdown("**Priority-sorted parcels**")
            st.dataframe(pd.DataFrame(r["dp_evidence"]),use_container_width=True)
            st.markdown("**Selected packing plan**")
            st.dataframe(pd.DataFrame(r["selected"]),use_container_width=True)
        with right:
            st.markdown("**Delivery route sequence**")
            st.write(" → ".join(r["route"]))
            fig,ax=plt.subplots()
            seq=r["route"]; coords=r["coordinates"]
            ax.plot([coords[n][0] for n in seq],[coords[n][1] for n in seq],marker="o")
            for name,(x,y) in coords.items():
                if name in seq: ax.annotate(name,(x,y),xytext=(5,5),textcoords="offset points")
            ax.set_title("Approximate delivery tour"); ax.set_xlabel("X"); ax.set_ylabel("Y"); ax.grid(alpha=.3)
            st.pyplot(fig,use_container_width=True)
        st.markdown("**Dijkstra shortest paths from Depot**")
        path_rows=[{"Destination":n,"Distance":round(dist,3),"Path":" → ".join(r["shortest_paths"][n])}
                   for n,dist in r["shortest_distances"].items()]
        st.dataframe(pd.DataFrame(path_rows),use_container_width=True)
        st.markdown("**Runtime for this run**")
        st.dataframe(pd.DataFrame([{"Component":k,"Runtime (ms)":round(v,4)} for k,v in r["timings"].items()]),use_container_width=True)
        st.download_button("Download selected parcels CSV",pd.DataFrame(r["selected"]).to_csv(index=False),"packing_plan.csv","text/csv")
        st.download_button("Download route and metrics CSV",pd.DataFrame([{"stop":i,"location":n} for i,n in enumerate(r["route"])]).to_csv(index=False),"delivery_route.csv","text/csv")

with tab2:
    st.subheader("Runtime performance benchmark")
    st.write("The benchmark generates deterministic synthetic inputs and measures algorithm execution time. Results depend on your computer.")
    if st.button("Run benchmark",type="primary"):
        st.session_state.benchmark=benchmark_algorithms()
    if "benchmark" in st.session_state:
        df=pd.DataFrame(st.session_state.benchmark)
        st.dataframe(df,use_container_width=True)
        runtime_cols=["sorting_ms","knapsack_dp_ms","graph_build_ms","dijkstra_ms","nearest_neighbour_ms"]
        chart=df.set_index("input_size")[runtime_cols]
        st.line_chart(chart)
        st.download_button("Download benchmark CSV",df.to_csv(index=False),"runtime_benchmark.csv","text/csv")
        st.caption("Do not compare tiny millisecond values as universal performance claims; repeat runs and report your machine and Python version.")

with tab3:
    st.subheader("Project phases and algorithm mapping")
    st.markdown("""
    | Phase | Implementation evidence |
    |---|---|
    | 1. Design | Parcel schema, coordinate graph, system workflow in README |
    | 2. Packing | Deadline/priority sorting and 0/1 knapsack DP |
    | 3. Routing | Weighted graph, Dijkstra paths, nearest-neighbour TSP |
    | 4. Performance | Runtime benchmark table and chart |
    | 5. Demonstration | This UI, CSV exports, screenshots and report template |

    **Limitations:** This is a classroom simulation. The graph uses straight-line coordinate distances; real road routing would require a road-network dataset or mapping API. Nearest-neighbour is an approximation and does not guarantee the globally optimal TSP tour.
    """)
