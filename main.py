from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from lib.data_utils import DATA_SOURCE_URL, dataset_metadata, load_meteorite_data

st.set_page_config(
    page_title="Meteorite Landings Portfolio",
    page_icon="☄️",
    layout="wide",
)


def hero_section():
    st.title("Meteorite Landings Portfolio")
    st.subheader("Exploring tens of thousands of documented meteorite falls and finds")
    st.caption("Project 2 · Data Visualization · Streamlit Multipage Experience")


def dataset_overview(df: pd.DataFrame, path: Path):
    meta = dataset_metadata(path, df)
    cols = st.columns(4)
    for col, (label, value) in zip(
        cols,
        {
            "Active Data File": meta["file_name"],
            "Rows": meta["rows"],
            "Last Refreshed": meta["last_refreshed"],
            "Source": "Meteoritical Society",
        }.items(),
    ):
        col.metric(label, value)
    st.markdown(
        f"**Data source:** [Meteorite Landings]({DATA_SOURCE_URL}) · "
        "Mass measured in grams; coordinates marked in decimal degrees."
    )
    st.dataframe(
        df[["name", "recclass", "mass_kg", "fall_type", "year", "reclat", "reclong"]].head(20),
        use_container_width=True,
        hide_index=True,
    )


def dataset_instructions():
    with st.expander("How to refresh or swap the dataset", expanded=False):
        st.markdown(
            """
            1. Download the latest **Meteorite Landings** CSV from Kaggle or The Meteoritical Society.
            2. Keep the file name `Meteorite_Landings.csv` and place it inside the root `data/` folder.
            3. Rerun the Streamlit app (`streamlit run main.py`). Cached data reloads automatically after file changes.
            4. If you switch to a different dataset, update `lib/data_utils.py`, `README.md`, and `Part1_Data_Questioning.md`.
            """
        )


def ethics_note():
    st.markdown(
        """
        **Ethics note:** Meteorite discovery records reflect reported expeditions that often align with colonial trade
        routes and well-funded research campaigns. Underrepresented communities and remote regions may show few markers
        despite genuine meteor activity. Treat the visuals as descriptive summaries of the catalog—not a full account of
        all meteorite events on Earth.
        """
    )


def navigation_hint():
    st.info(
        "Use the sidebar navigation to explore your Bio, the interactive Dashboard, the EDA Gallery, and Future Work roadmap."
    )


def main():
    hero_section()
    dataset_instructions()
    df, path = load_meteorite_data()
    dataset_overview(df, path)
    ethics_note()
    navigation_hint()


if __name__ == "__main__":
    main()
