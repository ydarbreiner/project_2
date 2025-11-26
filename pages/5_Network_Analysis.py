from __future__ import annotations

import networkx as nx
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from lib.data_utils import chart_palette

NODES = [
    "Alice",
    "Bob",
    "Charlie",
    "Diana",
    "Eve",
    "Frank",
    "Grace",
    "Hannah",
    "Ian",
    "Jack",
]

EDGES = [
    ("Alice", "Bob"),
    ("Alice", "Charlie"),
    ("Bob", "Charlie"),
    ("Charlie", "Diana"),
    ("Diana", "Eve"),
    ("Bob", "Diana"),
    ("Frank", "Eve"),
    ("Eve", "Ian"),
    ("Diana", "Ian"),
    ("Ian", "Grace"),
    ("Grace", "Hannah"),
    ("Hannah", "Jack"),
    ("Grace", "Jack"),
    ("Charlie", "Frank"),
    ("Alice", "Eve"),
    ("Bob", "Jack"),
]


def build_graph() -> nx.Graph:
    graph = nx.Graph()
    graph.add_nodes_from(NODES)
    graph.add_edges_from(EDGES)
    return graph


def compute_network_metrics(graph: nx.Graph):
    degree_counts = dict(graph.degree())
    betweenness = nx.betweenness_centrality(graph, normalized=True)
    closeness = nx.closeness_centrality(graph)
    communities = sorted(
        nx.community.greedy_modularity_communities(graph),
        key=lambda c: (-len(c), sorted(c)[0]),
    )
    community_labels = {}
    community_rows = []
    for idx, community in enumerate(communities):
        label = f"Group {chr(65 + idx)}"
        for member in community:
            community_labels[member] = label
        community_rows.append(
            {
                "Community": label,
                "Size": len(community),
                "Members": ", ".join(sorted(community)),
            }
        )
    influencer = max(betweenness, key=betweenness.get)
    metrics_df = pd.DataFrame(
        {
            "Person": NODES,
            "Degree": [degree_counts[name] for name in NODES],
            "Betweenness": [betweenness[name] for name in NODES],
            "Closeness": [closeness[name] for name in NODES],
            "Community": [community_labels.get(name, "Unassigned") for name in NODES],
        }
    ).sort_values(by=["Degree", "Betweenness"], ascending=False)
    return {
        "degree": degree_counts,
        "betweenness": betweenness,
        "closeness": closeness,
        "communities": communities,
        "community_labels": community_labels,
        "community_table": pd.DataFrame(community_rows),
        "influencer": influencer,
        "metrics_df": metrics_df,
    }


def network_figure(graph: nx.Graph, metrics) -> go.Figure:
    pos = nx.spring_layout(graph, seed=8)
    palette = list(chart_palette())
    metrics_df = metrics["metrics_df"].set_index("Person")

    edge_x, edge_y = [], []
    for source, target in graph.edges():
        edge_x += [pos[source][0], pos[target][0], None]
        edge_y += [pos[source][1], pos[target][1], None]
    edge_trace = go.Scatter(
        x=edge_x,
        y=edge_y,
        mode="lines",
        line=dict(color="#B0BEC5", width=1.5),
        hoverinfo="none",
        showlegend=False,
    )

    traces = [edge_trace]
    influencer = metrics["influencer"]
    for idx, community in enumerate(metrics["communities"]):
        members = sorted([name for name in community if name != influencer])
        if not members:
            continue
        color = palette[idx % len(palette)]
        custom = metrics_df.loc[members][["Degree", "Betweenness", "Closeness", "Community"]].to_numpy()
        traces.append(
            go.Scatter(
                x=[pos[name][0] for name in members],
                y=[pos[name][1] for name in members],
                mode="markers+text",
                text=members,
                textposition="top center",
                marker=dict(color=color, size=14, line=dict(color="#263238", width=1)),
                customdata=custom,
                hovertemplate=(
                    "<b>%{text}</b><br>"
                    "Community %{customdata[3]}<br>"
                    "Degree %{customdata[0]}<br>"
                    "Betweenness %{customdata[1]:.3f}<br>"
                    "Closeness %{customdata[2]:.3f}<extra></extra>"
                ),
                name=f"Community {chr(65 + idx)}",
            )
        )

    traces.append(
        go.Scatter(
            x=[pos[influencer][0]],
            y=[pos[influencer][1]],
            mode="markers+text",
            text=[f"{influencer} (influencer)"],
            textposition="bottom center",
            marker=dict(
                color="#FF7043",
                size=20,
                symbol="star",
                line=dict(color="#263238", width=2),
            ),
            hovertemplate="<b>%{text}</b><br>Highest betweenness (information broker)<extra></extra>",
            name="Most influential",
        )
    )

    fig = go.Figure(traces)
    fig.update_layout(
        height=640,
        showlegend=True,
        margin=dict(l=0, r=0, t=20, b=0),
        xaxis=dict(showgrid=False, zeroline=False, visible=False),
        yaxis=dict(showgrid=False, zeroline=False, visible=False),
        plot_bgcolor="white",
        legend_title="Communities",
    )
    return fig


def insights(metrics) -> str:
    top_degree = metrics["metrics_df"]["Degree"].max()
    top_degree_people = metrics["metrics_df"].loc[metrics["metrics_df"]["Degree"] == top_degree]["Person"].tolist()
    closeness_leader = metrics["metrics_df"].sort_values(by="Closeness", ascending=False).iloc[0]
    community_summary = "; ".join(
        f"{row.Community}: {row.Members}" for row in metrics["community_table"].itertuples()
    )
    bullet_points = [
        f"Most connected: {', '.join(top_degree_people)} with degree {top_degree}.",
        f"Betweenness (information flow) peaks at {metrics['influencer']} ({metrics['betweenness'][metrics['influencer']]:.3f}), making them the best bridge between groups.",
        f"Closest to everyone: {closeness_leader['Person']} ({closeness_leader['Closeness']:.3f} closeness), so news reaches them with few hops.",
        f"Communities reflect three clusters ({community_summary}).",
    ]
    return "\n".join(f"- {point}" for point in bullet_points)


def main():
    st.title("Friendship Network: Visualization & Analysis")
    st.caption("Lab 6.1 • Undirected friendship network for a 10-person college class (16 connections).")

    graph = build_graph()
    metrics = compute_network_metrics(graph)
    top_degree = metrics["metrics_df"]["Degree"].max()
    top_degree_people = metrics["metrics_df"].loc[metrics["metrics_df"]["Degree"] == top_degree]["Person"].tolist()
    closeness_leader = metrics["metrics_df"].sort_values(by="Closeness", ascending=False).iloc[0]

    col1, col2, col3 = st.columns(3)
    col1.metric("Most connected (degree)", ", ".join(top_degree_people), f"{top_degree} friends")
    col2.metric("Most influential (betweenness)", metrics["influencer"], f"{metrics['betweenness'][metrics['influencer']]:.3f}")
    col3.metric("Fastest to reach others (closeness)", closeness_leader["Person"], f"{closeness_leader['Closeness']:.3f}")

    st.markdown("**Network visualization**")
    st.plotly_chart(network_figure(graph, metrics), use_container_width=True)

    st.markdown("**Key findings**")
    st.markdown(insights(metrics))

    st.markdown("**Centrality metrics**")
    st.dataframe(
        metrics["metrics_df"].reset_index(drop=True),
        hide_index=True,
        column_config={
            "Degree": st.column_config.NumberColumn(format="%d"),
            "Betweenness": st.column_config.NumberColumn(format="%.3f"),
            "Closeness": st.column_config.NumberColumn(format="%.3f"),
        },
        use_container_width=True,
    )

    st.markdown("**Communities (greedy modularity)**")
    st.dataframe(metrics["community_table"], hide_index=True, use_container_width=True)

    st.markdown(
        """
        _Methods:_ built an undirected NetworkX graph from the provided friendships, calculated degree/betweenness/closeness
        centralities, detected communities via greedy modularity, and used Plotly for the visualization. The star node marks
        the most influential information broker (highest betweenness).
        """
    )


if __name__ == "__main__":
    main()
