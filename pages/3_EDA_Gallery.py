from __future__ import annotations

import altair as alt
import pandas as pd
import plotly.express as px
import streamlit as st

from lib.data_utils import DATA_SOURCE_URL, chart_palette, load_meteorite_data


def markdown_list(items):
    st.markdown("\n".join(f"- {item}" for item in items))


def chart_header(title: str, question: str):
    st.subheader(title)
    st.caption(f"Question: {question}")


def render_decade_trend(df: pd.DataFrame):
    question = "When do we observe surges in documented meteorite finds?"
    chart_header("Discoveries by decade and fall type", question)
    decade_counts = (
        df.groupby(["decade", "fall_type"])
        .size()
        .reset_index(name="count")
        .sort_values("decade")
    )
    chart = (
        alt.Chart(decade_counts)
        .mark_line(point=True)
        .encode(
            x=alt.X("decade:Q", axis=alt.Axis(title="Decade")),
            y=alt.Y("count:Q", axis=alt.Axis(title="Meteorites recorded")),
            color=alt.Color("fall_type:N", title="Type"),
            tooltip=["decade", "fall_type", "count"],
        )
        .properties(height=380)
        .interactive()
    )
    st.altair_chart(chart, use_container_width=True)
    peak = decade_counts.loc[decade_counts["count"].idxmax()]
    st.markdown("**How to read this chart**")
    markdown_list(
        [
            "Each line tracks the number of cataloged meteorites per decade.",
            "Orange = fell events (observed falls), blue = found objects discovered later.",
            "Hover to view exact counts for any decade/type intersection.",
        ]
    )
    st.markdown("**Observations**")
    markdown_list(
        [
            f"The {int(peak['decade'])}s exhibit the single largest burst ({int(peak['count'])} cataloged objects), coinciding with modern survey programs.",
            "Found meteorites dominate earlier decades because systematic searches logged previously fallen masses.",
            "Fell events trend upward after 1900 as eyewitness reporting and instrumentation improved.",
        ]
    )


def render_mass_distribution(df: pd.DataFrame):
    question = "How does meteorite mass vary across classification families?"
    chart_header("Mass ranges for dominant classes", question)
    top_classes = df["recclass_group"].value_counts().nlargest(8).index.tolist()
    subset = df[df["recclass_group"].isin(top_classes) & df["mass_kg"].notna() & (df["mass_kg"] > 0)]
    fig = px.box(
        subset,
        x="recclass_group",
        y="mass_kg",
        color="recclass_group",
        color_discrete_sequence=chart_palette(),
        points=False,
        labels={"recclass_group": "Class family", "mass_kg": "Mass (kg)"},
    )
    fig.update_layout(yaxis_type="log")
    st.plotly_chart(fig, width="stretch")
    medians = (
        subset.groupby("recclass_group")["mass_kg"]
        .median()
        .sort_values(ascending=False)
    )
    st.markdown("**How to read this chart**")
    markdown_list(
        [
            "Each box represents the middle 50% of masses (log scale) for a classification family.",
            "Whiskers extend toward extreme heavy or light meteorites.",
            "Hover to see median and quartile values for each family.",
        ]
    )
    st.markdown("**Observations**")
    markdown_list(
        [
            f"{medians.index[0]} meteorites show the heaviest median mass at roughly {medians.iloc[0]:.1f} kg.",
            "Carbonaceous chondrites (C) skew lighter, reflecting their fragile composition.",
            "Log scaling reveals that even \"light\" families span several orders of magnitude, so analysts should always quote ranges.",
        ]
    )


def render_world_map(df: pd.DataFrame):
    question = "Where on Earth are meteorites cataloged?"
    chart_header("Global footprint of meteorite finds", question)
    map_df = df.dropna(subset=["reclat", "reclong", "mass_kg"])
    map_df = map_df[map_df["mass_kg"] > 0]
    map_df = (
        map_df.assign(
            lat_bin=(map_df["reclat"] / 5).round() * 5,
            lon_bin=(map_df["reclong"] / 5).round() * 5,
        )
        .groupby(["lat_bin", "lon_bin", "fall_type"], as_index=False)
        .agg(
            meteorites=("name", "count"),
            median_mass=("mass_kg", "median"),
        )
    )
    fig = px.scatter_geo(
        map_df,
        lat="lat_bin",
        lon="lon_bin",
        color="fall_type",
        hover_name="fall_type",
        hover_data={
            "meteorites": True,
            "median_mass": ":.1f",
            "lat_bin": False,
            "lon_bin": False,
        },
        size="meteorites",
        size_max=25,
        color_discrete_sequence=chart_palette(),
    )
    fig.update_layout(geo=dict(showland=True, showcountries=True))
    st.plotly_chart(fig, width="stretch")
    st.markdown("**How to read this chart**")
    markdown_list(
        [
            "Each bubble summarizes a 5°×5° grid cell; size equals the number of meteorites recorded there.",
            "Blue points are found objects, orange points are witnessed falls.",
            "Hover to see the count and median mass for that grid cell; pan/zoom to inspect dense regions.",
        ]
    )
    st.markdown("**Observations**")
    markdown_list(
        [
            "Desert interiors in North Africa and Australia appear dense with finds because dark meteorites stand out on bright surfaces.",
            "Witnessed falls concentrate near populated corridors in Europe, India, and the United States, reflecting observation bias.",
            "Polar regions remain sparse despite being excellent preservation environments—logistics limit expeditions there.",
        ]
    )


def render_year_mass(df: pd.DataFrame):
    question = "Do heavier meteorites tend to be older discoveries?"
    chart_header("Mass vs. discovery year", question)
    filtered = df[df["mass_kg"].notna() & (df["mass_kg"] > 0)]
    fig = px.scatter(
        filtered,
        x="year",
        y="mass_kg",
        color="fall_type",
        hover_data=["name", "recclass"],
        labels={"year": "Year recorded", "mass_kg": "Mass (kg)"},
        color_discrete_sequence=chart_palette(),
    )
    fig.update_layout(yaxis_type="log")
    st.plotly_chart(fig, width="stretch")
    st.markdown("**How to read this chart**")
    markdown_list(
        [
            "Each point is a meteorite sized by color-coded fall type.",
            "Y-axis uses a log scale so both gram-sized and ton-sized rocks remain visible.",
            "A vertical slice shows masses discovered in the same year.",
        ]
    )
    st.markdown("**Observations**")
    markdown_list(
        [
            "Gigantic masses (>1 ton) mostly date to the 1800s/1900s when iron meteorites were cataloged and left in situ.",
            "Recent decades feature more sub-kilogram finds, reflecting higher survey resolution.",
            "Fell events appear across the timeline, but found meteorites dominate the earliest records.",
        ]
    )


def main():
    st.title("EDA Gallery")
    st.caption("Four complementary perspectives for the Meteorite Landings dataset")
    df, _ = load_meteorite_data()
    min_year = int(df["year"].min())
    max_year = int(df["year"].max())
    st.subheader("Slice the data")
    col1, col2 = st.columns([2, 1])
    with col1:
        years = st.slider(
            "Year range",
            min_value=min_year,
            max_value=max_year,
            value=(max(min_year, 1800), max_year),
        )
    with col2:
        fall_options = sorted(df["fall_type"].unique())
        selected_fall = st.multiselect(
            "Fall types",
            options=fall_options,
            default=fall_options,
        )
    hemi_options = sorted(df["hemisphere"].unique())
    selected_hemi = st.multiselect(
        "Hemisphere",
        options=hemi_options,
        default=hemi_options,
    )
    mask = (
        (df["year"] >= years[0])
        & (df["year"] <= years[1])
        & (df["fall_type"].isin(selected_fall))
        & (df["hemisphere"].isin(selected_hemi))
    )
    filtered = df.loc[mask].copy()
    if filtered.empty:
        st.warning("No meteorites match the selected filters. Try expanding the range or fall types.", icon="⚠️")
        return
    st.download_button(
        label="Download filtered slice (CSV)",
        data=filtered.to_csv(index=False),
        file_name="meteorite_landings_filtered.csv",
        mime="text/csv",
    )
    render_decade_trend(filtered)
    render_mass_distribution(filtered)
    render_world_map(filtered)
    render_year_mass(filtered)
    st.markdown(f"*Source: [Meteorite Landings dataset]({DATA_SOURCE_URL})*")


if __name__ == "__main__":
    main()
