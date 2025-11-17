from __future__ import annotations

import plotly.express as px
import streamlit as st

from lib.data_utils import (
    chart_palette,
    dataset_metadata,
    filter_meteorites,
    kpi_block,
    load_meteorite_data,
)


def sidebar_filters(df):
    st.sidebar.header("Filters")
    min_year = int(df["year"].min())
    max_year = int(df["year"].max())
    if min_year == max_year:
        years = (min_year, max_year)
        st.sidebar.info(f"Only year {min_year} is available in the loaded dataset.")
    else:
        default_start = max(min_year, 1800)
        years = st.sidebar.slider(
            "Discovery year range",
            min_value=min_year,
            max_value=max_year,
            value=(default_start, max_year),
        )
    fall_types = sorted(df["fall_type"].dropna().unique().tolist())
    selected_fall = st.sidebar.multiselect(
        "Fell vs. Found",
        options=fall_types,
        default=fall_types,
    )
    class_counts = df["recclass_group"].value_counts()
    class_options = class_counts.index.sort_values().tolist()
    default_classes = class_counts.head(10).index.tolist()
    selected_class = st.sidebar.multiselect(
        "Classification families",
        options=class_options,
        default=default_classes,
    )
    mass_min = float(df["mass_kg"].min(skipna=True))
    mass_max = float(df["mass_kg"].max(skipna=True))
    slider_max = float(round(mass_max, 2))
    mass_range = st.sidebar.slider(
        "Mass range (kg)",
        min_value=0.0,
        max_value=slider_max,
        value=(0.0, slider_max),
    )
    return years, selected_fall, selected_class, mass_range


def render_kpis(filtered_df):
    metrics = kpi_block(filtered_df)
    cols = st.columns(len(metrics))
    for col, (label, value) in zip(cols, metrics.items()):
        if "Mass" in label:
            col.metric(label, f"{value:,.2f}")
        elif "%" in label:
            col.metric(label, f"{value:,.1f}%")
        else:
            col.metric(label, f"{int(value):,}")


def timeline_chart(filtered):
    yearly = (
        filtered.groupby(["year", "fall_type"])
        .size()
        .reset_index(name="count")
        .sort_values("year")
    )
    fig = px.area(
        yearly,
        x="year",
        y="count",
        color="fall_type",
        labels={"count": "Meteorites recorded", "year": "Year", "fall_type": "Type"},
        color_discrete_sequence=list(chart_palette()),
    )
    return fig


def class_chart(filtered):
    class_df = (
        filtered.groupby("recclass_group")
        .size()
        .reset_index(name="count")
        .sort_values("count", ascending=False)
        .head(10)
    )
    fig = px.bar(
        class_df,
        x="recclass_group",
        y="count",
        labels={"recclass_group": "Class family", "count": "Meteorites"},
        color="recclass_group",
        color_discrete_sequence=list(chart_palette()),
    )
    fig.update_layout(xaxis_tickangle=-45)
    return fig


def map_chart(filtered):
    geo_df = filtered.dropna(subset=["reclat", "reclong", "mass_kg"])
    geo_df = geo_df[geo_df["mass_kg"] > 0]
    geo_df = (
        geo_df.assign(
            lat_bin=(geo_df["reclat"] / 5).round() * 5,
            lon_bin=(geo_df["reclong"] / 5).round() * 5,
        )
        .groupby(["lat_bin", "lon_bin", "fall_type"], as_index=False)
        .agg(
            meteorites=("name", "count"),
            median_mass=("mass_kg", "median"),
            fell_pct=("fall_type", lambda x: (x == "Fell").mean() * 100),
        )
    )
    geo_df["region_label"] = (
        geo_df["lat_bin"].astype(int).astype(str)
        + "°, "
        + geo_df["lon_bin"].astype(int).astype(str)
        + "°"
    )
    fig = px.scatter_geo(
        geo_df,
        lat="lat_bin",
        lon="lon_bin",
        color="fall_type",
        hover_name="fall_type",
        hover_data={
            "meteorites": True,
            "median_mass": ":.1f",
            "fell_pct": ":.1f",
            "region_label": True,
            "lat_bin": False,
            "lon_bin": False,
        },
        size="meteorites",
        size_max=25,
        labels={
            "lat_bin": "Latitude",
            "lon_bin": "Longitude",
            "fall_type": "Type",
            "meteorites": "Meteorites",
        },
        color_discrete_sequence=list(chart_palette()),
    )
    fig.update_layout(
        geo=dict(
            showland=True,
            showcountries=True,
            landcolor="#F5F5F2",
            projection_type="natural earth",
        ),
        height=600,
        margin=dict(l=0, r=0, t=0, b=0),
    )
    top_bins = (
        geo_df.groupby("region_label")
        .agg(
            meteorites=("meteorites", "sum"),
            median_mass=("median_mass", "median"),
            fell_share=("fell_pct", "mean"),
        )
        .sort_values("meteorites", ascending=False)
        .head(5)
        .reset_index()
    )
    top_bins["median_mass"] = top_bins["median_mass"].round(1)
    top_bins["fell_share"] = top_bins["fell_share"].round(1)
    top_bins.rename(
        columns={
            "region_label": "5° cell (lat, lon)",
            "meteorites": "Meteorites",
            "median_mass": "Median mass (kg)",
            "fell_share": "% Fell",
        },
        inplace=True,
    )
    return fig, top_bins


def mass_scatter(filtered):
    scatter_df = filtered[filtered["mass_kg"] > 0]
    fig = px.scatter(
        scatter_df,
        x="reclat",
        y="mass_kg",
        color="fall_type",
        labels={"reclat": "Latitude", "mass_kg": "Mass (kg)", "fall_type": "Type"},
        size="mass_kg",
        hover_data=["name", "year", "recclass"],
        color_discrete_sequence=list(chart_palette()),
    )
    fig.update_layout(yaxis_type="log")
    return fig


def narrative(filtered):
    if filtered.empty:
        st.info("Adjust filters to surface data.")
        return
    fell_share = (filtered["fall_type"] == "Fell").mean() * 100
    median_mass = filtered["mass_kg"].median()
    heaviest = filtered.loc[filtered["mass_kg"].idxmax()]
    decade_totals = filtered.groupby("decade").size().sort_values(ascending=False)
    top_decade = decade_totals.index[0]
    top_decade_count = decade_totals.iloc[0]
    class_totals = filtered.groupby("recclass_group").size().sort_values(ascending=False)
    top_class = class_totals.index[0]
    top_class_count = class_totals.iloc[0]
    st.markdown("**Insights & Notes**")
    st.markdown(
        "\n".join(
            [
                f"- Selection contains {len(filtered):,} meteorites across {filtered['recclass_group'].nunique()} class families.",
                f"- Witnessed falls make up {fell_share:.1f}% of this slice, hinting at observation coverage rather than true fall frequency.",
                f"- Median mass is {median_mass:,.2f} kg, but the heaviest filtered object ({heaviest['name']}) weighs {heaviest['mass_kg']:,.1f} kg.",
                f"- The {int(top_decade)}s contribute {top_decade_count:,} meteorites, the busiest decade under current filters.",
                f"- {top_class} dominates the mix with {top_class_count:,} cataloged pieces—consider targeting rarer classes next.",
                "- Latitude scatter shows most finds in the Northern Hemisphere; ensure funding reaches under-sampled Southern deserts.",
                "- Coordinates reflect discovery location, not necessarily where fragments finally reside—collections skew toward museums.",
                "- Dataset ends with the most recent Meteoritical Society upload; add future releases to capture new falls rapidly.",
            ]
        )
    )
    st.download_button(
        label="Download dashboard slice (CSV)",
        data=filtered.to_csv(index=False),
        file_name="meteorite_dashboard_filtered.csv",
        mime="text/csv",
    )


def main():
    st.title("Meteorite Monitoring Dashboard")
    with st.expander("Dataset refresh instructions", expanded=False):
        st.markdown(
            """
            1. Download the latest **Meteorite Landings** CSV from Kaggle or The Meteoritical Society.
            2. Keep the file name `Meteorite_Landings.csv` and place it inside the root `data/` folder.
            3. Rerun the Streamlit app. Cached data reloads automatically after file changes.
            """
        )
        st.caption(
            "Need to tweak preprocessing? Update `lib/data_utils.py` so the derived columns stay in sync."
        )
    st.info(
        "Ethics note: Coordinates reflect reported discoveries and may overrepresent colonial-era expeditions. "
        "Use the dashboard for descriptive insights, not definitive coverage of every meteorite event."
    )
    df, path = load_meteorite_data()
    years, fall_types, recclasses, mass_range = sidebar_filters(df)
    filtered = filter_meteorites(df, years, fall_types, recclasses, mass_range)
    if filtered.empty:
        st.warning("No meteorites satisfy the chosen filters. Broaden the range to continue.", icon="⚠️")
        return
    meta = dataset_metadata(path, df)
    st.caption(f"Source: Meteoritical Society · Last refreshed {meta['last_refreshed']} · File `{meta['file_name']}`")

    render_kpis(filtered)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Timeline of discoveries**")
        st.plotly_chart(timeline_chart(filtered), width="stretch")
    with col2:
        st.markdown("**Top class families**")
        st.plotly_chart(class_chart(filtered), width="stretch")

    st.markdown("**Global distribution**")
    fig, top_bins = map_chart(filtered)
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Top grid cells by meteorite count")
    st.dataframe(top_bins, hide_index=True, use_container_width=True)

    st.markdown("**Latitude vs. mass**")
    st.plotly_chart(mass_scatter(filtered), width="stretch")

    narrative(filtered)


if __name__ == "__main__":
    main()
